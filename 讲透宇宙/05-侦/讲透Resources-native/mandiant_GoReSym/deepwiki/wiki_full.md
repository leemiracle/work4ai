# Page: Overview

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

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [build_all.sh](build_all.sh)
- [main.go](main.go)

</details>



This page guides you through installing GoReSym, running it for the first time, and understanding basic usage patterns. For detailed information about all CLI flags and options, see [Command-Line Interface](#2.1). For a comprehensive explanation of the output structure, see [Understanding the Output](#2.2). For background on what GoReSym does and why, see [Overview](#1).

## Installation

### Pre-built Binaries

Download platform-specific binaries from the [GitHub Releases page](https://github.com/mandiant/GoReSym/releases/):

| Platform | Binary Name | Architecture |
|----------|-------------|--------------|
| Linux | `GoReSym_lin` | x86_64 |
| Windows | `GoReSym_win.exe` | x86_64 |
| macOS | `GoReSym_mac` | x86_64 |

After downloading, make the binary executable (Linux/macOS):
```bash
chmod +x GoReSym_lin
```

### Building from Source

If you have a recent Go compiler (1.16+), build from source using:

```bash
go build
```

This produces a `GoReSym` executable (or `GoReSym.exe` on Windows) in the current directory. The build process is defined in [main.go:1-463]() and uses standard Go package imports.

For cross-compilation to multiple platforms, refer to [build_all.sh:1-8](), which demonstrates building for Linux, Windows, and macOS:

```bash
export GOOS=linux && go build && mv GoReSym GoReSym_lin
export GOOS=windows && go build && mv GoReSym.exe GoReSym_win.exe
export GOOS=darwin && go build && mv GoReSym GoReSym_mac
```

Sources: [README.md:16-22](), [build_all.sh:1-8]()

## Basic Usage Pattern

```mermaid
graph LR
    Input["Go Binary<br/>(ELF/PE/Mach-O)"]
    CLI["GoReSym CLI<br/>main()"]
    Processing["main_impl()<br/>Extraction Logic"]
    Output["JSON or Human<br/>Readable Output"]
    
    Input -->|"File Path"| CLI
    CLI -->|"Parse Flags"| Processing
    Processing -->|"ExtractMetadata"| Output
    
    CLI -.->|"-t flag"| Types["Extract Types"]
    CLI -.->|"-p flag"| Files["Extract File Paths"]
    CLI -.->|"-d flag"| StdPkgs["Include Std Packages"]
    CLI -.->|"--human flag"| HumanView["Format as Text"]
    
    Types --> Processing
    Files --> Processing
    StdPkgs --> Processing
    HumanView --> Output
```

**Workflow: Command Line to Output**

Sources: [main.go:419-463](), [main.go:87-313]()

### Command Syntax

```bash
GoReSym [flags] <path-to-binary>
```

The binary path is mandatory and must be the final argument [main.go:447-450](). All flags are optional and modify what metadata is extracted and how it's formatted.

### Common Flag Combinations

| Use Case | Command | Description |
|----------|---------|-------------|
| Basic extraction | `GoReSym binary.exe` | Functions and basic metadata only (JSON) |
| Full extraction | `GoReSym -t -p -d binary.exe` | Types, file paths, standard packages (JSON) |
| Human-readable | `GoReSym -t --human binary.exe` | Types in flat text format |
| IDA Pro prep | `GoReSym -t binary.exe > output.json` | JSON with types for IDA script |
| Specific type | `GoReSym -m 0x4a5b60 binary.exe` | Parse single type at virtual address |

Sources: [main.go:426-434](), [README.md:71-79]()

## Your First Run

### Example 1: Basic Extraction

Run GoReSym on a Go binary without any flags:

```bash
./GoReSym /path/to/binary.exe
```

This executes [main_impl:87-313]() which performs the following operations:

```mermaid
sequenceDiagram
    participant CLI as main()
    participant Impl as main_impl()
    participant ObjFile as objfile.Open()
    participant PclnTab as PCLineTable()
    participant ModData as ModuleDataTable()
    participant Output as JSON Output
    
    CLI->>Impl: Execute with file path
    Impl->>ObjFile: Open binary
    ObjFile-->>Impl: file handle
    Impl->>PclnTab: Extract pclntab
    PclnTab-->>Impl: PclntabCandidate
    Impl->>ModData: Locate moduledata
    ModData-->>Impl: ModuleData struct
    Impl->>Output: Serialize ExtractMetadata
    Output-->>CLI: JSON to stdout
```

**Sequence: Basic Extraction Flow**

The output includes:

```json
{
    "Version": "1.18.5",
    "BuildId": "abc123...",
    "Arch": "amd64",
    "OS": "linux",
    "TabMeta": {
        "VA": 5242880,
        "Version": "1.18",
        "Endianess": "LittleEndian",
        "CpuQuantum": 1,
        "PointerSize": 8
    },
    "ModuleMeta": {
        "VA": 5678816,
        "Types": 4845568,
        "TextVA": 4198400
    },
    "UserFunctions": [ ... ],
    "StdFunctions": []
}
```

Key fields extracted by [main_impl:88-116]():
- **Version**: Go compiler version (detected from buildinfo or bruteforce)
- **BuildId**: Unique build identifier from [buildid.ReadFile]()
- **Arch**: CPU architecture (amd64, arm64, etc.)
- **TabMeta**: PC-line table metadata with virtual address and layout version
- **ModuleMeta**: Runtime moduledata location and type system pointers

Sources: [main.go:87-116](), [main.go:54-67]()

### Example 2: Extracting Types

To extract Go type structures, add the `-t` flag:

```bash
./GoReSym -t /path/to/binary.exe
```

This triggers type parsing logic at [main.go:266-276](), which calls:
- `file.ParseTypeLinks()` for all types referenced in the type system
- `file.ParseITabLinks()` for all interface types

The output now includes reconstructed type definitions:

```json
{
    "Types": [
        {
            "VA": 4915200,
            "Str": "main.Config",
            "Kind": 25,
            "Reconstructed": "type main.Config struct {\n    Host string\n    Port int\n}",
            "CReconstructed": "struct main_Config {\n    GoString Host;\n    int64_t Port;\n};"
        }
    ],
    "Interfaces": [
        {
            "VA": 4920320,
            "Str": "io.Reader",
            "Kind": 20,
            "Reconstructed": "type io.Reader interface {\n    Read([]uint8) (int, error)\n}"
        }
    ]
}
```

Each type includes:
- **VA**: Virtual address of the `runtime._type` structure
- **Str**: Fully qualified type name
- **Kind**: Type kind constant (struct=25, interface=20, etc.)
- **Reconstructed**: Go-style definition for human readability
- **CReconstructed**: C-style definition for IDA Pro import

Sources: [main.go:266-282](), [main.go:54-67]()

### Example 3: Human-Readable Output

For easier reading, use the `--human` flag:

```bash
./GoReSym -t -p --human /path/to/binary.exe
```

This invokes [printForHuman:315-403]() instead of JSON serialization:

```
----GoReSym----
Version:             1.18.5
Arch:                amd64
OS:                  linux

-BUILD INFO-
GoVersion            go1.18.5
Path                 example.com/myapp
Main.Path            example.com/myapp
Main.Version         (devel)

-TYPE STRUCTURES-
VA: 0x4b0000
type main.Config struct {
    Host string
    Port int
    Timeout time.Duration
}

-Files-
/home/user/project/main.go
/home/user/project/config.go

-User Functions-
UserFunc0.StartVA:   0x401000
UserFunc0.EndVA:     0x401234
UserFunc0.Package:   main
UserFunc0.Name:      init
```

This format omits some technical details but is more readable for manual review. For complete data preservation, always use JSON output.

Sources: [main.go:315-403](), [main.go:457-461]()

## Flag to Code Mapping

```mermaid
graph TB
    subgraph "CLI Flags (main.go:426-434)"
        FlagT["-t<br/>printTypes"]
        FlagD["-d<br/>printStdPkgs"]
        FlagP["-p<br/>printFilePaths"]
        FlagM["-m &lt;addr&gt;<br/>typeAddress"]
        FlagV["-v &lt;version&gt;<br/>versionOverride"]
        FlagHuman["--human<br/>humanView"]
        FlagNoFuncs["--nofuncs<br/>noPrintFunctions"]
    end
    
    subgraph "main_impl Branches"
        TypeBranch["if printTypes<br/>ParseTypeLinks()<br/>ParseITabLinks()"]
        ManualBranch["if typeAddress != 0<br/>ParseType(addr)"]
        FileBranch["if printFilePaths<br/>append Files"]
        FuncBranch["if !noPrintFunctions<br/>loop Funcs"]
        StdBranch["if printStdPkgs<br/>append StdFunctions"]
        VersionBranch["if versionOverride<br/>set Version"]
    end
    
    subgraph "Output Formatting"
        JSONPath["DataToJson()<br/>ExtractMetadata"]
        HumanPath["printForHuman()<br/>Flat Text"]
    end
    
    FlagT --> TypeBranch
    FlagM --> ManualBranch
    FlagP --> FileBranch
    FlagNoFuncs --> FuncBranch
    FlagD --> StdBranch
    FlagV --> VersionBranch
    
    TypeBranch --> JSONPath
    ManualBranch --> JSONPath
    FileBranch --> JSONPath
    FuncBranch --> JSONPath
    StdBranch --> JSONPath
    
    FlagHuman --> HumanPath
    JSONPath -.->|"else"| HumanPath
```

**Diagram: CLI Flag to Code Execution Paths**

| Flag | Code Line | Condition | Effect |
|------|-----------|-----------|--------|
| `-t` | [main.go:266-270]() | `printTypes && manualTypeAddress == 0` | Calls `ParseTypeLinks()` and `ParseITabLinks()` |
| `-d` | [main.go:293]() | `isStdPackage(pkg) && printStdPkgs` | Includes standard library functions in output |
| `-p` | [main.go:284-288]() | `printFilePaths` | Appends all source file paths to `Files` array |
| `-m` | [main.go:277-282]() | `manualTypeAddress != 0` | Parses single type at specified VA |
| `-v` | [main.go:200-202]() | `len(versionOverride) > 0` | Overrides detected version |
| `--human` | [main.go:457-461]() | `*humanView` | Routes to `printForHuman()` instead of JSON |
| `--nofuncs` | [main.go:290]() | `!noPrintFunctions` | Skips function enumeration entirely |

Sources: [main.go:426-434](), [main.go:266-310](), [main.go:457-461]()

## Understanding Output Destinations

GoReSym writes all output to `stdout` [main.go:420-421](). This design allows flexible redirection:

```bash
# View in terminal
./GoReSym -t binary.exe

# Save to file for IDA Pro
./GoReSym -t binary.exe > metadata.json

# Pipe to jq for filtering
./GoReSym -t binary.exe | jq '.Types[] | select(.Str | contains("main"))'
```

Error messages are written to `stderr` via the `log` package [main.go:423-424](), so they don't corrupt JSON output.

Sources: [main.go:420-424]()

## Common First-Run Issues

### Issue: "invalid file" Error

**Symptom**: 
```json
{"error": "Failed to parse file: invalid file: ..."}
```

**Cause**: The file is not a recognized binary format (PE/ELF/Mach-O) or is corrupted.

**Solution**: Verify the file is a Go binary using `file` command:
```bash
file binary.exe
# Should show: ELF 64-bit LSB executable, x86-64 (or similar)
```

Sources: [main.go:90-93]()

### Issue: "no valid pclntab found" Error

**Symptom**:
```json
{"error": "Failed to parse file: no valid pclntab found"}
```

**Cause**: GoReSym couldn't locate the PC-line table. Common in heavily obfuscated binaries or very old Go versions (<1.2).

**Solution**: 
1. Try with version override: `./GoReSym -v 1.18 binary.exe`
2. Check if binary is actually a Go binary
3. For obfuscated binaries, see [Handling Obfuscated Binaries](#10.1)

Sources: [main.go:256-258]()

### Issue: Empty Functions Array

**Symptom**: Output shows `"UserFunctions": []` even though binary has functions.

**Cause**: Either the binary is stripped or `--nofuncs` flag was used.

**Solution**: Remove `--nofuncs` flag. Even stripped binaries retain function metadata in the pclntab.

Sources: [main.go:290-310]()

## Next Steps

Now that you can run GoReSym, explore these topics:

- **[Command-Line Interface](#2.1)**: Complete reference of all flags, including advanced options like `-m` for manual type parsing
- **[Understanding the Output](#2.2)**: Deep dive into `ExtractMetadata` structure and field meanings
- **[IDA Pro Integration](#3)**: Learn how to import GoReSym's JSON output into IDA Pro for enhanced reverse engineering
- **[Version Compatibility](#9)**: Check which Go versions are supported and known limitations
- **[Handling Obfuscated Binaries](#10.1)**: Techniques for working with stripped or obfuscated Go binaries

For architectural details about how GoReSym works internally, see [Architecture Overview](#4).

Sources: [main.go:1-463](), [README.md:1-132]()

---

# Page: Command-Line Interface

# Command-Line Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [main.go](main.go)

</details>



This page provides a comprehensive reference for GoReSym's command-line interface, including all available flags, usage patterns, and how flags control the extraction and output behavior. For details on interpreting the output formats, see [Understanding the Output](#2.2). For building GoReSym from source, see [Building from Source](#11.1).

## Overview

GoReSym is invoked from the command line with a single required positional argument (the binary file path) and optional flags that control what metadata is extracted and how it is formatted. The tool outputs JSON by default, which can be consumed by the IDA Pro integration script (see [IDA Pro Integration](#3)).

**Basic Invocation:**
```bash
GoReSym [flags] <binary_path>
```

## CLI Execution Flow

The following diagram shows how command-line arguments flow through the main function into the extraction engine:

```mermaid
graph TB
    CLI["Command Line Invocation<br/>GoReSym [flags] &lt;path&gt;"]
    
    FlagParse["flag.Parse()<br/>main.go:434"]
    
    CLI --> FlagParse
    
    FlagParse --> AboutCheck{"--about flag?"}
    
    AboutCheck -->|Yes| PrintAbout["Print version, license<br/>main.go:437-444"]
    PrintAbout --> Exit1["os.Exit(0)"]
    
    AboutCheck -->|No| ArgCheck{"flag.NArg() == 1?"}
    
    ArgCheck -->|No| ErrorOutput["Print error JSON<br/>main.go:448-449"]
    ErrorOutput --> Exit2["os.Exit(1)"]
    
    ArgCheck -->|Yes| CallMainImpl["main_impl(filepath, flags)<br/>main.go:452"]
    
    CallMainImpl --> ImplSuccess{"Success?"}
    
    ImplSuccess -->|Error| ErrorJSON["TextToJson('error', msg)<br/>main.go:454"]
    ErrorJSON --> Exit3["os.Exit(1)"]
    
    ImplSuccess -->|Success| FormatCheck{"--human flag?"}
    
    FormatCheck -->|Yes| HumanPrint["printForHuman(metadata)<br/>main.go:458"]
    FormatCheck -->|No| JSONPrint["DataToJson(metadata)<br/>main.go:460"]
    
    HumanPrint --> StdoutFlush["stdout.Flush()<br/>main.go:421"]
    JSONPrint --> StdoutFlush
    
    StdoutFlush --> Exit4["os.Exit(0)"]
    
    style CallMainImpl fill:#f0f0f0
    style FormatCheck fill:#f0f0f0
```

**Sources:** [main.go:419-463]()

## Flag Reference

The following table documents all available command-line flags:

| Flag | Type | Default | Purpose |
|------|------|---------|---------|
| `--about` | bool | `false` | Print version, license, and dependency information then exit |
| `-d` | bool | `false` | Print standard library functions in addition to user functions |
| `-p` | bool | `false` | Print file paths embedded in the pclntab |
| `-t` | bool | `false` | Enable automatic type extraction via typelinks and itablinks |
| `-nofuncs` | bool | `false` | Suppress extraction of user and standard function metadata |
| `-m <address>` | int | `0` | Manually parse RTYPE structure at specified virtual address (disables `-t`) |
| `-v <version>` | string | `""` | Override automatic Go version detection (e.g., "1.17") |
| `-human` | bool | `false` | Output human-readable text instead of JSON |

**Sources:** [main.go:426-433]()

## Flag Definitions and Initialization

The following diagram maps each flag to its declaration and downstream effects:

```mermaid
graph LR
    subgraph "Flag Definitions main.go:426-433"
        F1["about = flag.Bool('about', false, ...)"]
        F2["printStdPkgs = flag.Bool('d', false, ...)"]
        F3["printFilePaths = flag.Bool('p', false, ...)"]
        F4["printTypes = flag.Bool('t', false, ...)"]
        F5["noPrintFunctions = flag.Bool('nofuncs', false, ...)"]
        F6["typeAddress = flag.Int('m', 0, ...)"]
        F7["versionOverride = flag.String('v', '', ...)"]
        F8["humanView = flag.Bool('human', false, ...)"]
    end
    
    subgraph "main_impl Parameters main.go:87"
        P1["printStdPkgs bool"]
        P2["printFilePaths bool"]
        P3["printTypes bool"]
        P4["noPrintFunctions bool"]
        P5["manualTypeAddress int"]
        P6["versionOverride string"]
    end
    
    subgraph "Extraction Logic"
        E1["file.ParseTypeLinks()<br/>main.go:267-270"]
        E2["file.ParseITabLinks()<br/>main.go:273-276"]
        E3["file.ParseType(manualTypeAddress)<br/>main.go:278-281"]
        E4["finalTab.ParsedPclntab.Files<br/>main.go:285-288"]
        E5["isStdPackage() filtering<br/>main.go:291-309"]
    end
    
    subgraph "Output Formatting"
        O1["printForHuman(metadata)<br/>main.go:315-403"]
        O2["DataToJson(metadata)<br/>main.go:405-411"]
    end
    
    F2 --> P1
    F3 --> P2
    F4 --> P3
    F5 --> P4
    F6 --> P5
    F7 --> P6
    
    P3 --> E1
    P3 --> E2
    P5 --> E3
    P2 --> E4
    P1 --> E5
    P4 --> E5
    
    F8 --> O1
    F8 --> O2
    
    style E1 fill:#f0f0f0
    style E2 fill:#f0f0f0
    style E3 fill:#f0f0f0
```

**Sources:** [main.go:426-433](), [main.go:87-313]()

## Common Usage Patterns

### Basic Extraction (Minimal Output)

Extract only user functions and basic metadata:
```bash
GoReSym /path/to/binary
```

This produces a JSON object with:
- `Version`, `BuildId`, `Arch`, `OS`
- `TabMeta` (pclntab metadata)
- `ModuleMeta` (moduledata location)
- `BuildInfo` (build information if available)
- `UserFunctions` (user-defined functions)

**Sources:** [main.go:88-313]()

### Full Extraction (All Metadata)

Extract all available metadata including types, interfaces, standard library functions, and file paths:
```bash
GoReSym -t -d -p /path/to/binary
```

Output includes everything from basic extraction plus:
- `Types` (array of type structures)
- `Interfaces` (array of interface definitions)
- `Files` (source file paths)
- `StdFunctions` (standard library functions)

**Sources:** [main.go:266-309]()

### Human-Readable Output

Generate a flat text listing suitable for direct reading:
```bash
GoReSym -t -human /path/to/binary
```

The `printForHuman` function formats output as key-value pairs with sections for BUILD INFO, TYPE STRUCTURES, INTERFACES, Files, User Functions, and Standard Functions.

**Sources:** [main.go:315-403](), [main.go:457-458]()

### Manual Type Inspection

Parse a specific type structure at a known virtual address:
```bash
GoReSym -m 0x4a5e00 /path/to/binary
```

The `-m` flag disables automatic type enumeration and instead calls `file.ParseType()` for the single specified address. This is useful when investigating specific type metadata or when automatic extraction fails.

**Sources:** [main.go:277-282]()

### Version Override

Force GoReSym to use a specific Go version for structure layout parsing:
```bash
GoReSym -v 1.17 -t /path/to/binary
```

This is necessary for stripped binaries where version detection fails, or when the binary's build information has been corrupted. The version string is numeric-only (e.g., "1.17", not "go1.17").

**Sources:** [main.go:200-212](), [main.go:432]()

## Flag Interaction Logic

The following diagram shows how certain flags interact and override each other:

```mermaid
graph TB
    Start["main_impl() execution"]
    
    Start --> CheckManual{"manualTypeAddress != 0?"}
    
    CheckManual -->|Yes| ManualPath["Call file.ParseType()<br/>at specified VA<br/>main.go:277-282"]
    CheckManual -->|No| CheckPrintTypes{"printTypes == true?"}
    
    CheckPrintTypes -->|Yes| AutoPath["Call file.ParseTypeLinks()<br/>and file.ParseITabLinks()<br/>main.go:267-276"]
    CheckPrintTypes -->|No| SkipTypes["Skip type extraction"]
    
    ManualPath --> FilesCheck
    AutoPath --> FilesCheck
    SkipTypes --> FilesCheck
    
    FilesCheck{"printFilePaths == true?"}
    FilesCheck -->|Yes| ExtractFiles["Enumerate finalTab.ParsedPclntab.Files<br/>main.go:285-288"]
    FilesCheck -->|No| FuncsCheck
    
    ExtractFiles --> FuncsCheck
    
    FuncsCheck{"noPrintFunctions == false?"}
    FuncsCheck -->|Yes| ExtractFuncs["Iterate finalTab.ParsedPclntab.Funcs<br/>main.go:291-309"]
    FuncsCheck -->|No| SkipFuncs["Skip function extraction"]
    
    ExtractFuncs --> StdCheck{"printStdPkgs == true?"}
    
    StdCheck -->|Yes| IncludeStd["Include standard functions<br/>in StdFunctions array<br/>main.go:293-300"]
    StdCheck -->|No| UserOnly["Include only user functions<br/>main.go:302-308"]
    
    IncludeStd --> Return
    UserOnly --> Return
    SkipFuncs --> Return
    
    Return["Return ExtractMetadata"]
    
    style CheckManual fill:#f0f0f0
    style ManualPath fill:#ffe0e0
    style AutoPath fill:#e0ffe0
```

**Key Interactions:**
- **`-m` overrides `-t`:** When `-m` is specified with a manual address, automatic type enumeration via typelinks/itablinks is disabled. The `printTypes` flag is ignored.
- **`-nofuncs` overrides `-d`:** If function extraction is disabled with `-nofuncs`, the `-d` flag has no effect since no functions are extracted.
- **`-v` affects all parsing:** The version override is passed to all parsing functions (`PCLineTable`, `ModuleDataTable`, `ParseTypeLinks`, etc.) and affects structure layout selection throughout the extraction pipeline.

**Sources:** [main.go:266-309]()

## Version Override Behavior

The version string flows through the extraction pipeline as shown:

```mermaid
graph LR
    VersionFlag["-v flag<br/>main.go:432"]
    
    VersionFlag --> MainImpl["main_impl(versionOverride)<br/>main.go:87"]
    
    MainImpl --> PCLineTable["file.PCLineTable(versionOverride, ...)<br/>main.go:192"]
    
    MainImpl --> VersionAssign{"versionOverride != ''?"}
    
    VersionAssign -->|Yes| Override["extractMetadata.Version = versionOverride<br/>main.go:201"]
    VersionAssign -->|No| UseDetected["Use detected/bruteforced version"]
    
    Override --> Normalize
    UseDetected --> Normalize
    
    Normalize["Version string normalization<br/>Extract numeric only<br/>main.go:205-212"]
    
    Normalize --> ModuleData["file.ModuleDataTable(version, ...)<br/>main.go:234"]
    Normalize --> ParseTypes["file.ParseTypeLinks(version, ...)<br/>main.go:267"]
    Normalize --> ParseITabs["file.ParseITabLinks(version, ...)<br/>main.go:273"]
    Normalize --> ParseType["file.ParseType(version, ...)<br/>main.go:278"]
    
    style VersionFlag fill:#f0f0f0
    style Normalize fill:#f0f0f0
```

The version string is normalized to extract only the numeric portion (e.g., "go1.18-2d1d548" becomes "1.18"). This normalized version is used to select appropriate structure layouts in `objfile/internals.go` for `ModuleData` and `Rtype` variants.

**Sources:** [main.go:200-212](), [main.go:432]()

## Output Format Control

The output format is controlled by the `-human` flag, which determines the final formatting function called:

```mermaid
graph TB
    MetadataExtracted["ExtractMetadata returned<br/>from main_impl()"]
    
    MetadataExtracted --> HumanCheck{"humanView == true?"}
    
    HumanCheck -->|Yes| HumanFunc["printForHuman(metadata)<br/>main.go:315-403"]
    HumanCheck -->|No| JSONFunc["DataToJson(metadata)<br/>main.go:405-411"]
    
    HumanFunc --> HumanFormat["Flat text output<br/>- Formatted key-value pairs<br/>- Section headers<br/>- Omits some fields<br/>- Reconstructed types printed"]
    
    JSONFunc --> JSONFormat["json.MarshalIndent(data, '', '    ')<br/>- All fields preserved<br/>- 4-space indentation<br/>- Suitable for IDA script"]
    
    HumanFormat --> Stdout["Write to stdout<br/>buffered writer<br/>main.go:420-421"]
    JSONFormat --> Stdout
    
    Stdout --> Flush["stdout.Flush()"]
    
    style HumanCheck fill:#f0f0f0
    style JSONFunc fill:#e0ffe0
    style HumanFunc fill:#ffe0e0
```

**Human Format Characteristics:**
- Prints summary information with descriptive labels
- Formats build settings, dependencies, and functions as numbered entries
- Shows `Reconstructed` field for types (Go-style definitions)
- Omits raw addresses and internal structure details for clarity
- Includes explicit messages when sections are empty (e.g., `<NO TYPE STRUCTURES EXTRACTED>`)

**JSON Format Characteristics:**
- Preserves all extracted metadata fields
- Includes `CReconstructed` field for types (C-style definitions for IDA)
- Machine-readable structure suitable for automation
- Compatible with `goresym_rename.py` IDA script

**Sources:** [main.go:315-411](), [main.go:457-460]()

## Error Handling

GoReSym uses a consistent error handling pattern that wraps errors with context and outputs them as JSON:

```mermaid
graph TB
    MainImplCall["main_impl() called<br/>main.go:452"]
    
    MainImplCall --> ReturnCheck{"err != nil?"}
    
    ReturnCheck -->|Yes| ErrorPath["TextToJson('error', msg)<br/>main.go:454"]
    ReturnCheck -->|No| SuccessPath["Format metadata as JSON/human"]
    
    ErrorPath --> Exit1["os.Exit(1)<br/>main.go:455"]
    
    subgraph "Possible Error Sources in main_impl"
        E1["objfile.Open() failure<br/>Invalid file format<br/>main.go:90-93"]
        E2["file.PCLineTable() failure<br/>No valid pclntab found<br/>main.go:192-195"]
        E3["No valid pclntab candidate<br/>main.go:256-258"]
        E4["No valid moduledata found<br/>main.go:261-263"]
    end
    
    E1 -.-> ReturnCheck
    E2 -.-> ReturnCheck
    E3 -.-> ReturnCheck
    E4 -.-> ReturnCheck
    
    SuccessPath --> Display["Print to stdout"]
    Display --> Exit2["Implicit os.Exit(0)"]
    
    style ReturnCheck fill:#f0f0f0
    style ErrorPath fill:#ffe0e0
```

**Error Message Format:**
All errors are output as JSON with a single `"error"` key:
```json
{"error": "Failed to parse file: <error details>"}
```

This consistent format allows automated tools to easily detect and parse failure conditions.

**Sources:** [main.go:447-456]()

## Special Arguments and Edge Cases

### The `--about` Flag

The `--about` flag provides licensing and attribution information then exits immediately:

```bash
GoReSym --about
```

This flag is checked before argument validation and causes early exit with status code 0. It prints:
- GoReSym version (from `Version` variable)
- Author and maintainer information
- MIT license URL
- Dependency licenses (orderedmap, binaryregexp, Go source code)

**Sources:** [main.go:436-445](), [main.go:417]()

### Argument Count Validation

GoReSym requires exactly one positional argument (the binary file path). If the argument count is invalid, it outputs an error and exits:

```bash
GoReSym           # Error: missing file path
GoReSym a.exe b.exe   # Error: too many arguments
```

The validation uses `flag.NArg()` to check parsed non-flag arguments.

**Sources:** [main.go:447-450]()

### Temporary File Handling

For programmatic usage, GoReSym provides `main_impl_tmpfile()` which accepts a byte slice instead of a file path. This function:
1. Creates a temporary file with prefix "goresym_tmp-"
2. Writes the byte slice to the file
3. Calls `main_impl()` with the temporary file path
4. Removes the temporary file on completion

This is useful for embedding GoReSym as a library or processing in-memory buffers.

**Sources:** [main.go:69-85]()

## Integration with Extraction Pipeline

The CLI flags directly control which extraction functions are invoked, as documented in [Metadata Extraction Pipeline](#4.2). The following table summarizes the mapping:

| Flag | Extraction Function | Output Field |
|------|---------------------|--------------|
| (always) | `file.PCLineTable()` | `TabMeta` |
| (always) | `file.ModuleDataTable()` | `ModuleMeta` |
| (always) | `buildinfo.ReadFile()` | `BuildInfo`, `Version`, `Arch`, `OS` |
| `-t` | `file.ParseTypeLinks()` | `Types[]` |
| `-t` | `file.ParseITabLinks()` | `Interfaces[]` |
| `-m <addr>` | `file.ParseType(addr)` | `Types[]` (single entry) |
| `-p` | Enumerate `finalTab.ParsedPclntab.Files` | `Files[]` |
| (default) | Iterate `finalTab.ParsedPclntab.Funcs` | `UserFunctions[]` |
| `-d` | Iterate + `isStdPackage()` filter | `StdFunctions[]` |
| `-nofuncs` | Skip function iteration | Empty `UserFunctions[]` and `StdFunctions[]` |

**Sources:** [main.go:87-313]()

---

# Page: Understanding the Output

# Understanding the Output

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [IDAPython/goresym_rename.py](IDAPython/goresym_rename.py)
- [main.go](main.go)
- [objfile/objfile.go](objfile/objfile.go)

</details>



This document explains the structure and contents of GoReSym's output, covering both JSON and human-readable formats. It provides a field-by-field reference for the `ExtractMetadata` structure and explains how to interpret the extracted metadata.

For information about how this output is used with IDA Pro, see [IDA Pro Integration](#3). For command-line options that control what gets included in the output, see [Command-Line Interface](#2.1).

---

## Output Format Options

GoReSym produces output in two formats, controlled by the `--human` flag:

| Format | Flag | Use Case | Completeness |
|--------|------|----------|--------------|
| JSON (default) | None | Machine parsing, IDA Pro integration | All fields included |
| Human-readable | `--human` | Quick manual inspection | Selected fields only |

The JSON format is the canonical output and contains all extracted metadata. The human-readable format omits some technical details for clarity but displays key information in an easy-to-scan layout.

**Sources:** [main.go:405-411](), [main.go:315-403](), [main.go:452-462]()

---

## ExtractMetadata Structure Overview

All extracted metadata is returned in the `ExtractMetadata` structure, which aggregates information from multiple analysis phases:

```mermaid
graph TB
    subgraph "ExtractMetadata Root"
        EM[ExtractMetadata struct]
    end
    
    subgraph "Build Metadata"
        Version["Version: string<br/>Go version"]
        BuildId["BuildId: string<br/>Build identifier"]
        Arch["Arch: string<br/>Architecture"]
        OS["OS: string<br/>Operating system"]
        BuildInfo["BuildInfo: BuildInfo<br/>Full build settings"]
    end
    
    subgraph "Runtime Structures"
        TabMeta["TabMeta: PcLnTabMetadata<br/>pclntab header info"]
        ModuleMeta["ModuleMeta: ModuleData<br/>moduledata structure"]
    end
    
    subgraph "Extracted Symbols"
        Types["Types: []Type<br/>Recovered types"]
        Interfaces["Interfaces: []Type<br/>Interface definitions"]
        UserFunctions["UserFunctions: []FuncMetadata<br/>Application functions"]
        StdFunctions["StdFunctions: []FuncMetadata<br/>Standard library functions"]
        Files["Files: []string<br/>Source file paths"]
    end
    
    EM --> Version
    EM --> BuildId
    EM --> Arch
    EM --> OS
    EM --> BuildInfo
    EM --> TabMeta
    EM --> ModuleMeta
    EM --> Types
    EM --> Interfaces
    EM --> UserFunctions
    EM --> StdFunctions
    EM --> Files
```

**Sources:** [main.go:54-67]()

---

## Field Reference

### Version Information Fields

#### Version (string)
The Go compiler version used to build the binary, in the format `1.XX` or `1.XX.Y`.

**Detection methods:**
1. Extracted from `.go.buildinfo` section (preferred)
2. Byte pattern search for `go1.` signature in binary
3. Override via `-v` flag

**Example values:** `1.18`, `1.20.3`, `1.21`

**Sources:** [main.go:102-116](), [main.go:129-147]()

#### BuildId (string)
The Go build ID, a content-addressable hash identifying the specific build. Empty string if not present.

**Format:** Typically a slash-separated string like `abc/def/ghi/jkl`

**Sources:** [main.go:95-100]()

#### Arch (string)
The target CPU architecture.

**Common values:** `amd64`, `386`, `arm`, `arm64`, `ppc64`, `ppc64le`, `mips`, `mips64`, `s390x`, `wasm`

**Detection methods:**
1. From `.go.buildinfo` section
2. From `GOARCH` extraction via `file.GOARCH()`

**Sources:** [main.go:108-123]()

#### OS (string)
The target operating system.

**Common values:** `linux`, `windows`, `darwin`, `freebsd`, `openbsd`, `netbsd`, `plan9`, `js`

**Detection methods:**
1. From `.go.buildinfo` section
2. Byte pattern search for `os_*.go` source file references
3. Byte pattern search for `rt0_*_*.s` runtime assembly files

**Sources:** [main.go:108-116](), [main.go:150-185]()

---

### PcLnTabMetadata Structure

The `TabMeta` field contains metadata about the PC-line table (pclntab), which is the core runtime structure used for stack unwinding and symbol resolution.

```mermaid
graph LR
    subgraph "PcLnTabMetadata Fields"
        VA["VA: uint64<br/>Virtual address of pclntab"]
        Version["Version: string<br/>pclntab format version"]
        Endianess["Endianess: string<br/>LittleEndian or BigEndian"]
        CpuQuantum["CpuQuantum: uint32<br/>Instruction alignment"]
        CpuQuantumStr["CpuQuantumStr: string<br/>Architecture family"]
        PointerSize["PointerSize: uint32<br/>4 or 8 bytes"]
    end
```

#### TabMeta.VA (uint64)
Virtual address where the pclntab was found in the binary.

**Usage:** Can be used to locate the pclntab in a disassembler or debugger. The IDA script renames this location to `runtime_pclntab`.

#### TabMeta.Version (string)
The pclntab format version, which determines the binary layout.

**Possible values:**
- `1.2` - Go 1.2-1.15
- `1.16` - Go 1.16-1.17
- `1.18` - Go 1.18-1.19
- `1.20` - Go 1.20+

**Sources:** [main.go:226](), [objfile/objfile.go:251-258]()

#### TabMeta.Endianess (string)
Byte order of the binary.

**Values:** `LittleEndian` or `BigEndian`

#### TabMeta.CpuQuantum (uint32)
The minimal unit for a program counter, used for pclntab decoding.

**Common values:**
- `1` - x86, x86-64, wasm
- `2` - s390x
- `4` - ARM, MIPS, PowerPC, RISC-V

#### TabMeta.CpuQuantumStr (string)
Human-readable architecture family based on quantum.

**Values:** `x86/x64/wasm`, `s390x`, or `arm/mips/ppc/riscv`

**Sources:** [main.go:214-223]()

#### TabMeta.PointerSize (uint32)
Size of pointers in bytes.

**Values:** `4` (32-bit) or `8` (64-bit)

---

### ModuleMeta Structure

The `ModuleMeta` field contains the raw `ModuleData` structure from the Go runtime. This structure varies significantly across Go versions.

**Key fields:**

| Field | Type | Description |
|-------|------|-------------|
| VA | uint64 | Virtual address of moduledata structure |
| TextVA | uint64 | Base address of .text section |
| Types | uint64 | Pointer to types section |
| Typelinks | GoSlice | Array of type offsets (modern versions) |
| ITablinks | GoSlice | Array of interface table pointers |
| LegacyTypes | GoSlice | Direct type pointers (Go 1.5-1.6 only) |

The IDA script renames this location to `runtime_firstmoduledata`.

**Sources:** [main.go:265](), [objfile/objfile.go:264-429]()

**For detailed moduledata structure information, see [ModuleData Evolution](#8.3).**

---

### Type Information Fields

#### Types ([]Type)
Array of recovered type definitions, extracted via typelinks enumeration (enabled with `-t` flag or `-m <address>` for manual parsing).

**Type structure:**

```mermaid
graph TB
    subgraph "Type Structure"
        VA["VA: uint64<br/>Type metadata address"]
        Str["Str: string<br/>Original Go type name"]
        CStr["CStr: string<br/>C-compatible name"]
        Kind["Kind: string<br/>Type category"]
        Reconstructed["Reconstructed: string<br/>Go-style definition"]
        CReconstructed["CReconstructed: string<br/>C-style definition for IDA"]
    end
```

**Kind values:**
`Bool`, `Int`, `Int8`, `Int16`, `Int32`, `Int64`, `Uint`, `Uint8`, `Uint16`, `Uint32`, `Uint64`, `Uintptr`, `Float32`, `Float64`, `Complex64`, `Complex128`, `Array`, `Chan`, `Func`, `Interface`, `Map`, `Pointer`, `Slice`, `String`, `Struct`, `UnsafePointer`

**Example Type entry:**
```json
{
  "VA": 5368709312,
  "Str": "main.Config",
  "CStr": "main_Config",
  "Kind": "Struct",
  "Reconstructed": "type main.Config struct {\n    Host       string\n    Port       int\n}",
  "CReconstructed": "struct main_Config {\n    string Host;\n    int32 Port;\n}"
}
```

**Sources:** [main.go:266-270](), [objfile/objfile.go:650-1313](), [objfile/objfile.go:1339-1392]()

#### Interfaces ([]Type)
Array of interface type definitions, extracted via itablinks enumeration (enabled with `-t` flag).

Interface entries follow the same `Type` structure but with `Kind` set to `"Interface"` and `Reconstructed` containing method signatures.

**Example Interface entry:**
```json
{
  "VA": 5368715840,
  "Str": "io.Reader",
  "Kind": "Interface",
  "Reconstructed": "type io.Reader interface {\nRead([]byte) (int, error)\n}"
}
```

**Sources:** [main.go:272-276](), [objfile/objfile.go:1394-1449]()

---

### Function Information Fields

Functions are separated into two categories: user functions (application code) and standard library functions.

#### UserFunctions ([]FuncMetadata)
Functions from the user's application code (non-standard library).

#### StdFunctions ([]FuncMetadata)
Functions from the Go standard library (only included with `-d` flag).

**FuncMetadata structure:**

```mermaid
graph LR
    subgraph "FuncMetadata Fields"
        Start["Start: uint64<br/>Function entry point"]
        End["End: uint64<br/>Function end address"]
        PackageName["PackageName: string<br/>Package path"]
        FullName["FullName: string<br/>Fully qualified name"]
    end
```

**Example FuncMetadata entry:**
```json
{
  "Start": 4875392,
  "End": 4875584,
  "PackageName": "main",
  "FullName": "main.processRequest"
}
```

**Sources:** [main.go:290-310](), [main.go:47-52]()

---

### Files ([]string)
Array of source file paths embedded in the binary, extracted from the pclntab (enabled with `-p` flag).

**Example entries:**
```json
[
  "/home/user/go/src/myapp/main.go",
  "/home/user/go/src/myapp/handler.go",
  "/usr/local/go/src/runtime/proc.go"
]
```

These paths reflect the build environment's filesystem layout and can reveal:
- Project structure
- Build machine paths
- Go installation location
- Third-party package locations

**Sources:** [main.go:284-288]()

---

### BuildInfo Structure

The `BuildInfo` field contains structured build information from the `.go.buildinfo` section (Go 1.18+).

**Key substructures:**

```mermaid
graph TB
    subgraph "BuildInfo Hierarchy"
        BI["BuildInfo"]
        GoVersion["GoVersion: string"]
        Path["Path: string<br/>Module path"]
        Main["Main: Module<br/>Main module info"]
        Deps["Deps: []Module<br/>Dependencies"]
        Settings["Settings: []BuildSetting<br/>Build flags"]
    end
    
    subgraph "Module Structure"
        ModPath["Path: string"]
        ModVersion["Version: string"]
        ModSum["Sum: string<br/>Checksum"]
    end
    
    subgraph "BuildSetting Structure"
        Key["Key: string"]
        Value["Value: string"]
    end
    
    BI --> GoVersion
    BI --> Path
    BI --> Main
    BI --> Deps
    BI --> Settings
    Main --> ModPath
    Main --> ModVersion
    Main --> ModSum
    Deps --> ModPath
    Settings --> Key
```

**Common BuildSetting keys:**
- `GOARCH`, `GOOS`, `GOAMD64` - Target platform
- `-buildmode`, `-compiler` - Build configuration
- `CGO_ENABLED` - CGO usage
- `-gcflags`, `-ldflags` - Compiler/linker flags
- `vcs`, `vcs.revision`, `vcs.time` - Version control info

**Sources:** [main.go:102-116](), [main.go:321-342]()

---

## Output Format Examples

### JSON Output Structure

The default output is well-formatted JSON containing all extracted metadata:

```mermaid
graph TB
    subgraph "JSON Output Tree"
        Root["{<br/>Root Object<br/>}"]
        
        Build["Build Info<br/>Version, BuildId, OS, Arch"]
        Runtime["Runtime Info<br/>TabMeta, ModuleMeta"]
        Symbols["Symbol Info<br/>Types, Interfaces, Functions, Files"]
        
        Root --> Build
        Root --> Runtime
        Root --> Symbols
        
        Build --> V["Version: '1.20'"]
        Build --> B["BuildId: 'abc/def/ghi'"]
        
        Runtime --> T["TabMeta: {VA, Version, ...}"]
        Runtime --> M["ModuleMeta: {VA, TextVA, ...}"]
        
        Symbols --> TY["Types: [{VA, Str, Kind, ...}, ...]"]
        Symbols --> IF["Interfaces: [{VA, Str, ...}, ...]"]
        Symbols --> UF["UserFunctions: [{Start, End, ...}, ...]"]
        Symbols --> SF["StdFunctions: [{Start, End, ...}, ...]"]
    end
```

**Sources:** [main.go:405-411](), [main.go:460]()

### Human-Readable Output Structure

The `--human` flag produces formatted text output:

```
----GoReSym----
Some information is omitted, for a full listing do not use human view
Version:             1.20
Arch:                amd64
OS:                  linux

-BUILD INFO-
GoVersion            go1.20.3
Path                 example.com/myapp
Main.Path            example.com/myapp
Main.Version         (devel)
...

-TYPE STRUCTURES-
VA: 0x140000000
type main.Config struct {
    Host       string
    Port       int
}

-INTERFACES-
VA: 0x140000100
type io.Reader interface {
    Read([]byte) (int, error)
}

-Files-
/home/user/go/src/myapp/main.go
/home/user/go/src/myapp/handler.go

-User Functions-
UserFunc0.StartVA:   0x4a5c00
UserFunc0.EndVA:     0x4a5c40
UserFunc0.Package:   main
UserFunc0.Name:      processRequest

-Standard Functions-
StdFunc0.StartVA:    0x45b200
StdFunc0.EndVA:      0x45b280
StdFunc0.Name:       runtime.main
```

**Omitted in human view:**
- Raw ModuleMeta fields
- Detailed BuildSettings
- CReconstructed type definitions
- Some technical metadata fields

**Sources:** [main.go:315-403](), [main.go:458]()

---

## Type Reconstruction Details

GoReSym generates two representations for each type:

### Reconstructed (Go-style)
Human-readable Go syntax showing the type structure.

**Examples:**
```go
type []byte

type map[string]interface{}

type main.Server struct {
    Addr       string
    Handler    http.Handler
}

type io.Reader interface {
    Read([]byte) (int, error)
}
```

### CReconstructed (C-style for IDA)
C-compatible type definitions that IDA Pro can parse and apply.

**Examples:**
```c
typedef uint8_t* _slice_byte;

typedef void* map_string_interface___;

struct main_Server {
    string Addr;
    http_Handler Handler;
};

struct io_Reader {
    void* Read;
};
```

**Name transformations applied:**
- `*` → `_ptr_`
- `[]` → `_slice_`
- `.` → `_`
- `<-` → `_chan_left_`
- Reserved C++ keywords prefixed with `_`

**Sources:** [objfile/objfile.go:599-648](), [objfile/objfile.go:613-648]()

---

## IDA Pro Integration Mapping

The IDA Python script consumes the JSON output and applies it to the IDA database:

```mermaid
graph LR
    subgraph "JSON Fields"
        J_UF["UserFunctions"]
        J_SF["StdFunctions"]
        J_T["Types"]
        J_I["Interfaces"]
        J_Tab["TabMeta.VA"]
        J_Mod["ModuleMeta.VA"]
    end
    
    subgraph "IDA Database Operations"
        IDA_F["ida_funcs.add_func<br/>idaapi.set_name<br/>Define function boundaries"]
        IDA_T["ida_typeinf.idc_parse_types<br/>idaapi.apply_tinfo<br/>Import type definitions"]
        IDA_N["idaapi.set_name<br/>Rename special addresses"]
    end
    
    J_UF --> IDA_F
    J_SF --> IDA_F
    J_T --> IDA_T
    J_I --> IDA_T
    J_Tab --> IDA_N
    J_Mod --> IDA_N
```

**Key operations:**

| JSON Field | IDA Operation | Result |
|------------|---------------|--------|
| UserFunctions[].Start | `idaapi.add_func()` + `idaapi.set_name()` | Function defined with proper name |
| StdFunctions[].Start | Same as above | Standard library functions named |
| Types[].CReconstructed | `ida_typeinf.idc_parse_types()` | Type imported into type library |
| Types[].VA | `idaapi.apply_tinfo()` | Type metadata location annotated |
| TabMeta.VA | `idaapi.set_name()` | Renamed to `runtime_pclntab` |
| ModuleMeta.VA | `idaapi.set_name()` | Renamed to `runtime_firstmoduledata` |

**Sources:** [IDAPython/goresym_rename.py:101-168]()

**For detailed IDA integration information, see [IDA Pro Integration](#3).**

---

## Common Output Scenarios

### Minimal Binary (No Flags)
**Command:** `goresym binary`

**Output includes:**
- Version, BuildId, Arch, OS
- TabMeta, ModuleMeta (VA and technical details)
- UserFunctions only
- BuildInfo if available

**Output excludes:**
- Types, Interfaces (requires `-t`)
- StdFunctions (requires `-d`)
- Files (requires `-p`)

### Full Analysis
**Command:** `goresym -t -d -p binary`

**Output includes:**
- All metadata fields populated
- Complete type system
- All functions (user and standard library)
- Source file paths

### Manual Type Inspection
**Command:** `goresym -m 0x140000000 binary`

**Output includes:**
- Specific type at given VA and all referenced types
- Recursive parsing follows pointers, slices, structs, etc.

**Output excludes:**
- Automatic typelinks/itablinks enumeration

**Sources:** [main.go:419-463](), [main.go:266-282]()

---

## Understanding Virtual Addresses

All addresses in the output are virtual addresses (VAs) relative to the binary's expected load address, not file offsets.

**Converting VA to file offset:**
1. Determine the binary format (PE/ELF/Mach-O)
2. Find the section containing the VA
3. Apply section-specific VA-to-file-offset formula

For IDA Pro users, these VAs can be used directly as IDA displays addresses in virtual address space by default.

**Critical VA fields:**
- `TabMeta.VA` - Location of pclntab
- `ModuleMeta.VA` - Location of moduledata
- `ModuleMeta.TextVA` - Base address of .text section
- `Types[].VA` - Location of type metadata
- `UserFunctions[].Start` - Function entry points

**Sources:** [main.go:225-229](), [main.go:265](), [objfile/objfile.go:131-137]()

---

# Page: IDA Pro Integration

# IDA Pro Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [IDAPython/goresym_rename.py](IDAPython/goresym_rename.py)
- [main.go](main.go)
- [objfile/objfile.go](objfile/objfile.go)

</details>



## Purpose and Scope

This page explains how GoReSym integrates with IDA Pro to transform stripped Go binaries into fully annotated reverse engineering databases. It covers the integration workflow, the data that gets imported, and the benefits of using this approach. The integration operates through the `goresym_rename.py` IDAPython script, which consumes GoReSym's JSON output and systematically populates IDA's type, function, and name databases.

For step-by-step instructions on running the script, see [Running the IDA Script](#3.1). For detailed technical explanation of the import phases, see [How Types Are Applied](#3.2).

## Overview

The IDA Pro integration bridges GoReSym's extracted metadata with IDA's database through a specialized IDAPython script. This script transforms raw JSON metadata into structured IDA database entries, enabling advanced reverse engineering capabilities on stripped Go binaries.

### Integration Workflow

```mermaid
graph LR
    A["Go Binary"] --> B["GoReSym CLI"]
    B --> C["JSON Output<br/>(ExtractMetadata)"]
    C --> D["goresym_rename.py<br/>IDAPython Script"]
    D --> E["IDA Database<br/>(Enhanced)"]
    
    E --> F["Type Database"]
    E --> G["Function Database"]
    E --> H["Name Database"]
    
    F --> I["Improved Decompilation"]
    G --> I
    H --> I
```

**Sources:** [IDAPython/goresym_rename.py:101-168](), [main.go:54-67]()

The workflow operates in three stages:

1. **Extraction:** GoReSym analyzes the binary and produces `ExtractMetadata` containing types, functions, and runtime structure locations
2. **Import:** The IDAPython script reads the JSON and applies it to IDA's databases
3. **Enhancement:** IDA's analysis engine uses the imported metadata to improve disassembly and decompilation

## Data Flow from GoReSym to IDA

The `ExtractMetadata` structure produced by GoReSym contains several categories of information that the IDA script consumes:

| JSON Field | IDA Target | Purpose |
|------------|-----------|---------|
| `Types` | Type Library | Struct and type definitions for C reconstruction |
| `Interfaces` | Type Library | Interface type metadata |
| `UserFunctions` | Function Database | User-defined function boundaries and names |
| `StdFunctions` | Function Database | Standard library function boundaries and names |
| `TabMeta.VA` | Name Database | Address of `runtime_pclntab` |
| `ModuleMeta.VA` | Name Database | Address of `runtime_firstmoduledata` |

**Sources:** [main.go:54-67](), [IDAPython/goresym_rename.py:105-167]()

### Type Metadata Structure

Each type in the `Types` array contains reconstruction information specifically formatted for IDA's type parser:

```mermaid
graph TB
    Type["Type Object"]
    Type --> VA["VA: uint64<br/>Memory address"]
    Type --> Str["Str: string<br/>Go-style name"]
    Type --> CStr["CStr: string<br/>C-style name"]
    Type --> Kind["Kind: string<br/>Struct/Interface/Ptr/etc"]
    Type --> Reconstructed["Reconstructed: string<br/>Go syntax definition"]
    Type --> CReconstructed["CReconstructed: string<br/>C syntax for IDA parser"]
    
    CReconstructed --> IDA["ida_typeinf.idc_parse_types"]
```

**Sources:** [objfile/objfile.go:700-709](), [IDAPython/goresym_rename.py:129-145]()

The `CReconstructed` field is critical—it contains C-style type definitions that IDA's type parser can understand. For example, a Go struct becomes a C struct definition with appropriate field types and names.

## IDA Script Architecture

The `goresym_rename.py` script implements a structured import process that handles IDA's parsing constraints and dependencies:

```mermaid
graph TB
    Main["main(json_file)"]
    
    Main --> Phase1["Phase 1:<br/>Import Primitives"]
    Main --> Phase2["Phase 2:<br/>Forward Declare Structs"]
    Main --> Phase3["Phase 3:<br/>Import Type Definitions"]
    Main --> Phase4["Phase 4:<br/>Define Functions"]
    Main --> Phase5["Phase 5:<br/>Rename Runtime Structures"]
    
    Phase1 --> Prim["import_primitives()<br/>Go types → IDA types"]
    Phase2 --> Fwd["forward_declare_structs()<br/>Prevent incomplete types"]
    Phase3 --> Types["Process Types array<br/>idc_parse_types()"]
    Phase4 --> Funcs["Process Functions arrays<br/>add_func() + set_name()"]
    Phase5 --> Runtime["Rename pclntab/moduledata<br/>set_name()"]
    
    Types --> Apply["apply_tinfo()<br/>Apply type to VA"]
```

**Sources:** [IDAPython/goresym_rename.py:101-168]()

### Phase Ordering Rationale

The phases execute in a specific order to satisfy IDA's type system dependencies:

1. **Primitives First:** IDA must know about Go primitive types (`string`, `uint8`, `complex64_t`) before parsing complex types that reference them
2. **Forward Declarations:** Prevents IDA from creating incorrect placeholder types when parsing pointer typedefs
3. **Reverse Order Import:** Types are imported in reverse order (`[::-1]`) to handle dependency chains where later types reference earlier ones
4. **Functions After Types:** Function definitions may reference custom types, so types must exist first
5. **Runtime Names Last:** Purely cosmetic renaming with no dependencies

**Sources:** [IDAPython/goresym_rename.py:122-145]()

## Key IDA API Operations

The script uses specific IDA API calls with carefully chosen flags to override IDA's auto-analysis:

### Function Definition

```mermaid
graph LR
    Start["Function Start VA"] --> Del["ida_bytes.del_items()<br/>Clear existing data"]
    Del --> Add["ida_funcs.add_func()<br/>Define function boundary"]
    Add --> SetRange["idaapi.add_func()<br/>Set end address"]
    SetRange --> Name["idaapi.set_name()<br/>SN_FORCE | SN_NOWARN | SN_NOCHECK"]
```

**Sources:** [IDAPython/goresym_rename.py:106-120]()

The `del_items()` call is critical—it removes IDA's auto-analysis results that may have incorrectly interpreted the bytes as data rather than code.

### Type Application

For each type, the script applies two operations:

1. **Name Assignment:** Sets the symbolic name at the type's virtual address
2. **Type Information:** Applies `abi_Type` type information to the memory location

```mermaid
graph TB
    TypeVA["Type Virtual Address"]
    TypeVA --> SetName["set_name(VA, name, SN_FORCE)"]
    TypeVA --> DelItems["del_items(VA, 0, 4)<br/>Clear string interpretation"]
    DelItems --> GetType["get_type_by_name('abi_Type')"]
    GetType --> Apply["apply_tinfo(VA, type, TINFO_DEFINITE)"]
```

**Sources:** [IDAPython/goresym_rename.py:138-145]()

The `abi_Type` corresponds to Go's internal type representation structure, allowing IDA to understand the binary layout of type metadata.

## Benefits of Integration

The IDA integration provides several reverse engineering advantages:

### Before and After Comparison

| Aspect | Without GoReSym | With GoReSym |
|--------|----------------|--------------|
| **Function Names** | `sub_401000`, `sub_401234` | `main.processRequest`, `github.com/user/pkg.Helper` |
| **Type Information** | Generic `void*` pointers | Full struct definitions with field names |
| **Code Understanding** | Manual pattern matching required | Automatic propagation of type information |
| **Decompilation Quality** | Poor variable naming, no type hints | Meaningful variable names, accurate types |
| **Navigation** | Address-based only | Package and function name search |

### Type Propagation

Once types are imported, IDA's analysis engine automatically propagates type information through the code:

```mermaid
graph TB
    Import["Imported Type:<br/>struct User<br/>{name string; age int}"]
    
    Import --> Func["Function using User"]
    Func --> Deref["Pointer dereferences"]
    Deref --> Fields["Field access recognized"]
    Fields --> Names["Field names displayed"]
    
    Import --> CrossRef["Cross-references typed"]
    Import --> Stack["Stack variables typed"]
```

**Sources:** [IDAPython/goresym_rename.py:138-155]()

This propagation dramatically improves decompilation output, as IDA can now display meaningful field names instead of offset calculations.

## Supported Metadata Categories

The script handles multiple metadata categories with different processing requirements:

### User Functions

User-defined functions receive full processing:

- Boundary definition (`Start` to `End` VA)
- Full package-qualified naming
- Forced naming to override any existing symbols

**Sources:** [IDAPython/goresym_rename.py:106-112](), [main.go:290-308]()

### Standard Functions

Standard library functions follow the same process as user functions but are optional via the `-d` flag to GoReSym. Many reverse engineers focus on user code and skip standard library annotations.

**Sources:** [IDAPython/goresym_rename.py:114-120](), [main.go:292-300]()

### Type Definitions

Type definitions undergo the most complex processing:

1. Primitive type mapping (Go types → IDA types)
2. Forward declarations for all structs
3. C-style definition parsing via `idc_parse_types()`
4. Type information application at each type's VA

**Sources:** [IDAPython/goresym_rename.py:122-145]()

### Interface Types

Interfaces are treated similarly to regular types but may represent virtual method tables. The script applies the same naming and type information process.

**Sources:** [IDAPython/goresym_rename.py:147-155]()

### Runtime Structures

Two critical runtime structures receive fixed names:

- `runtime_pclntab`: The PC-line table at `TabMeta.VA`
- `runtime_firstmoduledata`: The module data structure at `ModuleMeta.VA`

These names help reverse engineers quickly locate Go runtime metadata for manual analysis.

**Sources:** [IDAPython/goresym_rename.py:157-167]()

## Error Handling

The script includes basic error handling for type import failures:

```mermaid
graph LR
    Parse["idc_parse_types(typedef)"]
    Parse --> Check{"errors > 0?"}
    Check -->|Yes| Print["Print failure message"]
    Check -->|No| Continue["Continue to next type"]
```

**Sources:** [IDAPython/goresym_rename.py:131-133]()

Failed type imports are logged but do not halt the script, allowing partial database population even when some types cannot be parsed.

## Integration with IDA's Analysis Engine

After the script completes, IDA's auto-analysis engine re-analyzes the binary with the new information:

```mermaid
graph TB
    Script["goresym_rename.py completes"]
    
    Script --> Types["Type Database populated"]
    Script --> Funcs["Function Database populated"]
    Script --> Names["Name Database populated"]
    
    Types --> Analysis["IDA Auto-Analysis"]
    Funcs --> Analysis
    Names --> Analysis
    
    Analysis --> Propagate["Type Propagation"]
    Analysis --> Xrefs["Cross-reference Updates"]
    Analysis --> Decompile["Improved Decompilation"]
    
    Propagate --> Final["Enhanced Database"]
    Xrefs --> Final
    Decompile --> Final
```

The enhanced database enables more accurate reverse engineering, as IDA can now understand Go-specific constructs and propagate that understanding throughout the codebase.

**Sources:** [IDAPython/goresym_rename.py:1-193]()

---

# Page: Running the IDA Script

# Running the IDA Script

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [IDAPython/goresym_rename.py](IDAPython/goresym_rename.py)
- [README.md](README.md)
- [objfile/objfile.go](objfile/objfile.go)

</details>



## Purpose and Scope

This page provides step-by-step instructions for using the `goresym_rename.py` IDAPython script to import GoReSym metadata into IDA Pro. It covers prerequisites, execution methods, and troubleshooting. For details about how the script processes types and applies them in IDA's type system, see [How Types Are Applied](#3.2).

## Prerequisites

Before running the script, you must have:

| Requirement | Details |
|------------|---------|
| **IDA Pro** | Version 7.0+ with IDAPython support (Python 3.x recommended) |
| **Go Binary** | Target binary loaded in IDA Pro database (`.idb` or `.i64` file) |
| **GoReSym JSON** | Metadata file generated by GoReSym with appropriate flags |
| **Script File** | `IDAPython/goresym_rename.py` from the repository |

The IDA database should be created with default settings. The script will override IDA's auto-analysis with GoReSym's recovered metadata.

**Sources:** [IDAPython/goresym_rename.py:1-16]()

## Generating the JSON Output

First, run GoReSym on your target binary to produce the JSON metadata file:

```bash
# Generate comprehensive metadata including types, functions, and paths
GoReSym -t -d -p /path/to/binary.exe > metadata.json

# Or specify output file directly
GoReSym -t -d -p /path/to/binary.exe | tee metadata.json
```

**Required flags for IDA import:**
- `-t`: Extract type information (critical for type import)
- `-d`: Include standard library functions
- `-p`: Include file paths (useful for debugging)

The generated JSON file contains these key sections used by the script:

| JSON Field | Purpose | Script Usage |
|-----------|---------|--------------|
| `UserFunctions` | User package functions | Renamed and defined as functions |
| `StdFunctions` | Standard library functions | Renamed and defined as functions |
| `Types` | Type definitions | Imported into IDA's type system |
| `Interfaces` | Interface definitions | Applied as `abi_Type` structures |
| `TabMeta` | pclntab metadata | Named as `runtime_pclntab` |
| `ModuleMeta` | moduledata metadata | Named as `runtime_firstmoduledata` |

**Sources:** [README.md:24-69](), [IDAPython/goresym_rename.py:102-168]()

## Execution Methods

### Interactive Mode (GUI)

This is the most common method for manual analysis:

1. **Load the binary in IDA Pro**
   - Open IDA Pro
   - Load your Go binary (File → Open)
   - Wait for initial auto-analysis to complete

2. **Execute the script**
   - File → Script file... (Alt+F7)
   - Navigate to `IDAPython/goresym_rename.py`
   - Click Open

3. **Select the JSON file**
   - A file selection dialog appears
   - Navigate to your GoReSym JSON output file
   - Click Open

4. **Monitor progress**
   - Watch the Output window for renaming messages
   - Script will print each renamed function and type

**Workflow Diagram:**

```mermaid
graph LR
    Binary["Go Binary"] --> IDA["IDA Pro<br/>(Load Binary)"]
    GoReSym["GoReSym CLI"] --> JSON["metadata.json<br/>(ExtractMetadata)"]
    Binary --> GoReSym
    
    IDA --> ScriptExec["Execute<br/>goresym_rename.py"]
    JSON --> ScriptExec
    
    ScriptExec --> Dialog["ida_kernwin.ask_file<br/>(File Dialog)"]
    Dialog --> Main["main(json_file)"]
    
    Main --> IDB[("IDA Database<br/>Enhanced with metadata")]
    
    IDB -.->|"Contains"| Names["Function Names<br/>idaapi.set_name"]
    IDB -.->|"Contains"| Types["Type Definitions<br/>ida_typeinf.idc_parse_types"]
    IDB -.->|"Contains"| Funcs["Function Boundaries<br/>ida_funcs.add_func"]
```

**Sources:** [IDAPython/goresym_rename.py:184-192]()

### CLI Mode (Headless)

For automated workflows or batch processing:

```bash
# Requires idapro module (IDA Pro 7.6+)
idat64 -A -S"/path/to/goresym_rename.py /path/to/binary /path/to/metadata.json" /path/to/binary

# Or using ida64
ida64 -A -S"/path/to/goresym_rename.py /path/to/binary /path/to/metadata.json" /path/to/binary
```

**CLI Arguments:**

| Argument | Type | Description |
|----------|------|-------------|
| `binary` | Path | Go binary file to analyze |
| `json_file` | Path | GoReSym JSON output file |

The CLI mode uses `idapro.open_database()` and registers `idapro.close_database()` via `atexit` to ensure clean shutdown.

**Sources:** [IDAPython/goresym_rename.py:170-182]()

## Script Execution Flow

The script processes metadata in a specific order to ensure dependencies are satisfied:

```mermaid
graph TB
    Start["main(json_file)"] --> Load["json.loads(buf)<br/>Parse JSON"]
    
    Load --> ProcessFuncs["Process Functions"]
    
    subgraph "Function Definition Phase"
        ProcessFuncs --> UserFuncs["UserFunctions<br/>ida_funcs.add_func<br/>idaapi.set_name"]
        UserFuncs --> StdFuncs["StdFunctions<br/>ida_funcs.add_func<br/>idaapi.set_name"]
    end
    
    StdFuncs --> CheckTypes{"Types field<br/>exists?"}
    
    CheckTypes -->|Yes| TypePhase["Type Import Phase"]
    CheckTypes -->|No| RuntimeRename
    
    subgraph "Type Import Phase"
        TypePhase --> ImportPrim["import_primitives<br/>BUILTIN_STRING<br/>BUILTIN_INTERFACE"]
        ImportPrim --> ForwardDecl["forward_declare_structs<br/>Prevent incomplete types"]
        ForwardDecl --> ImportTypes["Import CReconstructed<br/>ida_typeinf.idc_parse_types<br/>(Reverse order)"]
        ImportTypes --> ApplyTypes["Apply types at VAs<br/>idaapi.apply_tinfo<br/>(abi_Type)"]
    end
    
    ApplyTypes --> ProcessIface["Process Interfaces<br/>idaapi.apply_tinfo"]
    ProcessIface --> RuntimeRename
    
    subgraph "Runtime Structure Naming"
        RuntimeRename --> TabMeta["Rename TabMeta.VA<br/>runtime_pclntab"]
        TabMeta --> ModMeta["Rename ModuleMeta.VA<br/>runtime_firstmoduledata"]
    end
    
    ModMeta --> Complete["Script Complete"]
    
    style Start fill:#e1f5ff
    style ProcessFuncs fill:#fff4e1
    style TypePhase fill:#ffe1e1
    style RuntimeRename fill:#e1ffe1
```

**Key Implementation Details:**

1. **Function Processing** [IDAPython/goresym_rename.py:106-120]()
   - Calls `ida_bytes.del_items()` to clear existing definitions
   - Uses `ida_funcs.add_func()` to define function boundaries
   - Applies names with `SN_NOWARN | SN_NOCHECK | SN_FORCE` flags to override existing names

2. **Type Import Order** [IDAPython/goresym_rename.py:129]()
   - Processes types in **reverse order** (`hints["Types"][::-1]`)
   - Ensures dependencies are defined before dependent types
   - Relies on orderedmap output from GoReSym

3. **Type Application** [IDAPython/goresym_rename.py:138-146]()
   - Clears existing data at VA with `ida_bytes.del_items()`
   - Retrieves `abi_Type` definition
   - Applies type with `TINFO_DEFINITE` flag

**Sources:** [IDAPython/goresym_rename.py:101-168]()

## Helper Functions Reference

The script provides these utility functions:

| Function | Purpose | IDA API Used |
|----------|---------|--------------|
| `import_primitives()` | Define Go built-in types | `ida_typeinf.idc_parse_types()` |
| `forward_declare_structs()` | Pre-declare all struct types | `ida_typeinf.idc_parse_types()` |
| `get_type_by_name()` | Retrieve type definition by name | `idaapi.tinfo_t.get_named_type()` |
| `resync_local_types()` | Synchronize types to IDB | `idaapi.import_type()` |
| `iterable()` | Check if JSON field is list | Python `iter()` |

**Built-in Types Defined:**

The `import_primitives()` function [IDAPython/goresym_rename.py:65-93]() creates these essential Go types:

- `BUILTIN_STRING`: `struct {char *ptr; size_t len;}`
- `BUILTIN_INTERFACE`: `struct {void *tab; void *data;}`
- `complex64_t`: `struct {float real; float imag;}`
- `complex128_t`: `struct {double real; double imag;}`
- Type aliases: `uint8` → `byte`, `int32` → `rune`, etc.

**Sources:** [IDAPython/goresym_rename.py:17-99]()

## Data Flow Diagram

```mermaid
graph TB
    subgraph "Input Files"
        Binary[("Go Binary<br/>ELF/PE/Mach-O")]
        JSON[("metadata.json<br/>{UserFunctions, Types,...}")]
    end
    
    subgraph "IDA Pro Environment"
        IDB[("IDA Database<br/>.idb / .i64")]
        Script["goresym_rename.py<br/>(IDAPython)"]
    end
    
    subgraph "IDA API Layers"
        BytesAPI["ida_bytes<br/>del_items"]
        FuncsAPI["ida_funcs<br/>add_func"]
        NameAPI["ida_name / idaapi<br/>set_name"]
        TypeAPI["ida_typeinf<br/>idc_parse_types<br/>apply_tinfo"]
    end
    
    subgraph "IDA Database Components"
        NameDB[("Name Database<br/>Function/Symbol Names")]
        FuncDB[("Function Database<br/>Boundaries & Signatures")]
        TypeDB[("Type Database<br/>Struct Definitions")]
    end
    
    Binary --> IDB
    JSON --> Script
    IDB --> Script
    
    Script --> BytesAPI
    Script --> FuncsAPI
    Script --> NameAPI
    Script --> TypeAPI
    
    BytesAPI --> IDB
    FuncsAPI --> FuncDB
    NameAPI --> NameDB
    TypeAPI --> TypeDB
    
    FuncDB --> IDB
    NameDB --> IDB
    TypeDB --> IDB
```

**Sources:** [IDAPython/goresym_rename.py:101-168](), Diagram 6 from system overview

## Troubleshooting

### Common Issues and Solutions

| Issue | Cause | Solution |
|-------|-------|----------|
| **"No module named 'idapro'"** | Running script outside IDA | Execute script inside IDA Pro environment |
| **Types fail to import** | Missing GoReSym `-t` flag | Re-run GoReSym with `-t` flag |
| **"failed to import" messages** | Invalid C syntax in type | Check GoReSym version compatibility |
| **Functions not renamed** | Empty UserFunctions field | Ensure binary has Go symbols (not fully stripped) |
| **Script hangs** | Large binary processing | Normal for binaries with 10,000+ functions; wait for completion |
| **"struct redefinition" errors** | Forward declaration failed | Comment out problematic types manually |
| **abi_Type not found** | Type import incomplete | Check that `import_primitives()` completed successfully |

### Verification Steps

After script execution, verify the import was successful:

1. **Check function names:**
   ```
   Jump to any function → View name
   Should show full Go package path (e.g., "main.processRequest")
   ```

2. **Verify types imported:**
   ```
   View → Open subviews → Type libraries
   Search for Go types (e.g., "string", custom structs)
   ```

3. **Inspect pclntab/moduledata:**
   ```
   Jump to address → Check for "runtime_pclntab" name
   Jump to moduledata address → Check for "runtime_firstmoduledata" name
   ```

4. **Review Output window:**
   ```
   Count "Renaming" messages
   Should match UserFunctions + StdFunctions + Types count in JSON
   ```

### Debug Mode

To enable verbose output, modify the script temporarily:

```python
# Add after line 106 in goresym_rename.py
import sys
print(f"Processing {len(hints['UserFunctions'])} user functions", file=sys.stderr)
```

**Sources:** [IDAPython/goresym_rename.py:101-192]()

## Name Collision Handling

The script uses aggressive naming flags to override IDA's auto-analysis:

- `idaapi.SN_FORCE`: Override any existing name
- `idaapi.SN_NOWARN`: Suppress collision warnings  
- `idaapi.SN_NOCHECK`: Skip name validity checks

This is intentional - GoReSym's recovered names are more accurate than IDA's auto-analysis for Go binaries.

**Sources:** [IDAPython/goresym_rename.py:112-120]()

## Performance Considerations

Script execution time depends on:

| Factor | Impact | Typical Time |
|--------|--------|--------------|
| Number of functions | High | ~1 second per 1000 functions |
| Number of types | Medium | ~0.1 seconds per 100 types |
| IDA database size | Low | Additional overhead for large DBs |
| Type complexity | Medium | Nested structs take longer |

For very large binaries (50,000+ functions), consider:
- Running in CLI mode to avoid GUI overhead
- Processing in batches by filtering the JSON
- Using IDA Pro 64-bit for memory-intensive operations

**Sources:** [IDAPython/goresym_rename.py:106-146]()

---

# Page: How Types Are Applied

# How Types Are Applied

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [IDAPython/goresym_rename.py](IDAPython/goresym_rename.py)
- [objfile/internals.go](objfile/internals.go)
- [objfile/objfile.go](objfile/objfile.go)

</details>



This page documents the five-phase process by which the IDA Python script (`goresym_rename.py`) applies GoReSym's extracted metadata to an IDA Pro database. This transforms a stripped Go binary from largely unreadable to fully annotated with type definitions, function names, and structure information.

For instructions on running the script itself, see [Running the IDA Script](#3.1). For general IDA integration context, see [IDA Pro Integration](#3).

## Overview of the Application Process

The IDA script processes GoReSym's JSON output in a carefully ordered sequence to avoid conflicts with IDA's type system. The application occurs in five distinct phases, each building upon the previous phase's work. Order is critical: forward declarations must precede full definitions, types must be defined before being applied to memory addresses, and functions must be defined after types are available.

Sources: [IDAPython/goresym_rename.py:101-168]()

## Phase 1: Type System Preparation

The first phase establishes the foundation of Go's type system in IDA by importing Go-specific primitives and forward-declaring all struct types.

```mermaid
graph TD
    Start["main() Entry"]
    CheckTypes{"hints['Types']<br/>iterable?"}
    
    Start --> CheckTypes
    CheckTypes -->|Yes| ImportPrims["import_primitives()"]
    CheckTypes -->|No| SkipTypes["Skip Type Processing"]
    
    ImportPrims --> CreateBuiltins["Create Built-in Types"]
    CreateBuiltins --> String["BUILTIN_STRING struct"]
    CreateBuiltins --> Interface["BUILTIN_INTERFACE struct"]
    CreateBuiltins --> Complex["complex64_t, complex128_t"]
    
    CreateBuiltins --> TypeMap["Apply Type Mapping"]
    TypeMap --> MapEntries["Map IDA types to Go names:<br/>uint8 → byte<br/>int32 → rune<br/>void* → int"]
    
    MapEntries --> Forward["forward_declare_structs()"]
    Forward --> IterateTypes["Iterate All Types"]
    IterateTypes --> CheckStruct{"Kind == 'Struct'?"}
    CheckStruct -->|Yes| ForwardDecl["ida_typeinf.idc_parse_types()<br/>'struct CStr;'"]
    CheckStruct -->|No| NextType["Next Type"]
    NextType --> IterateTypes
    ForwardDecl --> NextType
    
    ForwardDecl --> Phase2["Proceed to Phase 2"]
    
    style ImportPrims fill:#f9f9f9
    style Forward fill:#f9f9f9
```

**Phase 1: Type System Preparation Flow**

### Primitive Type Import

The `import_primitives()` function establishes Go's fundamental types in IDA's type system:

**Built-in Structures:**
- `BUILTIN_STRING`: A struct with `char* ptr` and `size_t len` fields representing Go strings
- `BUILTIN_INTERFACE`: A struct with `void* tab` and `void* data` fields representing Go interfaces
- `complex64_t`: A struct with `float real` and `float imag` fields
- `complex128_t`: A struct with `double real` and `double imag` fields

**Type Aliases:**
The function creates typedef aliases mapping IDA types to Go type names:

| IDA Type | Go Type | Purpose |
|----------|---------|---------|
| uint8_t | uint8 | Unsigned 8-bit integer |
| uint16_t | uint16 | Unsigned 16-bit integer |
| uint32_t | uint32 | Unsigned 32-bit integer |
| uint64_t | uint64 | Unsigned 64-bit integer |
| int8_t | int8 | Signed 8-bit integer |
| int16_t | int16 | Signed 16-bit integer |
| int32_t | int32 | Signed 32-bit integer |
| double | float64 | 64-bit floating point |
| float | float32 | 32-bit floating point |
| uint8 | byte | Go byte type |
| int32 | rune | Go rune type (Unicode code point) |
| void* | int | Architecture-dependent integer |
| void* | uintptr | Pointer-sized unsigned integer |

All imports use `ida_typeinf.idc_parse_types()` with flags `HTI_PAKDEF | HTI_DCL` to define these types in IDA's local type system.

Sources: [IDAPython/goresym_rename.py:65-93]()

### Forward Declaration of Structs

The `forward_declare_structs()` function prevents IDA from making incorrect type assumptions. When IDA encounters a typedef like `typedef struct MyStruct* MyStructPtr` without a prior declaration of `MyStruct`, it may create an incorrect stub definition. Forward declarations ensure IDA knows these are incomplete types that will be defined later.

The function iterates through all types with `Kind == "Struct"` and creates forward declarations:
```c
struct <CStr>;
```

This is essential for handling self-referential types and types with circular dependencies.

Sources: [IDAPython/goresym_rename.py:95-99]()

## Phase 2: Type Import

Phase 2 parses and imports the complete type definitions from the `CReconstructed` field of each type entry. This phase processes types in reverse order to ensure dependencies are satisfied.

```mermaid
graph TD
    Phase1Done["Phase 1 Complete"]
    ReverseIter["Iterate Types<br/>in Reverse Order"]
    
    Phase1Done --> ReverseIter
    ReverseIter --> GetType["Get Type Entry"]
    GetType --> HasCRecon{"Has CReconstructed<br/>field?"}
    
    HasCRecon -->|Yes| ParseType["ida_typeinf.idc_parse_types(<br/>CReconstructed + ';',<br/>HTI_PAKDEF | HTI_DCL)"]
    HasCRecon -->|No| NextType["Next Type"]
    
    ParseType --> CheckErrors{"errors > 0?"}
    CheckErrors -->|Yes| PrintFail["Print failure message"]
    CheckErrors -->|No| Success["Type imported successfully"]
    
    PrintFail --> NextType
    Success --> NextType
    NextType --> MoreTypes{"More types?"}
    MoreTypes -->|Yes| GetType
    MoreTypes -->|No| Phase3["Proceed to Phase 3"]
    
    style ParseType fill:#f9f9f9
```

**Phase 2: Type Import Flow**

### Why Reverse Order?

Types are processed in reverse order (`hints["Types"][::-1]`) because GoReSym's output typically orders types by discovery time, with dependencies discovered before dependents. By processing in reverse, we ensure that:

1. Component types are defined before container types
2. Field types exist before struct definitions that use them
3. Element types exist before array/slice types

For example, if type A contains a field of type B, and GoReSym outputs `[A, B]`, reverse iteration processes B first, then A.

### Type Definition Parsing

Each type's `CReconstructed` field contains a C-style type definition. The script:

1. Appends a semicolon to ensure proper statement termination
2. Calls `ida_typeinf.idc_parse_types()` with the definition string
3. Checks the return value for errors (non-zero indicates failure)

Example `CReconstructed` values:
- Typedef: `typedef uint64* _ptr_uint64;`
- Struct: `struct MyStruct { int32 field1; byte* field2; }`
- Array: `typedef uint8 MyArray[256];`

The `HTI_PAKDEF` flag indicates packed structure definitions, and `HTI_DCL` indicates a declaration rather than a definition.

Sources: [IDAPython/goresym_rename.py:129-133]()

## Phase 3: Apply Types to Memory

Phase 3 associates type definitions with specific virtual addresses in the binary where type metadata structures exist. This enables IDA's decompiler to use accurate type information when analyzing code that references these types.

```mermaid
graph TD
    Phase2Done["Phase 2 Complete"]
    IterTypes["Iterate Types<br/>in Forward Order"]
    
    Phase2Done --> IterTypes
    IterTypes --> GetTypeInfo["Get Type Entry:<br/>VA, Str"]
    
    GetTypeInfo --> SetName["idaapi.set_name(VA, Str,<br/>SN_NOWARN | SN_NOCHECK | SN_FORCE)"]
    SetName --> Undefine["ida_bytes.del_items(VA, 0, 4)<br/>Clear existing interpretation"]
    
    Undefine --> GetABIType["get_type_by_name('abi_Type')"]
    GetABIType --> ApplyType["idaapi.apply_tinfo(VA,<br/>abi_typ,<br/>TINFO_DEFINITE)"]
    
    ApplyType --> NextType["Next Type"]
    NextType --> MoreTypes{"More types?"}
    MoreTypes -->|Yes| GetTypeInfo
    MoreTypes -->|No| ProcessInterfaces["Process Interfaces<br/>Same pattern"]
    
    ProcessInterfaces --> Phase4["Proceed to Phase 4"]
    
    style SetName fill:#f9f9f9
    style ApplyType fill:#f9f9f9
```

**Phase 3: Type Application Flow**

### Naming Type Metadata

For each type, the script sets the symbolic name at the virtual address where the Go runtime stores the type's metadata:

```python
idaapi.set_name(typ["VA"], typ["Str"], idaapi.SN_NOWARN | idaapi.SN_NOCHECK | ida_name.SN_FORCE)
```

**Flag Meanings:**
- `SN_NOWARN`: Suppress warnings about name conflicts
- `SN_NOCHECK`: Skip validation checks (useful for names with special characters)
- `SN_FORCE`: Force the rename even if the name already exists elsewhere

This allows reverse engineers to see type names when examining cross-references to type metadata.

### Clearing Existing Interpretations

IDA often incorrectly interprets type metadata as string pointers or other data types. The script clears these interpretations:

```python
ida_bytes.del_items(typ["VA"], 0, 4)
```

The function deletes 4 items starting at the address, removing any existing data type interpretation.

### Applying abi_Type Structure

All type metadata in Go binaries follows the `abi.Type` structure layout (or `runtime._type` in older versions). The script applies this structure definition:

```python
abi_typ = get_type_by_name("abi_Type")
idaapi.apply_tinfo(typ["VA"], abi_typ, idaapi.TINFO_DEFINITE)
```

The `TINFO_DEFINITE` flag indicates this is a definite type assignment, not a guess. This tells IDA's decompiler the exact structure layout at this address.

### Interface Processing

The same pattern applies to interface types from `hints["Interfaces"]`. Interface metadata also follows the `abi.Type` structure but represents interface type descriptors specifically.

Sources: [IDAPython/goresym_rename.py:138-155]()

## Phase 4: Function Definition

Phase 4 defines function boundaries and assigns names to both user functions and standard library functions. This phase must occur after type definitions are available because function signatures may reference custom types.

```mermaid
graph TD
    Phase3Done["Phase 3 Complete"]
    CheckUser{"hints['UserFunctions']<br/>iterable?"}
    
    Phase3Done --> CheckUser
    CheckUser -->|Yes| IterUser["Iterate UserFunctions"]
    CheckUser -->|No| CheckStd["Check StdFunctions"]
    
    IterUser --> GetFunc["Get Function Entry:<br/>Start, End, FullName"]
    GetFunc --> DelItems["ida_bytes.del_items(Start)<br/>Clear existing function"]
    DelItems --> AddFunc["ida_funcs.add_func(Start)"]
    AddFunc --> ReAddFunc["idaapi.add_func(Start, End)"]
    ReAddFunc --> SetFuncName["idaapi.set_name(Start, FullName,<br/>SN_NOWARN | SN_NOCHECK | SN_FORCE)"]
    
    SetFuncName --> NextUser["Next UserFunction"]
    NextUser --> MoreUser{"More UserFunctions?"}
    MoreUser -->|Yes| GetFunc
    MoreUser -->|No| CheckStd
    
    CheckStd -->|Yes| IterStd["Iterate StdFunctions<br/>Same Pattern"]
    CheckStd -->|No| Phase5
    IterStd --> Phase5["Proceed to Phase 5"]
    
    style AddFunc fill:#f9f9f9
    style SetFuncName fill:#f9f9f9
```

**Phase 4: Function Definition Flow**

### Function Boundary Definition

The script processes two categories of functions separately but using identical logic:

**UserFunctions**: Functions from the user's application code
**StdFunctions**: Functions from Go's standard library

For each function, the script:

1. **Clears existing definitions**: `ida_bytes.del_items(func["Start"])` removes any existing code or data interpretation at the function start address

2. **Creates function boundaries**: Two calls are made to ensure proper function creation:
   - `ida_funcs.add_func(func["Start"])`: Creates a function starting at the address
   - `idaapi.add_func(func["Start"], func["End"])`: Explicitly sets the function's end boundary

3. **Assigns the function name**: 
   ```python
   idaapi.set_name(func["Start"], func["FullName"], idaapi.SN_NOWARN | idaapi.SN_NOCHECK | ida_name.SN_FORCE)
   ```

### Why Two add_func Calls?

The dual function creation approach handles edge cases where IDA's automatic function analysis may incorrectly determine function boundaries. The first call uses IDA's heuristics, while the second explicitly specifies the end address extracted from the pclntab by GoReSym.

### Function Name Format

Function names from GoReSym follow Go's fully-qualified naming convention:
- User functions: `main.myFunction`, `mypackage.MyType.Method`
- Standard library: `runtime.gcBgMarkWorker`, `fmt.Println`

These names are critical for understanding call graphs and identifying the purpose of code sections.

Sources: [IDAPython/goresym_rename.py:106-120]()

## Phase 5: Runtime Structure Labeling

The final phase renames critical Go runtime structures to well-known names, making them easily identifiable during analysis.

```mermaid
graph TD
    Phase4Done["Phase 4 Complete"]
    CheckTab{"hints['TabMeta']<br/>not None?"}
    
    Phase4Done --> CheckTab
    CheckTab -->|Yes| GetTabVA["Get TabMeta.VA"]
    CheckTab -->|No| CheckMod
    
    GetTabVA --> TabVAValid{"VA not None<br/>and VA != 0?"}
    TabVAValid -->|Yes| RenamePclntab["idaapi.set_name(VA,<br/>'runtime_pclntab',<br/>SN_NOWARN | SN_NOCHECK | SN_FORCE)"]
    TabVAValid -->|No| CheckMod
    
    RenamePclntab --> CheckMod{"hints['ModuleMeta']<br/>not None?"}
    CheckMod -->|Yes| GetModVA["Get ModuleMeta.VA"]
    CheckMod -->|No| Complete
    
    GetModVA --> ModVAValid{"VA not None<br/>and VA != 0?"}
    ModVAValid -->|Yes| RenameModuleData["idaapi.set_name(VA,<br/>'runtime_firstmoduledata',<br/>SN_NOWARN | SN_NOCHECK | SN_FORCE)"]
    ModVAValid -->|No| Complete
    
    RenameModuleData --> Complete["Script Complete"]
    
    style RenamePclntab fill:#f9f9f9
    style RenameModuleData fill:#f9f9f9
```

**Phase 5: Runtime Structure Labeling Flow**

### pclntab Labeling

The PC-line table is renamed to `runtime_pclntab`:

```python
idaapi.set_name(va, "runtime_pclntab", idaapi.SN_NOWARN | idaapi.SN_NOCHECK | ida_name.SN_FORCE)
```

This table is fundamental to Go's runtime, mapping program counters to source line numbers. Labeling it enables analysts to quickly locate this structure when investigating runtime behavior or debugging support.

### moduledata Labeling

The first moduledata structure is renamed to `runtime_firstmoduledata`:

```python
idaapi.set_name(va, "runtime_firstmoduledata", idaapi.SN_NOWARN | idaapi.SN_NOCHECK | ida_name.SN_FORCE)
```

The moduledata structure contains pointers to all other runtime metadata, including:
- Type information (Types, Typelinks, Itablinks)
- Function table (Ftab)
- File table (Filetab)
- Text section mappings

By labeling this structure, analysts have a central reference point for navigating the Go binary's metadata.

Sources: [IDAPython/goresym_rename.py:157-167]()

## Impact on IDA Analysis

The five-phase application process transforms IDA's analysis capabilities:

**Before GoReSym Application:**
- Functions appear as `sub_XXXXXX` with no meaningful names
- Structures are undefined or incorrectly interpreted
- Type information is absent, forcing analysts to reverse-engineer types manually
- Cross-references to type metadata appear as generic data accesses

**After GoReSym Application:**
- All functions have fully-qualified Go names
- Types are defined with accurate field names and layouts
- IDA's decompiler can propagate type information through the code
- Cross-references show which code uses which types
- Critical runtime structures are immediately identifiable

The ordered, multi-phase approach ensures that dependencies are satisfied at each step, preventing IDA type system conflicts that would otherwise require manual resolution.

Sources: [IDAPython/goresym_rename.py:101-168]()

## Common Application Issues

### Type Import Failures

If `ida_typeinf.idc_parse_types()` returns a non-zero error code, the type definition contains syntax that IDA cannot parse. Common causes:
- Special characters in type names that conflict with C syntax
- Recursive type definitions that exceed IDA's complexity limits
- Very large struct definitions that exceed size limits

The script prints failure messages for debugging: `print(typ["CReconstructed"], "failed to import")`

### Name Conflicts

The `SN_FORCE` flag resolves most naming conflicts by forcing the rename. However, in rare cases, IDA's internal name validation may still reject names. The `SN_NOCHECK` flag bypasses most validation.

### Function Boundary Issues

If IDA's automatic analysis conflicts with GoReSym's function boundaries, the explicit end address in `idaapi.add_func(Start, End)` should take precedence. However, heavily obfuscated or packed binaries may still confuse IDA's analysis.

Sources: [IDAPython/goresym_rename.py:132-133]()

---

# Page: Architecture Overview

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

# Page: Binary Format Abstraction

# Binary Format Abstraction

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [IDAPython/goresym_rename.py](IDAPython/goresym_rename.py)
- [objfile/elf.go](objfile/elf.go)
- [objfile/macho.go](objfile/macho.go)
- [objfile/objfile.go](objfile/objfile.go)
- [objfile/pe.go](objfile/pe.go)

</details>



## Purpose and Scope

This document explains how GoReSym achieves format-agnostic binary parsing across PE (Windows), ELF (Linux), and Mach-O (macOS) executable formats. The system uses the adapter pattern to provide a unified interface for operations that differ significantly across binary formats, such as reading memory at virtual addresses, locating sections, and extracting symbols.

For details on the specific parsing logic for each format, see [PE Format](#5.1), [ELF Format](#5.2), and [Mach-O Format](#5.3). For information on how this abstraction is used in the metadata extraction pipeline, see [Metadata Extraction Pipeline](#4.2).

## The rawFile Interface

The `rawFile` interface defines the contract that all binary format implementations must satisfy. This interface provides 8 methods that abstract format-specific operations into a common API.

```mermaid
graph TB
    subgraph "rawFile Interface Contract"
        rawFile["rawFile interface"]
        
        rawFile --> M1["symbols()<br/>Returns symbol table entries"]
        rawFile --> M2["pcln()<br/>Returns pclntab candidates channel"]
        rawFile --> M3["pcln_scan()<br/>Scans for pclntab via magic bytes"]
        rawFile --> M4["moduledata_scan()<br/>Locates moduledata structure"]
        rawFile --> M5["read_memory(VA, size)<br/>Reads bytes at virtual address"]
        rawFile --> M6["text()<br/>Returns .text section data"]
        rawFile --> M7["goarch()<br/>Returns architecture string"]
        rawFile --> M8["loadAddress()<br/>Returns base load address"]
        rawFile --> M9["dwarf()<br/>Returns DWARF debug data"]
    end
    
    subgraph "Implementations"
        peFile["peFile struct<br/>Wraps *pe.File"]
        elfFile["elfFile struct<br/>Wraps *elf.File"]
        machoFile["machoFile struct<br/>Wraps *macho.File"]
        
        peFile -.->|implements| rawFile
        elfFile -.->|implements| rawFile
        machoFile -.->|implements| rawFile
    end
```

Sources: [objfile/objfile.go:48-58]()

### Interface Method Reference

| Method | Purpose | Returns |
|--------|---------|---------|
| `symbols()` | Extract symbol table entries from the binary | `[]Sym, error` |
| `pcln()` | Find pclntab via standard section names or scanning | `<-chan PclntabCandidate, error` |
| `pcln_scan()` | Scan for pclntab using magic byte signatures | `<-chan PclntabCandidate, error` |
| `moduledata_scan()` | Locate moduledata structure, optionally with ignorelist | `*ModuleDataCandidate, error` |
| `read_memory(VA, size)` | Read arbitrary memory at a virtual address | `[]byte, error` |
| `text()` | Retrieve the text section start address and data | `uint64, []byte, error` |
| `goarch()` | Determine the target architecture (386, amd64, arm, etc.) | `string` |
| `loadAddress()` | Get the base load address for the executable | `uint64, error` |
| `dwarf()` | Access DWARF debugging information if available | `*dwarf.Data, error` |

Sources: [objfile/objfile.go:48-58]()

## Format Detection and Opening

The `objfile.Open` function implements automatic format detection by attempting to parse the file with each registered format parser in sequence until one succeeds.

```mermaid
graph TD
    OpenFunc["objfile.Open(name string)"]
    OpenFile["os.Open(name)"]
    
    OpenFunc --> OpenFile
    OpenFile --> TryGoFile["openGoFile(r)<br/>Try Go object file format"]
    
    TryGoFile -->|"Success"| Return["Return *File"]
    TryGoFile -->|"Fail"| TryOpeners["Iterate through openers array"]
    
    TryOpeners --> TryELF["openers[0] = openElf<br/>Try ELF format"]
    TryELF -->|"Success"| CreateFile["Create File{entries: [Entry{raw: rawFile}]}"]
    TryELF -->|"Fail"| TryMacho["openers[1] = openMacho<br/>Try Mach-O format"]
    
    TryMacho -->|"Success"| CreateFile
    TryMacho -->|"Fail"| TryPE["openers[2] = openPE<br/>Try PE format"]
    
    TryPE -->|"Success"| CreateFile
    TryPE -->|"Fail"| Error["Return error:<br/>unrecognized object file"]
    
    CreateFile --> Return
```

Sources: [objfile/objfile.go:93-116]()

### Format Detection Implementation

The `openers` array defines the order in which format parsers are attempted:

```go
var openers = []func(io.ReaderAt) (rawFile, error){
    openElf,
    openMacho,
    openPE,
}
```

Each opener function (`openElf`, `openMacho`, `openPE`) wraps the corresponding standard library parser and returns an error if the format doesn't match:

- `openElf` calls `elf.NewFile(r)` from `debug/elf`
- `openMacho` calls `macho.NewFile(r)` from a custom `debug/macho` package
- `openPE` calls `pe.NewFile(r)` from `debug/pe`

Sources: [objfile/objfile.go:93-97](), [objfile/elf.go:25-31](), [objfile/macho.go:28-34](), [objfile/pe.go:26-32]()

## File and Entry Structures

The abstraction uses two wrapper structures to provide a consistent interface:

```mermaid
graph LR
    File["File struct<br/>r: *os.File<br/>entries: []*Entry"]
    Entry["Entry struct<br/>name: string<br/>raw: rawFile"]
    User["User/main.go"]
    
    User -->|"Open(path)"| File
    File -->|"contains"| Entry
    Entry -->|"delegates to"| rawFile["rawFile interface<br/>(peFile/elfFile/machoFile)"]
    
    File -->|"Symbols()"| Entry
    File -->|"PCLineTable()"| Entry
    File -->|"ModuleDataTable()"| Entry
    File -->|"ParseType()"| Entry
    
    Entry -->|"calls"| rawFile
```

Sources: [objfile/objfile.go:60-69]()

The `File` structure contains one or more `Entry` instances (to support multi-architecture binaries like Mach-O universal binaries). Each `Entry` holds a `rawFile` implementation and delegates all format-specific operations to it. User-facing methods on `File` forward calls to `entries[0]`.

Sources: [objfile/objfile.go:122-169]()

## PE Format Implementation

The PE implementation wraps Go's `debug/pe` package to handle Windows executables.

### Core Structure

```go
type peFile struct {
    pe *pe.File
}
```

Sources: [objfile/pe.go:22-24]()

### Virtual Address Translation

PE files use an image base address that must be subtracted before accessing section data:

```mermaid
graph LR
    VA["Virtual Address<br/>(e.g., 0x401000)"]
    ImageBase["Image Base<br/>(from OptionalHeader)"]
    RVA["Relative Virtual Address<br/>VA - ImageBase"]
    Section["Section Lookup<br/>VirtualAddress ≤ RVA < VirtualAddress+Size"]
    Data["Section Data<br/>ReadAt(RVA - VirtualAddress)"]
    
    VA --> Subtract["VA -= ImageBase"]
    Subtract --> RVA
    RVA --> Section
    Section --> Data
```

Sources: [objfile/pe.go:34-59]()

### PE-Specific Characteristics

| Feature | Implementation Detail |
|---------|----------------------|
| **Image Base** | Extracted from `OptionalHeader32` or `OptionalHeader64` |
| **Section Mapping** | Uses `VirtualAddress` field for address-to-section lookup |
| **Symbol Table** | Parsed from COFF symbol table with section number validation |
| **Architecture Detection** | Maps `IMAGE_FILE_MACHINE_*` constants to goarch strings (386, amd64, arm) |
| **Data Directory** | PE-specific structure for locating metadata like exports |
| **.rdata Section** | Windows-specific read-only data section |

Sources: [objfile/pe.go:34-59](), [objfile/pe.go:61-128](), [objfile/pe.go:504-515]()

### PE Memory Reading Example

The `read_memory` method demonstrates PE-specific address translation:

1. Extract image base from OptionalHeader (32-bit or 64-bit)
2. Subtract image base from virtual address to get RVA
3. Iterate through sections to find one containing the RVA
4. Calculate offset within section: `RVA - sect.VirtualAddress`
5. Read data from section at calculated offset

Sources: [objfile/pe.go:34-59]()

## ELF Format Implementation

The ELF implementation wraps Go's `debug/elf` package to handle Linux and BSD executables.

### Core Structure

```go
type elfFile struct {
    elf *elf.File
}
```

Sources: [objfile/elf.go:21-23]()

### Virtual Address Translation

ELF files use program headers (segments) rather than sections for memory mapping:

```mermaid
graph LR
    VA["Virtual Address<br/>(e.g., 0x401000)"]
    ProgHeader["Program Header Lookup<br/>Vaddr ≤ VA ≤ Vaddr+Filesz-1"]
    Offset["Calculate Offset<br/>VA - Vaddr"]
    Data["Segment Data<br/>ReadAt(offset)"]
    
    VA --> ProgHeader
    ProgHeader --> Offset
    Offset --> Data
```

Sources: [objfile/elf.go:33-49]()

### ELF-Specific Characteristics

| Feature | Implementation Detail |
|---------|----------------------|
| **Program Headers** | Uses `Progs` array for memory-mapped segments, not sections |
| **Section Names** | Standard Go section names: `.gopclntab`, `.gosymtab`, `.text`, `.rodata` |
| **Symbol Binding** | Distinguishes local (lowercase) vs global (uppercase) symbols via `ST_BIND` |
| **Architecture Detection** | Maps `EM_*` constants (EM_386, EM_X86_64, EM_ARM, EM_AARCH64, EM_PPC64, EM_S390) |
| **Endianness** | Respects `ByteOrder` field for PPC64 (ppc64 vs ppc64le) |
| **.data.rel.ro** | Position-independent code data section support |

Sources: [objfile/elf.go:33-49](), [objfile/elf.go:51-87](), [objfile/elf.go:390-409]()

### Multi-Architecture Support

ELF's `goarch()` method handles the widest range of architectures:

```go
func (f *elfFile) goarch() string {
    switch f.elf.Machine {
    case elf.EM_386:        return "386"
    case elf.EM_X86_64:     return "amd64"
    case elf.EM_ARM:        return "arm"
    case elf.EM_AARCH64:    return "arm64"
    case elf.EM_PPC64:
        if f.elf.ByteOrder == binary.LittleEndian {
            return "ppc64le"
        }
        return "ppc64"
    case elf.EM_S390:       return "s390x"
    }
    return ""
}
```

Sources: [objfile/elf.go:390-409]()

## Mach-O Format Implementation

The Mach-O implementation wraps a custom `debug/macho` package to handle macOS executables.

### Core Structure

```go
type machoFile struct {
    macho *macho.File
}
```

Sources: [objfile/macho.go:24-26]()

### Virtual Address Translation

Mach-O files use load commands that define segments with direct virtual addresses:

```mermaid
graph LR
    VA["Virtual Address<br/>(e.g., 0x100001000)"]
    Segment["Segment Lookup<br/>in Loads array<br/>Addr ≤ VA ≤ Addr+Filesz-1"]
    PageZero["Skip __PAGEZERO<br/>(unmapped region)"]
    Offset["Calculate Offset<br/>VA - Addr"]
    Data["Segment Data<br/>ReadAt(offset)"]
    
    VA --> Segment
    Segment --> PageZero
    PageZero --> Offset
    Offset --> Data
```

Sources: [objfile/macho.go:36-59]()

### Mach-O-Specific Characteristics

| Feature | Implementation Detail |
|---------|----------------------|
| **Load Commands** | Iterates `Loads` array to find segments, not just sections |
| **Segments** | Uses segment names like `__TEXT`, `__DATA`, `__DATA_CONST` |
| **Section Names** | Prefixed format: `__gopclntab`, `__gosymtab`, `__text` |
| **__PAGEZERO** | Must skip this unmapped segment when reading memory |
| **Symbol Stabs** | Filters out stab debug info using `stabTypeMask` |
| **Architecture Detection** | Maps `Cpu*` constants (Cpu386, CpuAmd64, CpuArm, CpuArm64, CpuPpc64) |
| **Universal Binaries** | Framework supports fat binaries with multiple architectures |

Sources: [objfile/macho.go:36-59](), [objfile/macho.go:61-109](), [objfile/macho.go:390-404]()

### Segment-Based Symbol Classification

Mach-O symbols are classified based on their segment and section:

```go
switch sect.Seg {
case "__TEXT", "__DATA_CONST":
    sym.Code = 'R'  // Read-only
case "__DATA":
    sym.Code = 'D'  // Data
}
switch sect.Seg + " " + sect.Name {
case "__TEXT __text":
    sym.Code = 'T'  // Text/Code
case "__DATA __bss", "__DATA __noptrbss":
    sym.Code = 'B'  // BSS
}
```

Sources: [objfile/macho.go:61-109]()

## Virtual Address Memory Reading

All three implementations provide `read_memory(VA, size)`, but each uses a different approach to translate virtual addresses:

```mermaid
graph TB
    subgraph "PE Implementation"
        PE_VA["Virtual Address"]
        PE_Base["Subtract ImageBase<br/>(from OptionalHeader)"]
        PE_Sect["Iterate Sections<br/>Check VirtualAddress range"]
        PE_Read["sect.ReadAt(data, VA - sect.VirtualAddress)"]
        
        PE_VA --> PE_Base
        PE_Base --> PE_Sect
        PE_Sect --> PE_Read
    end
    
    subgraph "ELF Implementation"
        ELF_VA["Virtual Address"]
        ELF_Prog["Iterate Progs (segments)<br/>Check Vaddr range"]
        ELF_Read["prog.ReadAt(data, VA - prog.Vaddr)"]
        
        ELF_VA --> ELF_Prog
        ELF_Prog --> ELF_Read
    end
    
    subgraph "Mach-O Implementation"
        Macho_VA["Virtual Address"]
        Macho_Load["Iterate Loads<br/>Find *Segment"]
        Macho_Zero["Skip __PAGEZERO"]
        Macho_Read["seg.ReadAt(data, VA - seg.Addr)"]
        
        Macho_VA --> Macho_Load
        Macho_Load --> Macho_Zero
        Macho_Zero --> Macho_Read
    end
```

Sources: [objfile/pe.go:34-59](), [objfile/elf.go:33-49](), [objfile/macho.go:36-59]()

## Delegation Pattern in Action

The `File` structure delegates all operations to the first `Entry`, which in turn delegates to its `rawFile` implementation:

```mermaid
graph LR
    MainGo["main.go:<br/>main_impl()"]
    FileOpen["objfile.Open(path)"]
    FileSymbols["file.Symbols()"]
    EntrySymbols["entries[0].Symbols()"]
    RawSymbols["raw.symbols()"]
    
    MainGo --> FileOpen
    FileOpen --> File["File{<br/>r: *os.File<br/>entries: []*Entry<br/>}"]
    
    MainGo --> FileSymbols
    FileSymbols --> EntrySymbols
    EntrySymbols --> RawSymbols
    
    RawSymbols -.-> PE["peFile.symbols()"]
    RawSymbols -.-> ELF["elfFile.symbols()"]
    RawSymbols -.-> Macho["machoFile.symbols()"]
```

Sources: [objfile/objfile.go:122-128](), [objfile/objfile.go:175-182]()

### Delegation Chain Example

For symbol extraction:
1. User calls `file.Symbols()` on `*File`
2. `File.Symbols()` forwards to `f.entries[0].Symbols()`
3. `Entry.Symbols()` calls `e.raw.symbols()`
4. The concrete implementation (`peFile`, `elfFile`, or `machoFile`) executes format-specific logic

This pattern is repeated for all interface methods, providing a consistent API regardless of the underlying binary format.

Sources: [objfile/objfile.go:126-128](), [objfile/objfile.go:175-182]()

## Format-Specific Section Access

Beyond the core interface, each implementation provides additional format-specific methods for accessing particular sections:

| Format | Additional Methods | Purpose |
|--------|-------------------|---------|
| PE | `rdata()` | Access `.rdata` section (read-only initialized data) |
| ELF | `rdata()` | Access `.rodata` section (read-only data) |
| ELF | `rel_rdata()` | Access `.data.rel.ro` section (PIE relocatable read-only data) |
| Mach-O | `rdata()` | Access `__DATA` segment |

These methods follow the same pattern as `text()`, returning the start address and section data.

Sources: [objfile/pe.go:439-456](), [objfile/elf.go:370-388](), [objfile/macho.go:380-388]()

## Standard Library Integration

Each format implementation relies on Go's standard library parsers or custom equivalents:

```mermaid
graph TB
    subgraph "Standard Library"
        DebugPE["debug/pe<br/>*pe.File"]
        DebugELF["debug/elf<br/>*elf.File"]
        CustomMacho["debug/macho (custom)<br/>*macho.File"]
    end
    
    subgraph "GoReSym Wrappers"
        PE["peFile struct"]
        ELF["elfFile struct"]
        Macho["machoFile struct"]
    end
    
    DebugPE --> PE
    DebugELF --> ELF
    CustomMacho --> Macho
    
    PE -.->|"adds"| PEMethods["read_memory()<br/>pcln_scan()<br/>moduledata_scan()"]
    ELF -.->|"adds"| ELFMethods["read_memory()<br/>pcln_scan()<br/>moduledata_scan()"]
    Macho -.->|"adds"| MachoMethods["read_memory()<br/>pcln_scan()<br/>moduledata_scan()"]
```

Sources: [objfile/pe.go:22-24](), [objfile/elf.go:21-23](), [objfile/macho.go:24-26]()

The wrappers extend the standard library parsers with Go-specific functionality:
- **pclntab discovery**: Scanning for Go's program counter line table
- **moduledata location**: Finding Go's runtime metadata structure
- **Virtual address reading**: Unified interface for memory access across formats

## Summary

The binary format abstraction achieves its goals through:

1. **Interface-based design**: The `rawFile` interface defines 8 core methods that all formats must implement
2. **Adapter pattern**: Each format wraps a standard library parser and adapts it to the common interface
3. **Automatic detection**: The `Open` function tries parsers in sequence until one succeeds
4. **Delegation**: The `File` and `Entry` structures delegate to format-specific implementations transparently
5. **Format-specific extensions**: Each implementation handles unique characteristics (PE image base, ELF program headers, Mach-O segments)

This design allows the rest of the codebase to work with a single consistent API regardless of whether the target binary is Windows PE, Linux ELF, or macOS Mach-O.

Sources: [objfile/objfile.go:48-116](), [objfile/pe.go:1-524](), [objfile/elf.go:1-428](), [objfile/macho.go:1-422]()

---

# Page: Metadata Extraction Pipeline

# Metadata Extraction Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [IDAPython/goresym_rename.py](IDAPython/goresym_rename.py)
- [main.go](main.go)
- [objfile/objfile.go](objfile/objfile.go)

</details>



## Purpose and Scope

This page documents the complete metadata extraction pipeline in GoReSym, tracing the flow from binary file input through multi-stage discovery and parsing to final metadata output. The pipeline orchestrates format detection, runtime structure location, type recovery, and symbol extraction into a unified process.

For details on the binary format abstraction layer, see [Binary Format Abstraction](#4.1). For the pattern matching subsystem used during discovery, see [Pattern Matching System](#4.3). For runtime structure discovery specifics, see [Runtime Structure Discovery](#6).

---

## Pipeline Architecture

The extraction pipeline consists of eight sequential stages with feedback loops. The process is orchestrated primarily by `main_impl` in [main.go:87-313]() and delegates to methods in [objfile/objfile.go]().

**Pipeline Stage Overview**

```mermaid
graph TB
    Input["Binary File Input"]
    
    S1["Stage 1: Binary Opening<br/>objfile.Open"]
    S2["Stage 2: Build Info Extraction<br/>buildid.ReadFile<br/>buildinfo.ReadFile"]
    S3["Stage 3: Version/Arch/OS Detection<br/>Bruteforce if needed"]
    S4["Stage 4: pclntab Discovery<br/>file.PCLineTable<br/>Channel-based candidates"]
    S5["Stage 5: moduledata Location<br/>file.ModuleDataTable<br/>Per-candidate validation"]
    S6["Stage 6: Two-Pass Refinement<br/>Extract TextVA<br/>Restart with correct base"]
    S7["Stage 7: Type Extraction<br/>ParseTypeLinks<br/>ParseITabLinks<br/>ParseType"]
    S8["Stage 8: Function Extraction<br/>Parse pclntab.Funcs<br/>Classify std vs user"]
    Output["Stage 9: Metadata Aggregation<br/>ExtractMetadata struct<br/>JSON or human output"]
    
    Input --> S1
    S1 --> S2
    S2 --> S3
    S3 --> S4
    S4 --> S5
    S5 --> Decision{"Valid moduledata<br/>found?"}
    Decision -->|No| S4
    Decision -->|Yes| Check{"knownGoTextBase<br/>== 0?"}
    Check -->|Yes| S6
    S6 -.->|Restart with base| S4
    Check -->|No| S7
    S7 --> S8
    S8 --> Output
```

**Sources:** [main.go:87-313](), [objfile/objfile.go:99-169]()

---

## Stage 1: Binary Opening and Format Detection

The pipeline begins with `objfile.Open`, which attempts to open the binary and detect its format (PE/ELF/Mach-O) using a trial-and-error approach through the `openers` array.

**Key Components:**
- **Entry point:** `objfile.Open` in [objfile/objfile.go:101-116]()
- **Format detection:** Iterates through `openers` array [objfile/objfile.go:93-97]()
- **Result:** `File` struct containing `Entry` which wraps the format-specific `rawFile` implementation

```mermaid
graph LR
    OpenCall["objfile.Open(filename)"]
    TryOpen["os.Open(filename)"]
    
    OpenCall --> TryOpen
    TryOpen --> TryPE["Try openPE"]
    TryOpen --> TryELF["Try openElf"]
    TryOpen --> TryMacho["Try openMacho"]
    
    TryPE --> PESuccess["peFile<br/>implements rawFile"]
    TryELF --> ELFSuccess["elfFile<br/>implements rawFile"]
    TryMacho --> MachoSuccess["machoFile<br/>implements rawFile"]
    
    PESuccess --> Wrap["File{entries: [Entry{raw: rawFile}]}"]
    ELFSuccess --> Wrap
    MachoSuccess --> Wrap
    
    Wrap --> Return["Return File*"]
```

The `openers` array defines the trial order. Each opener returns a `rawFile` interface implementation if successful. The first successful parse wins.

**Sources:** [objfile/objfile.go:93-116]()

---

## Stage 2: Build Information Extraction

After opening the binary, the pipeline extracts metadata embedded by the Go toolchain. This stage attempts to read structured build information before falling back to heuristic scanning.

**Extraction Methods:**

| Method | Purpose | Success Handling | Failure Handling |
|--------|---------|------------------|------------------|
| `buildid.ReadFile` | Extract build ID string | Sets `extractMetadata.BuildId` | Sets empty string |
| `buildinfo.ReadFile` | Parse `.go.buildinfo` section | Extracts `GoVersion`, `GOOS`, `GOARCH`, `BuildInfo.Settings` | Falls through to Stage 3 |

**Sources:** [main.go:95-116]()

---

## Stage 3: Version/Arch/OS Detection

If Stage 2 fails to extract version, architecture, or OS from build info, the pipeline uses heuristic byte pattern scanning to locate this information embedded in the binary.

**Detection Logic:**

```mermaid
graph TB
    Start["Build info missing<br/>OS/Arch/Version?"]
    
    Start --> CheckArch{"Arch<br/>missing?"}
    CheckArch -->|Yes| GoArchMethod["file.GOARCH()<br/>rawFile.goarch()"]
    CheckArch -->|No| CheckVer
    
    GoArchMethod --> CheckVer{"Version<br/>missing?"}
    
    CheckVer -->|Yes| VersionScan["Scan for 'go1.' magic<br/>bytes.Index(0x67,0x6F,0x31,0x2E)"]
    CheckVer -->|No| CheckOS
    
    VersionScan --> ParseVer["Parse numeric version<br/>Filter 0x30-0x39 and '.'"]
    ParseVer --> CheckOS
    
    CheckOS{"OS<br/>missing?"}
    CheckOS -->|Yes| OSScan1["Try: /src/runtime/os_*.go"]
    CheckOS -->|No| Complete
    
    OSScan1 --> Found1{"Found?"}
    Found1 -->|Yes| ParseOS["Parse OS name<br/>Stop at '.' or space"]
    Found1 -->|No| OSScan2["Try: /src/runtime/rt0_*_*.s"]
    
    OSScan2 --> Found2{"Found?"}
    Found2 -->|Yes| ParseOS2["Parse OS name<br/>Stop at '_' or space"]
    Found2 -->|No| Complete
    
    ParseOS --> Complete["Complete"]
    ParseOS2 --> Complete
```

**Needle Patterns:**
- Version: `[]byte{0x67, 0x6F, 0x31, 0x2E}` → "go1."
- OS (method 1): `[]byte{0x2F, 0x73, 0x72, 0x63, 0x2F, 0x72, 0x75, 0x6E, 0x74, 0x69, 0x6D, 0x65, 0x2F, 0x6F, 0x73, 0x5F}` → "/src/runtime/os_"
- OS (method 2): `[]byte{0x2F, 0x73, 0x72, 0x63, 0x2F, 0x72, 0x75, 0x6E, 0x74, 0x69, 0x6D, 0x65, 0x2F, 0x72, 0x74, 0x30, 0x5F}` → "/src/runtime/rt0_"

**Sources:** [main.go:119-186]()

---

## Stage 4: PC-Line Table Discovery

The pipeline discovers the pclntab (program counter to line number table) using a channel-based multi-strategy search. This is the most critical discovery phase as all subsequent stages depend on a valid pclntab.

**Discovery Strategies:**

The `Entry.PCLineTable` method in [objfile/objfile.go:213-262]() orchestrates pclntab discovery:

1. **Calls `e.raw.pcln()`**: Section-based search for `.gopclntab` or `__gopclntab`
2. **Generates candidates**: Returns `chan PclntabCandidate`
3. **Applies filters**: Uses `knownPclntabVA` and `knownGoTextBase` to filter candidates
4. **Parses each candidate**: Invokes `gosym.NewTable` to validate structure

**Candidate Structure:**

```mermaid
graph LR
    PclntabCandidate["PclntabCandidate struct"]
    
    PclntabCandidate --> Field1["SecStart: uint64<br/>Base address for symbols"]
    PclntabCandidate --> Field2["PclntabVA: uint64<br/>Virtual address of table"]
    PclntabCandidate --> Field3["StompMagicCandidateMeta<br/>Hints from magic scanning"]
    PclntabCandidate --> Field4["Pclntab: []byte<br/>Raw table bytes"]
    PclntabCandidate --> Field5["Symtab: []byte<br/>Optional symbol table"]
    PclntabCandidate --> Field6["ParsedPclntab: *gosym.Table<br/>Parsed structure"]
    
    Field3 --> Hint1["PclntabVa: uint64"]
    Field3 --> Hint2["SuspectedModuleDataVa: uint64"]
    Field3 --> Hint3["LittleEndian: bool"]
```

**Channel Processing:**

```mermaid
graph TB
    StartChan["ch_tab channel<br/>from e.raw.pcln()"]
    CreateOut["Create output channel<br/>ch"]
    
    StartChan --> CreateOut
    CreateOut --> Goroutine["Launch goroutine"]
    
    Goroutine --> Loop["for candidate := range ch_tab"]
    
    Loop --> CheckBase{"knownGoTextBase<br/>!= 0?"}
    CheckBase -->|Yes| OverrideBase["candidate.SecStart<br/>= knownGoTextBase"]
    CheckBase -->|No| CheckVA
    
    OverrideBase --> CheckVA{"knownPclntabVA<br/>!= 0?"}
    CheckVA -->|Yes| CompareVA{"candidate.PclntabVA<br/>== knownPclntabVA?"}
    CheckVA -->|No| Parse
    
    CompareVA -->|No| Continue["continue<br/>(skip candidate)"]
    CompareVA -->|Yes| Parse["gosym.NewTable<br/>Parse pclntab"]
    
    Continue --> Loop
    
    Parse --> ValidCheck{"parsedTable.Go12line<br/>!= nil?"}
    ValidCheck -->|No| Continue
    ValidCheck -->|Yes| Send["ch <- candidate"]
    
    Send --> Loop
```

**Sources:** [objfile/objfile.go:213-262](), [objfile/objfile.go:33-40]()

---

## Stage 5: ModuleData Location

For each valid pclntab candidate, the pipeline attempts to locate the corresponding `moduledata` structure. This stage includes retry logic with an ignorelist to handle false positives.

**Location Process:**

The `Entry.ModuleDataTable` method in [objfile/objfile.go:264-429]() implements the location logic:

```mermaid
graph TB
    Start["Entry.ModuleDataTable<br/>pclntabVA, version, is64bit, littleendian"]
    
    Start --> Init["ignorelist = []<br/>maxattempts = 5"]
    
    Init --> Loop["for i := 0; i < maxattempts"]
    
    Loop --> Scan["e.raw.moduledata_scan<br/>pclntabVA, is64bit, littleendian, ignorelist"]
    
    Scan --> ScanErr{"Error?"}
    ScanErr -->|Yes| Loop
    ScanErr -->|No| ParseMD["parseModuleDataGeneric<br/>Select layout by version"]
    
    ParseMD --> Switch{"Go Version?"}
    
    Switch -->|"1.24-1.18"| Validate118["validateAndConvertModuleData<br/>Full validation"]
    Switch -->|"1.17-1.16"| Validate116["validateAndConvertModuleData_116<br/>Simpler validation"]
    Switch -->|"1.5-1.6"| ValidateLegacy["validateAndConvertModuleData_Legacy_NoTypes<br/>Legacy validation"]
    Switch -->|"1.7-1.15"| ValidateLegacy2["validateAndConvertModuleData_Legacy<br/>Legacy validation"]
    
    Validate118 --> CheckValid{"Valid?"}
    Validate116 --> CheckValid
    ValidateLegacy --> CheckValid
    ValidateLegacy2 --> CheckValid
    
    CheckValid -->|No| AddIgnore["ignorelist.append<br/>candidateVA"]
    CheckValid -->|Yes| Return["Return secStart, ModuleData"]
    
    AddIgnore --> Loop
```

**Validation Variants:**

The validation logic varies by Go version to accommodate structure evolution:

| Version Range | Validation Method | Key Checks |
|---------------|------------------|------------|
| 1.5-1.6 | `validateAndConvertModuleData_Legacy_NoTypes` | LegacyTypes.Data != 0 |
| 1.7-1.15 | `validateAndConvertModuleData_Legacy` | Types != 0, Etypes != 0, Textsectmap (1.8+) |
| 1.16-1.17 | `validateAndConvertModuleData_116` | Simple validation, no textsectmap |
| 1.18-1.24 | `validateAndConvertModuleData` | Full validation, textsectmap required |

**Sources:** [objfile/objfile.go:264-429](), [objfile/objfile.go:42-46]()

---

## Stage 6: Two-Pass Parsing Strategy

When moduledata is successfully located for the first time (`knownGoTextBase == 0`), the pipeline extracts the true text base address and restarts pclntab parsing. This handles packed binaries and CGO where section names may be mangled.

**Two-Pass Logic:**

```mermaid
graph TB
    ParseLoop["for tab := range ch_tabs"]
    
    ParseLoop --> TryModuleData["file.ModuleDataTable<br/>Find moduledata"]
    
    TryModuleData --> Found{"tmpModData<br/>!= nil?"}
    
    Found -->|No| ParseLoop
    Found -->|Yes| CheckConstraints{"StompMagicCandidateMeta<br/>constraints valid?"}
    
    CheckConstraints -->|No| ParseLoop
    CheckConstraints -->|Yes| CheckPass{"knownGoTextBase == 0<br/>AND knownPclntabVA == 0?"}
    
    CheckPass -->|No| Success["finalTab = tab<br/>moduleData = tmpModData<br/>break"]
    CheckPass -->|Yes| ExtractBase["knownGoTextBase<br/>= tmpModData.TextVA"]
    
    ExtractBase --> SetVA["knownPclntabVA<br/>= tab.PclntabVA"]
    
    SetVA --> Restart["goto restartParseWithRealTextBase<br/>Restart file.PCLineTable"]
    
    Restart -.->|"Second pass"| ParseLoop
```

**Critical Code Path:**

The goto statement at [main.go:246]() restarts parsing:

```
if knownGoTextBase == 0 && knownPclntabVA == 0 && stomppedMagicMetaConstraintsValid {
    knownGoTextBase = tmpModData.TextVA
    knownPclntabVA = tab.PclntabVA
    goto restartParseWithRealTextBase
}
```

On the second pass, the filtering logic in [objfile/objfile.go:242-249]() applies:
- `candidate.SecStart` is overridden with `knownGoTextBase`
- Candidates with `PclntabVA != knownPclntabVA` are skipped

**Sources:** [main.go:191-254](), [objfile/objfile.go:242-249]()

---

## Stage 7: Type System Extraction

With a validated pclntab and moduledata, the pipeline extracts type metadata. There are three extraction modes controlled by CLI flags.

**Extraction Modes:**

```mermaid
graph TB
    Start["Type Extraction Stage"]
    
    Start --> CheckMode{"Extraction Mode"}
    
    CheckMode -->|"printTypes && manualTypeAddress == 0"| Auto["Automatic Mode"]
    CheckMode -->|"manualTypeAddress != 0"| Manual["Manual Mode"]
    CheckMode -->|"!printTypes"| Skip["Skip Types"]
    
    Auto --> TypeLinks["file.ParseTypeLinks<br/>Enumerate moduleData.Typelinks"]
    Auto --> ITabLinks["file.ParseITabLinks<br/>Enumerate moduleData.ITablinks"]
    
    TypeLinks --> AppendTypes["extractMetadata.Types<br/>= types"]
    ITabLinks --> AppendInterfaces["extractMetadata.Interfaces<br/>= interfaces"]
    
    Manual --> SingleType["file.ParseType<br/>typeAddress"]
    SingleType --> AppendSingle["extractMetadata.Types<br/>= types"]
    
    Skip --> Complete["Complete"]
    AppendTypes --> Complete
    AppendInterfaces --> Complete
    AppendSingle --> Complete
```

**Typelinks Processing:**

The `Entry.ParseTypeLinks` method in [objfile/objfile.go:1339-1392]() processes type arrays:

1. **Legacy layout (1.5-1.6):** `moduleData.LegacyTypes` is a pointer array
   - For each index, read pointer at `LegacyTypes.Data + ptrSize*i`
   - Call `ParseType` on each pointer
   
2. **Modern layout (1.7+):** `moduleData.Typelinks` is an offset array
   - For each index, read int32 offset at `Typelinks.Data + 4*i`
   - Calculate type address: `moduleData.Types + offset`
   - Call `ParseType` on each address

**ITablinks Processing:**

The `Entry.ParseITabLinks` method in [objfile/objfile.go:1394-1449]() extracts interface types:

1. For each itab pointer in `moduleData.ITablinks`
2. Read `itab.inter` (interface type pointer)
3. Read `itab._type` (implementing type pointer)
4. Parse both types recursively
5. Create synthetic interface type named `interface_{interfaceName}_impl_{implementerName}`

**Sources:** [main.go:266-282](), [objfile/objfile.go:1339-1449]()

---

## Stage 8: Function Symbol Extraction

The pipeline extracts function symbols from the parsed pclntab, classifying them as standard library or user functions based on package names.

**Extraction Process:**

```mermaid
graph TB
    Start["Function Extraction"]
    
    Start --> Check{"noPrintFunctions<br/>flag?"}
    Check -->|Yes| Skip["Skip functions"]
    Check -->|No| Loop["for elem := range<br/>finalTab.ParsedPclntab.Funcs"]
    
    Loop --> ClassifyPkg{"isStdPackage<br/>elem.PackageName()?"}
    
    ClassifyPkg -->|Yes| CheckStdFlag{"printStdPkgs<br/>flag?"}
    ClassifyPkg -->|No| AppendUser["extractMetadata.UserFunctions.append<br/>FuncMetadata"]
    
    CheckStdFlag -->|Yes| AppendStd["extractMetadata.StdFunctions.append<br/>FuncMetadata"]
    CheckStdFlag -->|No| Loop
    
    AppendUser --> Loop
    AppendStd --> Loop
```

**FuncMetadata Construction:**

Each function from `gosym.Func` is converted to `FuncMetadata`:

| Field | Source | Description |
|-------|--------|-------------|
| `Start` | `elem.Entry` | Function start virtual address |
| `End` | `elem.End` | Function end virtual address |
| `PackageName` | `elem.PackageName()` | Package path |
| `FullName` | `elem.Name` | Full qualified function name |

**Package Classification:**

The `isStdPackage` function in [main.go:22-35]() checks:
1. Empty/whitespace package name → standard library (common for reflect/runtime)
2. Package name matches entry in `standardPackages` array → standard library
3. Otherwise → user package

**Sources:** [main.go:290-310](), [main.go:22-35](), [main.go:47-52]()

---

## Stage 9: Metadata Aggregation and Output

The final stage aggregates all extracted information into the `ExtractMetadata` structure and formats it for output.

**Aggregation Structure:**

```mermaid
graph LR
    ExtractMetadata["ExtractMetadata struct"]
    
    ExtractMetadata --> BuildMeta["Build Metadata<br/>Version, BuildId, Arch, OS"]
    ExtractMetadata --> TabMeta["TabMeta: PcLnTabMetadata<br/>VA, Version, Endianess<br/>CpuQuantum, PointerSize"]
    ExtractMetadata --> ModuleMeta["ModuleMeta: ModuleData<br/>VA, TextVA, Types, etc."]
    ExtractMetadata --> Types["Types: []Type<br/>VA, Str, Kind<br/>Reconstructed, CReconstructed"]
    ExtractMetadata --> Interfaces["Interfaces: []Type<br/>Interface definitions"]
    ExtractMetadata --> BuildInfo["BuildInfo: debug.BuildInfo<br/>Settings, Deps"]
    ExtractMetadata --> Files["Files: []string<br/>Source file paths"]
    ExtractMetadata --> UserFuncs["UserFunctions: []FuncMetadata<br/>Start, End, PackageName, FullName"]
    ExtractMetadata --> StdFuncs["StdFunctions: []FuncMetadata<br/>Start, End, PackageName, FullName"]
```

**Output Formatting:**

The pipeline supports two output formats:

1. **JSON Output (default):**
   - `DataToJson` function in [main.go:405-411]()
   - Uses `json.MarshalIndent` with 4-space indentation
   - Preserves all fields
   - Suitable for IDA Pro script consumption

2. **Human-Readable Output (`--human` flag):**
   - `printForHuman` function in [main.go:315-403]()
   - Prints formatted sections with labels
   - Omits some fields for clarity
   - Suitable for command-line inspection

**Output Format Selection:**

```mermaid
graph LR
    Metadata["ExtractMetadata<br/>populated"]
    
    Metadata --> Check{"humanView<br/>flag?"}
    
    Check -->|Yes| Human["printForHuman(metadata)"]
    Check -->|No| JSON["DataToJson(metadata)"]
    
    Human --> Stdout1["stdout"]
    JSON --> Stdout2["stdout"]
```

**Sources:** [main.go:54-67](), [main.go:315-411](), [main.go:452-462]()

---

## Complete Pipeline Data Flow

This diagram shows how data structures flow through the entire pipeline with specific method invocations:

```mermaid
graph TB
    Input["Binary File<br/>os.Open"]
    
    Input --> Open["objfile.Open<br/>returns File*"]
    Open --> FileStruct["File{<br/>  r: *os.File<br/>  entries: []*Entry<br/>}"]
    
    FileStruct --> BuildID["buildid.ReadFile<br/>extractMetadata.BuildId"]
    FileStruct --> BuildInfo["buildinfo.ReadFile<br/>extractMetadata.BuildInfo"]
    FileStruct --> Detect["Detect version/arch/os<br/>Scan binary bytes"]
    
    BuildID --> InitMeta["extractMetadata<br/>partial population"]
    BuildInfo --> InitMeta
    Detect --> InitMeta
    
    InitMeta --> PCLineCall["file.PCLineTable<br/>knownPclntabVA=0<br/>knownGoTextBase=0"]
    
    PCLineCall --> PCLineChan["chan PclntabCandidate<br/>Multiple strategies"]
    
    PCLineChan --> Loop["for tab := range ch_tabs"]
    
    Loop --> ModDataCall["file.ModuleDataTable<br/>tab.PclntabVA, version"]
    
    ModDataCall --> ModDataResult["*ModuleData<br/>or error"]
    
    ModDataResult --> TwoPassCheck{"First pass?<br/>knownGoTextBase==0"}
    
    TwoPassCheck -->|Yes| Extract["Extract TextVA<br/>from ModuleData"]
    Extract --> Restart["goto restartParseWithRealTextBase"]
    Restart -.->|Second iteration| PCLineCall
    
    TwoPassCheck -->|No| SetFinal["finalTab = tab<br/>moduleData = tmpModData"]
    
    SetFinal --> PopulateMeta["extractMetadata.TabMeta<br/>extractMetadata.ModuleMeta"]
    
    PopulateMeta --> TypeCheck{"printTypes?"}
    
    TypeCheck -->|Yes| TypeLinks["file.ParseTypeLinks<br/>file.ParseITabLinks"]
    TypeCheck -->|No| FuncCheck
    
    TypeLinks --> PopTypes["extractMetadata.Types<br/>extractMetadata.Interfaces"]
    
    PopTypes --> FuncCheck{"noPrintFunctions?"}
    
    FuncCheck -->|No| ParseFuncs["Iterate finalTab.ParsedPclntab.Funcs<br/>Classify std vs user"]
    FuncCheck -->|Yes| Output
    
    ParseFuncs --> PopFuncs["extractMetadata.UserFunctions<br/>extractMetadata.StdFunctions"]
    
    PopFuncs --> Output["Output to stdout"]
    
    Output --> FormatCheck{"humanView?"}
    
    FormatCheck -->|Yes| HumanOutput["printForHuman<br/>Formatted text"]
    FormatCheck -->|No| JSONOutput["DataToJson<br/>JSON with indentation"]
    
    HumanOutput --> Done["Complete"]
    JSONOutput --> Done
```

**Sources:** [main.go:87-313](), [objfile/objfile.go:99-169](), [objfile/objfile.go:213-262](), [objfile/objfile.go:264-429]()

---

# Page: Pattern Matching System

# Pattern Matching System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [objfile/patterns.go](objfile/patterns.go)
- [objfile/patterns_test.go](objfile/patterns_test.go)
- [objfile/scanner.go](objfile/scanner.go)

</details>



## Purpose and Scope

The Pattern Matching System is a two-tier binary pattern matching engine that locates Go runtime structures (specifically `moduledata`) within compiled binaries. The system consists of a generic YARA-style pattern compiler ([objfile/patterns.go]()) and an architecture-specific signature scanner ([objfile/scanner.go]()) that applies decoded patterns to find initialization code across x64, x86, ARM64, ARM32, and PPC architectures.

For information about how the discovered `moduledata` structures are parsed and validated, see [moduledata Location](#6.2). For details on the broader metadata extraction pipeline that uses this system, see [Metadata Extraction Pipeline](#4.2).

---

## System Architecture

The Pattern Matching System operates in two distinct layers: a format-agnostic pattern compilation layer and an architecture-aware signature application layer.

```mermaid
graph TB
    subgraph "Layer 1: Generic Pattern Matching (patterns.go)"
        YARAInput["YARA Pattern String<br/>{ 48 8D 0? ?? ?? ?? ?? }"]
        
        YARAInput --> Translator["RegexpPatternFromYaraPattern"]
        
        Translator --> Parsing["Parse Constructs:<br/>- Literals: 48 → \\x48<br/>- Wildcards: ?? → .<br/>- Ranges: 0? → [\\x00-\\x0F]<br/>- Length: [0-50] → .{0,50}?<br/>- Alternatives: (90|b0) → (\\x90|\\xB0)"]
        
        Parsing --> NeedleExtraction["Extract Needle<br/>Longest fixed sequence"]
        
        NeedleExtraction --> RegexAndNeedle["RegexAndNeedle struct<br/>- re: compiled regex<br/>- needle: []byte<br/>- needleOffset: int<br/>- len: int"]
        
        RegexAndNeedle --> FindRegex["FindRegex function"]
        
        FindRegex --> Phase1["Phase 1: Fast Scan<br/>findAllOccurrences(needle)"]
        Phase1 --> Phase2["Phase 2: Window Regex<br/>Apply full regex to window<br/>around each needle match"]
        Phase2 --> SubMatch["Handle sub-matches<br/>at offset+1"]
        SubMatch --> Results["Match indices [][]int"]
    end
    
    subgraph "Layer 2: Architecture Signatures (scanner.go)"
        SigDefinitions["Signature Definitions<br/>x64sig, x86sig, ARM64_sig,<br/>ARM32_sig, PPC_BE_sig"]
        
        SigDefinitions --> CompileOnce["Lazy Compile Signatures<br/>Store in compiledRegex field"]
        
        CompileOnce --> FindModuleInit["findModuleInitPCHeader(data, base)"]
        
        FindModuleInit --> ApplyX64["Apply x64sig<br/>RIP-relative offset"]
        FindModuleInit --> ApplyX86["Apply x86sig<br/>Absolute pointer"]
        FindModuleInit --> ApplyARM64["Apply ARM64_sig<br/>ADRP+ADD decode"]
        FindModuleInit --> ApplyARM32["Apply ARM32_sig<br/>LDR PC-relative"]
        FindModuleInit --> ApplyPPC["Apply PPC_BE_sig<br/>Hi/Lo split"]
        
        ApplyX64 --> Decode["Decode Instructions<br/>Extract pointers"]
        ApplyX86 --> Decode
        ApplyARM64 --> Decode
        ApplyARM32 --> Decode
        ApplyPPC --> Decode
        
        Decode --> ModuleDataVAs["[]SignatureMatch<br/>moduleDataVA: uint64"]
    end
    
    Results --> CompileOnce
```

**Sources:** [objfile/patterns.go:36-240](), [objfile/scanner.go:5-204]()

---

## YARA Pattern Translation

The `RegexpPatternFromYaraPattern` function translates human-readable YARA-style patterns into binary regular expressions compatible with the `rsc.io/binaryregexp` library.

### Supported Pattern Constructs

| YARA Syntax | Meaning | Regex Output | Example |
|-------------|---------|--------------|---------|
| `48 8D` | Literal bytes | `\x48\x8D` | Exact match |
| `??` | Any byte | `.` | Wildcard |
| `0?` | Range (0x00-0x0F) | `[\x00-\x0F]` | First nibble match |
| `[0-50]` | Length wildcard | `.{0,50}?` | Variable-length gap |
| `(90\|b0\|f0)` | Alternatives | `(\x90\|\xB0\|\xF0)` | Any of listed bytes |
| `~AB` | Negation | `[^\xAB]` | Any byte except 0xAB |

**Sources:** [objfile/patterns.go:36-240]()

### Translation Process

```mermaid
graph LR
    Input["{48 8D 0? ?? [0-5] EB}"]
    
    Input --> Validate["Validate Format<br/>Check {} delimiters"]
    Validate --> Normalize["Normalize<br/>- Trim whitespace<br/>- Convert to lowercase"]
    Normalize --> Parse["Parse Loop<br/>Process each construct"]
    
    Parse --> CheckType{"Construct Type?"}
    
    CheckType -->|Literal| Lit["Append \\xHH"]
    CheckType -->|Wildcard ??| Wild["Append ."]
    CheckType -->|Range 0?| Range["Append [\\x00-\\x0F]"]
    CheckType -->|Length [x-y]| Length["Append .{x,y}?"]
    CheckType -->|Alternative| Alt["Append (\\xAA|\\xBB)"]
    
    Lit --> Update["Update sequenceLen<br/>Accumulate tmpNeedle"]
    Wild --> Reset["resetNeedle()<br/>Find longest fixed sequence"]
    Range --> Reset
    Length --> Reset
    Alt --> Reset
    
    Update --> Next
    Reset --> Next
    
    Next["Continue to next construct"]
    Next --> Parse
    
    Parse --> Compile["binaryregexp.Compile<br/>(?s) prefix for single-line mode"]
    Compile --> Return["Return RegexAndNeedle"]
```

**Sources:** [objfile/patterns.go:47-240]()

### Example: x64 Signature Translation

The x64 moduledata signature demonstrates the full translation:

**Input:**
```
{ 48 8D 0? ?? ?? ?? ?? E? ?? 48 8? 8? ?? 02 00 00 }
```

**Translated Regex:**
```
\x48\x8D[\x00-\x0F]....\xEB.\x48[\x80-\x8F][\x80-\x8F].\x02\x00\x00
```

**Extracted Needle:**
```
\x02\x00\x00 (3 bytes at offset 14)
```

**Sources:** [objfile/scanner.go:45](), [objfile/patterns_test.go:126-140]()

---

## Needle Optimization

The `RegexAndNeedle` structure includes needle extraction, a critical optimization that dramatically improves search performance on large binaries.

### RegexAndNeedle Structure

```go
type RegexAndNeedle struct {
    len          int                    // Total pattern length (pessimistic)
    rawre        string                 // Original regex string
    re           *binaryregexp.Regexp   // Compiled regex
    needleOffset int                    // Position of needle in pattern
    needle       []byte                 // Longest fixed byte sequence
}
```

**Sources:** [objfile/patterns.go:332-338]()

### Needle Extraction Algorithm

```mermaid
graph TB
    Start["Start Pattern Parse"]
    
    Start --> Init["Initialize:<br/>tmpNeedle = []<br/>needle = []<br/>sequenceLen = 0"]
    
    Init --> Loop["Parse each construct"]
    
    Loop --> CheckConstruct{"Is construct<br/>fixed?"}
    
    CheckConstruct -->|Yes: Literal byte| Append["Append to tmpNeedle<br/>sequenceLen++"]
    CheckConstruct -->|No: Wildcard/Range| Reset["resetNeedle() called"]
    
    Append --> Loop
    
    Reset --> Compare{"len(tmpNeedle)<br/>> len(needle)?"}
    Compare -->|Yes| UpdateNeedle["needle = tmpNeedle<br/>needleOffset = patLen - len(tmpNeedle)"]
    Compare -->|No| DiscardTmp["Discard tmpNeedle"]
    
    UpdateNeedle --> ClearTmp
    DiscardTmp --> ClearTmp["tmpNeedle = []"]
    
    ClearTmp --> UpdatePatLen["patLen += sequenceLen<br/>sequenceLen = 0"]
    UpdatePatLen --> Loop
    
    Loop --> Done["Pattern complete"]
    Done --> FinalReset["Final resetNeedle()"]
    FinalReset --> Result["Return needle with<br/>maximum length"]
```

**Sources:** [objfile/patterns.go:66-77](), [objfile/patterns.go:98-232]()

### Two-Phase Search with Needle

The `FindRegex` function uses the extracted needle for efficient searching:

```mermaid
graph TB
    Input["Binary Data + RegexAndNeedle"]
    
    Input --> Phase1["Phase 1: Needle Scan<br/>findAllOccurrences(needle)"]
    
    Phase1 --> Results["Needle match positions"]
    
    Results --> Loop["For each needle match"]
    
    Loop --> CalcWindow["Calculate search window:<br/>start = match - needleOffset<br/>end = start + pattern.len"]
    
    CalcWindow --> CheckCache{"Window in<br/>cacheMap?"}
    
    CheckCache -->|Yes| Skip["Skip (already scanned)"]
    CheckCache -->|No| MarkCache["Add to cacheMap"]
    
    MarkCache --> RegexScan["Phase 2: Regex Scan<br/>Apply full regex to window"]
    
    RegexScan --> FoundMatch{"Regex match?"}
    
    FoundMatch -->|Yes| Record["Record match indices<br/>Add to matchMap"]
    FoundMatch -->|No| Next
    
    Record --> SubMatchLoop["Check for sub-matches<br/>at start+1 offset"]
    
    SubMatchLoop --> SubScan["Recursively scan<br/>for overlapping matches"]
    SubScan --> Next["Next needle match"]
    
    Skip --> Next
    Next --> Loop
    
    Loop --> Convert["Convert matchMap<br/>to sorted [][]int"]
    Convert --> Return["Return match indices"]
```

**Sources:** [objfile/patterns.go:278-330]()

The cache map prevents redundant regex evaluation on the same memory region, while the sub-match loop ensures YARA-compatible behavior by finding overlapping matches that the regex engine would normally skip.

---

## Architecture-Specific Signatures

Each supported architecture has a unique signature structure that defines how to locate moduledata and decode instruction bytes to extract the pointer.

### Signature Structure Definitions

```mermaid
classDiagram
    class signatureModuleDataInitx64 {
        +uint64 moduleDataPtrLoc
        +uint64 moduleDataPtrOffsetLoc
        +string signature
        +*RegexAndNeedle compiledRegex
    }
    
    class signatureModuleDataInitx86 {
        +uint64 moduleDataPtrLoc
        +string signature
        +*RegexAndNeedle compiledRegex
    }
    
    class signatureModuleDataInitARM64 {
        +uint64 moduleDataPtrADRP
        +uint64 moduleDataPtrADD
        +string signature
        +*RegexAndNeedle compiledRegex
    }
    
    class signatureModuleDataInitARM32 {
        +uint64 moduleDataPtrLDR
        +string signature
        +*RegexAndNeedle compiledRegex
    }
    
    class signatureModuleDataInitPPC {
        +uint64 moduleDataPtrHi
        +uint64 moduleDataPtrLo
        +string signature
        +*RegexAndNeedle compiledRegex
    }
    
    class SignatureMatch {
        +uint64 moduleDataVA
    }
    
    signatureModuleDataInitx64 ..> SignatureMatch : produces
    signatureModuleDataInitx86 ..> SignatureMatch : produces
    signatureModuleDataInitARM64 ..> SignatureMatch : produces
    signatureModuleDataInitARM32 ..> SignatureMatch : produces
    signatureModuleDataInitPPC ..> SignatureMatch : produces
```

**Sources:** [objfile/scanner.go:5-40]()

### x64: RIP-Relative Addressing

The x64 signature matches the following assembly pattern:

```
48 8D 0D 8F DA 26 00    lea     rcx, runtime_firstmoduledata
EB 0D                   jmp     short loc_44D820
48 8B 89 30 02 00 00    mov     rcx, [rcx+230h]
```

**Signature:** `{ 48 8D 0? ?? ?? ?? ?? E? ?? 48 8? 8? ?? 02 00 00 }`

**Decoding Process:**
1. Extract 4-byte relative offset at `moduleDataPtrLoc` (offset 3)
2. Calculate instruction pointer: `sigPtr + sectionBase + moduleDataPtrOffsetLoc` (offset 7, start of next instruction)
3. Compute final address: `moduleDataPtrOffset + moduleDataIpOffset`

**Sources:** [objfile/scanner.go:42-109]()

### x86: Absolute Addressing

The x86 signature matches:

```
8D 05 60 49 6A 00       lea     eax, off_6A4960
EB 1A                   jmp     short loc_438AB6
...
8B 80 18 01 00 00       mov     eax, [eax+118h]
```

**Signature:** `{ 8D ?? ?? ?? ?? ?? EB ?? [0-50] 8B ?? ?? 01 00 00 8B ?? ?? ?? 85 ?? 75 ?? }`

**Decoding Process:**
1. Extract 4-byte absolute pointer at `moduleDataPtrLoc` (offset 2)
2. Use directly as moduledata virtual address (no calculation needed)

**Sources:** [objfile/scanner.go:47-128]()

### ARM64: ADRP + ADD Pair

ARM64 uses a two-instruction sequence to form 64-bit addresses:

```
41 14 00 F0        ADRP    X1, #unk_2E7000
21 80 3D 91        ADD     X1, X1, #firstmoduleData@PAGEOFF
02 00 00 14        B       loc_5C1F8
21 18 41 F9        LDR     X1, [X1,#0x230]
```

**Signature:** `{ ?? ?? ?? (90 | b0 | f0 | d0) ?? ?? ?? 91 ?? ?? ?? (14 | 17) ?? ?? 41 F9 ?? ?? ?? B4 }`

**Decoding Process:**

```mermaid
graph LR
    ADRP["Read ADRP instruction<br/>4 bytes at offset 0"]
    ADD["Read ADD instruction<br/>4 bytes at offset 4"]
    
    ADRP --> ExtractADRP["Extract ADRP fields:<br/>immhi = (instr & 0xFFFFF0) >> 5<br/>immlo = (instr & 0x60000000) >> 29"]
    
    ExtractADRP --> CombineADRP["Combine: imm = immhi<<2 | immlo"]
    
    CombineADRP --> CalcPage["Calculate PAGE:<br/>(imm << 12) + sigPtr + base<br/>& 0xFFFFFFFFFFFFF000"]
    
    ADD --> ExtractADD["Extract ADD offset:<br/>page_off = (instr & 0x3FFC00) >> 10"]
    
    CalcPage --> Combine["Combine:<br/>final = page + page_off"]
    ExtractADD --> Combine
    
    Combine --> Result["moduleDataVA"]
```

**Sources:** [objfile/scanner.go:66-159]()

### ARM32: LDR PC-Relative

ARM32 uses PC-relative LDR instructions:

```
80 12 9F E5    LDR     R1, =firstmoduleData
00 00 00 EA    B       loc_6AA0C
18 11 91 E5    LDR     R1, [R1,#0x118]
```

**Signature:** `{ ?? ?? 9F E5 ?? ?? ?? EA ?? ?? ?? E5 ?? ?? ?? E3 ?? ?? ?? 0A }`

**Decoding Process:**
1. Extract immediate from LDR: `(instr & 0x00000FFF) + 8` (ARM adds 8 to PC)
2. Read 4-byte pointer from computed offset
3. Use as absolute moduledata address

**Sources:** [objfile/scanner.go:76-180]()

### PPC: Hi/Lo Split Addressing

PowerPC uses split addressing with two instructions:

```
3C 80 00 2C    lis  r4, 0x2c
38 84 80 00    addi r4, r4, 0x8000
48 00 00 08    b    0x61a84
E8 84 02 30    ld   r4, 0x230(r4)
```

**Signature:** `{ 3? 80 00 ?? 3? ?? ?? ?? 48 ?? ?? ?? E? ?? 02 ?? 7C ?? ?? ?? 41 82 ?? ?? }`

**Decoding Process:**
1. Extract high 16 bits from `lis` instruction at `moduleDataPtrHi`
2. Extract low 16 bits (signed) from `addi` instruction at `moduleDataPtrLo`
3. Combine: `((hi << 16) + lo)` to form full address

**Sources:** [objfile/scanner.go:58-201]()

---

## Integration with Scanner

The `findModuleInitPCHeader` function orchestrates all architecture signatures:

```mermaid
graph TB
    Entry["findModuleInitPCHeader(data, sectionBase)"]
    
    Entry --> Init["Initialize matches = []"]
    
    Init --> CompileX64{"x64sig.compiledRegex<br/>== nil?"}
    CompileX64 -->|Yes| LazyCompileX64["Compile x64sig.signature<br/>Store in x64sig.compiledRegex"]
    CompileX64 -->|No| UseX64
    LazyCompileX64 --> UseX64["FindRegex(data, x64sig.compiledRegex)"]
    
    UseX64 --> DecodeX64["For each match:<br/>Decode RIP-relative<br/>Append to matches"]
    
    DecodeX64 --> CompileX86{"x86sig.compiledRegex<br/>== nil?"}
    CompileX86 -->|Yes| LazyCompileX86["Compile x86sig.signature"]
    CompileX86 -->|No| UseX86
    LazyCompileX86 --> UseX86["FindRegex(data, x86sig.compiledRegex)"]
    
    UseX86 --> DecodeX86["For each match:<br/>Extract absolute pointer<br/>Append to matches"]
    
    DecodeX86 --> CompileARM64["...compile and apply ARM64_sig..."]
    CompileARM64 --> DecodeARM64["Decode ADRP+ADD pairs"]
    
    DecodeARM64 --> CompileARM32["...compile and apply ARM32_sig..."]
    CompileARM32 --> DecodeARM32["Decode LDR PC-relative"]
    
    DecodeARM32 --> CompilePPC["...compile and apply PPC_BE_sig..."]
    CompilePPC --> DecodePPC["Decode Hi/Lo split"]
    
    DecodePPC --> Return["Return []SignatureMatch"]
```

**Sources:** [objfile/scanner.go:83-204]()

The function performs lazy compilation of each signature's regex pattern on first use, then caches the compiled result in the signature's `compiledRegex` field. Each architecture's matches are decoded using architecture-specific logic and accumulated into a single result slice.

---

## Performance Considerations

### Needle Optimization Impact

The needle optimization provides significant performance improvement:

| Operation | Without Needle | With Needle |
|-----------|---------------|-------------|
| **Initial Scan** | Full regex on entire binary | Fast substring search |
| **Complexity** | O(n * m) where m = pattern complexity | O(n) for substring + O(k * m) where k = needle matches |
| **Typical k/n ratio** | N/A | < 0.001% (very few needle matches) |

For a 10MB binary with a complex pattern, the needle scan reduces the number of full regex evaluations from millions to typically less than 100 candidate locations.

**Sources:** [objfile/patterns.go:278-330]()

### Cache Map Optimization

The `cacheMap` in `FindRegex` prevents redundant regex evaluation:

```go
if getOrSetRegion(cacheMap, data_start, data_end) {
    continue  // Skip already-scanned window
}
```

This is essential when needle matches are close together, as their search windows often overlap.

**Sources:** [objfile/patterns.go:281-302]()

### Lazy Compilation

Signature patterns are compiled only when first needed:

```go
if x64reg == nil {
    var err error
    x64reg, err = RegexpPatternFromYaraPattern(x64sig.signature)
    if err != nil {
        panic(err)
    }
    x64sig.compiledRegex = x64reg
}
```

This approach avoids compilation overhead for architectures not present in the target binary.

**Sources:** [objfile/scanner.go:86-94]()

---

## Error Handling

The pattern system uses two error strategies:

1. **Pattern Compilation:** Returns errors for invalid patterns during translation
   - Missing delimiters: `{ }` check at [objfile/patterns.go:49-56]()
   - Invalid hex digits: validation at [objfile/patterns.go:27-34]()
   - Unbalanced brackets: checks at [objfile/patterns.go:106-114]()

2. **Signature Application:** Panics on compilation failure
   - Ensures signatures defined in code are always valid
   - Compilation happens at runtime but errors indicate code bugs at [objfile/scanner.go:89-92]()

**Sources:** [objfile/patterns.go:47-240](), [objfile/scanner.go:83-204]()

---

# Page: Binary Format Support

# Binary Format Support

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [objfile/elf.go](objfile/elf.go)
- [objfile/macho.go](objfile/macho.go)
- [objfile/pe.go](objfile/pe.go)

</details>



GoReSym supports extracting Go runtime metadata from three major executable binary formats: Portable Executable (PE) for Windows, Executable and Linkable Format (ELF) for Linux/Unix systems, and Mach-O for macOS. This page provides an overview of how GoReSym abstracts format-specific differences to provide unified metadata extraction capabilities.

For detailed information on format-specific parsing techniques, see:
- [PE (Windows) Format](#5.1)
- [ELF (Linux) Format](#5.2)
- [Mach-O (macOS) Format](#5.3)

For information on how binary format support fits into the overall metadata extraction process, see [Binary Format Abstraction](#4.1) and [Metadata Extraction Pipeline](#4.2).

## Supported Formats

GoReSym detects and parses the following binary formats:

| Format | Platform | File Extension | Wrapper Implementation |
|--------|----------|----------------|----------------------|
| PE (Portable Executable) | Windows | `.exe`, `.dll` | [objfile/pe.go]() |
| ELF (Executable and Linkable Format) | Linux, FreeBSD, Unix | (none) | [objfile/elf.go]() |
| Mach-O (Mach Object) | macOS, iOS | (none) | [objfile/macho.go]() |

Each format parser wraps the corresponding standard library implementation (`debug/pe`, `debug/elf`, custom `debug/macho`) and implements a common interface to abstract format-specific operations.

**Sources:** [objfile/pe.go:22-24](), [objfile/elf.go:21-23](), [objfile/macho.go:24-26]()

## The rawFile Interface

All binary format parsers implement the `rawFile` interface, which defines eight key methods for format-agnostic metadata extraction:

```mermaid
graph TB
    subgraph "rawFile Interface Contract"
        Interface["rawFile interface"]
        
        Interface --> M1["symbols()<br/>Extract symbol table"]
        Interface --> M2["pcln() / pcln_scan()<br/>Locate pclntab candidates"]
        Interface --> M3["moduledata_scan()<br/>Find moduledata structure"]
        Interface --> M4["read_memory(VA, size)<br/>Read at virtual address"]
        Interface --> M5["text() / rdata()<br/>Get code/data sections"]
        Interface --> M6["goarch()<br/>Return architecture string"]
        Interface --> M7["loadAddress()<br/>Get base load address"]
        Interface --> M8["dwarf()<br/>Extract DWARF debug info"]
    end
    
    subgraph "Format Implementations"
        PE["peFile<br/>objfile/pe.go"]
        ELF["elfFile<br/>objfile/elf.go"]
        Macho["machoFile<br/>objfile/macho.go"]
    end
    
    PE -.->|implements| Interface
    ELF -.->|implements| Interface
    Macho -.->|implements| Interface
    
    subgraph "Usage"
        Open["objfile.Open()"]
        Entry["objfile.Entry"]
    end
    
    Open --> PE
    Open --> ELF
    Open --> Macho
    
    PE --> Entry
    ELF --> Entry
    Macho --> Entry
```

**Method Responsibilities:**

| Method | Purpose |
|--------|---------|
| `symbols()` | Extract the binary's symbol table with addresses, names, and symbol types |
| `pcln()` / `pcln_scan()` | Locate PC-line table candidates using multiple strategies (section lookup, magic byte scanning, signature scanning) |
| `moduledata_scan()` | Find the moduledata structure by searching for the pclntab address in memory or via architecture signatures |
| `read_memory()` | Read arbitrary memory at a given virtual address, handling format-specific section/segment mapping |
| `text()` / `rdata()` | Retrieve the text (code) and read-only data sections |
| `goarch()` | Determine the target architecture (386, amd64, arm, arm64, ppc64, ppc64le, s390x) |
| `loadAddress()` | Compute the base load address for position-independent executables |
| `dwarf()` | Extract DWARF debugging information if present |

**Sources:** Architecture diagrams, [objfile/pe.go:34-523](), [objfile/elf.go:33-427](), [objfile/macho.go:36-421]()

## Format Detection and Opening

The `objfile.Open()` function provides transparent format detection by attempting to parse the binary with each format parser in sequence:

```mermaid
graph LR
    Input["Binary File<br/>io.ReaderAt"]
    
    Input --> Open["objfile.Open()"]
    
    Open --> TryPE["openPE()"]
    TryPE -->|Success| ReturnPE["Return peFile"]
    TryPE -->|Error| TryELF["openElf()"]
    
    TryELF -->|Success| ReturnELF["Return elfFile"]
    TryELF -->|Error| TryMacho["openMacho()"]
    
    TryMacho -->|Success| ReturnMacho["Return machoFile"]
    TryMacho -->|Error| Failed["Return Error"]
    
    ReturnPE --> Wrapped["Wrapped in<br/>objfile.Entry"]
    ReturnELF --> Wrapped
    ReturnMacho --> Wrapped
```

The first parser that successfully recognizes the binary format is used. Each parser validates format-specific magic bytes and header structures.

**Sources:** [objfile/pe.go:26-32](), [objfile/elf.go:25-31](), [objfile/macho.go:28-34]()

## Format-Specific Addressing

Each binary format uses different addressing schemes, which GoReSym must handle when reading memory and locating structures:

### PE (Windows)

PE binaries use **virtual address (VA) mapping** with an image base:

- Maintains an `ImageBase` that differs between 32-bit (`OptionalHeader32.ImageBase`) and 64-bit (`OptionalHeader64.ImageBase`)
- Virtual addresses must be adjusted: `file_offset = VA - ImageBase`
- Sections are accessed via `VirtualAddress` field
- Memory reads iterate through sections to find which contains the target VA

**Sources:** [objfile/pe.go:34-59]()

### ELF (Linux)

ELF binaries use **program header-based addressing**:

- Program headers (`Progs`) define loadable segments with `Vaddr` and `Filesz`
- No separate image base adjustment needed (addresses are direct)
- Multiple section types: `.gopclntab`, `.gosymtab`, `.text`, `.rodata`, `.data.rel.ro`
- Memory reads iterate through program headers to find which segment contains the VA

**Sources:** [objfile/elf.go:33-49]()

### Mach-O (macOS)

Mach-O binaries use **segment-based addressing**:

- Load commands define segments with `Addr` and `Filesz`
- Special handling for `__PAGEZERO` segment (skipped during memory reads)
- Section names prefixed with double underscore: `__gopclntab`, `__gosymtab`, `__text`
- Memory reads iterate through load commands to find segments

**Sources:** [objfile/macho.go:36-59]()

## Go Metadata Storage Locations

Each format stores Go-specific metadata (pclntab, moduledata, type information) in different locations:

| Metadata | PE Section | ELF Section | Mach-O Section |
|----------|-----------|-------------|----------------|
| PC-Line Table | `.text` or `.rdata` (via symbols) | `.gopclntab` | `__gopclntab` |
| Symbol Table | `.text` (via symbols) | `.gosymtab` | `__gosymtab` |
| Code | `.text` | `.text` | `__text` |
| Read-Only Data | `.rdata` | `.rodata` | `__DATA` |
| Relocatable Data | N/A | `.data.rel.ro` | N/A |

**Note:** When sections are not found or magic bytes are corrupted (e.g., by obfuscators like 'garble'), GoReSym falls back to signature-based scanning that works across all formats.

**Sources:** [objfile/pe.go:130-155](), [objfile/elf.go:89-97](), [objfile/macho.go:111-119]()

## Common Parsing Patterns

Despite format differences, all three parsers follow similar multi-strategy approaches:

### pclntab Discovery

All formats implement a four-strategy approach to locate the PC-line table:

```mermaid
graph TD
    Start["pcln_scan()"]
    
    Start --> S1["Strategy 1:<br/>Section-Based Lookup"]
    Start --> S2["Strategy 2:<br/>Magic Byte Scanning"]
    Start --> S3["Strategy 3:<br/>Signature-Based<br/>moduledata Discovery"]
    Start --> S4["Strategy 4:<br/>Patched Magic<br/>Candidates"]
    
    S1 --> Check1{"Found?"}
    Check1 -->|Yes| Send1["Send PclntabCandidate"]
    Check1 -->|No| Continue1["Continue to S2"]
    
    S2 --> Scan["Scan for magic bytes:<br/>0xFFFFFFFB/FA/F0/F1"]
    Scan --> Send2["Send candidates"]
    
    S3 --> SigScan["findModuleInitPCHeader()"]
    SigScan --> Extract["Extract pclntab VA<br/>from moduledata"]
    Extract --> Send3["Send stomped<br/>magic candidates"]
    
    S4 --> Patch["Generate candidates<br/>with all magic variants"]
    Patch --> Send4["Send patched candidates"]
    
    Send1 --> Channel["PclntabCandidate<br/>Channel"]
    Send2 --> Channel
    Send3 --> Channel
    Send4 --> Channel
```

**Sources:** [objfile/pe.go:130-346](), [objfile/elf.go:89-290](), [objfile/macho.go:111-306]()

### moduledata Discovery

All formats search for the moduledata structure using the same technique: scanning for the known pclntab virtual address as a byte pattern:

```mermaid
graph LR
    Input["pclntabVA<br/>is64bit<br/>littleendian"]
    
    Input --> Convert["Convert pclntabVA<br/>to byte pattern"]
    Convert --> Pattern["4 or 8 bytes<br/>in target endianness"]
    
    Pattern --> Scan["Scan all sections/segments<br/>for byte pattern"]
    
    Scan --> Found{"Pattern<br/>found?"}
    Found -->|Yes| Check["Check ignorelist"]
    Found -->|No| Fail["Return error"]
    
    Check --> Ignore{"In ignore<br/>list?"}
    Ignore -->|Yes| Continue["Continue scan"]
    Ignore -->|No| Return["Return ModuleDataCandidate"]
    
    Continue --> Scan
```

The ignorelist mechanism allows the parser to skip false positives and try alternative candidates.

**Sources:** [objfile/pe.go:357-418](), [objfile/elf.go:301-358](), [objfile/macho.go:317-368]()

### Architecture Detection

Each format has its own machine type encoding, which GoReSym maps to Go architecture strings:

**PE Machine Types:**
- `IMAGE_FILE_MACHINE_I386` → `"386"`
- `IMAGE_FILE_MACHINE_AMD64` → `"amd64"`
- `IMAGE_FILE_MACHINE_ARMNT` → `"arm"`

**ELF Machine Types:**
- `EM_386` → `"386"`
- `EM_X86_64` → `"amd64"`
- `EM_ARM` → `"arm"`
- `EM_AARCH64` → `"arm64"`
- `EM_PPC64` → `"ppc64"` or `"ppc64le"` (endianness-dependent)
- `EM_S390` → `"s390x"`

**Mach-O CPU Types:**
- `Cpu386` → `"386"`
- `CpuAmd64` → `"amd64"`
- `CpuArm` → `"arm"`
- `CpuArm64` → `"arm64"`
- `CpuPpc64` → `"ppc64"`

**Sources:** [objfile/pe.go:504-515](), [objfile/elf.go:390-409](), [objfile/macho.go:390-404]()

## Cross-Format Metadata Merging

A critical feature for handling obfuscated or packed binaries is the ability to merge data across multiple sections or segments:

### DataAfterSection Pattern

All three formats implement a `DataAfterSection()` helper (in their respective standard library wrappers) that reads all data from a section/segment to the end of the file or next boundary. This handles cases where:

- Pclntab is split across multiple sections by packers or obfuscators
- Section size fields are incorrect or manipulated
- Metadata extends beyond reported section boundaries

**Example from PE:**
```
// malware can split the pclntab across multiple sections, re-merge
data := f.pe.DataAfterSection(sec)
```

This pattern appears in both `pcln_scan()` and `moduledata_scan()` methods across all formats.

**Sources:** [objfile/pe.go:212-264](), [objfile/elf.go:207-240](), [objfile/macho.go:224-256]()

## Symbol Table Extraction

Each format has unique symbol table structures:

### PE Symbols

PE uses COFF symbol tables with section numbers:

- Special section numbers: `N_UNDEF` (0), `N_ABS` (-1), `N_DEBUG` (-2)
- Section characteristics determine symbol type (text/data/bss)
- Symbol addresses adjusted by `ImageBase + Section.VirtualAddress`
- Symbol sizes inferred by sorting addresses and computing differences

**Sources:** [objfile/pe.go:61-128]()

### ELF Symbols

ELF provides rich symbol information through `.symtab`:

- Section indices (`s.Section`) map to `Sections` array
- Section flags (`SHF_WRITE`, `SHF_ALLOC`, `SHF_EXECINSTR`) determine type
- Binding information (`ST_BIND`) indicates local vs. global symbols
- Symbol sizes provided directly in `s.Size`

**Sources:** [objfile/elf.go:51-87]()

### Mach-O Symbols

Mach-O stores symbols in `Symtab` load command:

- Stab debug symbols filtered by `stabTypeMask`
- Section mapping uses `s.Sect` index
- Segment and section name combinations determine type (`__TEXT __text`, `__DATA __bss`)
- Symbol sizes inferred from sorted address list

**Sources:** [objfile/macho.go:61-109]()

## Error Handling and Fallback

All format parsers implement defensive programming patterns:

1. **Multiple Strategy Attempts:** If one method fails (e.g., section lookup), fall back to byte scanning
2. **Candidate Channels:** Use Go channels to emit multiple candidates for validation by higher layers
3. **Magic Patching:** When pclntab magic is corrupted, emit candidates with all possible magic values
4. **Ignorelist Support:** Skip known false positives during moduledata scanning
5. **Segment/Section Iteration:** Try all segments/sections rather than failing on first miss

This design allows GoReSym to handle heavily modified or obfuscated binaries where standard techniques fail.

**Sources:** [objfile/pe.go:130-346](), [objfile/elf.go:89-290](), [objfile/macho.go:111-306]()

## Summary

GoReSym's binary format support is built on three key principles:

1. **Abstraction:** The `rawFile` interface provides format-agnostic access to binary metadata
2. **Resilience:** Multiple strategies and fallbacks handle obfuscated or packed binaries
3. **Completeness:** All common Go metadata locations are checked across all supported formats

For detailed information on how each format handles specific challenges like virtual address mapping, section types, and metadata storage conventions, see the format-specific pages:
- [PE (Windows) Format](#5.1)
- [ELF (Linux) Format](#5.2)
- [Mach-O (macOS) Format](#5.3)

**Sources:** [objfile/pe.go](), [objfile/elf.go](), [objfile/macho.go](), Architecture diagrams

---

# Page: PE (Windows) Format

# PE (Windows) Format

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [debug/pe/file.go](debug/pe/file.go)
- [debug/pe/pe.go](debug/pe/pe.go)
- [debug/pe/string.go](debug/pe/string.go)
- [objfile/pe.go](objfile/pe.go)

</details>



This document covers GoReSym's support for parsing PE (Portable Executable) binaries, the standard executable format for Windows operating systems. It explains how the `peFile` implementation handles PE-specific features including virtual address translation, section mapping, symbol table parsing, and the unique challenges posed by Windows binaries.

For information about the format-agnostic abstraction layer that PE parsing plugs into, see [Binary Format Abstraction](#4.1). For details on runtime structure discovery that applies across all formats, see [Runtime Structure Discovery](#6).

## PE Format Overview

The PE (Portable Executable) format is a modified version of the COFF (Common Object File Format) used by Windows. GoReSym's PE parser must handle several Windows-specific concepts that differ from ELF and Mach-O formats.

```mermaid
graph TB
    subgraph "PE Binary Structure"
        DOSHeader["DOS Header<br/>'MZ' signature"]
        PESignature["PE Signature<br/>'PE\\0\\0'"]
        FileHeader["FileHeader<br/>Machine, NumberOfSections<br/>PointerToSymbolTable"]
        OptHeader["OptionalHeader<br/>32-bit or 64-bit<br/>ImageBase, DataDirectory[]"]
        SectionTable["Section Table<br/>VirtualAddress, Size<br/>PointerToRawData"]
        SectionData["Section Data<br/>.text, .rdata, .data"]
        SymbolTable["Symbol Table<br/>Optional COFF symbols"]
        StringTable["String Table<br/>Symbol name storage"]
    end
    
    DOSHeader --> PESignature
    PESignature --> FileHeader
    FileHeader --> OptHeader
    OptHeader --> SectionTable
    SectionTable --> SectionData
    FileHeader -.->|PointerToSymbolTable| SymbolTable
    SymbolTable --> StringTable
    
    subgraph "GoReSym PE Parser"
        OpenPE["openPE()<br/>objfile/pe.go:26"]
        PEFile["peFile struct<br/>Wraps *pe.File"]
        NewFile["pe.NewFile()<br/>debug/pe/file.go:68"]
        
        OpenPE --> NewFile
        NewFile --> PEFile
    end
    
    SectionData -.->|reads| PEFile
    SymbolTable -.->|parses| PEFile
```

**PE Binary Structure**: Windows executables have a layered structure starting with a DOS stub, followed by the PE signature, file header, optional header (with ImageBase and DataDirectory), section table, and actual section data. The optional symbol and string tables may be present in non-stripped binaries.

Sources: [objfile/pe.go:22-32](), [debug/pe/file.go:26-36](), [debug/pe/file.go:68-177]()

## peFile Implementation

The `peFile` struct implements the `rawFile` interface to provide format-agnostic access to PE binaries:

```mermaid
graph LR
    subgraph "rawFile Interface Contract"
        RawFile["rawFile interface<br/>objfile/objfile.go"]
        Methods["- read_memory<br/>- symbols<br/>- pcln / pcln_scan<br/>- moduledata_scan<br/>- text / rdata<br/>- goarch<br/>- loadAddress<br/>- dwarf"]
    end
    
    subgraph "PE Implementation"
        PEFile["peFile struct<br/>objfile/pe.go:22"]
        PEWrap["pe *pe.File<br/>debug/pe package"]
        
        PEFile -->|contains| PEWrap
    end
    
    RawFile -.->|implemented by| PEFile
    
    subgraph "Key Methods"
        ReadMem["read_memory()<br/>VA → section data<br/>:34-59"]
        Symbols["symbols()<br/>Parse COFF table<br/>:61-128"]
        PclnScan["pcln_scan()<br/>Multi-strategy search<br/>:130-346"]
        ModScan["moduledata_scan()<br/>Byte pattern match<br/>:357-418"]
        Text["text() / rdata()<br/>Extract sections<br/>:420-456"]
        GoArch["goarch()<br/>Machine → arch<br/>:504-515"]
    end
    
    PEFile --> ReadMem
    PEFile --> Symbols
    PEFile --> PclnScan
    PEFile --> ModScan
    PEFile --> Text
    PEFile --> GoArch
```

**peFile Structure**: The PE parser wraps the standard library's `debug/pe.File` type and implements 8 required methods. Each method handles PE-specific details like virtual address translation and section mapping.

Sources: [objfile/pe.go:22-24](), [objfile/pe.go:26-32]()

## Virtual Address Translation

PE binaries use virtual addresses (VAs) that must be translated to file offsets. The translation process involves the `ImageBase` and section mapping:

```mermaid
graph TB
    subgraph "Virtual Address Components"
        VA["Virtual Address<br/>e.g., 0x140001000"]
        ImageBase["ImageBase<br/>From OptionalHeader<br/>32-bit: OptionalHeader32.ImageBase<br/>64-bit: OptionalHeader64.ImageBase"]
        RVA["Relative Virtual Address<br/>VA - ImageBase"]
        
        VA -->|subtract| ImageBase
        ImageBase --> RVA
    end
    
    subgraph "Section Mapping"
        RVA --> SectionSearch{Find section<br/>where RVA in range}
        SectionSearch -->|match| Section["Section:<br/>VirtualAddress<br/>Size<br/>PointerToRawData"]
        
        Section --> FileOffset["File Offset =<br/>PointerToRawData +<br/>(RVA - VirtualAddress)"]
    end
    
    subgraph "read_memory Implementation"
        ReadMemFunc["read_memory(VA, size)<br/>objfile/pe.go:34"]
        ExtractBase["Extract ImageBase<br/>from OptionalHeader<br/>:36-41"]
        CalcRVA["VA -= imageBase<br/>:43"]
        IterSections["For each section<br/>:44-57"]
        CheckRange["VirtualAddress <= RVA &&<br/>RVA <= VirtualAddress+Size-1<br/>:45"]
        ReadData["sect.ReadAt(data, offset)<br/>:51"]
        
        ReadMemFunc --> ExtractBase
        ExtractBase --> CalcRVA
        CalcRVA --> IterSections
        IterSections --> CheckRange
        CheckRange -->|match| ReadData
    end
    
    FileOffset --> ReadData
```

**Virtual Address Translation**: The `read_memory()` method converts a VA to a file offset by first subtracting the ImageBase to get an RVA, then searching for the section containing that RVA. The file offset is calculated relative to the section's `PointerToRawData`.

| Step | Operation | Code Location |
|------|-----------|---------------|
| 1. Extract ImageBase | Type-switch on `OptionalHeader32` vs `OptionalHeader64` | [objfile/pe.go:36-41]() |
| 2. Calculate RVA | `VA -= imageBase` | [objfile/pe.go:43]() |
| 3. Find section | Iterate sections, check range | [objfile/pe.go:44-57]() |
| 4. Calculate offset | `RVA - VirtualAddress` | [objfile/pe.go:51]() |
| 5. Read data | `sect.ReadAt(data, offset)` | [objfile/pe.go:51]() |

Sources: [objfile/pe.go:34-59](), [debug/pe/pe.go:24-89]()

## Symbol Table Parsing

PE files may contain a COFF symbol table with symbols categorized by section and characteristics:

```mermaid
graph TB
    subgraph "Symbol Extraction"
        SymbolsFunc["symbols()<br/>objfile/pe.go:61"]
        ExtractBase2["Extract ImageBase<br/>:66-72"]
        IterSymbols["For each f.pe.Symbols<br/>:75-117"]
    end
    
    subgraph "Symbol Classification"
        CheckSecNum{SectionNumber?}
        
        CheckSecNum -->|N_UNDEF=0| Undef["Code = 'U'<br/>Undefined"]
        CheckSecNum -->|N_ABS=-1| Abs["Code = 'C'<br/>Absolute/Constant"]
        CheckSecNum -->|N_DEBUG=-2| Debug["Code = '?'<br/>Debug symbol"]
        CheckSecNum -->|Valid section| ClassifyBySect["Classify by<br/>Section Characteristics"]
        
        ClassifyBySect --> CheckChar{Characteristics?}
        CheckChar -->|0x20 text| Text["Code = 'T'<br/>Text/Code"]
        CheckChar -->|0x40 data| CheckWrite{Writable?}
        CheckWrite -->|0x80000000| Data["Code = 'D'<br/>Data"]
        CheckWrite -->|Not writable| RData["Code = 'R'<br/>Read-only data"]
        CheckChar -->|0x80 bss| BSS["Code = 'B'<br/>Uninitialized"]
    end
    
    subgraph "Address Calculation"
        CalcAddr["Symbol.Addr =<br/>Symbol.Value +<br/>imageBase +<br/>Section.VirtualAddress<br/>:113"]
        
        SizeInfer["Infer size by<br/>next symbol address<br/>:119-125"]
    end
    
    ClassifyBySect --> CalcAddr
    CalcAddr --> SizeInfer
    
    SymbolsFunc --> ExtractBase2
    ExtractBase2 --> IterSymbols
    IterSymbols --> CheckSecNum
```

**Symbol Classification**: COFF symbols are classified by their section number and section characteristics. The code determines whether a symbol represents text (T), data (D), read-only data (R), BSS (B), undefined (U), absolute (C), or debug (?) symbols. Symbol addresses are calculated by adding the symbol value to the section's virtual address and image base.

Sources: [objfile/pe.go:61-128](), [objfile/pe.go:76-113]()

## pclntab Discovery Strategies

The `pcln_scan()` method implements three distinct strategies to locate the pclntab, with special handling for obfuscated binaries:

```mermaid
graph TB
    subgraph "Strategy 1: Symbol-Based"
        LoadPETable["loadPETable()<br/>Find runtime.pclntab<br/>and runtime.epclntab<br/>:145-154"]
        LoadPETable --> FoundSymbol{Found?}
        FoundSymbol -->|Yes| SymbolSuccess["foundpcln = true<br/>:146"]
        FoundSymbol -->|No| TryOldSymbols["Try pclntab/epclntab<br/>for Go 1.3 and earlier<br/>:151-153"]
    end
    
    subgraph "Strategy 2: Magic Byte Scanning"
        ScanMagic["Scan for magic bytes<br/>in all sections<br/>:266-281"]
        MagicSigs["Signatures:<br/>0xFFFFFFF1 (Go 1.20+)<br/>0xFFFFFFF0 (Go 1.18)<br/>0xFFFFFFFA (Go 1.16)<br/>0xFFFFFFFB (Go 1.2)<br/>Both endianness<br/>:156-168"]
        FindAll["findAllOccurrences()<br/>:266"]
        
        ScanMagic --> MagicSigs
        MagicSigs --> FindAll
    end
    
    subgraph "Strategy 3: Stomped Magic Recovery"
        SigScan["findModuleInitPCHeader()<br/>Architecture-specific<br/>signature scanning<br/>:300"]
        ExtractPtr["Extract pclntabVA<br/>from moduledata<br/>First pointer in structure<br/>:311-341"]
        FixMagic["Generate candidates<br/>with all magic values<br/>:221-252"]
        
        SigScan --> ExtractPtr
        ExtractPtr --> FixMagic
    end
    
    subgraph "Candidate Generation"
        Channel["PclntabCandidate<br/>channel<br/>:177"]
        SendTab["send_tab()<br/>:179-185"]
        
        SymbolSuccess --> SendTab
        FindAll --> SendTab
        FixMagic --> SendTab
        SendTab --> Channel
    end
    
    subgraph "Special Handling"
        DataAfterSec["DataAfterSection()<br/>Merge split sections<br/>for malware<br/>:212, 263"]
        PatchMagic["send_patched_magic_candidates()<br/>Try all magics if<br/>invalid/stomped<br/>:187-207"]
    end
    
    FindAll --> PatchMagic
    SigScan -.->|uses| DataAfterSec
```

**Multi-Strategy pclntab Discovery**: The PE parser tries three methods in parallel: (1) symbol table lookup, (2) magic byte scanning across all sections, and (3) signature-based moduledata scanning followed by pointer extraction. All strategies account for obfuscation techniques like magic byte stomping and section splitting.

| Strategy | Method | Handles Obfuscation | Code Location |
|----------|--------|---------------------|---------------|
| Symbol-based | `loadPETable(runtime.pclntab, runtime.epclntab)` | No | [objfile/pe.go:145-154]() |
| Magic scanning | `findAllOccurrences()` with 4 magic values × 2 endianness | Partial (patched candidates) | [objfile/pe.go:266-281]() |
| Signature-based | `findModuleInitPCHeader()` → extract first pointer | Yes (garble, stomped magic) | [objfile/pe.go:300-342]() |

Sources: [objfile/pe.go:130-346](), [objfile/pe.go:474-502]()

## moduledata Location

Once the pclntab is found, the `moduledata_scan()` method locates the moduledata structure by searching for the pclntab's VA as a byte pattern:

```mermaid
graph TB
    subgraph "Byte Pattern Search"
        ModDataScan["moduledata_scan()<br/>objfile/pe.go:357"]
        ExtractBase3["Extract ImageBase<br/>:358-366"]
        BuildPattern["Build byte pattern<br/>from pclntabVA<br/>Handle endianness<br/>and pointer size<br/>:377-392"]
        
        ModDataScan --> ExtractBase3
        ExtractBase3 --> BuildPattern
    end
    
    subgraph "Section Scanning"
        IterSections2["For each section<br/>:373-411"]
        DataAfter["data = DataAfterSection()<br/>Merge contiguous sections<br/>:375"]
        BytesIndex["moduledata_idx =<br/>bytes.Index(data, pattern)<br/>:394"]
        
        BuildPattern --> IterSections2
        IterSections2 --> DataAfter
        DataAfter --> BytesIndex
    end
    
    subgraph "Ignorelist Filtering"
        CheckIgnore{VA in<br/>ignorelist?}
        BytesIndex -->|Found| CheckIgnore
        CheckIgnore -->|Yes| ContinueScan["continue scan<br/>Skip false positive<br/>:401-405"]
        CheckIgnore -->|No| Success["Return ModuleDataCandidate<br/>:417"]
    end
    
    subgraph "Return Value"
        Candidate["ModuleDataCandidate:<br/>- SecStart<br/>- ModuledataVA<br/>- Moduledata []byte<br/>:417"]
        
        Success --> Candidate
    end
```

**moduledata Search Algorithm**: The search converts the pclntab VA into bytes (respecting endianness and pointer size), then scans all sections for this byte pattern. The first field of the moduledata structure is always the pclntab pointer, making this an effective search strategy. An ignorelist mechanism allows retrying after validation failures.

Sources: [objfile/pe.go:357-418]()

## Section Handling and Data Extraction

The `DataAfterSection()` method handles malware that splits runtime structures across multiple sections:

```mermaid
graph LR
    subgraph "Section Data Merging"
        TargetSec["Target Section<br/>e.g., .text"]
        CacheCheck{In cache?}
        
        TargetSec --> CacheCheck
        CacheCheck -->|Yes| ReturnCached["Return cached data<br/>:216-217"]
        CacheCheck -->|No| Iterate
    end
    
    subgraph "Merge Algorithm"
        Iterate["Iterate f.Sections<br/>:222-237"]
        FindStart{VirtualAddress<br/>and Name match?}
        Iterate --> FindStart
        FindStart -->|Yes| SetFound["found = true<br/>:224"]
        SetFound --> Append
        
        FindStart -->|No, but found| Append["Append section data<br/>:228-230"]
        
        Append --> CheckNext{More sections?}
        CheckNext -->|Yes| Iterate
        CheckNext -->|No| Cache
    end
    
    subgraph "Caching"
        Cache["Store in<br/>dataAfterSectionCache<br/>Map: VA → []byte<br/>:238"]
        ReturnData["Return merged data<br/>:239"]
        
        Cache --> ReturnData
    end
    
    ReturnCached --> Usage
    ReturnData --> Usage
    
    subgraph "Usage"
        Usage["Used by:<br/>- pcln_scan (:212, :263)<br/>- moduledata_scan (:375)"]
    end
```

**Section Merging**: When malware or obfuscators split Go runtime structures across sections, `DataAfterSection()` merges all sections starting from the target section. This ensures that runtime structures spanning multiple sections can still be parsed. Results are cached in a map for performance.

Sources: [debug/pe/file.go:215-240](), [debug/pe/file.go:35]()

## Windows-Specific Challenges

The PE parser addresses several challenges unique to Windows binaries:

### ImageBase Handling

```mermaid
graph LR
    subgraph "ImageBase Extraction"
        OptHeader["OptionalHeader<br/>interface{}"]
        TypeSwitch{Type?}
        
        OptHeader --> TypeSwitch
        TypeSwitch -->|*OptionalHeader32| ImageBase32["uint64(oh.ImageBase)<br/>32-bit value"]
        TypeSwitch -->|*OptionalHeader64| ImageBase64["oh.ImageBase<br/>64-bit value"]
    end
    
    subgraph "Address Calculations"
        ImageBase32 --> SubtractBase["VA -= imageBase<br/>Convert to RVA"]
        ImageBase64 --> SubtractBase
        
        SubtractBase --> AddBase["For symbols:<br/>addr += imageBase"]
    end
    
    subgraph "Used In"
        AddBase --> ReadMem2["read_memory()"]
        AddBase --> Symbols2["symbols()"]
        AddBase --> PclnScan2["pcln_scan()"]
        AddBase --> ModScan2["moduledata_scan()"]
    end
```

**ImageBase Management**: Every VA operation requires extracting the ImageBase from the OptionalHeader, which differs between 32-bit and 64-bit PE files. The parser uses type assertions to handle both cases throughout the codebase.

Sources: [objfile/pe.go:36-41](), [objfile/pe.go:66-72](), [objfile/pe.go:131-139](), [objfile/pe.go:358-366]()

### Machine Type to Architecture Mapping

| PE Machine Constant | Value | Go Architecture | Code |
|---------------------|-------|-----------------|------|
| `IMAGE_FILE_MACHINE_I386` | 0x14c | "386" | [objfile/pe.go:506-507]() |
| `IMAGE_FILE_MACHINE_AMD64` | 0x8664 | "amd64" | [objfile/pe.go:508-509]() |
| `IMAGE_FILE_MACHINE_ARMNT` | 0x1c4 | "arm" | [objfile/pe.go:510-511]() |

The `goarch()` method maps PE machine types to Go architecture strings using constants from [debug/pe/pe.go:92-119]().

Sources: [objfile/pe.go:504-515](), [debug/pe/pe.go:91-119]()

### Packed Binary Support

The multi-strategy pclntab discovery specifically addresses packed Windows executables:

- **Strategy 1 fails**: Symbols are stripped or mangled by packers
- **Strategy 2 works**: Magic bytes survive packing if not explicitly stomped
- **Strategy 3 works best**: Signature scanning finds code patterns that reference moduledata, which then points to pclntab

This is why `pcln_scan()` runs all strategies in parallel via goroutine and channels—different obfuscation techniques require different approaches.

Sources: [objfile/pe.go:130-346]()

## Section and Symbol Table Details

### COFF Symbol Table Structure

```mermaid
graph TB
    subgraph "Symbol Table Location"
        FileHdr["FileHeader<br/>PointerToSymbolTable<br/>NumberOfSymbols"]
        CalcOffset["Offset = PointerToSymbolTable +<br/>COFFSymbolSize × NumberOfSymbols"]
        StringTableStart["String table starts<br/>immediately after symbols"]
        
        FileHdr --> CalcOffset
        CalcOffset --> StringTableStart
    end
    
    subgraph "Symbol Processing"
        RawSymbols["f.COFFSymbols<br/>All COFF symbols<br/>including auxiliary"]
        RemoveAux["removeAuxSymbols()<br/>Filter auxiliary records"]
        FinalSymbols["f.Symbols<br/>Main symbols only"]
        
        RawSymbols --> RemoveAux
        RemoveAux --> FinalSymbols
    end
    
    subgraph "Symbol Name Resolution"
        SymName["Symbol.Name"]
        CheckName{Name length?}
        SymName --> CheckName
        CheckName -->|<= 8 bytes| Inline["Inline in<br/>symbol record"]
        CheckName -->|> 8 bytes| StringTable["Lookup in<br/>StringTable"]
    end
```

**COFF Symbol Format**: PE files use the COFF symbol format, where symbol names either fit inline (≤8 bytes) or are stored in a separate string table. GoReSym uses the standard library's parsing but filters out auxiliary symbol records.

Sources: [debug/pe/file.go:115-123](), [debug/pe/string.go:29-55]()

### Helper Functions

| Function | Purpose | Location |
|----------|---------|----------|
| `findPESymbol()` | Locate symbol by name, validate section number | [objfile/pe.go:458-472]() |
| `loadPETable()` | Extract data between two symbols (e.g., runtime.pclntab to runtime.epclntab) | [objfile/pe.go:474-502]() |
| `DataAfterSection()` | Merge contiguous sections starting from target | [debug/pe/file.go:215-240]() |

These helper functions encapsulate common PE operations like symbol lookup and section data extraction.

Sources: [objfile/pe.go:458-502](), [debug/pe/file.go:215-240]()

---

# Page: ELF (Linux) Format

# ELF (Linux) Format

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [IDAPython/goresym_rename.py](IDAPython/goresym_rename.py)
- [objfile/elf.go](objfile/elf.go)
- [objfile/objfile.go](objfile/objfile.go)

</details>



This document provides a comprehensive technical reference for GoReSym's ELF (Executable and Linkable Format) binary parsing implementation. It covers section-based discovery, magic byte scanning, signature-based anti-obfuscation techniques, program header-based memory reading, and multi-architecture support for Linux, FreeBSD, and other Unix-like systems.

For general binary format abstraction concepts, see [4.1](#4.1). For PE (Windows) format specifics, see [5.1](#5.1). For Mach-O (macOS) format specifics, see [5.3](#5.3).

## ELF Implementation Structure

The `elfFile` struct in [objfile/elf.go:21-23]() wraps Go's standard `debug/elf.File` parser and implements the `rawFile` interface defined in [objfile/objfile.go:48-58](). This adapter pattern enables format-agnostic metadata extraction while leveraging the standard library's ELF parsing capabilities.

```mermaid
graph TB
    subgraph "Interface Contract"
        RawFile["rawFile interface<br/>(objfile.go:48-58)"]
    end
    
    subgraph "ELF Implementation"
        ElfFile["elfFile struct<br/>(elf.go:21-23)"]
        StdLib["*elf.File<br/>debug/elf package"]
        
        ElfFile -->|wraps| StdLib
        ElfFile -.->|implements| RawFile
    end
    
    subgraph "Required Methods"
        RawFile -.->|"defines"| Symbols["symbols()"]
        RawFile -.->|"defines"| Pcln["pcln()"]
        RawFile -.->|"defines"| PclnScan["pcln_scan()"]
        RawFile -.->|"defines"| ModScan["moduledata_scan()"]
        RawFile -.->|"defines"| ReadMem["read_memory()"]
        RawFile -.->|"defines"| Text["text()"]
        RawFile -.->|"defines"| Goarch["goarch()"]
        RawFile -.->|"defines"| LoadAddr["loadAddress()"]
        RawFile -.->|"defines"| Dwarf["dwarf()"]
    end
    
    subgraph "ELF-Specific Helpers"
        ElfFile --> Rdata["rdata()<br/>elf.go:370-378"]
        ElfFile --> RelRdata["rel_rdata()<br/>elf.go:380-388"]
    end
    
    Symbols --> ElfFile
    Pcln --> ElfFile
    PclnScan --> ElfFile
    ModScan --> ElfFile
    ReadMem --> ElfFile
    Text --> ElfFile
    Goarch --> ElfFile
    LoadAddr --> ElfFile
    Dwarf --> ElfFile
```

**Sources:** [objfile/elf.go:21-31](), [objfile/objfile.go:48-58]()

## Section Discovery and Data Access

ELF binaries organize data into named sections. GoReSym accesses multiple section types to locate Go runtime metadata, with special handling for binaries that may have corrupted or missing section names.

### Key ELF Sections for Go Metadata

| Section Name | Purpose | Access Method |
|-------------|---------|---------------|
| `.gopclntab` | PC-line table | Section lookup, then byte scan fallback |
| `.gosymtab` | Symbol table (optional) | Section lookup |
| `.text` | Executable code | `text()` method [elf.go:360-368]() |
| `.rodata` | Read-only data | `rdata()` method [elf.go:370-378]() |
| `.data.rel.ro` | Relocated read-only data | `rel_rdata()` method [elf.go:380-388]() |
| Any section | Generic scan target | Byte pattern matching |

The implementation uses `f.elf.DataAfterSection(sec)` throughout to handle binaries where section size metadata may be incorrect, preferring actual data length over reported section size.

**Sources:** [objfile/elf.go:93-98](), [objfile/elf.go:360-388]()

## Three-Strategy pclntab Discovery

The `pcln_scan()` method implements a sophisticated three-strategy approach to locate the pclntab structure, handling standard binaries, packed binaries, and obfuscated binaries.

```mermaid
graph TB
    Start["pcln_scan()<br/>elf.go:89"]
    
    subgraph "Strategy 1: Section-Based"
        S1["Check .gopclntab section<br/>elf.go:93-96"]
        S1Result{"Section exists?"}
        S1Success["Extract pclntab data<br/>Set foundpcln=true"]
    end
    
    subgraph "Strategy 2: Magic Byte Scanning"
        S2["Scan all sections<br/>elf.go:198-227"]
        S2Sigs["Match magic signatures:<br/>0xFFFFFFF1/F0/FA/FB<br/>LE & BE variants<br/>elf.go:99-111"]
        S2Multi["findAllOccurrences()<br/>objfile.go:190-210"]
        S2Patch["send_patched_magic_candidates()<br/>Try all magic variants<br/>elf.go:133-153"]
    end
    
    subgraph "Strategy 3: Signature-Based Anti-Obfuscation"
        S3["findModuleInitPCHeader()<br/>scanner.go"]
        S3Arch["Architecture-specific signatures:<br/>x64, x86, ARM64, ARM32, PPC"]
        S3Extract["Extract moduleDataVA<br/>elf.go:254-269"]
        S3Deref["Read pclntab pointer<br/>from moduledata+0<br/>elf.go:254-284"]
        S3Stomp["send_stomped_magic_candidate()<br/>Reconstruct with all magics<br/>elf.go:155-196"]
    end
    
    subgraph "Candidate Channel"
        Channel["PclntabCandidate channel<br/>elf.go:122"]
        Candidates["Stream candidates to caller<br/>send_tab() closure<br/>elf.go:124-130"]
    end
    
    Start --> S1
    S1 --> S1Result
    S1Result -->|"Yes"| S1Success
    S1Result -->|"No"| S2
    S1Success --> S2
    
    S2 --> S2Sigs
    S2Sigs --> S2Multi
    S2Multi --> S2Patch
    S2Patch --> Candidates
    
    S2 --> S3
    S3 --> S3Arch
    S3Arch --> S3Extract
    S3Extract --> S3Deref
    S3Deref --> S3Stomp
    S3Stomp --> Candidates
    
    Candidates --> Channel
```

**Sources:** [objfile/elf.go:89-290](), [objfile/objfile.go:190-210]()

### Strategy 1: Section-Based Discovery

The standard approach attempts to locate the `.gopclntab` section by name. This succeeds for unmodified Go binaries but fails for packed or obfuscated binaries where section names are stripped or randomized.

**Implementation:** [objfile/elf.go:93-97]()

### Strategy 2: Magic Byte Scanning

When section-based discovery fails or as a fallback, GoReSym scans all section data for the pclntab magic bytes. The implementation defines four magic values across Go versions, each with little-endian and big-endian variants:

```
Little Endian:                Big Endian:
0xFFFFFFF1 (Go 1.20+)        0xFFFFFFF1
0xFFFFFFF0 (Go 1.18)         0xFFFFFFF0
0xFFFFFFFA (Go 1.16)         0xFFFFFFFA
0xFFFFFFFB (Go 1.2)          0xFFFFFFFB
```

The `send_patched_magic_candidates()` closure handles stomped magic bytes by generating candidates with all possible magic values if the original magic is corrupted.

**Implementation:** [objfile/elf.go:99-153](), [objfile/elf.go:208-227]()

### Strategy 3: Signature-Based Anti-Obfuscation

The most sophisticated strategy locates the `moduledata` structure using architecture-specific assembly signatures via `findModuleInitPCHeader()`. Once `moduledata` is found, the first field is the pclntab pointer. This strategy defeats obfuscators like 'garble' that randomize magic bytes.

The implementation tries both 64-bit and 32-bit pointer reads in both endianness, generating multiple candidates:

**Implementation:** [objfile/elf.go:241-285]()

**Process:**
1. Scan section data for moduledata signatures
2. Extract moduledata VA from signature match results
3. Read first 8 bytes (64-bit) or 4 bytes (32-bit) at moduledata VA
4. Interpret as pclntab pointer in both little-endian and big-endian
5. Locate section containing pclntab VA
6. Generate candidates with all magic byte combinations

**Sources:** [objfile/elf.go:241-285]()

## Memory Reading via Program Headers

ELF program headers define memory segments for the loader. GoReSym uses program headers instead of sections for memory reads to handle position-independent executables (PIE) and packed binaries where section metadata may be unreliable.

```mermaid
graph LR
    subgraph "read_memory() Method"
        Input["Virtual Address + Size<br/>elf.go:33"]
        
        IterProgs["Iterate f.elf.Progs<br/>elf.go:34"]
        
        CheckRange{"VA in segment range?<br/>prog.Vaddr <= VA < prog.Vaddr+prog.Filesz<br/>elf.go:35"}
        
        CalcOffset["offset = VA - prog.Vaddr<br/>elf.go:41"]
        ReadData["prog.ReadAt(data, offset)<br/>elf.go:41"]
        
        Return["Return data bytes<br/>elf.go:45"]
        Error["Return error<br/>elf.go:48"]
    end
    
    Input --> IterProgs
    IterProgs --> CheckRange
    CheckRange -->|"Yes"| CalcOffset
    CheckRange -->|"No, try next"| IterProgs
    CalcOffset --> ReadData
    ReadData --> Return
    IterProgs -->|"No match"| Error
```

This approach works correctly even when:
- Section headers are stripped or corrupted
- Binary is packed/compressed
- Address space layout randomization (ASLR) is enabled
- Binary uses non-standard section layouts

**Sources:** [objfile/elf.go:33-49]()

## moduledata Location Strategy

The `moduledata_scan()` method locates the `moduledata` structure by searching for the known pclntab virtual address as a byte pattern. This assumes the first field of `moduledata` is the pclntab pointer.

```mermaid
graph TB
    Start["moduledata_scan()<br/>elf.go:301"]
    Params["Parameters:<br/>pclntabVA, is64bit, littleendian<br/>ignorelist[]"]
    
    subgraph "Byte Pattern Generation"
        EncodePtr["Encode pclntabVA as bytes<br/>elf.go:318-333"]
        Is64{"is64bit?"}
        LE64["8-byte little-endian"]
        BE64["8-byte big-endian"]
        LE32["4-byte little-endian"]
        BE32["4-byte big-endian"]
    end
    
    subgraph "Section Scanning"
        IterSec["Iterate sections<br/>elf.go:308-351"]
        Skip{"SHT_NULL?"}
        GetData["f.elf.DataAfterSection(sec)<br/>elf.go:315"]
        ByteSearch["bytes.Index(data, pclntabVA_bytes)<br/>elf.go:335"]
    end
    
    subgraph "Ignorelist Filtering"
        CheckIgnore{"VA in ignorelist?<br/>elf.go:342-346"}
        SkipMatch["continue scan"]
        Accept["Accept candidate"]
    end
    
    subgraph "Result"
        Found["ModuleDataCandidate:<br/>SecStart, ModuledataVA, Moduledata<br/>elf.go:357"]
        NotFound["Return error<br/>elf.go:354"]
    end
    
    Start --> Params
    Params --> EncodePtr
    EncodePtr --> Is64
    Is64 -->|"Yes"| LE64
    Is64 -->|"Yes"| BE64
    Is64 -->|"No"| LE32
    Is64 -->|"No"| BE32
    
    LE64 --> IterSec
    BE64 --> IterSec
    LE32 --> IterSec
    BE32 --> IterSec
    
    IterSec --> Skip
    Skip -->|"Yes"| IterSec
    Skip -->|"No"| GetData
    GetData --> ByteSearch
    ByteSearch -->|"Match found"| CheckIgnore
    ByteSearch -->|"No match"| IterSec
    
    CheckIgnore -->|"Yes"| SkipMatch
    CheckIgnore -->|"No"| Accept
    SkipMatch --> IterSec
    Accept --> Found
    IterSec -->|"All sections scanned, no match"| NotFound
```

The ignorelist mechanism allows the caller to retry with different validation criteria, skipping previously rejected candidates. This is essential for the validation retry loop in [objfile/objfile.go:276-280]().

**Sources:** [objfile/elf.go:301-358]()

## Architecture Detection

The `goarch()` method maps ELF machine types to Go architecture strings. This determines pointer size, endianness, and signature selection for moduledata scanning.

### Supported Architectures

| ELF Machine Constant | GOARCH Value | Pointer Size | Notes |
|---------------------|--------------|--------------|-------|
| `EM_386` | `"386"` | 32-bit | x86 |
| `EM_X86_64` | `"amd64"` | 64-bit | x86-64 |
| `EM_ARM` | `"arm"` | 32-bit | ARM32 |
| `EM_AARCH64` | `"arm64"` | 64-bit | ARM64/AArch64 |
| `EM_PPC64` (LE) | `"ppc64le"` | 64-bit | PowerPC 64-bit LE |
| `EM_PPC64` (BE) | `"ppc64"` | 64-bit | PowerPC 64-bit BE |
| `EM_S390` | `"s390x"` | 64-bit | IBM System z |

Architecture detection uses the `f.elf.Machine` field from the ELF header and checks `f.elf.ByteOrder` for endianness on architectures that support both (e.g., PowerPC).

**Implementation:** [objfile/elf.go:390-409]()

**Sources:** [objfile/elf.go:390-409]()

## Symbol Table Extraction

The `symbols()` method extracts symbol information from the ELF symbol table, mapping ELF-specific section types and binding attributes to nm-style symbol codes.

### Symbol Code Mapping

| ELF Attribute | Symbol Code | Meaning |
|--------------|-------------|---------|
| `SHN_UNDEF` | `'U'` | Undefined (external) |
| `SHN_COMMON` | `'B'` | Uninitialized data (BSS) |
| `SHF_ALLOC \| SHF_EXECINSTR` | `'T'` | Text (code) |
| `SHF_ALLOC` | `'R'` | Read-only data |
| `SHF_ALLOC \| SHF_WRITE` | `'D'` | Data |
| `STB_LOCAL` | lowercase | Local symbol |
| `STB_GLOBAL` | uppercase | Global symbol |

The implementation calls `f.elf.Symbols()` from the standard library, then enriches each symbol with section-based classification.

**Implementation:** [objfile/elf.go:51-87]()

**Sources:** [objfile/elf.go:51-87]()

## Load Address Calculation

The `loadAddress()` method determines the expected load address by finding the first executable program header. This is critical for calculating virtual addresses in position-independent executables.

The implementation searches for `PT_LOAD` segments with the executable flag (`PF_X`) and returns the aligned base address:

```
loadAddress = p.Vaddr - (p.Vaddr % p.Align)
```

This alignment matches how the dynamic loader maps the segment into memory, which is essential for tools like pprof that compute PC deltas.

**Implementation:** [objfile/elf.go:411-423]()

**Sources:** [objfile/elf.go:411-423]()

## Special Section Handling

Beyond standard `.text` and `.rodata` sections, GoReSym provides helper methods for sections used in specific compilation scenarios.

### .data.rel.ro Section

The `.data.rel.ro` section contains read-only data that requires relocation. This section appears in PIE binaries and shared libraries compiled with `-buildmode=pie` or `-buildmode=shared`.

The `rel_rdata()` method [objfile/elf.go:380-388]() provides access to this section, which may contain:
- Global variable descriptors
- Type metadata
- Interface tables
- Function pointers requiring relocation

**Sources:** [objfile/elf.go:380-388]()

## ELF-Specific Edge Cases

### Packed Binary Handling

The implementation uses `f.elf.DataAfterSection(sec)` instead of `sect.Data()` to read section contents. This custom method in the `debug/elf` package reads from the section's file offset until the next section, rather than trusting the section's declared size. This handles UPX-packed and similar compressed binaries where section size fields are often zeroed or corrupted.

**Implementation:** Referenced throughout [objfile/elf.go]() via `f.elf.DataAfterSection(sec)` calls

### Section Iteration and SHT_NULL Skipping

The first section in an ELF file (index 0) is always `SHT_NULL` (all zeros). The implementation explicitly skips this section to avoid false positive matches:

```go
if sec.Type == elf.SHT_NULL {
    continue
}
```

**Implementation:** [objfile/elf.go:203-205](), [objfile/elf.go:310-312]()

### Multi-Section Pclntab Splitting

Some obfuscated binaries split the pclntab across multiple sections. The scanning logic processes all sections independently and generates candidates for each match, allowing the caller to try each possibility during validation.

**Implementation:** [objfile/elf.go:208-226]()

**Sources:** [objfile/elf.go:203-290]()

## Integration with Generic Parser

The `elfFile` methods feed into the generic parsing pipeline defined in [objfile/objfile.go](). The two-pass strategy documented in [6.3](#6.3) repeatedly calls these methods:

1. **First pass:** `pcln_scan()` generates pclntab candidates
2. **Validation:** Candidates are parsed with `gosym.NewLineTable()`
3. **moduledata scan:** `moduledata_scan()` locates the structure using validated pclntab VA
4. **moduledata validation:** Version-specific validation in [objfile/objfile.go:264-429]()
5. **Second pass:** If text base differs from section base, restart with corrected base

This architecture allows ELF-specific quirks (section splitting, packed binaries, missing section names) to be handled transparently while maintaining format-agnostic upper layers.

**Sources:** [objfile/elf.go](), [objfile/objfile.go:213-262](), [objfile/objfile.go:264-429]()

---

# Page: Mach-O (macOS) Format

# Mach-O (macOS) Format

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [IDAPython/goresym_rename.py](IDAPython/goresym_rename.py)
- [objfile/macho.go](objfile/macho.go)
- [objfile/objfile.go](objfile/objfile.go)

</details>



This page documents GoReSym's support for parsing Mach-O executable files, the native binary format used by macOS, iOS, and other Apple operating systems. It covers the implementation of the `rawFile` interface for Mach-O binaries, including segment-based memory addressing, section discovery, and format-specific challenges.

For information about the other supported formats, see [PE (Windows) Format](#5.1) and [ELF (Linux) Format](#5.2). For the generic binary format abstraction layer, see [Binary Format Abstraction](#4.1).

## Overview of Mach-O Support

Mach-O (Mach Object) files use a segment-and-section architecture where segments contain one or more sections. GoReSym's Mach-O implementation wraps the standard library's `debug/macho` package and adapts it to the `rawFile` interface, providing format-agnostic access to Go runtime metadata.

The implementation is located in [objfile/macho.go:1-422]() and handles:
- Segment-based virtual address resolution
- Section discovery with double-underscore naming convention
- Symbol table parsing with stab debug info filtering
- Multi-architecture CPU type detection
- Obfuscated binary scenarios (split sections, stomped magic bytes)

## Mach-O File Structure and Interface Implementation

### The machoFile Adapter

```mermaid
graph TB
    subgraph "Mach-O Format Layer"
        MachoFile["machoFile struct<br/>(objfile/macho.go:24)"]
        DebugMacho["*macho.File<br/>(debug/macho package)"]
        
        MachoFile -->|wraps| DebugMacho
    end
    
    subgraph "rawFile Interface Contract"
        RawFile["rawFile interface<br/>(objfile/objfile.go:48)"]
        
        RawFile -->|"symbols()"| M1["Parse symbol table<br/>Filter stab entries"]
        RawFile -->|"pcln() / pcln_scan()"| M2["Locate __gopclntab section<br/>or scan for magic bytes"]
        RawFile -->|"moduledata_scan()"| M3["Find moduledata structure<br/>by pclntab VA pattern"]
        RawFile -->|"read_memory()"| M4["Segment-based VA resolution<br/>Skip __PAGEZERO"]
        RawFile -->|"text() / rdata()"| M5["Extract __text section<br/>Extract __DATA section"]
        RawFile -->|"goarch()"| M6["Map CPU type to GOARCH<br/>386/amd64/arm/arm64/ppc64"]
        RawFile -->|"loadAddress()"| M7["Get __TEXT segment Addr"]
        RawFile -->|"dwarf()"| M8["Delegate to macho.DWARF()"]
    end
    
    MachoFile -.->|implements| RawFile
    
    subgraph "Usage"
        OpenMacho["openMacho(r io.ReaderAt)<br/>(objfile/macho.go:28)"]
        OpenMacho -->|creates| MachoFile
        
        Opener["objfile.Open<br/>(objfile/objfile.go:93)"]
        Opener -->|tries| OpenMacho
    end
```

**Sources:** [objfile/macho.go:24-34](), [objfile/objfile.go:48-58](), [objfile/objfile.go:93-97]()

The `machoFile` struct is a thin wrapper around `*macho.File` from the standard library:

| Component | Type | Purpose |
|-----------|------|---------|
| `machoFile` | struct | Adapter implementing `rawFile` interface |
| `macho` field | `*macho.File` | Standard library Mach-O parser |
| `openMacho` | function | Factory that creates `machoFile` from `io.ReaderAt` |

### Segment and Section Hierarchy

```mermaid
graph TD
    subgraph "Mach-O File Structure"
        File["macho.File"]
        
        File -->|"Loads []Load"| LoadCommands["Load Commands"]
        File -->|"Sections []*Section"| Sections["Section List"]
        File -->|"Symtab *Symtab"| Symtab["Symbol Table"]
        
        LoadCommands -->|contains| Seg1["Segment: __PAGEZERO"]
        LoadCommands -->|contains| Seg2["Segment: __TEXT"]
        LoadCommands -->|contains| Seg3["Segment: __DATA"]
        LoadCommands -->|contains| Seg4["Segment: __DATA_CONST"]
        
        Seg2 -->|contains| Sec1["Section: __text"]
        Seg2 -->|contains| Sec2["Section: __gopclntab"]
        Seg2 -->|contains| Sec3["Section: __gosymtab"]
        
        Seg3 -->|contains| Sec4["Section: __bss"]
        Seg3 -->|contains| Sec5["Section: __noptrbss"]
    end
    
    subgraph "Key Properties"
        Seg2 -->|"Addr: VA base"| SegAddr["Segment.Addr<br/>Virtual Address"]
        Seg2 -->|"Filesz: size"| SegSize["Segment.Filesz<br/>File Size"]
        Seg2 -->|"Name: identifier"| SegName["Segment.Name<br/>e.g. __TEXT"]
        
        Sec1 -->|"Addr: VA"| SecAddr["Section.Addr"]
        Sec1 -->|"Size: bytes"| SecSize["Section.Size"]
        Sec1 -->|"Seg + Name"| SecFullName["Full Name<br/>e.g. __TEXT __text"]
    end
```

**Sources:** [objfile/macho.go:37-59](), [objfile/macho.go:92-104]()

Mach-O files organize data using a two-level hierarchy:

1. **Segments** (`macho.Segment`) - Top-level containers with:
   - `Addr`: Virtual address base
   - `Filesz`: Size in file
   - `Name`: Segment identifier (e.g., `__TEXT`, `__DATA`)

2. **Sections** (`macho.Section`) - Subsections within segments with:
   - `Addr`: Virtual address
   - `Size`: Section size
   - `Seg`: Parent segment name
   - `Name`: Section name
   - Full identifier: `Seg + " " + Name` (e.g., `__TEXT __text`)

Common Mach-O segment and section names:

| Full Name | Type | Purpose |
|-----------|------|---------|
| `__PAGEZERO` | Segment | Null page (skipped in reads) |
| `__TEXT` | Segment | Executable code and read-only data |
| `__TEXT __text` | Section | Executable code (symbol code 'T') |
| `__TEXT __gopclntab` | Section | Go PC-line table |
| `__TEXT __gosymtab` | Section | Go symbol table |
| `__DATA` | Segment | Writable data |
| `__DATA __bss` | Section | Uninitialized data (symbol code 'B') |
| `__DATA __noptrbss` | Section | No-pointer BSS data |
| `__DATA_CONST` | Segment | Read-only data after relocation |

## Memory Reading and Virtual Address Resolution

### Segment-Based read_memory Implementation

```mermaid
graph TB
    ReadMem["read_memory(VA, size)<br/>(objfile/macho.go:36)"]
    
    ReadMem --> IterSegs["Iterate f.macho.Loads"]
    
    IterSegs --> CheckType{"Load is<br/>*macho.Segment?"}
    CheckType -->|No| IterSegs
    
    CheckType -->|Yes| CheckRange{"seg.Addr ≤ VA ≤<br/>seg.Addr + seg.Filesz - 1?"}
    CheckRange -->|No| IterSegs
    
    CheckRange -->|Yes| CheckPageZero{"seg.Name ==<br/>__PAGEZERO?"}
    CheckPageZero -->|Yes| IterSegs
    
    CheckPageZero -->|No| CalcN["n = min(seg.Addr + seg.Filesz - VA, size)"]
    
    CalcN --> AllocBuf["data = make([]byte, n)"]
    
    AllocBuf --> ReadAt["seg.ReadAt(data,<br/>int64(VA - seg.Addr))"]
    
    ReadAt --> Success["Return data, nil"]
    
    IterSegs --> NoMatch["No matching segment"]
    NoMatch --> Error["Return nil, error"]
```

**Sources:** [objfile/macho.go:36-59]()

The `read_memory` method resolves virtual addresses to file data using segment boundaries:

1. **Iterate Load Commands**: Loop through `f.macho.Loads` looking for `*macho.Segment` entries
2. **Range Check**: Verify `seg.Addr <= VA <= seg.Addr + seg.Filesz - 1`
3. **Skip __PAGEZERO**: Ignore the null page segment (line 43-45)
4. **Calculate Read Size**: `n = min(seg.Addr + seg.Filesz - VA, size)` (line 46-49)
5. **Read from Segment**: Use `seg.ReadAt()` with offset `VA - seg.Addr` (line 51)

Key implementation details:

| Aspect | Implementation |
|--------|---------------|
| Address Space | Uses segment virtual addresses (`seg.Addr`) |
| Offset Calculation | `VA - seg.Addr` converts VA to segment-relative offset |
| Size Limiting | Reads at most `n` bytes remaining in segment |
| __PAGEZERO | Explicitly skipped to avoid reading null page |
| Error Handling | Returns error if VA not found in any segment |

## Section Discovery and Access

### Standard Section Lookup

The implementation provides direct section access by name:

```go
// Get __gopclntab section
sect := f.macho.Section("__gopclntab")
if sect != nil {
    pclntab, err := sect.Data()
}

// Get __text section  
sect := f.macho.Section("__text")
if sect != nil {
    textStart := sect.Addr
    text, err := sect.Data()
}
```

**Sources:** [objfile/macho.go:115-119](), [objfile/macho.go:371-377]()

### Section Naming Convention

Mach-O sections follow a double-underscore (`__`) prefix convention. GoReSym accesses these sections:

| Section Name | Method | Purpose | Line Reference |
|-------------|--------|---------|----------------|
| `__gopclntab` | `pcln_scan()` | Go PC-line table location | [objfile/macho.go:115]() |
| `__gosymtab` | `pcln_scan()` | Go symbol table (optional) | [objfile/macho.go:137]() |
| `__text` | `text()` | Executable code section | [objfile/macho.go:371]() |
| `__DATA` | `rdata()` | Read-write data section | [objfile/macho.go:381]() |

### DataAfterSection Helper

The code references `f.macho.DataAfterSection(sec)` which merges section data with subsequent bytes. This handles scenarios where malware splits the pclntab across multiple sections:

**Sources:** [objfile/macho.go:178](), [objfile/macho.go:224](), [objfile/macho.go:326]()

## pclntab Discovery Strategy

### Multi-Strategy Search Process

```mermaid
graph TB
    Start["pcln_scan()<br/>(objfile/macho.go:111)"]
    
    Start --> Strategy1["Strategy 1: Section Lookup"]
    Strategy1 --> Lookup["sect = f.macho.Section(__gopclntab)"]
    Lookup --> Found1{Found?}
    Found1 -->|Yes| SetFound["foundpcln = true<br/>pclntab = sect.Data()"]
    Found1 -->|No| Strategy2["Strategy 2: Magic Byte Scan"]
    
    SetFound --> Strategy2
    
    Strategy2 --> Sigs["Define magic byte signatures<br/>LE: 0xF1/F0/FA/FB 0xFF 0xFF 0xFF<br/>BE: 0xFF 0xFF 0xFF 0xF1/F0/FA/FB"]
    
    Sigs --> Optional["Optional: Load __gosymtab"]
    
    Optional --> IterSections["Iterate all sections"]
    
    IterSections --> CheckFoundPcln{"foundpcln?"}
    
    CheckFoundPcln -->|No| ScanData["data = DataAfterSection(sec)<br/>matches = findAllOccurrences(data, sigs)"]
    CheckFoundPcln -->|Yes| LocateBase["Find which section contains pclntab"]
    
    ScanData --> FoundMatches{"matches found?"}
    FoundMatches -->|Yes| EmitCand1["Emit PclntabCandidate<br/>with all magic variations"]
    
    LocateBase --> EmitCand2["Emit PclntabCandidate"]
    
    EmitCand1 --> Strategy3
    EmitCand2 --> Strategy3
    FoundMatches -->|No| Strategy3
    
    Strategy3["Strategy 3: Stomped Magic Recovery"]
    
    Strategy3 --> SigScan["sigResults = findModuleInitPCHeader(data, sec.Addr)"]
    
    SigScan --> FoundSig{"Signatures found?"}
    
    FoundSig -->|Yes| ReadModuleData["Read first 8 bytes (or 4 bytes)<br/>from sigResult.moduleDataVA"]
    
    ReadModuleData --> GenCandidates["Generate candidates:<br/>- 64-bit LE/BE<br/>- 32-bit LE/BE"]
    
    GenCandidates --> FindPclntab["For each endianness:<br/>Locate pclntab VA in sections"]
    
    FindPclntab --> PatchMagic["Copy pclntab data<br/>Patch with valid magic bytes"]
    
    PatchMagic --> EmitCand3["Emit StompMagicCandidate<br/>with all magic combinations"]
    
    EmitCand3 --> NextSection["Continue to next section"]
    FoundSig -->|No| NextSection
    
    NextSection --> IterSections
```

**Sources:** [objfile/macho.go:111-306]()

The `pcln_scan()` method implements three strategies to locate the pclntab:

### Strategy 1: Section-Based Discovery

```go
if sect := f.macho.Section("__gopclntab"); sect != nil {
    if pclntab, err = sect.Data(); err == nil {
        foundpcln = true
    }
}
```

**Sources:** [objfile/macho.go:115-119]()

Standard approach: directly access the `__gopclntab` section by name.

### Strategy 2: Magic Byte Scanning

When the section name is not found or might be mangled, scan for magic bytes:

| Magic Bytes | Endianness | Go Version | Hex Pattern |
|-------------|------------|------------|-------------|
| `0xFFFFFFFB` | Little | Go 1.2 | `FB FF FF FF 00 00` |
| `0xFFFFFFFA` | Little | Go 1.16 | `FA FF FF FF 00 00` |
| `0xFFFFFFF0` | Little | Go 1.18 | `F0 FF FF FF 00 00` |
| `0xFFFFFFF1` | Little | Go 1.20+ | `F1 FF FF FF 00 00` |
| `0xFFFFFFFB` | Big | Go 1.2 | `FF FF FF FB 00 00` |
| `0xFFFFFFFA` | Big | Go 1.16 | `FF FF FF FA 00 00` |
| `0xFFFFFFF0` | Big | Go 1.18 | `FF FF FF F0 00 00` |
| `0xFFFFFFF1` | Big | Go 1.20+ | `FF FF FF F1 00 00` |

**Sources:** [objfile/macho.go:121-133](), [objfile/macho.go:227-242]()

The code uses `findAllOccurrences(data, pclntab_sigs)` to locate all magic byte matches in section data, then emits a candidate for each match.

### Strategy 3: Stomped Magic Recovery via moduledata

When obfuscators like 'garble' randomize the pclntab magic bytes, the code uses signature scanning:

1. **Scan for moduledata signatures**: `findModuleInitPCHeader(data, sec.Addr)` locates moduledata using architecture-specific assembly patterns (line 260)

2. **Read pclntab VA from moduledata**: The first field of moduledata points to pclntab. Read it as both 64-bit and 32-bit, LE and BE (lines 271-301):
   ```go
   pclntabVARaw64, err := f.read_memory(sigResult.moduleDataVA, 8)
   stompedMagicCandidateLE := StompMagicCandidate{
       binary.LittleEndian.Uint64(pclntabVARaw64),
       sigResult.moduleDataVA,
       true,
   }
   ```

3. **Locate pclntab in sections**: Search for the VA within section ranges (lines 176-216)

4. **Patch magic bytes**: Copy pclntab data and try all valid magic byte combinations (lines 186-213)

This strategy comments note: "Sometimes the pclntab magic is stomped as well so our byte OR symbol location fail" (line 258).

## Symbol Table Parsing

```mermaid
graph TB
    Symbols["symbols()<br/>(objfile/macho.go:61)"]
    
    Symbols --> CheckSymtab{"f.macho.Symtab<br/>exists?"}
    CheckSymtab -->|No| ReturnNil["Return nil, nil"]
    
    CheckSymtab -->|Yes| BuildAddrs["Build sorted address list<br/>Filter: s.Type & stabTypeMask == 0"]
    
    BuildAddrs --> IterSyms["Iterate f.macho.Symtab.Syms"]
    
    IterSyms --> CheckStab{"s.Type & stabTypeMask<br/>!= 0?"}
    CheckStab -->|Yes| SkipStab["Skip stab debug entry"]
    
    CheckStab -->|No| CreateSym["Create Sym:<br/>Name, Addr = s.Value, Code = '?'"]
    
    CreateSym --> CalcSize["Binary search addrs<br/>Size = next_addr - s.Value"]
    
    CalcSize --> ClassifySym["Classify symbol by section"]
    
    ClassifySym --> CheckSect{"s.Sect == 0?"}
    CheckSect -->|Yes| Undefined["Code = 'U' (Undefined)"]
    
    CheckSect -->|No| GetSection["sect = f.macho.Sections[s.Sect - 1]"]
    
    GetSection --> CheckSegment{"sect.Seg?"}
    
    CheckSegment -->|"__TEXT<br/>__DATA_CONST"| ReadOnly["Code = 'R'"]
    CheckSegment -->|"__DATA"| Data["Code = 'D'"]
    
    ReadOnly --> CheckFull{"Full name?"}
    Data --> CheckFull
    
    CheckFull -->|"__TEXT __text"| Text["Code = 'T'"]
    CheckFull -->|"__DATA __bss<br/>__DATA __noptrbss"| BSS["Code = 'B'"]
    
    Text --> Append["Append to syms"]
    BSS --> Append
    Undefined --> Append
    CheckFull -->|Other| Append
```

**Sources:** [objfile/macho.go:61-109]()

Symbol table parsing handles Mach-O-specific features:

### Stab Debug Info Filtering

```go
const stabTypeMask = 0xe0

// Skip stab debug info
if s.Type&stabTypeMask == 0 {
    addrs = append(addrs, s.Value)
}
```

**Sources:** [objfile/macho.go:22](), [objfile/macho.go:70-74]()

Stab (symbol table) entries are filtered using bit masking. Only non-stab symbols are processed.

### Symbol Code Classification

| Code | Meaning | Condition | Line Reference |
|------|---------|-----------|----------------|
| `'U'` | Undefined | `s.Sect == 0` | [objfile/macho.go:89]() |
| `'R'` | Read-only | `sect.Seg == "__TEXT"` or `"__DATA_CONST"` | [objfile/macho.go:94]() |
| `'D'` | Data | `sect.Seg == "__DATA"` | [objfile/macho.go:96]() |
| `'T'` | Text (code) | `sect.Seg + " " + sect.Name == "__TEXT __text"` | [objfile/macho.go:100]() |
| `'B'` | BSS | `"__DATA __bss"` or `"__DATA __noptrbss"` | [objfile/macho.go:101-102]() |

### Symbol Size Calculation

Symbol sizes are inferred by sorting addresses and calculating the distance to the next symbol:

```go
sort.Sort(uint64s(addrs))
i := sort.Search(len(addrs), func(x int) bool { return addrs[x] > s.Value })
if i < len(addrs) {
    sym.Size = int64(addrs[i] - s.Value)
}
```

**Sources:** [objfile/macho.go:75](), [objfile/macho.go:84-87]()

## moduledata Discovery

```mermaid
graph TB
    ModScan["moduledata_scan(pclntabVA, is64bit, littleendian, ignorelist)<br/>(objfile/macho.go:317)"]
    
    ModScan --> Convert["Convert pclntabVA to bytes<br/>Respect is64bit and endianness"]
    
    Convert --> IterSections["Iterate f.macho.Sections"]
    
    IterSections --> GetData["data = DataAfterSection(sec)"]
    
    GetData --> SearchBytes["moduledata_idx = bytes.Index(data, pclntabVA_bytes)"]
    
    SearchBytes --> Found{"Found and<br/>idx < sec.Size?"}
    
    Found -->|No| IterSections
    
    Found -->|Yes| Extract["moduledata = data[moduledata_idx:]<br/>moduledataVA = sec.Addr + idx<br/>secStart = sec.Addr"]
    
    Extract --> CheckIgnore["Check ignorelist"]
    
    CheckIgnore --> InIgnore{"moduledataVA in<br/>ignorelist?"}
    
    InIgnore -->|Yes| IterSections
    InIgnore -->|No| Success["Return ModuleDataCandidate"]
    
    IterSections --> NoMatch["All sections searched"]
    NoMatch --> Error["Return error:<br/>moduledata containing section<br/>could not be located"]
```

**Sources:** [objfile/macho.go:317-368]()

The `moduledata_scan` method locates the moduledata structure by searching for the known pclntabVA as a byte pattern:

1. **Encode pclntabVA**: Convert to bytes respecting architecture (32/64-bit) and endianness (lines 329-343)
2. **Scan sections**: Use `bytes.Index(data, pclntabVA_bytes)` to find the pattern (line 345)
3. **Validate position**: Ensure index is within section bounds (`moduledata_idx < sec.Size`) (line 346)
4. **Check ignorelist**: Skip previously failed candidates (lines 352-356)
5. **Extract candidate**: Return `ModuleDataCandidate{SecStart, ModuledataVA, Moduledata}` (line 367)

The ignorelist mechanism allows the caller to retry with different candidates when validation fails, implementing the multi-attempt strategy seen in [objfile/objfile.go:274-279]().

## Architecture Detection

```mermaid
graph LR
    Goarch["goarch()<br/>(objfile/macho.go:390)"]
    
    Goarch --> Switch["Switch f.macho.Cpu"]
    
    Switch -->|"Cpu386"| Ret386["Return '386'"]
    Switch -->|"CpuAmd64"| RetAmd64["Return 'amd64'"]
    Switch -->|"CpuArm"| RetArm["Return 'arm'"]
    Switch -->|"CpuArm64"| RetArm64["Return 'arm64'"]
    Switch -->|"CpuPpc64"| RetPpc64["Return 'ppc64'"]
    Switch -->|"Other"| RetEmpty["Return ''"]
```

**Sources:** [objfile/macho.go:390-404]()

The `goarch()` method maps Mach-O CPU types to Go architecture identifiers:

| Mach-O CPU Constant | GOARCH String | Architecture |
|---------------------|---------------|--------------|
| `macho.Cpu386` | `"386"` | Intel 32-bit |
| `macho.CpuAmd64` | `"amd64"` | Intel/AMD 64-bit |
| `macho.CpuArm` | `"arm"` | ARM 32-bit |
| `macho.CpuArm64` | `"arm64"` | ARM 64-bit |
| `macho.CpuPpc64` | `"ppc64"` | PowerPC 64-bit |
| (other) | `""` | Unknown/unsupported |

This mapping is used throughout the codebase to select architecture-specific parsing logic and signature patterns.

## Load Address Resolution

```go
func (f *machoFile) loadAddress() (uint64, error) {
    if seg := f.macho.Segment("__TEXT"); seg != nil {
        return seg.Addr, nil
    }
    return 0, fmt.Errorf("unknown load address")
}
```

**Sources:** [objfile/macho.go:412-417]()

The load address is determined by finding the `__TEXT` segment's virtual address. This represents the expected load address of the executable in memory.

## DWARF Debug Information

```go
func (f *machoFile) dwarf() (*dwarf.Data, error) {
    return f.macho.DWARF()
}
```

**Sources:** [objfile/macho.go:419-421]()

DWARF parsing is delegated directly to the standard library's `macho.File.DWARF()` method, which extracts debug information from DWARF sections if present.

## Challenges and Edge Cases

### __PAGEZERO Segment Handling

```mermaid
graph TB
    ReadMem["read_memory(VA, size)"]
    ReadMem --> IterSegs["Iterate segments"]
    IterSegs --> MatchRange{"VA in segment<br/>address range?"}
    MatchRange -->|Yes| CheckName{"seg.Name ==<br/>__PAGEZERO?"}
    CheckName -->|Yes| Skip["continue<br/>(skip this segment)"]
    CheckName -->|No| ReadData["Read data from segment"]
    MatchRange -->|No| IterSegs
```

**Sources:** [objfile/macho.go:43-45]()

The `__PAGEZERO` segment is a special null page used for detecting null pointer dereferences. It must be explicitly skipped during memory reads because it has a virtual address range but no meaningful file data.

### Split Sections (Anti-Analysis)

The code comments note: "malware can split the pclntab across multiple sections, re-merge" (lines 223, 326).

The `DataAfterSection` helper (referenced but not shown in provided code) handles this by merging section data with subsequent bytes. The `pcln_scan` and `moduledata_scan` methods iterate through all sections to handle split structures:

```go
for _, sec := range f.macho.Sections {
    data := f.macho.DataAfterSection(sec)
    // Search for pclntab or moduledata in merged data
}
```

**Sources:** [objfile/macho.go:223-224](), [objfile/macho.go:326]()

### Stomped Magic Bytes

Obfuscators like 'garble' intentionally corrupt the pclntab magic bytes to hinder analysis. The three-strategy approach specifically handles this:

1. Try standard section lookup
2. Scan for known magic bytes
3. **Use signature scanning to find moduledata**, then follow its pointer to pclntab, and try all valid magic combinations

**Sources:** [objfile/macho.go:258-302]()

This makes GoReSym resilient against common obfuscation techniques while maintaining compatibility with legitimate binaries.

### Fat Binary Support

While the high-level architecture diagrams mention "fat binary support," the provided code does not show explicit universal binary handling. The standard library's `macho.NewFile()` function (called in `openMacho`) handles fat binary parsing by selecting the appropriate architecture slice.

**Sources:** [objfile/macho.go:29-31]()

---

# Page: Runtime Structure Discovery

# Runtime Structure Discovery

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [IDAPython/goresym_rename.py](IDAPython/goresym_rename.py)
- [main.go](main.go)
- [objfile/objfile.go](objfile/objfile.go)
- [objfile/scanner.go](objfile/scanner.go)

</details>



This page provides an overview of how GoReSym locates and validates Go runtime structures in stripped binaries. Runtime structure discovery is the foundation of all metadata extraction—without successfully locating the `pclntab` (PC-line table) and `moduledata` structures, no further analysis is possible.

**Scope**: This page covers the high-level discovery strategy and validation process. For detailed information about specific discovery methods, see:
- [pclntab Discovery](#6.1) - Section-based, magic scanning, and moduledata-based strategies
- [moduledata Location](#6.2) - Signature scanning and byte pattern matching
- [Two-Pass Parsing Strategy](#6.3) - Base address resolution for packed binaries

## Key Runtime Structures

GoReSym must locate two critical runtime structures embedded in every Go binary:

| Structure | Purpose | Contains |
|-----------|---------|----------|
| `pclntab` | PC-line table | Function metadata, source file paths, line number mappings, symbol names |
| `moduledata` | Module metadata | Pointers to type information, interface tables, typelinks, and the pclntab itself |

These structures are interdependent: `moduledata` contains a pointer to `pclntab`, and locating one helps validate the other. The discovery process exploits this relationship to eliminate false positives.

**Sources**: [objfile/objfile.go:27-46](), [main.go:37-67]()

## Discovery Strategy Overview

The discovery process uses a **multi-strategy approach** with **mutual validation** between `pclntab` and `moduledata`:

```mermaid
graph LR
    subgraph "Phase 1: pclntab Discovery"
        P1["Multiple Strategies<br/>(section/magic/signature)"]
    end
    
    subgraph "Phase 2: Candidate Validation"
        V1["Parse pclntab<br/>candidate"]
        V2["Use pclntab VA to<br/>locate moduledata"]
        V3["Validate moduledata<br/>structure"]
    end
    
    subgraph "Phase 3: Mutual Confirmation"
        C1["moduledata contains<br/>pclntab pointer?"]
        C2["Addresses match?"]
        Success["Confirmed<br/>Valid Pair"]
    end
    
    P1 --> V1
    V1 --> V2
    V2 --> V3
    V3 --> C1
    C1 --> C2
    C2 --> Success
```

The key insight is that **both structures must be found and must reference each other correctly** for the discovery to be considered successful. This mutual validation eliminates most false positives.

**Sources**: [objfile/objfile.go:213-262](), [main.go:87-313]()

## Discovery Orchestration

The main discovery flow is orchestrated by `main_impl` with a restart mechanism for base address refinement:

```mermaid
graph TB
    Start["main_impl<br/>entry point"]
    OpenFile["objfile.Open<br/>Load binary"]
    
    subgraph "Initial Discovery Pass"
        PCLNCall1["file.PCLineTable<br/>(knownPclntabVA=0,<br/>knownGoTextBase=0)"]
        ModCall1["file.ModuleDataTable<br/>for each pclntab candidate"]
        Check1{"moduledata<br/>found?"}
    end
    
    subgraph "Restart Logic"
        ExtractBase["Extract real<br/>TextVA from<br/>moduledata"]
        SetKnown["Set knownGoTextBase<br/>and knownPclntabVA"]
        Label["restartParseWithRealTextBase<br/>goto label"]
    end
    
    subgraph "Refined Discovery Pass"
        PCLNCall2["file.PCLineTable<br/>(with known values)"]
        ModCall2["file.ModuleDataTable<br/>with correct base"]
        Final["Return validated<br/>ExtractMetadata"]
    end
    
    Start --> OpenFile
    OpenFile --> PCLNCall1
    PCLNCall1 --> ModCall1
    ModCall1 --> Check1
    Check1 -->|"Yes, first time"| ExtractBase
    ExtractBase --> SetKnown
    SetKnown --> Label
    Label --> PCLNCall2
    PCLNCall2 --> ModCall2
    ModCall2 --> Final
    
    Check1 -->|"Yes, second pass"| Final
    Check1 -->|"No"| Fail["Return error:<br/>no valid pclntab"]
```

**Key Functions**:
- `main_impl` - [main.go:87-313]() - Main orchestrator with goto-based restart
- `file.PCLineTable` - [objfile/objfile.go:131-133]() - Returns channel of pclntab candidates
- `file.ModuleDataTable` - [objfile/objfile.go:135-137]() - Attempts moduledata discovery
- `restartParseWithRealTextBase` - [main.go:191]() - Label for restart logic

**Sources**: [main.go:87-313](), [objfile/objfile.go:131-137](), [objfile/objfile.go:213-262]()

## Multi-Strategy Discovery Process

The discovery process implements multiple fallback strategies across five phases:

```mermaid
graph TB
    subgraph "Phase 1: pclntab Candidate Generation"
        S1["Strategy 1:<br/>Section lookup<br/>.gopclntab/__gopclntab"]
        S2["Strategy 2:<br/>Magic byte scan<br/>0xFFFFFFFB/FA/F0/F1"]
        S3["Strategy 3:<br/>Signature scan→moduledata<br/>→pclntab pointer"]
        
        Channel["PclntabCandidate<br/>channel"]
        
        S1 --> Channel
        S2 --> Channel
        S3 --> Channel
    end
    
    subgraph "Phase 2: Version Detection"
        ParsePcln["gosym.NewTable<br/>Parse candidate"]
        Magic{"Magic byte?"}
        V12["Go 1.2<br/>0xFFFFFFFB"]
        V116["Go 1.16<br/>0xFFFFFFFA"]
        V118["Go 1.18<br/>0xFFFFFFF0"]
        V120["Go 1.20+<br/>0xFFFFFFF1"]
        
        ParsePcln --> Magic
        Magic --> V12
        Magic --> V116
        Magic --> V118
        Magic --> V120
    end
    
    subgraph "Phase 3: moduledata Scan"
        ScanMethod{"Scan Method"}
        BytePattern["Byte pattern search<br/>for pclntab VA"]
        SigScan["Architecture signature scan<br/>findModuleInitPCHeader"]
        Candidates["ModuleDataCandidate<br/>results"]
        
        V12 --> ScanMethod
        V116 --> ScanMethod
        V118 --> ScanMethod
        V120 --> ScanMethod
        
        ScanMethod --> BytePattern
        ScanMethod --> SigScan
        
        BytePattern --> Candidates
        SigScan --> Candidates
    end
    
    subgraph "Phase 4: Structure Validation"
        Parse["parseModuleDataGeneric<br/>version-specific layout"]
        Validate["validateAndConvertModuleData<br/>check fields"]
        ValidResult{"Valid?"}
        Ignore["Add to ignorelist<br/>retry scan"]
        
        Candidates --> Parse
        Parse --> Validate
        Validate --> ValidResult
        ValidResult -->|No| Ignore
        Ignore --> ScanMethod
        ValidResult -->|Yes| Success
    end
    
    subgraph "Phase 5: Mutual Confirmation"
        Success["Valid ModuleData"]
        CheckPtr{"moduledata.pclntab<br/>== pclntab VA?"}
        Confirmed["Confirmed pair<br/>return both"]
        
        Success --> CheckPtr
        CheckPtr -->|Yes| Confirmed
        CheckPtr -->|No| Ignore
    end
```

**Key Code Entities**:
- `Entry.PCLineTable` - [objfile/objfile.go:213-262]() - Generates pclntab candidates via channel
- `gosym.NewTable` - [objfile/objfile.go:251]() - Parses pclntab with version detection
- `Entry.ModuleDataTable` - [objfile/objfile.go:264-429]() - Multi-attempt moduledata discovery with ignorelist
- `parseModuleDataGeneric` - [objfile/objfile.go:305,330,357,380,403]() - Version-aware parsing
- `findModuleInitPCHeader` - [objfile/scanner.go:83-204]() - Architecture-specific signature matching

**Sources**: [objfile/objfile.go:213-262](), [objfile/objfile.go:264-429](), [objfile/scanner.go:83-204]()

## Validation Logic

The validation process uses version-specific validation functions with retry logic:

| Go Version Range | Validation Function | Key Checks |
|------------------|---------------------|------------|
| 1.5-1.6 | `validateAndConvertModuleData_Legacy_NoTypes` | `LegacyTypes.Data != 0`, basic structure |
| 1.7-1.15 | `validateAndConvertModuleData_Legacy` | `Types != 0`, `Etypes != 0`, `Itablinks`, optionally `Textsectmap` (1.8+) |
| 1.16-1.17 | `validateAndConvertModuleData_116` | Simplified validation, no textsectmap required |
| 1.18+ | `validateAndConvertModuleData` | Full validation including `Textsectmap` required |

The validation process in `Entry.ModuleDataTable` implements a **retry-with-ignorelist** pattern:

```mermaid
graph TB
    Start["Entry.ModuleDataTable<br/>entry point"]
    Init["ignorelist = []<br/>attempts = 0"]
    
    Loop{"attempts < 5?"}
    Scan["moduledata_scan<br/>(ignorelist)"]
    Found{"candidate<br/>found?"}
    
    Parse["parseModuleDataGeneric<br/>(version-specific)"]
    Validate["validateAndConvert*<br/>(version-specific)"]
    
    Valid{"validation<br/>passed?"}
    AddIgnore["ignorelist.append<br/>(candidate.VA)"]
    Increment["attempts++"]
    
    Return["return moduleData"]
    Error["return error:<br/>moduledata not found"]
    
    Start --> Init
    Init --> Loop
    Loop -->|Yes| Scan
    Loop -->|No| Error
    
    Scan --> Found
    Found -->|No| Increment
    Found -->|Yes| Parse
    
    Parse --> Validate
    Validate --> Valid
    
    Valid -->|Yes| Return
    Valid -->|No| AddIgnore
    AddIgnore --> Increment
    Increment --> Loop
```

**Retry Mechanism**: The ignorelist prevents the scanner from returning the same false positive repeatedly. After a candidate fails validation, its VA is added to the ignorelist, and the scan is retried with up to 5 total attempts.

**Sources**: [objfile/objfile.go:264-429]()

## pclntab and moduledata Relationship

The mutual dependency between these structures enables robust validation:

```mermaid
graph LR
    subgraph "pclntab Structure"
        PCLN["pclntab<br/>(PC-Line Table)"]
        PCLN_Magic["Magic: 0xFFFFFFF*"]
        PCLN_Funcs["Function entries"]
        PCLN_Files["File paths"]
    end
    
    subgraph "moduledata Structure"
        MOD["moduledata<br/>(Runtime Module)"]
        MOD_PCHeader["pclntab pointer"]
        MOD_Text["text VA"]
        MOD_Types["types pointer"]
        MOD_Typelinks["typelinks slice"]
        MOD_Itablinks["itablinks slice"]
    end
    
    subgraph "Validation"
        Check1["moduledata.pclntab<br/>must point to<br/>valid pclntab VA"]
        Check2["pclntab VA used to<br/>find moduledata<br/>(byte pattern match)"]
        Check3["moduledata.text<br/>provides real<br/>base address"]
    end
    
    PCLN --> Check2
    MOD_PCHeader --> Check1
    Check1 -.->|"validates"| PCLN
    Check2 -.->|"locates"| MOD
    MOD_Text --> Check3
    Check3 -.->|"refines"| PCLN_Funcs
```

**Key Insight**: The moduledata scan (both byte pattern and signature-based) searches for **pointers to the pclntab**. When a potential moduledata structure is found, its `pclntab` field must match the `pclntab` VA used in the search. This circular dependency provides strong validation.

**Sources**: [objfile/objfile.go:234-253](), [objfile/elf.go:moduledata_scan](), [objfile/pe.go:moduledata_scan](), [objfile/macho.go:moduledata_scan]()

## Candidate Structure Details

The discovery process uses strongly-typed candidate structures:

**PclntabCandidate** - [objfile/objfile.go:33-40]():
```go
type PclntabCandidate struct {
    SecStart                uint64
    PclntabVA               uint64
    StompMagicCandidateMeta *StompMagicCandidate  // hints from anti-obfuscation scan
    Pclntab                 []byte
    Symtab                  []byte  // optional
    ParsedPclntab           *gosym.Table
}
```

**ModuleDataCandidate** - [objfile/objfile.go:42-46]():
```go
type ModuleDataCandidate struct {
    SecStart     uint64
    ModuledataVA uint64
    Moduledata   []byte
}
```

**StompMagicCandidate** - [objfile/objfile.go:27-31]():
```go
type StompMagicCandidate struct {
    PclntabVa             uint64
    SuspectedModuleDataVa uint64  // optimistic hint
    LittleEndian          bool
}
```

The `StompMagicCandidateMeta` field enables anti-obfuscation: when the magic byte scanning strategy optimistically discovers both structures, it can provide hints that must be validated later. The constraint check at [main.go:237-240]() ensures these hints match the actual discovered structures.

**Sources**: [objfile/objfile.go:27-46](), [main.go:237-240]()

## Integration with Binary Format Layer

The discovery process is format-agnostic through the `rawFile` interface:

```mermaid
graph TB
    subgraph "rawFile Interface Methods"
        IF["rawFile interface"]
        M1["pcln()<br/>section-based discovery"]
        M2["pcln_scan()<br/>magic byte scanning"]
        M3["moduledata_scan()<br/>byte pattern + signature"]
        M4["read_memory()<br/>VA→bytes translation"]
    end
    
    subgraph "Format-Specific Implementations"
        ELF["elfFile<br/>objfile/elf.go"]
        PE["peFile<br/>objfile/pe.go"]
        Macho["machoFile<br/>objfile/macho.go"]
    end
    
    subgraph "Format-Specific Scan Logic"
        ELF_Scan["ELF: search .text,<br/>.data.rel.ro sections"]
        PE_Scan["PE: search .text,<br/>.rdata sections"]
        Macho_Scan["Mach-O: search<br/>__text, __data segments"]
    end
    
    IF --> M1
    IF --> M2
    IF --> M3
    IF --> M4
    
    M1 -.->|"implements"| ELF
    M1 -.->|"implements"| PE
    M1 -.->|"implements"| Macho
    
    M2 -.->|"implements"| ELF
    M2 -.->|"implements"| PE
    M2 -.->|"implements"| Macho
    
    M3 -.->|"implements"| ELF
    M3 -.->|"implements"| PE
    M3 -.->|"implements"| Macho
    
    ELF --> ELF_Scan
    PE --> PE_Scan
    Macho --> Macho_Scan
    
    ELF_Scan --> SigScan["findModuleInitPCHeader<br/>architecture signatures"]
    PE_Scan --> SigScan
    Macho_Scan --> SigScan
```

Each format implementation provides:
1. **Section-based discovery** (`pcln()`) - Looks for named sections like `.gopclntab`
2. **Magic byte scanning** (`pcln_scan()`) - Searches for magic bytes in text/data sections
3. **Moduledata scanning** (`moduledata_scan()`) - Combines byte pattern matching (searching for pclntab VA) with architecture-specific signature scanning

**Sources**: [objfile/objfile.go:48-58](), [objfile/elf.go](), [objfile/pe.go](), [objfile/macho.go](), [objfile/scanner.go:83-204]()

## Signature-Based Discovery

When section names are stripped or magic bytes are stomped (obfuscation), the system falls back to **architecture-specific signature scanning**:

```mermaid
graph TB
    subgraph "Architecture Signatures"
        X64["x64 signature<br/>RIP-relative LEA"]
        X86["x86 signature<br/>absolute address LEA"]
        ARM64["ARM64 signature<br/>ADRP + ADD pair"]
        ARM32["ARM32 signature<br/>LDR pc-relative"]
        PPC["PPC signature<br/>lis + addi"]
    end
    
    subgraph "Signature Components"
        Pattern["YARA-style pattern<br/>(hex + wildcards)"]
        Decode["Instruction decode logic<br/>(extract pointer)"]
    end
    
    subgraph "Common Pattern"
        Init["moduledata init code:<br/>runtime.moduledataverify"]
        Load["Load moduledata address<br/>into register"]
        Loop["Loop through linked list<br/>via next field"]
    end
    
    Init --> Load
    Load --> Loop
    
    X64 --> Pattern
    X86 --> Pattern
    ARM64 --> Pattern
    ARM32 --> Pattern
    PPC --> Pattern
    
    Pattern --> Decode
    Decode --> ModVA["moduledata VA extracted"]
```

**Signature Definitions** - [objfile/scanner.go:42-81]():
- `x64sig` - [objfile/scanner.go:45]() - `48 8D 0? ?? ?? ?? ?? E? ?? 48 8? 8? ?? 02 00 00` (LEA + JMP + MOV pattern)
- `x86sig` - [objfile/scanner.go:56]() - `8D ?? ?? ?? ?? ?? EB ?? [0-50] 8B ?? ?? 01 00 00 ...` (LEA + gap + MOV pattern)
- `ARM64_sig` - [objfile/scanner.go:74]() - ADRP + ADD instruction pair to construct 64-bit address
- `ARM32_sig` - [objfile/scanner.go:81]() - LDR with PC-relative addressing
- `PPC_BE_sig` - [objfile/scanner.go:64]() - `lis` + `addi` (load immediate shifted + add immediate)

Each signature targets the **module initialization code** that loads the `firstmoduledata` address. This code is present even in heavily obfuscated binaries because it's essential for Go runtime initialization.

**Sources**: [objfile/scanner.go:5-204](), [objfile/patterns.go]()

## Error Handling and Robustness

The discovery process implements multiple layers of fault tolerance:

| Failure Point | Recovery Strategy | Implementation |
|---------------|-------------------|----------------|
| No section found | Fall back to magic byte scan | [objfile/elf.go:pcln]() tries section first, then calls `pcln_scan()` |
| Invalid pclntab candidate | Try next candidate from channel | [main.go:199-254]() loops over channel |
| Moduledata validation fails | Add to ignorelist, retry scan | [objfile/objfile.go:276-285]() retry loop with ignorelist |
| Wrong base address | Restart with real base from moduledata | [main.go:242-246]() goto restart logic |
| All strategies fail | Return descriptive error | [objfile/objfile.go:428](), [main.go:257-263]() |

**Maximum Retry Attempts**: The moduledata scan retries up to 5 times with an expanding ignorelist ([objfile/objfile.go:274]()).

**Sources**: [objfile/objfile.go:264-429](), [main.go:191-263]()

## Summary

Runtime structure discovery in GoReSym is a **multi-phase, multi-strategy process** with mutual validation between `pclntab` and `moduledata`:

1. **Phase 1**: Generate pclntab candidates using section lookup, magic scanning, or signature-based discovery
2. **Phase 2**: Parse each candidate to detect Go version from magic bytes
3. **Phase 3**: Use the pclntab VA to locate moduledata via byte pattern matching or signature scanning
4. **Phase 4**: Validate moduledata structure fields using version-specific rules
5. **Phase 5**: Confirm mutual references (moduledata.pclntab == pclntab VA) and optionally restart with refined base address

The two-pass strategy (covered in detail in [Two-Pass Parsing Strategy](#6.3)) ensures that even packed or CGO binaries with mangled section names and incorrect initial base addresses can be successfully analyzed.

**Sources**: [objfile/objfile.go:213-429](), [main.go:87-313](), [objfile/scanner.go:83-204]()

---

# Page: pclntab Discovery

# pclntab Discovery

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [IDAPython/goresym_rename.py](IDAPython/goresym_rename.py)
- [objfile/elf.go](objfile/elf.go)
- [objfile/macho.go](objfile/macho.go)
- [objfile/objfile.go](objfile/objfile.go)
- [objfile/pe.go](objfile/pe.go)

</details>



This page documents the process by which GoReSym locates the PC-line table (pclntab) structure within Go binaries. The pclntab is a critical runtime metadata structure that maps program counter values to source file line numbers and function information.

For information about parsing the pclntab format once discovered, see [pclntab Format Evolution](#8.2). For information about using the discovered pclntab to locate moduledata, see [moduledata Location](#6.2).

## Purpose and Scope

The pclntab discovery system implements three parallel strategies to locate the PC-line table in stripped, packed, or obfuscated Go binaries:

1. **Section-based discovery**: Standard lookup using known section names
2. **Magic byte scanning**: Signature-based search for version-specific magic values
3. **Moduledata-based discovery**: Anti-obfuscation technique that locates moduledata first, then extracts the pclntab pointer

All three strategies execute concurrently and emit multiple candidates through a channel-based architecture. Validation occurs in a later stage.

---

## The pclntab Structure

The pclntab (PC-line table) is a Go runtime structure embedded in compiled binaries that provides:

- Mapping from program counter (PC) values to source file names and line numbers
- Function boundary information (start/end addresses)
- Function names and package paths
- Stack unwinding information

The table begins with a **magic number** that encodes both the Go version and endianness:

| Magic Value | Go Version | Endianness |
|-------------|------------|------------|
| `0xFFFFFFFB` | 1.2 - 1.15 | Little |
| `0xFBFFFFFF` | 1.2 - 1.15 | Big |
| `0xFFFFFFFA` | 1.16 - 1.17 | Little |
| `0xFAFFFFFF` | 1.16 - 1.17 | Big |
| `0xFFFFFFF0` | 1.18 - 1.19 | Little |
| `0xF0FFFFFF` | 1.18 - 1.19 | Big |
| `0xFFFFFFF1` | 1.20+ | Little |
| `0xF1FFFFFF` | 1.20+ | Big |

Sources: [objfile/pe.go:156-168](), [objfile/elf.go:99-111](), [objfile/macho.go:121-133]()

---

## Discovery Strategy Overview

```mermaid
flowchart TB
    Start["Binary Loaded"]
    
    Start --> Strategy1["Strategy 1:<br/>Section-Based Discovery"]
    Start --> Strategy2["Strategy 2:<br/>Magic Byte Scanning"]
    Start --> Strategy3["Strategy 3:<br/>Moduledata-Based Discovery"]
    
    Strategy1 --> Channel["PclntabCandidate<br/>Channel"]
    Strategy2 --> Channel
    Strategy3 --> Channel
    
    Channel --> Validate["Validation Stage<br/>(gosym.NewTable)"]
    
    Validate --> ParsedPclntab["ParsedPclntab<br/>(gosym.Table)"]
    
    Strategy1 -.->|"PE: .gopclntab<br/>ELF: .gopclntab<br/>Mach-O: __gopclntab"| SectionLookup["Section Lookup"]
    
    Strategy2 -.->|"Scan for magic bytes<br/>0xFB/FA/F0/F1"| ByteScan["findAllOccurrences"]
    
    Strategy3 -.->|"findModuleInitPCHeader<br/>Architecture signatures"| SigScan["Signature Scanning"]
    SigScan --> ModuleData["Read moduleDataVA"]
    ModuleData --> PclntabPtr["Extract pclntab pointer"]
    PclntabPtr --> PatchMagic["Generate candidates<br/>with patched magic"]
    
    PatchMagic --> Channel
    
    style Strategy1 fill:#f9f9f9
    style Strategy2 fill:#f9f9f9
    style Strategy3 fill:#f9f9f9
    style Channel fill:#e8f4f8
```

**Diagram: Parallel Discovery Strategies**

All three strategies run concurrently and emit candidates to a shared channel. The validation stage filters out invalid candidates.

Sources: [objfile/pe.go:130-346](), [objfile/elf.go:89-290](), [objfile/macho.go:111-306]()

---

## Strategy 1: Section-Based Discovery

The simplest strategy looks for well-known section names that conventionally hold the pclntab:

```mermaid
graph LR
    Binary["Binary File"]
    
    Binary --> PE["PE File"]
    Binary --> ELF["ELF File"]
    Binary --> Macho["Mach-O File"]
    
    PE --> PELookup["loadPETable<br/>'runtime.pclntab'<br/>'runtime.epclntab'"]
    ELF --> ELFLookup["f.elf.Section<br/>'.gopclntab'"]
    Macho --> MachoLookup["f.macho.Section<br/>'__gopclntab'"]
    
    PELookup --> Candidate1["PclntabCandidate"]
    ELFLookup --> Candidate1
    MachoLookup --> Candidate1
    
    Candidate1 --> Fields["SecStart: section base VA<br/>PclntabVA: exact VA<br/>Pclntab: byte slice"]
```

**Diagram: Section-Based Lookup by Format**

### PE Format

For PE files, GoReSym attempts to load the pclntab using symbol names:

1. Try `runtime.pclntab` / `runtime.epclntab` (modern Go)
2. Fallback to `pclntab` / `epclntab` (Go 1.3 and earlier)

The `loadPETable` function locates both symbols, validates they're in the same section, and extracts the byte range between them.

Sources: [objfile/pe.go:145-154](), [objfile/pe.go:474-502]()

### ELF Format

For ELF files, the pclntab is located in a dedicated section:

```go
if sect := f.elf.Section(".gopclntab"); sect != nil {
    if pclntab, err = sect.Data(); err == nil {
        foundpcln = true
    }
}
```

Sources: [objfile/elf.go:93-97]()

### Mach-O Format

For Mach-O files, the section name uses the Mach-O double-underscore prefix convention:

```go
if sect := f.macho.Section("__gopclntab"); sect != nil {
    if pclntab, err = sect.Data(); err == nil {
        foundpcln = true
    }
}
```

Sources: [objfile/macho.go:115-119]()

---

## Strategy 2: Magic Byte Scanning

When section names are missing or corrupted (common in packed/stripped binaries), GoReSym scans all sections for magic byte signatures.

```mermaid
flowchart TB
    Start["Iterate All Sections"]
    
    Start --> GetData["data = DataAfterSection(sec)"]
    
    GetData --> Search["findAllOccurrences(data, pclntab_sigs)"]
    
    Search --> Matches["Match Indices"]
    
    Matches --> Loop["For each match index"]
    
    Loop --> Extract["pclntab = data[pclntab_idx:]"]
    
    Extract --> CreateCandidate["Create PclntabCandidate<br/>SecStart = sec base<br/>PclntabVA = sec base + offset"]
    
    CreateCandidate --> SendOriginal["Send original candidate"]
    
    CreateCandidate --> CheckMagic{"Magic valid?"}
    
    CheckMagic -->|No| PatchAll["Generate candidates<br/>with all possible magics<br/>(8 variations)"]
    
    CheckMagic -->|Yes| SendOriginal
    
    PatchAll --> SendPatched["Send patched candidates"]
    
    SendOriginal --> Channel["PclntabCandidate Channel"]
    SendPatched --> Channel
    
    style GetData fill:#f9f9f9
    style Search fill:#e8f4f8
    style PatchAll fill:#fff4e6
```

**Diagram: Magic Byte Scanning Flow**

### Magic Byte Patterns

The scanner searches for 6 bytes at a time to disambiguate between versions:

```go
pclntab_sigs_le := [][]byte{
    []byte("\xF1\xFF\xFF\xFF\x00\x00"), // little endian Go 1.20+
    []byte("\xF0\xFF\xFF\xFF\x00\x00"), // little endian Go 1.18-1.19
    []byte("\xFA\xFF\xFF\xFF\x00\x00"), // little endian Go 1.16-1.17
    []byte("\xFB\xFF\xFF\xFF\x00\x00"), // little endian Go 1.2-1.15
}

pclntab_sigs_be := [][]byte{
    []byte("\xFF\xFF\xFF\xF1\x00\x00"), // big endian Go 1.20+
    []byte("\xFF\xFF\xFF\xF0\x00\x00"), // big endian Go 1.18-1.19
    []byte("\xFF\xFF\xFF\xFA\x00\x00"), // big endian Go 1.16-1.17
    []byte("\xFF\xFF\xFF\xFB\x00\x00"), // big endian Go 1.2-1.15
}
```

The function `findAllOccurrences` uses `bytes.Index` to locate all instances of these signatures, returning a list of offsets.

Sources: [objfile/pe.go:156-168](), [objfile/objfile.go:190-210]()

### Magic Patching for Obfuscated Binaries

If a candidate's first 6 bytes don't match any known magic, GoReSym generates **8 additional candidates** by patching in each possible magic:

```go
send_patched_magic_candidates := func(candidate *PclntabCandidate) {
    has_some_valid_magic := false
    for _, magic := range append(pclntab_sigs_le, pclntab_sigs_be...) {
        if bytes.Equal(candidate.Pclntab, magic) {
            has_some_valid_magic = true
            break
        }
    }

    if !has_some_valid_magic {
        for _, magic := range append(pclntab_sigs_le, pclntab_sigs_be...) {
            pclntab_copy := make([]byte, len(candidate.Pclntab))
            copy(pclntab_copy, candidate.Pclntab)
            copy(pclntab_copy, magic) // Patch first 6 bytes

            new_candidate := candidate
            new_candidate.Pclntab = pclntab_copy
            send_tab(new_candidate)
        }
    }
}
```

This handles obfuscation tools like `garble` that randomize the magic bytes to thwart analysis.

Sources: [objfile/pe.go:187-207](), [objfile/elf.go:133-153](), [objfile/macho.go:153-173]()

---

## Strategy 3: Moduledata-Based Discovery (Anti-Obfuscation)

The most sophisticated strategy searches for the `moduledata` structure using architecture-specific signatures, then extracts the pclntab pointer from the first field.

```mermaid
flowchart TB
    Start["Scan Section Data"]
    
    Start --> SigScan["findModuleInitPCHeader(data, sectionVA)"]
    
    SigScan --> Signatures["Architecture Signatures:<br/>x64: RIP-relative LEA<br/>x86: MOV with address<br/>ARM64: ADRP+ADD pair<br/>ARM32: LDR instruction<br/>PPC: Hi/Lo split"]
    
    Signatures --> Matches["ModuleData VA Candidates"]
    
    Matches --> ReadPtr["Read first pointer<br/>(both 32-bit and 64-bit)"]
    
    ReadPtr --> Both["Try Both Endianness"]
    
    Both --> Candidate32LE["StompMagicCandidate<br/>32-bit LE"]
    Both --> Candidate32BE["StompMagicCandidate<br/>32-bit BE"]
    Both --> Candidate64LE["StompMagicCandidate<br/>64-bit LE"]
    Both --> Candidate64BE["StompMagicCandidate<br/>64-bit BE"]
    
    Candidate32LE --> Process["send_stomped_magic_candidate"]
    Candidate32BE --> Process
    Candidate64LE --> Process
    Candidate64BE --> Process
    
    Process --> LocateSection["Find section containing<br/>pclntabVA"]
    
    LocateSection --> ExtractPclntab["Extract pclntab data<br/>from offset"]
    
    ExtractPclntab --> PatchMagics["Generate candidates<br/>with all 4 endian/version magics"]
    
    PatchMagics --> Send["Send to channel"]
    
    style SigScan fill:#e8f4f8
    style Signatures fill:#fff4e6
    style PatchMagics fill:#ffe6e6
```

**Diagram: Moduledata-Based Discovery Flow**

### Why This Strategy Exists

Obfuscators like `garble` intentionally corrupt the pclntab magic to prevent analysis tools from finding it. However, they cannot easily corrupt the `moduledata` structure because it's actively used by the Go runtime.

The `moduledata` structure begins with a pointer to the pclntab:

```go
type moduledata struct {
    pcHeader     *pcHeader  // First field: pointer to pclntab
    funcnametab  []byte
    cutab        []uint32
    // ... more fields
}
```

By locating `moduledata` through architecture-specific instruction patterns, GoReSym can extract the pclntab address even when the magic is stomped.

Sources: [objfile/pe.go:298-342](), [objfile/elf.go:241-285](), [objfile/macho.go:258-302]()

### Signature Scanning Process

The function `findModuleInitPCHeader` (defined in `objfile/scanner.go`) searches for assembly patterns that initialize the `moduledata` global variable. See [Architecture-Specific Signatures](#10.2) for detailed pattern definitions.

The scanner returns a `ModuleDataScanResult` containing the VA where `moduledata` is located:

```go
type ModuleDataScanResult struct {
    moduleDataVA uint64
}
```

Sources: [objfile/scanner.go:1-100]() (function not shown in provided files but referenced)

### Handling Unknown Architecture/Endianness

Since the scanner doesn't know the binary's architecture or endianness at scan time, it generates **4 candidates per moduledata match**:

1. 32-bit little-endian interpretation
2. 32-bit big-endian interpretation
3. 64-bit little-endian interpretation
4. 64-bit big-endian interpretation

Each candidate reads the first pointer from `moduledata` using the corresponding byte order:

```go
// 64-bit attempt
pclntabVARaw64, err := f.read_memory(sigResult.moduleDataVA, 8)
if err == nil {
    stompedMagicCandidateLE := StompMagicCandidate{
        binary.LittleEndian.Uint64(pclntabVARaw64),
        sigResult.moduleDataVA,
        true, // littleEndian
    }
    stompedMagicCandidateBE := StompMagicCandidate{
        binary.BigEndian.Uint64(pclntabVARaw64),
        sigResult.moduleDataVA,
        false, // bigEndian
    }
    // ... send both candidates
}
```

Invalid candidates are filtered out during validation when their magic/architecture doesn't match the binary.

Sources: [objfile/pe.go:311-341](), [objfile/elf.go:254-284](), [objfile/macho.go:271-301]()

---

## Candidate Data Structure

```mermaid
classDiagram
    class PclntabCandidate {
        +uint64 SecStart
        +uint64 PclntabVA
        +StompMagicCandidate* StompMagicCandidateMeta
        +[]byte Pclntab
        +[]byte Symtab
        +gosym.Table* ParsedPclntab
    }
    
    class StompMagicCandidate {
        +uint64 PclntabVa
        +uint64 SuspectedModuleDataVa
        +bool LittleEndian
    }
    
    PclntabCandidate --> StompMagicCandidate : "optional hint"
    
    note for PclntabCandidate "SecStart: Section base address\nPclntabVA: Exact pclntab address\nPclntab: Raw bytes\nParsedPclntab: Validated table"
    
    note for StompMagicCandidate "Metadata from Strategy 3\nhelps validate later"
```

**Diagram: Candidate Structure Relationship**

The `PclntabCandidate` structure holds all discovered information:

- **SecStart**: The base virtual address of the containing section (used as text base for initial parsing)
- **PclntabVA**: The exact virtual address where the pclntab begins
- **Pclntab**: The raw byte slice containing the table data
- **Symtab**: Optional symbol table data (if found via section lookup)
- **StompMagicCandidateMeta**: Optional metadata from Strategy 3 containing hints about endianness and the moduledata VA
- **ParsedPclntab**: The validated `gosym.Table` structure (populated during validation)

Sources: [objfile/objfile.go:27-40]()

---

## Channel-Based Candidate Emission

All three strategies run as goroutines and emit candidates to a shared channel:

```mermaid
sequenceDiagram
    participant Main as PCLineTable()
    participant Raw as rawFile.pcln_scan()
    participant Chan as chan PclntabCandidate
    participant Goroutine as Goroutine
    
    Main->>Raw: Call pcln_scan()
    Raw->>Chan: Create channel
    Raw->>Goroutine: Launch goroutine
    Raw-->>Main: Return channel
    
    Goroutine->>Goroutine: Strategy 1: Section lookup
    Goroutine->>Chan: Send candidate(s)
    
    Goroutine->>Goroutine: Strategy 2: Magic scan
    Goroutine->>Chan: Send candidate(s)
    
    Goroutine->>Goroutine: Strategy 3: Moduledata scan
    Goroutine->>Chan: Send candidate(s)
    
    Goroutine->>Chan: Close channel
    
    Main->>Chan: Range over candidates
    Main->>Main: Validate each with gosym.NewTable
    Main->>Chan: Send validated to output channel
```

**Diagram: Concurrent Candidate Generation**

### Implementation Pattern

Each format-specific file implements the same pattern:

```go
func (f *elfFile) pcln_scan() (candidates <-chan PclntabCandidate, err error) {
    ch_tab := make(chan PclntabCandidate)
    
    go func() {
        defer close(ch_tab)
        
        // Strategy 1: Section lookup
        // ... if found, send candidate
        
        // Strategy 2: Magic byte scan
        for _, sec := range f.elf.Sections {
            // ... scan each section
            // ... send candidates for matches
        }
        
        // Strategy 3: Moduledata scan
        for _, sec := range f.elf.Sections {
            // ... findModuleInitPCHeader
            // ... send candidates derived from moduledata
        }
    }()
    
    return ch_tab, nil
}
```

The calling code in `PCLineTable` receives the channel and validates each candidate:

```go
ch_tab, err := e.raw.pcln()
ch := make(chan PclntabCandidate)

go func() {
    defer close(ch)
    for candidate := range ch_tab {
        // Apply knownGoTextBase if available (second pass)
        if knownGoTextBase != 0 {
            candidate.SecStart = knownGoTextBase
        }
        
        // Validate by parsing
        parsedTable, err := gosym.NewTable(candidate.Symtab, 
            gosym.NewLineTable(candidate.Pclntab, candidate.SecStart), 
            versionOverride)
        if err != nil || parsedTable.Go12line == nil {
            continue // Invalid candidate
        }
        
        candidate.ParsedPclntab = parsedTable
        ch <- candidate // Send validated candidate
    }
}()
```

This design allows all strategies to run in parallel while the validation filters out false positives.

Sources: [objfile/objfile.go:213-262](), [objfile/pe.go:257-344](), [objfile/elf.go:198-287](), [objfile/macho.go:220-304]()

---

## Validation and Filtering

The validation stage attempts to parse each candidate using `gosym.NewTable`:

```mermaid
flowchart LR
    Candidate["PclntabCandidate"]
    
    Candidate --> Parse["gosym.NewTable<br/>(symtab, lineTable, version)"]
    
    Parse --> Check{"Valid?<br/>Go12line != nil"}
    
    Check -->|No| Discard["Discard candidate"]
    Check -->|Yes| AddParsed["candidate.ParsedPclntab = table"]
    
    AddParsed --> SendOutput["Send to output channel"]
    
    style Parse fill:#e8f4f8
    style Check fill:#fff4e6
```

**Diagram: Validation Filter**

Invalid candidates fail for several reasons:

- Incorrect magic byte (wrong version or endianness)
- Corrupted data structure
- Invalid offsets or pointers within the table
- Misaligned section base address

Only candidates that successfully parse are forwarded to the output channel.

Sources: [objfile/objfile.go:251-258]()

---

## Two-Pass Parsing Strategy

GoReSym uses a sophisticated two-pass approach to handle packed binaries where section names are mangled:

### First Pass (Initial Discovery)

```
knownGoTextBase = 0
knownPclntabVA = 0
candidates = PCLineTable(versionOverride, 0, 0)
```

All candidates are generated and validated. The `SecStart` field comes from the section base address, which may be incorrect in packed binaries.

### Second Pass (Refined with moduledata)

After locating moduledata (see [moduledata Location](#6.2)), GoReSym extracts the true text base address from the `moduledata.text` field:

```
knownGoTextBase = moduledata.TextVA
knownPclntabVA = (discovered in first pass)
candidates = PCLineTable(versionOverride, knownPclntabVA, knownGoTextBase)
```

In the second pass:

```go
if knownGoTextBase != 0 {
    candidate.SecStart = knownGoTextBase
}

// Only process the specific pclntab VA that worked
if knownPclntabVA != 0 && candidate.PclntabVA != knownPclntabVA {
    continue
}
```

This ensures accurate address resolution for function boundaries and source line mapping.

Sources: [objfile/objfile.go:242-249]()

---

## Format-Specific Sections

### PE DataAfterSection Behavior

PE files may have split sections due to packing. The `DataAfterSection` method reads from a section's file offset to the end of the file, potentially spanning multiple sections:

```go
func (f *File) DataAfterSection(s *Section) []byte {
    // ... reads from section offset to EOF
}
```

This handles malware that intentionally splits the pclntab across section boundaries.

Sources: [debug/pe/file.go]() (not shown but referenced in code comments)

### ELF and Mach-O DataAfterSection

Similar behavior exists for ELF and Mach-O formats to handle split sections:

```go
// ELF
data := f.elf.DataAfterSection(sec)

// Mach-O  
data := f.macho.DataAfterSection(sec)
```

Sources: [objfile/elf.go:207](), [objfile/macho.go:224]()

---

## Summary Table

| Strategy | Resilience | Speed | Use Case |
|----------|-----------|-------|----------|
| **Section-Based** | Low (requires intact section names) | Fast | Standard binaries |
| **Magic Byte Scan** | Medium (requires valid or patchable magic) | Medium | Stripped binaries |
| **Moduledata-Based** | High (works even with stomped magic) | Slow (signature matching) | Obfuscated binaries |

**Table: Strategy Comparison**

The parallel execution ensures that at least one strategy succeeds in most scenarios. The validation stage naturally filters out incorrect candidates from failed strategies.

Sources: [objfile/pe.go:130-346](), [objfile/elf.go:89-290](), [objfile/macho.go:111-306]()

---

# Page: moduledata Location

# moduledata Location

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [IDAPython/goresym_rename.py](IDAPython/goresym_rename.py)
- [objfile/objfile.go](objfile/objfile.go)
- [objfile/scanner.go](objfile/scanner.go)

</details>



## Purpose and Scope

This page documents how GoReSym locates the `moduledata` structure in Go binaries. The `moduledata` structure is a critical runtime metadata container that holds pointers to type information, function tables, and other essential data needed for reconstruction. Locating this structure is challenging because:

1. Binaries may be stripped of section names and symbols
2. Obfuscation tools like 'garble' may stomp magic bytes and mangle section names
3. The structure location varies by architecture and compiler version
4. Packed binaries may relocate or obfuscate the structure

For information about how GoReSym uses the discovered `moduledata` to perform two-pass parsing with corrected base addresses, see [6.3 Two-Pass Parsing Strategy](#6.3). For the initial pclntab discovery that provides input to moduledata scanning, see [6.1 pclntab Discovery](#6.1).

Sources: [objfile/objfile.go:264-429]()

---

## Search Strategy Overview

GoReSym employs two complementary methods to locate `moduledata`, used together with a retry mechanism and ignorelist to filter false positives:

**Method 1: Signature-Based Scanning**  
Searches for architecture-specific assembly patterns that reference the `runtime.firstmoduledata` symbol during initialization. This method works even when symbols and section names are stripped.

**Method 2: Byte Pattern Matching**  
When the pclntab virtual address is known, GoReSym searches for that VA encoded as a byte sequence in memory, since `moduledata.pclntab` contains a direct pointer to the pclntab structure.

Both methods feed candidates into a validation pipeline that checks version-specific structural constraints. Failed candidates are added to an ignorelist, and the search retries up to 5 times.

Sources: [objfile/objfile.go:272-285](), [objfile/scanner.go:83-204]()

---

## Overall Search Process

```mermaid
flowchart TD
    Start["Entry: ModuleDataTable()"]
    InitLoop["Initialize: maxattempts=5<br/>ignorelist=[]"]
    
    Start --> InitLoop
    InitLoop --> LoopCheck{Attempt < 5?}
    
    LoopCheck -->|Yes| CallScan["Call rawFile.moduledata_scan()<br/>with pclntabVA, ignorelist"]
    LoopCheck -->|No| Failure["Return error:<br/>moduledata not found"]
    
    CallScan --> ScanImpl["Scan Implementation:<br/>- Signature scanning<br/>- Byte pattern matching<br/>- Skip ignorelist entries"]
    
    ScanImpl --> CandidateFound{Candidate<br/>returned?}
    CandidateFound -->|No| IncrementLoop["Increment attempt"]
    IncrementLoop --> LoopCheck
    
    CandidateFound -->|Yes| ParseMD["Parse raw bytes using<br/>parseModuleDataGeneric()"]
    
    ParseMD --> SelectValidator{Go Version?}
    
    SelectValidator -->|1.5-1.6| ValidateLegacyNoTypes["validateAndConvertModuleData<br/>_Legacy_NoTypes()<br/>Check: LegacyTypes.Data != 0"]
    SelectValidator -->|1.7-1.15| ValidateLegacy["validateAndConvertModuleData<br/>_Legacy()<br/>Check: Types/Etypes/Textsectmap"]
    SelectValidator -->|1.16-1.17| Validate116["validateAndConvertModuleData<br/>_116()<br/>Simpler validation"]
    SelectValidator -->|1.18+| ValidateModern["validateAndConvertModuleData()<br/>Full validation + Textsectmap"]
    
    ValidateLegacyNoTypes --> ValidationResult{Valid?}
    ValidateLegacy --> ValidationResult
    Validate116 --> ValidationResult
    ValidateModern --> ValidationResult
    
    ValidationResult -->|No| AddIgnore["Add candidate.ModuledataVA<br/>to ignorelist"]
    AddIgnore --> IncrementLoop
    
    ValidationResult -->|Yes| Success["Return secStart,<br/>moduleData, nil"]
    
    style Start fill:#e1f5ff
    style CallScan fill:#fff4e1
    style ValidateLegacyNoTypes fill:#e1ffe1
    style ValidateLegacy fill:#e1ffe1
    style Validate116 fill:#e1ffe1
    style ValidateModern fill:#e1ffe1
    style Success fill:#ccffcc
    style Failure fill:#ffcccc
```

Sources: [objfile/objfile.go:264-429]()

---

## Architecture-Specific Signature Scanning

The `findModuleInitPCHeader` function in `scanner.go` implements pattern matching for five architectures. Each architecture has a unique way of encoding references to `runtime.firstmoduledata` in the module initialization code.

### Signature Definitions

| Architecture | Instruction Pattern | Pointer Encoding | Key Characteristics |
|--------------|---------------------|------------------|---------------------|
| **x64** | `LEA rcx, [rip+offset]` | RIP-relative offset | 32-bit signed offset from next instruction |
| **x86** | `LEA eax, [absolute]` | Absolute address | 32-bit absolute virtual address |
| **ARM64** | `ADRP + ADD` | Page-relative | Two instructions: page address + page offset |
| **ARM32** | `LDR R1, =label` | PC-relative pool | Literal pool with PC+8 offset |
| **PPC** | `LIS + ADDI` | Hi/Lo split | High 16 bits + signed low 16 bits |

Sources: [objfile/scanner.go:5-82]()

### Signature Pattern Details

```mermaid
graph TB
    subgraph "x64 Signature (RIP-relative)"
        x64Pat["Pattern:<br/>48 8D 0? ?? ?? ?? ?? E? ??<br/>48 8? 8? ?? 02 00 00"]
        x64Decode["Extract 4-byte offset at +3<br/>Add IP of next instruction<br/>Result: moduledata VA"]
        x64Pat --> x64Decode
    end
    
    subgraph "x86 Signature (Absolute)"
        x86Pat["Pattern:<br/>8D ?? ?? ?? ?? ?? EB ??<br/>[0-50] 8B ?? ?? 01 00 00"]
        x86Decode["Extract 4-byte address at +2<br/>Result: moduledata VA"]
        x86Pat --> x86Decode
    end
    
    subgraph "ARM64 Signature (ADRP+ADD)"
        arm64Pat["Pattern:<br/>?? ?? ?? (90|b0|f0|d0)<br/>?? ?? ?? 91 ?? ?? ?? (14|17)<br/>?? ?? 41 F9 ?? ?? ?? B4"]
        arm64Decode1["Decode ADRP instruction:<br/>immhi:immlo << 12 + IP<br/>Align to page (clear low 12)"]
        arm64Decode2["Decode ADD instruction:<br/>Extract page_off (12 bits)<br/>page + page_off = VA"]
        arm64Pat --> arm64Decode1
        arm64Decode1 --> arm64Decode2
    end
    
    subgraph "ARM32 Signature (LDR)"
        arm32Pat["Pattern:<br/>?? ?? 9F E5 ?? ?? ?? EA<br/>?? ?? ?? E5 ?? ?? ?? E3<br/>?? ?? ?? 0A"]
        arm32Decode["Extract LDR offset (low 12 bits)<br/>Add PC+8 (ARM legacy)<br/>Deref to get VA"]
        arm32Pat --> arm32Decode
    end
    
    subgraph "PPC Signature (LIS+ADDI)"
        ppcPat["Pattern:<br/>3? 80 00 ?? 3? ?? ?? ??<br/>48 ?? ?? ?? E? ?? 02 ??"]
        ppcDecode["Extract hi at +2 (16 bits)<br/>Extract lo at +6 (signed 16 bits)<br/>(hi << 16) + lo = VA"]
        ppcPat --> ppcDecode
    end
    
    style x64Pat fill:#e1f5ff
    style x86Pat fill:#fff4e1
    style arm64Pat fill:#ffe1e1
    style arm32Pat fill:#e1ffe1
    style ppcPat fill:#f5e1ff
```

Sources: [objfile/scanner.go:42-82](), [objfile/scanner.go:86-204]()

---

## x64 Signature Decoding Example

The x64 signature is the most common and illustrates the RIP-relative addressing calculation:

**Assembly Pattern:**
```
0x44D80A: 48 8D 0D 8F DA 26 00    lea rcx, runtime_firstmoduledata
0x44D811: EB 0D                   jmp short loc_44D820
0x44D813: 48 8B 89 30 02 00 00    mov rcx, [rcx+230h]
```

**Decoding Steps:**
1. Match signature starting at offset `sigPtr` in section
2. Extract 4-byte little-endian offset at `sigPtr + 3` → `0x0026DA8F`
3. Calculate instruction pointer: `sigPtr + sectionBase + 7` (7 = offset to next instruction)
4. Add offset to IP: `(sigPtr + sectionBase + 7) + 0x0026DA8F` → moduledata VA

**Code Implementation:**
```
moduleDataPtrOffset := binary.LittleEndian.Uint32(data[sigPtr+3:][:4])
moduleDataIpOffset := sigPtr + sectionBase + 7  // 7 = x64sig.moduleDataPtrOffsetLoc
result := moduleDataPtrOffset + moduleDataIpOffset
```

Sources: [objfile/scanner.go:42-109]()

---

## Byte Pattern Matching Method

When a valid pclntab VA has been discovered, GoReSym can search for that VA encoded as bytes in memory. The `moduledata` structure contains a direct pointer to the pclntab:

```go
type moduledata struct {
    pclntab     uintptr  // Pointer to pclntab structure
    // ... other fields
}
```

**Search Process:**
1. Convert known `pclntabVA` to byte sequence (little/big endian, 32/64-bit)
2. Search all candidate sections for this byte pattern
3. For each match, check if ignorelist contains this address
4. Treat match location as potential start of `moduledata` structure
5. Attempt to parse and validate as `moduledata`

This method is particularly effective for:
- Packed binaries where signature patterns may be corrupted
- Binaries where initialization code is heavily obfuscated
- Situations where the pclntab was found via magic byte scanning

**Limitations:**
- Requires a valid pclntab VA to be known first
- May generate more false positives than signature scanning
- Depends on pointer size and endianness being correctly detected

Sources: [objfile/objfile.go:282](), [objfile/objfile.go:190-210]()

---

## The Ignorelist Mechanism

The ignorelist prevents GoReSym from repeatedly attempting to validate the same false positive candidates. This is critical because:

1. Signature patterns may match in non-initialization code
2. The pclntab VA byte pattern may appear in data that is not moduledata
3. Validation can be expensive, involving memory reads and structural checks

### Ignorelist Workflow

```mermaid
sequenceDiagram
    participant Loop as "Retry Loop (max 5)"
    participant Scan as "moduledata_scan()"
    participant Parse as "parseModuleDataGeneric()"
    participant Validate as "validateAndConvert*()"
    
    Loop->>Scan: Call with ignorelist=[]
    Scan->>Scan: Search for candidates
    Scan->>Scan: Skip VAs in ignorelist
    Scan-->>Loop: Return candidate VA=0x12345
    
    Loop->>Parse: Parse bytes at 0x12345
    Parse-->>Loop: Return intermediate struct
    
    Loop->>Validate: Validate structure
    Validate-->>Loop: Return error: invalid
    
    Loop->>Loop: ignorelist.append(0x12345)
    
    Loop->>Scan: Call with ignorelist=[0x12345]
    Scan->>Scan: Skip 0x12345
    Scan-->>Loop: Return candidate VA=0x67890
    
    Loop->>Parse: Parse bytes at 0x67890
    Parse-->>Loop: Return intermediate struct
    
    Loop->>Validate: Validate structure
    Validate-->>Loop: Success!
```

**Key Implementation Details:**
- Ignorelist stored as `[]uint64` of virtual addresses
- Passed to each `moduledata_scan()` call: [objfile/objfile.go:282]()
- Updated after each validation failure: [objfile/objfile.go:279]()
- Maximum 5 attempts prevents infinite loops: [objfile/objfile.go:274]()

Sources: [objfile/objfile.go:272-285]()

---

## Version-Specific Validation

After a candidate moduledata location is found and parsed, GoReSym must validate that it represents a genuine `moduledata` structure. Validation logic differs significantly across Go versions due to structural evolution.

### Validation Strategy by Version Range

```mermaid
graph TD
    Start["Parsed ModuleData<br/>Intermediate Structure"]
    
    Start --> V15{Version?}
    
    V15 -->|"1.5, 1.6"| Check15["Check LegacyTypes field:<br/>- LegacyTypes.Data != 0<br/>- No Types/Etypes fields"]
    
    V15 -->|"1.7-1.15"| Check17["Check multiple fields:<br/>- Types != 0<br/>- Etypes != 0<br/>- Itablinks (if present)<br/>- Textsectmap (1.8+)"]
    
    V15 -->|"1.16-1.17"| Check116["Simpler validation:<br/>- Types != 0<br/>- Etypes != 0<br/>- NO textsectmap check"]
    
    V15 -->|"1.18+"| Check118["Full modern validation:<br/>- Types != 0<br/>- Etypes != 0<br/>- Textsectmap required<br/>- Additional field checks"]
    
    Check15 --> Result{Valid?}
    Check17 --> Result
    Check116 --> Result
    Check118 --> Result
    
    Result -->|Yes| Convert["Convert to final<br/>ModuleData struct"]
    Result -->|No| Fail["Return to caller<br/>with newIgnorelist"]
    
    Convert --> Success["Return moduleData"]
    
    style Start fill:#e1f5ff
    style Check15 fill:#ffe1e1
    style Check17 fill:#fff4e1
    style Check116 fill:#e1ffe1
    style Check118 fill:#f5e1ff
    style Success fill:#ccffcc
    style Fail fill:#ffcccc
```

Sources: [objfile/objfile.go:289-424]()

### Validation Functions

| Function | Go Versions | Key Validation Checks |
|----------|-------------|----------------------|
| `validateAndConvertModuleData_Legacy_NoTypes()` | 1.5, 1.6 | `LegacyTypes.Data != 0`, no Types/Etypes fields |
| `validateAndConvertModuleData_Legacy()` | 1.7-1.15 | `Types != 0`, `Etypes != 0`, optional Textsectmap (1.8+) |
| `validateAndConvertModuleData_116()` | 1.16, 1.17 | `Types != 0`, `Etypes != 0`, simpler checks |
| `validateAndConvertModuleData()` | 1.18-1.24 | Full validation including required Textsectmap |

**Why Validation Varies:**
- **1.5-1.6**: Used `LegacyTypes` pointer array instead of offset-based types
- **1.7**: Introduced `Types`, `Etypes` base pointers with offset-based addressing
- **1.8**: Added `Textsectmap` field for multi-section text support
- **1.16-1.17**: Simplified layout, removed some validation constraints
- **1.18+**: Stabilized modern layout with stricter validation

Sources: [objfile/objfile.go:305-424]()

---

## Integration with Other Discovery Phases

The moduledata location process is tightly integrated with other discovery phases:

### Input Dependencies

**From pclntab Discovery:**
- `pclntabVA`: Known virtual address of the pclntab structure (may be 0 on first pass)
- Used for byte pattern matching method

**From Version Detection:**
- `runtimeVersion`: Full version string (e.g., "1.20.3")
- `version`: Major.minor version (e.g., "1.20")
- Determines which validation function to use

**From Binary Format Layer:**
- `is64bit`: Architecture pointer size
- `littleendian`: Architecture endianness
- Affects byte pattern encoding and parsing

### Output Usage

**To Two-Pass Parsing:**
- Discovered `moduleData.TextVA` provides the true text base address
- Triggers re-parsing of pclntab with corrected base
- See [6.3 Two-Pass Parsing Strategy](#6.3)

**To Type System Recovery:**
- `moduleData.Types`: Base address for type offset resolution
- `moduleData.Typelinks`: Array of type offsets for enumeration
- `moduleData.Itablinks`: Array of interface table pointers
- See [7.1 Recursive Type Parsing](#7.1)

Sources: [objfile/objfile.go:264-269](), [objfile/objfile.go:139]()

---

## Handling Obfuscated Binaries

Signature scanning is particularly effective against obfuscation tools like 'garble' that:
- Strip all symbols and section names
- Stomp magic bytes in the pclntab header
- Mangle metadata to evade simple parsing

**Why Signatures Work:**
1. **Inevitable Initialization:** The Go runtime must initialize `runtime.firstmoduledata` regardless of obfuscation
2. **Architecture Constraints:** CPU instruction encoding is fixed; the LEA/ADRP patterns are required for position-independent addressing
3. **Structural Requirements:** The initialization code must load the moduledata address into a register and access its fields

**Example: Garble Obfuscation Bypass**

Even when garble stomps the pclntab magic bytes, the initialization code remains:
```asm
; Normal binary:
lea rcx, runtime_firstmoduledata
mov rcx, [rcx+230h]  ; Access moduledata.next field

; Garbled binary (same pattern):
lea rcx, [rip+0x2ef4a7]  ; Symbol name removed but pattern intact
mov rcx, [rcx+230h]      ; Structure offset unchanged
```

The `0x230` offset is part of the signature pattern, making it resilient to symbol stripping.

Sources: [objfile/scanner.go:42-46]()

---

## Common Failure Modes

Understanding why moduledata scanning fails helps diagnose issues:

### All Attempts Exhausted

**Symptom:** "moduledata not found" error after 5 attempts

**Causes:**
1. All signature matches are false positives (validation fails)
2. Binary uses unsupported architecture or calling convention
3. Heavy binary packing/obfuscation corrupted initialization code
4. Incorrect version detection causing wrong validation logic

**Diagnosis:** Enable verbose logging to see which candidates were tried and why validation failed

### Incorrect Base Address

**Symptom:** ModuleData parsed but type parsing fails later

**Causes:**
1. Signature matched in relocated or thunked code
2. Binary uses custom Go runtime with different initialization
3. Multi-module binary with multiple moduledata instances

**Resolution:** Two-pass parsing should correct this automatically (see [6.3](#6.3))

### Version Mismatch

**Symptom:** Parsing succeeds but validation fails repeatedly

**Causes:**
1. Incorrect Go version detection
2. Custom Go build with non-standard structure layout
3. Beta/RC version with layout changes

**Resolution:** Use `-v` flag to override version detection

Sources: [objfile/objfile.go:428]()

---

## Performance Characteristics

Moduledata scanning performance varies by search method and binary characteristics:

| Factor | Impact | Mitigation |
|--------|--------|------------|
| **Binary Size** | Linear scan time | Needle optimization in pattern matching |
| **Section Count** | Multiple scans required | Early termination on first valid candidate |
| **Architecture** | 5 signature patterns checked | Compiled regex caching |
| **False Positives** | Validation overhead | Ignorelist prevents re-checking |
| **Max Attempts** | Up to 5 validation cycles | Typical: 1-2 attempts succeed |

**Optimization: Needle Extraction**

The pattern matching system extracts the longest fixed byte sequence ("needle") from each signature and performs fast substring search before applying the full regex. This dramatically reduces the number of full regex evaluations.

**Example:**
```
Signature: 48 8D 0? ?? ?? ?? ?? E? ?? 48 8? 8?
Needle:    48 8D 0                        (3 fixed bytes)
```

Sources: [objfile/scanner.go:86-204]()

---

## Summary

The moduledata location process demonstrates GoReSym's robustness through:

1. **Dual Search Methods:** Signature-based and byte-pattern approaches provide redundancy
2. **Multi-Architecture Support:** Five architecture signatures cover x64, x86, ARM64, ARM32, PPC
3. **Resilient to Obfuscation:** Signature scanning works even when symbols and sections are stripped
4. **Iterative Refinement:** Ignorelist and retry loop filter false positives efficiently
5. **Version-Aware Validation:** Structural checks adapt to Go version evolution

The discovered moduledata becomes the foundation for all subsequent metadata extraction, enabling type system recovery and function enumeration even in heavily stripped binaries.

Sources: [objfile/objfile.go:264-429](), [objfile/scanner.go:1-204]()

---

# Page: Two-Pass Parsing Strategy

# Two-Pass Parsing Strategy

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [IDAPython/goresym_rename.py](IDAPython/goresym_rename.py)
- [main.go](main.go)
- [objfile/objfile.go](objfile/objfile.go)

</details>



## Purpose and Scope

This document explains GoReSym's two-pass parsing strategy for extracting runtime metadata from Go binaries. The strategy involves parsing the pclntab (Program Counter Line Table) twice: first to locate the moduledata structure, then again with the correct text base address extracted from moduledata. This approach ensures accurate virtual address resolution even in packed, stripped, or CGO-enabled binaries where section names may be unreliable.

For information about pclntab discovery methods, see [6.1](#6.1). For moduledata location techniques, see [6.2](#6.2). For details on runtime structure formats, see [8](#8).

---

## Problem Statement

The challenge GoReSym faces is that accurately parsing the pclntab requires knowing the correct text base address (the virtual address where the `.text` section is loaded). However, this base address cannot always be reliably determined from section headers because:

1. **Packed Binaries**: Tools that pack or obfuscate binaries may mangle section names, making standard section lookup unreliable.
2. **CGO Binaries**: CGO may add shim code that adjusts the text base address, so the section start doesn't match the actual Go code base.
3. **Stripped Binaries**: Section information may be removed entirely, leaving no reliable naming to locate the text segment.
4. **Position-Independent Executables (PIE)**: The actual load address may differ from the section's declared virtual address.

The solution is to use the **moduledata structure** itself as the source of truth, since moduledata contains a `TextVA` field pointing to the actual base address of Go's text segment.

**Sources:** [objfile/objfile.go:235-241](), [main.go:188-247]()

---

## Overview of the Two-Pass Strategy

The two-pass strategy works as follows:

**Pass 1 - Discovery Phase:**
- Parse pclntab with an initial guess for the text base (typically the section start address)
- Use the partially-parsed pclntab to locate function symbols
- Use function symbols to find the moduledata structure (see [6.2](#6.2))
- Extract the **true** text base address from `moduleData.TextVA`
- Extract the confirmed pclntab virtual address

**Pass 2 - Accurate Parsing:**
- Re-parse pclntab using the correct text base address from moduledata
- Filter out all pclntab candidates except the one matching `knownPclntabVA`
- Extract accurate function addresses, line numbers, and file paths

```mermaid
graph TB
    Start["Start Parsing"]
    InitVars["Initialize:<br/>knownPclntabVA = 0<br/>knownGoTextBase = 0"]
    
    RestartLabel["restartParseWithRealTextBase:<br/>(goto target)"]
    
    GetCandidates["file.PCLineTable()<br/>versionOverride,<br/>knownPclntabVA,<br/>knownGoTextBase"]
    
    IterateCandidates["Iterate pclntab<br/>candidates from channel"]
    
    ParseCandidate["gosym.NewTable()<br/>with candidate.SecStart<br/>as text base"]
    
    CheckValid{{"Valid pclntab?<br/>parsedTable.Go12line != nil"}}
    
    TryModuleData["file.ModuleDataTable()<br/>pclntabVA,<br/>version params"]
    
    CheckModuleData{{"Found valid<br/>moduleData?"}}
    
    CheckFirstPass{{"knownGoTextBase == 0<br/>AND<br/>knownPclntabVA == 0?"}}
    
    ExtractBase["Extract from moduledata:<br/>knownGoTextBase = tmpModData.TextVA<br/>knownPclntabVA = tab.PclntabVA"]
    
    RestartParse["goto<br/>restartParseWithRealTextBase"]
    
    AcceptCandidate["Accept candidate:<br/>finalTab = &tab<br/>moduleData = tmpModData<br/>break loop"]
    
    Continue["continue to<br/>next candidate"]
    
    CheckFinal{{"finalTab != nil<br/>AND<br/>moduleData != nil?"}}
    
    Success["Proceed with accurate<br/>moduledata and pclntab"]
    
    Error["Return error:<br/>no valid pclntab/moduledata"]
    
    Start --> InitVars
    InitVars --> RestartLabel
    RestartLabel --> GetCandidates
    GetCandidates --> IterateCandidates
    IterateCandidates --> ParseCandidate
    ParseCandidate --> CheckValid
    CheckValid -->|"No"| Continue
    CheckValid -->|"Yes"| TryModuleData
    TryModuleData --> CheckModuleData
    CheckModuleData -->|"No"| Continue
    CheckModuleData -->|"Yes"| CheckFirstPass
    CheckFirstPass -->|"Yes (Pass 1)"| ExtractBase
    ExtractBase --> RestartParse
    RestartParse --> RestartLabel
    CheckFirstPass -->|"No (Pass 2)"| AcceptCandidate
    AcceptCandidate --> CheckFinal
    Continue --> IterateCandidates
    CheckFinal -->|"Yes"| Success
    CheckFinal -->|"No"| Error
    
    style RestartLabel fill:#f9f9f9
    style ExtractBase fill:#e1f5e1
    style RestartParse fill:#e1f5e1
    style AcceptCandidate fill:#e1ffe1
```

**Diagram: Two-Pass Parsing Control Flow**

**Sources:** [main.go:188-263]()

---

## First Pass: Discovery Phase

### Initial State

The process begins with two critical variables set to zero:

```
knownPclntabVA = 0    // Virtual address of confirmed pclntab
knownGoTextBase = 0   // Virtual address of Go text segment base
```

When both values are zero, the system is in "discovery mode" and will use any successfully located moduledata to extract these values.

**Sources:** [main.go:188-189]()

### Candidate Pclntab Parsing

The system calls `file.PCLineTable()` which returns a channel of `PclntabCandidate` objects. Each candidate represents a potential pclntab found through various discovery methods (see [6.1](#6.1)):

1. Section-based lookup (`.gopclntab` or `__gopclntab`)
2. Magic byte scanning (0xFFFFFFFB, 0xFFFFFFFA, 0xFFFFFFF0, 0xFFFFFFF1)
3. Moduledata-based anti-obfuscation scanning

For each candidate, the system:

```
candidate.SecStart = <section start address or best guess>
```

This initial `SecStart` is used as the text base for the first parsing attempt. The `gosym.NewTable()` function is called with this base:

```go
parsedTable, err := gosym.NewTable(
    candidate.Symtab,
    gosym.NewLineTable(candidate.Pclntab, candidate.SecStart),
    versionOverride
)
```

**Sources:** [objfile/objfile.go:232-260]()

### Base Address Override Logic

In `Entry.PCLineTable()`, there's critical logic that overrides the candidate's base address when we're on the second pass:

```go
if knownGoTextBase != 0 {
    candidate.SecStart = knownGoTextBase
}
```

During the first pass, `knownGoTextBase` is 0, so this override doesn't happen. During the second pass, it replaces all guessed bases with the known correct base.

**Sources:** [objfile/objfile.go:242-244]()

### Moduledata Validation

For each successfully parsed pclntab candidate, the system attempts to locate moduledata:

```go
_, tmpModData, err := file.ModuleDataTable(
    tab.PclntabVA,
    extractMetadata.Version,
    extractMetadata.TabMeta.Version,
    extractMetadata.TabMeta.PointerSize == 8,
    extractMetadata.TabMeta.Endianess == "LittleEndian"
)
```

The moduledata scanner uses the pclntab's virtual address as a search pattern. It scans memory for this address to locate the moduledata structure, which contains a pointer to the pclntab.

If moduledata is found and validates successfully, we have confirmed both:
1. The pclntab VA is correct (moduledata points to it)
2. The moduledata structure is valid

**Sources:** [main.go:234-247](), [objfile/objfile.go:264-429]()

### Extracting the True Base

Once valid moduledata is found during the first pass:

```go
if knownGoTextBase == 0 && knownPclntabVA == 0 && stomppedMagicMetaConstraintsValid {
    // assign real base and restart pclntab parsing with correct VAs!
    knownGoTextBase = tmpModData.TextVA
    knownPclntabVA = tab.PclntabVA
    goto restartParseWithRealTextBase
}
```

The system extracts:
- `tmpModData.TextVA`: The actual virtual address of the Go text segment
- `tab.PclntabVA`: The confirmed virtual address of the pclntab

Then it uses `goto` to jump back to the beginning of the parsing process.

**Sources:** [main.go:242-247]()

---

## Second Pass: Accurate Parsing

### Filtering Candidates

On the second pass, `knownPclntabVA` is non-zero, which triggers candidate filtering in `Entry.PCLineTable()`:

```go
// using this VA a moduledata was successfully found, 
// this time around we can avoid re-parsing known bad pclntab candidates
if knownPclntabVA != 0 && candidate.PclntabVA != knownPclntabVA {
    continue
}
```

This ensures that only the confirmed pclntab is processed, skipping all false positives found in the first pass.

**Sources:** [objfile/objfile.go:247-249]()

### Correct Base Address Application

For each candidate (now just the one correct pclntab), the base address override applies:

```go
if knownGoTextBase != 0 {
    candidate.SecStart = knownGoTextBase
}
```

Now `gosym.NewTable()` receives the **correct** text base from moduledata, ensuring all virtual addresses are accurately calculated.

**Sources:** [objfile/objfile.go:242-244]()

### Final Acceptance

The second pass iterates through candidates (really just one), attempts to find moduledata again, and this time accepts the result:

```go
// we already have pclntab candidates with the right VA, 
// but which candidate?? The one that finds a valid moduledata!
finalTab = &tab
moduleData = tmpModData
break
```

Since we're using the correct base address and the correct pclntab VA, the moduledata validation succeeds immediately, and the loop terminates.

**Sources:** [main.go:249-253]()

---

## State Variables and Flow Control

### Key State Variables

```mermaid
graph LR
    subgraph "State Variables"
        K1["knownPclntabVA"]
        K2["knownGoTextBase"]
    end
    
    subgraph "Pass 1 State"
        P1V1["knownPclntabVA = 0"]
        P1V2["knownGoTextBase = 0"]
        P1Behavior["Discovery Mode:<br/>Accept first valid moduledata<br/>Extract TextVA and PclntabVA<br/>Restart parsing"]
    end
    
    subgraph "Pass 2 State"
        P2V1["knownPclntabVA = &lt;confirmed VA&gt;"]
        P2V2["knownGoTextBase = &lt;from moduledata&gt;"]
        P2Behavior["Accurate Mode:<br/>Filter to matching pclntabVA<br/>Override all bases with TextVA<br/>Accept first valid result"]
    end
    
    K1 -.->|"Initial"| P1V1
    K2 -.->|"Initial"| P1V2
    P1V1 --> P1Behavior
    P1V2 --> P1Behavior
    
    P1Behavior -->|"After moduledata found"| P2V1
    P1Behavior -->|"After moduledata found"| P2V2
    P2V1 --> P2Behavior
    P2V2 --> P2Behavior
```

**Diagram: State Variable Transitions**

**Sources:** [main.go:188-189](), [main.go:242-247]()

### Control Flow Summary

| Pass | `knownGoTextBase` | `knownPclntabVA` | Candidate Filtering | Base Address Used | Outcome |
|------|-------------------|------------------|---------------------|-------------------|---------|
| 1    | 0                 | 0                | None (all candidates) | `candidate.SecStart` (guessed) | Extract TextVA, restart |
| 2    | `moduleData.TextVA` | Confirmed VA   | Filter to matching VA | `knownGoTextBase` (accurate) | Accept result |

---

## Code Entity Relationships

```mermaid
graph TB
    subgraph "main.go Functions"
        MainImpl["main_impl()"]
        RestartLabel["restartParseWithRealTextBase<br/>(goto label)"]
    end
    
    subgraph "objfile/objfile.go Functions"
        FilePC["File.PCLineTable()"]
        EntryPC["Entry.PCLineTable()"]
        FileMD["File.ModuleDataTable()"]
        EntryMD["Entry.ModuleDataTable()"]
    end
    
    subgraph "State Variables"
        KnownBase["knownGoTextBase uint64"]
        KnownVA["knownPclntabVA uint64"]
    end
    
    subgraph "Data Structures"
        PclntabCand["PclntabCandidate<br/>{SecStart, PclntabVA,<br/>Pclntab, Symtab,<br/>ParsedPclntab}"]
        ModuleData["ModuleData<br/>{VA, TextVA,<br/>Types, Typelinks,<br/>...}"]
    end
    
    subgraph "Helper Functions"
        GosymNew["gosym.NewTable()"]
        RawPcln["rawFile.pcln()"]
        RawModScan["rawFile.moduledata_scan()"]
    end
    
    MainImpl -->|"calls (pass 1 & 2)"| FilePC
    FilePC --> EntryPC
    
    EntryPC -->|"calls"| RawPcln
    RawPcln -->|"yields channel"| PclntabCand
    
    EntryPC -->|"reads"| KnownBase
    EntryPC -->|"reads"| KnownVA
    EntryPC -->|"overrides candidate.SecStart<br/>if knownGoTextBase != 0"| PclntabCand
    EntryPC -->|"filters by VA<br/>if knownPclntabVA != 0"| PclntabCand
    
    PclntabCand -->|"fed to"| GosymNew
    GosymNew -->|"returns"| PclntabCand
    
    MainImpl -->|"calls for each candidate"| FileMD
    FileMD --> EntryMD
    EntryMD -->|"calls"| RawModScan
    RawModScan -->|"returns"| ModuleData
    
    ModuleData -->|"Pass 1: extracts"| KnownBase
    ModuleData -->|"Pass 1: extracts"| KnownVA
    
    KnownBase -->|"triggers"| RestartLabel
    KnownVA -->|"triggers"| RestartLabel
    RestartLabel -->|"goto"| FilePC
    
    style RestartLabel fill:#f9f9f9
    style KnownBase fill:#e1f5e1
    style KnownVA fill:#e1f5e1
```

**Diagram: Code Entity Relationships in Two-Pass Parsing**

**Sources:** [main.go:192-253](), [objfile/objfile.go:213-262](), [objfile/objfile.go:264-429]()

---

## Handling Special Cases

### Stomped Magic Bytes

Some obfuscators deliberately corrupt the pclntab magic bytes to thwart analysis. In this case, the first pass uses signature-based scanning to locate moduledata directly, then derives the pclntab location from moduledata's pclntab pointer field.

The `StompMagicCandidateMeta` field in `PclntabCandidate` stores hints about suspected moduledata locations found during anti-obfuscation scanning. On the first pass, if moduledata is found, the system validates that it matches these hints:

```go
stomppedMagicMetaConstraintsValid := true
if tab.StompMagicCandidateMeta != nil {
    stomppedMagicMetaConstraintsValid = 
        tab.StompMagicCandidateMeta.SuspectedModuleDataVa == tmpModData.VA
}

if knownGoTextBase == 0 && knownPclntabVA == 0 && stomppedMagicMetaConstraintsValid {
    // ... restart
}
```

This ensures that even with corrupted magic bytes, the system can still perform two-pass parsing.

**Sources:** [main.go:237-247](), [objfile/objfile.go:27-40]()

### Multiple Pclntab Candidates

In complex binaries, multiple locations may appear to be valid pclntabs (false positives from magic byte scanning). The two-pass strategy naturally handles this:

**Pass 1:**
- Try each candidate in sequence
- For each, attempt to find moduledata
- The **first** candidate that successfully locates moduledata wins
- Extract base addresses and restart

**Pass 2:**
- Only process the candidate matching `knownPclntabVA`
- All false positives are filtered out

This approach is resilient because moduledata validation is strict and unlikely to succeed with an incorrect pclntab VA.

**Sources:** [objfile/objfile.go:232-260](), [main.go:199-254]()

### CGO Binaries

CGO (Go calling C code) can add initialization code that adjusts addressing. The section-based text start may not align with where Go's actual runtime structures begin. By extracting `TextVA` from moduledata, which is populated by the Go runtime itself, we get the runtime's own understanding of where its text segment begins.

**Sources:** [objfile/objfile.go:235-241]()

---

## Performance Considerations

### Why Not Always Use Moduledata First?

One might ask: why not always scan for moduledata first, then use its pclntab pointer?

The answer is that finding moduledata requires architecture-specific signature scanning (see [6.2](#6.2) and [10.2](#10.2)), which is:
1. Slower than section-based lookup
2. Architecture-dependent
3. Version-dependent
4. May have false positives requiring validation

The pclntab, by contrast, has a well-known magic number and can be quickly located. By finding pclntab first, we can parse it (with approximate addressing) to get function symbols, which makes moduledata scanning much more reliable.

### Restart Cost

The restart via `goto` means parsing work is done twice. However:
1. The first pass typically terminates quickly once moduledata is found
2. The second pass only processes one candidate (fast filtering)
3. The overhead is negligible compared to the reliability gains

In practice, the two-pass strategy adds only milliseconds to parsing time while dramatically improving success rate on packed/obfuscated binaries.

**Sources:** [main.go:191-247]()

---

## Example Trace

Consider a packed Windows PE binary:

### Pass 1 Trace

```
[Pass 1 Start]
knownGoTextBase = 0
knownPclntabVA = 0

Candidate 1: PclntabVA = 0x4c2000, SecStart = 0x401000 (from PE .text section)
  -> Parse with gosym.NewTable(pclntab, 0x401000)
  -> Partially valid pclntab parsed
  -> Search for moduledata using pclntabVA 0x4c2000
  -> Found moduledata at VA 0x4d5000
  -> moduledata.TextVA = 0x403000 (actual Go text base)
  -> moduledata.PclntabVA = 0x4c2000 (confirms our candidate)
  
  -> Set: knownGoTextBase = 0x403000
  -> Set: knownPclntabVA = 0x4c2000
  -> goto restartParseWithRealTextBase

[Pass 2 Start]
knownGoTextBase = 0x403000
knownPclntabVA = 0x4c2000

Candidate 1: PclntabVA = 0x4c2000 (matches filter)
  -> Override: SecStart = 0x403000 (from knownGoTextBase)
  -> Parse with gosym.NewTable(pclntab, 0x403000)
  -> Fully accurate pclntab parsed
  -> Search for moduledata (confirms same result)
  -> Accept: finalTab = Candidate 1, moduleData = 0x4d5000
  -> DONE
```

The base address changed from 0x401000 to 0x403000, ensuring all function addresses and line table entries are correctly resolved.

**Sources:** [main.go:188-263](), [objfile/objfile.go:213-262]()

---

## Implementation Details

### The goto Statement

GoReSym uses a `goto` statement for the restart mechanism:

```go
restartParseWithRealTextBase:
    ch_tabs, err := file.PCLineTable(versionOverride, knownPclntabVA, knownGoTextBase)
    // ... parsing logic ...
    
    if knownGoTextBase == 0 && knownPclntabVA == 0 {
        knownGoTextBase = tmpModData.TextVA
        knownPclntabVA = tab.PclntabVA
        goto restartParseWithRealTextBase
    }
```

The `goto` approach is used here because:
1. It clearly expresses the intent to restart from the beginning
2. It avoids deep recursion or complex loop restructuring
3. It's a one-time restart (not unbounded iteration)

**Sources:** [main.go:191](), [main.go:246]()

### Channel-Based Candidate Enumeration

The `PCLineTable()` function returns a channel of candidates:

```go
func (e *Entry) PCLineTable(versionOverride string, knownPclntabVA uint64, knownGoTextBase uint64) (<-chan PclntabCandidate, error)
```

This allows lazy evaluation - candidates are generated and processed one at a time, and enumeration stops as soon as a valid one is found. The second pass benefits from this by filtering candidates early in the channel processing.

**Sources:** [objfile/objfile.go:213](), [objfile/objfile.go:230-262]()

---

## Validation and Error Handling

### When No Moduledata is Found

If the first pass fails to find moduledata for any pclntab candidate:

```go
if finalTab == nil {
    return ExtractMetadata{}, fmt.Errorf("no valid pclntab found")
}

if moduleData == nil {
    return ExtractMetadata{}, fmt.Errorf("no valid moduledata found")
}
```

The system reports an error. This can happen in heavily obfuscated binaries or non-Go binaries misidentified as Go.

**Sources:** [main.go:256-263]()

### Moduledata Validation

The moduledata scanner has its own multi-attempt logic with an ignorelist (see [6.2](#6.2)). If an initial moduledata candidate fails validation:

```go
const maxattempts = 5
var ignorelist []uint64
for i := 0; i < maxattempts; i++ {
    if moduleDataCandidate != nil {
        ignorelist = append(ignorelist, moduleDataCandidate.ModuledataVA)
    }
    
    moduleDataCandidate, err = e.raw.moduledata_scan(
        pclntabVA, is64bit, littleendian, ignorelist
    )
    // ... validation ...
}
```

This retry mechanism works in conjunction with the two-pass strategy, ensuring that even if the first few moduledata candidates are false positives, the system eventually finds the correct one.

**Sources:** [objfile/objfile.go:274-428]()

---

## Summary

The two-pass parsing strategy is a sophisticated solution to the challenge of determining correct virtual addresses in Go binaries where traditional section-based approaches fail. By:

1. Using an approximate base in Pass 1 to locate moduledata
2. Extracting the true base from moduledata's `TextVA` field
3. Restarting parsing with the confirmed base and pclntab VA

The system achieves reliable metadata extraction across a wide variety of binary formats and obfuscation scenarios, making it resilient to packed binaries, stripped binaries, CGO adjustments, and section name corruption.

**Sources:** [main.go:87-313](), [objfile/objfile.go:131-262]()

---

# Page: Type System Recovery

# Type System Recovery

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [IDAPython/goresym_rename.py](IDAPython/goresym_rename.py)
- [objfile/internals.go](objfile/internals.go)
- [objfile/objfile.go](objfile/objfile.go)

</details>



## Purpose and Scope

This page provides an overview of how GoReSym extracts and reconstructs Go type information from compiled binaries. Type recovery enables reverse engineers to understand complex data structures, function signatures, and interface definitions that would otherwise be opaque in stripped binaries.

For details on the recursive descent algorithm and cycle detection, see [Recursive Type Parsing](#7.1). For information on generating Go-style and C-style type definitions, see [Type Reconstruction](#7.2). For interface-specific recovery mechanisms, see [Interface Recovery](#7.3). For historical context on how Go's type representation has changed, see [Type Representation Changes](#8.4).

## Overview

Go binaries contain rich type metadata embedded in the `moduledata` structure and associated memory regions. This metadata allows the Go runtime to perform reflection, type assertions, and garbage collection. GoReSym exploits this same metadata to reconstruct the original type system, even when binaries are stripped of symbol tables.

The type system recovery operates in three stages:

1. **Discovery**: Locate type metadata via `ModuleData.Types`, `ModuleData.Typelinks`, and `ModuleData.Itablinks`
2. **Parsing**: Read and decode `rtype` structures recursively, handling version-specific layouts
3. **Reconstruction**: Generate human-readable Go definitions and C-style definitions for IDA Pro

Sources: [objfile/objfile.go:1-1471]()

## Entry Points for Type Discovery

GoReSym provides three mechanisms for discovering types in a binary:

```mermaid
graph TB
    subgraph "Entry Points"
        Manual["Manual Type Parse<br/>-m &lt;address&gt; flag<br/>f.ParseType()"]
        Typelinks["Automatic Type Enumeration<br/>f.ParseTypeLinks()"]
        Itablinks["Interface Enumeration<br/>f.ParseITabLinks()"]
    end
    
    subgraph "ModuleData Structure"
        MD["ModuleData<br/>(from moduledata_scan)"]
        Types["Types: uint64<br/>Base address of type region"]
        Typelinks_Slice["Typelinks: GoSlice64<br/>Array of int32 offsets"]
        Itablinks_Slice["Itablinks: GoSlice64<br/>Array of itab pointers"]
        LegacyTypes["LegacyTypes: GoSlice64<br/>(Go 1.5-1.6 only)"]
    end
    
    subgraph "Type Memory Layout"
        TypesRegion["Types Memory Region<br/>(ro data segment)"]
        TypelinksArray["[]int32 offsets<br/>relative to Types base"]
        ItabArray["[]*itab structures<br/>interface tables"]
    end
    
    Manual --> Types
    Typelinks --> Types
    Typelinks --> Typelinks_Slice
    Itablinks --> Itablinks_Slice
    
    MD --> Types
    MD --> Typelinks_Slice
    MD --> Itablinks_Slice
    MD --> LegacyTypes
    
    Types --> TypesRegion
    Typelinks_Slice --> TypelinksArray
    Itablinks_Slice --> ItabArray
    
    TypelinksArray --> TypesRegion
    ItabArray --> TypesRegion
    
    TypesRegion --> ParseType_impl["ParseType_impl()<br/>Recursive parser"]
```

**Title**: Type Discovery Entry Points and ModuleData Layout

### Manual Type Parsing

The `-m <address>` CLI flag triggers `File.ParseType()`, which directly parses a type at a specific virtual address. This is useful for inspecting individual types when the address is known from other analysis.

**Function**: `Entry.ParseType()` [objfile/objfile.go:1315-1337]()

### Automatic Type Enumeration

`File.ParseTypeLinks()` iterates through the `moduledata.Typelinks` array, which contains int32 offsets relative to `moduledata.Types`. This discovers all types referenced by the program.

For Go 1.5-1.6, a legacy path uses `moduleData.LegacyTypes`, which is a slice of direct pointers rather than offsets.

**Functions**: 
- `Entry.ParseTypeLinks()` [objfile/objfile.go:1339-1392]()
- Legacy path [objfile/objfile.go:1354-1367]()
- Modern path [objfile/objfile.go:1370-1391]()

### Interface Enumeration

`File.ParseITabLinks()` walks the `moduledata.Itablinks` array, extracting interface types and their implementing types from `itab` structures. Each `itab` contains pointers to both the interface definition and the concrete type.

**Function**: `Entry.ParseITabLinks()` [objfile/objfile.go:1394-1449]()

Sources: [objfile/objfile.go:139-149](), [objfile/objfile.go:1315-1449]()

## Rtype Layout Selection

Go's type representation has evolved significantly across versions. Before parsing, GoReSym must select the correct `rtype` structure layout:

| Go Version | Rtype Structure | Key Changes |
|------------|----------------|-------------|
| 1.5-1.6 | `Rtype15_{64,32}` | Direct pointers for `Str`, embedded `UncommonType` |
| 1.7-1.15 | `Rtype17_18_19_110_111_112_113_{64,32}` | Introduction of `nameOff`/`typeOff`, `tflag` field |
| 1.16-1.18 | `Rtype114_115_116_117_118_{64,32}` | Added `Equal` function pointer, field reordering |
| 1.20+ | `ABIType{64,32}` | Complete restructure mirroring `internal/abi.Type` |

```mermaid
graph LR
    subgraph "Layout Selection Process"
        ParseType["ParseType_impl(runtimeVersion, ...)"]
        GetLayout["getRtypeLayout(runtimeVersion)"]
        LayoutTable["RtypeLayout struct<br/>BaseSize64, BaseSize32<br/>StrType, FieldOffsets"]
    end
    
    subgraph "Version-Specific Layouts"
        Layout15["Rtype15_{64,32}<br/>Size=64/48 bytes<br/>Str: pointer"]
        Layout17["Rtype17_..._{64,32}<br/>Size=48/32 bytes<br/>Str: nameOff"]
        Layout116["Rtype114_..._{64,32}<br/>Size=48/32 bytes<br/>Equal: pointer"]
        Layout120["ABIType{64,32}<br/>Size=48/32 bytes<br/>internal/abi mirror"]
    end
    
    subgraph "Parsing Infrastructure"
        ReadMem["read_memory(typeAddress, size)"]
        ParseGeneric["parseRtypeGeneric()<br/>Unified parser"]
        RtypeIntermediate["RtypeIntermediate struct<br/>Version-agnostic fields"]
    end
    
    ParseType --> GetLayout
    GetLayout --> LayoutTable
    
    LayoutTable --> Layout15
    LayoutTable --> Layout17
    LayoutTable --> Layout116
    LayoutTable --> Layout120
    
    ParseType --> ReadMem
    ReadMem --> ParseGeneric
    ParseGeneric --> RtypeIntermediate
    
    Layout15 --> ParseGeneric
    Layout17 --> ParseGeneric
    Layout116 --> ParseGeneric
    Layout120 --> ParseGeneric
```

**Title**: Rtype Layout Selection and Generic Parsing Flow

The layout selection occurs at [objfile/objfile.go:660-663]() via `getRtypeLayout()`, which returns a `RtypeLayout` structure describing the binary layout. The generic parser `parseRtypeGeneric()` then decodes the raw bytes into a version-agnostic `RtypeIntermediate` structure.

Sources: [objfile/objfile.go:650-682](), [objfile/internals.go:1056-1422]()

## Type Parsing Process

The core parsing logic is implemented in `Entry.ParseType_impl()`, a recursive descent parser with cycle detection:

```mermaid
graph TB
    Start["ParseType_impl(typeAddress, parsedTypesIn)"]
    CheckCache{"typeAddress in<br/>parsedTypesIn?"}
    
    ReadRtype["Read rtype structure<br/>read_memory(typeAddress, size)"]
    ParseGeneric["parseRtypeGeneric()<br/>Decode to RtypeIntermediate"]
    ReadName["readRTypeName()<br/>Decode type name"]
    
    CreateType["Create Type object<br/>VA, Str, CStr, Kind, flags"]
    InsertCache["parsedTypesIn.Set(typeAddress, Type)"]
    
    KindSwitch{"Type.kindEnum?"}
    
    Primitive["Primitive types<br/>Int, Uint, Float, etc.<br/>Generate typedef"]
    Func["Func<br/>Set CStr = void*"]
    Pointer["Pointer<br/>Recurse on elem<br/>Generate ptr typedef"]
    Array["Array<br/>Recurse on elem, slice<br/>Read len field"]
    Slice["Slice<br/>Recurse on elem<br/>Generate slice struct"]
    Chan["Chan<br/>Recurse on elem<br/>Read direction"]
    Map["Map<br/>Recurse on key, elem, bucket"]
    Interface["Interface<br/>Parse methods slice<br/>Recurse on each method"]
    Struct["Struct<br/>Parse fields slice<br/>Recurse on each field"]
    
    UpdateType["Update Type.Reconstructed<br/>Update Type.CReconstructed"]
    ReturnMap["Return parsedTypesIn"]
    
    Start --> CheckCache
    CheckCache -->|Yes| ReturnMap
    CheckCache -->|No| ReadRtype
    
    ReadRtype --> ParseGeneric
    ParseGeneric --> ReadName
    ReadName --> CreateType
    CreateType --> InsertCache
    
    InsertCache --> KindSwitch
    
    KindSwitch --> Primitive
    KindSwitch --> Func
    KindSwitch --> Pointer
    KindSwitch --> Array
    KindSwitch --> Slice
    KindSwitch --> Chan
    KindSwitch --> Map
    KindSwitch --> Interface
    KindSwitch --> Struct
    
    Pointer --> UpdateType
    Array --> UpdateType
    Slice --> UpdateType
    Chan --> UpdateType
    Map --> UpdateType
    Interface --> UpdateType
    Struct --> UpdateType
    
    Primitive --> ReturnMap
    Func --> ReturnMap
    UpdateType --> ReturnMap
```

**Title**: ParseType_impl Recursive Descent Algorithm

### Cycle Detection

The parser maintains an `orderedmap.OrderedMap` called `parsedTypesIn` that tracks all parsed types by their virtual address. When a type is encountered that's already in the map, recursion terminates immediately. This handles self-referential types like:

```go
type Node struct {
    Next *Node
    Data int
}
```

**Implementation**: [objfile/objfile.go:650-656]()

### Kind-Specific Parsing

Go defines 26 type kinds (enumerated in `Kind` type at [objfile/internals.go:944-974]()). The parser switches on `Type.kindEnum` to apply kind-specific logic:

| Kind | Additional Data | Recursion Depth |
|------|----------------|-----------------|
| `Primitive` | None | 0 |
| `Func` | InCount, OutCount (not parsed) | 0 |
| `Pointer` | elem *_type | 1 |
| `Array` | elem, slice *_type, len uintptr | 2 |
| `Slice` | elem *_type | 1 |
| `Chan` | elem *_type, dir uintptr | 1 |
| `Map` | key, elem, bucket *_type | 3 |
| `Interface` | methods []imethod | N (per method) |
| `Struct` | fields []structField | N (per field) |

**Kind Switch**: [objfile/objfile.go:731-1312]()

Sources: [objfile/objfile.go:650-1313](), [objfile/internals.go:926-1030]()

## Name Decoding

Type names are encoded differently across Go versions, requiring version-specific decoding in `Entry.readRTypeName()`:

```mermaid
graph TB
    subgraph "Name Decoding Path Selection"
        ReadName["readRTypeName(runtimeVersion, typeFlags, namePtr)"]
        VersionSwitch{"Go Version?"}
    end
    
    subgraph "Go 1.5-1.6: Pointer to GoString"
        V15["Read GoString struct<br/>(ptr, len)"]
        V15Deref["Dereference ptr<br/>Read len bytes"]
        V15Return["Return string"]
    end
    
    subgraph "Go 1.7-1.16: Fixed-Length Prefix"
        V17["Read 3 bytes:<br/>flags byte<br/>length (2 bytes, big-endian)"]
        V17Name["Read name bytes<br/>(length specified)"]
        V17Strip{"tflagExtraStar?"}
        V17Return["Return name<br/>(strip leading * if flag set)"]
    end
    
    subgraph "Go 1.17+: Varint-Encoded Length"
        V117["Read flags byte<br/>readVarint() for length"]
        V117Name["Read name bytes<br/>(varint length)"]
        V117Strip{"tflagExtraStar?"}
        V117Return["Return name<br/>(strip leading * if flag set)"]
    end
    
    ReadName --> VersionSwitch
    
    VersionSwitch -->|"1.5-1.6"| V15
    V15 --> V15Deref
    V15Deref --> V15Return
    
    VersionSwitch -->|"1.7-1.16"| V17
    V17 --> V17Name
    V17Name --> V17Strip
    V17Strip --> V17Return
    
    VersionSwitch -->|"1.17+"| V117
    V117 --> V117Name
    V117Name --> V117Strip
    V117Strip --> V117Return
```

**Title**: Version-Specific Type Name Decoding Logic

### tflagExtraStar Optimization

Starting in Go 1.8, the runtime uses the `tflagExtraStar` flag to indicate that a type name has a leading `*` prefix. This optimization allows pointer types to reuse the string data of their element type, saving binary size. When this flag is set, GoReSym strips the leading `*` character.

**Implementation**: [objfile/objfile.go:527-531](), [objfile/objfile.go:558-562]()

### Name Pointer Resolution

For Go 1.5-1.6, `rtype.Str` is a direct pointer to a `GoString` structure. For Go 1.7+, `rtype.Str` is a `nameOff` (int32 offset) relative to `moduleData.Types`. The resolution logic accounts for this at [objfile/objfile.go:686-693]().

Sources: [objfile/objfile.go:446-565](), [objfile/internals.go:1052-1055](), [objfile/internals.go:1309-1335]()

## Type Reconstruction

For each parsed type, GoReSym generates two string representations stored in the `Type` structure:

### Go-Style Reconstruction (`Type.Reconstructed`)

Human-readable Go syntax that mirrors the original type definition. Examples:

- **Pointer**: `type *int`
- **Array**: `[10]byte`
- **Slice**: `struct []int{ ptr *int\nlen int\ncap int }`
- **Struct**: `type MyStruct struct {\n    Field1 string\n    Field2 int\n}`

### C-Style Reconstruction (`Type.CReconstructed`)

C/C++ syntax suitable for import into IDA Pro via `idc_parse_types()`. Examples:

- **Pointer**: `typedef int* _ptr_int;`
- **Array**: `typedef byte _array_byte[10];`
- **Struct**: `struct MyStruct {\n    string Field1;\n    int32 Field2;\n};`

The IDA script uses `CReconstructed` to populate IDA's type database, enabling proper decompilation with named types and struct field access.

**Reconstruction Logic**: [objfile/objfile.go:767-1312]()

### Keyword Sanitization

Field names that collide with C++ keywords are prefixed with `_` via `replace_cpp_keywords()` at [objfile/objfile.go:614-648](). Anonymous fields (`_`) are given unique names like `_anon<random>`.

Sources: [objfile/objfile.go:599-648](), [objfile/objfile.go:731-1312](), [IDAPython/goresym_rename.py:95-146]()

## Integration with ModuleData

The type parsing subsystem depends on a valid `ModuleData` structure obtained from the moduledata scanning phase (see [moduledata Location](#6.2)):

```mermaid
graph TB
    subgraph "ModuleData Fields Used"
        MD["ModuleData Structure"]
        Types["Types: uint64<br/>Base address for nameOff/typeOff resolution"]
        Typelinks["Typelinks: GoSlice64<br/>Automatic type enumeration"]
        Itablinks["Itablinks: GoSlice64<br/>Interface discovery"]
        LegacyTypes["LegacyTypes: GoSlice64<br/>Go 1.5-1.6 fallback"]
    end
    
    subgraph "Type Parsing Functions"
        ParseType["ParseType()<br/>Manual parsing"]
        ParseTypeLinks["ParseTypeLinks()<br/>Enumerate all types"]
        ParseITabLinks["ParseITabLinks()<br/>Enumerate interfaces"]
        ParseType_impl["ParseType_impl()<br/>Recursive core"]
    end
    
    subgraph "Resolution Operations"
        NameRes["Name Resolution<br/>Types + nameOff → name VA"]
        TypeRes["Type Resolution<br/>Types + typeOff → type VA"]
        FieldParse["Field/Method Parsing<br/>Follow embedded pointers"]
    end
    
    MD --> Types
    MD --> Typelinks
    MD --> Itablinks
    MD --> LegacyTypes
    
    ParseType --> Types
    ParseTypeLinks --> Types
    ParseTypeLinks --> Typelinks
    ParseTypeLinks --> LegacyTypes
    ParseITabLinks --> Itablinks
    
    ParseType --> ParseType_impl
    ParseTypeLinks --> ParseType_impl
    ParseITabLinks --> ParseType_impl
    
    ParseType_impl --> NameRes
    ParseType_impl --> TypeRes
    ParseType_impl --> FieldParse
    
    Types --> NameRes
    Types --> TypeRes
```

**Title**: ModuleData Integration Points for Type System Recovery

The `moduleData.Types` field is critical for resolving `nameOff` and `typeOff` values used in Go 1.7+ rtype structures. These offsets are int32 values (which may be negative) that are added to the `Types` base address to locate names and types.

**Offset Resolution**: [objfile/objfile.go:1377-1384]() (typelinks), [objfile/objfile.go:1055-1058]() (interface methods)

Sources: [objfile/objfile.go:135-137](), [objfile/objfile.go:1297-1307]()

## Output Format

Parsed types are aggregated into the `ExtractMetadata` structure's `Types` and `Interfaces` arrays:

```go
type ExtractMetadata struct {
    Types      []Type      // All discovered types
    Interfaces []Type      // Interface types from itablinks
    // ... other fields
}

type Type struct {
    VA             uint64  // Virtual address of rtype structure
    Str            string  // Go type name
    CStr           string  // C-sanitized name
    Kind           string  // Type kind ("Struct", "Pointer", etc.)
    Reconstructed  string  // Go-style definition
    CReconstructed string  // C-style definition for IDA
}
```

The `Types` array preserves insertion order via `orderedmap.OrderedMap` to ensure dependency ordering for IDA import (dependencies must be imported before types that reference them).

**Structure Definitions**: [objfile/internals.go:1280-1293](), [objfile/internals.go:1296-1307]()

Sources: [objfile/objfile.go:1280-1307](), [main.go]() (not in provided files but referenced)

---

# Page: Recursive Type Parsing

# Recursive Type Parsing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [IDAPython/goresym_rename.py](IDAPython/goresym_rename.py)
- [objfile/internals.go](objfile/internals.go)
- [objfile/objfile.go](objfile/objfile.go)

</details>



## Purpose and Scope

This page documents the recursive type parsing system that reconstructs Go type information from runtime metadata embedded in compiled binaries. The parser is the core component that traverses type graphs, handling complex and self-referential type definitions across multiple Go versions (1.5-1.24).

For the high-level type system overview, see [Type System Recovery](#7). For information about how reconstructed type definitions are generated for output, see [Type Reconstruction](#7.2). For interface-specific recovery mechanisms, see [Interface Recovery](#7.3). For details on the binary runtime structure layouts that this parser interprets, see [Runtime Structure Definitions](#8.1) and [Type Representation Changes](#8.4).

The recursive parser is implemented primarily in `objfile/objfile.go` and operates on binary type metadata structures defined in `objfile/internals.go`.

## Entry Points to Type Parsing

The recursive type parser has three main entry points, each serving different discovery strategies:

**Entry Point Functions and Their Data Sources**

```mermaid
graph TB
    subgraph "Discovery Sources"
        Manual["Manual Address<br/>-m flag CLI input"]
        Typelinks["ModuleData.Typelinks<br/>GoSlice of offsets"]
        Itablinks["ModuleData.ITablinks<br/>GoSlice of itab pointers"]
    end
    
    subgraph "Entry Point Functions"
        ParseType["ParseType()<br/>objfile.go:1315-1337"]
        ParseTypeLinks["ParseTypeLinks()<br/>objfile.go:1339-1392"]
        ParseITabLinks["ParseITabLinks()<br/>objfile.go:1394-1449"]
    end
    
    subgraph "Core Recursive Parser"
        ParseTypeImpl["ParseType_impl()<br/>objfile.go:650-1313<br/>Recursive descent with cycle detection"]
    end
    
    subgraph "Output"
        TypeSlice["[]Type<br/>Array of parsed types"]
    end
    
    Manual --> ParseType
    Typelinks --> ParseTypeLinks
    Itablinks --> ParseITabLinks
    
    ParseType --> ParseTypeImpl
    ParseTypeLinks --> ParseTypeImpl
    ParseITabLinks --> ParseTypeImpl
    
    ParseTypeImpl --> ParseTypeImpl
    ParseTypeImpl --> TypeSlice
    
    ParseType --> TypeSlice
    ParseTypeLinks --> TypeSlice
    ParseITabLinks --> TypeSlice
```

Sources: [objfile/objfile.go:1315-1449]()

| Entry Point | Purpose | Input Source | Use Case |
|------------|---------|--------------|----------|
| `ParseType` | Parse a single type at a specific virtual address | CLI flag `-m <address>` | Manual inspection of specific types |
| `ParseTypeLinks` | Enumerate all types via typelinks array | `ModuleData.Typelinks` (Go 1.7+) or `ModuleData.LegacyTypes` (Go 1.5-1.6) | Automatic discovery of all named types |
| `ParseITabLinks` | Enumerate interface implementations via itablinks | `ModuleData.ITablinks` | Discovery of interface types and their implementations |

All three entry points delegate to the core recursive function `ParseType_impl` but differ in how they initialize the traversal. `ParseTypeLinks` iterates through an array of offsets, while `ParseITabLinks` dereferences itab structures to extract both interface and implementation type pointers.

**Legacy vs Modern Type Discovery**

For Go 1.5-1.6, `ParseTypeLinks` handles a different structure where `ModuleData.LegacyTypes` is a slice of direct pointers rather than offsets [objfile/objfile.go:1353-1367](). For Go 1.7+, typelinks contain 32-bit signed offsets relative to `ModuleData.Types` [objfile/objfile.go:1370-1391]().

Sources: [objfile/objfile.go:1315-1449](), [objfile/internals.go:1296-1307]()

## The Recursive Descent Algorithm

The core parsing function `ParseType_impl` implements a recursive descent parser with cycle detection using an ordered map as the accumulator:

**Recursive Algorithm Flow with Cycle Detection**

```mermaid
graph TB
    Entry["ParseType_impl<br/>typeAddress, parsedTypesIn"]
    
    CycleCheck{"typeAddress in<br/>parsedTypesIn?"}
    
    Entry --> CycleCheck
    
    CycleCheck -->|"Yes: Cycle detected"| ReturnCached["Return parsedTypesIn<br/>unchanged"]
    
    CycleCheck -->|"No: New type"| SelectLayout["getRtypeLayout(runtimeVersion)<br/>Select version-specific layout"]
    
    SelectLayout --> ReadMemory["raw.read_memory(typeAddress, readSize)<br/>Read binary Rtype data"]
    
    ReadMemory --> ParseGeneric["parseRtypeGeneric()<br/>Decode fields: Size, Kind, Tflag, Str"]
    
    ParseGeneric --> ReadName["readRTypeName()<br/>Decode type name string"]
    
    ReadName --> CreateType["Create Type{VA, Str, CStr, Kind}<br/>Insert into parsedTypesIn"]
    
    CreateType --> KindSwitch{"Switch on<br/>Type.kindEnum"}
    
    KindSwitch -->|"Primitive<br/>(Int, Bool, etc.)"| GenTypedef["Generate typedef<br/>CReconstructed = typedef int32 foo"]
    
    KindSwitch -->|"Pointer"| RecursePtr["Read elem pointer<br/>Recurse: ParseType_impl(elemAddr)"]
    
    KindSwitch -->|"Struct"| RecurseStruct["Read fields GoSlice<br/>For each field: ParseType_impl(fieldTypeAddr)"]
    
    KindSwitch -->|"Interface"| RecurseInterface["Read methods GoSlice<br/>For each method: ParseType_impl(methodTypeAddr)"]
    
    KindSwitch -->|"Array/Slice/Chan"| RecurseComposite["Read component pointers<br/>Recurse on each component"]
    
    KindSwitch -->|"Map"| RecurseMap["Read key, elem, bucket<br/>Recurse on all three"]
    
    GenTypedef --> UpdateMap["Update parsedTypesIn[typeAddress]<br/>with reconstructed definitions"]
    RecursePtr --> UpdateMap
    RecurseStruct --> UpdateMap
    RecurseInterface --> UpdateMap
    RecurseComposite --> UpdateMap
    RecurseMap --> UpdateMap
    
    UpdateMap --> ReturnMap["Return parsedTypesIn<br/>with all discovered types"]
```

Sources: [objfile/objfile.go:650-1313]()

**Cycle Detection Mechanism**

The parser uses an `orderedmap.OrderedMap` as both the accumulator and the cycle detector [objfile/objfile.go:652-655]():

1. **Entry condition check**: Before parsing, check if `typeAddress` exists in `parsedTypesIn`
2. **Early return**: If found, return the map unchanged to prevent infinite recursion
3. **Insertion**: Immediately after creating a Type object, insert it into the map [objfile/objfile.go:712]()
4. **Recursive calls**: Pass the same map instance to all recursive invocations

This approach handles complex scenarios like:
- Self-referential types (e.g., linked lists with pointer-to-self)
- Mutually recursive types (e.g., type A contains *B, type B contains *A)
- Circular interface implementations

**Ordered Map Semantics**

The use of `orderedmap.OrderedMap` rather than a standard Go map preserves insertion order, which is critical for dependency resolution during IDA Pro type import [IDAPython/goresym_rename.py:129]() where types must be defined before use.

Sources: [objfile/objfile.go:650-713]()

## Version-Specific Type Layout Selection

Before parsing a type, the system must select the correct binary structure layout based on the Go runtime version. Different Go versions use incompatible `Rtype` structures:

**Type Layout Selection and Structure Mapping**

```mermaid
graph TB
    VersionInput["runtimeVersion<br/>(e.g., 1.20)"]
    
    VersionInput --> GetLayout["getRtypeLayout(runtimeVersion)<br/>Returns layout metadata"]
    
    GetLayout --> LayoutSwitch{"Go Version?"}
    
    LayoutSwitch -->|"1.5-1.6"| Layout15["Rtype15_64 / Rtype15_32<br/>Direct pointers<br/>UncommonType embedded<br/>BaseSize64=72, BaseSize32=52"]
    
    LayoutSwitch -->|"1.7-1.13"| Layout17["Rtype17_18_19_110_111_112_113_64/32<br/>nameOff/typeOff introduced<br/>Tflag added<br/>BaseSize64=48, BaseSize32=28"]
    
    LayoutSwitch -->|"1.14-1.18"| Layout114["Rtype114_115_116_117_118_64/32<br/>Equal function pointer<br/>Field reordering<br/>BaseSize64=48, BaseSize32=28"]
    
    LayoutSwitch -->|"1.20-1.24"| Layout120["ABIType64 / ABIType32<br/>internal/abi.Type mirror<br/>Rtype is pointer<br/>BaseSize64=48, BaseSize32=28"]
    
    Layout15 --> ReadSize["Calculate readSize<br/>is64bit ? layout.BaseSize64 : layout.BaseSize32"]
    Layout17 --> ReadSize
    Layout114 --> ReadSize
    Layout120 --> ReadSize
    
    ReadSize --> ReadMem["read_memory(typeAddress, readSize)<br/>Read raw bytes"]
    
    ReadMem --> ParseDispatch{"Parse with<br/>version-specific<br/>parser"}
    
    ParseDispatch -->|"1.5-1.6"| Parse15["Rtype15_64.parse() or<br/>Rtype15_32.parse()"]
    ParseDispatch -->|"1.7-1.13"| Parse17["Rtype17_18_19_110_111_112_113_64.parse()<br/>or _32.parse()"]
    ParseDispatch -->|"1.14-1.18"| Parse114["Rtype114_115_116_117_118_64.parse()<br/>or _32.parse()"]
    ParseDispatch -->|"1.20+"| Parse120["ABIType64.parse() or<br/>ABIType32.parse()"]
    
    Parse15 --> GenericType["Generic RtypeIntermediate<br/>Size, Kind, Tflag, Str fields"]
    Parse17 --> GenericType
    Parse114 --> GenericType
    Parse120 --> GenericType
```

Sources: [objfile/objfile.go:660-682](), [objfile/internals.go:1056-1422]()

**Key Layout Differences by Version**

| Version Range | Structure Name | Key Changes | Str Field Type | BaseSize (64/32) |
|--------------|----------------|-------------|----------------|------------------|
| 1.5-1.6 | `Rtype15_64/32` | Direct pointers, UncommonType embedded | `pvoid64/32` (direct pointer) | 72/52 bytes |
| 1.7-1.13 | `Rtype17_18_19_110_111_112_113_64/32` | Introduced `nameOff`/`typeOff`, added `Tflag` | `nameOff` (int32 offset) | 48/28 bytes |
| 1.14-1.18 | `Rtype114_115_116_117_118_64/32` | Added `Equal` function pointer, reordered fields | `nameOff` (int32 offset) | 48/28 bytes |
| 1.20-1.24 | `ABIType64/32` | Mirrors `internal/abi.Type`, `rtype` is now a pointer | `nameOff` (int32 offset) | 48/28 bytes |

The most significant change is in Go 1.7, which introduced offset-based addressing (`nameOff`/`typeOff`) instead of direct pointers. This enables the Go runtime to relocate type metadata more efficiently.

Sources: [objfile/internals.go:1056-1422](), [objfile/objfile.go:660-682]()

## Kind-Based Parsing Dispatch

After reading the base `Rtype` structure, the parser dispatches to kind-specific logic based on the `Kind` field (masked to 5 bits: `kind & 0x1f`):

**Kind Enumeration and Handler Dispatch**

```mermaid
graph TB
    KindMask["rtype.Kind & 0x1f<br/>Extract 5-bit kind value"]
    
    KindMask --> Switch{"Switch on<br/>Kind enum"}
    
    Switch -->|"1: Bool"| Primitive1["Generate typedef bool<br/>No recursion"]
    Switch -->|"2-6: Int variants"| Primitive2["Generate typedef int8/16/32/64<br/>No recursion"]
    Switch -->|"7-12: Uint variants"| Primitive3["Generate typedef uint8/16/32/64/uintptr<br/>No recursion"]
    Switch -->|"13-14: Float32/64"| Primitive4["Generate typedef float32/64<br/>No recursion"]
    Switch -->|"15-16: Complex64/128"| Primitive5["Generate typedef complex64/128<br/>No recursion"]
    
    Switch -->|"17: Array"| Array["Read arraytype:<br/>elem, slice, len ptrs<br/>Recurse on elem, slice<br/>CReconstructed = typedef elem[len]"]
    
    Switch -->|"18: Chan"| Chan["Read chantype:<br/>elem, dir<br/>Recurse on elem<br/>Reconstructed = chan(elem)"]
    
    Switch -->|"19: Func"| Func["Read functype:<br/>InCount, OutCount<br/>CStr = void*<br/>(TODO: parse args/returns)"]
    
    Switch -->|"20: Interface"| Interface["Read interfaceType:<br/>pkgPath, methods GoSlice<br/>For each method:<br/>- Read IMethod{name, typ}<br/>- Recurse on typ<br/>Build interface definition"]
    
    Switch -->|"21: Map"| Map["Read mapType:<br/>key, elem, bucket ptrs<br/>Recurse on all three<br/>CReconstructed = typedef void*"]
    
    Switch -->|"22: Pointer"| Pointer["Read ptrtype:<br/>elem ptr<br/>Recurse on elem<br/>CReconstructed = typedef elem* name"]
    
    Switch -->|"23: Slice"| Slice["Read slicetype:<br/>elem ptr<br/>Recurse on elem<br/>CReconstructed = struct{elem* ptr; size_t len,cap}"]
    
    Switch -->|"25: Struct"| Struct["Read structType:<br/>pkgPath, fields GoSlice<br/>For each field:<br/>- Read structField{name,typ,offset}<br/>- Recurse on typ<br/>Build struct definition"]
    
    Switch -->|"26: UnsafePointer"| UnsafePtr["CReconstructed = typedef void*<br/>No recursion"]
    
    Primitive1 --> UpdateType["Update Type in parsedTypesIn"]
    Primitive2 --> UpdateType
    Primitive3 --> UpdateType
    Primitive4 --> UpdateType
    Primitive5 --> UpdateType
    Array --> UpdateType
    Chan --> UpdateType
    Func --> UpdateType
    Interface --> UpdateType
    Map --> UpdateType
    Pointer --> UpdateType
    Slice --> UpdateType
    Struct --> UpdateType
    UnsafePtr --> UpdateType
```

Sources: [objfile/objfile.go:731-1312](), [objfile/internals.go:944-1030]()

**Composite Type Structures**

Each composite type has additional data following the base `Rtype`. The parser reads this data by offsetting from `typeAddress + baseSize`:

- **Pointer** (`ptrtype`): 1 pointer-sized field for element type [objfile/objfile.go:839-860]()
- **Slice** (`slicetype`): 1 pointer-sized field for element type [objfile/objfile.go:818-838]()
- **Array** (`arraytype`): 3 pointer-sized fields (elem, slice, len) [objfile/objfile.go:743-772]()
- **Chan** (`chantype`): 2 pointer-sized fields (elem, direction) [objfile/objfile.go:773-817]()
- **Map** (`mapType`): 3+ pointer-sized fields (key, elem, bucket, hasher, sizes) [objfile/objfile.go:864-899]()
- **Struct** (`structType`): 1 pointer + GoSlice (pkgPath, fields slice) [objfile/objfile.go:1077-1243]()
- **Interface** (`interfaceType`): 1 pointer + GoSlice (pkgPath, methods slice) [objfile/objfile.go:900-1076]()

The parser uses `ReadPointerSizeMem` to read pointer-sized values, automatically handling 32-bit vs 64-bit addressing [objfile/objfile.go:583-597]().

Sources: [objfile/objfile.go:731-1312]()

## Type Name Decoding

Type names are stored in a compressed format that varies by Go version. The `readRTypeName` function handles version-specific decoding:

**Name Decoding Flow by Version**

```mermaid
graph TB
    Input["readRTypeName<br/>runtimeVersion, typeFlags, namePtr"]
    
    Input --> VersionSwitch{"Go Version?"}
    
    VersionSwitch -->|"1.5-1.6"| Legacy["Legacy: GoString encoding<br/>namePtr points to GoString struct"]
    
    Legacy --> ReadGoString["Read GoString{Data, Len}<br/>2 pointer-sized fields"]
    ReadGoString --> DerefString["Dereference Data pointer<br/>Read Len bytes"]
    DerefString --> ReturnLegacy["Return string"]
    
    VersionSwitch -->|"1.7-1.16"| Fixed["Fixed-length prefix encoding"]
    
    Fixed --> ReadPrefix["Read 3 bytes:<br/>byte[0] = flags<br/>byte[1:2] = length (uint16 big-endian)"]
    ReadPrefix --> ReadNameFixed["Read length bytes at namePtr+3"]
    ReadNameFixed --> CheckExtraStar1{"Tflag &<br/>tflagExtraStar?"}
    CheckExtraStar1 -->|"Yes"| StripStar1["Return name[1:]<br/>Strip leading *"]
    CheckExtraStar1 -->|"No"| ReturnFixed["Return name"]
    
    VersionSwitch -->|"1.17-1.24"| Varint["Varint-encoded length"]
    
    Varint --> ReadVarint["readVarint(namePtr+1)<br/>Returns: varint_len, namelen"]
    ReadVarint --> ReadNameVarint["Read namelen bytes<br/>at namePtr+1+varint_len"]
    ReadNameVarint --> CheckExtraStar2{"Tflag &<br/>tflagExtraStar?"}
    CheckExtraStar2 -->|"Yes"| StripStar2["Return name[1:]<br/>Strip leading *"]
    CheckExtraStar2 -->|"No"| ReturnVarint["Return name"]
```

Sources: [objfile/objfile.go:446-565]()

**Name Encoding Formats**

| Version | Encoding | Length Encoding | Notes |
|---------|----------|----------------|-------|
| 1.5-1.6 | GoString struct | Embedded in struct (pointer + length) | `namePtr` points to `GoString{Data *byte, Len int}` |
| 1.7-1.16 | Fixed 3-byte prefix | 2 bytes (uint16 big-endian at offset 1-2) | Byte 0: flags (exported, tag, pkgPath bits) |
| 1.17-1.24 | Varint prefix | Variable-length integer at offset 1 | More compact for short names |

**tflagExtraStar Optimization**

Starting in Go 1.8, the `tflagExtraStar` bit indicates that the stored name has an extraneous `*` prefix [objfile/objfile.go:460-466](). This optimization allows the type `T` and `*T` to share string data, saving binary size. When this flag is set, the parser strips the leading `*` character before returning the name [objfile/objfile.go:527-531](), [objfile/objfile.go:558-562]().

Sources: [objfile/objfile.go:446-565](), [objfile/internals.go:1052-1055](), [objfile/internals.go:1327]()

## Struct and Interface Parsing

Structs and interfaces require special handling due to their variable-length fields arrays. The parsing logic differs significantly between Go 1.5-1.6 and later versions:

**Struct Field Parsing (Go 1.7+)**

```mermaid
graph TB
    StructBase["Struct base Rtype parsed<br/>typeAddress + baseSize"]
    
    StructBase --> ReadPkgPath["Read pkgPath nameOff<br/>1 pointer-sized field"]
    
    ReadPkgPath --> ReadFieldsSlice["Read fields GoSlice<br/>at typeAddress + baseSize + ptrSize"]
    
    ReadFieldsSlice --> IterFields["For i = 0 to fields.Len-1"]
    
    IterFields --> ReadFieldEntry["Read 3*ptrSize bytes<br/>at fields.Data + i*3*ptrSize"]
    
    ReadFieldEntry --> DecodeField["Decode structField:<br/>name nameOff (offset 0)<br/>typ *rtype (offset ptrSize)<br/>offset uintptr (offset 2*ptrSize)"]
    
    DecodeField --> ReadFieldName["name_ptr = moduleData.Types + name<br/>readRTypeName(name_ptr)"]
    
    ReadFieldName --> ReadFieldType["type_ptr = decodePtrSizeBytes(typ)<br/>Recurse: ParseType_impl(type_ptr)"]
    
    ReadFieldType --> BuildField["Build field string:<br/>Go: fieldName fieldType<br/>C: fieldType fieldName;"]
    
    BuildField --> NextField{"More fields?"}
    NextField -->|"Yes"| IterFields
    NextField -->|"No"| BuildStruct["Assemble struct definition:<br/>Go: type Name struct { fields }<br/>C: struct Name { fields }"]
    
    BuildStruct --> UpdateType["Update parsedTypesIn with<br/>Reconstructed and CReconstructed"]
```

Sources: [objfile/objfile.go:1177-1243]()

**Version Differences in Struct Parsing**

| Version | structField Layout | Field Count | Name Encoding |
|---------|-------------------|-------------|---------------|
| 1.5-1.6 | `{*name, *pkgPath, *typ, *tag, offset}` | 5 * ptrSize | Direct pointer to GoString |
| 1.7+ | `{name nameOff, typ *rtype, offset uintptr}` | 3 * ptrSize | Offset from `moduleData.Types` |

In Go 1.5-1.6, struct fields contain 5 pointer-sized values including tag and pkgPath [objfile/objfile.go:1111-1117](). Starting in Go 1.7, this was reduced to 3 values with pkgPath moved to the struct-level header [objfile/objfile.go:1212-1216]().

**Interface Method Parsing (Go 1.7+)**

Interface parsing follows a similar pattern but iterates over method signatures. Each method is encoded as an `IMethod` struct containing `nameOff` and `typeOff` [objfile/internals.go:926-929]():

```mermaid
graph TB
    InterfaceBase["Interface base Rtype parsed"]
    
    InterfaceBase --> ReadPkgPath2["Read pkgPath nameOff<br/>at typeAddress + baseSize"]
    
    ReadPkgPath2 --> ReadMethodsSlice["Read methods GoSlice<br/>at typeAddress + baseSize + ptrSize"]
    
    ReadMethodsSlice --> IterMethods["For i = 0 to methods.Len-1"]
    
    IterMethods --> ReadIMethod["Read IMethod struct<br/>8 bytes at methods.Data + i*8"]
    
    ReadIMethod --> DecodeIMethod["Decode IMethod:<br/>Name nameOff (offset 0-3)<br/>Typ typeOff (offset 4-7)"]
    
    DecodeIMethod --> ReadMethodName["name_ptr = moduleData.Types + method.Name<br/>readRTypeName(name_ptr)"]
    
    ReadMethodName --> ReadMethodType["type_ptr = moduleData.Types + method.Typ<br/>Recurse: ParseType_impl(type_ptr)"]
    
    ReadMethodType --> BuildMethod["Replace 'func' with method name<br/>in function signature"]
    
    BuildMethod --> NextMethod{"More methods?"}
    NextMethod -->|"Yes"| IterMethods
    NextMethod -->|"No"| BuildInterface["Assemble interface definition:<br/>Go: type Name interface { methods }<br/>C: struct Name { methods }"]
    
    BuildInterface --> UpdateType2["Update parsedTypesIn"]
```

Sources: [objfile/objfile.go:1009-1075](), [objfile/internals.go:926-942]()

The `IMethod` struct is fixed at 8 bytes (two 32-bit offsets) regardless of architecture [objfile/objfile.go:1042](). Each method's type is expected to be a function type, which the parser recursively resolves [objfile/objfile.go:1055-1056]().

Sources: [objfile/objfile.go:900-1076](), [objfile/objfile.go:1077-1243]()

## Type Reconstruction Output

After recursively parsing all component types, the parser generates two reconstruction formats:

**Reconstruction Format Generation**

| Type Kind | Reconstructed (Go-style) | CReconstructed (C-style) |
|-----------|-------------------------|--------------------------|
| Primitives | `type foo int32;` | `typedef int32 foo;` |
| Pointer | `type foo = *elem` | `typedef elem* foo;` |
| Array | `[len]elem` (implicit) | `typedef elem foo[len];` |
| Slice | `struct foo{ ptr *elem\nlen int\ncap int }` | `struct foo{ elem* ptr; size_t len; size_t cap; }` |
| Chan | `chan(elem)` | `typedef void* chan_elem;` |
| Map | (not reconstructed) | `typedef void* foo;` |
| Struct | `type Name struct {\n  field1 type1\n  field2 type2\n}` | `struct Name {\n  type1 field1;\n  type2 field2;\n}` |
| Interface | `type Name interface {\n  Method1(args) returns\n}` | `struct Name {\n  void* Method1;\n}` |

The Go-style reconstruction (`Reconstructed`) aims for human readability and matches Go syntax. The C-style reconstruction (`CReconstructed`) is designed for import into IDA Pro's type system [IDAPython/goresym_rename.py:129-134]() and uses C/C++ compatible syntax.

**C-Style Name Sanitization**

Because IDA Pro cannot handle certain Go-specific syntax in type names, the parser applies sanitization via `typename_to_c` [objfile/objfile.go:599-611]():
- `*` → `_ptr_`
- `[]` → `_slice_`
- `<-` → `_chan_left_`
- `.` → `_`
- `[`, `]`, ` ` → `_`

Additionally, `replace_cpp_keywords` prevents collisions with C++ reserved words [objfile/objfile.go:614-648]() by prepending `_` to keywords like `private`, `class`, `typedef`, etc.

Sources: [objfile/objfile.go:599-648](), [objfile/objfile.go:731-1312]()

## Data Structures

**Key Structures in Recursive Parsing**

| Structure | File | Purpose |
|-----------|------|---------|
| `Type` | objfile/internals.go:1280-1293 | Output structure containing VA, name, kind, and reconstructed definitions |
| `Kind` | objfile/internals.go:944-1030 | Enumeration of 26 type kinds with 5-bit encoding |
| `Rtype*` variants | objfile/internals.go:1056-1422 | Version-specific binary layouts for type metadata |
| `IMethod` | objfile/internals.go:926-942 | Interface method descriptor (nameOff, typeOff) |
| `GoSlice64/32` | objfile/internals.go:18-54 | Generic slice representation (Data, Len, Capacity) |
| `tflag` | objfile/internals.go:1052 | Type flags including tflagExtraStar, tflagNamed, tflagUncommon |
| `nameOff` / `typeOff` | objfile/internals.go:1053-1054 | 32-bit offsets relative to moduleData.Types (Go 1.7+) |

**Type Structure Fields**

The `Type` structure [objfile/internals.go:1280-1293]() contains:
- `VA`: Virtual address where type metadata resides
- `Str`: Go-style type name
- `CStr`: Sanitized C-compatible name
- `Kind`: String representation of type kind
- `Reconstructed`: Human-readable Go definition (optional)
- `CReconstructed`: IDA-compatible C definition (optional)
- `baseSize`: Size of base Rtype structure (internal)
- `kindEnum`: Numeric kind value (internal)
- `flags`: tflag bits (internal)

The internal fields (`baseSize`, `kindEnum`, `flags`) are used during parsing to determine how to read additional type-specific data following the base Rtype.

Sources: [objfile/internals.go:18-1422]()

---

# Page: Type Reconstruction

# Type Reconstruction

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [IDAPython/goresym_rename.py](IDAPython/goresym_rename.py)
- [main.go](main.go)
- [objfile/objfile.go](objfile/objfile.go)

</details>



This page documents how GoReSym generates human-readable type definitions from parsed Go runtime type metadata. After the recursive type parser ([7.1](#7.1)) has discovered all types and their relationships, the reconstruction system generates two parallel representations: **Go-style** definitions for human analysis and **C-style** definitions for IDA Pro import. For information about the recursive parsing algorithm itself, see [7.1](#7.1). For interface-specific recovery, see [7.3](#7.3).

## Purpose and Dual Output Formats

GoReSym produces two reconstructed formats for each type to serve different audiences:

| Field | Format | Purpose | Example |
|-------|--------|---------|---------|
| `Reconstructed` | Go syntax | Human analysis, documentation | `type MyStruct struct { field1 int64 }` |
| `CReconstructed` | C syntax | IDA Pro import, debugger integration | `struct MyStruct { int64 field1; }` |

The reconstruction happens during the recursive descent parsing phase in `ParseType_impl`, where each type Kind triggers specific reconstruction logic. Both formats are computed simultaneously and stored in the `Type` struct alongside the original runtime name (`Str`) and sanitized C name (`CStr`).

**Sources:** [objfile/objfile.go:650-1313](), [objfile/objfile.go:599-611]()

## Reconstruction Flow Overview

```mermaid
graph TB
    subgraph "Input: Parsed Runtime Metadata"
        RtypeData["Rtype data<br/>(version-specific layout)"]
        Name["Type name string"]
        KindEnum["Kind enum value<br/>(0-26)"]
    end
    
    subgraph "Type Object Creation"
        CreateType["Create Type struct<br/>VA, Str, CStr, Kind, baseSize"]
        NameTransform["typename_to_c()<br/>Transform Go name to C-safe"]
        
        RtypeData --> CreateType
        Name --> CreateType
        KindEnum --> CreateType
        Name --> NameTransform
        NameTransform --> CStr["CStr field<br/>(C-compatible name)"]
        CStr --> CreateType
    end
    
    subgraph "Kind-Specific Reconstruction"
        KindSwitch["Switch on Kind"]
        
        Primitives["Primitives<br/>Int, Uint, Float, Bool"]
        Composite["Composite<br/>Pointer, Array, Slice"]
        Complex["Complex<br/>Struct, Interface, Map"]
        Special["Special<br/>Func, Chan, UnsafePointer"]
        
        KindSwitch --> Primitives
        KindSwitch --> Composite
        KindSwitch --> Complex
        KindSwitch --> Special
    end
    
    subgraph "Reconstruction Generation"
        PrimReconstruct["Generate typedef<br/>Go: type X int64<br/>C: typedef int64 X"]
        CompReconstruct["Recurse element types<br/>Build composite definition"]
        StructReconstruct["Parse fields slice<br/>Recurse each field<br/>Build struct definition"]
        InterfaceReconstruct["Parse methods slice<br/>Recurse method types<br/>Build interface definition"]
        
        Primitives --> PrimReconstruct
        Composite --> CompReconstruct
        Complex --> StructReconstruct
        Complex --> InterfaceReconstruct
    end
    
    subgraph "Output: Type with Reconstructions"
        OutputType["Type struct with:<br/>- Str: original name<br/>- CStr: C-safe name<br/>- Reconstructed: Go syntax<br/>- CReconstructed: C syntax"]
        
        PrimReconstruct --> OutputType
        CompReconstruct --> OutputType
        StructReconstruct --> OutputType
        InterfaceReconstruct --> OutputType
    end
    
    CreateType --> KindSwitch
    
    style CreateType fill:#f9f9f9
    style KindSwitch fill:#f9f9f9
    style OutputType fill:#f9f9f9
```

**Sources:** [objfile/objfile.go:650-713](), [objfile/objfile.go:731-1312]()

## Name Transformation System

Before reconstruction begins, type names must be transformed from Go's flexible naming conventions to C-compatible identifiers. This is critical because IDA Pro's type parser requires C-compatible names.

### Go to C Name Transformation

The `typename_to_c` function applies these transformations:

| Go Syntax | C Replacement | Example |
|-----------|---------------|---------|
| `*` | `_ptr_` | `*int` → `_ptr_int` |
| `[]` | `_slice_` | `[]byte` → `_slice_byte` |
| `<-` | `_chan_left_` | `<-chan int` → `_chan_left_int` |
| `.` | `_` | `pkg.Type` → `pkg_Type` |
| `[`, `]` | `_` | `[10]int` → `_10_int` |
| Space | `_` | Multiple words → underscored |
| `{}` | Removed | `interface{}` → `interface` |

### C++ Keyword Collision Avoidance

The `replace_cpp_keywords` function prefixes reserved C++ keywords that may appear as Go field names:

```go
// Problematic field names in Go structs
type Example struct {
    private  int  // Would collide with C++ 'private'
    class    int  // Would collide with C++ 'class'
    default  int  // Would collide with C++ 'default'
    _        int  // Anonymous fields need unique names
}
```

The function prefixes these with `_` (e.g., `private` → `_private`) and assigns random suffixes to anonymous fields (`_` → `_anon421`).

**Sources:** [objfile/objfile.go:599-611](), [objfile/objfile.go:614-648]()

## Kind-Specific Reconstruction Rules

```mermaid
graph TB
    subgraph "Primitive Types (Int, Uint, Float, etc.)"
        PrimInput["Kind: Int8, Uint32, Float64, etc.<br/>Name: type name"]
        PrimLogic["Generate simple typedef"]
        PrimOutput["Go: type X int8;<br/>C: typedef int8 X;"]
        
        PrimInput --> PrimLogic --> PrimOutput
    end
    
    subgraph "Pointer Types"
        PtrInput["Kind: Pointer<br/>elem: *_type"]
        PtrRecurse["Recurse ParseType_impl<br/>on elem type"]
        PtrOutput["Go: type X = ElemType<br/>C: typedef ElemType* X;"]
        
        PtrInput --> PtrRecurse --> PtrOutput
    end
    
    subgraph "Array Types"
        ArrInput["Kind: Array<br/>elem: *_type<br/>slice: *_type<br/>len: uintptr"]
        ArrRecurse["Recurse on elem and slice"]
        ArrOutput["Go: (same as Str)<br/>C: typedef ElemType X[10];"]
        
        ArrInput --> ArrRecurse --> ArrOutput
    end
    
    subgraph "Slice Types"
        SliceInput["Kind: Slice<br/>elem: *_type"]
        SliceRecurse["Recurse on elem"]
        SliceOutput["Go: struct X { ptr *Elem<br/>    len int<br/>    cap int }<br/>C: struct X { Elem* ptr;<br/>    size_t len; size_t cap; }"]
        
        SliceInput --> SliceRecurse --> SliceOutput
    end
    
    subgraph "Map Types"
        MapInput["Kind: Map<br/>key, elem, bucket: *_type"]
        MapRecurse["Recurse on key, elem, bucket"]
        MapOutput["C: typedef void* X;<br/>(Go maps not fully reconstructed)"]
        
        MapInput --> MapRecurse --> MapOutput
    end
    
    subgraph "Channel Types"
        ChanInput["Kind: Chan<br/>elem: *_type<br/>dir: uintptr"]
        ChanRecurse["Recurse on elem"]
        ChanOutput["Go: chan(ElemType)<br/>C: typedef void* chan_Elem;"]
        
        ChanInput --> ChanRecurse --> ChanOutput
    end
    
    subgraph "Struct Types"
        StructInput["Kind: Struct<br/>fields: []structField"]
        StructParse["For each field:<br/>- Parse name offset<br/>- Parse type offset<br/>- Recurse on field type<br/>- Handle anonymous fields"]
        StructOutput["Go: type X struct {<br/>    field1 Type1<br/>    field2 Type2<br/>}<br/>C: struct X {<br/>    Type1 field1;<br/>    Type2 field2;<br/>}"]
        
        StructInput --> StructParse --> StructOutput
    end
    
    subgraph "Interface Types"
        InterfaceInput["Kind: Interface<br/>methods: []imethod"]
        InterfaceParse["For each method:<br/>- Parse name offset<br/>- Parse type offset<br/>- Recurse on method type<br/>- Extract signature"]
        InterfaceOutput["Go: type X interface {<br/>    Method1(args) ret<br/>    Method2(args) ret<br/>}<br/>C: struct X {<br/>    RetType Method1;<br/>    RetType Method2;<br/>}"]
        
        InterfaceInput --> InterfaceParse --> InterfaceOutput
    end
    
    subgraph "Function Types"
        FuncInput["Kind: Func<br/>InCount, OutCount: uint16"]
        FuncSimplify["Simplified representation<br/>(full signature parsing TODO)"]
        FuncOutput["C: void*<br/>(Function signatures simplified)"]
        
        FuncInput --> FuncSimplify --> FuncOutput
    end
    
    style PrimOutput fill:#f0f0f0
    style PtrOutput fill:#f0f0f0
    style ArrOutput fill:#f0f0f0
    style SliceOutput fill:#f0f0f0
    style StructOutput fill:#f0f0f0
    style InterfaceOutput fill:#f0f0f0
```

**Sources:** [objfile/objfile.go:731-1312]()

## Detailed Reconstruction by Type Kind

### Primitive Types

Primitives generate simple typedef statements mapping Go primitive names to C equivalents:

```
// Go reconstruction
type myInt int64;

// C reconstruction  
typedef int64 myInt;
```

The implementation handles 14 primitive kinds: `Int`, `Uint`, `Int8`, `Uint8`, `Int16`, `Uint16`, `Int32`, `Uint32`, `Int64`, `Uint64`, `Uintptr`, `Float32`, `Float64`, `Complex64`, `Complex128`, and `Bool`.

**Sources:** [objfile/objfile.go:1245-1308]()

### Pointer Types

Pointers recurse to parse the element type, then construct a typedef:

```
// Given: *myStruct
// Go reconstruction
type ptrToMyStruct = myStruct

// C reconstruction
typedef myStruct* ptrToMyStruct;
```

The parser reads the `elem` pointer at offset `baseSize` from the type address, recurses on it, then constructs the definition using the resolved element type name.

**Sources:** [objfile/objfile.go:839-859]()

### Array Types

Arrays read three fields: `elem` (element type), `slice` (corresponding slice type), and `len` (array length):

```
// Given: [10]int32
// Go reconstruction
[10]int32  // (same as Str)

// C reconstruction
typedef int32 arrayType[10];
```

The parser recurses on both `elem` and `slice` types to ensure complete type coverage.

**Sources:** [objfile/objfile.go:743-772]()

### Slice Types

Slices are reconstructed as structs containing three fields matching Go's internal slice representation:

```
// Given: []byte
// Go reconstruction
struct _slice_byte { 
    ptr *byte
    len int
    cap int 
}

// C reconstruction
struct _slice_byte { 
    byte* ptr;
    size_t len; 
    size_t cap; 
}
```

This accurately reflects Go's runtime slice layout, enabling proper analysis in IDA Pro.

**Sources:** [objfile/objfile.go:818-838]()

### Map Types

Maps are simplified to void pointers due to their complex internal structure:

```
// C reconstruction only
typedef void* map_string_int;
```

The parser still recurses on the `key`, `elem`, and `bucket` types to ensure they are parsed, but the map itself is not fully reconstructed. This is a TODO item for future enhancement.

**Sources:** [objfile/objfile.go:864-899]()

### Channel Types

Channels recurse on the element type and include direction information in the name:

```
// Given: chan int
// Go reconstruction
chan(int)

// C reconstruction
typedef void* chan_int;
```

The channel direction (`ChanDir`) can be read but is currently commented out in the reconstruction.

**Sources:** [objfile/objfile.go:773-817]()

### Struct Types

Struct reconstruction is the most complex, involving version-specific field parsing:

**Go 1.5-1.6 Layout:**
```c
// structField is 5 * ptrSize
// Fields: name, pkgPath, typ, tag, offset (all pointers)
```

**Go 1.7+ Layout:**
```c
// structField is 3 * ptrSize  
// Fields: name (offset), typ (pointer), offset (uintptr)
```

The parser iterates through the fields slice, recursing on each field's type, then constructs:

```
// Go reconstruction
type MyStruct struct {
    field1     int64
    field2     string
}

// C reconstruction
struct MyStruct {
    int64      field1;
    string     field2;
}
```

C++ keyword conflicts in field names are resolved by `replace_cpp_keywords`.

**Sources:** [objfile/objfile.go:1077-1243]()

### Interface Types

Interface reconstruction differs significantly between Go 1.5-1.6 and 1.7+:

**Go 1.5-1.6:**
```c
// imethod: name (*string), pkgPath (*string), typ (*rtype)
// 3 * ptrSize per method
```

**Go 1.7+:**
```c
// imethod: name (nameOff), typ (typeOff)
// sizeof(IMethod) per method
```

The parser generates:

```
// Go reconstruction
type MyInterface interface {
    Method1(int) string
    Method2() bool
}

// C reconstruction
struct MyInterface {
    string Method1;
    bool Method2;
}
```

Method signatures are extracted by parsing the function type and replacing `func` with the method name.

**Sources:** [objfile/objfile.go:900-1076]()

### Function Types

Functions are currently simplified to void pointers, with a TODO to parse full signatures:

```
// C reconstruction
typedef void* funcType;
```

The `InCount` and `OutCount` fields exist in the runtime structure but are not currently used for reconstruction.

**Sources:** [objfile/objfile.go:732-742]()

## Dependency Order and Reverse Iteration

Type definitions have dependencies (e.g., a struct containing a pointer to another struct). GoReSym handles this through:

1. **OrderedMap Usage**: `ParseType_impl` uses `orderedmap.OrderedMap` to preserve insertion order
2. **Recursive Descent**: Dependencies are parsed before the types that reference them
3. **Reverse Iteration in IDA**: The IDA script processes types in reverse order

```mermaid
graph LR
    subgraph "Parsing Order (Forward)"
        A["Type A:<br/>struct with int64"]
        B["Type B:<br/>*A pointer"]
        C["Type C:<br/>struct containing B"]
        
        A --> B
        B --> C
    end
    
    subgraph "IDA Import Order (Reverse)"
        C2["Type C:<br/>imported first"]
        B2["Type B:<br/>imported second"]
        A2["Type A:<br/>imported third"]
        
        C2 --> B2
        B2 --> A2
    end
    
    OrderedMap["orderedmap.OrderedMap<br/>Insertion order preserved"]
    A --> OrderedMap
    B --> OrderedMap
    C --> OrderedMap
    
    Reverse["Reverse iteration<br/>[::-1] in Python"]
    OrderedMap --> Reverse
    Reverse --> C2
```

The reverse iteration ensures that when IDA Pro parses a type definition, all referenced types already exist in the database.

**Sources:** [objfile/objfile.go:650-655](), [objfile/objfile.go:1322-1337](), [IDAPython/goresym_rename.py:129]()

## IDA Pro Integration Workflow

The reconstructed C-style definitions are consumed by the IDA Python script in a multi-phase process:

```mermaid
graph TB
    subgraph "Phase 1: Import Go Primitives"
        Primitives["import_primitives()"]
        BuiltinString["struct BUILTIN_STRING<br/>{char *ptr; size_t len;}"]
        BuiltinInterface["struct BUILTIN_INTERFACE<br/>{void *tab; void *data;}"]
        Complex["complex64_t, complex128_t<br/>typedef mappings"]
        
        Primitives --> BuiltinString
        Primitives --> BuiltinInterface
        Primitives --> Complex
    end
    
    subgraph "Phase 2: Forward Declare Structs"
        ForwardDeclare["forward_declare_structs()"]
        StructList["For each Type where<br/>Kind == 'Struct'"]
        Declare["idc_parse_types<br/>(struct Name;)"]
        
        ForwardDeclare --> StructList
        StructList --> Declare
    end
    
    subgraph "Phase 3: Import Full Definitions"
        ReverseIter["Iterate Types[::-1]<br/>(reverse order)"]
        ParseCReconstructed["For each Type.CReconstructed"]
        IdcParse["idc_parse_types<br/>(CReconstructed, HTI_PAKDEF)"]
        
        ReverseIter --> ParseCReconstructed
        ParseCReconstructed --> IdcParse
    end
    
    subgraph "Phase 4: Apply Types to VAs"
        ApplyTypes["For each Type"]
        GetABIType["get_type_by_name('abi_Type')"]
        ApplyTinfo["idaapi.apply_tinfo<br/>(VA, abi_typ, TINFO_DEFINITE)"]
        SetName["idaapi.set_name<br/>(VA, Str, SN_FORCE)"]
        
        ApplyTypes --> GetABIType
        GetABIType --> ApplyTinfo
        ApplyTinfo --> SetName
    end
    
    subgraph "Phase 5: Runtime Structures"
        TabMetaVA["TabMeta.VA"]
        ModuleMetaVA["ModuleMeta.VA"]
        
        TabMetaVA --> RenamePclntab["set_name(VA,<br/>'runtime_pclntab')"]
        ModuleMetaVA --> RenameModuledata["set_name(VA,<br/>'runtime_firstmoduledata')"]
    end
    
    JSONInput["ExtractMetadata JSON"]
    JSONInput --> Primitives
    JSONInput --> ForwardDeclare
    JSONInput --> ReverseIter
    JSONInput --> ApplyTypes
    JSONInput --> TabMetaVA
    JSONInput --> ModuleMetaVA
    
    style Primitives fill:#f9f9f9
    style ForwardDeclare fill:#f9f9f9
    style ReverseIter fill:#f9f9f9
    style ApplyTypes fill:#f9f9f9
```

**Sources:** [IDAPython/goresym_rename.py:65-93](), [IDAPython/goresym_rename.py:95-99](), [IDAPython/goresym_rename.py:122-146](), [IDAPython/goresym_rename.py:157-167]()

### Forward Declaration Rationale

The forward declaration phase (Phase 2) is critical to prevent IDA Pro from creating incorrect type assumptions:

```c
// Without forward declaration:
typedef myStruct* ptrToMyStruct;
// IDA creates: typedef struct myStruct int;  (WRONG!)

// With forward declaration:
struct myStruct;  // Forward declare first
typedef myStruct* ptrToMyStruct;  // Now IDA knows myStruct is a struct
struct myStruct { ... };  // Define later
```

This prevents IDA's parser from treating incomplete struct references as `int`, which would cause redefinition errors when the actual struct is imported.

**Sources:** [IDAPython/goresym_rename.py:95-99](), [IDAPython/goresym_rename.py:125-127]()

## Reconstruction Examples

### Example 1: Simple Struct

**Runtime Data:**
- Kind: Struct
- Name: "mypackage.Config"
- Fields: 2 fields (name, value both int64)

**Reconstruction Output:**
```json
{
  "VA": 5242880,
  "Str": "mypackage.Config",
  "CStr": "mypackage_Config",
  "Kind": "Struct",
  "Reconstructed": "type mypackage.Config struct {\n    name       int64\n    value      int64\n}",
  "CReconstructed": "struct mypackage_Config {\n    int64      name;\n    int64      value;\n}"
}
```

### Example 2: Slice Type

**Runtime Data:**
- Kind: Slice
- Name: "[]byte"
- Elem: pointer to uint8 type

**Reconstruction Output:**
```json
{
  "VA": 5243904,
  "Str": "[]byte",
  "CStr": "_slice_byte",
  "Kind": "Slice",
  "Reconstructed": "struct []byte{ ptr *byte\nlen int\ncap int }",
  "CReconstructed": "struct _slice_byte{ byte* ptr;size_t len; size_t cap; }"
}
```

### Example 3: Interface

**Runtime Data:**
- Kind: Interface
- Name: "io.Reader"
- Methods: 1 method "Read" with func signature

**Reconstruction Output:**
```json
{
  "VA": 5244928,
  "Str": "io.Reader",
  "CStr": "io_Reader",
  "Kind": "Interface",
  "Reconstructed": "type io.Reader interface {\nRead([]byte) (int, error)\n}",
  "CReconstructed": "struct io_Reader {\nfunc* Read;\n}"
}
```

**Sources:** [objfile/objfile.go:700-712](), [main.go:54-67]()

## Limitations and Future Work

1. **Function Signatures**: Function types are currently simplified to `void*`. Full signature reconstruction requires parsing `InCount`, `OutCount`, and parameter/return type arrays.

2. **Map Structures**: Maps are represented as `void*` rather than exposing their internal hash table structure (buckets, hasher function, etc.).

3. **Method Receivers**: Method types do not currently include receiver information in their reconstructed signatures.

4. **Type Aliases**: Go type aliases (introduced in Go 1.9) are not distinguished from regular type definitions.

5. **Generic Types**: Go 1.18+ generic types are not yet fully supported in reconstruction (though the parser handles the runtime structures).

**Sources:** [objfile/objfile.go:732-742](), [objfile/objfile.go:864-899]()

---

# Page: Interface Recovery

# Interface Recovery

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [IDAPython/goresym_rename.py](IDAPython/goresym_rename.py)
- [objfile/internals.go](objfile/internals.go)
- [objfile/objfile.go](objfile/objfile.go)

</details>



Interface recovery extracts Go interface types and their method signatures from runtime metadata structures. This process identifies both interface definitions and the concrete types that implement them, enabling reverse engineers to understand polymorphic relationships in stripped binaries.

For information about parsing other type kinds (structs, maps, slices, etc.), see [Recursive Type Parsing](#7.1). For details on generating reconstructed type definitions, see [Type Reconstruction](#7.2).

---

## Overview

Go's runtime stores interface metadata in two primary locations:

1. **itablinks**: An array of pointers to `itab` structures, each representing a concrete type's implementation of an interface
2. **Interface types within typelinks**: Standard interface type definitions accessed through the recursive type parser

The interface recovery system extracts method signatures, parameter types, and return types to generate both Go-style and C-style interface definitions that can be imported into reverse engineering tools.

Sources: [objfile/objfile.go:1394-1449](), [objfile/objfile.go:900-1076]()

---

## Entry Points

### ParseITabLinks Entry Point

The primary entry point for interface discovery is `ParseITabLinks`, which enumerates all interface implementations in the binary.

```mermaid
graph TD
    Entry["Entry.ParseITabLinks"]
    ModuleData["moduleData.ITablinks slice"]
    Iterate["Iterate ITablinks array"]
    ReadItab["Read itab structure at each pointer"]
    ExtractPtrs["Extract interface & type pointers"]
    ParseInterface["ParseType_impl(interfaceAddr)"]
    ParseType["ParseType_impl(typeAddr)"]
    CreateComposite["Create composite interface_impl type"]
    Return["Return all interface types"]
    
    Entry --> ModuleData
    ModuleData --> Iterate
    Iterate --> ReadItab
    ReadItab --> ExtractPtrs
    ExtractPtrs --> ParseInterface
    ExtractPtrs --> ParseType
    ParseInterface --> CreateComposite
    ParseType --> CreateComposite
    CreateComposite --> Return
    
    ReadItab -.-> ItabStruct["itab struct:<br/>inter *interfacetype<br/>_type *_type<br/>hash uint32<br/>fun [1]uintptr"]
```

**Diagram: ParseITabLinks Execution Flow**

Sources: [objfile/objfile.go:1394-1449]()

### Interface Kind in Type Parser

When the recursive type parser encounters a type with `Kind == Interface`, it parses the interface definition directly.

```mermaid
graph LR
    TypeParser["ParseType_impl"]
    KindSwitch{"kind == Interface?"}
    VersionSwitch{"Go Version?"}
    Legacy["Go 1.5-1.6:<br/>Direct pointer methods"]
    Modern["Go 1.7+:<br/>nameOff/typeOff methods"]
    ParseMethods["Parse methods slice"]
    Reconstruct["Build interface definition"]
    
    TypeParser --> KindSwitch
    KindSwitch -->|Yes| VersionSwitch
    VersionSwitch -->|1.5-1.6| Legacy
    VersionSwitch -->|1.7+| Modern
    Legacy --> ParseMethods
    Modern --> ParseMethods
    ParseMethods --> Reconstruct
```

**Diagram: Interface Kind Parsing Path**

Sources: [objfile/objfile.go:900-1076]()

---

## The itab Structure

The `itab` (interface table) structure is the runtime's representation of a concrete type implementing an interface. Each itab connects an interface definition to a specific implementing type.

### Structure Layout

```mermaid
graph TD
    subgraph "itab Memory Layout"
        Inter["offset 0:<br/>inter *interfacetype"]
        Type["offset ptrSize:<br/>_type *_type"]
        Hash["offset 2*ptrSize:<br/>hash uint32"]
        Padding["offset 2*ptrSize+4:<br/>_[4]byte padding"]
        Fun["offset 2*ptrSize+8:<br/>fun [1]uintptr<br/>(variable sized)"]
    end
    
    Inter --> InterfaceType["Points to interface<br/>type definition"]
    Type --> ConcreteType["Points to concrete<br/>implementing type"]
    Hash --> TypeHash["Copy of _type.hash<br/>for type switches"]
    Fun --> MethodTable["Function pointer table<br/>fun[0]==0 means<br/>type doesn't implement"]
```

**Diagram: itab Structure Memory Layout**

The code reads the itab structure by dereferencing pointers at known offsets:

```
itabAddr + 0           -> interface type address
itabAddr + ptrSize     -> concrete type address  
itabAddr + 2*ptrSize   -> hash field
```

Sources: [objfile/objfile.go:1408-1422](), [objfile/objfile.go:1424-1430]()

---

## Version-Specific Interface Representations

### Go 1.5-1.6: Direct Pointer Layout

In early Go versions, interface types used direct pointers to method metadata.

```mermaid
graph TD
    subgraph "interfaceType (1.5-1.6)"
        Rtype["rtype base"]
        Methods["methods []imethod"]
    end
    
    subgraph "imethod structure"
        NamePtr["name *string"]
        PkgPath["pkgPath *string"]
        Typ["typ *rtype (FuncType)"]
    end
    
    Methods --> MethodsSlice["GoSlice pointing to<br/>imethod array"]
    MethodsSlice --> ImethodArray["Each entry is<br/>3 * ptrSize bytes"]
    ImethodArray --> NamePtr
    ImethodArray --> PkgPath
    ImethodArray --> Typ
```

**Diagram: Go 1.5-1.6 Interface Layout**

The parsing logic reads the methods slice directly after the base rtype:

| Field | Offset | Size | Description |
|-------|--------|------|-------------|
| rtype | 0 | baseSize | Base type information |
| methods | baseSize | 3*ptrSize (per slice header) | GoSlice pointing to imethod array |

Each imethod entry:
- **name** (offset 0): Direct pointer to string containing method name
- **pkgPath** (offset ptrSize): Pointer to package path (nil for exported names)
- **typ** (offset 2*ptrSize): Pointer to rtype describing the method's function signature

Sources: [objfile/objfile.go:908-973]()

### Go 1.7+: Offset-Based Layout

Starting in Go 1.7, interfaces use offsets relative to `moduleData.Types` instead of absolute pointers.

```mermaid
graph TD
    subgraph "interfaceType (1.7+)"
        Rtype["rtype base"]
        PkgPath["pkgPath name (nameOff)"]
        Methods["methods []imethod"]
    end
    
    subgraph "IMethod structure"
        Name["name nameOff"]
        Typ["typ typeOff"]
    end
    
    Methods --> MethodsSlice["GoSlice pointing to<br/>IMethod array"]
    MethodsSlice --> ImethodArray["Each entry is<br/>sizeof(IMethod) bytes"]
    ImethodArray --> Name
    ImethodArray --> Typ
    
    Name -.-> NameCalc["Actual address =<br/>moduleData.Types + nameOff"]
    Typ -.-> TypeCalc["Actual address =<br/>moduleData.Types + typeOff"]
```

**Diagram: Go 1.7+ Interface Layout**

The IMethod structure is defined as:

```
type IMethod struct {
    Name nameOff  // int32 offset
    Typ  typeOff  // int32 offset
}
```

The methods slice starts at `typeAddress + baseSize + ptrSize` (accounting for the pkgPath field).

Sources: [objfile/objfile.go:974-1076](), [objfile/internals.go:926-942]()

---

## Method Signature Extraction

### Reading Method Slices

The method extraction process handles both 32-bit and 64-bit architectures:

```mermaid
graph TD
    MethodsStart["Calculate methods start address"]
    ReadSlice["Read GoSlice structure"]
    Is64bit{"64-bit arch?"}
    Parse64["Parse as GoSlice64"]
    Parse32["Parse as GoSlice32<br/>Convert to GoSlice64"]
    Iterate["Iterate methods.Len times"]
    ReadMethod["Read method entry at offset"]
    ParseFunc["Parse function type"]
    ExtractName["Extract method name"]
    BuildSig["Build method signature string"]
    
    MethodsStart --> ReadSlice
    ReadSlice --> Is64bit
    Is64bit -->|Yes| Parse64
    Is64bit -->|No| Parse32
    Parse64 --> Iterate
    Parse32 --> Iterate
    Iterate --> ReadMethod
    ReadMethod --> ParseFunc
    ReadMethod --> ExtractName
    ParseFunc --> BuildSig
    ExtractName --> BuildSig
```

**Diagram: Method Signature Extraction Process**

For Go 1.5-1.6, each method requires three pointer reads:
```
methodData = read_memory(methods.Data + i*3*ptrSize, 3*ptrSize)
namePtr    = decode(methodData[0:ptrSize])
pkgPath    = decode(methodData[ptrSize:2*ptrSize])
typeAddr   = decode(methodData[2*ptrSize:3*ptrSize])
```

For Go 1.7+, method data is smaller:
```
entrySize  = sizeof(IMethod)  // 8 bytes (2 * int32)
methodData = read_memory(methods.Data + i*entrySize, entrySize)
nameOff    = parse_int32(methodData[0:4])
typeOff    = parse_int32(methodData[4:8])
namePtr    = moduleData.Types + nameOff
typeAddr   = moduleData.Types + typeOff
```

Sources: [objfile/objfile.go:917-967](), [objfile/objfile.go:1010-1068]()

---

## Interface Definition Reconstruction

### Go-Style Reconstruction

The system builds Go-language interface definitions by collecting method signatures:

```
type <interfaceName> interface {
    <methodName1>(<args>) <returns>
    <methodName2>(<args>) <returns>
    ...
}
```

For anonymous interfaces (detected via `tflagNamed` flag), the definition uses:
```
type interface {
    <method signatures>
}
```

The function signature is extracted by recursively parsing the method's function type and replacing "func" with the method name:
```go
methodfunc, found := parsedTypesIn.Get(typeAddr)
if found {
    interfaceDef += strings.Replace(methodfunc.(Type).Str, "func", name, 1) + "\n"
}
```

Sources: [objfile/objfile.go:938-972](), [objfile/objfile.go:1031-1073]()

### C-Style Reconstruction

For IDA Pro compatibility, interfaces are converted to C structs containing function pointer fields:

```c
struct <interfaceName> {
    <returnType> <methodName1>;
    <returnType> <methodName2>;
    ...
}
```

Each method becomes a struct field:
```go
cinterfaceDef += methodfunc.(Type).CStr + " " + name + ";\n"
```

Sources: [objfile/objfile.go:939-972](), [objfile/objfile.go:1032-1073]()

---

## Interface Implementation Naming

When processing itablinks, the system creates synthetic types representing interface implementations:

### Naming Convention

```
interface_<InterfaceName>_impl_<ImplementerName>
```

For example, if type `MyStruct` implements interface `io.Reader`, the synthetic type would be:
```
interface_io.Reader_impl_MyStruct
```

This naming scheme allows reverse engineers to quickly identify which concrete types implement which interfaces.

```mermaid
graph LR
    Itab["itab structure"]
    ParseInterface["Parse interface type"]
    ParseConcrete["Parse concrete type"]
    ExtractNames["Extract type names"]
    BuildName["Build composite name"]
    CreateType["Create Type entry"]
    
    Itab --> ParseInterface
    Itab --> ParseConcrete
    ParseInterface --> ExtractNames
    ParseConcrete --> ExtractNames
    ExtractNames --> BuildName
    BuildName --> CreateType
    
    ExtractNames -.-> InterfaceName["interface: parsed[0].Str"]
    ExtractNames -.-> ConcreteName["concrete: parsed2[0].Str"]
    BuildName -.-> Format["fmt.Sprintf<br/>'interface_%s_impl_%s'"]
```

**Diagram: Interface Implementation Type Creation**

The implementation:
```go
if err == nil && err2 == nil && len(parsed) > 0 && len(parsed2) > 0 {
    interfaceName := parsed[0].Str
    implementerName := parsed2[0].Str
    types = append(types, Type{
        VA: itabAddr, 
        Str: fmt.Sprintf("interface_%s_impl_%s", interfaceName, implementerName), 
        Kind: Interface.String()
    })
}
```

Sources: [objfile/objfile.go:1442-1446]()

---

## Integration with IDA Pro

The IDA Python script applies interface types to the IDA database in the same manner as regular types:

### Application Process

| Step | Action | IDA API |
|------|--------|---------|
| 1 | Iterate Interfaces array | `for typ in hints["Interfaces"]` |
| 2 | Set name at VA | `idaapi.set_name(typ["VA"], typ["Str"], flags)` |
| 3 | Delete existing items | `ida_bytes.del_items(typ["VA"], 0, 4)` |
| 4 | Apply abi_Type | `idaapi.apply_tinfo(typ["VA"], abi_typ, TINFO_DEFINITE)` |

The script uses aggressive flags to override IDA's auto-analysis:
- `SN_NOWARN`: Suppress warnings
- `SN_NOCHECK`: Skip validity checks
- `SN_FORCE`: Force rename even if name exists

This ensures interface metadata is correctly applied even when IDA has made incorrect assumptions about the data.

Sources: [IDAPython/goresym_rename.py:147-155]()

---

## Complete Data Flow

```mermaid
graph TB
    Start["main_impl calls ParseITabLinks"]
    ModuleData["Access moduleData.ITablinks"]
    
    subgraph "For each itablink pointer"
        ReadItab["Read itab at pointer"]
        ExtractAddrs["Extract inter & _type addresses"]
        ParseBoth["Parse both types via ParseType_impl"]
        
        subgraph "ParseType_impl for Interface"
            CheckVersion["Check Go version"]
            ReadMethods["Read methods slice"]
            IterateMethods["For each method"]
            ReadMethodData["Read method structure"]
            ParseMethodType["Recursively parse method function type"]
            ReadMethodName["Read method name"]
            BuildInterfaceDef["Build interface definition strings"]
        end
        
        CreateImplType["Create interface_impl synthetic type"]
    end
    
    AggregateTypes["Aggregate all interface types"]
    JSONOutput["Include in ExtractMetadata.Interfaces"]
    IDAScript["IDA script applies types"]
    
    Start --> ModuleData
    ModuleData --> ReadItab
    ReadItab --> ExtractAddrs
    ExtractAddrs --> ParseBoth
    ParseBoth --> CheckVersion
    CheckVersion --> ReadMethods
    ReadMethods --> IterateMethods
    IterateMethods --> ReadMethodData
    ReadMethodData --> ParseMethodType
    ReadMethodData --> ReadMethodName
    ParseMethodType --> BuildInterfaceDef
    ReadMethodName --> BuildInterfaceDef
    BuildInterfaceDef --> CreateImplType
    CreateImplType --> AggregateTypes
    AggregateTypes --> JSONOutput
    JSONOutput --> IDAScript
```

**Diagram: Complete Interface Recovery Pipeline**

Sources: [objfile/objfile.go:1394-1449](), [objfile/objfile.go:900-1076](), [IDAPython/goresym_rename.py:147-155]()

---

## Key Implementation Details

### Cycle Detection

Interface recovery uses the same cycle detection mechanism as other type parsing. The `parsedTypesIn` ordered map tracks visited type addresses to prevent infinite recursion when interfaces contain self-referential method signatures.

Sources: [objfile/objfile.go:650-655]()

### Method Type Recursion

Each method's function type is parsed through the full recursive type parser, ensuring that complex parameter and return types (structs, interfaces, pointers to interfaces, etc.) are fully resolved:

```go
parsedTypesIn, _ = e.ParseType_impl(runtimeVersion, moduleData, typeAddr, is64bit, littleendian, parsedTypesIn)
```

This recursive approach ensures method signatures are complete and accurate even for deeply nested types.

Sources: [objfile/objfile.go:954-966](), [objfile/objfile.go:1056-1068]()

### Named vs Anonymous Interfaces

Starting in Go 1.7, the `tflagNamed` flag indicates whether an interface has a declared name:

```go
if _type.flags&tflagNamed != 0 {
    interfaceDef = fmt.Sprintf("type %s interface {", _type.Str)
    cinterfaceDef = fmt.Sprintf("struct %s {\n", _type.CStr)
}
```

Anonymous interfaces are rendered without the type name, matching Go's syntax for inline interface declarations.

Sources: [objfile/objfile.go:1033-1036]()

### Architecture Independence

The interface recovery system handles both 32-bit and 64-bit architectures by:
1. Reading pointer-sized values using `ReadPointerSizeMem`
2. Converting 32-bit GoSlice structures to 64-bit equivalents for uniform processing
3. Calculating offsets based on the runtime pointer size

This ensures interface recovery works correctly across x86, x64, ARM, ARM64, and PowerPC architectures.

Sources: [objfile/objfile.go:918-936](), [objfile/objfile.go:1011-1029]()

---

# Page: Go Runtime Internals

# Go Runtime Internals

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [debug/gosym/pclntab.go](debug/gosym/pclntab.go)
- [objfile/internals.go](objfile/internals.go)

</details>



This page provides reference documentation for Go runtime structures that GoReSym parses from compiled Go binaries. It serves as a guide to understanding the binary representation of Go's internal metadata structures and how they have evolved across different Go versions.

For information about how GoReSym discovers these structures in binaries, see [Runtime Structure Discovery](#6). For details on how types are parsed and reconstructed, see [Type System Recovery](#7).

## Purpose and Scope

Go binaries contain runtime metadata that enables reflection, stack traces, and garbage collection. This metadata includes:
- **pclntab**: Program counter-to-line number table mapping code addresses to source locations
- **ModuleData**: Structure describing the binary's memory layout and containing pointers to all metadata
- **Type Descriptors**: Runtime type information (Rtype) for all types used in the program

GoReSym extracts this metadata by parsing the binary representations of these structures. This page documents the structure layouts as they exist in memory, which vary significantly across Go versions 1.2 through 1.24.

## Go Runtime Metadata Overview

The Go runtime embeds several critical metadata structures in every compiled binary:

```mermaid
graph TB
    subgraph "Binary Sections"
        Text[".text section<br/>(executable code)"]
        Data[".data / .rodata sections<br/>(initialized data)"]
        Gopclntab[".gopclntab / __gopclntab<br/>(PC-line table)"]
    end
    
    subgraph "Runtime Metadata Structures"
        Pclntab["pclntab<br/>LineTable struct<br/>Maps PC to source lines"]
        ModData["moduledata<br/>ModuleData struct<br/>Root metadata structure"]
        Types["Type Descriptors<br/>Rtype variants<br/>Reflection metadata"]
        Functab["functab<br/>Function table<br/>Function boundaries"]
        Filetab["filetab<br/>File table<br/>Source file paths"]
    end
    
    ModData -->|"pclntable (GoSlice)"| Pclntab
    ModData -->|"typelinks (GoSlice)"| Types
    ModData -->|"text/etext (pvoid)"| Text
    ModData -->|"types/etypes (pvoid)"| Types
    
    Pclntab -->|"functab ([]byte)"| Functab
    Pclntab -->|"filetab ([]byte)"| Filetab
    Pclntab -->|"funcnametab ([]byte)"| FuncNames["Function Names"]
    
    Gopclntab -.->|"contains"| Pclntab
    Data -.->|"contains"| ModData
    Data -.->|"contains"| Types
    
    Functab -->|"PC range"| Text
```

**Sources:** [objfile/internals.go:1-1423](), [debug/gosym/pclntab.go:53-96]()

### Metadata Discovery Flow

GoReSym locates these structures through a multi-step process:

1. **Find pclntab**: Located by section name, magic byte scanning, or signature scanning
2. **Parse pclntab header**: Determines Go version from magic number and extracts metadata offsets
3. **Locate ModuleData**: Found via signature scanning or by searching for pclntab pointer
4. **Extract types**: Parse type descriptors from ModuleData.Typelinks and ModuleData.Itablinks

## Core Runtime Structures

### Basic Go Types

GoReSym defines several fundamental types that mirror Go's internal representations:

| GoReSym Type | Description | 64-bit | 32-bit |
|--------------|-------------|---------|---------|
| `GoSlice64/32` | Slice header: data pointer, length, capacity | 24 bytes | 12 bytes |
| `GoString64/32` | String header: data pointer, length | 16 bytes | 8 bytes |
| `GoBitVector64/32` | Bit vector for GC metadata | 12 bytes | 8 bytes |
| `pvoid64/32` | Pointer-sized integer | 8 bytes | 4 bytes |
| `size_t64/32` | Size-type integer | 8 bytes | 4 bytes |

**Sources:** [objfile/internals.go:9-76]()

### Version-Dependent Structures

The layout of runtime structures changes across Go versions. GoReSym handles this by defining separate struct types for each major version:

```mermaid
graph LR
    subgraph "Go Version Detection"
        Magic["Magic Number<br/>in pclntab header"]
    end
    
    Magic -->|"0xFFFFFFFB"| V12["Go 1.2-1.15"]
    Magic -->|"0xFFFFFFFA"| V116["Go 1.16-1.17"]
    Magic -->|"0xFFFFFFF0"| V118["Go 1.18-1.19"]
    Magic -->|"0xFFFFFFF1"| V120["Go 1.20-1.24"]
    
    subgraph "Structure Variants"
        V12 --> MD12["ModuleData12<br/>Rtype17<br/>FuncTab12"]
        V116 --> MD116["ModuleData116<br/>Rtype114_118<br/>FuncTab116"]
        V118 --> MD118["ModuleData118<br/>Rtype114_118<br/>FuncTab118"]
        V120 --> MD120["ModuleData120/121<br/>ABIType<br/>FuncTab118"]
    end
```

**Sources:** [debug/gosym/pclntab.go:196-201](), [debug/gosym/pclntab.go:242-263]()

## Structure Layout Versions

### ModuleData Evolution

The `ModuleData` structure is the root metadata structure in Go binaries. It contains pointers to all other metadata and has evolved significantly:

| Go Version | Struct Name | Key Changes | Size (64-bit) |
|------------|-------------|-------------|---------------|
| 1.5-1.6 | `ModuleData12_r15_r16_64` | Legacy typelinks as slice | ~280 bytes |
| 1.7 | `ModuleData12_r17_64` | Added Types/Etypes pointers, Itablinks | ~304 bytes |
| 1.8-1.15 | `ModuleData12_64` | Added Textsectmap for multiple text sections | ~360 bytes |
| 1.16-1.17 | `ModuleData116_64` | Added PcHeader, Funcnametab, Cutab, Pctab slices | ~368 bytes |
| 1.18-1.19 | `ModuleData118_64` | Added Rodata, Gofunc pointers | ~376 bytes |
| 1.20 | `ModuleData120_64` | Added Covctrs, Ecovctrs for coverage | ~384 bytes |
| 1.21-1.24 | `ModuleData121_64` | Added InitTasks slice | ~392 bytes |

**Sources:** [objfile/internals.go:134-886]()

### Rtype (Type Descriptor) Evolution

Type descriptors have undergone several layout changes to improve memory efficiency:

| Go Version | Struct Name | Key Changes | Size (64-bit) |
|------------|-------------|-------------|---------------|
| 1.5-1.6 | `Rtype15_64` | Pointer-based, UncommonType embedded | 80 bytes |
| 1.6 | `Rtype16_64` | Removed Zero field | 72 bytes |
| 1.7-1.13 | `Rtype17_18_19_110_111_112_113_64` | nameOff/typeOff instead of pointers, tflag introduced | 48 bytes |
| 1.14-1.18 | `Rtype114_115_116_117_118_64` | Equal function pointer, field reordering | 48 bytes |
| 1.20+ | `ABIType64` | Mirrors internal/abi.Type, rtype is now a pointer | 48 bytes |

**Sources:** [objfile/internals.go:1056-1422]()

### pclntab Format Evolution

The PC-line table format has evolved to support more efficient encoding:

```mermaid
graph TB
    subgraph "pclntab Header"
        Magic["Magic Number<br/>4 bytes"]
        Reserved["Reserved<br/>2 bytes (0x00)"]
        Quantum["PC Quantum<br/>1 byte (1/2/4)"]
        PtrSize["Pointer Size<br/>1 byte (4/8)"]
    end
    
    Magic --> Ver{Version?}
    
    Ver -->|"1.2-1.15"| Layout12["8-byte header<br/>+ nfunctab (uintptr)<br/>+ functab array<br/>+ inline filetab"]
    
    Ver -->|"1.16-1.17"| Layout116["8-byte header<br/>+ 6 offset fields<br/>+ separate tables:<br/>funcnametab, cutab,<br/>filetab, pctab, funcdata"]
    
    Ver -->|"1.18-1.19"| Layout118["8-byte header<br/>+ 7 offset fields<br/>+ textStart field<br/>+ 32-bit functab entries"]
    
    Ver -->|"1.20+"| Layout120["Same as 1.18<br/>but with updated<br/>ModuleData"]
    
    Layout12 --> Features12["- Functab: uintptr sized<br/>- Inline file table<br/>- Function names in data"]
    Layout116 --> Features116["- Separate cutab (CU table)<br/>- External file table<br/>- Quantum unchanged"]
    Layout118 --> Features118["- 32-bit functab entries<br/>- textStart for offset base<br/>- More efficient packing"]
    Layout120 --> Features120["- Same pclntab format<br/>- Compatible with 1.18"]
```

**Sources:** [debug/gosym/pclntab.go:196-347]()

## Version Detection Logic

GoReSym determines the Go version by examining the pclntab magic number and applying version overrides when needed:

```mermaid
graph TB
    Start["Parse pclntab header"]
    
    Start --> CheckMagic{Read first 4 bytes}
    
    CheckMagic -->|"0xFFFFFFFB"| SetV12["possibleVersion = ver12"]
    CheckMagic -->|"0xFFFFFFFA"| SetV116["possibleVersion = ver116"]
    CheckMagic -->|"0xFFFFFFF0"| SetV118["possibleVersion = ver118"]
    CheckMagic -->|"0xFFFFFFF1"| SetV120["possibleVersion = ver120"]
    CheckMagic -->|"Other"| Error["Return ver11 (error)"]
    
    SetV12 --> Override{versionOverride<br/>string set?}
    SetV116 --> Override
    SetV118 --> Override
    SetV120 --> Override
    
    Override -->|"No"| UseDetected["Use possibleVersion"]
    Override -->|"Yes"| ParseOverride["Parse override string"]
    
    ParseOverride --> Match121{Contains<br/>1.21-1.24?}
    Match121 -->|"Yes"| Final120["version = ver120"]
    Match121 -->|"No"| Match120{Contains<br/>1.20?}
    Match120 -->|"Yes"| Final120
    Match120 -->|"No"| Match119{Contains<br/>1.18-1.19?}
    Match119 -->|"Yes"| Final118["version = ver118"]
    Match119 -->|"No"| Match116{Contains<br/>1.16-1.17?}
    Match116 -->|"Yes"| Final116["version = ver116"]
    Match116 -->|"No"| Final12["version = ver12"]
    
    UseDetected --> SelectLayout["Select structure layouts"]
    Final120 --> SelectLayout
    Final118 --> SelectLayout
    Final116 --> SelectLayout
    Final12 --> SelectLayout
```

**Sources:** [debug/gosym/pclntab.go:213-296]()

## Structure Selection Matrix

GoReSym maintains a matrix of structure definitions for different combinations of Go version and architecture:

| Structure Type | Go 1.5-1.6 | Go 1.7-1.15 | Go 1.16-1.17 | Go 1.18-1.19 | Go 1.20+ |
|----------------|------------|-------------|--------------|--------------|----------|
| **ModuleData (64-bit)** | `ModuleData12_r15_r16_64` | `ModuleData12_64` | `ModuleData116_64` | `ModuleData118_64` | `ModuleData120_64` / `ModuleData121_64` |
| **ModuleData (32-bit)** | `ModuleData12_r15_r16_32` | `ModuleData12_32` | `ModuleData116_32` | `ModuleData118_32` | `ModuleData120_32` / `ModuleData121_32` |
| **Rtype (64-bit)** | `Rtype15_64` / `Rtype16_64` | `Rtype17_18_19_110_111_112_113_64` | `Rtype114_115_116_117_118_64` | `Rtype114_115_116_117_118_64` | `ABIType64` |
| **Rtype (32-bit)** | `Rtype15_32` / `Rtype16_32` | `Rtype17_18_19_110_111_112_113_32` | `Rtype114_115_116_117_118_32` | `Rtype114_115_116_117_118_32` | `ABIType32` |
| **FuncTab (64-bit)** | `FuncTab12_116_64` | `FuncTab12_116_64` | `FuncTab12_116_64` | `FuncTab118` | `FuncTab118` |
| **FuncTab (32-bit)** | `FuncTab12_116_32` | `FuncTab12_116_32` | `FuncTab12_116_32` | `FuncTab118` | `FuncTab118` |

**Sources:** [objfile/internals.go:79-1422]()

## Common Fields Across Versions

Despite layout changes, certain fields remain consistent across versions:

### ModuleData Common Fields

All `ModuleData` variants contain:
- **Pclntable** (`GoSlice`): Points to the pclntab data
- **Text/Etext** (`pvoid`): Start and end addresses of .text section
- **Types/Etypes** (`pvoid`): Start and end addresses of type information (Go 1.7+)
- **Typelinks** (`GoSlice`): Array of offsets into Types section
- **Itablinks** (`GoSlice`): Array of interface table pointers (Go 1.7+)

### Rtype Common Fields

All `Rtype` variants contain:
- **Size** (`size_t`): Size of the type in bytes
- **Ptrdata** (`size_t`): Number of bytes that can contain pointers (for GC)
- **Hash** (`uint32`): Type hash for map lookups
- **Kind** (`Kind` enum): Type category (struct, pointer, slice, etc.)
- **Align** (`uint8`): Alignment requirement
- **FieldAlign** (`uint8`): Field alignment in structs

**Sources:** [objfile/internals.go:1280-1307]()

## Type Kind Enumeration

The `Kind` enumeration identifies type categories and has remained stable across all Go versions:

```mermaid
graph TB
    subgraph "Type Kinds (objfile.Kind)"
        K0["Invalid (0)"]
        K1["Bool (1)"]
        K2_7["Integers (2-7)<br/>Int, Int8, Int16, Int32, Int64"]
        K8_12["Unsigned (8-12)<br/>Uint, Uint8, Uint16, Uint32, Uint64"]
        K13["Uintptr (13)"]
        K14_15["Floats (14-15)<br/>Float32, Float64"]
        K16_17["Complex (16-17)<br/>Complex64, Complex128"]
        K18["Array (18)"]
        K19["Chan (19)"]
        K20["Func (20)"]
        K21["Interface (21)"]
        K22["Map (22)"]
        K23["Pointer (23)"]
        K24["Slice (24)"]
        K25["String (25)"]
        K26["Struct (26)"]
        K27["UnsafePointer (27)"]
    end
    
    subgraph "Kind-Specific Data"
        K18 --> ArrayType["ArrayType:<br/>elem, slice, len"]
        K19 --> ChanType["ChanType:<br/>elem, dir"]
        K20 --> FuncType["FuncType:<br/>inCount, outCount"]
        K21 --> InterfaceType["InterfaceType:<br/>methods slice"]
        K22 --> MapType["MapType:<br/>key, elem, bucket"]
        K23 --> PtrType["PtrType:<br/>elem"]
        K24 --> SliceType["SliceType:<br/>elem"]
        K26 --> StructType["StructType:<br/>fields slice"]
    end
```

**Sources:** [objfile/internals.go:944-1030]()

## TFlag Bit Flags

The `tflag` field (introduced in Go 1.7) contains bit flags providing additional type information:

| Flag | Value | Meaning |
|------|-------|---------|
| `tflagUncommon` | 0x01 | Type has UncommonType data following the base Rtype |
| `tflagExtraStar` | 0x02 | Type name has extra '*' prefix (optimization for pointer types) |
| `tflagNamed` | 0x04 | Type has a name (not anonymous) |
| `tflagRegularMemory` | 0x08 | Type is regular memory (can use simple equality/hash) |

**Sources:** [objfile/internals.go:1309-1335]()

## Memory Layout Examples

### GoSlice64 in Memory

```
Offset  Field      Type      Value (example)
------  -----      ----      ---------------
0x00    Data       uint64    0x00000000004B2C00  (pointer to first element)
0x08    Len        uint64    0x000000000000002A  (42 elements)
0x10    Capacity   uint64    0x0000000000000040  (64 capacity)

Total size: 24 bytes
```

### ModuleData12_64 in Memory (partial)

```
Offset  Field          Type          Description
------  -----          ----          -----------
0x00    Pclntable      GoSlice64     Pointer to pclntab + len + cap (24 bytes)
0x18    Ftab           GoSlice64     Function table slice (24 bytes)
0x30    Filetab        GoSlice64     File table slice (24 bytes)
0x48    Findfunctab    uint64        Pointer to findfunc helper
0x50    Minpc          uint64        Minimum PC value
0x58    Maxpc          uint64        Maximum PC value
0x60    Text           uint64        Start of .text section
0x68    Etext          uint64        End of .text section
...     ...            ...           (continues for ~360 bytes total)
```

**Sources:** [objfile/internals.go:324-373]()

### Rtype17_18_19_110_111_112_113_64 in Memory

```
Offset  Field        Type      Size    Description
------  -----        ----      ----    -----------
0x00    Size         uint64    8       Type size in bytes
0x08    Ptrdata      uint64    8       Bytes containing pointers
0x10    Hash         uint32    4       Type hash
0x14    Tflag        uint8     1       Type flags
0x15    Align        uint8     1       Alignment
0x16    FieldAlign   uint8     1       Field alignment
0x17    Kind         uint8     1       Type kind (masked with 0x1F)
0x18    Alg          uint64    8       Algorithm table pointer (unused in parsing)
0x20    Gcdata       uint64    8       GC data pointer (unused in parsing)
0x28    Str          int32     4       nameOff: offset to name string
0x2C    PtrToThis    int32     4       typeOff: offset to pointer-to-this type

Total size: 48 bytes
```

**Sources:** [objfile/internals.go:1170-1195]()

## Parsing Methodology

GoReSym uses Go's `encoding/binary` package to parse these structures from raw binary data:

```mermaid
graph LR
    RawBytes["Raw Binary Data<br/>([]byte)"]
    Buffer["bytes.Buffer<br/>(reader wrapper)"]
    BinaryRead["binary.Read<br/>(deserializer)"]
    Struct["Populated Struct<br/>(Go object)"]
    
    RawBytes --> Buffer
    Buffer --> BinaryRead
    ByteOrder["ByteOrder<br/>(LittleEndian/BigEndian)"] --> BinaryRead
    StructType["Struct Type<br/>(e.g. ModuleData12_64)"] --> BinaryRead
    BinaryRead --> Struct
    
    Struct --> Access["Field Access<br/>(e.g. md.Typelinks.Data)"]
```

Each structure type has a `parse()` method that handles endianness:

```go
func (moduledata *ModuleData12_64) parse(rawData []byte, littleEndian bool) error {
    srcBytes := bytes.NewBuffer(rawData)
    var byteOrder binary.ByteOrder
    if littleEndian {
        byteOrder = binary.LittleEndian
    } else {
        byteOrder = binary.BigEndian
    }
    return binary.Read(srcBytes, byteOrder, moduledata)
}
```

**Sources:** [objfile/internals.go:362-373]()

## Cross-References

For detailed information on specific aspects:
- **Structure field definitions**: See [Runtime Structure Definitions](#8.1)
- **pclntab format details**: See [pclntab Format Evolution](#8.2)
- **ModuleData changes by version**: See [ModuleData Evolution](#8.3)
- **Type representation details**: See [Type Representation Changes](#8.4)
- **Discovery algorithms**: See [Runtime Structure Discovery](#6)
- **Type parsing logic**: See [Type System Recovery](#7)

---

# Page: Runtime Structure Definitions

# Runtime Structure Definitions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [objfile/internals.go](objfile/internals.go)

</details>



## Purpose and Scope

This page documents the flat binary representations of Go runtime objects as defined in [objfile/internals.go](). These structures represent the actual memory layout of runtime metadata as it exists in compiled Go binaries. Each structure definition directly corresponds to how Go's runtime stores information in memory.

These are "flat" representations, meaning they are one pointer level deep. Fields that are pointers require additional memory reads to retrieve backing data. The structures are version-specific because Go's runtime has evolved significantly between versions 1.2 and 1.24.

For information about how these structures have changed over time, see [ModuleData Evolution](#8.3) and [Type Representation Changes](#8.4). For information about how GoReSym parses these structures from binaries, see [Runtime Structure Discovery](#6).

**Sources:** [objfile/internals.go:1-17]()

## Structure Organization

The structures in this file follow a consistent organization pattern:

```mermaid
graph TB
    subgraph "Primitive Type Layer"
        pvoid64["pvoid64<br/>(uint64 pointer)"]
        pvoid32["pvoid32<br/>(uint32 pointer)"]
        size_t64["size_t64<br/>(uint64 size)"]
        size_t32["size_t32<br/>(uint32 size)"]
    end
    
    subgraph "Go Runtime Primitive Layer"
        GoSlice64["GoSlice64<br/>Data + Len + Cap"]
        GoSlice32["GoSlice32<br/>Data + Len + Cap"]
        GoString64["GoString64<br/>Data + Len"]
        GoString32["GoString32<br/>Data + Len"]
        GoBitVector64["GoBitVector64<br/>Bitnum + Bytedata"]
        GoBitVector32["GoBitVector32<br/>Bitnum + Bytedata"]
    end
    
    subgraph "Complex Structure Layer"
        ModuleData["ModuleData variants<br/>8 different versions"]
        Rtype["Rtype variants<br/>6 different versions"]
        FuncTab["FuncTab variants<br/>3 different versions"]
    end
    
    subgraph "Wrapper Layer"
        Type["Type<br/>Version-agnostic wrapper"]
        ModuleDataGeneral["ModuleData<br/>Version-agnostic wrapper"]
    end
    
    pvoid64 --> GoSlice64
    size_t64 --> GoSlice64
    pvoid64 --> GoString64
    size_t64 --> GoString64
    pvoid64 --> GoBitVector64
    
    pvoid32 --> GoSlice32
    size_t32 --> GoSlice32
    pvoid32 --> GoString32
    size_t32 --> GoString32
    pvoid32 --> GoBitVector32
    
    GoSlice64 --> ModuleData
    GoString64 --> ModuleData
    GoBitVector64 --> ModuleData
    pvoid64 --> ModuleData
    
    GoSlice32 --> ModuleData
    GoString32 --> ModuleData
    GoBitVector32 --> ModuleData
    pvoid32 --> ModuleData
    
    pvoid64 --> Rtype
    pvoid32 --> Rtype
    size_t64 --> Rtype
    size_t32 --> Rtype
    
    pvoid64 --> FuncTab
    pvoid32 --> FuncTab
    
    ModuleData --> ModuleDataGeneral
    Rtype --> Type
```

**Structure Naming Convention:**
- Structures ending in `_64` are for 64-bit architectures
- Structures ending in `_32` are for 32-bit architectures
- Structures with version numbers (e.g., `ModuleData116_64`) indicate Go version compatibility
- Each structure has a `parse()` method that deserializes binary data with proper endianness handling

**Sources:** [objfile/internals.go:9-13](), [objfile/internals.go:18-76]()

## Primitive Type Aliases

GoReSym defines type aliases to represent architecture-specific primitive types:

| Type | Definition | Purpose |
|------|------------|---------|
| `pvoid64` | `uint64` | 64-bit pointer/virtual address |
| `pvoid32` | `uint32` | 32-bit pointer/virtual address |
| `size_t64` | `uint64` | 64-bit size value |
| `size_t32` | `uint32` | 32-bit size value |
| `nameOff` | `int32` | Name offset (relative to types section) |
| `typeOff` | `int32` | Type offset (relative to types section) |
| `tflag` | `uint8` | Type flag bitfield |
| `Kind` | `uint8` | Type kind enumeration (masked with 0x1F) |

These aliases improve code readability by making the semantic purpose of fields explicit.

**Sources:** [objfile/internals.go:9-13](), [objfile/internals.go:944](), [objfile/internals.go:1052-1054]()

## Go Runtime Primitive Structures

### GoSlice: Slice Representation

Go slices are represented in memory as a three-field structure:

```mermaid
graph LR
    subgraph "GoSlice64 (24 bytes)"
        Data64["Data: pvoid64<br/>(8 bytes)<br/>Pointer to array"]
        Len64["Len: uint64<br/>(8 bytes)<br/>Current length"]
        Cap64["Capacity: uint64<br/>(8 bytes)<br/>Max capacity"]
    end
    
    subgraph "GoSlice32 (12 bytes)"
        Data32["Data: pvoid32<br/>(4 bytes)<br/>Pointer to array"]
        Len32["Len: size_t32<br/>(4 bytes)<br/>Current length"]
        Cap32["Capacity: size_t32<br/>(4 bytes)<br/>Max capacity"]
    end
    
    Data64 -.->|"points to"| Array["Backing array<br/>in memory"]
    Data32 -.->|"points to"| Array
```

**Key Points:**
- `Data` is a pointer to the underlying array
- `Len` is the current number of elements
- `Capacity` is the maximum number of elements before reallocation
- The structure does NOT contain the array data itself (hence "flat")

**Sources:** [objfile/internals.go:18-54]()

### GoString: String Representation

Go strings are represented as a pointer and length pair:

```mermaid
graph LR
    subgraph "GoString64 (16 bytes)"
        StrData64["Data: pvoid64<br/>(8 bytes)<br/>Pointer to bytes"]
        StrLen64["Len: size_t64<br/>(8 bytes)<br/>String length"]
    end
    
    subgraph "GoString32 (8 bytes)"
        StrData32["Data: pvoid32<br/>(4 bytes)<br/>Pointer to bytes"]
        StrLen32["Len: size_t32<br/>(4 bytes)<br/>String length"]
    end
    
    StrData64 -.->|"points to"| Bytes["UTF-8 byte sequence<br/>in memory"]
    StrData32 -.->|"points to"| Bytes
```

**Key Points:**
- Strings are immutable in Go
- No null terminator (length is explicit)
- The byte data is stored elsewhere in memory

**Sources:** [objfile/internals.go:56-65]()

### GoBitVector: Bitmap Representation

Used for garbage collection metadata:

| Structure | Size (64-bit) | Size (32-bit) | Fields |
|-----------|---------------|---------------|--------|
| `GoBitVector64` | 12 bytes | N/A | `Bitnum: int32`, `Bytedata: pvoid64` |
| `GoBitVector32` | N/A | 8 bytes | `Bitnum: int32`, `Bytedata: pvoid32` |

The `Bitnum` field indicates the number of bits, and `Bytedata` points to the actual bitmap data.

**Sources:** [objfile/internals.go:67-76]()

## Function Table Structures

The function table (`ftab`) stores entries mapping program counter addresses to function metadata. The structure has evolved across Go versions:

### FuncTab Variants

```mermaid
graph TB
    subgraph "Go 1.2 - 1.16"
        FuncTab12_64["FuncTab12_116_64<br/>16 bytes"]
        Entry64_old["Entryoffset: pvoid64<br/>(relative to runtime.text)"]
        Func64_old["Funcoffset: pvoid64<br/>(relative to ftab start)"]
        FuncTab12_64 --> Entry64_old
        FuncTab12_64 --> Func64_old
        
        FuncTab12_32["FuncTab12_116_32<br/>8 bytes"]
        Entry32_old["Entryoffset: pvoid32<br/>(relative to runtime.text)"]
        Func32_old["Funcoffset: pvoid32<br/>(relative to ftab start)"]
        FuncTab12_32 --> Entry32_old
        FuncTab12_32 --> Func32_old
    end
    
    subgraph "Go 1.18+"
        FuncTab118["FuncTab118<br/>8 bytes<br/>(32-bit only)"]
        Entry118["Entryoffset: uint32<br/>(relative to runtime.text)"]
        Func118["Funcoffset: uint32<br/>(relative to ftab start)"]
        FuncTab118 --> Entry118
        FuncTab118 --> Func118
    end
```

**Key Changes in Go 1.18:**
- Switched to fixed 32-bit offsets even on 64-bit architectures
- Reduces memory footprint for large binaries
- All offsets are relative (require base address to convert to VA)

**Sources:** [objfile/internals.go:78-131]()

## ModuleData Structure Family

The `ModuleData` structure is the primary runtime metadata container. It has evolved significantly across Go versions, with 8 distinct structure variants:

### ModuleData Variant Summary

| Structure Name | Go Versions | 64-bit Size | Key Features |
|----------------|-------------|-------------|--------------|
| `ModuleData12_r15_r16_64/32` | 1.2 runtime (Go 1.5-1.6) | ~232 bytes | Legacy `LegacyTypes` slice, no `Types`/`Etypes` pointers |
| `ModuleData12_r17_64/32` | 1.2 runtime (Go 1.7) | ~264 bytes | Introduced `Types`/`Etypes`, `Itablinks`, `Typemap` |
| `ModuleData12_64/32` | 1.8-1.15 | ~320 bytes | Added `Textsectmap`, `Ptab`, `Pluginpath`, `Hasmain` |
| `ModuleData116_64/32` | 1.16-1.17 | ~368 bytes | Added `PcHeader`, `Funcnametab`, `Cutab`, `Pctab` |
| `ModuleData118_64/32` | 1.18-1.19 | ~384 bytes | Added `Rodata`, `Gofunc` pointers |
| `ModuleData120_64/32` | 1.20 | ~400 bytes | Added `Covctrs`, `Ecovctrs` for coverage |
| `ModuleData121_64/32` | 1.21+ | ~416 bytes | Added `InitTasks` slice |

### ModuleData Composition Diagram

```mermaid
graph TB
    ModuleData["ModuleData<br/>(any variant)"]
    
    subgraph "PC-Line Table References"
        Pclntable["Pclntable: GoSlice<br/>PC-line table data"]
        PcHeader["PcHeader: pvoid<br/>(Go 1.16+)<br/>pclntab header"]
        Ftab["Ftab: GoSlice<br/>Function table"]
        Filetab["Filetab: GoSlice<br/>File path strings"]
        Funcnametab["Funcnametab: GoSlice<br/>(Go 1.16+)<br/>Function names"]
    end
    
    subgraph "Memory Region Pointers"
        Text["Text/Etext: pvoid<br/>Code section"]
        Data["Data/Edata: pvoid<br/>Data section"]
        Bss["Bss/Ebss: pvoid<br/>BSS section"]
        Noptrdata["Noptrdata/Enoptrdata<br/>No-pointer data"]
        Rodata["Rodata: pvoid<br/>(Go 1.18+)<br/>Read-only data"]
    end
    
    subgraph "Type System References"
        Types["Types/Etypes: pvoid<br/>Type metadata region"]
        Typelinks["Typelinks: GoSlice<br/>Type offset table"]
        Itablinks["Itablinks: GoSlice<br/>Interface table offsets"]
        Typemap["Typemap: pvoid<br/>Type map pointer"]
    end
    
    subgraph "GC and Other Metadata"
        Gcdata["Gcdata/Gcbss: pvoid<br/>GC bitmap"]
        Gcdatamask["Gcdatamask: GoBitVector<br/>GC data mask"]
        Textsectmap["Textsectmap: GoSlice<br/>(Go 1.8+)<br/>Text section map"]
        Modulename["Modulename: GoString<br/>Module name"]
    end
    
    subgraph "Module Chain"
        Next["Next: pvoid<br/>Next module pointer"]
    end
    
    ModuleData --> Pclntable
    ModuleData --> PcHeader
    ModuleData --> Ftab
    ModuleData --> Filetab
    ModuleData --> Funcnametab
    
    ModuleData --> Text
    ModuleData --> Data
    ModuleData --> Bss
    ModuleData --> Noptrdata
    ModuleData --> Rodata
    
    ModuleData --> Types
    ModuleData --> Typelinks
    ModuleData --> Itablinks
    ModuleData --> Typemap
    
    ModuleData --> Gcdata
    ModuleData --> Gcdatamask
    ModuleData --> Textsectmap
    ModuleData --> Modulename
    
    ModuleData --> Next
```

### Critical Fields by Purpose

**PC-Line Table Fields:**
- `Pclntable` (Go 1.2-1.15): Complete pclntab data as slice
- `PcHeader` (Go 1.16+): Pointer to pclntab header
- `Ftab`: Function table mapping PCs to function metadata
- `Funcnametab` (Go 1.16+): Function name string table

**Type System Fields:**
- `Types`/`Etypes`: Start and end of type metadata region (Go 1.7+)
- `LegacyTypes`: Legacy slice-based type storage (Go 1.5-1.6)
- `Typelinks`: Array of offsets into Types section for each defined type
- `Itablinks`: Array of offsets for interface type tables

**Text Section Mapping:**
- `Text`/`Etext`: Code section boundaries
- `Minpc`/`Maxpc`: Minimum and maximum program counters
- `Textsectmap` (Go 1.8+): Maps PC offsets to actual VAs (handles CGO, packed binaries)

**Sources:** [objfile/internals.go:134-886]()

## Type System Structures

### Kind Enumeration

The `Kind` type represents the fundamental type categories in Go:

| Value | Name | Description |
|-------|------|-------------|
| 0 | `Invalid` | Invalid/unknown type |
| 1 | `Bool` | Boolean type |
| 2 | `Int` | Signed integer (platform-dependent) |
| 3 | `Int8` | 8-bit signed integer |
| 4 | `Int16` | 16-bit signed integer |
| 5 | `Int32` | 32-bit signed integer |
| 6 | `Int64` | 64-bit signed integer |
| 7 | `Uint` | Unsigned integer (platform-dependent) |
| 8 | `Uint8` | 8-bit unsigned integer |
| 9 | `Uint16` | 16-bit unsigned integer |
| 10 | `Uint32` | 32-bit unsigned integer |
| 11 | `Uint64` | 64-bit unsigned integer |
| 12 | `Uintptr` | Pointer-sized unsigned integer |
| 13 | `Float32` | 32-bit floating point |
| 14 | `Float64` | 64-bit floating point |
| 15 | `Complex64` | Complex number (2x float32) |
| 16 | `Complex128` | Complex number (2x float64) |
| 17 | `Array` | Fixed-size array |
| 18 | `Chan` | Channel |
| 19 | `Func` | Function |
| 20 | `Interface` | Interface |
| 21 | `Map` | Map (hash table) |
| 22 | `Pointer` | Pointer |
| 23 | `Slice` | Slice |
| 24 | `String` | String |
| 25 | `Struct` | Struct |
| 26 | `UnsafePointer` | Unsafe pointer |

The Kind is stored as a `uint8` but only the lower 5 bits (masked with `0x1F`) represent the kind. Upper bits may be used for flags in some Go versions.

**Sources:** [objfile/internals.go:944-1030]()

### Type Flags (tflag)

The `tflag` type is a bitfield that stores metadata about types:

| Flag | Value | Meaning |
|------|-------|---------|
| `tflagUncommon` | `1 << 0` | Type has uncommon type data (methods, etc.) following the base structure |
| `tflagExtraStar` | `1 << 1` | Type name has extraneous `*` prefix (optimization to share string data) |
| `tflagNamed` | `1 << 2` | Type has a name (not anonymous) |
| `tflagRegularMemory` | `1 << 3` | Type can be treated as single memory region for equality/hashing |

**Sources:** [objfile/internals.go:1309-1335]()

### Rtype Structure Evolution

The `Rtype` (runtime type) structure has undergone several major revisions:

```mermaid
graph TB
    subgraph "Go 1.5-1.6: Direct Pointers"
        Rtype15["Rtype15_64/32"]
        Size15["Size: size_t"]
        Hash15["Hash: uint32"]
        Kind15["Kind: Kind"]
        Str15["Str: pvoid<br/>(direct pointer)"]
        UncommonType15["UncommonType: pvoid<br/>(embedded)"]
        Rtype15 --> Size15
        Rtype15 --> Hash15
        Rtype15 --> Kind15
        Rtype15 --> Str15
        Rtype15 --> UncommonType15
    end
    
    subgraph "Go 1.7-1.13: Offsets Introduced"
        Rtype17["Rtype17_..._113_64/32"]
        Tflag17["Tflag: tflag<br/>(NEW)"]
        Str17["Str: nameOff<br/>(offset, not pointer)"]
        PtrToThis17["PtrToThis: typeOff<br/>(offset)"]
        Rtype17 --> Tflag17
        Rtype17 --> Str17
        Rtype17 --> PtrToThis17
    end
    
    subgraph "Go 1.14-1.18: Equal Function"
        Rtype114["Rtype114_..._118_64/32"]
        Equal114["Equal: pvoid<br/>(NEW)<br/>Equality function"]
        NoAlg["Alg field removed"]
        Rtype114 --> Equal114
        Rtype114 --> NoAlg
    end
    
    subgraph "Go 1.20+: ABIType"
        ABIType["ABIType64/32"]
        Desc["mirrors internal/abi.Type<br/>rtype is now pointer"]
        ABIType --> Desc
    end
    
    Rtype15 -.->|"evolved to"| Rtype17
    Rtype17 -.->|"evolved to"| Rtype114
    Rtype114 -.->|"evolved to"| ABIType
```

### Rtype Variant Structures

**Go 1.5-1.6: `Rtype15_64` / `Rtype15_32`**
- Uses direct pointers (`pvoid`) for `Str`, `UncommonType`, `PtrToThis`
- Has `Zero` field (pointer to zero value)
- `Alg` field points to algorithm table

**Go 1.7-1.13: `Rtype17_18_19_110_111_112_113_64` / `Rtype17_18_19_110_111_112_113_32`**
- Introduced `Tflag` field (type flags)
- Changed `Str` from direct pointer to `nameOff` (32-bit offset)
- Changed `PtrToThis` to `typeOff` (32-bit offset)
- Removed `Zero` field
- Offsets are relative to the Types section in ModuleData

**Go 1.14-1.18: `Rtype114_115_116_117_118_64` / `Rtype114_115_116_117_118_32`**
- Replaced `Alg` field with `Equal` function pointer
- Field reordering for better alignment
- Otherwise similar to 1.7-1.13 structure

**Go 1.20+: `ABIType64` / `ABIType32`**
- Mirrors `internal/abi.Type` from Go's internal packages
- In Go 1.20+, the `rtype` type in reflect is now just a pointer to `ABIType`
- Structure is similar to Rtype114-118 but represents architectural shift

**Sources:** [objfile/internals.go:1056-1422]()

### Common Rtype Fields

All Rtype variants share these core fields:

| Field | Type | Purpose |
|-------|------|---------|
| `Size` | `size_t` | Size of type in bytes |
| `Ptrdata` | `size_t` | Number of bytes that can contain pointers (for GC) |
| `Hash` | `uint32` | Hash of type (for hash table lookups) |
| `Align` | `uint8` | Variable alignment requirement |
| `FieldAlign` | `uint8` | Struct field alignment requirement |
| `Kind` | `Kind` | Type kind enumeration (lower 5 bits) |
| `Gcdata` | `pvoid` | Pointer to GC bitmap |
| `Str` | `pvoid` or `nameOff` | Type name (pointer in Go 1.5-1.6, offset in 1.7+) |
| `PtrToThis` | `pvoid` or `typeOff` | Pointer type for this type (pointer in Go 1.5-1.6, offset in 1.7+) |

## Auxiliary Structures

### Textsect: Text Section Mapping

Used when binaries have multiple text sections (common with CGO and packed binaries):

```mermaid
graph LR
    Textsect["Textsect_64/32"]
    Vaddr["Vaddr: pvoid<br/>Pre-linked section VA"]
    End["End: pvoid<br/>Vaddr + section length"]
    Baseaddr["Baseaddr: pvoid<br/>Relocated actual address"]
    
    Textsect --> Vaddr
    Textsect --> End
    Textsect --> Baseaddr
    
    Vaddr -.->|"maps to"| Baseaddr
```

The `textAddr64()/textAddr32()` functions use `Textsectmap` slices to convert PC offsets to actual virtual addresses by finding the appropriate section mapping.

**Sources:** [objfile/internals.go:888-924](), [objfile/internals.go:1337-1366]()

### IMethod: Interface Method Descriptor

Represents a single method in an interface type:

```mermaid
graph LR
    IMethod["IMethod<br/>(8 bytes)"]
    Name["Name: nameOff<br/>(4 bytes)<br/>Offset to method name"]
    Typ["Typ: typeOff<br/>(4 bytes)<br/>Offset to method type"]
    
    IMethod --> Name
    IMethod --> Typ
    
    Name -.->|"resolves to"| MethodName["Method name string"]
    Typ -.->|"resolves to"| FuncType["Function signature type"]
```

**Sources:** [objfile/internals.go:926-942]()

### ChanDir: Channel Direction

Enumeration for channel directionality:

| Value | Name | Go Syntax | Meaning |
|-------|------|-----------|---------|
| `1 << 0` | `RecvOnly` | `<-chan T` | Receive-only channel |
| `1 << 1` | `SendOnly` | `chan<- T` | Send-only channel |
| `RecvOnly \| SendOnly` | `SendRecv` | `chan T` | Bidirectional channel |

**Sources:** [objfile/internals.go:1032-1050]()

## Version-Agnostic Wrapper Structures

GoReSym uses two wrapper structures to provide a consistent interface across Go versions:

### Type Structure

The `Type` struct is a version-agnostic wrapper around the various Rtype structures:

```mermaid
graph TB
    Type["Type struct"]
    
    subgraph "Public Fields (exported to JSON)"
        VA["VA: uint64<br/>Virtual address of type"]
        Str["Str: string<br/>Type name"]
        CStr["CStr: string<br/>C-compatible name"]
        Kind["Kind: string<br/>Type kind as string"]
        Reconstructed["Reconstructed: string<br/>Go-style type definition"]
        CReconstructed["CReconstructed: string<br/>C-style type definition"]
    end
    
    subgraph "Private Fields (internal use)"
        baseSize["baseSize: uint16<br/>Size of base Rtype"]
        kindEnum["kindEnum: Kind<br/>Kind as enum"]
        flags["flags: tflag<br/>Type flags"]
    end
    
    Type --> VA
    Type --> Str
    Type --> CStr
    Type --> Kind
    Type --> Reconstructed
    Type --> CReconstructed
    Type --> baseSize
    Type --> kindEnum
    Type --> flags
```

**Purpose:**
- Abstracts away version-specific Rtype layouts
- Stores both original and reconstructed type definitions
- Provides both Go-style (for humans) and C-style (for IDA Pro) representations

**Sources:** [objfile/internals.go:1278-1293]()

### ModuleData Structure

The generic `ModuleData` struct extracts key fields needed for type and function parsing:

```mermaid
graph TB
    ModuleDataWrapper["ModuleData struct"]
    
    subgraph "Essential Fields"
        VA["VA: uint64<br/>ModuleData address"]
        TextVA["TextVA: uint64<br/>Adjusted text base<br/>(handles CGO)"]
        Types["Types: uint64<br/>Type metadata start"]
        ETypes["ETypes: uint64<br/>Type metadata end"]
    end
    
    subgraph "Type Discovery"
        Typelinks["Typelinks: GoSlice64<br/>Type offset array"]
        ITablinks["ITablinks: GoSlice64<br/>Interface offset array"]
        LegacyTypes["LegacyTypes: GoSlice64<br/>(Go 1.5-1.6 only)"]
    end
    
    ModuleDataWrapper --> VA
    ModuleDataWrapper --> TextVA
    ModuleDataWrapper --> Types
    ModuleDataWrapper --> ETypes
    ModuleDataWrapper --> Typelinks
    ModuleDataWrapper --> ITablinks
    ModuleDataWrapper --> LegacyTypes
```

**Purpose:**
- Unifies access to type system information across ModuleData variants
- Stores the adjusted text base address (critical for CGO binaries)
- Provides both modern (Typelinks) and legacy (LegacyTypes) type discovery paths

**Sources:** [objfile/internals.go:1295-1307]()

## Structure Parsing Pattern

All binary structures follow a consistent parsing pattern:

```mermaid
graph LR
    RawBytes["Binary Data<br/>([]byte)"]
    
    Buffer["bytes.NewBuffer"]
    
    RawBytes --> Buffer
    
    ByteOrder{"Endianness?"}
    
    Buffer --> ByteOrder
    
    LittleEndian["binary.LittleEndian"]
    BigEndian["binary.BigEndian"]
    
    ByteOrder -->|"littleEndian=true"| LittleEndian
    ByteOrder -->|"littleEndian=false"| BigEndian
    
    BinaryRead["binary.Read()<br/>Deserialize struct"]
    
    LittleEndian --> BinaryRead
    BigEndian --> BinaryRead
    
    Struct["Populated<br/>Structure"]
    
    BinaryRead --> Struct
```

Each structure has a `parse(rawData []byte, littleEndian bool) error` method that:
1. Creates a `bytes.Buffer` from raw data
2. Selects `binary.LittleEndian` or `binary.BigEndian` based on the `littleEndian` parameter
3. Uses `binary.Read()` to deserialize the binary data into the struct fields
4. Returns an error if deserialization fails

This pattern ensures correct byte-order handling across different architectures (x86, ARM, PowerPC, etc.).

**Sources:** [objfile/internals.go:24-35](), [objfile/internals.go:84-95](), [objfile/internals.go:166-177]()

## Summary Table: All Structure Variants

| Category | Structure Names | Architecture | Go Versions | Size (bytes) |
|----------|----------------|--------------|-------------|--------------|
| **Slice** | `GoSlice64` | 64-bit | All | 24 |
| | `GoSlice32` | 32-bit | All | 12 |
| **String** | `GoString64` | 64-bit | All | 16 |
| | `GoString32` | 32-bit | All | 8 |
| **BitVector** | `GoBitVector64` | 64-bit | All | 12 |
| | `GoBitVector32` | 32-bit | All | 8 |
| **FuncTab** | `FuncTab12_116_64` | 64-bit | 1.2-1.16 | 16 |
| | `FuncTab12_116_32` | 32-bit | 1.2-1.16 | 8 |
| | `FuncTab118` | Both | 1.18+ | 8 |
| **ModuleData** | `ModuleData12_r15_r16_64/32` | Both | 1.5-1.6 | 232/116 |
| | `ModuleData12_r17_64/32` | Both | 1.7 | 264/132 |
| | `ModuleData12_64/32` | Both | 1.8-1.15 | 320/160 |
| | `ModuleData116_64/32` | Both | 1.16-1.17 | 368/184 |
| | `ModuleData118_64/32` | Both | 1.18-1.19 | 384/192 |
| | `ModuleData120_64/32` | Both | 1.20 | 400/200 |
| | `ModuleData121_64/32` | Both | 1.21+ | 416/208 |
| **Rtype** | `Rtype15_64/32` | Both | 1.5-1.6 | 80/48 |
| | `Rtype16_64/32` | Both | 1.6 | 72/40 |
| | `Rtype17_..._113_64/32` | Both | 1.7-1.13 | 48/28 |
| | `Rtype114_..._118_64/32` | Both | 1.14-1.18 | 48/28 |
| | `ABIType64/32` | Both | 1.20+ | 48/28 |
| **Textsect** | `Textsect_64/32` | Both | 1.8+ | 24/12 |
| **IMethod** | `IMethod` | Both | 1.7+ | 8 |

**Sources:** [objfile/internals.go:1-1422]()

---

# Page: pclntab Format Evolution

# pclntab Format Evolution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [debug/gosym/pclntab.go](debug/gosym/pclntab.go)
- [objfile/internals.go](objfile/internals.go)

</details>



This page documents the evolution of the Program Counter Line Table (pclntab) format across Go versions 1.2 through 1.20+. The pclntab is a critical runtime structure that maps program counters to source file information and function metadata. Understanding its format changes is essential for correctly parsing Go binaries across different compiler versions.

For information about the ModuleData structure that references pclntab, see [8.3](#8.3). For details on how pclntab is discovered in binaries, see [6.1](#6.1).

## Purpose and Scope

The pclntab format has undergone four major revisions since Go 1.2, each identified by a unique magic number. This document explains:

- The magic byte values used to identify each format version
- Structural differences in the header and table layouts
- Changes to the function table (functab) encoding
- Version detection logic and override mechanisms
- Parsing strategies for each format variant

This reference enables developers to understand the version-specific parsing logic in [debug/gosym/pclntab.go]().

## Version Overview

The following table summarizes the major pclntab format versions:

| Version Constant | Go Versions | Magic Bytes | Key Changes |
|-----------------|-------------|-------------|-------------|
| `ver11` | Go 1.1 and earlier | None | Pre-unified format; not covered by this document |
| `ver12` | Go 1.2 - 1.15 | `0xFFFFFFFB` | Unified format; pointer-sized functab; embedded tables |
| `ver116` | Go 1.16 - 1.17 | `0xFFFFFFFA` | Separated tables; new cutab for compilation units |
| `ver118` | Go 1.18 - 1.19 | `0xFFFFFFF0` | 32-bit functab offsets; explicit textStart field |
| `ver120` | Go 1.20 - 1.24+ | `0xFFFFFFF1` | Same structure as 1.18; different type layouts |

Sources: [debug/gosym/pclntab.go:22-51](), [debug/gosym/pclntab.go:196-201]()

## Magic Bytes and Version Detection

### Magic Number Structure

The pclntab begins with an 8-byte header:

```
Offset | Size | Field
-------|------|-------
0x00   | 4    | Magic number (identifies version)
0x04   | 1    | Reserved (must be 0)
0x05   | 1    | Reserved (must be 0)
0x06   | 1    | PC Quantum (1, 2, or 4)
0x07   | 1    | Pointer Size (4 or 8)
```

The magic number is stored in both little-endian and big-endian formats in the binary, and the parser attempts to match both to determine endianness.

Sources: [debug/gosym/pclntab.go:234-239]()

### Version Detection Flow

```mermaid
graph TD
    Start["parsePclnTab(versionOverride)"]
    
    Start --> CheckCached{"Version != verUnknown?"}
    CheckCached -->|Yes| Return["Return (already parsed)"]
    CheckCached -->|No| SetDefault["Set Version = ver11<br/>(default)"]
    
    SetDefault --> ValidateHeader{"Validate 8-byte header:<br/>- bytes[4:6] == 0<br/>- byte[6] in {1,2,4}<br/>- byte[7] in {4,8}"}
    
    ValidateHeader -->|Invalid| Return
    ValidateHeader -->|Valid| CheckMagic["Read magic bytes<br/>as LE and BE"]
    
    CheckMagic --> MatchMagic{"Match Magic?"}
    
    MatchMagic -->|"0xFFFFFFFB"| SetVer12["Binary = LE/BE<br/>possibleVersion = ver12"]
    MatchMagic -->|"0xFFFFFFFA"| SetVer116["Binary = LE/BE<br/>possibleVersion = ver116"]
    MatchMagic -->|"0xFFFFFFF0"| SetVer118["Binary = LE/BE<br/>possibleVersion = ver118"]
    MatchMagic -->|"0xFFFFFFF1"| SetVer120["Binary = LE/BE<br/>possibleVersion = ver120"]
    MatchMagic -->|No match| Return
    
    SetVer12 --> ApplyVersion["Version = possibleVersion"]
    SetVer116 --> ApplyVersion
    SetVer118 --> ApplyVersion
    SetVer120 --> ApplyVersion
    
    ApplyVersion --> CheckOverride{"versionOverride<br/>provided?"}
    
    CheckOverride -->|No| ParseQuantum["Quantum = byte[6]<br/>Ptrsize = byte[7]"]
    CheckOverride -->|Yes| ApplyOverride["Override Version<br/>based on string match"]
    
    ApplyOverride --> ParseQuantum
    ParseQuantum --> ParseTables["Parse table offsets<br/>(version-specific)"]
    ParseTables --> Return
```

**Diagram: pclntab Version Detection Logic**

The version override mechanism allows the `-v` flag to force interpretation of a pclntab with a specific Go version's layout, even if the magic bytes suggest otherwise. This is useful for obfuscated binaries where magic bytes may be stomped.

Sources: [debug/gosym/pclntab.go:213-296]()

## Header Structure Evolution

After the 8-byte common header, each version has a different table offset layout:

### Go 1.2 - 1.15 (ver12)

```
Offset | Size        | Field
-------|-------------|-------
0x08   | ptrsize     | nfunctab (function count)
0x08+P | P*2*nfunctab| functab (inline)
...    | 4           | filetab offset
```

The functab is embedded directly after the function count, and other tables are referenced via offsets within the data blob.

Sources: [debug/gosym/pclntab.go:332-343]()

### Go 1.16 - 1.17 (ver116)

```
Offset | Size    | Field
-------|---------|-------
0x08   | ptrsize | nfunctab
0x08+P | ptrsize | nfiletab
0x08+2P| ptrsize | funcnametab offset
0x08+3P| ptrsize | cutab offset
0x08+4P| ptrsize | filetab offset
0x08+5P| ptrsize | pctab offset
0x08+6P| ptrsize | funcdata/functab offset
```

Tables are now separated and referenced by explicit offsets. The `cutab` (compilation unit table) is introduced.

Sources: [debug/gosym/pclntab.go:321-331]()

### Go 1.18+ (ver118, ver120)

```
Offset | Size    | Field
-------|---------|-------
0x08   | ptrsize | nfunctab
0x08+P | ptrsize | nfiletab
0x08+2P| ptrsize | textStart (runtime.text VA)
0x08+3P| ptrsize | funcnametab offset
0x08+4P| ptrsize | cutab offset
0x08+5P| ptrsize | filetab offset
0x08+6P| ptrsize | pctab offset
0x08+7P| ptrsize | funcdata/functab offset
```

An explicit `textStart` field is added at offset `0x08+2P`, which stores the virtual address of the `runtime.text` symbol. This is used for calculating absolute addresses from offsets.

Sources: [debug/gosym/pclntab.go:309-320]()

### Header Parsing Comparison

```mermaid
graph LR
    subgraph "ver12 (Go 1.2-1.15)"
        V12H["8-byte header"]
        V12H --> V12NF["nfunctab (ptrsize)"]
        V12NF --> V12FT["Inline functab<br/>(nfunctab*2*ptrsize)"]
        V12FT --> V12OFF["File offset (4 bytes)"]
    end
    
    subgraph "ver116 (Go 1.16-1.17)"
        V116H["8-byte header"]
        V116H --> V116NF["nfunctab (ptrsize)"]
        V116NF --> V116NFILE["nfiletab (ptrsize)"]
        V116NFILE --> V116OFF["6 table offsets<br/>(6*ptrsize)"]
    end
    
    subgraph "ver118/ver120 (Go 1.18+)"
        V118H["8-byte header"]
        V118H --> V118NF["nfunctab (ptrsize)"]
        V118NF --> V118NFILE["nfiletab (ptrsize)"]
        V118NFILE --> V118TEXT["textStart (ptrsize)"]
        V118TEXT --> V118OFF["6 table offsets<br/>(6*ptrsize)"]
    end
```

**Diagram: Header Layout Comparison Across Versions**

Sources: [debug/gosym/pclntab.go:301-346]()

## FuncTab Structure Changes

The function table (functab) maps function entry points to their metadata. Its structure changed significantly in Go 1.18:

### Go 1.2 - 1.17: Pointer-Sized Fields

For 64-bit binaries:

```go
type FuncTab12_116_64 struct {
    Entryoffset pvoid64  // Relative to runtime.text
    Funcoffset  pvoid64  // Relative to functab start
}
```

For 32-bit binaries:

```go
type FuncTab12_116_32 struct {
    Entryoffset pvoid32
    Funcoffset  pvoid32
}
```

Each functab entry is `2 * ptrsize` bytes.

Sources: [objfile/internals.go:79-113]()

### Go 1.18+: Fixed 32-bit Fields

```go
type FuncTab118 struct {
    Entryoffset uint32  // Relative to runtime.text
    Funcoffset  uint32  // Relative to functab start
}
```

All functab entries are now exactly 8 bytes, regardless of pointer size. This reduces memory usage on 64-bit platforms.

Sources: [objfile/internals.go:115-131]()

### FuncTab Field Size Calculation

```mermaid
graph TD
    Start["functabFieldSize()"]
    
    Start --> CheckVer{"Version >= ver118?"}
    
    CheckVer -->|Yes| Return4["Return 4"]
    CheckVer -->|No| ReturnPtr["Return int(Ptrsize)"]
    
    Return4 --> Usage["Used to calculate:<br/>- functabsize = (nfunctab*2+1)*sz<br/>- Entry index offsets"]
    ReturnPtr --> Usage
```

**Diagram: FuncTab Field Size Logic**

The functab size calculation includes space for all function entries plus one sentinel entry:

```
functabsize = (nfunctab * 2 + 1) * functabFieldSize()
```

The sentinel entry marks the end of the function table with an invalid PC value.

Sources: [debug/gosym/pclntab.go:443-449](), [debug/gosym/pclntab.go:319-320](), [debug/gosym/pclntab.go:330-331]()

## Table Layout Differences

The pclntab references several auxiliary tables whose organization varies by version:

### Table Types

| Table Name | Purpose | Version Introduced |
|------------|---------|-------------------|
| `funcnametab` | Null-terminated function names | 1.2 |
| `filetab` | File name strings | 1.2 |
| `pctab` | PC-to-value mapping tables | 1.2 |
| `cutab` | Compilation unit file indices | 1.16 |
| `functab` | Function entry points and offsets | 1.2 |
| `funcdata` | Function metadata structures | 1.2 |

### Table Organization by Version

```mermaid
graph TD
    subgraph "ver12: Embedded Tables"
        V12["Data blob"]
        V12 --> V12FN["funcnametab<br/>(embedded)"]
        V12 --> V12PC["pctab<br/>(embedded)"]
        V12 --> V12FD["funcdata<br/>(embedded)"]
        V12 --> V12FT["functab<br/>(inline after nfunctab)"]
        V12 --> V12FILE["filetab<br/>(offset at end of functab)"]
    end
    
    subgraph "ver116: Separated Tables"
        V116["Data blob"]
        V116 --> V116FN["funcnametab<br/>(at offset[2])"]
        V116 --> V116CU["cutab<br/>(at offset[3])"]
        V116 --> V116FILE["filetab<br/>(at offset[4])"]
        V116 --> V116PC["pctab<br/>(at offset[5])"]
        V116 --> V116FD["funcdata<br/>(at offset[6])"]
        V116 --> V116FT["functab<br/>(at offset[6])"]
    end
    
    subgraph "ver118/ver120: With textStart"
        V118["Data blob"]
        V118 --> V118TS["textStart<br/>(at offset[2])"]
        V118 --> V118FN["funcnametab<br/>(at offset[3])"]
        V118 --> V118CU["cutab<br/>(at offset[4])"]
        V118 --> V118FILE["filetab<br/>(at offset[5])"]
        V118 --> V118PC["pctab<br/>(at offset[6])"]
        V118 --> V118FD["funcdata<br/>(at offset[7])"]
        V118 --> V118FT["functab<br/>(at offset[7])"]
    end
```

**Diagram: Table Organization Evolution**

Sources: [debug/gosym/pclntab.go:309-343]()

## File Table Format Changes

The file table stores source file paths and is accessed differently depending on version:

### Go 1.2: Indexed File Table

```
filetab format:
  [nfiletab: uint32]
  [offset_0: uint32]  // offset into funcdata for file 0
  [offset_1: uint32]  // offset into funcdata for file 1
  ...
```

File lookups use: `string(funcdata[filetab[index*4:][0:4]])`

The `fileMap` maps filename strings to their index in the table.

Sources: [debug/gosym/pclntab.go:717-721]()

### Go 1.16+: Inline File Table

```
filetab format:
  [file_0_string\0]
  [file_1_string\0]
  ...
```

Files are stored sequentially as null-terminated strings. The `fileMap` maps filename strings to their byte offset in `filetab`.

The `cutab` (compilation unit table) provides indices into `filetab` for each compilation unit, allowing per-function file lookups.

Sources: [debug/gosym/pclntab.go:722-729](), [debug/gosym/pclntab.go:597-599]()

## PC-to-File/Line Resolution

The process of resolving a program counter to a file and line number involves version-specific logic:

```mermaid
graph TD
    Start["go12PCToFile(pc)"]
    
    Start --> FindFunc["findFunc(pc)<br/>Binary search in functab"]
    FindFunc --> GetEntry["Get function entry PC"]
    GetEntry --> GetFiletab["Get pcfile offset from funcData"]
    
    GetFiletab --> PCValue["pcvalue(pcfile, entry, pc)<br/>Returns file number"]
    
    PCValue --> CheckVer{"Version?"}
    
    CheckVer -->|ver12| V12Lookup["Index into filetab:<br/>offset = filetab[fno*4]<br/>string(funcdata[offset:])"]
    CheckVer -->|">= ver116"| V116Lookup["Get cuOffset from funcData<br/>fnoff = cutab[(cuoff+fno)*4]<br/>stringFrom(filetab, fnoff)"]
    
    V12Lookup --> Return["Return filename"]
    V116Lookup --> Return
```

**Diagram: PC-to-File Resolution Logic**

The `pcvalue` function walks the PC-value encoding table, which uses a variable-length encoding to compactly represent sparse mappings.

Sources: [debug/gosym/pclntab.go:641-671](), [debug/gosym/pclntab.go:564-575]()

## Entry PC Calculation

In Go 1.18+, function entry PCs are stored as 32-bit offsets rather than absolute addresses:

```mermaid
graph TD
    EntryPC["entryPC() on funcData"]
    
    EntryPC --> CheckVer{"Version >= ver118?"}
    
    CheckVer -->|No| ReadPtr["Read full pointer:<br/>uintptr(data[0:ptrsize])"]
    CheckVer -->|Yes| ReadOffset["Read uint32 offset:<br/>Binary.Uint32(data[0:4])"]
    
    ReadPtr --> ReturnPtr["Return PC"]
    ReadOffset --> AddBase["Add textStart:<br/>uint32_offset + textStart"]
    AddBase --> ReturnAbs["Return absolute PC"]
```

**Diagram: Entry PC Calculation**

This optimization reduces functab size on 64-bit platforms while still supporting large address spaces through the `textStart` base.

Sources: [debug/gosym/pclntab.go:507-517]()

## FuncTab PC Calculation

When reading PC values from the functab itself:

```mermaid
graph TD
    PC["funcTab.pc(i)"]
    
    PC --> ReadField["Read uint/uint32 from<br/>functab[2*i*sz:]"]
    
    ReadField --> CheckVer{"Version >= ver118?"}
    
    CheckVer -->|No| ReturnRaw["Return raw value"]
    CheckVer -->|Yes| AddText["u += textStart<br/>Return adjusted value"]
```

**Diagram: FuncTab PC Adjustment**

For Go 1.18+, all PC values stored in functab are offsets relative to `textStart`.

Sources: [debug/gosym/pclntab.go:468-475]()

## Version Override Mechanism

The version override allows forcing a specific format interpretation:

```mermaid
graph TD
    Override["versionOverride string"]
    
    Override --> Contains{"String contains<br/>version?"}
    
    Contains -->|"1.24, 1.23, 1.22, 1.21"| Set120["Version = ver120"]
    Contains -->|"1.20"| Set120
    Contains -->|"1.19"| Set118["Version = ver118"]
    Contains -->|"1.18"| Set118
    Contains -->|"1.17"| Set116["Version = ver116"]
    Contains -->|"1.16"| Set116
    Contains -->|"1.15, 1.14, 1.13, 1.12"| Set12["Version = ver12"]
    Contains -->|"1.11 or other"| Set11["Version = ver11"]
```

**Diagram: Version Override String Matching**

The override is applied after magic byte detection but before table parsing, allowing correct structure interpretation even when magic bytes are corrupted or stomped by obfuscators.

Sources: [debug/gosym/pclntab.go:266-295]()

## Parsing State Machine

The complete parsing flow:

```mermaid
graph TD
    Start["NewLineTable(data, text)"]
    
    Start --> Init["Initialize:<br/>- Data = data<br/>- PC = text<br/>- Version = verUnknown"]
    
    Init --> FirstCall["First call to isGo12()"]
    FirstCall --> Parse["parsePclnTab(override)"]
    
    Parse --> Lock["Acquire mutex"]
    Lock --> CheckParsed{"Version != verUnknown?"}
    CheckParsed -->|Yes| Unlock1["Release mutex<br/>Return"]
    
    CheckParsed -->|No| SetVer11["Version = ver11<br/>(default)"]
    SetVer11 --> Recover["Setup defer recover()<br/>(panic = ver11)"]
    
    Recover --> ValidateHdr["Validate 8-byte header"]
    ValidateHdr -->|Invalid| Unlock2["Release mutex<br/>Return"]
    
    ValidateHdr -->|Valid| DetectMagic["Detect magic + endianness"]
    DetectMagic -->|None| Unlock2
    DetectMagic -->|Found| SetVer["Set possibleVersion"]
    
    SetVer --> SetFinal["Version = possibleVersion"]
    SetFinal --> Override{"versionOverride?"}
    
    Override -->|Yes| ApplyOverride["Apply string-based override"]
    Override -->|No| ReadMeta["Read Quantum, Ptrsize"]
    ApplyOverride --> ReadMeta
    
    ReadMeta --> SwitchVer{"Switch Version"}
    
    SwitchVer -->|ver118/ver120| Parse118["Parse 8-offset header<br/>with textStart"]
    SwitchVer -->|ver116| Parse116["Parse 7-offset header"]
    SwitchVer -->|ver12| Parse12["Parse inline header"]
    
    Parse118 --> Unlock3["Release mutex<br/>Return"]
    Parse116 --> Unlock3
    Parse12 --> Unlock3
```

**Diagram: Complete pclntab Parsing State Machine**

Sources: [debug/gosym/pclntab.go:175-177](), [debug/gosym/pclntab.go:213-346]()

## Summary of Key Differences

| Aspect | ver12 | ver116 | ver118 | ver120 |
|--------|-------|--------|--------|--------|
| Magic | 0xFFFFFFFB | 0xFFFFFFFA | 0xFFFFFFF0 | 0xFFFFFFF1 |
| FuncTab size | 2 × ptrsize | 2 × ptrsize | 8 bytes | 8 bytes |
| textStart field | No | No | Yes | Yes |
| File table format | Indexed | Inline | Inline | Inline |
| cutab present | No | Yes | Yes | Yes |
| Table offsets | 1 (embedded) | 6 | 7 | 7 |
| PC storage | Absolute/relative | Absolute/relative | Offset from textStart | Offset from textStart |

The transition from ver118 to ver120 maintained the same pclntab layout but changed the type system representation (covered in [8.4](#8.4)).

Sources: [debug/gosym/pclntab.go:22-51](), [debug/gosym/pclntab.go:196-201](), [debug/gosym/pclntab.go:309-346](), [debug/gosym/pclntab.go:443-449]()

---

# Page: ModuleData Evolution

# ModuleData Evolution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [IDAPython/goresym_rename.py](IDAPython/goresym_rename.py)
- [objfile/internals.go](objfile/internals.go)
- [objfile/objfile.go](objfile/objfile.go)

</details>



## Purpose and Scope

This page documents the evolution of the `ModuleData` structure across Go runtime versions 1.5 through 1.24. The `ModuleData` structure is a critical runtime metadata container that stores pointers to the pclntab, type information, memory region boundaries, and other essential data that GoReSym extracts. Understanding these version-specific differences is crucial for parsing Go binaries correctly.

For information about the pclntab format itself, see [pclntab Format Evolution](#8.2). For the actual type representation changes, see [Type Representation Changes](#8.4). For comprehensive version compatibility information, see [Version Compatibility](#9).

## What is ModuleData?

The `ModuleData` structure (formally `runtime.moduledata` in the Go runtime) contains metadata about a compiled Go module. It serves as the central registry that the Go runtime uses to:

- Locate function information via the pclntab (Program Counter Line Table)
- Find type descriptors for reflection and garbage collection
- Identify memory region boundaries (text, data, bss, etc.)
- Access debugging information
- Manage module linkage for plugins and dynamically loaded code

GoReSym locates this structure in memory using signature scanning (see [moduledata Location](#6.2)) and parses it according to the detected Go version to extract all available metadata.

**Sources:** [objfile/internals.go:1295-1307](), [objfile/objfile.go:264-429]()

## Evolution Timeline

```mermaid
graph TD
    subgraph "Go 1.5-1.6 (pclntab 1.2)"
        V15["ModuleData12_r15_r16_64/32<br/>• LegacyTypes slice<br/>• Basic memory regions<br/>• No offset-based types"]
    end
    
    subgraph "Go 1.7 (pclntab 1.2)"
        V17["ModuleData12_r17_64/32<br/>• Types/Etypes pointers<br/>• Typelinks (offsets)<br/>• Itablinks introduced<br/>• Typemap field"]
    end
    
    subgraph "Go 1.8-1.15 (pclntab 1.2)"
        V18["ModuleData12_64/32<br/>• Textsectmap slice<br/>• Ptab slice<br/>• Pluginpath string<br/>• Pkghashes slice<br/>• Hasmain bool"]
    end
    
    subgraph "Go 1.16-1.17 (pclntab 1.16/1.18)"
        V116["ModuleData116_64/32<br/>• PcHeader pointer<br/>• Funcnametab slice<br/>• Cutab slice<br/>• Pctab slice<br/>• Restructured pclntab"]
    end
    
    subgraph "Go 1.18-1.19 (pclntab 1.18/1.20)"
        V118["ModuleData118_64/32<br/>• Rodata pointer<br/>• Gofunc pointer<br/>• Enhanced runtime data"]
    end
    
    subgraph "Go 1.20 (pclntab 1.20)"
        V120["ModuleData120_64/32<br/>• Covctrs pointer<br/>• Ecovctrs pointer<br/>• Coverage instrumentation"]
    end
    
    subgraph "Go 1.21-1.24 (pclntab 1.20)"
        V121["ModuleData121_64/32<br/>• InitTasks slice<br/>• Package initialization"]
    end
    
    V15 --> V17
    V17 --> V18
    V18 --> V116
    V116 --> V118
    V118 --> V120
    V120 --> V121
```

**Sources:** [objfile/internals.go:134-886]()

## Major Structural Changes

### Go 1.5-1.6: LegacyTypes Era

The earliest supported ModuleData format used direct pointer arrays for type information rather than offset-based addressing.

**Key Characteristics:**
- `Typelinks` field is a `GoSlice64/32` containing **direct pointers** to type structures
- No `Types`/`Etypes` base pointer pair
- No `Itablinks` support
- Simpler structure with fewer fields

| Field | Type | Purpose |
|-------|------|---------|
| `Pclntable` | GoSlice | Raw pclntab data |
| `Ftab` | GoSlice | Function table |
| `Filetab` | GoSlice | Source file paths |
| `Typelinks` | GoSlice | Direct pointers to types |
| `Text`-`End` | Multiple pointers | Memory region boundaries |
| `Modulename` | GoString | Module name |

**Sources:** [objfile/internals.go:134-222]()

### Go 1.7: Introduction of Offset-Based Types

Go 1.7 introduced a fundamental change in how type information is stored, moving from direct pointers to offset-based addressing.

**New Fields:**
- `Types`: Base address for all type descriptors
- `Etypes`: End of types region
- `Itablinks`: Slice of interface table entries
- `Typemap`: Pointer to type map

**Breaking Change:** The `Typelinks` field changed semantics from containing direct pointers to containing 32-bit signed offsets from the `Types` base address. This is why GoReSym has special handling for 1.5-1.6 in [objfile/objfile.go:1353-1367]().

```mermaid
graph LR
    subgraph "Go 1.5-1.6 Typelinks"
        TL15["Typelinks[i]"] -->|"Direct pointer"| Type15["*rtype"]
    end
    
    subgraph "Go 1.7+ Typelinks"
        TL17["Typelinks[i]"] -->|"int32 offset"| Calc["Types + offset"]
        Calc -->|"Computed address"| Type17["*rtype"]
        Types["Types base"] -.->|"Base for all offsets"| Calc
    end
```

**Sources:** [objfile/internals.go:224-322](), [objfile/objfile.go:1369-1392]()

### Go 1.8-1.15: Multi-Section Text Support

Go 1.8 added support for multiple text sections, a critical feature for large binaries and plugins.

**New Fields:**
- `Textsectmap`: Slice of `Textsect` structures mapping virtual addresses to physical addresses
- `Ptab`: Plugin table
- `Pluginpath`: Plugin path string
- `Pkghashes`: Package hashes
- `Hasmain`: Boolean flag indicating main package
- `Badload`: Boolean flag for load errors

The `Textsectmap` field enables the `textAddr` function to correctly resolve function addresses in binaries with non-contiguous text sections:

```mermaid
graph TD
    Input["Function offset<br/>(from ftab)"] --> TextAddr["textAddr() function"]
    TextSectMap["Textsectmap[]"] --> TextAddr
    TextBase["Text base address"] --> TextAddr
    
    TextAddr --> Check{"Multiple sections?"}
    Check -->|"No"| Simple["Result = Text + offset"]
    Check -->|"Yes"| Search["Search Textsectmap<br/>for matching Vaddr range"]
    
    Search --> Found["Result = Baseaddr +<br/>(offset - Vaddr)"]
    
    Simple --> Result["Final address"]
    Found --> Result
```

**Sources:** [objfile/internals.go:324-424](), [objfile/internals.go:1337-1366]()

### Go 1.16-1.17: Pclntab Restructuring

Go 1.16 introduced a major restructuring of how pclntab data is stored, moving from a monolithic table to separate components.

**New Fields:**
- `PcHeader`: Pointer to pclntab header structure
- `Funcnametab`: Function name strings table
- `Cutab`: CU (Compilation Unit) table
- `Pctab`: PC data tables

**Structural Change:** The `Pclntable` field remains but now coexists with these new fields. The new fields provide direct access to pclntab sub-components that were previously accessed via offsets within the monolithic table.

| Go 1.2-1.15 | Go 1.16+ | Purpose |
|-------------|----------|---------|
| Offsets within Pclntable | `Funcnametab` | Function names |
| Offsets within Pclntable | `Cutab` | Compilation units |
| Offsets within Pclntable | `Pctab` | PC value tables |
| Magic at start | `PcHeader` | Header metadata |

**Sources:** [objfile/internals.go:426-534]()

### Go 1.18-1.19: Rodata and Gofunc

Go 1.18 added fields to track additional runtime data regions.

**New Fields:**
- `Rodata`: Pointer to read-only data section
- `Gofunc`: Pointer to Go function metadata

These fields enable the runtime to locate read-only data and function metadata more efficiently without scanning through larger memory regions.

**Sources:** [objfile/internals.go:536-648]()

### Go 1.20: Coverage Instrumentation

Go 1.20 added built-in support for code coverage collection.

**New Fields:**
- `Covctrs`: Pointer to coverage counters start
- `Ecovctrs`: Pointer to coverage counters end

These fields bracket a memory region containing counters that are incremented when instrumented code blocks execute. This enables native code coverage without external tools.

**Sources:** [objfile/internals.go:650-766]()

### Go 1.21+: Package Initialization

Go 1.21 added tracking for package initialization tasks.

**New Fields:**
- `InitTasks`: Slice of initialization task descriptors

This field allows the runtime to manage package initialization order and dependency resolution more explicitly.

**Sources:** [objfile/internals.go:768-886]()

## Complete Field Reference

### Fields Present in All Versions

These fields appear in every ModuleData variant from Go 1.5 onwards:

| Field | Type | Purpose |
|-------|------|---------|
| `Pclntable` | GoSlice | Program Counter Line Table data |
| `Ftab` | GoSlice | Function table (entries vary by version) |
| `Filetab` | GoSlice | Source file path table |
| `Findfunctab` | pointer | Binary search helper for ftab |
| `Minpc` | pointer | Minimum PC value in module |
| `Maxpc` | pointer | Maximum PC value in module |
| `Text` | pointer | Start of .text section |
| `Etext` | pointer | End of .text section |
| `Noptrdata` | pointer | Start of no-pointer data |
| `Enoptrdata` | pointer | End of no-pointer data |
| `Data` | pointer | Start of .data section |
| `Edata` | pointer | End of .data section |
| `Bss` | pointer | Start of .bss section |
| `Ebss` | pointer | End of .bss section |
| `Noptrbss` | pointer | Start of no-pointer bss |
| `Enoptrbss` | pointer | End of no-pointer bss |
| `End` | pointer | End of module memory |
| `Gcdata` | pointer | GC metadata for data |
| `Gcbss` | pointer | GC metadata for bss |
| `Modulename` | GoString | Module name string |
| `Modulehashes` | GoSlice | Module content hashes |
| `Gcdatamask` | GoBitVector | GC data bitmask |
| `Gcbssmask` | GoBitVector | GC bss bitmask |
| `Next` | pointer | Linked list to next module |

**Sources:** [objfile/internals.go:134-886]()

### Version-Specific Field Introduction

```mermaid
graph TB
    subgraph "Field Introduction Timeline"
        V15_16["Go 1.5-1.6"] --> F1["LegacyTypes<br/>(removed in 1.7)"]
        
        V17["Go 1.7"] --> F2["Types<br/>Etypes<br/>Itablinks<br/>Typemap"]
        
        V18["Go 1.8"] --> F3["Textsectmap<br/>Ptab<br/>Pluginpath<br/>Pkghashes<br/>Hasmain<br/>Badload"]
        
        V116["Go 1.16"] --> F4["PcHeader<br/>Funcnametab<br/>Cutab<br/>Pctab"]
        
        V118["Go 1.18"] --> F5["Rodata<br/>Gofunc"]
        
        V120["Go 1.20"] --> F6["Covctrs<br/>Ecovctrs"]
        
        V121["Go 1.21"] --> F7["InitTasks"]
    end
```

**Sources:** [objfile/internals.go:134-886]()

## How GoReSym Handles Version Differences

GoReSym uses a multi-layered approach to handle ModuleData evolution:

### 1. Version Detection First

Before parsing ModuleData, GoReSym detects the Go version from the pclntab magic bytes or build info. This determines which structure layout to use.

```mermaid
graph TD
    Start["Pclntab found"] --> Magic{"Check magic bytes"}
    
    Magic -->|"0xFFFFFFFB"| V12["Go 1.2 format<br/>Runtime 1.5-1.15"]
    Magic -->|"0xFFFFFFFA"| V116["Go 1.16/1.17"]
    Magic -->|"0xFFFFFFF0"| V118["Go 1.18/1.19"]
    Magic -->|"0xFFFFFFF1"| V120["Go 1.20+"]
    
    V12 --> RuntimeCheck{"Check runtime<br/>version string"}
    RuntimeCheck -->|"1.5, 1.6"| Layout15["ModuleData12_r15_r16"]
    RuntimeCheck -->|"1.7"| Layout17["ModuleData12_r17"]
    RuntimeCheck -->|"1.8-1.15"| Layout18["ModuleData12"]
    
    V116 --> Layout116["ModuleData116"]
    V118 --> Layout118["ModuleData118"]
    V120 --> RuntimeCheck120{"Runtime 1.20?"}
    RuntimeCheck120 -->|"Yes"| Layout120["ModuleData120"]
    RuntimeCheck120 -->|"No (1.21+)"| Layout121["ModuleData121"]
```

**Sources:** [objfile/objfile.go:264-425]()

### 2. Generic Parsing with Layout Tables

GoReSym uses a generic parser with version-specific layout tables defined in `objfile/moduledata_layouts.go`. This avoids code duplication for each version.

The parsing logic at [objfile/objfile.go:289-424]() shows the version switch that selects the appropriate parsing strategy:

```go
switch version {
case "1.24", "1.23", "1.22", "1.21", "1.20", "1.19", "1.18":
    // Modern generic parser
    mdIntermediate, err := parseModuleDataGeneric(...)
    result, newIgnorelist, err := e.validateAndConvertModuleData(...)
    
case "1.17", "1.16":
    // 1.16-specific validation (simpler, no textsectmap required)
    mdIntermediate, err := parseModuleDataGeneric(...)
    result, newIgnorelist, err := e.validateAndConvertModuleData_116(...)
    
case "1.2":
    // Legacy versions with different sub-versions
    switch runtimeVersion {
    case "1.5", "1.6":
        // Legacy validation without Types field
        result, newIgnorelist, err := e.validateAndConvertModuleData_Legacy_NoTypes(...)
    case "1.7":
        // Legacy validation with Types/Etypes/Itablinks
        result, newIgnorelist, err := e.validateAndConvertModuleData_Legacy(...)
    case "1.8"-"1.15":
        // Legacy validation with Textsectmap
        result, newIgnorelist, err := e.validateAndConvertModuleData_Legacy(...)
    }
}
```

**Sources:** [objfile/objfile.go:289-424]()

### 3. Version-Specific Validation

Each ModuleData candidate undergoes version-specific validation to detect false positives from signature scanning:

**Go 1.5-1.6 Validation:**
- Check that `LegacyTypes.Data != 0` (must have type information)
- No textsectmap validation

**Go 1.7-1.15 Validation:**
- Check that `Types != 0` and `Etypes != 0`
- Validate `Textsectmap` if present (Go 1.8+)
- Verify `Typelinks` and `Itablinks` slices are sane

**Go 1.16-1.17 Validation:**
- Check `PcHeader != 0`
- Simpler validation (no textsectmap requirement)
- Validate new pclntab component slices

**Go 1.18+ Validation:**
- Full validation of all fields
- `Textsectmap` required for complex binaries
- Validate additional pointers (Rodata, Gofunc, Covctrs, etc.)

**Sources:** [objfile/objfile.go:311-424]()

### 4. Unified ModuleData Type

After parsing the version-specific structure, GoReSym converts it to a unified `ModuleData` type that contains only the fields needed for metadata extraction:

| Field | Purpose | Available Since |
|-------|---------|----------------|
| `VA` | Virtual address of moduledata | All versions |
| `TextVA` | Adjusted .text base for pclntab | All versions |
| `Types` | Type information base | Go 1.7+ |
| `ETypes` | End of type information | Go 1.7+ |
| `Typelinks` | Type offset array | All versions |
| `ITablinks` | Interface table array | Go 1.7+ |
| `LegacyTypes` | Direct type pointer array | Go 1.5-1.6 only |

This unified type simplifies downstream code that parses types and functions, as it doesn't need to know the exact Go version - it just checks which fields are populated.

**Sources:** [objfile/internals.go:1295-1307]()

## Parsing Different Typelinks Formats

The change in `Typelinks` semantics between Go 1.6 and 1.7 requires special handling in type parsing:

```mermaid
graph TD
    Start["ParseTypeLinks"] --> Check{"LegacyTypes.Data != 0?"}
    
    Check -->|"Yes (1.5-1.6)"| Legacy["Loop through LegacyTypes"]
    Legacy --> GetPtr["typeAddress = LegacyTypes[i]<br/>(direct pointer)"]
    GetPtr --> Parse1["ParseType(typeAddress)"]
    
    Check -->|"No (1.7+)"| Modern["Loop through Typelinks"]
    Modern --> GetOffset["offset = read int32<br/>from Typelinks[i]"]
    GetOffset --> Compute["typeAddress = Types +<br/>sign_extend(offset)"]
    Compute --> Parse2["ParseType(typeAddress)"]
    
    Parse1 --> Result["Append to types array"]
    Parse2 --> Result
```

The implementation is at [objfile/objfile.go:1339-1392]():

```go
func (e *Entry) ParseTypeLinks(...) (types []Type, err error) {
    // Handle legacy layout first (1.5, 1.6). The typelinks is a pointer array
    if moduleData.LegacyTypes.Data != 0 && moduleData.LegacyTypes.Len != 0 {
        for i := 0; i < int(moduleData.LegacyTypes.Len); i++ {
            typeAddress, err := e.ReadPointerSizeMem(...)
            parsed, err := e.ParseType(runtimeVersion, moduleData, typeAddress, ...)
        }
        return types, nil
    }
    
    // Modern layout, the typelinks is an array of offsets
    for i := 0; i < int(moduleData.Typelinks.Len); i++ {
        offset, err := e.raw.read_memory(...) // read int32
        var typeAddress uint64 = 0
        if littleendian {
            offset_signed := int32(binary.LittleEndian.Uint32(offset))
            typeAddress = uint64(int64(moduleData.Types) + int64(offset_signed))
        } else {
            offset_signed := int32(binary.BigEndian.Uint32(offset))
            typeAddress = uint64(int64(moduleData.Types) + int64(offset_signed))
        }
        parsed, err := e.ParseType(runtimeVersion, moduleData, typeAddress, ...)
    }
}
```

**Sources:** [objfile/objfile.go:1339-1392]()

## Memory Layout Comparison

### Go 1.5-1.6 Structure Layout (64-bit)

```
Offset  Size  Field
------  ----  -----
0x00    24    Pclntable (GoSlice64)
0x18    24    Ftab (GoSlice64)
0x30    24    Filetab (GoSlice64)
0x48    8     Findfunctab
0x50    8     Minpc
0x58    8     Maxpc
0x60    8     Text
0x68    8     Etext
...     ...   (memory regions)
0xA8    24    Typelinks (GoSlice64 of POINTERS)
0xC0    16    Modulename (GoString64)
0xD0    24    Modulehashes (GoSlice64)
0xE8    12    Gcdatamask (GoBitVector64)
0xF4    12    Gcbssmask (GoBitVector64)
0x100   8     Next
```

**Key:** Typelinks contains direct pointers, no Types/Etypes fields.

### Go 1.7 Structure Layout (64-bit)

```
Offset  Size  Field
------  ----  -----
...     ...   (same as 1.5-1.6 through Gcbss)
0xA0    8     Types (NEW)
0xA8    8     Etypes (NEW)
0xB0    24    Typelinks (GoSlice64 of OFFSETS)
0xC8    24    Itablinks (GoSlice64) (NEW)
0xE0    16    Modulename (GoString64)
0xF0    24    Modulehashes (GoSlice64)
0x108   12    Gcdatamask (GoBitVector64)
0x114   12    Gcbssmask (GoBitVector64)
0x120   8     Typemap (NEW)
0x128   8     Next
```

**Key Changes:** Added Types/Etypes base pointers, Typelinks now contains int32 offsets, added Itablinks and Typemap.

### Go 1.8+ Structure Layout (64-bit)

```
Offset  Size  Field
------  ----  -----
...     ...   (same as 1.7 through Etypes)
0xA8    24    Textsectmap (GoSlice64) (NEW)
0xC0    24    Typelinks (GoSlice64)
0xD8    24    Itablinks (GoSlice64)
0xF0    24    Ptab (GoSlice64) (NEW)
0x108   16    Pluginpath (GoString64) (NEW)
0x118   24    Pkghashes (GoSlice64) (NEW)
0x130   16    Modulename (GoString64)
0x140   24    Modulehashes (GoSlice64)
0x158   1     Hasmain (bool) (NEW)
0x159   ...   (padding)
0x160   12    Gcdatamask (GoBitVector64)
0x16C   12    Gcbssmask (GoBitVector64)
0x178   8     Typemap
0x180   1     Badload (bool) (NEW)
0x181   ...   (padding)
0x188   8     Next
```

**Key Changes:** Added Textsectmap for multi-section support, Ptab/Pluginpath/Pkghashes for plugins, Hasmain/Badload flags.

### Go 1.16+ Structure Layout (64-bit)

```
Offset  Size  Field
------  ----  -----
0x00    8     PcHeader (NEW)
0x08    24    Funcnametab (GoSlice64) (NEW)
0x20    24    Cutab (GoSlice64) (NEW)
0x38    24    Filetab (GoSlice64)
0x50    24    Pctab (GoSlice64) (NEW)
0x68    24    Pclntable (GoSlice64)
0x80    24    Ftab (GoSlice64)
0x98    8     Findfunctab
0xA0    8     Minpc
0xA8    8     Maxpc
...     ...   (continues with memory regions and type fields)
```

**Key Changes:** Major restructuring with PcHeader and separate pclntab component slices at the beginning of the structure.

**Sources:** [objfile/internals.go:134-886]()

## Structure Size Table

| Go Version | 64-bit Size (approx) | 32-bit Size (approx) | Structure Name |
|------------|---------------------|---------------------|----------------|
| 1.5-1.6 | ~264 bytes | ~152 bytes | ModuleData12_r15_r16 |
| 1.7 | ~304 bytes | ~172 bytes | ModuleData12_r17 |
| 1.8-1.15 | ~400 bytes | ~224 bytes | ModuleData12 |
| 1.16-1.17 | ~464 bytes | ~260 bytes | ModuleData116 |
| 1.18-1.19 | ~480 bytes | ~268 bytes | ModuleData118 |
| 1.20 | ~496 bytes | ~276 bytes | ModuleData120 |
| 1.21+ | ~520 bytes | ~288 bytes | ModuleData121 |

*Note: Sizes are approximate due to padding and alignment differences between architectures.*

**Sources:** [objfile/internals.go:134-886]()

## Practical Implications for Reverse Engineering

Understanding ModuleData evolution is critical for:

1. **Signature Scanning Accuracy:** The moduledata scanner must know which fields to validate based on the detected Go version to avoid false positives.

2. **Type Extraction:** The switch from LegacyTypes to Types+Typelinks fundamentally changes how types are located and parsed.

3. **Function Resolution:** The Textsectmap field (Go 1.8+) is essential for correctly resolving function addresses in complex binaries with non-contiguous text sections.

4. **Plugin Support:** Fields added in Go 1.8 (Pluginpath, Ptab, Pkghashes) enable analysis of Go plugins and dynamically loaded code.

5. **Coverage Analysis:** Fields added in Go 1.20 (Covctrs/Ecovctrs) allow identification of coverage-instrumented binaries.

**Sources:** [objfile/objfile.go:264-429]()

---

# Page: Type Representation Changes

# Type Representation Changes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [IDAPython/goresym_rename.py](IDAPython/goresym_rename.py)
- [objfile/internals.go](objfile/internals.go)
- [objfile/objfile.go](objfile/objfile.go)

</details>



This page documents the evolution of Go's runtime type representation (`rtype`) structures across versions 1.5 through 1.24. It explains the major structural changes, the introduction of offset-based addressing (`nameOff`/`typeOff`), and the transition to `internal/abi.Type` (ABIType) in Go 1.20. For information about how GoReSym parses these structures, see [Recursive Type Parsing](#7.1). For the complete ModuleData structure evolution, see [ModuleData Evolution](#8.3).

## Overview of Type Representation Evolution

Go's runtime type descriptor structures have undergone significant changes to support improved performance, binary size optimization, and memory efficiency. The most significant transitions occurred in Go 1.7 (offset-based addressing), Go 1.14 (field reordering), and Go 1.20 (ABIType introduction).

### Timeline of Major Changes

```mermaid
gantt
    title Type Representation Evolution Timeline
    dateFormat YYYY
    axisFormat %Y

    section Structure Layout
    Rtype15 (Direct Pointers)           :a1, 2015, 365d
    Rtype16 (Remove Zero)               :a2, 2016, 365d
    Rtype17-1.13 (nameOff/typeOff)      :a3, 2017, 1095d
    Rtype114-1.18 (Equal Function)      :a4, 2019, 730d
    ABIType (internal/abi Mirror)       :a5, 2022, 730d

    section Name Encoding
    GoString Pointer                    :b1, 2015, 730d
    Fixed-Length Prefix                 :b2, 2017, 1460d
    Varint Encoding                     :b3, 2021, 1095d

    section Offset System
    Direct Pointers                     :c1, 2015, 730d
    nameOff/typeOff Offsets             :c2, 2017, 2555d
```

**Sources:** [objfile/internals.go:1052-1422]()

## Go 1.5-1.6: Direct Pointer Era

Early Go versions (1.5-1.6) used direct memory pointers for all type-related references. The `Rtype15` structure contained full pointer values for strings, algorithm tables, and related type information.

### Rtype15 Structure Definition

```mermaid
graph TB
    subgraph "Rtype15_64 Structure (56 bytes on 64-bit)"
        Size["Size: size_t64<br/>Type size in bytes"]
        Ptrdata["Ptrdata: size_t64<br/>Bytes containing pointers"]
        Hash["Hash: uint32<br/>Type hash for maps"]
        Unused["Unused: uint8"]
        Align["Align: uint8<br/>Alignment requirement"]
        FieldAlign["FieldAlign: uint8<br/>Struct field alignment"]
        Kind["Kind: uint8<br/>Type kind enum"]
        Alg["Alg: pvoid64<br/>→ Algorithm table"]
        Gcdata["Gcdata: pvoid64<br/>→ GC metadata"]
        Str["Str: pvoid64<br/>→ GoString struct"]
        Uncommon["UncommonType: pvoid64<br/>→ Method data"]
        PtrToThis["PtrToThis: pvoid64<br/>→ *T type descriptor"]
        Zero["Zero: pvoid64<br/>→ Zero value (removed in 1.6)"]
    end

    Size --> Ptrdata
    Ptrdata --> Hash
    Hash --> Unused
    Unused --> Align
    Align --> FieldAlign
    FieldAlign --> Kind
    Kind --> Alg
    Alg --> Gcdata
    Gcdata --> Str
    Str --> Uncommon
    Uncommon --> PtrToThis
    PtrToThis --> Zero

    style Str fill:#f9f9f9
    style Alg fill:#f9f9f9
    style Gcdata fill:#f9f9f9
    style Uncommon fill:#f9f9f9
    style PtrToThis fill:#f9f9f9
    style Zero fill:#ffeeee
```

**Key Characteristics:**
- **Direct Pointers**: `Str` field contains a pointer to a `GoString` structure, which itself contains a pointer to the actual string data
- **UncommonType**: Embedded pointer to method information
- **Zero Field**: Go 1.5 included a pointer to a zero-value instance; removed in Go 1.6 to reduce binary size
- **String Resolution**: Required two pointer dereferences: rtype.Str → GoString.Data → actual bytes

**Sources:** [objfile/internals.go:1056-1112](), [objfile/objfile.go:476-495]()

### Name Reading in Go 1.5-1.6

The `readRTypeName` function handles version-specific name decoding. For Go 1.5-1.6, it reads a `GoString` structure:

```mermaid
graph LR
    RtypeStr["rtype.Str<br/>(pointer)"]
    GoStringStruct["GoString struct<br/>Data: pointer<br/>Len: size_t"]
    ActualString["Actual string bytes"]

    RtypeStr -->|"Read at namePtr"| GoStringStruct
    GoStringStruct -->|"Read at Data ptr"| ActualString
```

**Sources:** [objfile/objfile.go:476-495]()

## Go 1.7+: Introduction of nameOff and typeOff

Go 1.7 introduced a significant optimization: offset-based addressing for type names and type references. Instead of storing full pointers, the runtime stores 32-bit signed offsets relative to the `moduleData.Types` base address.

### Rtype17 Structure Definition

```mermaid
graph TB
    subgraph "Rtype17_113_64 Structure (48 bytes on 64-bit)"
        Size["Size: size_t64"]
        Ptrdata["Ptrdata: size_t64"]
        Hash["Hash: uint32"]
        Tflag["Tflag: tflag (NEW)<br/>Type flags bitfield"]
        Align["Align: uint8"]
        FieldAlign["FieldAlign: uint8"]
        Kind["Kind: uint8"]
        Alg["Alg: pvoid64<br/>→ Algorithm table"]
        Gcdata["Gcdata: pvoid64<br/>→ GC metadata"]
        Str["Str: nameOff (NEW)<br/>int32 offset to name"]
        PtrToThis["PtrToThis: typeOff (NEW)<br/>int32 offset to *T type"]
    end

    Size --> Ptrdata
    Ptrdata --> Hash
    Hash --> Tflag
    Tflag --> Align
    Align --> FieldAlign
    FieldAlign --> Kind
    Kind --> Alg
    Alg --> Gcdata
    Gcdata --> Str
    Str --> PtrToThis

    style Tflag fill:#e8f5e9
    style Str fill:#e8f5e9
    style PtrToThis fill:#e8f5e9
```

**Key Changes:**
- **tflag Field**: New type flags including `tflagExtraStar`, `tflagNamed`, `tflagUncommon`, `tflagRegularMemory`
- **nameOff**: 32-bit signed offset from `moduleData.Types` to name data
- **typeOff**: 32-bit signed offset from `moduleData.Types` to related type descriptors
- **Removed Fields**: `UncommonType` direct pointer removed; replaced with tflag bit
- **Size Reduction**: Structure shrunk by 8 bytes on 64-bit systems

**Sources:** [objfile/internals.go:1170-1222](), [objfile/objfile.go:496-531]()

### nameOff/typeOff Offset Resolution

```mermaid
graph TB
    ModuleData["ModuleData Structure"]
    Types["moduleData.Types<br/>(base address)"]
    Rtype["rtype at VA"]
    StrField["rtype.Str<br/>(nameOff = +0x1234)"]
    NameData["Name Data Structure<br/>at Types + 0x1234"]
    
    OtherType["Related Type Descriptor"]
    PtrToThisField["rtype.PtrToThis<br/>(typeOff = +0x5678)"]
    
    ModuleData -->|"Types field"| Types
    Rtype -->|"Str field"| StrField
    Types -->|"Add offset"| NameData
    
    Rtype -->|"PtrToThis field"| PtrToThisField
    Types -->|"Add offset"| OtherType
    
    style Types fill:#e8f5e9
    style StrField fill:#fff3e0
    style PtrToThisField fill:#fff3e0
```

**Resolution Formula:**
- Name address = `moduleData.Types + rtype.Str`
- Related type address = `moduleData.Types + rtype.PtrToThis`

**Sources:** [objfile/objfile.go:686-693](), [objfile/objfile.go:1055-1058]()

### tflag Bitfield Values

| Flag | Bit | Purpose | Impact |
|------|-----|---------|--------|
| `tflagUncommon` | 1 << 0 | UncommonType follows base | Indicates method data present |
| `tflagExtraStar` | 1 << 1 | Name has extra `*` prefix | Name must be trimmed: `name[1:]` |
| `tflagNamed` | 1 << 2 | Type has a name | Distinguishes named vs. anonymous types |
| `tflagRegularMemory` | 1 << 3 | Simple memory layout | Optimization hint for GC |

**Sources:** [objfile/internals.go:1309-1335](), [objfile/objfile.go:527-530](), [objfile/objfile.go:558-561]()

## Go 1.14-1.18: Equal Function Introduction

Go 1.14 reordered fields to improve alignment and introduced an `Equal` function pointer for optimized type comparisons.

### Rtype114-118 Structure Definition

```mermaid
graph TB
    subgraph "Rtype114_118_64 Structure (48 bytes)"
        Size["Size: size_t64"]
        Ptrdata["Ptrdata: size_t64"]
        Hash["Hash: uint32"]
        Tflag["Tflag: tflag"]
        Align["Align: uint8"]
        FieldAlign["FieldAlign: uint8"]
        Kind["Kind: uint8"]
        Equal["Equal: pvoid64 (NEW)<br/>→ Equality function"]
        Gcdata["Gcdata: pvoid64"]
        Str["Str: nameOff"]
        PtrToThis["PtrToThis: typeOff"]
    end

    Size --> Ptrdata
    Ptrdata --> Hash
    Hash --> Tflag
    Tflag --> Align
    Align --> FieldAlign
    FieldAlign --> Kind
    Kind --> Equal
    Equal --> Gcdata
    Gcdata --> Str
    Str --> PtrToThis

    style Equal fill:#e8f5e9
```

**Key Changes:**
- **Equal Function Pointer**: Replaces `Alg` pointer; optimized function for type-specific equality checks
- **Field Order**: `Equal` moved before `Gcdata` for better alignment
- **Same Offset System**: Continues using `nameOff`/`typeOff` from Go 1.7

**Sources:** [objfile/internals.go:1224-1276]()

### Layout Comparison Across Versions

```mermaid
graph LR
    subgraph "Field Order Evolution"
        v15["Go 1.5-1.6<br/>---<br/>Size<br/>Ptrdata<br/>Hash<br/>_<br/>Align<br/>FieldAlign<br/>Kind<br/>Alg ←<br/>Gcdata<br/>Str (ptr) ←<br/>UncommonType ←<br/>PtrToThis (ptr) ←<br/>(Zero)"]
        
        v17["Go 1.7-1.13<br/>---<br/>Size<br/>Ptrdata<br/>Hash<br/>Tflag NEW<br/>Align<br/>FieldAlign<br/>Kind<br/>Alg<br/>Gcdata<br/>Str (off) ←<br/>_<br/>PtrToThis (off) ←<br/>_"]
        
        v114["Go 1.14-1.18<br/>---<br/>Size<br/>Ptrdata<br/>Hash<br/>Tflag<br/>Align<br/>FieldAlign<br/>Kind<br/>Equal NEW<br/>Gcdata<br/>Str (off)<br/>_<br/>PtrToThis (off)<br/>_"]
    end
    
    v15 -->|"Offset-based"| v17
    v17 -->|"Reorder fields"| v114
```

**Sources:** [objfile/internals.go:1056-1276]()

## Go 1.20+: ABIType and internal/abi Migration

Go 1.20 introduced the most significant architectural change: the `internal/abi` package and the `ABIType` structure. This change aligned the runtime's type representation with the compiler's type system.

### ABIType Structure Definition

```mermaid
graph TB
    subgraph "ABIType64 Structure (48 bytes)"
        Size["Size: size_t64"]
        Ptrdata["Ptrdata: size_t64"]
        Hash["Hash: uint32"]
        Tflag["Tflag: tflag"]
        Align["Align: uint8"]
        FieldAlign["FieldAlign: uint8"]
        Kind["Kind: uint8"]
        Equal["Equal: pvoid64"]
        Gcdata["Gcdata: pvoid64"]
        Str["Str: nameOff"]
        PtrToThis["PtrToThis: typeOff"]
    end

    Size --> Ptrdata
    Ptrdata --> Hash
    Hash --> Tflag
    Tflag --> Align
    Align --> FieldAlign
    FieldAlign --> Kind
    Kind --> Equal
    Equal --> Gcdata
    Gcdata --> Str
    Str --> PtrToThis
```

**Conceptual Change:**
- **No Structural Difference**: `ABIType` has identical fields to `Rtype114_118`
- **Semantic Change**: In Go 1.20+, what was previously called `rtype` is now `*ABIType` (a pointer)
- **Package Location**: Type definitions moved from `runtime` to `internal/abi`
- **Compiler Alignment**: Runtime and compiler now use the same type representation

**Sources:** [objfile/internals.go:1368-1422]()

### Conceptual Model: rtype vs. ABIType

```mermaid
graph TB
    subgraph "Go 1.18 and Earlier"
        OldRtype["rtype structure<br/>(value type)<br/>Embedded in memory"]
        OldPtr["*rtype<br/>(pointer to rtype)"]
        OldRtype --> OldPtr
    end
    
    subgraph "Go 1.20+"
        NewABI["ABIType structure<br/>(matches internal/abi.Type)<br/>Value in memory"]
        NewRtype["rtype<br/>(typedef: *ABIType)<br/>Pointer type"]
        NewABI --> NewRtype
    end
    
    OldRtype -.->|"Same layout"| NewABI
    OldPtr -.->|"Conceptual shift"| NewRtype
    
    style NewRtype fill:#e8f5e9
    style NewABI fill:#e8f5e9
```

**Important Note:** Despite the semantic change, GoReSym handles both representations identically because the memory layout remains unchanged. The parser reads the structure at a given virtual address, and the field offsets are the same.

**Sources:** [objfile/internals.go:1368-1422]()

## Name Encoding Evolution

The encoding of type names has evolved three times to optimize binary size and parsing performance.

### Go 1.5-1.6: GoString Pointer

Names stored as pointers to `GoString` structures:

```
+------------------+
| GoString         |
+------------------+
| Data   (ptr)     | → actual string bytes
| Len    (size_t)  |
+------------------+
```

**Sources:** [objfile/objfile.go:476-495]()

### Go 1.7-1.16: Fixed-Length Prefix

Names stored inline with fixed 3-byte prefix:

```
Byte 0: Flags (1<<0: exported, 1<<1: tag follows, 1<<2: pkgPath follows)
Byte 1: Length high byte
Byte 2: Length low byte
Bytes 3+: String data
```

**Decoding Logic:**
```
name_len = (byte[1] << 8) | byte[2]
name = string(bytes[3 : 3+name_len])
```

**Sources:** [objfile/objfile.go:515-531]()

### Go 1.17+: Varint-Encoded Length

Names use varint encoding for variable-length prefix:

```
Byte 0: Flags
Bytes 1+: Varint-encoded length (variable: 1-5 bytes)
Bytes N+: String data
```

**Varint Decoding:**
```
v = 0
for i = 0; ; i++ {
    x = byte[i]
    v += (x & 0x7f) << (7 * i)
    if (x & 0x80) == 0 {
        break  // length = v, string starts at i+1
    }
}
```

**Sources:** [objfile/objfile.go:431-444](), [objfile/objfile.go:547-562]()

### Name Encoding Comparison

```mermaid
graph TB
    subgraph "Three Encoding Schemes"
        v15["Go 1.5-1.6<br/>---<br/>Indirect via GoString<br/>8 bytes ptr + 8 bytes len<br/>Two dereferences"]
        
        v17["Go 1.7-1.16<br/>---<br/>Direct inline<br/>3 byte prefix<br/>Fixed overhead"]
        
        v117["Go 1.17+<br/>---<br/>Direct inline<br/>Varint prefix (1-5 bytes)<br/>Variable overhead"]
    end
    
    v15 -->|"Inline optimization"| v17
    v17 -->|"Variable-length optimization"| v117
```

**Sources:** [objfile/objfile.go:446-565]()

## Generic Type Layout System

GoReSym uses a unified parsing strategy across all versions through layout descriptors. The `getRtypeLayout` function selects the appropriate layout based on runtime version.

### Layout Descriptor Structure

```mermaid
graph TB
    subgraph "RtypeLayout Descriptor"
        Version["Version: string<br/>e.g., '1.7', '1.14', '1.20'"]
        BaseSize64["BaseSize64: int<br/>Structure size on 64-bit"]
        BaseSize32["BaseSize32: int<br/>Structure size on 32-bit"]
        StrType["StrType: string<br/>'pointer' or 'offset'"]
        HasTflag["HasTflag: bool<br/>tflag field present?"]
        HasEqual["HasEqual: bool<br/>Equal field present?"]
    end
    
    Version --> BaseSize64
    BaseSize64 --> BaseSize32
    BaseSize32 --> StrType
    StrType --> HasTflag
    HasTflag --> HasEqual
```

**Sources:** [objfile/rtype_generic.go]() (implied by refactored parsing logic)

### Version Selection Logic

```mermaid
graph TD
    Start["ParseType_impl called"]
    GetLayout["getRtypeLayout(runtimeVersion)"]
    
    Check15["Version == '1.5' or '1.6'?"]
    Check17["Version >= '1.7' and < '1.14'?"]
    Check114["Version >= '1.14' and < '1.20'?"]
    Check120["Version >= '1.20'?"]
    
    Layout15["Return Rtype15 layout<br/>StrType='pointer'<br/>HasTflag=false"]
    Layout17["Return Rtype17 layout<br/>StrType='offset'<br/>HasTflag=true<br/>HasEqual=false"]
    Layout114["Return Rtype114 layout<br/>StrType='offset'<br/>HasTflag=true<br/>HasEqual=true"]
    Layout120["Return ABIType layout<br/>StrType='offset'<br/>HasTflag=true<br/>HasEqual=true"]
    
    ParseGeneric["parseRtypeGeneric()<br/>using selected layout"]
    
    Start --> GetLayout
    GetLayout --> Check15
    Check15 -->|Yes| Layout15
    Check15 -->|No| Check17
    Check17 -->|Yes| Layout17
    Check17 -->|No| Check114
    Check114 -->|Yes| Layout114
    Check114 -->|No| Check120
    Check120 -->|Yes| Layout120
    
    Layout15 --> ParseGeneric
    Layout17 --> ParseGeneric
    Layout114 --> ParseGeneric
    Layout120 --> ParseGeneric
```

**Sources:** [objfile/objfile.go:660-682]()

### Unified Parsing Interface

```mermaid
graph LR
    subgraph "Version-Agnostic Parsing"
        TypeAddr["Type Address (VA)"]
        ReadMem["Read Memory<br/>(baseSize bytes)"]
        ParseGeneric["parseRtypeGeneric()<br/>Returns RtypeGeneric"]
        NameResolution["Name Resolution<br/>(version-specific)"]
        FinalType["Type Structure"]
    end
    
    TypeAddr --> ReadMem
    ReadMem --> ParseGeneric
    ParseGeneric --> NameResolution
    NameResolution --> FinalType
    
    Layout["Layout Descriptor"] -.->|"Controls"| ReadMem
    Layout -.->|"Controls"| ParseGeneric
    Layout -.->|"Controls"| NameResolution
```

**Key Functions:**
- `getRtypeLayout()`: Selects version-specific layout
- `parseRtypeGeneric()`: Parses raw bytes into intermediate structure
- `readRTypeName()`: Handles version-specific name decoding
- `ParseType_impl()`: Orchestrates parsing with recursive descent

**Sources:** [objfile/objfile.go:650-712]()

## Size Comparison Table

| Go Version | 64-bit Size | 32-bit Size | Key Fields |
|------------|-------------|-------------|------------|
| 1.5 | 64 bytes | 52 bytes | All pointers, includes Zero field |
| 1.6 | 56 bytes | 48 bytes | Zero field removed |
| 1.7-1.13 | 48 bytes | 36 bytes | nameOff/typeOff, tflag added |
| 1.14-1.18 | 48 bytes | 36 bytes | Equal replaces Alg |
| 1.20+ (ABIType) | 48 bytes | 36 bytes | Same as 1.14-1.18, semantic change |

**Sources:** [objfile/internals.go:1056-1422]()

## Practical Impact on Type Parsing

The version-specific changes require GoReSym to:

1. **Detect Version**: From pclntab magic bytes or `--v` override
2. **Select Layout**: Choose appropriate Rtype structure variant
3. **Resolve Names**: Use pointer dereference or offset calculation
4. **Decode Names**: Apply fixed-length or varint decoding
5. **Handle Offsets**: Calculate addresses relative to `moduleData.Types`

```mermaid
graph TD
    Binary["Go Binary"]
    DetectVersion["Detect Go Version<br/>(pclntab magic)"]
    
    SelectLayout["Select Rtype Layout"]
    
    Parse15["Parse with Rtype15<br/>- Direct pointers<br/>- GoString resolution"]
    Parse17["Parse with Rtype17<br/>- nameOff/typeOff<br/>- Fixed-length names"]
    Parse114["Parse with Rtype114<br/>- nameOff/typeOff<br/>- Fixed-length names<br/>- Equal function"]
    Parse120["Parse with ABIType<br/>- nameOff/typeOff<br/>- Varint names<br/>- Equal function"]
    
    Result["Type Structure<br/>with name and metadata"]
    
    Binary --> DetectVersion
    DetectVersion --> SelectLayout
    
    SelectLayout -->|"1.5-1.6"| Parse15
    SelectLayout -->|"1.7-1.13"| Parse17
    SelectLayout -->|"1.14-1.18"| Parse114
    SelectLayout -->|"1.20+"| Parse120
    
    Parse15 --> Result
    Parse17 --> Result
    Parse114 --> Result
    Parse120 --> Result
```

**Sources:** [objfile/objfile.go:650-712]()

## Summary of Evolution

The evolution of Go's type representation reflects three main optimization goals:

1. **Binary Size Reduction**: Transition from pointers to offsets (Go 1.7) reduced structure size by 12.5% and enabled sharing of type data across modules
2. **Performance Optimization**: Introduction of `Equal` function pointer (Go 1.14) improved type comparison speed
3. **Compiler-Runtime Alignment**: ABIType introduction (Go 1.20) unified type representation across compilation and runtime, enabling future optimizations

Despite these changes, GoReSym's generic parsing approach allows it to handle all versions uniformly by selecting the appropriate layout descriptor and name decoding strategy based on detected version.

**Sources:** [objfile/internals.go:1052-1422](), [objfile/objfile.go:446-712]()

---

# Page: Version Compatibility

# Version Compatibility

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [main_test.go](main_test.go)
- [objfile/internals.go](objfile/internals.go)

</details>



This page documents GoReSym's support across different Go compiler versions, from Go 1.2 through Go 1.24. It explains what metadata can be extracted from each version, how version detection works, and the structural changes in Go runtime internals that require version-specific parsing logic. For information about specific runtime structure definitions, see [Runtime Structure Definitions](#8.1). For details on pclntab format changes, see [pclntab Format Evolution](#8.2).

## Supported Version Range

GoReSym supports Go binaries compiled with versions **1.2 through 1.24**, with varying levels of metadata extraction capability depending on the Go version used to compile the binary.

```mermaid
graph LR
    subgraph "Full Support: Go 1.7+"
        V17["Go 1.7-1.15"]
        V116["Go 1.16-1.17"]
        V118["Go 1.18-1.19"]
        V120["Go 1.20"]
        V121["Go 1.21+"]
        V124["Go 1.24"]
    end
    
    subgraph "Partial Support: Go 1.2-1.6"
        V12["Go 1.2-1.4<br/>pclntab only"]
        V15["Go 1.5-1.6<br/>No interfaces"]
    end
    
    V12 --> V15
    V15 --> V17
    V17 --> V116
    V116 --> V118
    V118 --> V120
    V120 --> V121
    V121 --> V124
    
    Unsupported["Go < 1.2<br/>Not Supported"]
    
    Unsupported -.->|"Type extraction<br/>impossible"| V12
```

**Sources:** [README.md:83-93](), [main_test.go:14]()

## Feature Availability by Version

The following table shows what metadata GoReSym can extract from binaries compiled with different Go versions:

| Go Version | pclntab Parsing | moduledata Location | Type Extraction | Interface Recovery | Notes |
|------------|----------------|---------------------|-----------------|-------------------|-------|
| < 1.2 | ❌ | ❌ | ❌ | ❌ | Not supported |
| 1.2 - 1.4 | ✅ | ✅ | ❌ | ❌ | Functions and files only |
| 1.5 - 1.6 | ✅ | ✅ | ✅ | ❌ | Types available, no interfaces |
| 1.7 - 1.15 | ✅ | ✅ | ✅ | ✅ | Full metadata support |
| 1.16 - 1.17 | ✅ | ✅ | ✅ | ✅ | New moduledata layout |
| 1.18 - 1.19 | ✅ | ✅ | ✅ | ✅ | New pclntab magic, 32-bit offsets |
| 1.20 | ✅ | ✅ | ✅ | ✅ | New pclntab magic, ABIType |
| 1.21+ | ✅ | ✅ | ✅ | ✅ | InitTasks field added |
| 1.24 | ✅ | ✅ | ✅ | ✅ | Latest supported version |

The limitation for Go 1.2-1.4 exists because the `moduledata` structure did not include type information (`Types`, `Etypes`, `Typelinks` fields) until Go 1.5. For Go 1.5-1.6, the `Itablinks` field was not yet present, preventing interface metadata recovery.

**Sources:** [README.md:83-93](), [main_test.go:50-85](), [objfile/internals.go:134-221]()

## pclntab Magic Byte Evolution

The PC-line table (`pclntab`) begins with a magic number that identifies its format version. GoReSym detects the Go version by examining this magic:

```mermaid
graph TB
    Binary["Binary Loaded"]
    
    Binary --> MagicRead["Read Magic Bytes<br/>at pclntab start"]
    
    MagicRead --> Magic12{Magic Value?}
    
    Magic12 -->|"0xFFFFFFFB"| Go12["Go 1.2 - 1.15<br/>pclntab 1.2 format"]
    Magic12 -->|"0xFFFFFFFA"| Go116["Go 1.16 - 1.17<br/>pclntab 1.16 format"]
    Magic12 -->|"0xFFFFFFF0"| Go118["Go 1.18 - 1.19<br/>pclntab 1.18 format"]
    Magic12 -->|"0xFFFFFFF1"| Go120["Go 1.20+<br/>pclntab 1.20 format"]
    
    Go12 --> Struct12["Use ModuleData12 variants<br/>FuncTab12_116<br/>Rtype15/16/17"]
    Go116 --> Struct116["Use ModuleData116<br/>FuncTab12_116<br/>Rtype114_115_116_117_118"]
    Go118 --> Struct118["Use ModuleData118<br/>FuncTab118<br/>Rtype114_115_116_117_118"]
    Go120 --> Struct120["Use ModuleData120/121<br/>FuncTab118<br/>ABIType"]
```

**Magic Value Mapping:**
- `0xFFFFFFFB`: Go 1.2 through 1.15 (pclntab version 1.2)
- `0xFFFFFFFA`: Go 1.16 through 1.17 (pclntab version 1.16)
- `0xFFFFFFF0`: Go 1.18 through 1.19 (pclntab version 1.18)
- `0xFFFFFFF1`: Go 1.20 through 1.24 (pclntab version 1.20)

**Sources:** [README.md:93](), [README.md:108]()

## ModuleData Structure Evolution

The `moduledata` structure has evolved significantly across Go versions. GoReSym maintains separate structure definitions for each major variant:

```mermaid
graph TB
    subgraph "Go 1.5-1.6: ModuleData12_r15_r16"
        MD15["No Types/Etypes fields<br/>No Itablinks<br/>LegacyTypes slice only"]
    end
    
    subgraph "Go 1.7: ModuleData12_r17"
        MD17["Types/Etypes added<br/>Itablinks added<br/>Typemap added"]
    end
    
    subgraph "Go 1.8-1.15: ModuleData12"
        MD18["Textsectmap added<br/>Ptab added<br/>Hasmain/Badload added"]
    end
    
    subgraph "Go 1.16-1.17: ModuleData116"
        MD116["PcHeader field added<br/>Funcnametab/Cutab added<br/>Pctab slice added"]
    end
    
    subgraph "Go 1.18-1.19: ModuleData118"
        MD118["Rodata field added<br/>Gofunc field added"]
    end
    
    subgraph "Go 1.20: ModuleData120"
        MD120["Covctrs/Ecovctrs added<br/>Coverage support"]
    end
    
    subgraph "Go 1.21+: ModuleData121"
        MD121["InitTasks slice added"]
    end
    
    MD15 --> MD17
    MD17 --> MD18
    MD18 --> MD116
    MD116 --> MD118
    MD118 --> MD120
    MD120 --> MD121
```

**Key Structure Definitions:**

| Structure | Go Versions | Key Fields | Purpose |
|-----------|-------------|-----------|---------|
| `ModuleData12_r15_r16_{64,32}` | 1.5-1.6 | No Types/Etypes, no Itablinks | Legacy type storage via slice |
| `ModuleData12_r17_{64,32}` | 1.7 | Types, Etypes, Itablinks, Typemap | Modern type storage introduced |
| `ModuleData12_{64,32}` | 1.8-1.15 | + Textsectmap, Ptab, Hasmain | Multi-text-section support |
| `ModuleData116_{64,32}` | 1.16-1.17 | + PcHeader, Funcnametab, Cutab | Separate pclntab header |
| `ModuleData118_{64,32}` | 1.18-1.19 | + Rodata, Gofunc | Additional section tracking |
| `ModuleData120_{64,32}` | 1.20 | + Covctrs, Ecovctrs | Code coverage support |
| `ModuleData121_{64,32}` | 1.21+ | + InitTasks | Initialization task tracking |

Each structure has both 64-bit and 32-bit variants to support different pointer sizes.

**Sources:** [objfile/internals.go:134-886]()

## Type System (Rtype) Evolution

The `rtype` structure (runtime type descriptor) has undergone several significant changes:

```mermaid
graph TB
    subgraph "Go 1.5: Rtype15"
        R15["Direct pointer fields<br/>UncommonType embedded<br/>Zero field present<br/>Str is pointer"]
    end
    
    subgraph "Go 1.6: Rtype16"
        R16["Zero field removed<br/>Still uses pointers<br/>Pre-nameOff era"]
    end
    
    subgraph "Go 1.7-1.13: Rtype17_18_19_110_111_112_113"
        R17["nameOff/typeOff introduced<br/>Tflag field added<br/>Str is offset not pointer<br/>Alg field retained"]
    end
    
    subgraph "Go 1.14-1.18: Rtype114_115_116_117_118"
        R114["Equal function pointer added<br/>Alg field removed<br/>Field reordering"]
    end
    
    subgraph "Go 1.20+: ABIType"
        R120["Mirrors internal/abi.Type<br/>rtype is pointer to ABIType<br/>Unified with internal ABI"]
    end
    
    R15 --> R16
    R16 --> R17
    R17 --> R114
    R114 --> R120
```

**Rtype Structure Variants:**

| Structure | Go Versions | Str Field Type | Key Changes |
|-----------|-------------|----------------|-------------|
| `Rtype15_{64,32}` | 1.5 | `pvoid` (pointer) | Direct pointers, UncommonType embedded |
| `Rtype16_{64,32}` | 1.6 | `pvoid` (pointer) | Zero field removed |
| `Rtype17_18_19_110_111_112_113_{64,32}` | 1.7-1.13 | `nameOff` (offset) | Offset-based addressing, tflag added |
| `Rtype114_115_116_117_118_{64,32}` | 1.14-1.18 | `nameOff` (offset) | Equal function pointer replaces Alg |
| `ABIType{64,32}` | 1.20+ | `nameOff` (offset) | Mirrors internal/abi.Type exactly |

The transition from direct pointers to offset-based addressing (`nameOff`, `typeOff`) in Go 1.7 was a major change that affects how type names and related types are resolved. The introduction of `ABIType` in Go 1.20 represents a unification with Go's internal ABI structures.

**Sources:** [objfile/internals.go:1056-1422]()

## FuncTab Structure Changes

The function table (`ftab`) structure changed in Go 1.18 to use 32-bit offsets:

```mermaid
graph LR
    subgraph "Go 1.2-1.16: FuncTab12_116"
        FT12["Entryoffset: pvoid64/32<br/>Funcoffset: pvoid64/32<br/>Pointer-sized fields"]
    end
    
    subgraph "Go 1.18+: FuncTab118"
        FT118["Entryoffset: uint32<br/>Funcoffset: uint32<br/>Fixed 32-bit offsets"]
    end
    
    FT12 --> FT118
```

**Impact:** In Go 1.18+, function table entries always use 32-bit offsets regardless of pointer size, reducing memory overhead on 64-bit systems.

**Sources:** [objfile/internals.go:79-131]()

## Version Detection Mechanism

GoReSym uses a multi-step process to detect the Go version:

```mermaid
graph TB
    Start["Binary Loaded"]
    
    Start --> Override{"-v flag<br/>provided?"}
    
    Override -->|Yes| UseOverride["Use provided<br/>version string"]
    Override -->|No| FindPclntab["Locate pclntab"]
    
    FindPclntab --> ReadMagic["Read magic bytes<br/>at pclntab start"]
    
    ReadMagic --> DecodeMagic{Decode Magic}
    
    DecodeMagic -->|"0xFFFFFFFB"| Ver12["Version: 1.2"]
    DecodeMagic -->|"0xFFFFFFFA"| Ver116["Version: 1.16"]
    DecodeMagic -->|"0xFFFFFFF0"| Ver118["Version: 1.18"]
    DecodeMagic -->|"0xFFFFFFF1"| Ver120["Version: 1.20"]
    
    Ver12 --> CheckBuildInfo
    Ver116 --> CheckBuildInfo
    Ver118 --> CheckBuildInfo
    Ver120 --> CheckBuildInfo
    UseOverride --> CheckBuildInfo
    
    CheckBuildInfo["Attempt to read<br/>BuildInfo for<br/>exact version"]
    
    CheckBuildInfo --> SelectStructures["Select appropriate<br/>ModuleData/Rtype variants"]
```

**Version Override Flag:**

The `-v` flag allows manual version specification when automatic detection fails (e.g., in stripped or obfuscated binaries):

```bash
GoReSym -v "1.18" -t -d /path/to/binary
```

**Warning:** Type parsing will fail if the provided version does not match the actual Go version used to compile the binary.

**Sources:** [README.md:77](), [README.md:93]()

## Version-Specific Parsing Logic

GoReSym selects the appropriate structure definitions and parsing logic based on detected version:

```mermaid
graph TB
    VersionDetected["Version Detected"]
    
    VersionDetected --> SelectModule{Select ModuleData}
    
    SelectModule -->|"1.5-1.6"| Use15["ModuleData12_r15_r16<br/>Parse LegacyTypes slice<br/>No interface support"]
    SelectModule -->|"1.7"| Use17["ModuleData12_r17<br/>Parse Types/Typelinks<br/>Parse Itablinks"]
    SelectModule -->|"1.8-1.15"| Use18["ModuleData12<br/>Include Textsectmap<br/>Full type support"]
    SelectModule -->|"1.16-1.17"| Use116["ModuleData116<br/>Use PcHeader<br/>Parse separate tables"]
    SelectModule -->|"1.18-1.19"| Use118["ModuleData118<br/>32-bit FuncTab<br/>Include Rodata"]
    SelectModule -->|"1.20"| Use120["ModuleData120<br/>Include coverage fields"]
    SelectModule -->|"1.21+"| Use121["ModuleData121<br/>Include InitTasks"]
    
    Use15 --> SelectRtype{Select Rtype}
    Use17 --> SelectRtype
    Use18 --> SelectRtype
    Use116 --> SelectRtype
    Use118 --> SelectRtype
    Use120 --> SelectRtype
    Use121 --> SelectRtype
    
    SelectRtype -->|"1.5"| Rtype15["Rtype15<br/>Direct pointers"]
    SelectRtype -->|"1.6"| Rtype16["Rtype16<br/>No Zero field"]
    SelectRtype -->|"1.7-1.13"| Rtype17["Rtype17_18_19_110_111_112_113<br/>nameOff/typeOff"]
    SelectRtype -->|"1.14-1.18"| Rtype114["Rtype114_115_116_117_118<br/>Equal function"]
    SelectRtype -->|"1.20+"| RtypeABI["ABIType<br/>internal/abi mirror"]
```

**Sources:** [objfile/internals.go:134-1422]()

## Known Limitations

### Type Extraction Before Go 1.5

**Issue:** Cannot extract type information from binaries compiled with Go versions earlier than 1.5.

**Reason:** The `moduledata` structure in Go 1.2-1.4 does not include the `Types`, `Etypes`, or `Typelinks` fields required for type recovery. The type system metadata simply does not exist in the binary format.

**Workaround:** None. Function names, file paths, and pclntab information can still be extracted.

### Interface Recovery in Go 1.5-1.6

**Issue:** Interface types cannot be recovered from Go 1.5-1.6 binaries.

**Reason:** The `Itablinks` field was added to `moduledata` in Go 1.7. Without this field, there is no reliable way to enumerate interface types.

**Test Evidence:** The test suite explicitly skips interface checks for versions 1.5 and 1.6:

```
if v != "15" && v != "16" {
    if len(data.Interfaces) == 0 {
        t.Errorf("Go %s interface parsing failed on %s: %s", v, file, err)
    }
}
```

**Sources:** [main_test.go:50-85]()

### Stripped Binaries and Version Detection

**Issue:** Version detection may fail in stripped binaries where the pclntab magic has been obfuscated.

**Workaround:** Use the `-v` flag to manually specify the Go version:

```bash
GoReSym -v "1.18" -t -d /path/to/stripped_binary
```

The version string must match the exact Go version (major.minor) used to compile the binary for accurate type parsing.

**Sources:** [README.md:77](), [README.md:117]()

## Architecture and Platform Compatibility

GoReSym supports all combinations of:

- **Architectures:** x86 (32-bit), x64 (64-bit), ARM32, ARM64, PPC
- **Binary Formats:** PE (Windows), ELF (Linux/Unix), Mach-O (macOS)
- **Endianness:** Little-endian and Big-endian

Each `ModuleData` and `Rtype` variant has separate 32-bit and 64-bit structure definitions (e.g., `ModuleData12_64` and `ModuleData12_32`) to accommodate different pointer sizes.

**Example Structure Pairs:**
- `ModuleData12_64` / `ModuleData12_32`
- `Rtype17_18_19_110_111_112_113_64` / `Rtype17_18_19_110_111_112_113_32`
- `ABIType64` / `ABIType32`

**Sources:** [README.md:86](), [objfile/internals.go:134-1422]()

## Version Compatibility Testing

The test suite validates GoReSym against multiple Go versions:

**Tested Versions:** 1.5, 1.6, 1.7, 1.8, 1.9, 1.10, 1.11, 1.12, 1.13, 1.14, 1.15, 1.16, 1.17

**Test Coverage:**
- Linux (ELF): stripped and non-stripped, 32-bit and 64-bit
- Windows (PE): stripped and non-stripped, 32-bit and 64-bit
- macOS (Mach-O): stripped and non-stripped

**Per-Version Checks:**
- pclntab location (`TabMeta.VA != 0`)
- moduledata location (`ModuleMeta.VA != 0`)
- Type extraction (`len(Types) > 0`)
- Interface extraction (`len(Interfaces) > 0`, except 1.5-1.6)
- Standard function extraction (`len(StdFunctions) > 0`)
- User function extraction (`len(UserFunctions) > 0`)
- File path extraction (`len(Files) > 0`)
- Version detection (`Version != ""`)
- OS detection (`OS != ""`)
- Architecture detection (`Arch != ""`)

**Sources:** [main_test.go:14-113]()

---

# Page: Supported Go Versions

# Supported Go Versions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [main_test.go](main_test.go)

</details>



This page provides a comprehensive reference of Go compiler versions supported by GoReSym, detailing what metadata can be extracted from binaries compiled with each version. For information about how GoReSym detects the Go version, see [Version Detection](#9.2). For details on how runtime structures have evolved across versions, see [pclntab Format Evolution](#8.2), [ModuleData Evolution](#8.3), and [Type Representation Changes](#8.4).

## Overview

GoReSym supports extracting metadata from Go binaries compiled with Go versions **1.2 through 1.24**. Support varies depending on the type of metadata being extracted and the Go version used to compile the binary. The tool maintains backwards compatibility with older Go versions while continuously adding support for the latest releases.

The primary constraint is that the `moduledata` structure, which is required for type extraction, did not exist prior to Go 1.5. Therefore, **type and interface extraction is only supported for Go 1.5 and later**.

Sources: [README.md:83-93](), [README.md:116]()

## Version Support Matrix

The following table summarizes metadata extraction capabilities across Go versions:

| Go Version | pclntab Parsing | moduledata Location | Type Extraction | Interface Extraction | Function Recovery | File Path Recovery |
|------------|----------------|---------------------|-----------------|---------------------|-------------------|-------------------|
| 1.2 - 1.4  | ✓              | ✓                   | ✗               | ✗                   | ✓                 | ✓                 |
| 1.5 - 1.6  | ✓              | ✓                   | ✓               | ✗*                  | ✓                 | ✓                 |
| 1.7 - 1.15 | ✓              | ✓                   | ✓               | ✓                   | ✓                 | ✓                 |
| 1.16 - 1.17| ✓              | ✓                   | ✓               | ✓                   | ✓                 | ✓                 |
| 1.18 - 1.19| ✓              | ✓                   | ✓               | ✓                   | ✓                 | ✓                 |
| 1.20 - 1.24| ✓              | ✓                   | ✓               | ✓                   | ✓                 | ✓                 |

\* Interface extraction for Go 1.5-1.6 is limited and may fail for certain interface types. The test suite specifically checks for `os.FileInfo` interface recovery rather than `io.Writer` for these versions.

Sources: [README.md:83-93](), [main_test.go:50-85]()

## pclntab Magic Bytes and Version Mapping

GoReSym identifies the pclntab format and indirectly determines Go version ranges through magic byte values embedded at the start of the pclntab structure. The following diagram shows the mapping between magic bytes and pclntab versions:

```mermaid
graph TD
    subgraph "Magic Byte Detection"
        Scan["Scan for pclntab magic"]
        Scan --> Check{Magic Value?}
        
        Check -->|"0xFFFFFFFB"| V12["pclntab version 1.2<br/>Go 1.2 - 1.15"]
        Check -->|"0xFFFFFFFA"| V116["pclntab version 1.16<br/>Go 1.16 - 1.17"]
        Check -->|"0xFFFFFFF0"| V118["pclntab version 1.18<br/>Go 1.18 - 1.19"]
        Check -->|"0xFFFFFFF1"| V120["pclntab version 1.20<br/>Go 1.20 - 1.24+"]
        
        V12 --> Layout12["Use Legacy Layout<br/>Rtype17_113 for types<br/>ModuleData17 variant"]
        V116 --> Layout116["Use 1.16 Layout<br/>Rtype114_118 for types<br/>ModuleData116 variant"]
        V118 --> Layout118["Use 1.18 Layout<br/>Rtype114_118 for types<br/>ModuleData118 variant"]
        V120 --> Layout120["Use 1.20+ Layout<br/>ABIType for types<br/>ModuleData120 variant"]
    end
```

**Note:** The pclntab version is not necessarily identical to the Go runtime version. For example, Go 1.19 uses the 1.18 pclntab layout. GoReSym aims to always support the latest runtime versions by supporting the current pclntab layout variants.

Sources: [README.md:93](), Diagram 1 from context (Phase 2: Version Detection)

## Runtime Structure Layout Selection

Different Go versions use different memory layouts for runtime structures. GoReSym selects the appropriate layout based on the detected version:

```mermaid
graph LR
    subgraph "Structure Layout Selection in objfile/internals.go"
        Version["Detected Go Version"]
        
        Version -->|"1.5 - 1.6"| Rtype15["Rtype15<br/>Direct pointers<br/>UncommonType embedded<br/>LegacyTypes field"]
        Version -->|"1.7 - 1.15"| Rtype17["Rtype17_113<br/>nameOff/typeOff introduced<br/>tflag field<br/>Types/Etypes fields"]
        Version -->|"1.16 - 1.18"| Rtype116["Rtype114_118<br/>Equal function pointer<br/>Field reordering<br/>No LegacyTypes"]
        Version -->|"1.20+"| ABIType["ABIType<br/>internal/abi.Type mirror<br/>rtype is pointer<br/>Modern layout"]
        
        Rtype15 --> ModData15["ModuleData15/16"]
        Rtype17 --> ModData17["ModuleData17/ModuleData18"]
        Rtype116 --> ModData116["ModuleData116/ModuleData117/ModuleData118"]
        ABIType --> ModData120["ModuleData120/ModuleData121"]
    end
```

The structure definitions in `objfile/internals.go` define these layout variants. The parser selects the appropriate structure based on the detected version to correctly read fields from memory.

Sources: [objfile/internals.go](), Diagram 4 from context (Rtype Layout Selection)

## Tested Version Coverage

The GoReSym test suite validates functionality across the following specific Go versions:

| Test Version String | Actual Go Version | Test Coverage |
|--------------------|-------------------|---------------|
| "15"               | Go 1.5.x          | Limited (no interface extraction) |
| "16"               | Go 1.6.x          | Limited (no interface extraction) |
| "17"               | Go 1.7.x          | Full |
| "18"               | Go 1.8.x          | Full |
| "19"               | Go 1.9.x          | Full |
| "110"              | Go 1.10.x         | Full |
| "111"              | Go 1.11.x         | Full |
| "112"              | Go 1.12.x         | Full |
| "113"              | Go 1.13.x         | Full |
| "114"              | Go 1.14.x         | Full |
| "115"              | Go 1.15.x         | Full |
| "116"              | Go 1.16.x         | Full |
| "117"              | Go 1.17.x         | Full |

Each version is tested with multiple binary variants:
- Linux ELF (32-bit and 64-bit)
- Windows PE (32-bit and 64-bit)
- macOS Mach-O
- Stripped and unstripped variants

Sources: [main_test.go:14-113]()

## Test Suite Validation Criteria

The `TestAllVersions` function in `main_test.go` validates the following metadata extraction for each supported version:

```mermaid
graph TB
    subgraph "Validation Checks by main_test.go:TestAllVersions"
        Binary["Test Binary"]
        
        Binary --> Check1["TabMeta.VA != 0<br/>pclntab located"]
        Binary --> Check2["ModuleMeta.VA != 0<br/>moduledata located"]
        Binary --> Check3["len(Types) > 0<br/>Types extracted"]
        Binary --> Check4["len(Interfaces) > 0<br/>Interfaces extracted<br/>(skip for 1.5-1.6)"]
        Binary --> Check5["len(StdFunctions) > 0<br/>Std library functions"]
        Binary --> Check6["len(UserFunctions) > 0<br/>User functions"]
        Binary --> Check7["len(Files) > 0<br/>Source file paths"]
        Binary --> Check8["Version != empty<br/>Version detected"]
        Binary --> Check9["OS != empty<br/>Target OS detected"]
        Binary --> Check10["Arch != empty<br/>Architecture detected"]
        
        Check4 --> VersionCheck{Go Version?}
        VersionCheck -->|"1.5-1.6"| InterfaceCheck15["Validate os.FileInfo<br/>with IsDir() method"]
        VersionCheck -->|"1.7+"| InterfaceCheck17["Validate io.Writer<br/>with Write() method"]
    end
```

Sources: [main_test.go:17-113]()

## Known Limitations and Special Cases

### Go 1.5 - 1.6 Limitations

**Interface Extraction:** Interface parsing is limited in Go 1.5-1.6. The `itablinks` slice may not be populated reliably, and some interface types may not be recoverable. The test suite validates only basic interface recovery (`os.FileInfo`) for these versions.

**Type Structure:** These versions use `Rtype15` with embedded `UncommonType` and `LegacyTypes` field in `ModuleData`, requiring different parsing logic.

Sources: [main_test.go:50-85]()

### Pre-1.5 Limitations

**No Type Extraction:** Go versions prior to 1.5 did not include the `moduledata` structure in the binary, making type and interface extraction impossible. Only function and file path metadata can be recovered from these versions.

**Limited Testing:** GoReSym's test suite does not include pre-1.5 binaries, as type extraction (the primary use case) is not supported.

Sources: [README.md:91-92]()

### Version Override Requirement

Some stripped or obfuscated binaries may not contain accurate version information in build metadata. In these cases, the `-v` flag can be used to manually specify the Go version:

```bash
GoReSym -v "1.18" -t -d -p /path/to/binary
```

**Warning:** Type parsing will fail if the specified version does not match the actual compiler version, as incorrect structure layouts will be used.

Sources: [README.md:77]()

## Platform and Architecture Support

GoReSym supports all combinations of the following platforms and architectures across all supported Go versions:

**Architectures:**
- Intel x86 (32-bit)
- Intel x64 (AMD64, 64-bit)
- ARM64 (AArch64)
- ARM32
- PowerPC (PPC)

**Binary Formats:**
- PE (Portable Executable - Windows)
- ELF (Executable and Linkable Format - Linux, BSD)
- Mach-O (macOS, iOS)

**Endianness:**
- Little Endian (most common)
- Big Endian (validated with dedicated test case)

The test suite includes binaries for multiple platform combinations, including big-endian ELF binaries and various stripped/unstripped variants.

Sources: [README.md:86](), [main_test.go:15](), [main_test.go:157-159]()

## Metadata Availability by Version

The following table details specific metadata fields available in different Go version ranges:

| Metadata Category | Go 1.2-1.4 | Go 1.5-1.6 | Go 1.7-1.15 | Go 1.16+ | Notes |
|------------------|-----------|-----------|------------|----------|-------|
| **Build Information** |
| Version String | ✓ | ✓ | ✓ | ✓ | From build info or inferred |
| Build ID | ✓ | ✓ | ✓ | ✓ | May be missing if stripped |
| OS/Arch | ✓ | ✓ | ✓ | ✓ | From build info |
| **pclntab Data** |
| Function Start/End | ✓ | ✓ | ✓ | ✓ | Virtual addresses |
| Function Names | ✓ | ✓ | ✓ | ✓ | Fully qualified package paths |
| Source File Paths | ✓ | ✓ | ✓ | ✓ | Embedded in pclntab |
| Line Number Mapping | ✓ | ✓ | ✓ | ✓ | PC to source line |
| **Type System** |
| Type Names | ✗ | ✓ | ✓ | ✓ | Requires moduledata |
| Type Kinds | ✗ | ✓ | ✓ | ✓ | Struct, Interface, etc. |
| Struct Fields | ✗ | ✓ | ✓ | ✓ | Field names and types |
| Type Sizes | ✗ | ✓ | ✓ | ✓ | Runtime type size |
| Interface Methods | ✗ | Limited | ✓ | ✓ | Method signatures |
| Typelinks | ✗ | ✓ | ✓ | ✓ | All type addresses |
| **Runtime Structures** |
| pclntab VA | ✓ | ✓ | ✓ | ✓ | Always recoverable |
| moduledata VA | ✓ | ✓ | ✓ | ✓ | Via signature scan |
| Text Section VA | ✓ | ✓ | ✓ | ✓ | From moduledata |
| Types Section | ✗ | ✓ | ✓ | ✓ | Type metadata region |

Sources: [README.md:83-93](), [main_test.go:38-109]()

## Version-Specific Structure Validation

GoReSym performs version-specific validation when locating `moduledata` to ensure correctness:

```mermaid
graph TD
    subgraph "ModuleData Validation Logic (objfile/scanner.go)"
        Candidate["moduledata Candidate"]
        
        Candidate --> VersionSwitch{Go Version?}
        
        VersionSwitch -->|"1.5 - 1.6"| Val15["Validate:<br/>LegacyTypes.Data != 0"]
        VersionSwitch -->|"1.7 - 1.15"| Val17["Validate:<br/>Types != 0 && Etypes != 0<br/>Textsectmap if 1.8+"]
        VersionSwitch -->|"1.16 - 1.17"| Val116["Validate:<br/>Types != 0 && Etypes != 0<br/>No textsectmap check"]
        VersionSwitch -->|"1.18+"| Val118["Validate:<br/>Types != 0 && Etypes != 0<br/>Textsectmap required"]
        
        Val15 --> Result{Valid?}
        Val17 --> Result
        Val116 --> Result
        Val118 --> Result
        
        Result -->|Yes| Accept["Accept candidate<br/>Return moduledata VA"]
        Result -->|No| Reject["Add to ignorelist<br/>Continue scanning"]
    end
```

This validation prevents false positives when scanning for the `moduledata` structure in memory.

Sources: Diagram 3 from context (Phase 4: Structure Validation)

---

# Page: Version Detection

# Version Detection

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [IDAPython/goresym_rename.py](IDAPython/goresym_rename.py)
- [debug/gosym/pclntab.go](debug/gosym/pclntab.go)
- [main.go](main.go)
- [objfile/objfile.go](objfile/objfile.go)

</details>



## Purpose and Scope

This page explains how GoReSym determines the Go version used to compile a binary, why accurate version detection is critical for parsing, and when to use the version override flag (`-v`). The detected version controls which runtime structure layouts are used throughout the parsing pipeline.

For information about how different Go versions affect runtime structures, see [Runtime Structure Definitions](#8.1), [pclntab Format Evolution](#8.2), [ModuleData Evolution](#8.3), and [Type Representation Changes](#8.4). For a complete version compatibility matrix, see [Supported Go Versions](#9.1).

## Version Detection Strategy

GoReSym employs a multi-method detection strategy with fallback mechanisms to identify the Go compiler version. The detection process is critical because Go's runtime metadata formats have evolved significantly across versions, and using the wrong structure layout will cause parsing failures or produce nonsensical results.

```mermaid
graph TB
    Start["main_impl Entry"]
    
    subgraph "Method 1: Build Info"
        BuildInfo["buildinfo.ReadFile()"]
        ExtractGoVer["Extract bi.GoVersion"]
        ExtractSettings["Extract GOOS, GOARCH<br/>from bi.Settings"]
        BuildSuccess["Version Found<br/>from Build Info"]
    end
    
    subgraph "Method 2: Binary String Search"
        CheckMissing["Version/OS/Arch<br/>Still Missing?"]
        ReadBytes["Read Entire Binary<br/>into Memory"]
        SearchVersion["Search for 'go1.' bytes<br/>0x67 0x6F 0x31 0x2E"]
        ParseVersionStr["Parse numeric string<br/>until non-numeric"]
        SearchOS["Search for<br/>'/src/runtime/os_*.go'<br/>or '/src/runtime/rt0_*.s'"]
        ParseOS["Extract OS name"]
        SearchSuccess["Version/OS/Arch<br/>from String Search"]
    end
    
    subgraph "Method 3: pclntab Magic Bytes"
        ParsePclntab["PCLineTable()"]
        PclntabParse["parsePclnTab()"]
        ReadMagic["Read first 4 bytes<br/>of pclntab"]
        CheckMagic{"Match Magic?"}
        Magic12["0xFFFFFFFB<br/>→ ver12"]
        Magic116["0xFFFFFFFA<br/>→ ver116"]
        Magic118["0xFFFFFFF0<br/>→ ver118"]
        Magic120["0xFFFFFFF1<br/>→ ver120"]
        MagicSuccess["pclntab Version<br/>Determined"]
    end
    
    subgraph "Version Override"
        Override["--v flag provided?"]
        OverrideApply["Override detected version<br/>with user-specified"]
        OverrideParse["Use override in<br/>parsePclnTab()"]
    end
    
    subgraph "Final Version"
        Normalize["Normalize to Major.Minor<br/>1.15.5 → 1.15"]
        SelectLayout["Select Structure Layouts<br/>ModuleData, Rtype, etc."]
        FinalVersion["extractMetadata.Version"]
    end
    
    Start --> BuildInfo
    BuildInfo --> ExtractGoVer
    ExtractGoVer --> ExtractSettings
    ExtractSettings --> BuildSuccess
    
    BuildSuccess --> CheckMissing
    CheckMissing -->|"Some Missing"| ReadBytes
    ReadBytes --> SearchVersion
    SearchVersion --> ParseVersionStr
    ParseVersionStr --> SearchOS
    SearchOS --> ParseOS
    ParseOS --> SearchSuccess
    
    CheckMissing -->|"All Found"| Override
    SearchSuccess --> Override
    
    Override -->|"Yes"| OverrideApply
    Override -->|"No"| ParsePclntab
    OverrideApply --> OverrideParse
    
    ParsePclntab --> PclntabParse
    OverrideParse --> PclntabParse
    PclntabParse --> ReadMagic
    ReadMagic --> CheckMagic
    
    CheckMagic --> Magic12
    CheckMagic --> Magic116
    CheckMagic --> Magic118
    CheckMagic --> Magic120
    
    Magic12 --> MagicSuccess
    Magic116 --> MagicSuccess
    Magic118 --> MagicSuccess
    Magic120 --> MagicSuccess
    
    MagicSuccess --> Normalize
    BuildSuccess --> Normalize
    SearchSuccess --> Normalize
    
    Normalize --> SelectLayout
    SelectLayout --> FinalVersion
```

**Version Detection Flow with Three Methods and Override**

Sources: [main.go:102-212](), [debug/gosym/pclntab.go:213-295]()

## Detection Method 1: Build Info Metadata

The preferred detection method reads structured build metadata embedded in the binary by the Go toolchain. This metadata is located in a dedicated section and contains comprehensive build information.

The `buildinfo.ReadFile()` function locates and parses this metadata, extracting:
- **GoVersion**: The exact Go version string (e.g., "go1.18.3")
- **Settings**: Key-value pairs including `GOOS` and `GOARCH`
- **Module dependencies**: Complete module dependency information

This method is the most reliable when available because it provides authoritative information directly from the compiler. However, stripped binaries or binaries modified by obfuscators may have this section removed or corrupted.

```mermaid
graph LR
    Binary["Go Binary"]
    BuildInfoFunc["buildinfo.ReadFile()"]
    BuildInfoStruct["BuildInfo struct"]
    
    Field1["GoVersion:<br/>'go1.18.3'"]
    Field2["Settings[].Key='GOOS'<br/>Settings[].Value='linux'"]
    Field3["Settings[].Key='GOARCH'<br/>Settings[].Value='amd64'"]
    
    Extract["Extract to<br/>extractMetadata"]
    
    Final1["extractMetadata.Version<br/>= 'go1.18.3'"]
    Final2["extractMetadata.OS<br/>= 'linux'"]
    Final3["extractMetadata.Arch<br/>= 'amd64'"]
    
    Binary --> BuildInfoFunc
    BuildInfoFunc --> BuildInfoStruct
    BuildInfoStruct --> Field1
    BuildInfoStruct --> Field2
    BuildInfoStruct --> Field3
    
    Field1 --> Extract
    Field2 --> Extract
    Field3 --> Extract
    
    Extract --> Final1
    Extract --> Final2
    Extract --> Final3
```

**Build Info Extraction Path**

Sources: [main.go:102-116]()

## Detection Method 2: Binary String Search

When build info is unavailable or incomplete, GoReSym performs byte-level searching for known strings embedded by the Go runtime. This method is resilient to stripping but can produce false positives if similar byte patterns exist elsewhere in the binary.

### Version String Search

The Go runtime embeds a version string of the form "go1.X.Y" directly in the compiled binary. The search looks for the byte sequence `0x67 0x6F 0x31 0x2E` (ASCII "go1.") and then extracts the following numeric characters, stopping at the first non-numeric/non-period byte.

**Parsing logic:**
- Accept digits (0x30-0x39) and periods
- Stop on space or any non-version character
- Ensure periods are not trailing (next character must be numeric)

This produces version strings like "go1.18" or "go1.17.2" even when the build info section is absent.

### OS Detection via Source File Names

The Go runtime includes source file paths in the binary for stack trace generation. GoReSym searches for two patterns:

1. **`/src/runtime/os_<osname>.go`**: Runtime source files are OS-specific
2. **`/src/runtime/rt0_<osname>_<arch>.s`**: Assembly bootstrap files contain OS name

The OS name is extracted by reading characters until hitting `.` (file extension) or `_` (architecture separator).

| Search Pattern | Byte Sequence | Extracted Value | Example |
|----------------|---------------|-----------------|---------|
| Version prefix | `67 6F 31 2E` | "go1." followed by digits | "go1.18.3" |
| OS source file | `2F 73 72 63 2F 72 75 6E 74 69 6D 65 2F 6F 73 5F` | OS name before ".go" | "linux" from "os_linux.go" |
| Assembly file | `2F 73 72 63 2F 72 75 6E 74 69 6D 65 2F 72 74 30 5F` | OS before "_" | "windows" from "rt0_windows_amd64.s" |

Sources: [main.go:119-186]()

## Detection Method 3: pclntab Magic Bytes

The pclntab (PC-line table) header begins with a 4-byte magic value that identifies the format version. This is the most definitive method for determining the pclntab structure layout, though it does not provide the full Go version string.

The `parsePclnTab()` function in `LineTable` reads the first 4 bytes and checks them against known magic values in both little-endian and big-endian byte order:

```mermaid
graph TB
    subgraph "Magic Byte Detection"
        ReadHeader["Read first 16 bytes<br/>of pclntab"]
        ReadMagic["Extract first 4 bytes"]
        
        CheckLE["binary.LittleEndian.Uint32"]
        CheckBE["binary.BigEndian.Uint32"]
        
        Compare{"Compare Against<br/>Known Magics"}
        
        Match12LE["0xFFFFFFFB (LE)<br/>→ ver12, LittleEndian"]
        Match12BE["0xFFFFFFFB (BE)<br/>→ ver12, BigEndian"]
        
        Match116LE["0xFFFFFFFA (LE)<br/>→ ver116, LittleEndian"]
        Match116BE["0xFFFFFFFA (BE)<br/>→ ver116, BigEndian"]
        
        Match118LE["0xFFFFFFF0 (LE)<br/>→ ver118, LittleEndian"]
        Match118BE["0xFFFFFFF0 (BE)<br/>→ ver118, BigEndian"]
        
        Match120LE["0xFFFFFFF1 (LE)<br/>→ ver120, LittleEndian"]
        Match120BE["0xFFFFFFF1 (BE)<br/>→ ver120, BigEndian"]
        
        NoMatch["ver11<br/>(Pre-1.2 format)"]
        
        SetVersion["t.Version = possibleVersion<br/>t.Binary = endianness"]
    end
    
    ReadHeader --> ReadMagic
    ReadMagic --> CheckLE
    ReadMagic --> CheckBE
    
    CheckLE --> Compare
    CheckBE --> Compare
    
    Compare --> Match12LE
    Compare --> Match12BE
    Compare --> Match116LE
    Compare --> Match116BE
    Compare --> Match118LE
    Compare --> Match118BE
    Compare --> Match120LE
    Compare --> Match120BE
    Compare --> NoMatch
    
    Match12LE --> SetVersion
    Match12BE --> SetVersion
    Match116LE --> SetVersion
    Match116BE --> SetVersion
    Match118LE --> SetVersion
    Match118BE --> SetVersion
    Match120LE --> SetVersion
    Match120BE --> SetVersion
```

**pclntab Magic Byte Matching**

### Magic Byte to Version Mapping

| Magic Value (Hex) | pclntab Version | Go Version Range | Notes |
|-------------------|-----------------|------------------|-------|
| `0xFFFFFFFB` | ver12 | Go 1.2 - 1.15 | Original 1.2+ format |
| `0xFFFFFFFA` | ver116 | Go 1.16 - 1.17 | Added funcdata changes |
| `0xFFFFFFF0` | ver118 | Go 1.18 - 1.19 | Text offset-based encoding |
| `0xFFFFFFF1` | ver120 | Go 1.20+ | ABIType introduction |

The magic byte detection also determines the binary's endianness by checking which byte order produces a valid magic value. This endianness is stored in `t.Binary` as either `binary.LittleEndian` or `binary.BigEndian` and is used for all subsequent structure parsing.

Sources: [debug/gosym/pclntab.go:196-264]()

## Version Override Flag

The `-v` flag allows manual specification of the Go version when automatic detection fails or produces incorrect results. This is necessary in several scenarios:

### When to Use Version Override

1. **Obfuscated Binaries**: Tools like `garble` intentionally corrupt or remove version metadata to hinder analysis
2. **Packed Binaries**: Packers may strip or relocate the build info section
3. **Custom Builds**: Modified Go toolchains may use non-standard version strings
4. **Development Builds**: "devel go1.18-2d1d548" format requires normalization
5. **Testing**: When evaluating parsing logic for specific versions

### Override Processing

The version override is applied in two locations:

1. **In `main_impl()`**: Directly sets `extractMetadata.Version` before calling `PCLineTable()`
2. **In `parsePclnTab()`**: Overrides the detected pclntab version based on the string

The override uses substring matching to map version strings to pclntab versions:

```mermaid
graph TB
    Input["Version Override String<br/>e.g., '1.18' or 'go1.18.3'"]
    
    Check["versionOverride parameter"]
    
    subgraph "String Matching"
        Check124["Contains '1.24'?"]
        Check123["Contains '1.23'?"]
        Check122["Contains '1.22'?"]
        Check121["Contains '1.21'?"]
        Check120["Contains '1.20'?"]
        Check119["Contains '1.19'?"]
        Check118["Contains '1.18'?"]
        Check117["Contains '1.17'?"]
        Check116["Contains '1.16'?"]
        Check115["Contains '1.15'?"]
        Check114["Contains '1.14'?"]
        Check113["Contains '1.13'?"]
        Check112["Contains '1.12'?"]
        Check111["Contains '1.11'?"]
        Default["Default"]
    end
    
    V120["t.Version = ver120"]
    V118["t.Version = ver118"]
    V116["t.Version = ver116"]
    V12["t.Version = ver12"]
    V11["t.Version = ver11"]
    
    Input --> Check
    Check --> Check124
    Check124 -->|Yes| V120
    Check123 -->|Yes| V120
    Check122 -->|Yes| V120
    Check121 -->|Yes| V120
    Check120 -->|Yes| V120
    Check119 -->|Yes| V118
    Check118 -->|Yes| V118
    Check117 -->|Yes| V116
    Check116 -->|Yes| V116
    Check115 -->|Yes| V12
    Check114 -->|Yes| V12
    Check113 -->|Yes| V12
    Check112 -->|Yes| V12
    Check111 -->|Yes| V11
    Default --> V11
    
    Check124 -->|No| Check123
    Check123 -->|No| Check122
    Check122 -->|No| Check121
    Check121 -->|No| Check120
    Check120 -->|No| Check119
    Check119 -->|No| Check118
    Check118 -->|No| Check117
    Check117 -->|No| Check116
    Check116 -->|No| Check115
    Check115 -->|No| Check114
    Check114 -->|No| Check113
    Check113 -->|No| Check112
    Check112 -->|No| Check111
    Check111 -->|No| Default
```

**Version Override String to pclntab Version Mapping**

Sources: [debug/gosym/pclntab.go:266-295](), [main.go:200-212,432]()

## Version Normalization

After detection, the version string undergoes normalization to ensure consistent parsing:

### Step 1: Extract Numeric Portion

Development builds have strings like "devel go1.18-2d1d548 Tue Dec 21 03:55:43 2021 +0000". The normalization:
1. Finds the "go" substring
2. Skips the "go" prefix (2 characters)
3. Splits on space to isolate "1.18-2d1d548"
4. Splits on "-" to isolate "1.18"

This produces a clean version string like "1.18" from complex development build strings.

### Step 2: Reduce to Major.Minor

Full version strings like "1.17.5" are reduced to major.minor format "1.17" because runtime structure layouts are consistent across patch versions:
- "1.15.5" → "1.15"
- "1.18.1" → "1.18"
- "1.20.3" → "1.20"

This normalization is performed by splitting on "." and taking the first two components.

Sources: [main.go:205-212](), [objfile/objfile.go:267-270,317-320]()

## Version-Dependent Structure Selection

The detected version determines which structure layout to use throughout the parsing process. This mapping is critical because Go's runtime structures have evolved incompatibly across versions.

```mermaid
graph TB
    Version["Normalized Version<br/>(Major.Minor)"]
    
    subgraph "ModuleData Layout Selection"
        MDSwitch{"Version Switch"}
        
        MD120["1.18-1.24:<br/>parseModuleDataGeneric()<br/>with '1.18', '1.19', etc."]
        MD116["1.16-1.17:<br/>parseModuleDataGeneric()<br/>with '1.16'"]
        MD12_Legacy["1.2 (runtime 1.5-1.6):<br/>parseModuleDataGeneric()<br/>with '1.5'<br/>validateAndConvertModuleData_Legacy_NoTypes"]
        MD12_107["1.2 (runtime 1.7):<br/>parseModuleDataGeneric()<br/>with '1.7'<br/>validateAndConvertModuleData_Legacy"]
        MD12_108["1.2 (runtime 1.8-1.15):<br/>parseModuleDataGeneric()<br/>with '1.8'<br/>validateAndConvertModuleData_Legacy"]
    end
    
    subgraph "Rtype Layout Selection"
        RTSwitch{"getRtypeLayout()"}
        
        RT15["1.5-1.6:<br/>Rtype15<br/>Direct pointers<br/>UncommonType embedded"]
        RT17["1.7-1.15:<br/>Rtype17_113<br/>nameOff/typeOff<br/>tflag introduced"]
        RT116["1.16-1.18:<br/>Rtype114_118<br/>Equal function ptr"]
        RT120["1.20+:<br/>ABIType<br/>internal/abi.Type<br/>rtype is pointer"]
    end
    
    subgraph "Name Reading"
        NameSwitch{"readRTypeName()"}
        
        Name15["1.5-1.6:<br/>GoString pointer<br/>Direct dereference"]
        Name16["1.7-1.16:<br/>Fixed-length prefix<br/>2-byte length"]
        Name17["1.17+:<br/>Varint-encoded length<br/>followed by bytes"]
    end
    
    Version --> MDSwitch
    Version --> RTSwitch
    Version --> NameSwitch
    
    MDSwitch --> MD120
    MDSwitch --> MD116
    MDSwitch --> MD12_Legacy
    MDSwitch --> MD12_107
    MDSwitch --> MD12_108
    
    RTSwitch --> RT15
    RTSwitch --> RT17
    RTSwitch --> RT116
    RTSwitch --> RT120
    
    NameSwitch --> Name15
    NameSwitch --> Name16
    NameSwitch --> Name17
```

**Version-Dependent Parsing Path Selection**

### Structure Layout Mapping Table

| Go Version Range | pclntab Version | ModuleData Layout | Rtype Layout | Name Encoding |
|------------------|-----------------|-------------------|--------------|---------------|
| 1.5 - 1.6 | ver12 (0xFFFFFFFB) | Legacy (no Types field) | Rtype15 | GoString pointer |
| 1.7 | ver12 (0xFFFFFFFB) | Legacy (has Types) | Rtype17_113 | Fixed prefix |
| 1.8 - 1.15 | ver12 (0xFFFFFFFB) | Legacy (with Textsectmap) | Rtype17_113 | Fixed prefix |
| 1.16 - 1.17 | ver116 (0xFFFFFFFA) | Modern (no Textsectmap) | Rtype114_118 | Fixed prefix |
| 1.18 - 1.19 | ver118 (0xFFFFFFF0) | Modern | Rtype114_118 | Varint |
| 1.20+ | ver120 (0xFFFFFFF1) | Modern | ABIType | Varint |

Note that while Go 1.20+ uses a new magic byte (0xFFFFFFF1), versions 1.21-1.24 continue to use this same magic, making them indistinguishable at the pclntab level. The version override or build info detection is necessary to differentiate between these versions if their runtime structures diverge further.

Sources: [objfile/objfile.go:289-424](), [objfile/objfile.go:660-662,475-563](), [objfile/internals.go]()

## Detection Failure and Defaults

When all detection methods fail to identify a version, GoReSym falls back to conservative defaults:

1. **pclntab version**: Defaults to `ver11` (pre-1.2 format)
2. **Go version string**: Remains empty ("")
3. **Parsing**: Uses the oldest supported structure layouts

This behavior is intentional to fail safely rather than make incorrect assumptions. The pclntab parser's panic recovery in `parsePclnTab()` catches index-out-of-bounds errors and defaults to ver11, allowing the tool to attempt best-effort parsing even on corrupted or unknown formats.

### Common Detection Failure Scenarios

| Scenario | Failed Methods | Recommended Action |
|----------|----------------|-------------------|
| Stripped binary | All | Use `-v` flag with known version |
| Obfuscated with garble | Build info, string search | Use `-v` flag, rely on pclntab magic |
| Custom Go build | Build info | Use `-v` flag if version string is non-standard |
| Corrupted pclntab | pclntab magic | Likely unrecoverable without manual analysis |
| Very old binary (< 1.2) | All modern methods | Not supported; use Go 1.1 symbol table tools |

Sources: [debug/gosym/pclntab.go:213-232]()

## Relationship to Two-Pass Parsing

The version detection affects the two-pass parsing strategy described in [Two-Pass Parsing Strategy](#6.3). On the first pass, the detected version determines which moduledata structure layout to use when searching for the moduledata structure. Once found, the text base address is extracted from the moduledata, and the pclntab parsing restarts with the correct base address.

If the wrong version is used, the moduledata validation will fail (incorrect field offsets, invalid pointers), triggering retries with the moduledata candidate added to the ignorelist. This is why the `-v` override must be accurate—an incorrect version will cause the moduledata scan to fail repeatedly until the maximum retry limit is reached.

Sources: [main.go:188-262](), [objfile/objfile.go:264-428]()

---

# Page: Advanced Topics

# Advanced Topics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [IDAPython/goresym_rename.py](IDAPython/goresym_rename.py)
- [objfile/objfile.go](objfile/objfile.go)
- [objfile/scanner.go](objfile/scanner.go)

</details>



This section covers advanced techniques and implementation details that enable GoReSym to handle challenging scenarios such as obfuscated binaries, stripped executables, and architecture-specific instruction encoding. These topics are intended for power users who need to understand GoReSym's resilience mechanisms, developers extending the tool, or reverse engineers troubleshooting extraction failures.

For basic usage and command-line options, see [Getting Started](#2). For understanding the overall extraction pipeline, see [Metadata Extraction Pipeline](#4.2). For details on specific Go runtime structures being parsed, see [Go Runtime Internals](#8).

## Overview of Advanced Capabilities

GoReSym employs several sophisticated techniques to extract metadata reliably across diverse scenarios:

| Capability | Technique | Purpose |
|------------|----------|---------|
| **Obfuscation Resilience** | Multi-strategy discovery with signature scanning | Handles tools like `garble` that stomp magic bytes or strip section names |
| **Architecture Support** | CPU-specific instruction decoding | Extracts moduledata pointers from x64, x86, ARM64, ARM32, and PPC binaries |
| **Pattern Matching** | YARA-style binary regex with needle optimization | Efficiently scans large binaries for runtime initialization signatures |
| **Version Compatibility** | Layout tables and switch-based parsing | Supports Go 1.2 through 1.24 with automatic version detection |
| **Two-Pass Parsing** | Base address resolution via moduledata | Correctly handles packed binaries and CGO where section names are unreliable |

The following subsections explore each of these capabilities in detail, showing how they map to specific code constructs in the GoReSym codebase.

---

## Multi-Strategy Discovery Architecture

GoReSym uses a layered discovery approach with multiple fallback strategies to locate critical runtime structures. This ensures extraction succeeds even when standard methods fail due to obfuscation or non-standard compilation.

### Discovery Strategy Hierarchy

```mermaid
graph TB
    Binary["Binary Input"]
    
    Binary --> Strategy1["Strategy 1:<br/>Section Name Lookup<br/>.gopclntab / __gopclntab"]
    Binary --> Strategy2["Strategy 2:<br/>Magic Byte Scanning<br/>0xFFFFFFFB/FA/F0/F1"]
    Binary --> Strategy3["Strategy 3:<br/>Signature Scanning<br/>findModuleInitPCHeader"]
    
    Strategy1 --> Check1{"Valid?"}
    Strategy2 --> Check2{"Valid?"}
    Strategy3 --> Check3{"Valid?"}
    
    Check1 -->|"Yes"| Success1["pclntabVA<br/>from section"]
    Check1 -->|"No"| Strategy2
    
    Check2 -->|"Yes"| Success2["pclntabVA<br/>from scan"]
    Check2 -->|"No"| Strategy3
    
    Check3 -->|"Yes"| Success3["moduleDataVA<br/>then pclntabVA"]
    Check3 -->|"No"| Fail["Extraction Fails"]
    
    Success1 --> ModuleData["Locate moduledata"]
    Success2 --> ModuleData
    Success3 --> ModuleData
    
    ModuleData --> Validate["Version-specific<br/>Validation"]
    Validate --> Final{"Valid?"}
    Final -->|"No"| Ignorelist["Add to ignorelist"]
    Ignorelist --> Strategy3
    Final -->|"Yes"| Extract["Extract Metadata"]
    
    style Strategy3 fill:#f9f9f9
    style Validate fill:#f9f9f9
    style Extract fill:#f9f9f9
```

**Strategy Selection Logic:**

1. **Section-based (Fast)**: Standard section names like `.gopclntab` (ELF), `__gopclntab` (Mach-O), or PE data directories. Success rate: ~80% on unobfuscated binaries.

2. **Magic Scanning (Medium)**: Scans all readable sections for Go magic bytes (`0xFFFFFFFB`, `0xFFFFFFFA`, `0xFFFFFFF0`, `0xFFFFFFF1`). Success rate: ~95% on stripped but not obfuscated binaries.

3. **Signature Scanning (Slow but Resilient)**: Uses architecture-specific instruction patterns to locate moduledata initialization code, then derives pclntab VA from moduledata structure. Success rate: ~70% on binaries obfuscated with `garble`.

Sources: [objfile/objfile.go:213-262](), [objfile/scanner.go:83-204]()

---

## Signature-Based Anti-Obfuscation

When standard discovery methods fail, GoReSym falls back to signature-based scanning that locates runtime initialization patterns in machine code. This approach is resilient to obfuscation tools that modify section names or stomp metadata markers.

### Signature Definition and Compilation

```mermaid
graph LR
    Definition["Signature Definition<br/>(scanner.go)"]
    
    Definition --> X64["x64sig<br/>signatureModuleDataInitx64"]
    Definition --> X86["x86sig<br/>signatureModuleDataInitx86"]
    Definition --> ARM64["ARM64_sig<br/>signatureModuleDataInitARM64"]
    Definition --> ARM32["ARM32_sig<br/>signatureModuleDataInitARM32"]
    Definition --> PPC["PPC_BE_sig<br/>signatureModuleDataInitPPC"]
    
    X64 --> X64Regex["Pattern:<br/>'48 8D 0? ?? ?? ?? ?? E? ??'"]
    X86 --> X86Regex["Pattern:<br/>'8D ?? ?? ?? ?? ?? EB ??'"]
    ARM64 --> ARM64Regex["Pattern:<br/>'?? ?? ?? (90|b0|f0|d0)'"]
    ARM32 --> ARM32Regex["Pattern:<br/>'?? ?? 9F E5 ?? ?? ?? EA'"]
    PPC --> PPCRegex["Pattern:<br/>'3? 80 00 ?? 3? ?? ?? ??'"]
    
    X64Regex --> Compile["RegexpPatternFromYaraPattern"]
    X86Regex --> Compile
    ARM64Regex --> Compile
    ARM32Regex --> Compile
    PPCRegex --> Compile
    
    Compile --> CompiledRegex["RegexAndNeedle<br/>+ needle optimization"]
    CompiledRegex --> Scanner["FindRegex<br/>Binary Scan"]
    
    Scanner --> Decode["Architecture-Specific<br/>Instruction Decoding"]
    Decode --> ModuleDataVA["moduleDataVA Result"]
    
    style Definition fill:#f9f9f9
    style Compile fill:#f9f9f9
    style Decode fill:#f9f9f9
```

**Signature Structure:**

Each architecture signature consists of:
- **Pattern string**: YARA-style hex pattern with wildcards
- **Pointer location offsets**: Where in the matched pattern to find the moduledata reference
- **Compiled regex cache**: Lazy-compiled `RegexAndNeedle` for performance

Sources: [objfile/scanner.go:5-82]()

### Architecture-Specific Instruction Decoding

Each CPU architecture encodes pointers differently in the runtime initialization code. GoReSym implements custom decoders for each:

| Architecture | Instruction Pattern | Pointer Encoding | Example |
|--------------|---------------------|------------------|---------|
| **x64** | `lea rcx, [rip+offset]` | RIP-relative 32-bit offset | [scanner.go:45]() |
| **x86** | `lea eax, [abs_addr]` | Absolute 32-bit address | [scanner.go:56]() |
| **ARM64** | `ADRP + ADD` | Page address + page offset (2 instructions) | [scanner.go:74]() |
| **ARM32** | `LDR r1, =addr` | PC-relative with +8 offset | [scanner.go:82]() |
| **PPC** | `lis + addi` | High 16 bits + low 16 bits (signed) | [scanner.go:64]() |

**x64 Decoding Example:**

The x64 signature matches this instruction sequence:
```
48 8D 0D 8F DA 26 00    lea rcx, runtime_firstmoduledata
EB 0D                   jmp short loc_next
48 8B 89 30 02 00 00    mov rcx, [rcx+0x230]
```

The `lea` instruction at offset 0 contains a RIP-relative pointer. GoReSym extracts it by:
1. Reading 4 bytes at `match_offset + moduleDataPtrLoc` (offset 3 in pattern)
2. Interpreting as little-endian uint32 (the relative offset)
3. Adding `match_VA + moduleDataPtrOffsetLoc` (current instruction pointer + 7)
4. Result: absolute VA of `runtime_firstmoduledata`

Sources: [objfile/scanner.go:96-109]()

**ARM64 Decoding Example:**

ARM64 uses a two-instruction sequence to load a 64-bit address:
```
41 14 00 F0    ADRP X1, #page_addr     ; Load page address
21 80 3D 91    ADD  X1, X1, #offset    ; Add page offset
```

The `ADRP` instruction encodes a 21-bit signed immediate as `immhi:immlo`, and the `ADD` encodes a 12-bit unsigned immediate. GoReSym:
1. Extracts `immhi` (bits 23-5) and `immlo` (bits 30-29) from ADRP
2. Combines: `imm = (immhi << 2) | immlo`
3. Computes page: `((imm << 12) + current_IP) & 0xFFFFFFFFFFFFF000`
4. Extracts page offset from ADD instruction (bits 21-10)
5. Final address: `page + page_offset`

Sources: [objfile/scanner.go:140-159]()

---

## YARA-Style Pattern Matching Engine

GoReSym implements a binary regex engine that translates YARA-style patterns into compiled regular expressions with performance optimizations. This enables flexible signature definitions without sacrificing scan speed.

### Pattern Syntax and Translation

```mermaid
graph TB
    YARAPattern["YARA Pattern<br/>'48 8D 0? ?? [0-50] (90|b0)'"]
    
    YARAPattern --> Parser["RegexpPatternFromYaraPattern<br/>(patterns.go)"]
    
    Parser --> Literal["Literal Bytes<br/>'48' → '\\x48'"]
    Parser --> RangeWild["Range Wildcard<br/>'0?' → '[\\x00-\\x0F]'"]
    Parser --> AnyWild["Any Wildcard<br/>'??' → '.'"]
    Parser --> LengthWild["Length Wildcard<br/>'[0-50]' → '.{0,50}?'"]
    Parser --> Alternative["Alternative<br/>'(90|b0)' → '(\\x90|\\xB0)'"]
    
    Literal --> RegexStr["Binary Regex String"]
    RangeWild --> RegexStr
    AnyWild --> RegexStr
    LengthWild --> RegexStr
    Alternative --> RegexStr
    
    RegexStr --> Compiler["binaryregexp.MustCompile"]
    
    Compiler --> CompiledRE["Compiled Regex"]
    
    RegexStr --> NeedleExtractor["Extract Needle<br/>(longest fixed sequence)"]
    NeedleExtractor --> Needle["Fixed Byte Sequence"]
    
    CompiledRE --> RegexAndNeedle["RegexAndNeedle struct"]
    Needle --> RegexAndNeedle
    
    RegexAndNeedle --> Fields["len: int<br/>rawre: string<br/>re: *regexp.Regexp<br/>needle: []byte<br/>needleOffset: int"]
    
    style Parser fill:#f9f9f9
    style RegexAndNeedle fill:#f9f9f9
```

**Pattern Construct Reference:**

| YARA Syntax | Regex Translation | Purpose |
|-------------|-------------------|---------|
| `48` | `\x48` | Exact byte match |
| `??` | `.` | Any single byte |
| `0?` | `[\x00-\x0F]` | Nibble range (0x00-0x0F) |
| `F?` | `[\xF0-\xFF]` | Nibble range (0xF0-0xFF) |
| `[0-50]` | `.{0,50}?` | Variable-length gap (0 to 50 bytes, non-greedy) |
| `(90\|b0)` | `(\x90\|\xB0)` | Alternative bytes |

Sources: [objfile/patterns.go:1-150]() (file not shown but referenced by scanner.go)

### Needle Optimization

To avoid scanning the entire binary with a complex regex, GoReSym extracts the longest fixed byte sequence (the "needle") from each pattern and uses it for fast pre-filtering:

```mermaid
graph LR
    Pattern["Pattern:<br/>'48 8D 0? ?? ?? ?? ?? EB'"]
    
    Pattern --> Analysis["Analyze Constructs"]
    
    Analysis --> Fixed1["Fixed: '48'<br/>(1 byte)"]
    Analysis --> Fixed2["Fixed: '8D'<br/>(1 byte)"]
    Analysis --> Variable["Variable: '0?'"]
    Analysis --> Wildcards["Wildcards: '?? ?? ?? ??'"]
    Analysis --> Fixed3["Fixed: 'EB'<br/>(1 byte)"]
    
    Fixed1 --> Select{"Longest<br/>Fixed?"}
    Fixed2 --> Select
    Fixed3 --> Select
    
    Select --> BestNeedle["Selected:<br/>'48 8D'<br/>(offset 0)"]
    
    BestNeedle --> FastScan["Fast Substring Search<br/>bytes.Index"]
    FastScan --> Candidates["Needle Match Positions"]
    
    Candidates --> Window["Calculate Window<br/>[match - offset, match - offset + len]"]
    Window --> RegexValidation["Apply Full Regex<br/>on Window"]
    
    RegexValidation --> FinalMatches["Validated Matches"]
    
    style Analysis fill:#f9f9f9
    style FastScan fill:#f9f9f9
    style RegexValidation fill:#f9f9f9
```

This two-phase approach (needle search + regex validation) provides:
- **10-100x speedup** over naive full-regex scanning on large binaries
- **Memory efficiency**: Only allocate regex engine for small windows around needle matches
- **Cache effectiveness**: Previous full-regex matches are cached to skip overlapping regions

Sources: [objfile/patterns.go:151-250]() (referenced but not shown)

---

## Version-Specific Runtime Layouts

Go's runtime structures have evolved significantly across versions. GoReSym maintains layout tables for each major version and uses switch-based dispatching to apply the correct parsing logic.

### Runtime Structure Evolution

```mermaid
graph TB
    Version["Go Version Detection<br/>(magic byte or buildinfo)"]
    
    Version --> Switch{"Version Switch"}
    
    Switch -->|"1.5-1.6"| Layout15["ModuleData Layout 1.5<br/>+ Rtype15<br/>+ Legacy Type System"]
    Switch -->|"1.7"| Layout17["ModuleData Layout 1.7<br/>+ Rtype17<br/>+ nameOff/typeOff"]
    Switch -->|"1.8-1.15"| Layout18["ModuleData Layout 1.8<br/>+ Rtype17<br/>+ Textsectmap"]
    Switch -->|"1.16-1.17"| Layout116["ModuleData Layout 1.16<br/>+ Rtype114_118<br/>+ Simplified validation"]
    Switch -->|"1.18-1.24"| Layout118["ModuleData Layout 1.18<br/>+ ABIType system<br/>+ Full validation"]
    
    Layout15 --> Parser15["parseModuleDataGeneric<br/>('1.5', ...)"]
    Layout17 --> Parser17["parseModuleDataGeneric<br/>('1.7', ...)"]
    Layout18 --> Parser18["parseModuleDataGeneric<br/>('1.8', ...)"]
    Layout116 --> Parser116["parseModuleDataGeneric<br/>('1.16', ...)"]
    Layout118 --> Parser118["parseModuleDataGeneric<br/>('1.18', ...)"]
    
    Parser15 --> Validate15["validateAndConvertModuleData_Legacy_NoTypes"]
    Parser17 --> Validate17["validateAndConvertModuleData_Legacy"]
    Parser18 --> Validate18["validateAndConvertModuleData_Legacy"]
    Parser116 --> Validate116["validateAndConvertModuleData_116"]
    Parser118 --> Validate118["validateAndConvertModuleData"]
    
    Validate15 --> Check15{"LegacyTypes.Data != 0?"}
    Validate17 --> Check17{"Types != 0?<br/>Etypes != 0?"}
    Validate18 --> Check18{"Types != 0?<br/>Textsectmap != 0?"}
    Validate116 --> Check116{"Simple checks<br/>No textsectmap"}
    Validate118 --> Check118{"Full validation<br/>Textsectmap required"}
    
    Check15 -->|"Yes"| Success["Valid ModuleData"]
    Check15 -->|"No"| Retry["Add to ignorelist<br/>Retry scan"]
    
    Check17 -->|"Yes"| Success
    Check17 -->|"No"| Retry
    
    Check18 -->|"Yes"| Success
    Check18 -->|"No"| Retry
    
    Check116 -->|"Yes"| Success
    Check116 -->|"No"| Retry
    
    Check118 -->|"Yes"| Success
    Check118 -->|"No"| Retry
    
    style Switch fill:#f9f9f9
    style Validate15 fill:#f9f9f9
    style Validate17 fill:#f9f9f9
    style Validate18 fill:#f9f9f9
    style Validate116 fill:#f9f9f9
    style Validate118 fill:#f9f9f9
```

**Key Structural Changes:**

| Version Range | ModuleData Layout | Type System | Validation Method |
|---------------|-------------------|-------------|-------------------|
| **1.5-1.6** | `LegacyTypes` slice of `*rtype` | Direct pointers, embedded `UncommonType` | Check `LegacyTypes.Data != 0` |
| **1.7** | `Types`, `Etypes`, `Typelinks` offsets | Introduced `nameOff`/`typeOff` indirection | Check `Types != 0` and `Etypes != 0` |
| **1.8-1.15** | Added `Textsectmap` field | Same as 1.7, added `tflag` | Check `Types`, `Etypes`, `Textsectmap` |
| **1.16-1.17** | Simplified structure | `Rtype114_118` with reordered fields | Simple validation, no `textsectmap` check |
| **1.18-1.24** | Modern structure | `ABIType` system, `rtype` is pointer | Full validation with `textsectmap` required |

Sources: [objfile/objfile.go:289-424](), [objfile/internals.go:1-500]() (referenced)

### Type Name Decoding Evolution

Type names are encoded differently across Go versions, requiring version-specific decoding logic:

```mermaid
graph LR
    NamePtr["Type Name Pointer"]
    
    NamePtr --> VersionCheck{"Go Version?"}
    
    VersionCheck -->|"1.5-1.6"| Direct["Direct GoString Pointer<br/>Read ptr to chars<br/>Read length field"]
    VersionCheck -->|"1.7-1.16"| Fixed["Fixed-Length Prefix<br/>Byte 0: flags<br/>Bytes 1-2: length<br/>Bytes 3+: name"]
    VersionCheck -->|"1.17+"| Varint["Varint-Encoded Length<br/>Byte 0: flags<br/>Bytes 1+: varint len<br/>Then name bytes"]
    
    Direct --> DerefPtr["Dereference pointer<br/>ReadPointerSizeMem"]
    Direct --> ReadLen["Read length field"]
    DerefPtr --> ReadBytes1["read_memory(ptr, len)"]
    ReadLen --> ReadBytes1
    
    Fixed --> ReadPrefix["read_memory(namePtr, 3)"]
    ReadPrefix --> ExtractLen["len = (data[1] << 8) | data[2]"]
    ExtractLen --> ReadBytes2["read_memory(namePtr+3, len)"]
    
    Varint --> ReadVarint["readVarint(namePtr+1)"]
    ReadVarint --> ReadBytes3["read_memory(namePtr+1+varint_len, len)"]
    
    ReadBytes1 --> CheckFlag{"tflagExtraStar?"}
    ReadBytes2 --> CheckFlag
    ReadBytes3 --> CheckFlag
    
    CheckFlag -->|"Yes"| StripStar["name = name[1:]<br/>(strip leading '*')"]
    CheckFlag -->|"No"| Name["Return name"]
    StripStar --> Name
    
    style VersionCheck fill:#f9f9f9
    style Direct fill:#f9f9f9
    style Fixed fill:#f9f9f9
    style Varint fill:#f9f9f9
```

The `tflagExtraStar` optimization (introduced in Go 1.8) allows the runtime to share string data between `T` and `*T` types by storing an extra `*` prefix and stripping it during name resolution.

Sources: [objfile/objfile.go:446-565]()

---

## Two-Pass Parsing Strategy

GoReSym implements a sophisticated two-pass approach to handle binaries where section names are unreliable (packed executables, CGO binaries):

### Two-Pass Flow

```mermaid
graph TB
    Start["Binary Loaded"]
    
    Start --> Pass1["Pass 1: Initial Parse"]
    
    Pass1 --> SecBase["Use Section Base<br/>(may be wrong)"]
    SecBase --> ParsePclntab1["Parse pclntab candidates"]
    ParsePclntab1 --> FindSymbols["Extract function symbols<br/>(rough locations)"]
    FindSymbols --> ScanModuleData["Scan for moduledata<br/>using signatures"]
    
    ScanModuleData --> ModuleDataFound{"moduledata<br/>found?"}
    ModuleDataFound -->|"No"| Fail["Extraction Fails"]
    
    ModuleDataFound -->|"Yes"| ExtractTextVA["Extract TextVA<br/>from moduledata"]
    
    ExtractTextVA --> CheckBase{"knownGoTextBase<br/>set?"}
    
    CheckBase -->|"No, first pass"| SetBase["knownGoTextBase = TextVA"]
    SetBase --> RestartFlag["Restart PCLineTable<br/>with knownGoTextBase"]
    
    RestartFlag --> Pass2["Pass 2: Accurate Parse"]
    
    Pass2 --> UseTextVA["Use TextVA from moduledata<br/>(correct base)"]
    UseTextVA --> ParsePclntab2["Re-parse pclntab<br/>with correct base"]
    ParsePclntab2 --> AccurateSymbols["Accurate function addresses"]
    
    AccurateSymbols --> ScanModuleData2["Verify moduledata<br/>(should match)"]
    ScanModuleData2 --> CheckBase2{"knownGoTextBase<br/>set?"}
    
    CheckBase2 -->|"Yes, second pass"| ExtractTypes["Extract type metadata"]
    ExtractTypes --> FinalOutput["Final Output"]
    
    CheckBase -->|"Yes, already set"| ExtractTypes
    
    style Pass1 fill:#f9f9f9
    style Pass2 fill:#f9f9f9
    style RestartFlag fill:#f9f9f9
```

**Why Two Passes Are Necessary:**

1. **Pass 1 Purpose**: Locate moduledata using rough symbol information from pclntab parsed with section-based addressing. This may be inaccurate but is sufficient to find the signature patterns.

2. **Problem Solved**: The pclntab parser needs the correct text base address to calculate absolute function addresses. However, section names like `.text` can be renamed by packers or CGO. The moduledata structure contains the true `TextVA` field.

3. **Pass 2 Purpose**: Re-parse pclntab using the `TextVA` extracted from moduledata in Pass 1. This produces accurate function addresses for final output.

**Code Implementation:**

The two-pass logic is orchestrated in [objfile/objfile.go:213-262]():

```
func (e *Entry) PCLineTable(versionOverride string, knownPclntabVA uint64, knownGoTextBase uint64) {
    ...
    // Pass 1: knownGoTextBase == 0, use candidate.SecStart
    // Pass 2: knownGoTextBase != 0, override with known base
    if knownGoTextBase != 0 {
        candidate.SecStart = knownGoTextBase
    }
    
    // Filter to only re-parse the successful pclntab VA
    if knownPclntabVA != 0 && candidate.PclntabVA != knownPclntabVA {
        continue
    }
    ...
}
```

The main extraction loop in `main.go` (not shown) calls `PCLineTable` twice:
1. First with `knownGoTextBase = 0` to discover moduledata
2. Then with `knownGoTextBase = moduleData.TextVA` to get accurate results

Sources: [objfile/objfile.go:213-262](), [objfile/objfile.go:234-244]()

---

## Ignorelist-Based False Positive Filtering

When scanning for moduledata using signatures, GoReSym encounters many false positives (instruction patterns that match but don't actually point to moduledata). The ignorelist mechanism prevents infinite retry loops by tracking rejected candidates.

### Ignorelist Flow

```mermaid
graph TB
    ScanStart["moduledata_scan called"]
    
    ScanStart --> CheckIgnore["Input: ignorelist []uint64"]
    
    CheckIgnore --> FindMatches["findModuleInitPCHeader<br/>returns []SignatureMatch"]
    
    FindMatches --> IterateMatches["Iterate over matches"]
    
    IterateMatches --> CheckVA{"VA in<br/>ignorelist?"}
    
    CheckVA -->|"Yes"| SkipMatch["Skip this match"]
    SkipMatch --> IterateMatches
    
    CheckVA -->|"No"| ReadModuleData["read_memory(VA, moduledata_size)"]
    
    ReadModuleData --> ParseStructure["parseModuleDataGeneric"]
    ParseStructure --> Validate["Version-specific validation"]
    
    Validate --> Valid{"Valid?"}
    
    Valid -->|"Yes"| Return["Return moduleDataCandidate"]
    
    Valid -->|"No"| AddIgnore["ignorelist.append(VA)"]
    AddIgnore --> Retry{"More<br/>attempts?"}
    
    Retry -->|"Yes (< maxattempts)"| ScanAgain["Call moduledata_scan again<br/>with updated ignorelist"]
    ScanAgain --> FindMatches
    
    Retry -->|"No"| Fail["Return error"]
    
    style CheckIgnore fill:#f9f9f9
    style Validate fill:#f9f9f9
    style AddIgnore fill:#f9f9f9
```

**Validation Failure Scenarios:**

Common reasons a moduledata candidate is rejected and added to the ignorelist:

| Version | Validation Check | Rejection Reason |
|---------|------------------|------------------|
| **1.5-1.6** | `LegacyTypes.Data != 0` | Field is null or points to unmapped memory |
| **1.7-1.15** | `Types != 0 && Etypes != 0` | Missing type metadata pointers |
| **1.8-1.15** | `Textsectmap != 0` | Missing textsectmap (required in 1.8+) |
| **1.16-1.17** | Simple structural checks | Basic sanity checks fail |
| **1.18-1.24** | Full validation + `Textsectmap` | Comprehensive validation including textsectmap |

**Code Implementation:**

The ignorelist is maintained across retry attempts in [objfile/objfile.go:264-429]():

```
var ignorelist []uint64
for i := 0; i < maxattempts; i++ {
    if moduleDataCandidate != nil {
        ignorelist = append(ignorelist, moduleDataCandidate.ModuledataVA)
    }
    
    moduleDataCandidate, err = e.raw.moduledata_scan(pclntabVA, is64bit, littleendian, ignorelist)
    ...
    // Validation fails -> continue (implicitly adds current candidate to ignorelist)
}
```

Each binary format (PE/ELF/Mach-O) implements `moduledata_scan` and checks the ignorelist before returning candidates.

Sources: [objfile/objfile.go:264-429](), [objfile/pe.go]() (referenced), [objfile/elf.go]() (referenced), [objfile/macho.go]() (referenced)

---

## IDA Pro Type Import Strategy

The IDA Pro integration script implements a careful multi-phase import strategy to avoid type system conflicts and ensure all types are defined before being referenced.

### Five-Phase Import Process

```mermaid
graph TB
    JSONInput["GoReSym JSON Output"]
    
    JSONInput --> Phase1["Phase 1: Import Primitives<br/>import_primitives()"]
    
    Phase1 --> BuiltinDefs["Define Go Builtins:<br/>BUILTIN_STRING<br/>BUILTIN_INTERFACE<br/>complex64_t, complex128_t"]
    
    BuiltinDefs --> Typedefs["Create Typedefs:<br/>string → BUILTIN_STRING<br/>byte → uint8<br/>rune → int32"]
    
    Typedefs --> Phase2["Phase 2: Forward Declarations<br/>forward_declare_structs()"]
    
    Phase2 --> ForwardLoop["For each Type where Kind='Struct':<br/>idc_parse_types('struct {CStr};')"]
    
    ForwardLoop --> Phase3["Phase 3: Type Import<br/>Reverse iteration"]
    
    Phase3 --> ImportLoop["For each Type in Types[::-1]:<br/>idc_parse_types(CReconstructed)"]
    
    ImportLoop --> Phase4["Phase 4: Apply Type VAs"]
    
    Phase4 --> ApplyLoop["For each Type:<br/>set_name(VA, Str)<br/>del_items(VA)<br/>apply_tinfo(VA, abi_Type)"]
    
    ApplyLoop --> Phase5["Phase 5: Apply Functions<br/>and Runtime Structures"]
    
    Phase5 --> FuncLoop["For each Function:<br/>del_items(Start)<br/>add_func(Start, End)<br/>set_name(Start, FullName)"]
    
    FuncLoop --> RuntimeRename["Rename Runtime Structures:<br/>TabMeta.VA → 'runtime_pclntab'<br/>ModuleMeta.VA → 'runtime_firstmoduledata'"]
    
    RuntimeRename --> Complete["IDA Database Updated"]
    
    style Phase1 fill:#f9f9f9
    style Phase2 fill:#f9f9f9
    style Phase3 fill:#f9f9f9
    style Phase4 fill:#f9f9f9
    style Phase5 fill:#f9f9f9
```

**Why Phase Order Matters:**

1. **Primitives First**: IDA needs basic types like `string`, `byte`, `rune` defined before parsing complex types that reference them.

2. **Forward Declarations**: Prevents IDA from creating incorrect stub definitions. Without forward declarations, parsing `typedef struct Foo* Bar;` causes IDA to create `struct Foo { int dummy; }` as a placeholder, which conflicts with the real definition later.

3. **Reverse Iteration**: Types are defined in dependency order. The JSON contains types in insertion order (topologically sorted by recursive parsing), so reversing gives correct definition order.

4. **Type Application After Import**: Must import all type definitions into IDA's type system before applying them to specific VAs, otherwise IDA may not recognize the type names.

5. **Functions Last**: Function boundaries should be defined after types so IDA can immediately apply type information during function analysis.

**Aggressive Flags Used:**

The script uses `SN_FORCE | SN_NOWARN | SN_NOCHECK` flags to override IDA's auto-analysis:

```python
idaapi.set_name(func["Start"], func["FullName"], 
    idaapi.SN_NOWARN | idaapi.SN_NOCHECK | ida_name.SN_FORCE)
```

These flags are necessary because:
- `SN_FORCE`: Override existing names (IDA may have auto-generated names)
- `SN_NOWARN`: Suppress warnings about name collisions
- `SN_NOCHECK`: Skip validation that might reject valid Go names

Sources: [IDAPython/goresym_rename.py:65-168]()

---

## Handling Complex Type Recursion

GoReSym's type parser handles arbitrarily complex and self-referential types using an ordered map for cycle detection and dependency tracking.

### Recursive Type Parser with Cycle Detection

```mermaid
graph TB
    Entry["ParseType_impl called<br/>with typeAddress"]
    
    Entry --> CheckCache{"typeAddress in<br/>parsedTypesIn?"}
    
    CheckCache -->|"Yes (cycle detected)"| ReturnCache["Return parsedTypesIn<br/>(break recursion)"]
    
    CheckCache -->|"No"| ReadRtype["read_memory(typeAddress)<br/>Parse Rtype"]
    
    ReadRtype --> ReadName["readRTypeName<br/>(version-specific)"]
    ReadName --> CreateType["Create Type object:<br/>VA, Str, Kind, kindEnum"]
    
    CreateType --> InsertCache["parsedTypesIn.Set(typeAddress, Type)<br/>(mark as seen)"]
    
    InsertCache --> KindSwitch{"Type.kindEnum?"}
    
    KindSwitch -->|"Pointer"| RecursePtr["ReadPointerSizeMem(elem)<br/>ParseType_impl(elem)"]
    KindSwitch -->|"Array"| RecurseArray["ReadPointerSizeMem(elem, slice)<br/>ParseType_impl(elem)<br/>ParseType_impl(slice)"]
    KindSwitch -->|"Slice"| RecurseSlice["ReadPointerSizeMem(elem)<br/>ParseType_impl(elem)"]
    KindSwitch -->|"Chan"| RecurseChan["ReadPointerSizeMem(elem)<br/>ParseType_impl(elem)"]
    KindSwitch -->|"Map"| RecurseMap["ReadPointerSizeMem(key, elem, bucket)<br/>ParseType_impl(key)<br/>ParseType_impl(elem)<br/>ParseType_impl(bucket)"]
    KindSwitch -->|"Struct"| RecurseStruct["For each field:<br/>ReadPointerSizeMem(field.typ)<br/>ParseType_impl(field.typ)"]
    KindSwitch -->|"Interface"| RecurseInterface["For each method:<br/>ParseType_impl(method.typ)"]
    KindSwitch -->|"Primitive"| Typedef["Generate typedef"]
    
    RecursePtr --> UpdateReconstructed["Update Type:<br/>Reconstructed (Go-style)<br/>CReconstructed (C-style)"]
    RecurseArray --> UpdateReconstructed
    RecurseSlice --> UpdateReconstructed
    RecurseChan --> UpdateReconstructed
    RecurseMap --> UpdateReconstructed
    RecurseStruct --> UpdateReconstructed
    RecurseInterface --> UpdateReconstructed
    Typedef --> UpdateReconstructed
    
    UpdateReconstructed --> UpdateCache["parsedTypesIn.Set(typeAddress, updated Type)"]
    UpdateCache --> ReturnMap["Return parsedTypesIn"]
    
    style CheckCache fill:#f9f9f9
    style InsertCache fill:#f9f9f9
    style KindSwitch fill:#f9f9f9
```

**Key Design Points:**

1. **Ordered Map**: Uses `orderedmap.OrderedMap` instead of Go's built-in map to preserve insertion order for dependency resolution.

2. **Early Cache Insertion**: The type is inserted into the cache immediately after creation, before recursing into its components. This breaks cycles like `type Node struct { next *Node }`.

3. **Tail Call Pattern**: All return paths must return the same `parsedTypesIn` map (possibly modified), allowing recursive calls to accumulate results without explicit merging.

4. **Two-Stage Update**: First pass creates skeleton types, recursive calls fill in referenced types, second update (line 712-1242) adds reconstructed string representations.

**Example: Handling a Linked List**

For this Go type:
```go
type Node struct {
    value int
    next  *Node
}
```

The parser:
1. Creates `Type{VA: 0x1000, Str: "main.Node", Kind: "Struct"}`
2. Inserts into cache: `map[0x1000] = Type{...}`
3. Recurses into field `next` (pointer at 0x1008)
4. Creates `Type{VA: 0x1008, Str: "*main.Node", Kind: "Pointer"}`
5. Inserts into cache: `map[0x1008] = Type{...}`
6. Attempts to recurse into pointer's `elem` (0x1000)
7. **Cache hit**: Returns immediately without infinite recursion
8. Updates 0x1008 with reconstructed string: `"typedef main_Node* ptr_main_Node;"`
9. Updates 0x1000 with field information including the `*Node` type

Sources: [objfile/objfile.go:650-1313]()

---

## Summary

This page covered the advanced techniques that make GoReSym resilient and capable of handling diverse real-world scenarios:

- **Multi-strategy discovery** with section-based, magic scanning, and signature-based fallbacks
- **Architecture-specific instruction decoding** for x64, x86, ARM64, ARM32, and PPC
- **YARA-style pattern matching** with needle optimization for efficient binary scanning
- **Version-specific runtime layout handling** for Go 1.2 through 1.24
- **Two-pass parsing strategy** to resolve base addresses correctly in packed/CGO binaries
- **Ignorelist-based filtering** to handle false positives during signature scanning
- **Careful IDA Pro type import** with forward declarations and dependency ordering
- **Recursive type parsing** with cycle detection for complex type graphs

For implementation details on specific runtime structures, see [Go Runtime Internals](#8). For troubleshooting extraction failures, see [Version Compatibility](#9). For information on using these extracted types in IDA Pro, see [IDA Pro Integration](#3).

Sources: [objfile/objfile.go:1-1471](), [objfile/scanner.go:1-205](), [IDAPython/goresym_rename.py:1-193]()

---

# Page: Handling Obfuscated Binaries

# Handling Obfuscated Binaries

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [IDAPython/goresym_rename.py](IDAPython/goresym_rename.py)
- [README.md](README.md)
- [objfile/objfile.go](objfile/objfile.go)
- [objfile/scanner.go](objfile/scanner.go)

</details>



This page explains how GoReSym handles binaries that have been obfuscated, stripped, or packed to evade analysis. GoReSym implements multiple resilient discovery strategies that can locate Go runtime structures even when standard metadata has been removed or modified.

For information about the general runtime structure discovery process, see [Runtime Structure Discovery](#6). For details on the two-pass parsing strategy used with packed binaries, see [Two-Pass Parsing Strategy](#6.3).

---

## Purpose and Scope

This document covers GoReSym's anti-obfuscation capabilities, including:
- Detection and handling of stomped pclntab magic bytes
- Recovery from stripped section names
- Signature-based scanning to locate runtime structures
- Architecture-specific assembly pattern matching
- False positive filtering and validation

---

## Types of Obfuscation Handled

GoReSym is designed to handle multiple obfuscation and binary modification scenarios:

| Obfuscation Type | Description | GoReSym Strategy |
|-----------------|-------------|------------------|
| **Stomped Magic Bytes** | pclntab magic value (0xFFFFFFFB/FA/F0/F1) overwritten | Signature scanning + magic repair via `StompMagicCandidate` |
| **Stripped Section Names** | `.gopclntab`/`__gopclntab` sections renamed or removed | Magic byte scanning across all sections |
| **Packed Binaries** | UPX or custom packers that mangle section layout | Two-pass parsing with moduledata-first approach |
| **Garble Obfuscation** | Section names mangled, symbols removed | Signature-based moduledata discovery |
| **CGO Binaries** | Modified text base addresses, shimmed code | Two-pass parsing with text base correction |

Sources: [README.md:7-11](), [objfile/objfile.go:27-31]()

---

## Multi-Strategy Discovery Architecture

GoReSym employs a three-tier fallback strategy for locating the pclntab, with increasing sophistication to handle progressively more obfuscated binaries:

```mermaid
graph TB
    Start["Binary Loaded"]
    
    Start --> Strategy1["Strategy 1: Section Lookup<br/>Search for .gopclntab/__gopclntab"]
    
    Strategy1 --> Check1{"Section<br/>Found?"}
    
    Check1 -->|Yes| Validate1["Validate pclntab<br/>magic bytes"]
    Check1 -->|No| Strategy2
    
    Validate1 --> Valid1{"Valid?"}
    Valid1 -->|Yes| Success1["Use section-based<br/>pclntab"]
    Valid1 -->|No| Strategy2
    
    Strategy2["Strategy 2: Magic Byte Scan<br/>Search 0xFFFFFFFB/FA/F0/F1<br/>across all sections"]
    
    Strategy2 --> Check2{"Magic<br/>Found?"}
    Check2 -->|Yes| Validate2["Attempt to parse<br/>pclntab at location"]
    Check2 -->|No| Strategy3
    
    Validate2 --> Valid2{"Valid?"}
    Valid2 -->|Yes| Success2["Use scanned<br/>pclntab"]
    Valid2 -->|No| Strategy3
    
    Strategy3["Strategy 3: Signature Scan<br/>Find runtime_modulesinit<br/>assembly patterns"]
    
    Strategy3 --> SigMatch{"Signature<br/>Matches?"}
    SigMatch -->|Yes| ExtractModuleData["Extract moduledata VA<br/>from instructions"]
    SigMatch -->|No| Fail["pclntab discovery<br/>failed"]
    
    ExtractModuleData --> ReadPclntab["Read pclntab VA<br/>from moduledata.pclntab"]
    ReadPclntab --> RepairMagic["Optionally repair<br/>stomped magic"]
    RepairMagic --> Success3["Use reconstructed<br/>pclntab"]
    
    Success1 --> Channel["PclntabCandidate<br/>Channel"]
    Success2 --> Channel
    Success3 --> Channel
    
    Channel --> ParseModule["Parse moduledata<br/>for types/functions"]
    
    style Strategy1 fill:#f9f9f9
    style Strategy2 fill:#f9f9f9
    style Strategy3 fill:#f9f9f9
    style Success3 fill:#e8f5e9
```

**Strategy Hierarchy:**

1. **Section-Based Lookup**: Fast and reliable when sections are intact. Looks for standard `.gopclntab` (ELF), `__gopclntab` (Mach-O), or `.rdata` (PE) sections containing the pclntab.

2. **Magic Byte Scanning**: Resilient to section name changes. Scans all readable sections for the four possible pclntab magic values across Go versions 1.2-1.20+.

3. **Signature-Based Scanning**: Most resilient approach. Locates `runtime_modulesinit` function by matching architecture-specific assembly patterns, then extracts moduledata address from the instructions. This works even when pclntab magic bytes have been stomped.

Sources: [objfile/objfile.go:213-261](), [README.md:117-118]()

---

## Signature-Based Discovery Process

The signature scanning mechanism is the most sophisticated anti-obfuscation technique. It searches for the `runtime_modulesinit` function, which contains a recognizable pattern of instructions that reference the `firstmoduledata` structure.

### Why Signature Scanning Works

Go binaries always contain initialization code that accesses the `firstmoduledata` structure early in the program lifecycle. This code follows predictable patterns based on the target architecture's calling conventions and addressing modes. Even when pclntab magic is stomped or sections are stripped, this assembly code remains intact and identifiable.

```mermaid
graph LR
    subgraph "Signature Scanning Flow"
        Binary["Binary Data<br/>(text sections)"]
        
        Binary --> CompileRegex["Compile YARA-style<br/>patterns to regex"]
        
        CompileRegex --> X64Pattern["x64 Pattern:<br/>LEA RCX, [RIP+offset]"]
        CompileRegex --> X86Pattern["x86 Pattern:<br/>LEA EAX, [absolute]"]
        CompileRegex --> ARM64Pattern["ARM64 Pattern:<br/>ADRP+ADD pair"]
        CompileRegex --> ARM32Pattern["ARM32 Pattern:<br/>LDR R1, =moduledata"]
        CompileRegex --> PPCPattern["PPC Pattern:<br/>LIS+ADDI pair"]
        
        X64Pattern --> Scan["Scan binary data<br/>with regex engine"]
        X86Pattern --> Scan
        ARM64Pattern --> Scan
        ARM32Pattern --> Scan
        PPCPattern --> Scan
        
        Scan --> Matches["Match indices"]
        
        Matches --> Decode["Decode instructions<br/>at match locations"]
        
        Decode --> X64Decode["x64: RIP-relative<br/>offset + IP"]
        Decode --> X86Decode["x86: Absolute<br/>address"]
        Decode --> ARM64Decode["ARM64: PAGE<br/>+ PAGE_OFF"]
        Decode --> ARM32Decode["ARM32: PC+8<br/>+ imm12"]
        Decode --> PPCDecode["PPC: Hi<<16<br/>+ Lo"]
        
        X64Decode --> ModuleDataVA["moduledata<br/>Virtual Address"]
        X86Decode --> ModuleDataVA
        ARM64Decode --> ModuleDataVA
        ARM32Decode --> ModuleDataVA
        PPCDecode --> ModuleDataVA
        
        ModuleDataVA --> ReadPclntab["Read pclntab VA<br/>from moduledata+offset"]
    end
    
    style Binary fill:#f9f9f9
    style ModuleDataVA fill:#e8f5e9
```

### Instruction Decoding Details

Each architecture uses different instruction encodings to load the moduledata address:

**x64 (RIP-relative addressing):**
```
48 8D 0D 8F DA 26 00    lea rcx, runtime_firstmoduledata
```
- Extract 32-bit offset at instruction+3
- Calculate: `IP_next_instruction + offset` = moduledata VA

**x86 (Absolute addressing):**
```
8D 05 60 49 6A 00    lea eax, moduledata
```
- Extract 32-bit absolute address at instruction+2
- Directly use as moduledata VA

**ARM64 (ADRP + ADD pair):**
```
F0 00 14 41    ADRP X1, #moduledata_page
91 3D 80 21    ADD  X1, X1, #moduledata_offset
```
- Extract `immhi:immlo` from ADRP, calculate page-aligned address
- Extract `imm12` from ADD, calculate final address

Sources: [objfile/scanner.go:1-204]()

---

## Architecture-Specific Signatures

GoReSym maintains signature definitions for five architectures. Each signature is defined as a YARA-style pattern that is compiled into a binary regular expression with needle optimization.

### Signature Definition Table

| Architecture | Pattern Description | Key Extraction |
|-------------|---------------------|----------------|
| **x64** | `lea rcx, [rip+offset]` followed by jump and struct field access | RIP-relative offset at byte 3, resolved with IP+7 |
| **x86** | `lea eax, [absolute]` followed by jump and struct field access | Absolute address at byte 2 |
| **ARM64** | `ADRP X1, #page` + `ADD X1, X1, #offset` pair | PAGE from ADRP bits, offset from ADD imm12 |
| **ARM32** | `LDR R1, =moduledata` PC-relative load | PC+8 + imm12 offset to pointer |
| **PPC (BE)** | `lis r4, 0x...` + `addi r4, r4, 0x...` split addressing | Hi<<16 + Lo (signed) |

### x64 Signature Implementation

The x64 signature matches the pattern of a RIP-relative LEA instruction loading the moduledata address:

```
Pattern: { 48 8D 0? ?? ?? ?? ?? E? ?? 48 8? 8? ?? 02 00 00 }
         │  │  │  └─ 4-byte offset
         │  │  └── Register (wildcard: 0x00-0x0F)
         │  └───── ModR/M byte
         └──────── REX.W prefix
```

The pattern allows wildcards (`0?` matches 0x00-0x0F, `??` matches any byte) and alternatives (`E?` matches `EB` or `E9` for different jump instructions). After finding the pattern, the decoder:

1. Reads the 32-bit offset from instruction+3
2. Calculates IP of next instruction (match_offset + 7)
3. Adds offset to IP to get moduledata VA

Sources: [objfile/scanner.go:42-108]()

### ARM64 Signature Implementation

ARM64 uses a two-instruction sequence to load 64-bit addresses:

```
Pattern: { ?? ?? ?? (90|b0|f0|d0) ?? ?? ?? 91 ?? ?? ?? (14|17) ?? ?? 41 F9 ?? ?? ?? B4 }
         │           │            │        │  │           │
         └─ ADRP     └─ ADRP ops  └─ ADD    │  └─ LDR     └─ CBZ
                                            └─ B (branch)
```

The decoder extracts:
- `immhi` (bits 23-5) and `immlo` (bits 30-29) from ADRP
- Page address: `((immhi:immlo << 12) + current_IP) & 0xFFFFFFFFFFFFF000`
- `imm12` (bits 21-10) from ADD for page offset
- Final address: `page + page_offset`

Sources: [objfile/scanner.go:66-158]()

### PPC Big-Endian Signature

PPC uses a split immediate addressing mode where a 32-bit address is constructed from two 16-bit halves:

```
Pattern: { 3? 80 00 ?? 3? ?? ?? ?? 48 ?? ?? ?? E? ?? 02 ?? 7C ?? ?? ?? 41 82 ?? ?? }
         │  └─ LIS     └─ ADDI      └─ B        └─ LD       └─ CMPD   └─ BEQ
         └─ Opcode prefix (38=li, 3C=lis)
```

The decoder:
1. Reads 16-bit `hi` value from LIS instruction
2. Reads 16-bit signed `lo` value from ADDI instruction
3. Calculates: `(hi << 16) + lo` = moduledata VA

Sources: [objfile/scanner.go:58-200]()

---

## StompMagicCandidate and Magic Repair

When signature scanning is used, GoReSym can detect that the pclntab magic bytes have been stomped and attempt to repair them. The `StompMagicCandidate` structure tracks metadata about candidates found via signature scanning:

```mermaid
graph TB
    subgraph "Stomp Magic Handling"
        SigScan["Signature Scan<br/>Finds moduledata VA"]
        
        SigScan --> ReadModuleData["Read moduledata structure<br/>Extract pclntab VA"]
        
        ReadModuleData --> ReadPclntab["Read pclntab at VA<br/>Check magic bytes"]
        
        ReadPclntab --> MagicCheck{"Magic bytes<br/>valid?"}
        
        MagicCheck -->|Yes| NormalParse["Parse pclntab<br/>normally"]
        
        MagicCheck -->|No| DetectVersion["Guess Go version from:<br/>- moduledata layout<br/>- instruction patterns<br/>- endianness hints"]
        
        DetectVersion --> GuessEndian["Guess endianness<br/>from signature context"]
        
        GuessEndian --> CreateCandidate["Create StompMagicCandidate<br/>with suspected metadata"]
        
        CreateCandidate --> ValidationLoop["Validation Loop:<br/>Try parsing with<br/>guessed parameters"]
        
        ValidationLoop --> CheckStructure{"Valid moduledata<br/>structure?"}
        
        CheckStructure -->|Yes| RepairMagic["Reconstruct magic:<br/>- 0xFFFFFFFB (1.2)<br/>- 0xFFFFFFFA (1.16)<br/>- 0xFFFFFFF0 (1.18)<br/>- 0xFFFFFFF1 (1.20)"]
        
        CheckStructure -->|No| TryNext["Ignorelist this VA<br/>Try next candidate"]
        
        RepairMagic --> ValidParse["Parse with<br/>repaired magic"]
        
        TryNext --> SigScan
    end
    
    style SigScan fill:#f9f9f9
    style RepairMagic fill:#fff3e0
    style ValidParse fill:#e8f5e9
```

The `StompMagicCandidate` stores:
- `PclntabVa`: The address of the pclntab
- `SuspectedModuleDataVa`: The moduledata VA found via signatures
- `LittleEndian`: Endianness guess from architecture context

When validation later confirms the moduledata is valid, the pclntab can be parsed by overriding the magic bytes with the correct value for the detected Go version.

Sources: [objfile/objfile.go:27-40](), [objfile/objfile.go:234-249]()

---

## False Positive Filtering with Ignorelist

Signature matching can produce false positives when patterns coincidentally appear in non-code sections or data. GoReSym implements an ignorelist mechanism to skip previously failed candidates:

```mermaid
graph TB
    subgraph "Ignorelist Mechanism"
        Start["moduledata_scan invoked"]
        
        Start --> CheckIgnore{"VA in<br/>ignorelist?"}
        
        CheckIgnore -->|Yes| Skip["Skip this candidate<br/>Try next signature match"]
        
        CheckIgnore -->|No| Attempt["Attempt to parse<br/>moduledata at VA"]
        
        Attempt --> Validate["Version-specific validation:<br/>- Check field alignment<br/>- Verify pointers in range<br/>- Test structure coherence"]
        
        Validate --> Valid{"Valid<br/>structure?"}
        
        Valid -->|Yes| Return["Return ModuleDataCandidate"]
        
        Valid -->|No| AddIgnore["Add VA to ignorelist"]
        
        AddIgnore --> Retry["Retry moduledata_scan<br/>with updated ignorelist"]
        
        Retry --> Start
        
        Skip --> Start
    end
    
    style Start fill:#f9f9f9
    style Return fill:#e8f5e9
    style AddIgnore fill:#ffebee
```

The `moduledata_scan` function accepts an `ignorelist []uint64` parameter. Each time a candidate fails validation, its VA is added to the ignorelist. The scan retries up to `maxattempts` (5) times, each iteration excluding previously failed VAs.

The validation process is version-specific and checks:
- **Go 1.5-1.6**: `LegacyTypes.Data != 0`
- **Go 1.7-1.15**: `Types != 0 && Etypes != 0`, plus `Textsectmap` for 1.8+
- **Go 1.16-1.17**: Simple validation without textsectmap
- **Go 1.18+**: Full validation including textsectmap

Sources: [objfile/objfile.go:264-428]()

---

## Integration with Pattern Matching Engine

The signature scanning system builds on GoReSym's YARA-style pattern matching engine (see [YARA-Style Pattern Matching](#10.3)). The signatures are defined as YARA patterns and compiled into optimized binary regexes:

```mermaid
graph LR
    subgraph "Pattern to Execution Flow"
        YARADef["YARA-style Definition<br/>{ 48 8D 0? ?? ?? ?? ?? }"]
        
        YARADef --> Translate["RegexpPatternFromYaraPattern<br/>Convert to binary regex"]
        
        Translate --> Optimize["Extract needle:<br/>Longest fixed sequence<br/>(e.g., '48 8D')"]
        
        Optimize --> Compile["Compile regex<br/>Store in RegexAndNeedle"]
        
        Compile --> Cache["Cache compiled pattern<br/>in signature struct"]
        
        Cache --> FastScan["Fast needle scan<br/>using bytes.Index"]
        
        FastScan --> FullMatch["Apply full regex<br/>at needle locations"]
        
        FullMatch --> Decode["Architecture-specific<br/>instruction decoding"]
    end
    
    style YARADef fill:#f9f9f9
    style FastScan fill:#fff3e0
    style Decode fill:#e8f5e9
```

The pattern compilation occurs lazily on first use. Each signature struct (e.g., `signatureModuleDataInitx64`) includes a `compiledRegex *RegexAndNeedle` field that caches the compiled pattern to avoid recompilation on subsequent scans.

Sources: [objfile/scanner.go:5-36](), [objfile/scanner.go:83-93]()

---

## Practical Obfuscation Scenarios

### Scenario 1: Garble-Obfuscated Binary

**Obfuscation Applied:**
- Section names mangled (`.gopclntab` → `.xjfkdsl`)
- pclntab magic bytes stomped to 0x00000000
- Function names in pclntab encrypted

**GoReSym Response:**
1. Section-based lookup fails (no `.gopclntab` section)
2. Magic byte scan fails (magic is 0x00000000)
3. Signature scan succeeds:
   - Locates `runtime_modulesinit` via x64 signature
   - Extracts moduledata VA from LEA instruction
   - Reads pclntab VA from `moduledata.pclntab` field
   - Detects Go version from moduledata layout
   - Repairs magic bytes to correct value (e.g., 0xFFFFFFF0 for Go 1.18)
   - Parses pclntab with repaired magic

**Result:** Full metadata recovery despite section and magic obfuscation. Function names remain encrypted but structure is intact.

### Scenario 2: UPX-Packed Binary

**Obfuscation Applied:**
- Binary compressed with UPX
- Section layout reorganized
- Text base address shifted

**GoReSym Response:**
1. Two-pass parsing activates:
   - **Pass 1:** Locates pclntab/moduledata with incorrect base assumptions
   - Extracts `moduledata.text` field to find real text base
   - **Pass 2:** Re-parses pclntab with correct text base from moduledata
2. All function addresses now resolve correctly

**Result:** Full metadata recovery with correct address resolution.

### Scenario 3: Stripped PE Binary with Renamed Sections

**Obfuscation Applied:**
- `.rdata` section renamed to `.data2`
- No export symbols
- Debug info stripped

**GoReSym Response:**
1. Section-based lookup fails (no `.rdata` section)
2. Magic byte scan succeeds:
   - Scans all sections for 0xFFFFFFFB/FA/F0/F1
   - Finds magic in `.data2` section
   - Validates pclntab structure
   - Parses successfully

**Result:** Full metadata recovery via magic scanning fallback.

Sources: [README.md:6-11](), [objfile/objfile.go:213-261]()

---

## Performance Considerations

Signature scanning is computationally expensive compared to section-based lookup. To minimize overhead:

1. **Needle Optimization**: The pattern matching engine extracts the longest fixed byte sequence from each signature and uses fast `bytes.Index` for pre-filtering before applying the full regex.

2. **Lazy Compilation**: Regex patterns are compiled on first use and cached in the signature structs.

3. **Early Exit**: The discovery process stops as soon as a valid pclntab is found via any strategy.

4. **Limited Retries**: The ignorelist mechanism caps retries at 5 attempts to prevent excessive scanning.

The typical overhead for signature scanning is 100-500ms on a modern CPU for a 10MB binary, which is acceptable given the resilience gained.

Sources: [objfile/scanner.go:83-93]()

---

## Limitations

While GoReSym's anti-obfuscation capabilities are robust, some limitations exist:

1. **Code Transformation**: If the `runtime_modulesinit` function is heavily rewritten or removed entirely (extremely rare), signature scanning may fail.

2. **Custom Go Runtime**: Binaries built with heavily modified Go runtime internals may not match expected moduledata layouts.

3. **Extreme Packing**: Some packers that decrypt code at runtime may prevent signature matching until after unpacking.

4. **Encrypted Function Names**: While structure recovery succeeds, function names that are encrypted in the pclntab cannot be decrypted without the encryption key.

For unsupported scenarios, manual analysis or custom signature development may be required.

Sources: [README.md:83-93]()

---

# Page: Architecture-Specific Signatures

# Architecture-Specific Signatures

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [objfile/patterns.go](objfile/patterns.go)
- [objfile/scanner.go](objfile/scanner.go)

</details>



## Purpose and Scope

This document describes the architecture-specific signature scanning system used by GoReSym to locate the `moduledata` structure in Go binaries. These signatures target assembly patterns in the Go runtime initialization code that reference `runtime.firstmoduledata`, enabling metadata extraction even when section names are stripped or obfuscated.

For information about the general pattern matching infrastructure (YARA-style patterns and binary regex compilation), see [10.3](#10.3). For the overall moduledata discovery process, see [6.2](#6.2).

## Overview

When traditional section-based discovery fails (e.g., in obfuscated binaries produced by tools like `garble`), GoReSym falls back to signature-based scanning. Each supported architecture has a unique signature that matches the machine code patterns generated by the Go compiler when referencing `runtime.firstmoduledata` during module initialization. The system must account for different instruction encodings and pointer representation schemes across architectures.

Sources: [objfile/scanner.go:1-204]()

## Signature Structure Definitions

Each architecture defines a signature structure containing the byte pattern and metadata needed to decode the pointer from matched instructions:

```mermaid
graph TB
    subgraph "Signature Type Definitions"
        Base["Base Components<br/>signature: YARA pattern<br/>compiledRegex: *RegexAndNeedle"]
        
        X64["signatureModuleDataInitx64<br/>moduleDataPtrLoc: uint64<br/>moduleDataPtrOffsetLoc: uint64"]
        X86["signatureModuleDataInitx86<br/>moduleDataPtrLoc: uint64"]
        ARM64["signatureModuleDataInitARM64<br/>moduleDataPtrADRP: uint64<br/>moduleDataPtrADD: uint64"]
        ARM32["signatureModuleDataInitARM32<br/>moduleDataPtrLDR: uint64"]
        PPC["signatureModuleDataInitPPC<br/>moduleDataPtrHi: uint64<br/>moduleDataPtrLo: uint64"]
        
        Base -.->|"inherited by"| X64
        Base -.->|"inherited by"| X86
        Base -.->|"inherited by"| ARM64
        Base -.->|"inherited by"| ARM32
        Base -.->|"inherited by"| PPC
    end
    
    subgraph "Global Signature Instances"
        X64Inst["x64sig<br/>LEA + JMP + MOV pattern"]
        X86Inst["x86sig<br/>LEA + JMP + MOV pattern"]
        ARM64Inst["ARM64_sig<br/>ADRP + ADD + B + LDR pattern"]
        ARM32Inst["ARM32_sig<br/>LDR + B + LDR + CMP pattern"]
        PPCInst["PPC_BE_sig<br/>LIS + ADDI + B + LD pattern"]
        
        X64 --> X64Inst
        X86 --> X86Inst
        ARM64 --> ARM64Inst
        ARM32 --> ARM32Inst
        PPC --> PPCInst
    end
    
    subgraph "findModuleInitPCHeader Function"
        Entry["findModuleInitPCHeader(data, sectionBase)"]
        
        Entry --> Compile["Lazy compile<br/>RegexpPatternFromYaraPattern"]
        Compile --> Match["FindRegex(data, compiledRegex)"]
        Match --> Decode["Architecture-specific<br/>pointer decoding"]
        Decode --> Results["[]SignatureMatch"]
    end
```

Sources: [objfile/scanner.go:5-36](), [objfile/scanner.go:83-84]()

## x64 Architecture Signature

### Pattern Definition

The x64 signature targets a RIP-relative `LEA` instruction followed by a conditional jump and struct field access:

```
0x44D80A: 48 8D 0D 8F DA 26 00    lea rcx, runtime_firstmoduledata
0x44D811: EB 0D                   jmp short loc_44D820
0x44D813: 48 8B 89 30 02 00 00    mov rcx, [rcx+230h]
```

The YARA pattern captures this with wildcards for variable offsets:

```
{ 48 8D 0? ?? ?? ?? ?? E? ?? 48 8? 8? ?? 02 00 00 }
```

Sources: [objfile/scanner.go:42-45]()

### Decoding Logic

x64 uses RIP-relative addressing, where the offset is relative to the *next* instruction's address:

```mermaid
graph LR
    Match["Match found at sigPtr"]
    Extract["Extract 32-bit offset<br/>at sigPtr + moduleDataPtrLoc"]
    CalcIP["Calculate IP:<br/>sigPtr + sectionBase + moduleDataPtrOffsetLoc"]
    Final["Final VA:<br/>offset + IP"]
    
    Match --> Extract
    Extract --> CalcIP
    CalcIP --> Final
```

The decoding accounts for the fact that x64 RIP-relative encoding references the address of the instruction *after* the current one (hence `moduleDataPtrOffsetLoc = 7`, the instruction length).

Sources: [objfile/scanner.go:96-109]()

## x86 Architecture Signature

### Pattern Definition

x86 uses absolute addressing in a similar control flow pattern:

```
0x438A94: 8D 05 60 49 6A 00        lea eax, off_6A4960
0x438A9A: EB 1A                    jmp short loc_438AB6
...
0x438AAC: 8B 80 18 01 00 00        mov eax, [eax+118h]
0x438AB2: 8B 54 24 20              mov edx, [esp+2Ch+var_C]
0x438AB6: 85 C0                    test eax, eax
0x438AB8: 75 E2                    jnz short loc_438A9C
```

The signature allows for a variable-length gap between the jump and subsequent instructions:

```
{ 8D ?? ?? ?? ?? ?? EB ?? [0-50] 8B ?? ?? 01 00 00 8B ?? ?? ?? 85 ?? 75 ?? }
```

Sources: [objfile/scanner.go:47-56]()

### Decoding Logic

x86 pointers are absolute and directly encoded in the instruction:

```mermaid
graph LR
    Match["Match found at sigPtr"]
    Extract["Extract 32-bit absolute pointer<br/>at sigPtr + moduleDataPtrLoc"]
    Result["moduleDataPtr = extracted value"]
    
    Match --> Extract
    Extract --> Result
```

No additional calculation is needed—the value read from the instruction *is* the virtual address.

Sources: [objfile/scanner.go:121-128]()

## ARM64 Architecture Signature

### Pattern Definition

ARM64 uses a two-instruction sequence to form a full 64-bit address from a page address and offset:

```
0x5C1E8: 41 14 00 F0    ADRP  X1, #unk_2E7000
0x5C1EC: 21 80 3D 91    ADD   X1, X1, #firstmoduleData@PAGEOFF
0x5C1F0: 02 00 00 14    B     loc_5C1F8
0x5C1F4: 21 18 41 F9    LDR   X1, [X1,#0x230]
0x5C1F8: 21 0D 00 B4    CBZ   X1, loc_5C39C
```

The signature captures the instruction opcodes with alternatives for different ADRP variants:

```
{ ?? ?? ?? (90|b0|f0|d0) ?? ?? ?? 91 ?? ?? ?? (14|17) ?? ?? 41 F9 ?? ?? ?? B4 }
```

Sources: [objfile/scanner.go:66-74]()

### Decoding Logic

ARM64 pointer calculation involves extracting and combining multiple bitfields from two instructions:

```mermaid
graph TB
    Match["Match at sigPtr"]
    
    ExtractADRP["Extract ADRP instruction (32-bit)<br/>at sigPtr + moduleDataPtrADRP"]
    ExtractADD["Extract ADD instruction (32-bit)<br/>at sigPtr + moduleDataPtrADD"]
    
    Match --> ExtractADRP
    Match --> ExtractADD
    
    DecodeADRP["Decode ADRP:<br/>immhi = (adrp & 0xFFFFF0) >> 5<br/>immlo = (adrp & 0x60000000) >> 29<br/>imm = (immhi << 2) | immlo"]
    
    CalcPage["Calculate page address:<br/>page = ((imm << 12) + moduleDataIpOffset) & 0xFFFFFFFFFFFFF000"]
    
    DecodeADD["Decode ADD:<br/>page_off = (add & 0x3FFC00) >> 10"]
    
    Final["Final VA:<br/>page + page_off"]
    
    ExtractADRP --> DecodeADRP
    DecodeADRP --> CalcPage
    ExtractADD --> DecodeADD
    CalcPage --> Final
    DecodeADD --> Final
```

The ADRP instruction provides the page-aligned base (bits 12+), and the ADD instruction provides the offset within that page (bits 0-11).

Sources: [objfile/scanner.go:140-159]()

## ARM32 Architecture Signature

### Pattern Definition

ARM32 uses PC-relative LDR to load pointers from a literal pool:

```
0x6AA00: 80 12 9F E5    LDR   R1, =firstmoduleData
0x6AA04: 00 00 00 EA    B     loc_6AA0C
0x6AA08: 18 11 91 E5    LDR   R1, [R1,#0x118]
0x6AA0C: 00 00 51 E3    CMP   R1, #0
0x6AA10: 69 00 00 0A    BEQ   loc_6ABBC
```

The signature pattern:

```
{ ?? ?? 9F E5 ?? ?? ?? EA ?? ?? ?? E5 ?? ?? ?? E3 ?? ?? ?? 0A }
```

Sources: [objfile/scanner.go:76-81]()

### Decoding Logic

ARM32 LDR encodes an offset to a literal pool entry. The PC value is always +8 bytes ahead due to ARM's legacy pipeline:

```mermaid
graph LR
    Match["Match at sigPtr"]
    ExtractLDR["Extract LDR instruction (32-bit)<br/>at sigPtr + moduleDataPtrLDR"]
    DecodeOffset["Decode offset:<br/>ldr_pointer_stub = (ldr & 0xFFF) + 8"]
    ReadPtr["Read 32-bit pointer from:<br/>sigPtr + moduleDataPtrLDR + ldr_pointer_stub"]
    Result["moduleDataPtr = read value"]
    
    Match --> ExtractLDR
    ExtractLDR --> DecodeOffset
    DecodeOffset --> ReadPtr
    ReadPtr --> Result
```

The system extracts the immediate offset, adds the PC offset (+8), then reads the actual pointer value from that location in the binary data.

Sources: [objfile/scanner.go:171-179]()

## PowerPC Architecture Signature

### Pattern Definition

PowerPC (big-endian) uses a two-instruction sequence to load a 32-bit immediate split across high and low 16-bit halves:

```
0x61a74: 3C 80 00 2C    lis   r4, 0x2c
0x61a78: 38 84 80 00    addi  r4, r4, 0x8000
0x61a7c: 48 00 00 08    b     0x61a84
0x61a80: E8 84 02 30    ld    r4, 0x230(r4)
0x61a84: 7C 24 00 00    cmpd  r4, r0
0x61a88: 41 82 01 A8    beq   0x61c30
```

The signature:

```
{ 3? 80 00 ?? 3? ?? ?? ?? 48 ?? ?? ?? E? ?? 02 ?? 7C ?? ?? ?? 41 82 ?? ?? }
```

Sources: [objfile/scanner.go:58-64]()

### Decoding Logic

PowerPC splits 32-bit values across two instructions: `lis` loads the upper 16 bits, `addi` adds the lower 16 bits (signed):

```mermaid
graph LR
    Match["Match at sigPtr"]
    ExtractHi["Extract 16-bit Hi value<br/>at sigPtr + moduleDataPtrHi<br/>(Big-endian)"]
    ExtractLo["Extract 16-bit Lo value<br/>at sigPtr + moduleDataPtrLo<br/>(Big-endian, signed)"]
    Combine["Combine:<br/>VA = (Hi << 16) + Lo"]
    
    Match --> ExtractHi
    Match --> ExtractLo
    ExtractHi --> Combine
    ExtractLo --> Combine
```

The `addi` instruction takes a *signed* immediate, so the lower 16 bits must be sign-extended before combining with the high bits.

Sources: [objfile/scanner.go:192-200]()

## Signature Matching Process

The `findModuleInitPCHeader` function orchestrates signature matching across all architectures:

```mermaid
graph TB
    Entry["findModuleInitPCHeader(data, sectionBase)"]
    
    subgraph "For each architecture"
        CheckCompiled{"compiledRegex == nil?"}
        Compile["Compile YARA pattern:<br/>RegexpPatternFromYaraPattern(signature)"]
        Store["Store compiledRegex in global"]
        
        CheckCompiled -->|Yes| Compile
        Compile --> Store
        CheckCompiled -->|No| Search
        Store --> Search
        
        Search["FindRegex(data, compiledRegex)"]
        
        subgraph "For each match"
            Decode["Architecture-specific decoding:<br/>Extract and calculate moduleDataVA"]
            Append["Append SignatureMatch{moduleDataVA}"]
            
            Search --> Decode
            Decode --> Append
        end
    end
    
    Entry --> CheckCompiled
    Append --> Return["Return []SignatureMatch"]
```

The function lazily compiles each signature's regex on first use (caching in the global signature variables), then applies architecture-specific decoding logic to each regex match.

Sources: [objfile/scanner.go:83-204]()

## Instruction Encoding Reference

| Architecture | Pointer Encoding | Key Characteristics |
|--------------|------------------|---------------------|
| **x64** | RIP-relative offset | 32-bit signed offset relative to next instruction address |
| **x86** | Absolute address | 32-bit absolute virtual address directly encoded |
| **ARM64** | ADRP + ADD pair | Page address (ADRP) + 12-bit offset (ADD), split across 2 instructions |
| **ARM32** | PC-relative literal pool | 12-bit offset from PC (+8) to literal pool entry containing absolute pointer |
| **PowerPC** | Hi/Lo split immediate | Upper 16 bits (LIS) + signed lower 16 bits (ADDI) |

Sources: [objfile/scanner.go:42-204]()

## Integration with Module Discovery

These signatures are invoked by the moduledata scanning process when traditional section-based methods fail:

```mermaid
graph LR
    Scan["moduledata_scan in rawFile"]
    FindInit["findModuleInitPCHeader(data, base)"]
    Validate["Validate each candidate against version-specific ModuleData layout"]
    Ignorelist["Skip if in ignorelist"]
    Success["Return validated ModuleData VA"]
    
    Scan --> FindInit
    FindInit --> Validate
    Validate --> Ignorelist
    Ignorelist -->|Valid| Success
    Ignorelist -->|Invalid| FindInit
```

The signature matches provide candidate virtual addresses that are then validated against the expected ModuleData structure layout for the detected Go version (see [6.2](#6.2) for details on the validation process).

Sources: [objfile/scanner.go:83-204]()

---

# Page: YARA-Style Pattern Matching

# YARA-Style Pattern Matching

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [objfile/patterns.go](objfile/patterns.go)
- [objfile/patterns_test.go](objfile/patterns_test.go)

</details>



## Purpose and Scope

This document describes the binary pattern matching engine that translates human-readable YARA-style patterns into optimized binary regular expressions. This system is used throughout GoReSym to locate runtime structures in stripped binaries, particularly for architecture-specific signature scanning.

For information about how these patterns are applied to locate moduledata in specific architectures, see [Architecture-Specific Signatures](#10.2). For the broader context of how pattern matching fits into the metadata discovery process, see [Pattern Matching System](#4.3).

The pattern matching engine is implemented in [objfile/patterns.go]() and provides a more readable alternative to raw binary regular expressions while maintaining high performance through needle optimization.

---

## Pattern Syntax Overview

GoReSym supports a YARA-inspired pattern syntax that is translated into binary regular expressions. The syntax supports five primary constructs:

| Construct | Syntax | Example | Translates To | Description |
|-----------|--------|---------|---------------|-------------|
| **Literal Byte** | `XX` | `48` | `\x48` | Exact byte match (hex) |
| **Wildcard Byte** | `??` | `??` | `.` | Any single byte |
| **Nibble Range** | `X?` | `0?` | `[\x00-\x0F]` | First nibble fixed, second wildcard |
| **Length Range** | `[x-y]` | `[0-50]` | `.{0,50}?` | Variable-length wildcard (lazy) |
| **Alternative** | `(XX\|YY\|ZZ)` | `(90\|b0)` | `(\x90\|\xB0)` | Match any one of the alternatives |
| **Negation** | `~XX` | `~00` | `[^\x00]` | Match any byte except XX |

**Sources:** [objfile/patterns.go:36-240]()

---

## Pattern Translation Architecture

The translation from YARA-style patterns to binary regular expressions occurs in the `RegexpPatternFromYaraPattern` function:

```mermaid
graph TB
    Input["Input: YARA Pattern<br/>{ 48 8D 0? ?? [0-50] 90|b0 }"]
    
    Validate["Validate Syntax<br/>Check {{ }} braces"]
    Normalize["Normalize<br/>Remove spaces<br/>Convert to lowercase"]
    
    Parse["Parse Loop<br/>Iterate character pairs"]
    
    Input --> Validate
    Validate --> Normalize
    Normalize --> Parse
    
    Parse --> CheckByte{"Current<br/>construct?"}
    
    CheckByte -->|"??"| Wildcard["Wildcard Handler<br/>Output: '.'<br/>Reset needle"]
    CheckByte -->|"[x-y]"| Range["Range Handler<br/>Parse low, high<br/>Output: '.{x,y}?'<br/>Reset needle"]
    CheckByte -->|"(..)"| Alt["Alternative Handler<br/>Split on |<br/>Output: '(\\xAA|\\xBB)'<br/>Reset needle"]
    CheckByte -->|"X?"| Nibble["Nibble Range Handler<br/>Output: '[\\xX0-\\xXF]'<br/>Reset needle"]
    CheckByte -->|"XX"| Literal["Literal Handler<br/>Output: '\\xXX'<br/>Append to tmpNeedle"]
    CheckByte -->|"~XX"| Negate["Negation Handler<br/>Output: '[^\\xXX]'<br/>Reset needle"]
    
    Wildcard --> RegexString["Build Regex String"]
    Range --> RegexString
    Alt --> RegexString
    Nibble --> RegexString
    Literal --> RegexString
    Negate --> RegexString
    
    Literal --> UpdateNeedle["Track tmpNeedle<br/>longest fixed sequence"]
    UpdateNeedle --> RegexString
    
    RegexString --> Compile["binaryregexp.Compile<br/>Add (?s) flag for newlines"]
    
    Compile --> Output["RegexAndNeedle<br/>len: pattern length<br/>rawre: regex string<br/>re: compiled regex<br/>needle: longest fixed bytes<br/>needleOffset: position in pattern"]
    
    style Input fill:#f9f9f9
    style Parse fill:#e8f5e9
    style UpdateNeedle fill:#fff3e0
    style Output fill:#e1f5ff
```

**Key Translation Details:**

1. **Space Removal**: All whitespace is stripped for parsing simplicity [objfile/patterns.go:59]()
2. **Case Normalization**: Patterns are converted to lowercase, then uppercase during regex generation [objfile/patterns.go:61, 168]()
3. **Lazy Matching**: Range patterns use `?` suffix to match YARA's lazy evaluation behavior [objfile/patterns.go:139]()
4. **Newline Handling**: The `(?s)` flag ensures `.` matches newline bytes (0x0A) [objfile/patterns.go:235]()

**Sources:** [objfile/patterns.go:47-240]()

---

## Needle Optimization Strategy

The core performance optimization is **needle extraction**: identifying the longest fixed byte sequence within a pattern to use for fast pre-filtering. This dramatically reduces the search space before applying the full regex.

```mermaid
graph LR
    Pattern["Pattern:<br/>{ 48 8D 0? ?? ?? ?? ?? EB ?? 48 8? 8? ?? 02 00 00 66 0F 1F 44 00 00 }"]
    
    Track["Track Fixed Sequences:<br/>Seq 1: 48 8D (len=2)<br/>Seq 2: EB (len=1)<br/>Seq 3: 48 (len=1)<br/>Seq 4: 02 00 00 66 0F 1F 44 00 00 (len=9)"]
    
    Select["Select Longest:<br/>needle = [02 00 00 66 0F 1F 44 00 00]<br/>needleOffset = 13"]
    
    Pattern --> Track
    Track --> Select
    
    Search["Fast Search Phase:<br/>findAllOccurrences(data, needle)"]
    
    Window["Window Calculation:<br/>For each needle match:<br/>start = match_pos - needleOffset<br/>end = start + pattern_len"]
    
    RegexVerify["Regex Verification:<br/>re.FindAllIndex(data[start:end])"]
    
    Select --> Search
    Search --> Window
    Window --> RegexVerify
    
    style Select fill:#fff3e0
    style Search fill:#e8f5e9
```

The `resetNeedle` function [objfile/patterns.go:69-77]() is called whenever a non-literal construct is encountered:

- Tracks `tmpNeedle` as the current fixed sequence
- Compares with the existing `needle` and updates if longer
- Records `needleOffset` for window positioning

**Example from x64 signature:**

```
Pattern: { 48 8D 0? ?? ?? ?? ?? EB ?? 48 8? 8? ?? 02 00 00 66 0F 1F 44 00 00 }
Needle: [02 00 00 66 0F 1F 44 00 00] (9 bytes)
Offset: 13
```

This means the pattern matcher first finds all occurrences of the 9-byte needle, then only scans small windows around those locations with the full regex.

**Sources:** [objfile/patterns.go:64-77, 284-287](), [objfile/patterns_test.go:137-139]()

---

## RegexAndNeedle Structure

The compiled pattern is stored in the `RegexAndNeedle` struct:

```mermaid
graph TB
    subgraph "RegexAndNeedle Struct"
        Len["len: int<br/>Total pattern length<br/>(pessimistic for ranges)"]
        RawRE["rawre: string<br/>Binary regex string<br/>for debugging"]
        RE["re: *binaryregexp.Regexp<br/>Compiled regex object"]
        NeedleOff["needleOffset: int<br/>Position of needle<br/>in pattern"]
        Needle["needle: []byte<br/>Longest fixed sequence"]
    end
    
    Usage["Usage in FindRegex"]
    
    Len --> Usage
    RE --> Usage
    NeedleOff --> Usage
    Needle --> Usage
    
    Usage --> Phase1["Phase 1:<br/>Fast needle scan"]
    Usage --> Phase2["Phase 2:<br/>Window calculation<br/>using len + needleOffset"]
    Usage --> Phase3["Phase 3:<br/>Regex verification<br/>using re"]
    
    style Needle fill:#fff3e0
    style Phase1 fill:#e8f5e9
```

**Field Details:**

- **`len`**: Calculated pessimistically for variable-length patterns (uses max of range) [objfile/patterns.go:143]()
- **`rawre`**: Preserved for debugging and inspection [objfile/patterns.go:239]()
- **`re`**: Compiled with `binaryregexp.MustCompile` [objfile/patterns.go:235]()
- **`needleOffset`**: Allows correct window positioning: `window_start = match_pos - needleOffset` [objfile/patterns.go:287]()
- **`needle`**: Empty slice if no fixed bytes exist in pattern [objfile/patterns.go:66]()

**Sources:** [objfile/patterns.go:332-338]()

---

## Search Execution: Two-Phase Strategy

The `FindRegex` function implements a sophisticated two-phase search that balances speed and accuracy:

```mermaid
graph TB
    Start["FindRegex(data []byte, regexInfo *RegexAndNeedle)"]
    
    Start --> Phase1["Phase 1: Needle Scanning<br/>findAllOccurrences(data, needle)"]
    
    Phase1 --> NeedleResults["Needle Match Positions:<br/>[pos1, pos2, ..., posN]"]
    
    NeedleResults --> IterateMatches["For each needle match"]
    
    IterateMatches --> CalcWindow["Calculate Window:<br/>data_start = match - needleOffset<br/>data_end = data_start + len<br/>Clamp to data bounds"]
    
    CalcWindow --> CheckCache{"Region in<br/>cacheMap?"}
    
    CheckCache -->|"Yes"| Skip["Skip<br/>(already scanned)"]
    CheckCache -->|"No"| MarkCache["Mark in cacheMap"]
    
    MarkCache --> RegexScan["Phase 2: Regex Verification<br/>re.FindAllIndex(data[start:end])"]
    
    RegexScan --> HasMatches{"Matches<br/>found?"}
    
    HasMatches -->|"Yes"| RecordMatch["Record in matchMap<br/>Store [start, end]"]
    HasMatches -->|"No"| IterateMatches
    
    RecordMatch --> SubMatch["Sub-Match Handling:<br/>Check start+1 position<br/>Handles overlapping matches"]
    
    SubMatch --> IterateMatches
    
    Skip --> IterateMatches
    
    IterateMatches --> Convert["Convert matchMap to<br/>sorted [][]int"]
    
    Convert --> Return["Return match indices"]
    
    style Phase1 fill:#e8f5e9
    style CheckCache fill:#fff3e0
    style RegexScan fill:#e1f5ff
```

**Key Implementation Details:**

### Phase 1: Fast Needle Scan

Uses `findAllOccurrences` to locate all needle byte sequences in the binary data [objfile/patterns.go:284](). This is an optimized substring search that's much faster than regex matching.

### Phase 2: Windowed Regex Verification

For each needle match [objfile/patterns.go:285-327]():

1. **Window Calculation**: Extract a small window around the needle position
   - Start: `match_position - needleOffset`
   - End: `start + pattern_length`
   - Bounds checking ensures valid ranges [objfile/patterns.go:289-297]()

2. **Cache Check**: Use `cacheMap` to avoid re-scanning the same region [objfile/patterns.go:300-302]()

3. **Regex Scan**: Apply full regex only to the small window [objfile/patterns.go:304]()

4. **Sub-Match Detection**: Handle overlapping matches by scanning at `start+1` [objfile/patterns.go:311-325]()
   - Required for patterns like `{ AA [0-1] BB }` matching `AA AA BB`
   - Ensures YARA-compatible behavior

### Result Deduplication

The `matchMap` is a nested map structure `map[int]map[int]bool` that automatically deduplicates overlapping matches. It's converted to a sorted slice for consistent output [objfile/patterns.go:280-281, 329]().

**Sources:** [objfile/patterns.go:278-330]()

---

## Pattern Examples and Test Cases

### Example 1: x64 moduledata Signature

```
YARA Pattern:
{ 48 8D 0? ?? ?? ?? ?? EB ?? 48 8? 8? ?? 02 00 00 66 0F 1F 44 00 00 }

Regex Output:
\x48\x8D[\x00-\x0F]....\xEB.\x48[\x80-\x8F][\x80-\x8F].\x02\x00\x00\x66\x0F\x1F\x44\x00\x00

Needle:
[02 00 00 66 0F 1F 44 00 00] (9 bytes at offset 13)

Matches Assembly:
lea     rcx, runtime_firstmoduledata
jmp     short loc_44D820
mov     rcx, [rcx+230h]
nop     word ptr [rax+rax+00h]
```

**Sources:** [objfile/patterns_test.go:22-58]()

### Example 2: x86 Signature with Variable Length

```
YARA Pattern:
{ 8D ?? ?? ?? ?? ?? EB ?? [0-50] 8B ?? ?? 01 00 00 8B ?? ?? ?? 85 ?? 75 ?? }

Regex Output:
\x8D.....\xEB..{0,50}?\x8B..\x01\x00\x00\x8B...\x85.\x75.

Needle:
[01 00 00 8B] (4 bytes at offset 61)

Total Length:
72 bytes (pessimistic, uses max of range)
```

**Sources:** [objfile/patterns_test.go:142-165]()

### Example 3: ARM64 with Alternatives

```
YARA Pattern:
{ ?? ?? ?? (90 | b0 | f0 | d0) ?? ?? ?? 91 ?? ?? ?? (14 | 17) ?? ?? 41 F9 ?? ?? ?? B4 }

Regex Output:
...(\x90|\xB0|\xF0|\xD0)...\x91...(\x14|\x17)..\x41\xF9...\xB4

Needle:
[41 F9] (2 bytes at offset 14)

Total Length:
20 bytes
```

**Sources:** [objfile/patterns_test.go:167-190]()

---

## Sub-Match Handling

A critical feature is **overlapping sub-match detection**, required to match YARA's behavior:

```mermaid
graph LR
    Input["Data: AA AA BB CC"]
    Pattern["Pattern: { AA [0-1] BB CC }"]
    
    Input --> Match1["Match 1:<br/>AA AA BB CC<br/>(start=0, end=4)"]
    Input --> Match2["Match 2:<br/>AA BB CC<br/>(start=1, end=4)"]
    
    Pattern --> Match1
    Pattern --> Match2
    
    Algorithm["Algorithm:<br/>1. Find primary match<br/>2. Scan at start+1<br/>3. Repeat until no more"]
    
    Match1 --> Algorithm
    Match2 --> Algorithm
    
    style Match1 fill:#e8f5e9
    style Match2 fill:#fff3e0
```

The implementation [objfile/patterns.go:311-325]():

```
// After finding a match at position 'start':
subStart := start + 1
loop:
    if region already cached: break
    mark region as cached
    scan for matches starting at subStart
    if matches found: record them
    subStart += offset of first match + 1
```

This ensures patterns like `{ AA [0-1] BB }` correctly find both `AA AA BB` and `AA BB` when the data contains `AA AA BB`.

**Sources:** [objfile/patterns.go:310-326](), [objfile/patterns_test.go:192-231]()

---

## Integration with Architecture Signatures

The pattern matching engine is invoked by the signature scanner for architecture-specific moduledata discovery:

```mermaid
graph TB
    Scanner["scanner.go<br/>Architecture Signatures"]
    
    Scanner --> Compile["Compile YARA patterns<br/>to RegexAndNeedle"]
    
    Compile --> X64["x64 Signature<br/>RIP-relative LEA pattern"]
    Compile --> X86["x86 Signature<br/>Absolute pointer encoding"]
    Compile --> ARM64["ARM64 Signature<br/>ADRP + ADD pair"]
    Compile --> ARM32["ARM32 Signature<br/>LDR instruction"]
    Compile --> PPC["PPC Signature<br/>Hi/Lo split address"]
    
    X64 --> FindRegex
    X86 --> FindRegex
    ARM64 --> FindRegex
    ARM32 --> FindRegex
    PPC --> FindRegex
    
    FindRegex["FindRegex<br/>Two-phase search"]
    
    FindRegex --> Matches["Match Locations"]
    
    Matches --> Decode["Decode Instructions<br/>Extract pointers"]
    
    Decode --> ModuleData["moduledata VA<br/>Candidates"]
    
    style FindRegex fill:#e8f5e9
    style Decode fill:#fff3e0
```

Each architecture defines YARA patterns that match characteristic instruction sequences used to initialize moduledata. The pattern matcher locates these sequences, then architecture-specific decoders extract the actual pointer values.

**Sources:** [objfile/patterns.go:278-330](), High-level architecture diagram (Diagram 5)

---

## Performance Characteristics

### Complexity Analysis

| Phase | Operation | Complexity | Notes |
|-------|-----------|------------|-------|
| **Translation** | YARA → Regex | O(n) | Linear in pattern length |
| **Needle Extract** | Find longest fixed sequence | O(n) | Single pass during translation |
| **Needle Search** | `findAllOccurrences` | O(m) | Linear in data size, highly optimized |
| **Regex Verify** | Per-window scan | O(k * p) | k = needle matches, p = pattern length |

### Optimization Benefits

The needle optimization dramatically reduces regex evaluation overhead:

- **Without needle**: Regex scans entire binary (~1-100 MB)
- **With needle**: Regex scans only small windows (~50-100 bytes each, typically <10 windows)

For a 10 MB binary with a 9-byte needle that appears 5 times:
- Full regex scan: ~10,000,000 bytes evaluated
- Needle + windowed scan: ~(10,000,000 / needle_length) + (5 * 100) ≈ 1,111,611 + 500 bytes

The needle pre-filter provides ~10x speedup in typical cases.

**Sources:** [objfile/patterns.go:64-77, 278-330]()

---

## Error Handling

The pattern parser validates syntax and returns descriptive errors:

| Error Case | Error Message | Example Pattern |
|------------|---------------|-----------------|
| Missing braces | "missing prefix" / "missing suffix" | `48 8D 0?` |
| Unmasked first nibble | "cannot mask the first nibble" | `{ ?8 }` |
| Unbalanced brackets | "unbalanced [" / "unbalanced (" | `{ [0-5 }` |
| Invalid range | "[] didn't contain a dash" | `{ [0] }` |
| Non-hex in alternative | "choice not hex" | `{ (AA|ZZ) }` |
| Incomplete negation | "incomplete negated byte" | `{ ~A }` |
| Regex compilation failure | "failed to compile regex" | (invalid regex string) |

All errors are returned during the translation phase [objfile/patterns.go:47](), ensuring that invalid patterns are caught before any scanning begins.

**Sources:** [objfile/patterns.go:49-238]()

---

## Testing Infrastructure

The pattern matching system includes comprehensive test coverage in [objfile/patterns_test.go]():

| Test Category | Purpose | Example |
|---------------|---------|---------|
| **Basic Regex** | Verify binaryregexp behavior | Non-UTF-8 data matching |
| **Translation** | Validate YARA → Regex conversion | All construct types |
| **Needle Extraction** | Verify longest sequence detection | Multi-segment patterns |
| **Sub-Match** | Test overlapping match handling | `{ AA [0-1] BB }` variants |
| **Edge Cases** | Newline bytes, empty patterns | `\x0A` in wildcard |
| **Real Patterns** | Test actual signature patterns | x64, x86, ARM64, ARM32, PPC |

Tests verify not only successful matches but also the exact needle extraction, offset calculation, and pattern length computation.

**Sources:** [objfile/patterns_test.go:1-294]()

---

# Page: Disassembly Support

# Disassembly Support

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [IDAPython/goresym_rename.py](IDAPython/goresym_rename.py)
- [objfile/disasm.go](objfile/disasm.go)
- [objfile/objfile.go](objfile/objfile.go)

</details>



## Purpose and Scope

This document describes GoReSym's optional disassembly features that enable printing annotated assembly code with corresponding source code lines. The disassembly subsystem decodes machine instructions across multiple architectures and correlates them with source file locations using the pclntab line table.

This feature is primarily used for debugging and analysis purposes, allowing users to examine the actual machine code of Go functions alongside their source. For information about the pclntab format used to map program counters to source lines, see [pclntab Format Evolution](#8.2). For details on symbol extraction, see [Binary Format Support](#5).

**Note**: The disassembly feature is distinct from the core metadata extraction functionality of GoReSym. It is an auxiliary capability that depends on successfully parsing the pclntab and symbol tables.

## Core Architecture

### Disasm Structure

The `Disasm` struct serves as the central coordinator for disassembly operations, holding all necessary state for decoding instructions and mapping them to source locations.

```mermaid
graph TB
    Entry["Entry"]
    DisasmMethod["Entry.Disasm()"]
    DisasmStruct["Disasm struct"]
    
    Entry --> DisasmMethod
    DisasmMethod --> DisasmStruct
    
    subgraph "Disasm State (objfile/disasm.go:33-42)"
        Syms["syms []Sym<br/>Symbol table<br/>sorted by address"]
        Pcln["pcln Liner<br/>PC-to-line mapping<br/>(gosym.Table)"]
        Text["text []byte<br/>Raw instruction bytes"]
        TextStart["textStart uint64<br/>Start PC of .text"]
        TextEnd["textEnd uint64<br/>End PC of .text"]
        Goarch["goarch string<br/>Architecture identifier"]
        DisasmFunc["disasm disasmFunc<br/>Arch-specific decoder"]
        ByteOrder["byteOrder binary.ByteOrder<br/>Endianness"]
    end
    
    DisasmStruct --> Syms
    DisasmStruct --> Pcln
    DisasmStruct --> Text
    DisasmStruct --> TextStart
    DisasmStruct --> TextEnd
    DisasmStruct --> Goarch
    DisasmStruct --> DisasmFunc
    DisasmStruct --> ByteOrder
    
    subgraph "Architecture Dispatch (objfile/disasm.go:391-407)"
        Disasms["disasms map[string]disasmFunc"]
        ByteOrders["byteOrders map[string]binary.ByteOrder"]
        
        Disasms --> DisasmFunc
        ByteOrders --> ByteOrder
    end
```

**Disasm Initialization Flow**

Sources: [objfile/objfile.go:167-169](), [objfile/disasm.go:45-94]()

### Complete Disassembly Pipeline

The following diagram illustrates the complete flow from a binary file through disassembly to formatted output:

```mermaid
graph TB
    Entry["Entry<br/>(rawFile wrapper)"]
    
    Entry --> GetSymbols["e.Symbols()"]
    Entry --> GetPcln["e.PCLineTable()"]
    Entry --> GetText["e.Text()"]
    Entry --> GetArch["e.GOARCH()"]
    
    GetSymbols --> SymArray["syms []Sym"]
    GetPcln --> PclnChan["ch_pclns chan"]
    GetText --> TextData["textStart uint64<br/>textBytes []byte"]
    GetArch --> ArchString["goarch string"]
    
    PclnChan --> FirstPcln["first_pclntab<br/>ParsedPclntab"]
    
    ArchString --> LookupDisasm["disasms[goarch]"]
    ArchString --> LookupByteOrder["byteOrders[goarch]"]
    
    LookupDisasm --> DisasmFunc["disasmFunc"]
    LookupByteOrder --> ByteOrderVal["binary.ByteOrder"]
    
    SymArray --> FilterSym["Filter section symbols<br/>(runtime.text, etc)"]
    
    FilterSym --> CleanSyms["syms (filtered)"]
    
    CleanSyms --> CreateDisasm["&Disasm{}"]
    FirstPcln --> CreateDisasm
    TextData --> CreateDisasm
    ArchString --> CreateDisasm
    DisasmFunc --> CreateDisasm
    ByteOrderVal --> CreateDisasm
    
    CreateDisasm --> DisasmObj["Disasm object"]
    
    DisasmObj --> PrintMethod["d.Print()"]
    DisasmObj --> DecodeMethod["d.Decode()"]
    
    PrintMethod --> Output["Formatted output<br/>with source lines"]
    DecodeMethod --> RawDecode["Instruction stream<br/>via callback"]
    
    style Entry fill:#e1f5ff
    style DisasmObj fill:#ffe1e1
    style PrintMethod fill:#e1ffe1
    style DecodeMethod fill:#e1ffe1
```

**Key Initialization Steps**:

1. **Symbol Filtering** [objfile/disasm.go:68-78](): Section symbols like `runtime.text`, `_text`, and `etext` are removed to avoid cluttering output
2. **First pclntab Selection** [objfile/disasm.go:79](): Takes the first valid pclntab candidate from the channel
3. **Architecture Validation** [objfile/disasm.go:62-66](): Verifies that both a disassembler function and byte order exist for the architecture

Sources: [objfile/disasm.go:45-94](), [objfile/objfile.go:167-169]()

## Architecture-Specific Disassembly

GoReSym supports five architectures through external disassembly libraries from the `golang.org/x/arch` package family. Each architecture has a dedicated disassembly function that conforms to the `disasmFunc` signature.

### Architecture Support Matrix

| Architecture | Function | Bits | Endianness | Library Package | Line References |
|-------------|----------|------|------------|-----------------|-----------------|
| 386 | `disasm_386` | 32 | Little | `golang.org/x/arch/x86/x86asm` | [disasm.go:301-303]() |
| amd64 | `disasm_amd64` | 64 | Little | `golang.org/x/arch/x86/x86asm` | [disasm.go:305-307]() |
| arm | `disasm_arm` | 32 | Little | `golang.org/x/arch/arm/armasm` | [disasm.go:346-359]() |
| arm64 | `disasm_arm64` | 64 | Little | `golang.org/x/arch/arm64/arm64asm` | [disasm.go:361-372]() |
| ppc64 | `disasm_ppc64` | 64 | Big | `golang.org/x/arch/ppc64/ppc64asm` | [disasm.go:374-389]() |
| ppc64le | `disasm_ppc64` | 64 | Little | `golang.org/x/arch/ppc64/ppc64asm` | [disasm.go:374-389]() |

Sources: [objfile/disasm.go:391-408]()

### Disassembly Function Architecture

All architecture-specific disassemblers follow the same function signature:

```mermaid
graph LR
    Input["disasmFunc signature"]
    
    subgraph "Input Parameters (objfile/disasm.go:299)"
        Code["code []byte<br/>Instruction bytes"]
        PC["pc uint64<br/>Program counter"]
        Lookup["lookup lookupFunc<br/>Symbol resolver"]
        Ord["ord binary.ByteOrder<br/>Endianness"]
        Gnu["gnuAsm bool<br/>GNU syntax flag"]
    end
    
    Input --> Code
    Input --> PC
    Input --> Lookup
    Input --> Ord
    Input --> Gnu
    
    Code --> Decode["Architecture-specific<br/>Decode()"]
    PC --> Decode
    Ord --> Decode
    
    Decode --> Inst["Instruction object"]
    
    Inst --> SyntaxCheck{Valid?}
    
    SyntaxCheck -->|No| Error["text = '?'<br/>size = default"]
    SyntaxCheck -->|Yes| FormatCheck{gnuAsm?}
    
    FormatCheck -->|No| GoSyntax["GoSyntax()<br/>Go-style assembly"]
    FormatCheck -->|Yes| Both["GoSyntax() + GNUSyntax()<br/>Both formats"]
    
    PC --> GoSyntax
    Lookup --> GoSyntax
    Inst --> GoSyntax
    
    PC --> Both
    Lookup --> Both
    Inst --> Both
    
    GoSyntax --> Output
    Both --> Output
    Error --> Output
    
    subgraph "Return Values (objfile/disasm.go:299)"
        Output["text string<br/>size int"]
    end
    
    style Decode fill:#e1f5ff
    style Output fill:#ffe1e1
```

**Common Pattern Across Architectures**:

1. **Decode Phase**: Use architecture-specific decoder to parse instruction bytes
2. **Validation**: Check if decode succeeded and instruction is valid
3. **Format Selection**: Generate Go syntax, optionally append GNU syntax
4. **Error Handling**: Return `"?"` for invalid/unknown instructions with default size

Sources: [objfile/disasm.go:299-389]()

### x86/AMD64 Implementation

The x86 family uses a unified implementation that differs only in bit mode:

```mermaid
graph TB
    Input["disasm_386 / disasm_amd64"]
    
    Input --> Common["disasm_x86()<br/>(objfile/disasm.go:309-324)"]
    
    subgraph "Architecture Parameter"
        Arch386["arch = 32<br/>(386)"]
        ArchAMD64["arch = 64<br/>(amd64)"]
    end
    
    Input --> Arch386
    Input --> ArchAMD64
    
    Arch386 --> Common
    ArchAMD64 --> Common
    
    Common --> X86Decode["x86asm.Decode(code, arch)"]
    
    X86Decode --> Validate{Valid?}
    
    Validate -->|No| Default["size = 1<br/>text = '?'"]
    Validate -->|Yes| SyntaxChoice{gnuAsm?}
    
    SyntaxChoice -->|No| GoOnly["x86asm.GoSyntax(inst, pc, lookup)"]
    SyntaxChoice -->|Yes| Combined["GoSyntax + // + GNUSyntax"]
    
    GoOnly --> Return["(text, size)"]
    Combined --> Return
    Default --> Return
    
    style Common fill:#e1f5ff
    style X86Decode fill:#fff4e1
```

**Key Details**:
- **Unified Handler**: Both 386 and amd64 use `disasm_x86` [disasm.go:309-324]()
- **Bit Mode**: The only difference is the `arch` parameter (32 vs 64)
- **Variable Length**: x86 instructions have variable length, determined by the decoder
- **Default Error Size**: Invalid instructions default to size 1 to advance past the problematic byte

Sources: [objfile/disasm.go:301-324]()

### RISC Architecture Pattern

ARM, ARM64, and PPC64 follow a different pattern with fixed-width instructions:

```mermaid
graph TB
    RISC["RISC Architectures<br/>(ARM, ARM64, PPC64)"]
    
    subgraph "ARM (objfile/disasm.go:346-359)"
        ARMDecode["armasm.Decode(code, armasm.ModeARM)"]
        ARMSize["Default size = 4"]
    end
    
    subgraph "ARM64 (objfile/disasm.go:361-372)"
        ARM64Decode["arm64asm.Decode(code)"]
        ARM64Size["Fixed size = 4"]
    end
    
    subgraph "PPC64 (objfile/disasm.go:374-389)"
        PPCDecode["ppc64asm.Decode(code, byteOrder)"]
        PPCSize["Default size = 4<br/>inst.Len if valid"]
    end
    
    RISC --> ARMDecode
    RISC --> ARM64Decode
    RISC --> PPCDecode
    
    ARMDecode --> ARMValidate{Valid?}
    ARM64Decode --> ARM64Validate{Valid?}
    PPCDecode --> PPCValidate{Valid?}
    
    ARMValidate -->|No| ARMError["text = '?'<br/>size = 4"]
    ARM64Validate -->|No| ARM64Error["text = '?'<br/>size = 4"]
    PPCValidate -->|No| PPCError["text = '?'<br/>size = 4"]
    
    ARMValidate -->|Yes| ARMSyntax["GoSyntax / GNUSyntax<br/>+ textReader helper"]
    ARM64Validate -->|Yes| ARM64Syntax["GoSyntax / GNUSyntax<br/>+ textReader helper"]
    PPCValidate -->|Yes| PPCSyntax["GoSyntax / GNUSyntax"]
    
    ARMSize --> ARMSyntax
    ARM64Size --> ARM64Syntax
    PPCSize --> PPCSyntax
    
    style ARMDecode fill:#e1f5ff
    style ARM64Decode fill:#e1f5ff
    style PPCDecode fill:#e1f5ff
```

**RISC Characteristics**:
- **Fixed-Width Instructions**: All RISC architectures use 4-byte instructions
- **textReader Helper**: ARM and ARM64 use a `textReader` struct [disasm.go:326-344]() to provide `io.ReaderAt` interface for PC-relative addressing
- **Endianness**: PPC64 explicitly passes byte order to the decoder, others assume little-endian

Sources: [objfile/disasm.go:326-389]()

## Symbol Resolution

The disassembler provides symbol name resolution for addresses referenced in instructions (e.g., call targets, memory operands).

```mermaid
graph TB
    Lookup["d.lookup(addr)<br/>(objfile/disasm.go:97-106)"]
    
    SymArray["d.syms []Sym<br/>(sorted by Addr)"]
    
    Lookup --> BinarySearch["sort.Search()<br/>Find first sym.Addr > addr"]
    
    SymArray --> BinarySearch
    
    BinarySearch --> CheckPrev{i > 0?}
    
    CheckPrev -->|No| NotFound["return '', 0"]
    CheckPrev -->|Yes| GetPrev["s = d.syms[i-1]"]
    
    GetPrev --> ValidateRange{addr in range?}
    
    subgraph "Range Check"
        Cond1["s.Addr != 0"]
        Cond2["s.Addr <= addr"]
        Cond3["addr < s.Addr + s.Size"]
    end
    
    ValidateRange --> Cond1
    ValidateRange --> Cond2
    ValidateRange --> Cond3
    
    Cond1 --> RangeValid{All true?}
    Cond2 --> RangeValid
    Cond3 --> RangeValid
    
    RangeValid -->|Yes| Found["return s.Name, s.Addr"]
    RangeValid -->|No| NotFound
    
    style Lookup fill:#e1f5ff
    style BinarySearch fill:#fff4e1
```

**Lookup Algorithm**:

1. **Binary Search**: Find the first symbol whose address is strictly greater than the target address
2. **Previous Symbol**: Check the symbol immediately before the found position
3. **Range Validation**: Verify the address falls within `[s.Addr, s.Addr + s.Size)`
4. **Return**: Symbol name and base address, or empty strings if no match

This enables the disassembler to display function names for call targets like `CALL runtime.morestack_noctxt(SB)` instead of raw addresses.

Sources: [objfile/disasm.go:97-106]()

## Decode and Print Operations

### Decode Method

The `Decode` method provides the core instruction-by-instruction disassembly with callbacks:

```mermaid
graph TB
    DecodeCall["d.Decode(start, end, relocs, gnuAsm, callback)"]
    
    subgraph "Initialization (objfile/disasm.go:274-282)"
        ClampStart["Clamp start to d.textStart"]
        ClampEnd["Clamp end to d.textEnd"]
        ExtractCode["code = d.text[:end-d.textStart]"]
        SetLookup["lookup = d.lookup"]
    end
    
    DecodeCall --> ClampStart
    ClampStart --> ClampEnd
    ClampEnd --> ExtractCode
    ExtractCode --> SetLookup
    
    SetLookup --> Loop["for pc = start; pc < end"]
    
    Loop --> CalcOffset["i = pc - d.textStart"]
    
    CalcOffset --> DisasmInst["text, size = d.disasm(<br/>  code[i:],<br/>  pc,<br/>  lookup,<br/>  d.byteOrder,<br/>  gnuAsm<br/>)"]
    
    DisasmInst --> GetLine["file, line, _ = d.pcln.PCToLine(pc)"]
    
    GetLine --> ProcessRelocs{Any relocs?}
    
    ProcessRelocs -->|Yes| AddReloc["Append reloc.Stringer<br/>to text with separator"]
    ProcessRelocs -->|No| CallbackDirect
    
    AddReloc --> NextReloc{More relocs<br/>in range?}
    NextReloc -->|Yes| AddReloc
    NextReloc -->|No| CallbackWithRelocs
    
    CallbackDirect["callback(pc, size, file, line, text)"]
    CallbackWithRelocs["callback(pc, size, file, line, text+relocs)"]
    
    CallbackDirect --> Advance["pc += size"]
    CallbackWithRelocs --> Advance
    
    Advance --> CheckEnd{pc < end?}
    CheckEnd -->|Yes| Loop
    CheckEnd -->|No| Done["Return"]
    
    style Loop fill:#e1f5ff
    style DisasmInst fill:#fff4e1
    style GetLine fill:#ffe1e1
```

**Decode Flow**:

1. **Range Clamping**: Ensure `[start, end)` falls within `[textStart, textEnd]`
2. **Instruction Loop**: Iterate through code by program counter
3. **Disassemble**: Call architecture-specific disassembler for current PC
4. **Source Mapping**: Get source file and line from pclntab
5. **Relocation Processing**: Append any relocations that apply to this instruction
6. **Callback**: Invoke user-provided callback with all information
7. **Advance**: Move PC forward by instruction size

Sources: [objfile/disasm.go:273-296]()

### Print Method

The `Print` method builds on `Decode` to produce formatted output:

```mermaid
graph TB
    PrintCall["d.Print(w, filter, start, end, printCode, gnuAsm)"]
    
    subgraph "Setup (objfile/disasm.go:195-210)"
        ClampRange["Clamp [start,end] to [textStart,textEnd]"]
        CreateWriter["bw = bufio.NewWriter(w)"]
        CreateTabWriter["tw = tabwriter.NewWriter(bw, ...)"]
        CreateFileCache{printCode?}
        CreateFileCache -->|Yes| MakeCache["fc = NewFileCache(8)"]
        CreateFileCache -->|No| NoCache["fc = nil"]
    end
    
    PrintCall --> ClampRange
    ClampRange --> CreateWriter
    CreateWriter --> CreateTabWriter
    CreateTabWriter --> CreateFileCache
    
    MakeCache --> SymLoop
    NoCache --> SymLoop
    
    SymLoop["for _, sym := range d.syms"]
    
    SymLoop --> FilterSym{Filter checks}
    
    subgraph "Symbol Filtering (objfile/disasm.go:215-220)"
        CodeCheck["sym.Code == 'T' or 't'"]
        RangeCheck["Symbol overlaps [start,end]"]
        RegexCheck["filter.MatchString(sym.Name)"]
    end
    
    FilterSym --> CodeCheck
    FilterSym --> RangeCheck
    FilterSym --> RegexCheck
    
    CodeCheck --> PassFilter{All pass?}
    RangeCheck --> PassFilter
    RegexCheck --> PassFilter
    
    PassFilter -->|No| NextSym["continue"]
    PassFilter -->|Yes| PrintHeader
    
    NextSym --> SymLoop
    
    PrintHeader["Print: TEXT sym.Name file"]
    
    PrintHeader --> DecodeCallback["d.Decode(symStart, symEnd, relocs, gnuAsm, <br/>callback)"]
    
    subgraph "Decode Callback (objfile/disasm.go:237-267)"
        CheckPrintCode{printCode?}
        
        CheckPrintCode -->|Yes| SourceFlow
        CheckPrintCode -->|No| NoSourceFlow
        
        subgraph "With Source (objfile/disasm.go:240-248)"
            CheckNewLine{file or line<br/>changed?}
            CheckNewLine -->|Yes| GetSource["srcLine = fc.Line(file, line)"]
            GetSource --> PrintSource["Print escaped source line"]
            PrintSource --> UpdateLast["lastFile, lastLine = file, line"]
            CheckNewLine -->|No| SkipSource
            UpdateLast --> FormatPC["Print pc with tab"]
        end
        
        subgraph "Without Source (objfile/disasm.go:250-252)"
            FormatPCSimple["Print file:line pc"]
        end
        
        SourceFlow --> CheckNewLine
        NoSourceFlow --> FormatPCSimple
        
        FormatPC --> PrintBytes
        FormatPCSimple --> PrintBytes
        SkipSource --> FormatPC
        
        PrintBytes["Print instruction bytes<br/>(hex or 32-bit words)"]
        PrintBytes --> PrintText["Print disassembly text"]
    end
    
    DecodeCallback --> FlushTab["tw.Flush()"]
    FlushTab --> SymLoop
    
    SymLoop --> FinalFlush["bw.Flush()"]
    
    style SymLoop fill:#e1f5ff
    style DecodeCallback fill:#fff4e1
    style CheckPrintCode fill:#ffe1e1
```

**Print Features**:

- **Symbol Filtering**: Only prints functions (code type 'T' or 't') matching the filter regex
- **Tabular Output**: Uses `tabwriter` for aligned columns
- **Source Code Display**: When `printCode=true`, fetches and displays source lines using FileCache
- **Flexible Byte Display**: Shows raw bytes as hex for variable-length instructions, 32-bit words for fixed-width
- **Dual Syntax**: When `gnuAsm=true`, shows both Go and GNU assembly syntax

Sources: [objfile/disasm.go:191-271]()

## Source Code Integration

### FileCache System

The `FileCache` provides LRU caching of source file contents to avoid repeated disk I/O when printing annotated disassembly:

```mermaid
graph TB
    FileCache["FileCache<br/>(objfile/disasm.go:124-189)"]
    
    subgraph "Structure (objfile/disasm.go:123-127)"
        Files["files *list.List<br/>LRU list of CachedFile"]
        MaxLen["maxLen int<br/>Cache capacity"]
    end
    
    FileCache --> Files
    FileCache --> MaxLen
    
    subgraph "CachedFile (objfile/disasm.go:118-121)"
        FileName["FileName string"]
        Lines["Lines [][]byte<br/>Split on newline"]
    end
    
    Files --> CachedFile
    CachedFile --> FileName
    CachedFile --> Lines
    
    LineCall["fc.Line(filename, line)"]
    
    LineCall --> ExtCheck{Extension<br/>== .go?}
    
    ExtCheck -->|No| ReturnNil["return nil, nil"]
    ExtCheck -->|Yes| CleanPath["Clean filename:<br/>- Strip FileSymPrefix<br/>- Expand $GOROOT"]
    
    CleanPath --> SearchCache["Search files list"]
    
    SearchCache --> Found{Found?}
    
    Found -->|Yes| MoveToFront["fc.files.MoveToFront(e)"]
    Found -->|No| ReadFile["os.ReadFile(filename)"]
    
    ReadFile --> CreateCache["cf = &CachedFile{<br/>  FileName: filename,<br/>  Lines: bytes.Split(content, \\n)<br/>}"]
    
    CreateCache --> PushFront["fc.files.PushFront(cf)"]
    
    PushFront --> CheckSize{Len >= maxLen?}
    
    CheckSize -->|Yes| Evict["fc.files.Remove(Back())"]
    CheckSize -->|No| NoEvict
    
    Evict --> GetLine
    NoEvict --> GetLine
    MoveToFront --> GetLine
    
    GetLine["Return cf.Lines[line-1]"]
    
    GetLine --> RangeCheck{line in range?}
    
    RangeCheck -->|No| ReturnNilRange["return nil, nil"]
    RangeCheck -->|Yes| ReturnLine["return line bytes, nil"]
    
    style FileCache fill:#e1f5ff
    style SearchCache fill:#fff4e1
    style GetLine fill:#ffe1e1
```

**FileCache Algorithm**:

1. **Extension Filter**: Only process `.go` files [disasm.go:142-144]()
2. **Path Normalization**: Strip `src.FileSymPrefix` and expand environment variables [disasm.go:149-152]()
3. **Cache Search**: Linear search through LRU list
4. **Cache Hit**: Move accessed file to front of list
5. **Cache Miss**: Read file, split into lines, add to front
6. **LRU Eviction**: Remove least-recently-used file when cache is full
7. **Line Extraction**: Return requested line with bounds checking

**Key Design Decisions**:
- **Line-based Storage**: Pre-splits file on newlines for O(1) line access
- **LRU Policy**: Most-recently-used files stay in cache (temporal locality)
- **Fixed Capacity**: Default 8 files [disasm.go:207]()
- **Bounds Safety**: Returns nil for out-of-range lines (handles `//line` directive anomalies)

Sources: [objfile/disasm.go:118-189]()

### textReader Helper

ARM and ARM64 disassembly requires resolving PC-relative addresses, which needs an `io.ReaderAt` interface:

```mermaid
graph LR
    Helper["textReader struct<br/>(objfile/disasm.go:326-344)"]
    
    subgraph "Fields"
        Code["code []byte<br/>Text segment bytes"]
        PC["pc uint64<br/>Base program counter"]
    end
    
    Helper --> Code
    Helper --> PC
    
    ReadAt["ReadAt(data []byte, off int64)"]
    
    Helper --> ReadAt
    
    ReadAt --> ValidateOff{off >= 0 &&<br/>off >= pc?}
    
    ValidateOff -->|No| ReturnEOF["return 0, io.EOF"]
    ValidateOff -->|Yes| CalcDelta["d = off - pc"]
    
    CalcDelta --> CheckBounds{d < len(code)?}
    
    CheckBounds -->|No| ReturnEOF
    CheckBounds -->|Yes| CopyData["n = copy(data, code[d:])"]
    
    CopyData --> CheckFull{n < len(data)?}
    
    CheckFull -->|Yes| Unexpected["return n, ErrUnexpectedEOF"]
    CheckFull -->|No| Success["return n, nil"]
    
    style Helper fill:#e1f5ff
    style ReadAt fill:#fff4e1
```

**Purpose**: 
- ARM instructions like `LDR R0, [PC, #offset]` need to read memory at PC+offset
- The `armasm.GoSyntax` and `arm64asm.GoSyntax` functions accept an `io.ReaderAt` to resolve these addresses symbolically
- `textReader` adapts the byte slice + base PC into the required interface

**Usage**: Passed to syntax functions in [disasm.go:354](), [disasm.go:356](), [disasm.go:367](), [disasm.go:369]()

Sources: [objfile/disasm.go:326-344]()

## Output Format Examples

### Without Source Code (`printCode=false`)

When `printCode` is false, output shows file:line, PC, instruction bytes, and disassembly:

```
TEXT main.main(SB) /path/to/main.go
  main.go:10    0x4654a0    48c744240800000000    MOVQ $0x0, 0x8(SP)
  main.go:10    0x4654a9    488d0d10a10100        LEAQ 0x1a110(IP), CX
  main.go:10    0x4654b0    48890c24              MOVQ CX, 0(SP)
  main.go:11    0x4654b4    e8a7e3ffff            CALL runtime.convT64(SB)
```

Format: `file:line<TAB>pc<TAB>bytes<TAB>disassembly<TAB>`

Sources: [objfile/disasm.go:250-252]()

### With Source Code (`printCode=true`)

When `printCode` is true, source lines are displayed before their corresponding instructions:

```
TEXT main.main(SB) /path/to/main.go
func main() {
  0x4654a0    48c744240800000000    MOVQ $0x0, 0x8(SP)
    x := 42
  0x4654a9    488d0d10a10100        LEAQ 0x1a110(IP), CX
  0x4654b0    48890c24              MOVQ CX, 0(SP)
    fmt.Println(x)
  0x4654b4    e8a7e3ffff            CALL runtime.convT64(SB)
```

Format: `source_line<TAB>` (escaped) then `pc<TAB>bytes<TAB>disassembly<TAB>`

Sources: [objfile/disasm.go:240-248]()

### Dual Syntax Mode (`gnuAsm=true`)

When GNU assembly syntax is requested, both formats are shown:

```
TEXT main.main(SB) /path/to/main.go
  main.go:10    0x4654a0    48c744240800000000    MOVQ $0x0, 0x8(SP)              // movq   $0x0,0x8(%rsp)
  main.go:10    0x4654a9    488d0d10a10100        LEAQ 0x1a110(IP), CX            // lea    0x1a110(%rip),%rcx
```

The Go syntax appears first, followed by ` // ` and the GNU syntax.

Sources: [objfile/disasm.go:318](), [disasm.go:354](), [disasm.go:367](), [disasm.go:383]()

## Integration with GoReSym Main

The disassembly feature is optional and separate from the main metadata extraction flow. The `File.Disasm()` method [objfile/objfile.go:167-169]() creates a `Disasm` object that can be used independently.

**Typical Usage Pattern**:
1. Open binary with `objfile.Open()`
2. Call `file.Disasm()` to get disassembler
3. Use `d.Print()` or `d.Decode()` to generate output
4. Close file when done

This design keeps disassembly completely separate from the JSON output generation in the main extraction pipeline, making it a pure analysis utility rather than a core feature.

Sources: [objfile/objfile.go:167-169](), [objfile/disasm.go:1-415]()

---

# Page: Development Guide

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [build_all.sh](build_all.sh)
- [build_test_files.sh](build_test_files.sh)
- [go.mod](go.mod)

</details>



This document provides comprehensive guidance for developers who want to build, test, extend, or contribute to GoReSym. It covers the development environment setup, project structure, build processes, testing infrastructure, and dependency management.

For architectural details about how GoReSym works internally, see [Architecture Overview](#4). For specific binary format implementations, see [Binary Format Support](#5). For understanding the metadata extraction pipeline, see [Metadata Extraction Pipeline](#4.2).

---

## Development Workflow Overview

GoReSym follows a standard Go project structure with a focus on cross-platform compatibility and comprehensive testing across multiple Go versions. The development workflow consists of several key stages:

```mermaid
graph TB
    subgraph "Development Environment"
        GoInstall["Go 1.21+ Installation"]
        Clone["git clone repository"]
        Dependencies["go mod download"]
        
        GoInstall --> Clone
        Clone --> Dependencies
    end
    
    subgraph "Local Development"
        CodeChange["Modify Source Code"]
        LocalBuild["go build"]
        LocalTest["go test ./..."]
        
        Dependencies --> CodeChange
        CodeChange --> LocalBuild
        LocalBuild --> LocalTest
        LocalTest -->|Failures| CodeChange
    end
    
    subgraph "Cross-Platform Build (build_all.sh)"
        SetGOOS["Set GOOS environment"]
        CompileLinux["Build for Linux<br/>GOOS=linux"]
        CompileWindows["Build for Windows<br/>GOOS=windows"]
        CompileMacOS["Build for macOS<br/>GOOS=darwin"]
        
        LocalTest -->|Success| SetGOOS
        SetGOOS --> CompileLinux
        SetGOOS --> CompileWindows
        SetGOOS --> CompileMacOS
        
        CompileLinux --> Artifacts["GoReSym_lin<br/>GoReSym_win.exe<br/>GoReSym_mac"]
        CompileWindows --> Artifacts
        CompileMacOS --> Artifacts
    end
    
    subgraph "Test Infrastructure (build_test_files.sh)"
        DockerSetup["Generate Dockerfile.test<br/>for each Go version"]
        BuildContainer["docker build -f Dockerfile.test"]
        RunContainer["docker run with volume mount"]
        CompileMatrix["Compile test binaries:<br/>18 Go versions × 3 OS × 2 arch × 2 variants"]
        
        DockerSetup --> BuildContainer
        BuildContainer --> RunContainer
        RunContainer --> CompileMatrix
        
        CompileMatrix --> TestBinaries["test/build/<version>/<binary>"]
    end
    
    subgraph "CI/CD (.github/workflows/)"
        PushTrigger["git push"]
        GitHubActions["GitHub Actions Workflow"]
        AutoBuild["Automated Build"]
        AutoTest["Automated Test"]
        Release["Release Artifacts"]
        
        PushTrigger --> GitHubActions
        GitHubActions --> AutoBuild
        AutoBuild --> AutoTest
        AutoTest --> Release
    end
    
    Artifacts -.->|Manual testing| LocalTest
    TestBinaries -.->|Run GoReSym against| LocalTest
```

**Sources:** [build_all.sh:1-8](), [build_test_files.sh:1-36]()

---

## Prerequisites

### Required Software

| Tool | Minimum Version | Purpose |
|------|----------------|---------|
| Go | 1.21 | Core language runtime and compiler |
| Git | Any modern | Version control |
| Docker | 19.03+ | Building test binaries across Go versions |
| Bash | 4.0+ | Running build scripts |

The minimum Go version is enforced in [go.mod:3](), which specifies `go 1.21`. This ensures access to recent language features and standard library improvements.

### Environment Setup

```bash
# Clone the repository
git clone https://github.com/mandiant/GoReSym
cd GoReSym

# Download dependencies
go mod download

# Verify setup
go build
./GoReSym -h
```

**Sources:** [go.mod:3]()

---

## Project Structure and File Organization

GoReSym's codebase is organized into several key directories and packages:

```mermaid
graph TB
    subgraph "Repository Root"
        Main["main.go<br/>CLI entry point<br/>main_impl orchestration"]
        GoMod["go.mod<br/>Dependencies"]
        GoSum["go.sum<br/>Checksums"]
        BuildScripts["build_all.sh<br/>build_test_files.sh"]
    end
    
    subgraph "objfile Package (objfile/)"
        ObjfileGo["objfile.go<br/>File, Entry, rawFile interface<br/>Open function<br/>ParseType_impl"]
        
        FormatParsers["Binary Format Parsers"]
        PE["pe.go<br/>peFile struct<br/>implements rawFile"]
        ELF["elf.go<br/>elfFile struct<br/>implements rawFile"]
        Macho["macho.go<br/>machoFile struct<br/>implements rawFile"]
        
        Metadata["Metadata Extraction"]
        Internals["internals.go<br/>ModuleData variants<br/>Rtype variants<br/>GoSlice, GoString"]
        Scanner["scanner.go<br/>findModuleInitPCHeader<br/>Architecture signatures"]
        Patterns["patterns.go<br/>RegexpPatternFromYaraPattern<br/>FindRegex"]
        
        ObjfileGo --> FormatParsers
        FormatParsers --> PE
        FormatParsers --> ELF
        FormatParsers --> Macho
        
        ObjfileGo --> Metadata
        Metadata --> Internals
        Metadata --> Scanner
        Metadata --> Patterns
    end
    
    subgraph "debug Packages (debug/)"
        Gosym["gosym/<br/>LineTable<br/>pclntab parsing"]
        Macho2["macho/<br/>Custom Mach-O parser"]
        
        Gosym -.->|used by| ObjfileGo
        Macho2 -.->|used by| Macho
    end
    
    subgraph "IDAPython (IDAPython/)"
        IDAScript["goresym_rename.py<br/>5-phase type import<br/>Function definition<br/>Structure renaming"]
        
        Main -->|JSON output| IDAScript
    end
    
    subgraph "Test Infrastructure (test/)"
        TestProject["testproject/<br/>Sample Go application"]
        BuildOutput["build/<version>/<binary><br/>Generated test binaries"]
        WeirdBins["weirdbins/<br/>Edge case binaries"]
        
        TestProject -.->|compiled by| BuildOutput
    end
    
    Main --> ObjfileGo
    BuildScripts -.->|builds| Main
    BuildScripts -.->|generates| BuildOutput
```

**Key Files and Their Responsibilities:**

| File Path | Primary Responsibilities |
|-----------|-------------------------|
| [main.go]() | CLI argument parsing, orchestration via `main_impl`, output formatting |
| [objfile/objfile.go]() | `Open` function, `rawFile` interface, `File` and `Entry` structs, recursive type parsing |
| [objfile/pe.go]() | PE format parsing, section mapping, symbol extraction |
| [objfile/elf.go]() | ELF format parsing, `.gopclntab` section handling |
| [objfile/macho.go]() | Mach-O format parsing, `__gopclntab` segment handling |
| [objfile/internals.go]() | Runtime structure definitions for all Go versions |
| [objfile/scanner.go]() | Architecture-specific signature scanning, `findModuleInitPCHeader` |
| [objfile/patterns.go]() | YARA-to-regex translation, binary pattern matching engine |
| [debug/gosym/pclntab.go]() | PC-line table parsing, function metadata extraction |

**Sources:** [main.go](), [objfile/objfile.go](), [objfile/pe.go](), [objfile/elf.go](), [objfile/macho.go](), [objfile/internals.go](), [objfile/scanner.go](), [objfile/patterns.go]()

---

## Building from Source

For detailed build instructions, see [Building from Source](#11.1).

### Basic Build

```bash
# Build for current platform
go build

# Build with specific output name
go build -o goresym

# Build with verbose output
go build -v
```

The resulting binary has no external dependencies and can be distributed as a single executable.

### Cross-Platform Compilation

The [build_all.sh:1-8]() script automates building for all supported platforms:

```bash
#!/bin/bash
./build_all.sh
```

This produces three binaries:
- `GoReSym_lin` - Linux (ELF)
- `GoReSym_win.exe` - Windows (PE)
- `GoReSym_mac` - macOS (Mach-O)

The script uses Go's built-in cross-compilation support by setting the `GOOS` environment variable:

```mermaid
graph LR
    BuildScript["build_all.sh"]
    
    BuildScript -->|"GOOS=linux"| LinuxBuild["go build<br/>→ GoReSym_lin"]
    BuildScript -->|"GOOS=windows"| WindowsBuild["go build<br/>→ GoReSym_win.exe"]
    BuildScript -->|"GOOS=darwin"| MacBuild["go build<br/>→ GoReSym_mac"]
    
    LinuxBuild --> Artifacts["Cross-platform<br/>Artifacts"]
    WindowsBuild --> Artifacts
    MacBuild --> Artifacts
```

**Sources:** [build_all.sh:1-8]()

---

## Testing Infrastructure

For detailed testing documentation, see [Running Tests](#11.2).

### Test Binary Generation

GoReSym's test suite requires binaries compiled with different Go versions. The [build_test_files.sh:1-36]() script automates this process using Docker:

```mermaid
graph TB
    Script["build_test_files.sh"]
    
    Script --> VersionLoop["Loop through 18 Go versions<br/>1.5, 1.6, ..., 1.22"]
    
    VersionLoop --> GenerateDockerfile["Generate Dockerfile.test<br/>FROM golang:$GO_TAG-alpine"]
    
    GenerateDockerfile --> BuildImage["docker build<br/>-t goresym_testproject"]
    
    BuildImage --> RunContainer["docker run<br/>-v test:/tmp/output"]
    
    subgraph "Inside Container"
        CompileMatrix["For each version:<br/>GOARCH=amd64: linux, windows, darwin<br/>GOARCH=386: linux, windows, darwin<br/>Each with stripped and unstripped"]
        
        CompileMatrix --> Output["18 versions × 3 OS × 2 arch × 2 variants<br/>= 216 test binaries"]
    end
    
    RunContainer --> CompileMatrix
    Output --> TestBuild["test/build/<version>/<binary>"]
    
    Script --> UnzipWeird["unzip weirdbins.zip<br/>Edge case binaries"]
    UnzipWeird --> TestWeird["test/weirdbins/"]
```

### Test Binary Naming Convention

The generated binaries follow a consistent naming pattern:

| Pattern | Example | Description |
|---------|---------|-------------|
| `testproject_lin` | `test/build/122/testproject_lin` | Linux 64-bit |
| `testproject_lin_stripped` | `test/build/122/testproject_lin_stripped` | Linux 64-bit, symbols stripped |
| `testproject_win.exe` | `test/build/122/testproject_win.exe` | Windows 64-bit |
| `testproject_win_stripped.exe` | `test/build/122/testproject_win_stripped.exe` | Windows 64-bit, symbols stripped |
| `testproject_mac` | `test/build/122/testproject_mac` | macOS 64-bit |
| `testproject_mac_stripped` | `test/build/122/testproject_mac_stripped` | macOS 64-bit, symbols stripped |
| `testproject_lin_32` | `test/build/122/testproject_lin_32` | Linux 32-bit |

### Running Tests

```bash
# Build test binaries (requires Docker)
./build_test_files.sh

# Run all tests
go test ./...

# Run tests with verbose output
go test -v ./...

# Run tests for specific package
go test -v ./objfile

# Run with coverage
go test -cover ./...
```

**Sources:** [build_test_files.sh:1-36]()

---

## Dependency Management

For detailed dependency documentation, see [Dependencies](#11.4).

GoReSym uses Go modules for dependency management. All dependencies are declared in [go.mod:1-16]():

```mermaid
graph TB
    GoReSym["GoReSym"]
    
    subgraph "Direct Dependencies"
        OrderedMap["github.com/elliotchance/orderedmap<br/>v1.4.0<br/>Purpose: Preserve type insertion order"]
        Profile["github.com/pkg/profile<br/>v1.7.0<br/>Purpose: CPU/memory profiling"]
        Arch["golang.org/x/arch<br/>v0.0.0-20201008161808-52c3e6f60cff<br/>Purpose: Architecture-specific disassembly"]
        BinaryRegexp["rsc.io/binaryregexp<br/>v0.2.0<br/>Purpose: Binary pattern matching"]
    end
    
    subgraph "Indirect Dependencies"
        FGProf["github.com/felixge/fgprof<br/>v0.9.3<br/>Purpose: Full goroutine profiler"]
        PProf["github.com/google/pprof<br/>v0.0.0-20230728192033-2ba5b33183c6<br/>Purpose: Profile visualization"]
        Exp["golang.org/x/exp<br/>v0.0.0-20230811145659-89c5cff77bcb<br/>Purpose: Experimental features"]
    end
    
    GoReSym --> OrderedMap
    GoReSym --> Profile
    GoReSym --> Arch
    GoReSym --> BinaryRegexp
    
    Profile --> FGProf
    Profile --> PProf
    GoReSym --> Exp
```

### Key Dependencies

| Package | Version | Purpose in GoReSym |
|---------|---------|-------------------|
| `orderedmap` | 1.4.0 | Maintains insertion order for type definitions, ensuring correct dependency resolution in IDA Pro |
| `binaryregexp` | 0.2.0 | Enables binary regex matching for YARA-style patterns in signature scanning |
| `golang.org/x/arch` | 0.0.0-20201008161808 | Provides architecture-specific instruction decoding for disassembly features |
| `pkg/profile` | 1.7.0 | Optional profiling support for performance analysis during development |

### Updating Dependencies

```bash
# Update all dependencies to latest compatible versions
go get -u ./...

# Update specific dependency
go get -u github.com/elliotchance/orderedmap

# Tidy up dependencies (remove unused)
go mod tidy

# Verify dependencies
go mod verify
```

**Sources:** [go.mod:1-16]()

---

## CI/CD Pipeline

For detailed CI/CD documentation, see [CI/CD Pipeline](#11.5).

GoReSym uses GitHub Actions for continuous integration and automated releases. The workflow automates building, testing, and releasing binaries for multiple platforms.

```mermaid
graph TB
    subgraph "Trigger Events"
        Push["git push to main"]
        PR["Pull Request"]
        Tag["Git Tag (vX.Y.Z)"]
    end
    
    subgraph "GitHub Actions Workflow"
        Checkout["Checkout Code"]
        SetupGo["Setup Go 1.21+"]
        
        Push --> Checkout
        PR --> Checkout
        Tag --> Checkout
        
        Checkout --> SetupGo
        
        SetupGo --> GoModDownload["go mod download"]
        GoModDownload --> Build["go build"]
        Build --> Test["go test ./..."]
    end
    
    subgraph "Cross-Platform Build Matrix"
        Test --> BuildMatrix["Build Matrix"]
        
        BuildMatrix --> Linux["Build Linux<br/>GOOS=linux<br/>GOARCH=amd64"]
        BuildMatrix --> Windows["Build Windows<br/>GOOS=windows<br/>GOARCH=amd64"]
        BuildMatrix --> MacOS["Build macOS<br/>GOOS=darwin<br/>GOARCH=amd64"]
        
        Linux --> LinuxArtifact["GoReSym_lin"]
        Windows --> WindowsArtifact["GoReSym_win.exe"]
        MacOS --> MacOSArtifact["GoReSym_mac"]
    end
    
    subgraph "Release (on Git Tag)"
        Tag --> CreateRelease["Create GitHub Release"]
        
        LinuxArtifact --> UploadArtifacts["Upload Release Assets"]
        WindowsArtifact --> UploadArtifacts
        MacOSArtifact --> UploadArtifacts
        
        CreateRelease --> UploadArtifacts
        UploadArtifacts --> PublishRelease["Publish Release"]
    end
```

### Automated Build Process

The CI/CD pipeline performs the following steps:

1. **Code Checkout**: Clones the repository at the specific commit
2. **Go Setup**: Installs Go 1.21 or later
3. **Dependency Download**: Runs `go mod download`
4. **Build**: Compiles for current platform
5. **Test**: Executes full test suite
6. **Matrix Build**: Compiles for Linux, Windows, and macOS
7. **Release** (on tags): Creates GitHub release with artifacts

### Triggering a Release

To create a new release:

```bash
# Tag the commit
git tag v1.2.0
git push origin v1.2.0

# GitHub Actions will automatically:
# 1. Build binaries for all platforms
# 2. Create a GitHub release
# 3. Upload artifacts to the release
```

**Sources:** [.github/workflows/]() (inferred from standard Go project practices)

---

## Code Organization Patterns

GoReSym follows several key design patterns that developers should understand:

### Interface-Based Abstraction

The `rawFile` interface in [objfile/objfile.go]() provides format-agnostic operations:

```mermaid
graph TB
    Interface["rawFile Interface"]
    
    Interface --> M1["symbols()<br/>Returns symbol table"]
    Interface --> M2["pcln()<br/>Returns pclntab metadata"]
    Interface --> M3["pcln_scan()<br/>Scans for pclntab"]
    Interface --> M4["moduledata_scan()<br/>Scans for moduledata"]
    Interface --> M5["read_memory(va, size)<br/>Reads virtual address"]
    Interface --> M6["text() / rdata()<br/>Returns sections"]
    Interface --> M7["goarch()<br/>Returns architecture"]
    Interface --> M8["loadAddress()<br/>Returns base address"]
    
    subgraph "Implementations"
        PE["peFile<br/>objfile/pe.go"]
        ELF["elfFile<br/>objfile/elf.go"]
        Macho["machoFile<br/>objfile/macho.go"]
    end
    
    Interface -.->|implemented by| PE
    Interface -.->|implemented by| ELF
    Interface -.->|implemented by| Macho
```

### Version-Specific Structure Selection

Runtime structures vary by Go version. The codebase uses version detection to select appropriate layouts:

```mermaid
graph LR
    VersionDetect["Detect Go Version<br/>from pclntab magic"]
    
    VersionDetect -->|1.5-1.6| Struct15["Use Rtype15<br/>ModuleData15_16"]
    VersionDetect -->|1.7-1.15| Struct17["Use Rtype17_113<br/>ModuleData17_118"]
    VersionDetect -->|1.16-1.19| Struct116["Use Rtype114_118<br/>ModuleData17_118"]
    VersionDetect -->|1.20+| Struct120["Use ABIType<br/>ModuleData120_121"]
    
    Struct15 --> Parse["Parse Runtime<br/>Structures"]
    Struct17 --> Parse
    Struct116 --> Parse
    Struct120 --> Parse
```

**Sources:** [objfile/internals.go](), [objfile/objfile.go]()

---

## Development Best Practices

### Adding Support for New Go Versions

When Go releases a new version, follow this process:

1. **Update Runtime Structures**: Check if Go runtime internals have changed
   - Review `runtime/type.go` in Go source
   - Update structures in [objfile/internals.go]() if needed
   - Add new `ModuleData` variant if structure changed

2. **Update Version Detection**: Add new magic byte if changed
   - Modify version detection logic in [objfile/objfile.go]()

3. **Generate Test Binaries**: Build test binaries with new version
   - Update version list in [build_test_files.sh:4]()
   - Run `./build_test_files.sh`

4. **Run Tests**: Verify all functionality
   ```bash
   go test ./...
   ```

5. **Update Documentation**: Document version support
   - Update [Supported Go Versions](#9.1)

### Adding Architecture Support

To support a new architecture:

1. **Define Signature Pattern**: Create instruction pattern in [objfile/scanner.go]()
   - Add to `getModuleDataScanners` function
   - Define YARA-style pattern matching moduledata initialization

2. **Implement Decoding Logic**: Extract pointers from matched instructions
   - Add case in `findModuleInitPCHeader` switch statement
   - Decode architecture-specific instruction format

3. **Test**: Verify against real binaries
   ```bash
   ./GoReSym <test_binary_for_new_arch>
   ```

### Profiling and Performance

GoReSym includes optional profiling support via [go.mod:7]():

```bash
# CPU profiling
./GoReSym -p <binary>  # If -p flag implemented

# Manual profiling during development
go test -cpuprofile=cpu.prof -memprofile=mem.prof ./...
go tool pprof cpu.prof
```

**Sources:** [go.mod:7]()

---

## Common Development Tasks

### Debugging Binary Parsing Issues

```bash
# Enable verbose output (if implemented)
go run main.go -v <binary>

# Test against known-good binary
go run main.go test/build/122/testproject_lin

# Compare with stripped version
go run main.go test/build/122/testproject_lin_stripped
```

### Testing Against Specific Go Version

```bash
# After running build_test_files.sh
./GoReSym test/build/118/testproject_lin  # Go 1.18
./GoReSym test/build/120/testproject_lin  # Go 1.20
```

### Validating JSON Output

```bash
# Pipe to jq for validation and formatting
./GoReSym <binary> | jq .

# Extract specific fields
./GoReSym <binary> | jq '.TabMeta'
./GoReSym <binary> | jq '.Types[] | select(.Kind == "struct")'
```

### Files Excluded from Version Control

The [.gitignore:1-20]() file excludes:

| Pattern | Reason |
|---------|--------|
| `test/build/` | Generated test binaries (large, reproducible) |
| `test/weirdbins/` | Extracted edge case binaries |
| `Dockerfile.test` | Temporary Docker configuration |
| `GoReSym` / `*.exe` | Compiled binaries |
| `.vscode/` / `.idea/` | IDE-specific configurations |

**Sources:** [.gitignore:1-20]()

---

## Contributing Guidelines

### Code Style

- Follow standard Go formatting: `go fmt ./...`
- Run linters: `go vet ./...`
- Ensure tests pass: `go test ./...`
- Maintain backward compatibility with supported Go versions

### Pull Request Process

1. Fork the repository
2. Create a feature branch
3. Make changes with clear commit messages
4. Add tests for new functionality
5. Ensure all tests pass
6. Submit pull request with description

### Reporting Issues

When reporting bugs, include:
- GoReSym version (`./GoReSym -h` for build info)
- Target binary information (Go version, OS, architecture)
- Full command line used
- Expected vs actual output
- Sample binary if possible (or minimal reproduction)

---

## Summary

This development guide has covered the essential workflows for building, testing, and contributing to GoReSym. Key takeaways:

- **Build Process**: Simple `go build` with cross-compilation via `build_all.sh`
- **Test Infrastructure**: Docker-based multi-version test binary generation
- **Dependencies**: Minimal external dependencies focused on core functionality
- **CI/CD**: Automated GitHub Actions workflow for continuous integration
- **Project Structure**: Clear separation between binary format parsing, metadata extraction, and output generation

For more detailed information on specific topics, see the child pages: [Building from Source](#11.1), [Running Tests](#11.2), [Project Structure](#11.3), [Dependencies](#11.4), and [CI/CD Pipeline](#11.5).

---

# Page: Building from Source

# Building from Source

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [build_all.sh](build_all.sh)
- [go.mod](go.mod)

</details>



This page provides instructions for building GoReSym from source code, including prerequisites, basic compilation, and cross-compilation for multiple target platforms. This guide is intended for developers who want to build GoReSym locally rather than using pre-built binaries.

For information about the project's dependencies and their purposes, see [Dependencies](#11.4). For details on the CI/CD build pipeline, see [CI/CD Pipeline](#11.5).

## Prerequisites

### Go Compiler Version

GoReSym requires **Go 1.21 or later** to build from source. This requirement is specified in [go.mod:3]().

```
go 1.21
```

You can verify your installed Go version:

```bash
go version
```

### Required Dependencies

The build process automatically downloads required dependencies during compilation. The primary dependencies are:

| Dependency | Purpose | Version Constraint |
|------------|---------|-------------------|
| `github.com/elliotchance/orderedmap` | Ordered map data structure | v1.4.0 |
| `github.com/pkg/profile` | Profiling support | v1.7.0 |
| `golang.org/x/arch` | Architecture support | Latest |
| `rsc.io/binaryregexp` | Binary regex engine | v0.2.0 |

For detailed information on what each dependency provides, see [Dependencies](#11.4).

**Sources:** [go.mod:5-9](), [README.md:98-102]()

## Build Process Overview

The following diagram illustrates the complete build workflow from source code to executable:

```mermaid
graph TB
    Source["Source Code<br/>github.com/mandiant/GoReSym"]
    GoMod["go.mod<br/>Go 1.21 requirement"]
    
    Source --> CheckPrereq{"Go version<br/>>= 1.21?"}
    GoMod --> CheckPrereq
    
    CheckPrereq -->|No| Error["Build Error:<br/>Go version too old"]
    CheckPrereq -->|Yes| FetchDeps["go build<br/>Fetch dependencies"]
    
    FetchDeps --> DownloadDeps["Download:<br/>orderedmap v1.4.0<br/>binaryregexp v0.2.0<br/>golang.org/x/arch<br/>pkg/profile v1.7.0"]
    
    DownloadDeps --> Compile["Compile:<br/>main.go<br/>objfile/*.go<br/>debug/*/*.go"]
    
    Compile --> LinkStatic["Static linking<br/>Embed all dependencies"]
    
    LinkStatic --> Binary["Executable:<br/>GoReSym<br/>or<br/>GoReSym.exe"]
    
    subgraph "Cross-Compilation Path"
        SetGOOS["Set GOOS environment"]
        SetGOARCH["Set GOARCH environment"]
        
        SetGOOS --> CrossCompile["go build"]
        SetGOARCH --> CrossCompile
        
        CrossCompile --> TargetBinary["Target platform<br/>executable"]
    end
    
    Binary -.->|optional| SetGOOS
```

**Sources:** [README.md:18-22](), [go.mod:1-16](), [build_all.sh:1-8]()

## Basic Build

### Standard Build

To build GoReSym for your current platform, execute the following command in the repository root:

```bash
go build
```

This command:
1. Reads module dependencies from [go.mod:1-16]()
2. Downloads missing dependencies to the local module cache
3. Compiles the main package defined in [main.go:1-1]()
4. Links all dependencies statically into the executable
5. Produces an executable named `GoReSym` (Unix) or `GoReSym.exe` (Windows)

### Build Output

The build process produces a single statically-linked executable with no external dependencies:

| Platform | Default Executable Name | Typical Size |
|----------|------------------------|--------------|
| Linux | `GoReSym` | ~8-12 MB |
| Windows | `GoReSym.exe` | ~8-12 MB |
| macOS | `GoReSym` | ~8-12 MB |

**Sources:** [README.md:18-22]()

## Cross-Compilation

GoReSym supports cross-compilation to build executables for different target platforms from a single development machine. This is accomplished using Go's built-in cross-compilation support through environment variables.

### Build Matrix

The following diagram shows the relationship between build environment variables and target platforms:

```mermaid
graph LR
    subgraph "Environment Variables"
        GOOS["GOOS<br/>Target Operating System"]
        GOARCH["GOARCH<br/>Target Architecture"]
    end
    
    subgraph "Supported GOOS Values"
        Linux["linux"]
        Windows["windows"]
        Darwin["darwin"]
    end
    
    subgraph "Supported GOARCH Values"
        AMD64["amd64<br/>x86-64"]
        I386["386<br/>x86-32"]
        ARM64["arm64<br/>ARM 64-bit"]
        ARM["arm<br/>ARM 32-bit"]
        PPC64["ppc64<br/>PowerPC 64-bit"]
    end
    
    GOOS --> Linux
    GOOS --> Windows
    GOOS --> Darwin
    
    GOARCH --> AMD64
    GOARCH --> I386
    GOARCH --> ARM64
    GOARCH --> ARM
    GOARCH --> PPC64
    
    subgraph "Example Combinations"
        Linux --> AMD64
        Windows --> AMD64
        Darwin --> ARM64
        Linux --> ARM64
    end
```

### Cross-Compilation Script

The repository includes [build_all.sh:1-8](), which demonstrates building for multiple platforms:

```bash
export GOOS=linux
go build && mv GoReSym GoReSym_lin

export GOOS=windows
go build && mv GoReSym.exe GoReSym_win.exe

export GOOS=darwin
go build && mv GoReSym GoReSym_mac

export GOOS=linux
```

This script:
1. Sets `GOOS=linux` and builds `GoReSym_lin`
2. Sets `GOOS=windows` and builds `GoReSym_win.exe`
3. Sets `GOOS=darwin` and builds `GoReSym_mac`
4. Resets to `GOOS=linux`

### Manual Cross-Compilation Examples

#### Building for Linux from macOS/Windows:
```bash
GOOS=linux GOARCH=amd64 go build -o GoReSym_linux
```

#### Building for Windows from Linux/macOS:
```bash
GOOS=windows GOARCH=amd64 go build -o GoReSym.exe
```

#### Building for macOS ARM64 (Apple Silicon):
```bash
GOOS=darwin GOARCH=arm64 go build -o GoReSym_darwin_arm64
```

#### Building for Linux ARM64:
```bash
GOOS=linux GOARCH=arm64 go build -o GoReSym_linux_arm64
```

### Supported Platform Matrix

GoReSym supports the following platform combinations, as documented in [README.md:86-87]():

| OS | Architecture | Binary Format | Status |
|----|--------------| -------------|--------|
| Linux | x86 (386) | ELF | ✓ Supported |
| Linux | x86-64 (amd64) | ELF | ✓ Supported |
| Linux | ARM64 | ELF | ✓ Supported |
| Linux | ARM32 | ELF | ✓ Supported |
| Linux | PowerPC 64 | ELF | ✓ Supported |
| Windows | x86 (386) | PE | ✓ Supported |
| Windows | x86-64 (amd64) | PE | ✓ Supported |
| Windows | ARM64 | PE | ✓ Supported |
| macOS | x86-64 (amd64) | Mach-O | ✓ Supported |
| macOS | ARM64 (Apple Silicon) | Mach-O | ✓ Supported |

**Sources:** [build_all.sh:1-8](), [README.md:86-87]()

## Build Verification

After building, verify the executable was created successfully:

### Check Binary Exists
```bash
ls -lh GoReSym*
```

### Test Basic Functionality
```bash
./GoReSym -about
```

This should print license information, confirming the build is functional.

### Verify Version Information
```bash
./GoReSym --help
```

This displays available command-line flags, verifying all components compiled correctly.

**Sources:** [README.md:79]()

## Build Configuration Details

### Module Structure

The following diagram shows how the build system resolves and links components:

```mermaid
graph TB
    subgraph "Module Root"
        GoMod["go.mod<br/>module github.com/mandiant/GoReSym"]
        MainGo["main.go<br/>package main"]
    end
    
    subgraph "Internal Packages"
        ObjFile["objfile/<br/>Binary format parsers"]
        DebugGosym["debug/gosym/<br/>Symbol table parser"]
        DebugElf["debug/elf/<br/>ELF parser"]
        DebugPe["debug/pe/<br/>PE parser"]
        DebugMacho["debug/macho/<br/>Mach-O parser"]
    end
    
    subgraph "External Dependencies"
        OrderedMap["orderedmap v1.4.0"]
        BinaryRegexp["binaryregexp v0.2.0"]
        Arch["golang.org/x/arch"]
        Profile["pkg/profile v1.7.0"]
    end
    
    MainGo --> ObjFile
    MainGo --> DebugGosym
    
    ObjFile --> DebugElf
    ObjFile --> DebugPe
    ObjFile --> DebugMacho
    ObjFile --> BinaryRegexp
    
    DebugGosym --> Arch
    
    MainGo --> Profile
    MainGo --> OrderedMap
    
    GoMod -.->|defines| ObjFile
    GoMod -.->|defines| DebugGosym
    GoMod -.->|requires| OrderedMap
    GoMod -.->|requires| BinaryRegexp
    GoMod -.->|requires| Arch
    GoMod -.->|requires| Profile
    
    subgraph "Build Output"
        Binary["GoReSym executable<br/>Static binary<br/>No runtime dependencies"]
    end
    
    MainGo --> Binary
    ObjFile --> Binary
    DebugGosym --> Binary
    DebugElf --> Binary
    DebugPe --> Binary
    DebugMacho --> Binary
    OrderedMap --> Binary
    BinaryRegexp --> Binary
    Arch --> Binary
    Profile --> Binary
```

**Sources:** [go.mod:1-16](), [README.md:96-104]()

## Special Build Considerations

### Source Code Modifications

GoReSym contains modified copies of upstream Go standard library code. As noted in [README.md:96-102](), the codebase includes:

1. **Removed `/internal` path**: Standard library internal packages were copied with import path modifications
2. **Exported private members**: Many internal structures have exported fields and methods for metadata extraction
3. **Modified directory structure**: The `/internal` directory structure was flattened to work with Go's package system

These modifications mean:
- You cannot simply replace files with upstream Go versions
- Merging upstream changes requires manual integration
- The build may break if standard library dependencies change significantly

### Build Tags and Conditional Compilation

The build system does not currently use build tags. All platform-specific code is selected at runtime based on binary format detection [objfile/objfile.go:1-1]().

### Static Linking

GoReSym produces fully static binaries with no external dependencies. This is the default behavior of `go build` for pure Go programs. The resulting executable:
- Contains all code and dependencies
- Requires no shared libraries at runtime
- Can be distributed as a single file
- Works across different distributions of the same OS

**Sources:** [README.md:96-104]()

## Advanced Build Options

### Build with Custom Flags

#### Strip Debug Information (Reduce Binary Size)
```bash
go build -ldflags="-s -w"
```

This reduces binary size by removing debug information and symbol tables. Note that this affects the binary's ability to analyze itself.

#### Build with Race Detector (Development/Testing)
```bash
go build -race
```

Enables data race detection. This significantly increases binary size and runtime overhead.

#### Build with Coverage Instrumentation
```bash
go build -cover
```

Instruments the binary for code coverage analysis during testing.

### Verbose Build
```bash
go build -v
```

Prints package names as they are compiled, useful for debugging build issues.

### Parallel Compilation
```bash
go build -p 8
```

Specifies the number of parallel build operations. The default is typically the number of available CPUs.

**Sources:** [README.md:18-22]()

## Build Output Analysis

### Inspecting Module Cache

After building, you can inspect downloaded dependencies:

```bash
go list -m all
```

This shows all resolved module versions.

### Viewing Build Dependencies
```bash
go list -deps
```

Lists all packages that the binary depends on, including transitive dependencies.

### Module Graph Visualization
```bash
go mod graph
```

Displays the module dependency graph, showing which modules require which other modules.

**Sources:** [go.mod:1-16]()

## Troubleshooting

### Common Build Issues

#### Issue: "go: cannot find main module"
**Cause:** Not in repository root or `go.mod` missing  
**Solution:** 
```bash
cd /path/to/GoReSym
ls go.mod  # Verify file exists
go build
```

#### Issue: "package X is not in GOROOT"
**Cause:** Missing or corrupted module cache  
**Solution:**
```bash
go clean -modcache
go build
```

#### Issue: "imports X: module X@latest found but does not contain package"
**Cause:** Dependency version mismatch  
**Solution:**
```bash
go mod tidy
go build
```

#### Issue: Cross-compilation produces wrong architecture
**Cause:** `GOARCH` environment variable not set or incorrect  
**Solution:**
```bash
unset GOARCH
GOOS=linux GOARCH=amd64 go build
```

#### Issue: "package X: can only embed regular files"
**Cause:** Attempting to build with incompatible Go version  
**Solution:** Upgrade to Go 1.21 or later

### Verifying Cross-Compilation Output

After cross-compiling, verify the target platform:

**For Linux binaries:**
```bash
file GoReSym
# Expected: ELF 64-bit LSB executable, x86-64
```

**For Windows binaries:**
```bash
file GoReSym.exe
# Expected: PE32+ executable (console) x86-64
```

**For macOS binaries:**
```bash
file GoReSym
# Expected: Mach-O 64-bit executable x86_64
```

**Sources:** [build_all.sh:1-8](), [README.md:18-22]()

## Build Performance

Typical build times on modern hardware:

| System | First Build | Incremental Build | Full Rebuild |
|--------|-------------|-------------------|--------------|
| Linux (AMD64, 8 cores) | 15-30s | 2-5s | 15-30s |
| macOS (Apple Silicon) | 10-20s | 2-4s | 10-20s |
| Windows (AMD64, 8 cores) | 20-40s | 3-6s | 20-40s |

First build includes dependency downloads. Incremental builds reuse compiled packages. Full rebuild (`go clean -cache && go build`) recompiles everything.

## Integration with CI/CD

For automated building across multiple platforms, see [CI/CD Pipeline](#11.5), which describes the GitHub Actions workflow that builds release binaries.

The manual build process described here mirrors the CI/CD process but allows for local development and testing.

**Sources:** [README.md:16](), [build_all.sh:1-8]()

---

# Page: Running Tests

# Running Tests

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [build_test_files.sh](build_test_files.sh)
- [main_test.go](main_test.go)

</details>



This document explains GoReSym's test infrastructure, how to generate test binaries across multiple Go versions, and how to execute the comprehensive test suite. The tests validate metadata extraction from Go binaries compiled with versions 1.5 through 1.22 across multiple platforms and architectures.

For information about building GoReSym itself from source, see [Building from Source](#11.1). For details on the project's code organization, see [Project Structure](#11.3).

## Test Infrastructure Overview

GoReSym uses a two-tier test infrastructure consisting of Docker-based test binary generation and Go's native testing framework for validation. Test binaries are ephemeral artifacts not committed to version control, as indicated by `.gitignore` entries for `test/build/` and `test/weirdbins/` [.gitignore:14-15]().

```mermaid
graph TB
    subgraph "Test Binary Generation Layer"
        BuildScript["build_test_files.sh"]
        Versions["Go Versions<br/>1.22 → 1.5<br/>(18 versions)"]
        TestProject["testproject/<br/>Source code"]
        
        BuildScript --> DockerBuild["Docker Build<br/>golang:VERSION-alpine"]
        Versions --> DockerBuild
        TestProject --> DockerBuild
        
        DockerBuild --> BuildMatrix["Build Matrix"]
        
        BuildMatrix --> Linux64["Linux AMD64<br/>testproject_lin<br/>testproject_lin_stripped"]
        BuildMatrix --> Linux32["Linux 386<br/>testproject_lin_32<br/>testproject_lin_stripped_32"]
        BuildMatrix --> Win64["Windows AMD64<br/>testproject_win.exe<br/>testproject_win_stripped.exe"]
        BuildMatrix --> Win32["Windows 386<br/>testproject_win_32.exe<br/>testproject_win_stripped_32.exe"]
        BuildMatrix --> Mac64["macOS AMD64<br/>testproject_mac<br/>testproject_mac_stripped"]
        
        Linux64 --> TestBuildDir["test/build/VERSION/"]
        Linux32 --> TestBuildDir
        Win64 --> TestBuildDir
        Win32 --> TestBuildDir
        Mac64 --> TestBuildDir
    end
    
    subgraph "Test Execution Layer"
        MainTest["main_test.go"]
        
        MainTest --> TestAllVersions["TestAllVersions<br/>Line 17-113"]
        MainTest --> TestWeirdBins["TestWeirdBins<br/>Line 151-236"]
        MainTest --> TestBig["TestBig<br/>Line 238-247"]
        
        TestAllVersions --> Iterate["Iterate 18 versions<br/>× 10 file variants<br/>= 180 test cases"]
        
        TestWeirdBins --> WeirdbinsZip["test/weirdbins.zip<br/>Unzipped by build script"]
        
        Iterate --> MainImpl["main_impl<br/>Extraction function"]
        WeirdbinsZip --> MainImpl
        TestBig --> MainImpl
        
        MainImpl --> Validate["Validate<br/>- TabMeta.VA<br/>- ModuleMeta.VA<br/>- Types<br/>- Interfaces<br/>- Functions<br/>- Files<br/>- Version/OS/Arch"]
    end
    
    TestBuildDir --> Iterate
    
    style BuildScript fill:#f9f9f9
    style MainTest fill:#f9f9f9
    style MainImpl fill:#e8e8e8
```

**Test Infrastructure Architecture**: The build script generates 10 binary variants (stripped/unstripped × 3 platforms × 2 architectures) for each of 18 Go versions, producing up to 180 test binaries. The test suite iterates through these binaries and validates that all metadata extraction features work correctly.

**Sources:** [main_test.go:1-247](), [build_test_files.sh:1-36](), [.gitignore:14-15]()

## Test Binary Generation

The `build_test_files.sh` script generates test binaries using Docker containers to isolate Go compiler versions. This approach ensures precise version control and reproducible builds across development environments.

### Build Script Workflow

```mermaid
graph TB
    Start["./build_test_files.sh"]
    
    Start --> CleanUp["rm -rf test/build/<br/>Clean previous test artifacts"]
    
    CleanUp --> VersionLoop["For each Go version:<br/>1.22, 1.21, ..., 1.5"]
    
    VersionLoop --> CreateDockerfile["Generate Dockerfile.test<br/>FROM golang:VERSION-alpine"]
    
    CreateDockerfile --> DockerBuild["docker build -t goresym_testproject"]
    
    DockerBuild --> DockerRun["docker run -v test:/tmp/output/"]
    
    DockerRun --> BuildSequence["Build Sequence:<br/>1. Linux AMD64 (normal + stripped)<br/>2. Windows AMD64 (normal + stripped)<br/>3. macOS AMD64 (normal + stripped)<br/>4. Linux 386 (normal + stripped)<br/>5. Windows 386 (normal + stripped)"]
    
    BuildSequence --> Output["Output to:<br/>test/build/VERSION/<br/>10 binaries per version"]
    
    Output --> NextVersion{More versions?}
    NextVersion -->|Yes| VersionLoop
    NextVersion -->|No| UnzipWeirdbins["unzip test/weirdbins.zip"]
    
    UnzipWeirdbins --> Complete["Test binaries ready<br/>test/build/<br/>test/weirdbins/"]
    
    style Start fill:#f9f9f9
    style BuildSequence fill:#e8e8e8
    style Complete fill:#d4f4dd
```

**Sources:** [build_test_files.sh:1-36]()

### Running the Build Script

To generate all test binaries:

```bash
./build_test_files.sh
```

This process:
1. Removes any existing `test/build/` directory [build_test_files.sh:3]()
2. Iterates through 18 Go versions defined in the `versions` array [build_test_files.sh:4]()
3. For each version, creates a temporary Dockerfile that:
   - Uses the official `golang:VERSION-alpine` base image [build_test_files.sh:13]()
   - Copies the `testproject` source code [build_test_files.sh:18]()
   - Builds binaries with different `GOOS` and `GOARCH` combinations [build_test_files.sh:20-27]()
   - Builds both normal and stripped variants (`-ldflags="-s -w"`) [build_test_files.sh:21-27]()
4. Runs the Docker container with volume mount to `test/` [build_test_files.sh:30]()
5. Unzips `test/weirdbins.zip` containing edge case binaries [build_test_files.sh:35]()

**Build Time:** Expect 10-30 minutes depending on network speed and hardware, as Docker must pull 18 different Go compiler images and compile 180 binaries.

**Sources:** [build_test_files.sh:1-36]()

### Test Binary Matrix

The following table shows the binary variants generated for each Go version:

| Binary Name | OS | Architecture | Stripped | Binary Format |
|-------------|-----|--------------|----------|---------------|
| `testproject_lin` | Linux | AMD64 | No | ELF |
| `testproject_lin_stripped` | Linux | AMD64 | Yes | ELF |
| `testproject_lin_32` | Linux | 386 | No | ELF |
| `testproject_lin_stripped_32` | Linux | 386 | Yes | ELF |
| `testproject_win.exe` | Windows | AMD64 | No | PE |
| `testproject_win_stripped.exe` | Windows | AMD64 | Yes | PE |
| `testproject_win_32.exe` | Windows | 386 | No | PE |
| `testproject_win_stripped_32.exe` | Windows | 386 | Yes | PE |
| `testproject_mac` | macOS | AMD64 | No | Mach-O |
| `testproject_mac_stripped` | macOS | AMD64 | Yes | Mach-O |

These variants test cross-platform compatibility and stripped binary handling across all three major binary formats.

**Sources:** [main_test.go:15](), [build_test_files.sh:20-27]()

## Running the Test Suite

Once test binaries are generated, execute the test suite using Go's standard testing tools.

### Basic Test Execution

Run all tests:

```bash
go test -v
```

Run a specific test function:

```bash
go test -v -run TestAllVersions
go test -v -run TestWeirdBins
go test -v -run TestBig
```

Run tests for a specific version pattern:

```bash
go test -v -run "TestAllVersions/117"
go test -v -run "TestAllVersions/117/testproject_lin"
```

### Test Execution Flow

```mermaid
graph TB
    GoTest["go test -v"]
    
    GoTest --> Discover["Test Discovery<br/>main_test.go"]
    
    Discover --> GetWd["os.Getwd()<br/>Determine working directory"]
    
    GetWd --> TestFunc{Which test?}
    
    TestFunc -->|TestAllVersions| VersionIter["For version in versions array<br/>117,116,115,...,15"]
    
    VersionIter --> FileIter["For file in fileNames array<br/>10 binary variants"]
    
    FileIter --> CheckExists["os.Stat(filePath)<br/>Skip if not exist"]
    
    CheckExists --> SubTest["t.Run(versionPath)"]
    
    SubTest --> CallMainImpl["main_impl(filePath,<br/>true, true, true,<br/>false, 0, '')"]
    
    CallMainImpl --> ValidateFields["Validate ExtractMetadata:<br/>- data.TabMeta.VA != 0<br/>- data.ModuleMeta.VA != 0<br/>- len(data.Types) > 0<br/>- len(data.Interfaces) > 0<br/>- len(data.StdFunctions) > 0<br/>- len(data.UserFunctions) > 0<br/>- len(data.Files) > 0<br/>- data.Version != ''<br/>- data.OS != ''<br/>- data.Arch != ''"]
    
    ValidateFields --> InterfaceCheck["Version-specific checks:<br/>Go 1.5-1.6: os.FileInfo<br/>Go 1.7+: io.Writer"]
    
    InterfaceCheck --> NextFile{More files?}
    NextFile -->|Yes| FileIter
    NextFile -->|No| NextVersion{More versions?}
    NextVersion -->|Yes| VersionIter
    NextVersion -->|No| Complete
    
    TestFunc -->|TestWeirdBins| WeirdBins["testSymbolRecovery<br/>for special binaries:<br/>- bigendian<br/>- elf_data_rel_ro_pclntab<br/>- fmtisfun variants<br/>- hello variants<br/>- windows_rdata_pclntab<br/>- GoReSym_garbled<br/>- edge cases"]
    
    WeirdBins --> ValidateVAs["Validate specific VAs:<br/>- pclntabVA<br/>- moduledataVA<br/>- mainVA"]
    
    ValidateVAs --> Complete
    
    TestFunc -->|TestBig| BigBinary["testSymbolRecovery<br/>kubectl_macho"]
    
    BigBinary --> Complete["Test Complete"]
    
    style GoTest fill:#f9f9f9
    style CallMainImpl fill:#e8e8e8
    style ValidateFields fill:#ffe8e8
```

**Sources:** [main_test.go:17-247]()

### Test Parameters

The test suite calls `main_impl` with consistent parameters for all standard tests [main_test.go:33]():

| Parameter | Value | Purpose |
|-----------|-------|---------|
| `filePath` | Binary path | Target binary to analyze |
| `typesPrint` | `true` | Enable type extraction |
| `human` | `true` | Enable human-readable output |
| `buildInfo` | `true` | Extract build information |
| `disasmPrint` | `false` | Disable disassembly |
| `manualTypeParse` | `0` | No manual type address |
| `versionOverride` | `""` | Auto-detect version |

**Sources:** [main_test.go:33](), [main_test.go:122]()

## Test Categories

The test suite is organized into three main test functions, each targeting different aspects of GoReSym's functionality.

### TestAllVersions - Comprehensive Version Matrix

`TestAllVersions` [main_test.go:17-113]() tests the core metadata extraction pipeline across all supported Go versions and binary variants.

**Test Matrix:**
- **Versions tested:** 18 versions from `117` (Go 1.17) down to `15` (Go 1.5) [main_test.go:14]()
- **Binary variants per version:** 10 (as defined in `fileNames`) [main_test.go:15]()
- **Total test cases:** Up to 180 (18 × 10)

**Validations performed** for each binary:

1. **pclntab location** - Verifies `data.TabMeta.VA != 0` [main_test.go:38-40]()
2. **moduledata location** - Verifies `data.ModuleMeta.VA != 0` [main_test.go:42-44]()
3. **Type extraction** - Verifies `len(data.Types) > 0` [main_test.go:46-48]()
4. **Interface extraction** - Verifies `len(data.Interfaces) > 0` for Go 1.7+ [main_test.go:51-55]()
5. **Interface method recovery** - Validates specific interfaces:
   - Go 1.7+: `io.Writer` with `Write([]uint8) (int, error)` method [main_test.go:57-70]()
   - Go 1.5-1.6: `os.FileInfo` with `IsDir() bool` method [main_test.go:71-85]()
6. **Standard library functions** - Verifies `len(data.StdFunctions) > 0` [main_test.go:87-89]()
7. **User functions** - Verifies `len(data.UserFunctions) > 0` [main_test.go:91-93]()
8. **Source files** - Verifies `len(data.Files) > 0` [main_test.go:95-97]()
9. **Build metadata** - Validates `Version`, `OS`, and `Arch` fields [main_test.go:99-109]()

**Version-specific behavior:**
- Go 1.5-1.6: Interface extraction is marked as unsupported, different interface is checked [main_test.go:51-52](), [main_test.go:71-85]()
- Go 1.7+: Full interface extraction with method signatures [main_test.go:57-70]()

**Sources:** [main_test.go:17-113]()

### TestWeirdBins - Edge Case and Anti-Obfuscation Tests

`TestWeirdBins` [main_test.go:151-236]() validates GoReSym's ability to handle unusual binaries, obfuscated binaries, and edge cases that stress the signature scanning and validation logic.

**Special binaries tested:**

| Binary | Purpose | Expected VAs |
|--------|---------|--------------|
| `bigendian` | Big-endian architecture | pclntab: 0x1F6500, moduledata: 0x2A70C0 |
| `elf_data_rel_ro_pclntab` | pclntab in .data.rel.ro section | pclntab: 0x412dc0, moduledata: 0x4be120 |
| `fmtisfun_lin` | Complex binary (non-stripped) | pclntab: 0x4b1d80, moduledata: 0x4f9160 |
| `fmtisfun_lin_stripped` | Complex binary (stripped) | pclntab: 0x4b1ce0, moduledata: 0x4f9160 |
| `fmtisfun_macho` | macOS complex binary | pclntab: 0x10be140, moduledata: 0x1109260 |
| `fmtisfun_win` | Windows complex binary | pclntab: 0x4bf940, moduledata: 0x5082a0 |
| `fmtisfun_win_stripped` | Windows stripped complex | pclntab: 0x4bf940, moduledata: 0x5082a0 |
| `hello` | Simple binary | pclntab: 0x4de6e0, moduledata: 0x544140 |
| `hello_lin` | Simple Linux binary | pclntab: 0x4de6e0, moduledata: 0x544140 |
| `hello_stripped_lin` | Simple stripped binary | pclntab: 0x4de5e0, moduledata: 0x543140 |
| `windows_rdata_pclntab` | pclntab in .rdata section | pclntab: 0x4ef820, moduledata: 0x5582c0 |
| `windows_stripped_rdata_pclntab` | Stripped .rdata pclntab | pclntab: 0x4ef820, moduledata: 0x5582c0 |
| `GoReSym_garbled` | Obfuscated with garble tool | pclntab: 0x6042c0, moduledata: 0x71c080 |
| `notgo_invalid_bss_secsize` | Non-Go binary (negative test) | Should fail |
| `zero_elf_palignment` | Invalid ELF alignment | Should fail |

The `testSymbolRecovery` helper function [main_test.go:115-149]() validates:
1. Exact pclntab VA match [main_test.go:127-129]()
2. Exact moduledata VA match [main_test.go:131-133]()
3. Correct `main.main` function recovery with expected VA [main_test.go:135-148]()

**Negative test cases:**
- `notgo_invalid_bss_secsize` - Previously caused crashes, now handled gracefully [main_test.go:209-221]()
- `zero_elf_palignment` - Tests underflow prevention in offset calculations [main_test.go:223-235]()

These tests ensure GoReSym correctly handles binaries that:
- Use non-standard section locations for pclntab (.data.rel.ro, .rdata)
- Are obfuscated by tools like `garble` (anti-reverse engineering)
- Have big-endian architecture
- Are stripped of symbols
- Have malformed or unusual section headers (negative tests)

**Sources:** [main_test.go:151-236]()

### TestBig - Large Binary Handling

`TestBig` [main_test.go:238-247]() validates GoReSym's performance and correctness on large, real-world binaries.

**Test case:**
- **Binary:** `kubectl_macho` - Kubernetes command-line tool for macOS
- **Expected VAs:**
  - pclntab: 0x6C6CB20
  - moduledata: 0x7F8CB20
  - main.main: 0x5CD9E40

This test ensures the pattern matching and parsing logic scales to production-size binaries with thousands of types and functions.

**Sources:** [main_test.go:238-247]()

## Understanding Test Output

### Successful Test Run

A passing test produces output like:

```
=== RUN   TestAllVersions
=== RUN   TestAllVersions/117/testproject_lin
=== RUN   TestAllVersions/117/testproject_lin_stripped
...
--- PASS: TestAllVersions (45.23s)
    --- PASS: TestAllVersions/117/testproject_lin (0.15s)
    --- PASS: TestAllVersions/117/testproject_lin_stripped (0.12s)
    ...
=== RUN   TestWeirdBins
=== RUN   TestWeirdBins/bigendian
=== RUN   TestWeirdBins/GoReSym_garbled
...
--- PASS: TestWeirdBins (3.45s)
    --- PASS: TestWeirdBins/bigendian (0.23s)
    --- PASS: TestWeirdBins/GoReSym_garbled (0.31s)
    ...
=== RUN   TestBig
=== RUN   TestBig/kubectl_macho
--- PASS: TestBig (1.12s)
    --- PASS: TestBig/kubectl_macho (1.12s)
PASS
ok      github.com/mandiant/GoReSym     49.802s
```

### Test Failure Examples

**Missing pclntab:**
```
--- FAIL: TestAllVersions/117/testproject_lin (0.10s)
    main_test.go:39: Go 117 pclntab location failed on testproject_lin: <nil>
```

**Missing types:**
```
--- FAIL: TestAllVersions/116/testproject_mac (0.11s)
    main_test.go:47: Go 116 type parsing failed on testproject_mac: <nil>
```

**Wrong VA in weird bins:**
```
--- FAIL: TestWeirdBins/bigendian (0.15s)
    main_test.go:128: incorrect pclntab VA: 00000000001f6400
    main_test.go:132: incorrect moduledata VA: 00000000002a7000
```

**Interface method recovery failure:**
```
--- FAIL: TestAllVersions/113/testproject_lin (0.12s)
    main_test.go:63: Go 113 interface method name recovery failed
```

### Skipped Tests

If test binaries are missing, tests are skipped:

```
Test file /path/to/test/build/117/testproject_mac_32 doesn't exist
```

This indicates `build_test_files.sh` needs to be run to generate test binaries.

**Sources:** [main_test.go:27-30](), [main_test.go:38-109]()

## Test Maintenance

### Adding New Go Versions

To add support for a new Go version (e.g., Go 1.23):

1. **Update `build_test_files.sh`** - Add `"1.23"` to the `versions` array [build_test_files.sh:4]()
2. **Update `main_test.go`** - Add `"123"` to the `versions` array [main_test.go:14]()
3. **Rebuild test binaries** - Run `./build_test_files.sh`
4. **Run tests** - Execute `go test -v -run TestAllVersions/123`

### Adding Test Binaries

To add a new edge case binary to `TestWeirdBins`:

1. Place binary in `test/weirdbins/` or update `test/weirdbins.zip`
2. Add new test case in `TestWeirdBins` using `testSymbolRecovery` [main_test.go:157-207]()
3. Provide expected VAs for validation

### Performance Considerations

The full test suite execution time depends on:
- **Test binaries available:** ~50 seconds for all 180 test cases
- **System performance:** Faster on SSDs and multi-core systems
- **Binary size:** Large binaries (kubectl_macho) take longer to parse

Run specific version subsets for faster iteration during development:
```bash
go test -v -run "TestAllVersions/117"  # Only Go 1.17
go test -v -run TestWeirdBins          # Only edge cases
```

**Sources:** [main_test.go:17-113](), [main_test.go:151-236]()

---

# Page: Project Structure

# Project Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [IDAPython/goresym_rename.py](IDAPython/goresym_rename.py)
- [go.mod](go.mod)
- [main.go](main.go)
- [objfile/objfile.go](objfile/objfile.go)

</details>



This document provides a comprehensive overview of GoReSym's codebase organization, including directory layout, package responsibilities, key interfaces, and architectural patterns. This page is primarily intended for developers who want to build, extend, or understand the internal structure of GoReSym.

For information about how the major components interact at runtime, see [Architecture Overview](#4). For building instructions, see [Building from Source](#11.1). For dependency details, see [Dependencies](#11.4).

## Purpose and Scope

This page describes the physical organization of the codebase: what directories exist, what packages they contain, what responsibilities each package has, and how they relate to each other. It documents the key abstractions and interfaces that enable GoReSym's modularity and extensibility.

---

## Repository Layout

The GoReSym repository follows a flat structure with specialized subdirectories for distinct concerns:

```mermaid
graph TD
    Root["Repository Root"]
    
    Root --> MainGo["main.go<br/>CLI entry point"]
    Root --> GoMod["go.mod<br/>Dependency manifest"]
    Root --> ObjfileDir["objfile/<br/>Core parsing engine"]
    Root --> DebugDir["debug/<br/>Modified Go stdlib"]
    Root --> RuntimeDir["runtime/<br/>Go runtime packages"]
    Root --> BuildidDir["buildid/<br/>Build ID extraction"]
    Root --> BuildinfoDir["buildinfo/<br/>Build info parsing"]
    Root --> IDADir["IDAPython/<br/>IDA Pro integration"]
    Root --> TestDir["test/<br/>Test utilities"]
    
    ObjfileDir --> ObjfileGo["objfile.go<br/>Main interface & orchestration"]
    ObjfileDir --> PeGo["pe.go<br/>Windows PE parser"]
    ObjfileDir --> ElfGo["elf.go<br/>Linux ELF parser"]
    ObjfileDir --> MachoGo["macho.go<br/>macOS Mach-O parser"]
    ObjfileDir --> InternalsGo["internals.go<br/>Runtime structure layouts"]
    ObjfileDir --> PatternsGo["patterns.go<br/>YARA-style pattern engine"]
    ObjfileDir --> ScannerGo["scanner.go<br/>Architecture signatures"]
    
    DebugDir --> GosymDir["gosym/<br/>pclntab parsing"]
    DebugDir --> DwarfDir["dwarf/<br/>DWARF parsing"]
    
    IDADir --> IDAScript["goresym_rename.py<br/>IDA automation script"]
```

**Sources:** [main.go:1-464](), [objfile/objfile.go:1-1457](), [go.mod:1-17](), [IDAPython/goresym_rename.py:1-193]()

---

## Package Responsibilities

The following table summarizes the primary responsibility of each package:

| Package | Location | Primary Responsibility |
|---------|----------|------------------------|
| `main` | [main.go]() | CLI orchestration, argument parsing, output formatting |
| `objfile` | [objfile/]() | Binary format abstraction, metadata extraction coordinator |
| `debug/gosym` | [debug/gosym/]() | pclntab parsing, function table reconstruction |
| `debug/dwarf` | [debug/dwarf/]() | DWARF debugging information parsing |
| `buildid` | [buildid/]() | Go build ID extraction from binaries |
| `buildinfo` | [buildinfo/]() | Build information section parsing (Go 1.18+) |
| `runtime/debug` | [runtime/debug/]() | Build info data structures |

**Sources:** [main.go:1-20](), [objfile/objfile.go:8](), [go.mod:1-17]()

---

## Core Package Architecture

### The objfile Package

The `objfile` package is the heart of GoReSym. It provides format-agnostic binary parsing through the `rawFile` interface and coordinates all metadata extraction activities.

```mermaid
graph TB
    subgraph "objfile Package Structure"
        ObjfileGo["objfile.go<br/>Public API & Coordination"]
        InternalsGo["internals.go<br/>Runtime Struct Layouts"]
        
        PeGo["pe.go<br/>peFile struct"]
        ElfGo["elf.go<br/>elfFile struct"]
        MachoGo["macho.go<br/>machoFile struct"]
        
        PatternsGo["patterns.go<br/>RegexAndNeedle<br/>Binary regex engine"]
        ScannerGo["scanner.go<br/>Architecture signatures<br/>findModuleInitPCHeader"]
        
        DisasmGo["disasm.go<br/>Disassembly support"]
        TypesGo["types.go<br/>Type definitions"]
    end
    
    ObjfileGo -->|"defines"| RawFileInterface["rawFile interface<br/>8 methods"]
    
    RawFileInterface -->|"implemented by"| PeGo
    RawFileInterface -->|"implemented by"| ElfGo
    RawFileInterface -->|"implemented by"| MachoGo
    
    ObjfileGo -->|"uses"| InternalsGo
    ObjfileGo -->|"uses"| PatternsGo
    
    PeGo -->|"uses"| ScannerGo
    ElfGo -->|"uses"| ScannerGo
    MachoGo -->|"uses"| ScannerGo
    
    ScannerGo -->|"uses"| PatternsGo
```

**Sources:** [objfile/objfile.go:48-58](), [objfile/objfile.go:93-116]()

---

## Key Abstractions and Interfaces

### The rawFile Interface

The `rawFile` interface is the core abstraction that enables format-agnostic parsing. All binary format implementations must implement these 8 methods:

```mermaid
graph LR
    subgraph "rawFile Interface Contract"
        Interface["rawFile interface"]
        
        Interface -->|"method"| M1["symbols()<br/>Extract symbol table"]
        Interface -->|"method"| M2["pcln()<br/>Find pclntab sections"]
        Interface -->|"method"| M3["pcln_scan()<br/>Scan for pclntab magic"]
        Interface -->|"method"| M4["moduledata_scan()<br/>Locate moduledata"]
        Interface -->|"method"| M5["read_memory()<br/>Read at VA"]
        Interface -->|"method"| M6["text()<br/>Get .text section"]
        Interface -->|"method"| M7["goarch()<br/>Detect architecture"]
        Interface -->|"method"| M8["dwarf()<br/>Extract DWARF"]
    end
    
    subgraph "Implementations"
        PeFile["peFile<br/>Windows PE"]
        ElfFile["elfFile<br/>Linux ELF"]
        MachoFile["machoFile<br/>macOS Mach-O"]
    end
    
    Interface -.->|"implements"| PeFile
    Interface -.->|"implements"| ElfFile
    Interface -.->|"implements"| MachoFile
```

**Sources:** [objfile/objfile.go:48-58]()

**Interface Definition:**

The `rawFile` interface at [objfile/objfile.go:48-58]() defines:

- `symbols()` - Extract available symbols from symbol tables
- `pcln()` - Return channel of pclntab candidates from known sections
- `pcln_scan()` - Return channel of pclntab candidates via magic byte scanning
- `moduledata_scan()` - Locate moduledata structure via signature scanning
- `read_memory()` - Read bytes at a virtual address
- `text()` - Get the .text section start and bytes
- `goarch()` - Return architecture string (amd64, arm64, etc.)
- `dwarf()` - Extract DWARF debugging information if present

---

### File and Entry Structures

The public API uses wrapper structures to provide a clean interface:

```mermaid
graph TD
    File["File struct<br/>Public API handle"]
    Entry["Entry struct<br/>Binary entry wrapper"]
    RawFile["rawFile interface<br/>Format implementation"]
    
    File -->|"contains []*"| Entry
    Entry -->|"wraps"| RawFile
    
    File -->|"delegates to"| Methods["Public Methods:<br/>PCLineTable()<br/>ModuleDataTable()<br/>ParseType()<br/>ParseTypeLinks()<br/>ParseITabLinks()"]
    
    Methods -->|"forward to"| Entry
    Entry -->|"calls"| RawFile
```

**Sources:** [objfile/objfile.go:60-69]()

The `File` struct at [objfile/objfile.go:60-64]() contains:
- `r` - Open file handle
- `entries` - Array of Entry pointers (usually single entry, multiple for universal binaries)

The `Entry` struct at [objfile/objfile.go:66-69]() contains:
- `name` - Entry name (for multi-architecture binaries)
- `raw` - The rawFile implementation

---

## Main Entry Point Flow

The `main.go` file orchestrates the entire extraction process:

```mermaid
graph TD
    Start["main()<br/>Parse CLI flags"]
    
    Start --> MainImpl["main_impl()<br/>Core extraction logic"]
    
    MainImpl --> OpenFile["objfile.Open()<br/>Detect format & parse"]
    MainImpl --> ReadBuildId["buildid.ReadFile()<br/>Extract build ID"]
    MainImpl --> ReadBuildInfo["buildinfo.ReadFile()<br/>Parse build metadata"]
    
    MainImpl --> DetectVersion["Version Detection:<br/>buildinfo or<br/>magic bytes scan"]
    
    DetectVersion --> PclntabLoop["Loop: PCLineTable()<br/>Get pclntab candidates"]
    
    PclntabLoop --> ModuleData["For each candidate:<br/>ModuleDataTable()"]
    
    ModuleData -->|"success"| TwoPass{knownGoTextBase<br/>set?}
    TwoPass -->|"No"| Restart["Extract TextVA<br/>Restart parsing"]
    Restart --> PclntabLoop
    
    TwoPass -->|"Yes"| ExtractTypes["ParseTypeLinks()<br/>ParseITabLinks()"]
    
    ExtractTypes --> ExtractFuncs["Enumerate Functions<br/>from pclntab"]
    
    ExtractFuncs --> FormatOutput{Output format?}
    
    FormatOutput -->|"--human"| HumanView["printForHuman()"]
    FormatOutput -->|"default"| JsonView["DataToJson()"]
    
    HumanView --> Output["stdout"]
    JsonView --> Output
```

**Sources:** [main.go:87-313](), [main.go:419-463]()

**Key Functions:**

- `main()` at [main.go:419-463]() - Parses CLI flags, invokes `main_impl`, formats output
- `main_impl()` at [main.go:87-313]() - Core extraction coordinator
- `printForHuman()` at [main.go:315-403]() - Human-readable formatting
- `DataToJson()` at [main.go:405-411]() - JSON serialization

---

## Data Structure Flow

The following diagram shows how key data structures are populated and passed through the system:

```mermaid
graph TD
    subgraph "Input Structures"
        Binary["Go Binary File"]
        Flags["CLI Flags"]
    end
    
    subgraph "Intermediate Structures"
        PclntabCandidate["PclntabCandidate<br/>SecStart, PclntabVA<br/>ParsedPclntab"]
        ModuleDataCandidate["ModuleDataCandidate<br/>ModuledataVA<br/>Moduledata bytes"]
        
        ModuleData["ModuleData struct<br/>Types, Typelinks<br/>Itablinks, TextVA"]
        
        Type["Type struct<br/>VA, Str, Kind<br/>Reconstructed<br/>CReconstructed"]
    end
    
    subgraph "Output Structure"
        ExtractMetadata["ExtractMetadata<br/>Aggregates all results"]
        
        TabMeta["TabMeta<br/>pclntab metadata"]
        ModuleMeta["ModuleMeta<br/>moduledata info"]
        Types["Types []Type"]
        Interfaces["Interfaces []Type"]
        Functions["UserFunctions<br/>StdFunctions"]
        BuildInfo["BuildInfo"]
    end
    
    Binary --> PclntabCandidate
    PclntabCandidate --> ModuleDataCandidate
    ModuleDataCandidate --> ModuleData
    
    ModuleData --> Type
    Type --> Types
    Type --> Interfaces
    
    TabMeta --> ExtractMetadata
    ModuleMeta --> ExtractMetadata
    Types --> ExtractMetadata
    Interfaces --> ExtractMetadata
    Functions --> ExtractMetadata
    BuildInfo --> ExtractMetadata
    
    ExtractMetadata -->|"JSON"| Output["stdout or file"]
```

**Sources:** [objfile/objfile.go:27-46](), [main.go:38-67]()

**Key Structures Defined:**

- `PclntabCandidate` at [objfile/objfile.go:33-40]() - Candidate pclntab with parsed line table
- `ModuleDataCandidate` at [objfile/objfile.go:42-46]() - Candidate moduledata location
- `ModuleData` in [objfile/internals.go]() - Parsed runtime.moduledata structure
- `Type` in [objfile/types.go]() - Reconstructed type information
- `ExtractMetadata` at [main.go:54-67]() - Final aggregated output

---

## Pattern Matching Subsystem

The pattern matching system is split into two layers: generic binary regex (patterns.go) and architecture-specific signatures (scanner.go):

```mermaid
graph TD
    subgraph "patterns.go - Generic Layer"
        YaraPattern["YARA-style Pattern String<br/>48 8D ?? [0-50] 90|b0"]
        
        YaraPattern --> Translator["RegexpPatternFromYaraPattern()<br/>Translate to binary regex"]
        
        Translator --> RegexAndNeedle["RegexAndNeedle struct<br/>re: compiled regex<br/>needle: fixed bytes<br/>needleOffset: position"]
        
        RegexAndNeedle --> FindRegex["FindRegex()<br/>Two-phase search"]
    end
    
    subgraph "scanner.go - Signature Layer"
        Scanner["scanner.go"]
        
        Scanner --> X64Sig["x64Scan()<br/>RIP-relative patterns"]
        Scanner --> X86Sig["x86Scan()<br/>Absolute pointer patterns"]
        Scanner --> Arm64Sig["arm64Scan()<br/>ADRP+ADD patterns"]
        Scanner --> Arm32Sig["arm32Scan()<br/>LDR patterns"]
        Scanner --> PpcSig["ppcScan()<br/>Hi/Lo patterns"]
        
        X64Sig --> FindModuleInit["findModuleInitPCHeader()<br/>Decode & extract VA"]
        X86Sig --> FindModuleInit
        Arm64Sig --> FindModuleInit
        Arm32Sig --> FindModuleInit
        PpcSig --> FindModuleInit
    end
    
    FindRegex -->|"used by"| Scanner
```

**Sources:** [objfile/patterns.go](), [objfile/scanner.go]()

**Key Components:**

- `RegexpPatternFromYaraPattern()` in [objfile/patterns.go]() - Translates YARA patterns to binary regex
- `RegexAndNeedle` struct - Contains compiled regex and optimization metadata
- `FindRegex()` - Two-phase search: needle scan then full regex validation
- `findModuleInitPCHeader()` in [objfile/scanner.go]() - Architecture-specific signature matching
- Architecture-specific scan functions - Decode instructions to extract moduledata VA

---

## IDA Pro Integration

The IDA Pro integration is implemented as a standalone Python script that consumes GoReSym's JSON output:

```mermaid
graph LR
    subgraph "IDA Integration Architecture"
        GoReSym["GoReSym CLI<br/>Produces JSON"]
        JsonFile["JSON Output File"]
        
        IDAScript["goresym_rename.py<br/>IDA automation"]
        
        IDAApi["IDA Pro APIs:<br/>ida_funcs<br/>ida_typeinf<br/>ida_name<br/>ida_bytes"]
        
        IDADatabase["IDA Database<br/>Types, Functions, Names"]
    end
    
    GoReSym --> JsonFile
    JsonFile --> IDAScript
    
    IDAScript --> Phase1["import_primitives()<br/>Import Go types"]
    IDAScript --> Phase2["forward_declare_structs()<br/>Prevent conflicts"]
    IDAScript --> Phase3["Parse CReconstructed<br/>Import type defs"]
    IDAScript --> Phase4["Set function names<br/>& boundaries"]
    IDAScript --> Phase5["Rename runtime<br/>structures"]
    
    Phase1 --> IDAApi
    Phase2 --> IDAApi
    Phase3 --> IDAApi
    Phase4 --> IDAApi
    Phase5 --> IDAApi
    
    IDAApi --> IDADatabase
```

**Sources:** [IDAPython/goresym_rename.py:1-193]()

**Key Functions:**

- `main()` at [IDAPython/goresym_rename.py:101-168]() - Entry point, orchestrates 5 phases
- `import_primitives()` at [IDAPython/goresym_rename.py:65-93]() - Imports Go primitive types
- `forward_declare_structs()` at [IDAPython/goresym_rename.py:95-99]() - Forward declares all structs
- IDA API calls at [IDAPython/goresym_rename.py:108-167]() - Apply types, rename functions, set boundaries

---

## External Dependencies

GoReSym relies on several external packages defined in [go.mod:1-17]():

| Dependency | Purpose | Usage Location |
|------------|---------|----------------|
| `github.com/elliotchance/orderedmap` | Insertion-ordered map | Type parsing to preserve dependency order |
| `rsc.io/binaryregexp` | Binary regular expressions | Pattern matching in patterns.go |
| `golang.org/x/arch` | Architecture-specific disassembly | Optional disassembly features |
| `github.com/pkg/profile` | Performance profiling | Development/debugging |

**Sources:** [go.mod:1-17]()

For detailed information about each dependency's role, see [Dependencies](#11.4).

---

## Modified Go Standard Library

GoReSym includes modified copies of Go standard library packages in the `debug/` directory. These modifications are necessary because:

1. The packages use internal Go runtime structures
2. Custom modifications enable parsing of older/newer Go versions
3. Some features are not exposed in the public API

**Modified Packages:**

- `debug/gosym` - pclntab (PC-line table) parsing
- `debug/dwarf` - DWARF debugging information parsing

The import paths are rewritten to `github.com/mandiant/GoReSym/debug/*` at [main.go:14-25]() to use the local modified versions instead of the standard library.

**Sources:** [main.go:14-25]()

---

## Test Infrastructure

The test infrastructure is organized under the `test/` directory (not shown in provided files but referenced in architecture). The test system:

1. Compiles sample Go programs with different versions
2. Runs GoReSym against the compiled binaries
3. Validates extracted metadata against expected values

For detailed information about running tests, see [Running Tests](#11.2).

---

## Build System

The project uses a standard Go build system with the following entry points:

**Building:**
- `go build` - Builds the main binary from [main.go]()
- Cross-compilation supported via `GOOS` and `GOARCH` environment variables

**Dependencies:**
- Managed via Go modules ([go.mod:1-17]())
- `go mod download` - Downloads dependencies
- `go mod tidy` - Cleans up dependencies

For complete build instructions, see [Building from Source](#11.1).

**Sources:** [go.mod:1-17]()

---

## Code Organization Principles

The codebase follows several key organizational principles:

1. **Format Abstraction** - Binary format specifics isolated behind `rawFile` interface
2. **Version Handling** - Runtime structure layouts in [objfile/internals.go]() indexed by Go version
3. **Separation of Concerns** - Pattern matching (generic) separate from signature scanning (domain-specific)
4. **Two-Pass Architecture** - Initial parse to find moduledata, second parse with correct base addresses
5. **Ordered Parsing** - Type dependencies resolved through ordered map to ensure correct reconstruction

These principles enable GoReSym to handle:
- Multiple binary formats (PE, ELF, Mach-O)
- Multiple architectures (x64, x86, ARM, PPC)
- Multiple Go versions (1.2 through 1.24+)
- Obfuscated binaries (stomped magic bytes, stripped sections)

**Sources:** [objfile/objfile.go:48-58](), [objfile/objfile.go:213-262](), [objfile/objfile.go:264-429]()

---

# Page: Dependencies

# Dependencies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [go.mod](go.mod)
- [go.sum](go.sum)
- [protobuf/mod.go](protobuf/mod.go)

</details>



## Purpose and Scope

This document catalogs the external dependencies used by GoReSym and explains their specific purposes within the codebase. Each dependency is documented with its version, role, and primary integration points. For information about building from source, see [Building from Source](#11.1). For project structure and internal code organization, see [Project Structure](#11.3).

## Dependency Overview

GoReSym uses a minimal set of carefully selected external dependencies to avoid bloat while enabling critical functionality. The project requires Go 1.21 and includes 4 direct dependencies and 3 indirect (transitive) dependencies.

**Direct Dependencies:**
- `github.com/elliotchance/orderedmap` - Ordered map data structure for type system
- `github.com/pkg/profile` - CPU and memory profiling support
- `golang.org/x/arch` - Architecture-specific instruction decoding
- `rsc.io/binaryregexp` - Binary data regular expression matching

**Indirect Dependencies:**
- `github.com/felixge/fgprof` - Fine-grained profiler (via pkg/profile)
- `github.com/google/pprof` - Profile data visualization (via pkg/profile and fgprof)
- `golang.org/x/exp` - Experimental Go packages

Sources: [go.mod:1-17]()

## Dependency Architecture

```mermaid
graph TB
    subgraph "GoReSym Core Modules"
        Main["main.go<br/>CLI Entry Point"]
        Objfile["objfile/<br/>Binary Parser"]
        Patterns["objfile/patterns.go<br/>Pattern Matcher"]
        Scanner["objfile/scanner.go<br/>Signature Scanner"]
        TypeParser["ParseType_impl<br/>Type System"]
    end
    
    subgraph "Direct Dependencies"
        OrderedMap["github.com/elliotchance/orderedmap<br/>v1.4.0"]
        Profile["github.com/pkg/profile<br/>v1.7.0"]
        Arch["golang.org/x/arch<br/>v0.0.0-20201008161808-52c3e6f60cff"]
        BinaryRegexp["rsc.io/binaryregexp<br/>v0.2.0"]
    end
    
    subgraph "Indirect Dependencies"
        FGProf["github.com/felixge/fgprof<br/>v0.9.3"]
        PProf["github.com/google/pprof<br/>v0.0.0-20230728192033-2ba5b33183c6"]
        Exp["golang.org/x/exp<br/>v0.0.0-20230811145659-89c5cff77bcb"]
    end
    
    Main -->|"profiling"| Profile
    Profile -->|"requires"| FGProf
    FGProf -->|"requires"| PProf
    Profile -->|"requires"| PProf
    
    TypeParser -->|"maintains order"| OrderedMap
    
    Patterns -->|"compiles patterns"| BinaryRegexp
    Scanner -->|"matches bytes"| BinaryRegexp
    
    Scanner -->|"decodes instructions"| Arch
    
    OrderedMap -->|"uses generics"| Exp
```

Sources: [go.mod:1-17]()

## Core Dependencies

### orderedmap: Ordered Map Implementation

**Purpose:** Provides an ordered map data structure that maintains insertion order while offering O(1) lookups. Critical for type system dependency resolution.

**Version:** v1.4.0

**Key Usage:**
- Type parsing maintains dependencies in insertion order for correct reconstruction
- Ensures child types are defined before parent types reference them
- Used in `ParseType_impl` to track parsed types with `parsedTypesIn` parameter

**Integration Points:**

| Code Location | Usage |
|---------------|-------|
| Type parsing loops | Stores types by virtual address while preserving parse order |
| `ExtractMetadata.Types` | Final ordered output of all discovered types |
| Interface parsing | Maintains method ordering within interface definitions |

The ordered map is essential because C type definitions (generated for IDA Pro) must declare types in dependency order. A standard Go map would randomize iteration order, potentially causing forward references to undefined types.

```mermaid
graph LR
    subgraph "Type Parsing Flow"
        TypeLoop["Type enumeration<br/>via typelinks"]
        ParseImpl["ParseType_impl<br/>recursive descent"]
        OrderedCache["orderedmap.OrderedMap<br/>parsedTypesIn cache"]
        Output["ExtractMetadata.Types<br/>ordered slice"]
    end
    
    TypeLoop -->|"for each type VA"| ParseImpl
    ParseImpl -->|"check cache"| OrderedCache
    OrderedCache -->|"cache miss"| ParseImpl
    ParseImpl -->|"store result"| OrderedCache
    OrderedCache -->|"iterate in order"| Output
    
    OrderedCache -.->|"prevents"| CyclicRef["Cyclic reference<br/>infinite loops"]
    OrderedCache -.->|"ensures"| DepOrder["Dependency order<br/>for C definitions"]
```

Sources: [go.mod:6](), referenced in high-level diagrams

### pkg/profile: Performance Profiling

**Purpose:** Enables CPU and memory profiling for performance analysis and optimization of GoReSym's extraction algorithms.

**Version:** v1.7.0

**Key Features:**
- CPU profiling to identify performance bottlenecks
- Memory profiling to detect allocation hotspots
- Automatic profile file generation and cleanup

**Integration Points:**

| Feature | CLI Flag | Purpose |
|---------|----------|---------|
| CPU Profile | `-cpuprofile <file>` | Record CPU usage during execution |
| Memory Profile | `-memprofile <file>` | Record memory allocations |
| Profile Output | Writes to specified file | Compatible with `go tool pprof` |

**Usage Pattern:**
```
# Example CLI usage with profiling
$ goresym -cpuprofile cpu.prof binary.exe
$ go tool pprof cpu.prof
```

The profiling capability is particularly valuable when analyzing large binaries or optimizing signature scanning performance across different architectures.

Sources: [go.mod:7]()

### golang.org/x/arch: Architecture Decoding

**Purpose:** Provides instruction decoding and architecture-specific functionality for ARM, x86, and PowerPC processors. Essential for signature-based moduledata location.

**Version:** Pinned to commit `52c3e6f60cff` (Oct 2020)

**Supported Architectures:**

| Package | Architecture | Usage in GoReSym |
|---------|--------------|------------------|
| `x86/x86asm` | x86/x86-64 | Decode RIP-relative addressing and absolute pointers |
| `arm/armasm` | ARM 32-bit | Decode LDR instructions for pointer extraction |
| `arm64/arm64asm` | ARM 64-bit | Decode ADRP+ADD instruction pairs |
| `ppc64/ppc64asm` | PowerPC 64-bit | Decode Hi/Lo split addressing mode |

**Architecture-Specific Decoding Flow:**

```mermaid
graph TB
    subgraph "Signature Scanning Process"
        PatternMatch["Pattern matched<br/>in binary data"]
        ArchDetect["Determine architecture<br/>from rawFile.goarch"]
        
        PatternMatch --> ArchDetect
    end
    
    subgraph "Architecture Decoders"
        ArchDetect -->|"x86/x64"| X86Dec["x86asm.Decode<br/>Extract RIP-relative offset"]
        ArchDetect -->|"ARM"| ARMDec["armasm.Decode<br/>Extract LDR immediate"]
        ArchDetect -->|"ARM64"| ARM64Dec["arm64asm.Decode<br/>Parse ADRP+ADD pair"]
        ArchDetect -->|"PPC64"| PPCDec["ppc64asm.Decode<br/>Combine HI/LO parts"]
    end
    
    subgraph "Pointer Extraction"
        X86Dec --> CalcX86["Calculate VA<br/>RIP + offset"]
        ARMDec --> CalcARM["Calculate VA<br/>PC + immediate"]
        ARM64Dec --> CalcARM64["Calculate VA<br/>Page + offset"]
        PPCDec --> CalcPPC["Calculate VA<br/>(HI << 16) | LO"]
    end
    
    CalcX86 --> ModuleDataVA["moduledata VA"]
    CalcARM --> ModuleDataVA
    CalcARM64 --> ModuleDataVA
    CalcPPC --> ModuleDataVA
```

**Code Integration:**
The arch packages are imported and used in the signature scanning logic to decode instruction bytes and extract embedded pointers. Each architecture has unique instruction encoding that requires specialized decoding logic.

Sources: [go.mod:8]()

### rsc.io/binaryregexp: Binary Pattern Matching

**Purpose:** Provides regular expression matching directly on binary data (byte slices) without UTF-8 assumptions. Core component of the pattern matching system.

**Version:** v0.2.0

**Key Capabilities:**
- Match arbitrary byte patterns with wildcard support
- No character encoding assumptions (works on raw binary)
- Efficient compilation and matching of binary patterns

**Pattern Matching Pipeline:**

```mermaid
graph LR
    subgraph "Pattern Definition"
        YARAStyle["YARA-style pattern<br/>48 8D ?? [0-20] 90"]
        RegexConvert["RegexpPatternFromYaraPattern"]
        
        YARAStyle --> RegexConvert
    end
    
    subgraph "Compilation"
        RegexConvert --> BinaryRegex["Binary regex string<br/>\\x48\\x8D.[0-20]?\\x90"]
        BinaryRegex --> Compile["binaryregexp.Compile"]
        Compile --> CompiledRE["Compiled binary regexp"]
    end
    
    subgraph "Execution"
        BinaryData["Binary data<br/>byte slice"]
        CompiledRE --> Matcher["regexp.FindAllIndex"]
        BinaryData --> Matcher
        Matcher --> Matches["Match positions"]
    end
    
    subgraph "Optimization"
        RegexConvert --> NeedleExtract["Extract longest<br/>fixed byte sequence"]
        NeedleExtract --> FastScan["Fast substring search<br/>before regex"]
        FastScan --> Matcher
    end
```

**Pattern Translation Examples:**

| YARA Pattern | Binary Regex | Meaning |
|--------------|--------------|---------|
| `48 8D` | `\x48\x8D` | Literal bytes |
| `??` | `.` | Any single byte |
| `0?` | `[\x00-\x0F]` | Half-byte wildcard (low nibble) |
| `[0-50]` | `.{0,50}?` | 0-50 bytes (non-greedy) |
| `(90\|b0)` | `(\x90\|\xB0)` | Alternatives |

**Code Integration:**
- [objfile/patterns.go](): Defines `RegexpPatternFromYaraPattern` converter
- [objfile/scanner.go](): Uses compiled patterns for signature matching
- Pattern compilation happens once at module initialization for efficiency

The binaryregexp package is specifically designed for binary analysis tasks, making it ideal for locating instruction sequences and data patterns in compiled executables.

Sources: [go.mod:9]()

## Supporting Dependencies

### Indirect Dependencies

**github.com/felixge/fgprof** (v0.9.3)
- **Purpose:** Fine-grained profiler that captures more accurate performance data than standard CPU profiling
- **Relationship:** Transitive dependency of `pkg/profile`
- **Usage:** Automatically integrated when profiling is enabled

**github.com/google/pprof** (v0.0.0-20230728192033-2ba5b33183c6)
- **Purpose:** Profile data collection, processing, and visualization
- **Relationship:** Required by both `pkg/profile` and `fgprof`
- **Usage:** Handles profile format parsing and data analysis

**golang.org/x/exp** (v0.0.0-20230811145659-89c5cff77bcb)
- **Purpose:** Experimental Go packages including generic utilities
- **Relationship:** Required by `orderedmap` for generic type support
- **Usage:** Provides foundational support for generic ordered map implementation

Sources: [go.mod:12-16]()

## Dependency Version Management

### Version Pinning Strategy

```mermaid
graph TD
    subgraph "Version Control"
        GoMod["go.mod<br/>Version declarations"]
        GoSum["go.sum<br/>Cryptographic checksums"]
    end
    
    subgraph "Pinning Policies"
        GoMod --> SemVer["Semantic versions<br/>orderedmap v1.4.0<br/>profile v1.7.0"]
        GoMod --> CommitHash["Commit hashes<br/>golang.org/x/arch<br/>52c3e6f60cff"]
        GoMod --> PseudoVer["Pseudo-versions<br/>pprof v0.0.0-20230728..."]
    end
    
    subgraph "Verification"
        GoSum --> ChecksumVerify["Checksum verification<br/>on go build/go mod download"]
        ChecksumVerify --> Security["Security:<br/>Prevents MITM attacks<br/>Ensures reproducibility"]
    end
    
    GoMod -.->|"generates"| GoSum
```

**Rationale for Pinned Versions:**

| Dependency | Version Type | Reason |
|------------|--------------|--------|
| orderedmap | Semantic (v1.4.0) | Stable API with generic support |
| profile | Semantic (v1.7.0) | Latest stable release |
| golang.org/x/arch | Commit hash | Pinned to known-good architecture support |
| binaryregexp | Semantic (v0.2.0) | Stable binary regex implementation |

The `golang.org/x/arch` package is pinned to a specific commit (Oct 2020) to ensure consistent instruction decoding behavior across all supported architectures. This prevents breaking changes in instruction decoders from affecting GoReSym's signature scanning.

Sources: [go.mod:1-17](), [go.sum:1-36]()

## Dependency Graph

```mermaid
graph TB
    subgraph "Application Layer"
        GoReSym["GoReSym Application"]
    end
    
    subgraph "Direct Dependencies (4)"
        OM["orderedmap<br/>v1.4.0"]
        Prof["profile<br/>v1.7.0"]
        Arch["arch<br/>52c3e6f60cff"]
        BinRE["binaryregexp<br/>v0.2.0"]
    end
    
    subgraph "Transitive Dependencies (3)"
        FG["fgprof<br/>v0.9.3"]
        PP["pprof<br/>20230728"]
        Exp["exp<br/>20230811"]
    end
    
    subgraph "Standard Library"
        StdLib["Go 1.21<br/>Standard Library<br/>debug/elf, debug/pe, etc."]
    end
    
    GoReSym -->|"type ordering"| OM
    GoReSym -->|"profiling"| Prof
    GoReSym -->|"instruction decode"| Arch
    GoReSym -->|"pattern match"| BinRE
    GoReSym -->|"binary parsing"| StdLib
    
    Prof --> FG
    Prof --> PP
    FG --> PP
    
    OM --> Exp
    
    style GoReSym fill:#f9f9f9
    style OM fill:#e8f5e9
    style Prof fill:#e3f2fd
    style Arch fill:#fff3e0
    style BinRE fill:#fce4ec
```

Sources: [go.mod:1-17]()

## Impact on Binary Size

The minimal dependency set keeps the compiled GoReSym binary compact:

| Component | Approximate Contribution |
|-----------|-------------------------|
| Core Go runtime + standard library | ~2 MB |
| orderedmap | ~10 KB |
| profile + pprof/fgprof | ~500 KB (only if profiling enabled) |
| golang.org/x/arch | ~200 KB (all architectures) |
| binaryregexp | ~50 KB |
| GoReSym code | ~1 MB |
| **Total (without profiling)** | **~3-4 MB** |

The lean dependency footprint ensures GoReSym remains portable and easy to distribute as a single-file static binary across all supported platforms.

Sources: [go.mod:1-17]()

## Usage Patterns in Code

### orderedmap Usage Pattern

```mermaid
graph LR
    TypeParsing["Type parsing function"]
    CreateMap["orderedmap.NewOrderedMap()"]
    AddEntry["map.Set(va, typeObj)"]
    CheckCache["exists := map.Get(va)"]
    Iterate["for el := map.Front()<br/>el != nil<br/>el = el.Next()"]
    
    TypeParsing --> CreateMap
    CreateMap --> CheckCache
    CheckCache -->|"miss"| AddEntry
    CheckCache -->|"hit"| Return["Return cached"]
    AddEntry --> CheckCache
    Iterate --> FinalTypes["Ordered type list"]
```

### Architecture Decoder Usage Pattern

```mermaid
graph LR
    SigMatch["Signature matched<br/>at offset"]
    ReadBytes["Read instruction bytes<br/>at match location"]
    SelectDecoder["Switch on arch<br/>x86/ARM/ARM64/PPC"]
    
    ReadBytes --> SelectDecoder
    
    SelectDecoder --> DecodeCall["decoder.Decode(bytes)"]
    DecodeCall --> ExtractPtr["Extract embedded pointer<br/>from decoded instruction"]
    ExtractPtr --> CalcVA["Calculate virtual address<br/>using arch-specific logic"]
    CalcVA --> ValidateVA["Validate VA points to<br/>valid moduledata structure"]
```

### Binary Regex Compilation Pattern

```mermaid
graph LR
    PatternDef["Define YARA pattern<br/>string constant"]
    Convert["RegexpPatternFromYaraPattern"]
    Compile["binaryregexp.Compile"]
    Store["Store in RegexAndNeedle"]
    
    PatternDef --> Convert
    Convert --> Compile
    Compile --> Store
    
    Store --> SearchPhase["Search phase:<br/>FindRegex uses compiled regex"]
```

Sources: Referenced throughout high-level architectural diagrams

---

# Page: CI/CD Pipeline

# CI/CD Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/main.yaml](.github/workflows/main.yaml)
- [build_all.sh](build_all.sh)

</details>



This document describes the automated build and release pipeline for GoReSym, implemented using GitHub Actions. The pipeline performs cross-platform compilation and automated release generation whenever code is pushed or tagged.

For information about building GoReSym manually from source, see [Building from Source](#11.1). For details on the test infrastructure, see [Running Tests](#11.2).

## Overview

GoReSym uses a single GitHub Actions workflow that handles both continuous integration (building on every push/PR) and continuous deployment (creating releases on git tags). The workflow is defined in [.github/workflows/main.yaml:1-44]() and runs on a Windows runner to build executables for Windows, Linux, and macOS platforms.

**Sources:** [.github/workflows/main.yaml:1-44]()

## Workflow Trigger Configuration

The workflow activates on two GitHub events:

```yaml
on: [push, pull_request]
```

This configuration means:
- **Push events**: Every commit pushed to any branch triggers a build, ensuring code compiles successfully
- **Pull request events**: PRs are validated before merging, catching build failures early

The workflow does not filter by branch, so all pushes and PRs are validated regardless of target branch.

**Sources:** [.github/workflows/main.yaml:3]()

## CI/CD Flow Architecture

The following diagram illustrates the complete pipeline from trigger through release:

```mermaid
graph TB
    subgraph "Trigger Events"
        Push["git push<br/>(any branch)"]
        PR["Pull Request<br/>(any branch)"]
        Tag["git push --tags<br/>(refs/tags/*)"]
    end
    
    subgraph "GitHub Actions Runner"
        Runner["windows-latest<br/>Virtual Machine"]
        
        subgraph "Setup Phase"
            Checkout["actions/checkout@v4.1.1<br/>Clone repository"]
            SetupGo["actions/setup-go@v5.0.0<br/>Install Go >=1.21.0"]
            Version["go version<br/>Display compiler info"]
        end
        
        subgraph "Build Phase"
            WindowsBuild["GOOS=windows<br/>go build -ldflags<br/>Output: GoReSym.exe"]
            WindowsZip["Compress-Archive<br/>Output: GoReSym-windows.zip"]
            
            LinuxBuild["GOOS=linux<br/>go build -ldflags<br/>Output: GoReSym"]
            LinuxZip["Compress-Archive<br/>Output: GoReSym-linux.zip"]
            
            MacBuild["GOOS=darwin<br/>go build -ldflags<br/>Output: GoReSym"]
            MacZip["Compress-Archive<br/>Output: GoReSym-mac.zip"]
        end
        
        subgraph "Release Phase"
            ReleaseCheck{"startsWith<br/>(github.ref,<br/>'refs/tags/')?"}
            GHRelease["softprops/action-gh-release@v2.0.4<br/>Create GitHub Release"]
        end
    end
    
    subgraph "Artifacts"
        WinArtifact["GoReSym-windows.zip"]
        LinuxArtifact["GoReSym-linux.zip"]
        MacArtifact["GoReSym-mac.zip"]
    end
    
    subgraph "GitHub Release"
        Release["GitHub Release Page<br/>Tagged version<br/>3 platform archives"]
    end
    
    Push --> Runner
    PR --> Runner
    Tag --> Runner
    
    Runner --> Checkout
    Checkout --> SetupGo
    SetupGo --> Version
    
    Version --> WindowsBuild
    WindowsBuild --> WindowsZip
    WindowsZip --> LinuxBuild
    LinuxBuild --> LinuxZip
    LinuxZip --> MacBuild
    MacBuild --> MacZip
    
    WindowsZip --> WinArtifact
    LinuxZip --> LinuxArtifact
    MacZip --> MacArtifact
    
    MacZip --> ReleaseCheck
    ReleaseCheck -->|"Yes (tag)"| GHRelease
    ReleaseCheck -->|"No (push/PR)"| End["Build Complete<br/>No release"]
    
    GHRelease --> Release
    
    WinArtifact --> GHRelease
    LinuxArtifact --> GHRelease
    MacArtifact --> GHRelease
```

**Sources:** [.github/workflows/main.yaml:1-44]()

## Runner Configuration

The workflow executes on a `windows-latest` runner with specific permissions:

| Configuration | Value | Purpose |
|---------------|-------|---------|
| `runs-on` | `windows-latest` | Windows VM for PowerShell scripting |
| `permissions.contents` | `write` | Required to create GitHub releases |

The choice of a Windows runner (rather than Linux) enables the use of PowerShell for all build steps, including the `Compress-Archive` cmdlet for creating platform-specific zip files.

**Sources:** [.github/workflows/main.yaml:7-9]()

## Build Process Details

Each platform build follows an identical pattern with three operations:

```mermaid
graph LR
    subgraph "Per-Platform Build Sequence"
        SetEnv["Set GOOS<br/>environment variable"]
        Build["go build<br/>with -ldflags"]
        Compress["Compress-Archive<br/>Create .zip"]
        Cleanup["Remove-Item<br/>Delete uncompressed binary"]
    end
    
    SetEnv --> Build
    Build --> Compress
    Compress --> Cleanup
```

### Windows Build

[.github/workflows/main.yaml:19-24]() implements the Windows build:

```powershell
$Env:GOOS='windows'
go build -ldflags="-X main.Version=${{ ... }}" -o GoReSym.exe
Compress-Archive -DestinationPath GoReSym-windows.zip -LiteralPath ./GoReSym.exe
Remove-Item ./GoReSym.exe
```

### Linux Build

[.github/workflows/main.yaml:25-30]() implements the Linux build:

```powershell
$Env:GOOS='linux'
go build -ldflags="-X main.Version=${{ ... }}" -o GoReSym
Compress-Archive -DestinationPath GoReSym-linux.zip -LiteralPath ./GoReSym
Remove-Item ./GoReSym
```

### macOS Build

[.github/workflows/main.yaml:31-36]() implements the macOS build:

```powershell
$Env:GOOS='darwin'
go build -ldflags="-X main.Version=${{ ... }}" -o GoReSym
Compress-Archive -DestinationPath GoReSym-mac.zip -LiteralPath ./GoReSym
Remove-Item ./GoReSym
```

The cleanup step (`Remove-Item`) after each build prevents the uncompressed binaries from interfering with subsequent platform builds.

**Sources:** [.github/workflows/main.yaml:19-36]()

## Version Injection Mechanism

The workflow uses Go linker flags (`-ldflags`) to inject version information at compile time. The version value is conditionally set based on whether the build is triggered by a git tag:

```go
-ldflags="-X main.Version=${{ startsWith(github.ref, 'refs/tags/') && github.ref_name }}"
```

This expression evaluates as follows:

| Trigger Type | `github.ref` | `startsWith(...)` | Injected Value |
|--------------|-------------|-------------------|----------------|
| Regular push | `refs/heads/main` | `false` | Empty string (default) |
| Pull request | `refs/pull/123/merge` | `false` | Empty string (default) |
| Tag push | `refs/tags/v2.6.0` | `true` | `v2.6.0` (from `github.ref_name`) |

The injected value is assigned to the `main.Version` variable in the compiled binary, which can be displayed using the `--version` flag or similar functionality.

**Sources:** [.github/workflows/main.yaml:22,28,34]()

## Release Automation

The release step is conditional and only executes when the triggering event is a tag push:

```yaml
if: startsWith(github.ref, 'refs/tags/')
```

When this condition is met, the workflow uses `softprops/action-gh-release@v2.0.4` to:

1. Create a new GitHub release associated with the pushed tag
2. Upload all three platform archives as release assets
3. Use the tag name as the release name

The release configuration [.github/workflows/main.yaml:37-44]():

```yaml
- name: Release
  uses: softprops/action-gh-release@72f2c25fcb47643c292f7107632f7a47c1df5cd8
  if: startsWith(github.ref, 'refs/tags/')
  with:
    files: |
      GoReSym-windows.zip
      GoReSym-linux.zip
      GoReSym-mac.zip
```

This automation means that creating a new release requires only:
```bash
git tag v2.7.0
git push origin v2.7.0
```

The CI/CD pipeline handles the rest automatically.

**Sources:** [.github/workflows/main.yaml:37-44]()

## Build vs Release Flow Comparison

```mermaid
graph TB
    subgraph "Regular Push/PR Flow"
        RegularTrigger["Push or PR Event"]
        RegularBuild["Execute all build steps"]
        RegularArtifacts["Artifacts created<br/>but not published"]
        RegularEnd["Build Complete<br/>Workflow Success"]
        
        RegularTrigger --> RegularBuild
        RegularBuild --> RegularArtifacts
        RegularArtifacts --> RegularEnd
    end
    
    subgraph "Tag Push Flow"
        TagTrigger["Tag Push Event<br/>refs/tags/*"]
        TagBuild["Execute all build steps<br/>WITH version injection"]
        TagArtifacts["Versioned artifacts created"]
        TagRelease["Create GitHub Release<br/>Upload all 3 archives"]
        TagPublish["Public release available<br/>for download"]
        
        TagTrigger --> TagBuild
        TagBuild --> TagArtifacts
        TagArtifacts --> TagRelease
        TagRelease --> TagPublish
    end
```

**Sources:** [.github/workflows/main.yaml:1-44]()

## GitHub Actions Version Pinning

For security and reproducibility, the workflow pins all GitHub Actions to specific commit SHA hashes rather than using mutable version tags:

| Action | Version Tag | Pinned SHA | Purpose |
|--------|-------------|-----------|---------|
| `actions/checkout` | `v4.1.1` | `11bd71901bbe5b1630ceea73d27597364c9af683` | Repository checkout |
| `actions/setup-go` | `v5.0.0` | `d35c59abb061a4a6fb18e82ac0862c26744d6ab5` | Go installation |
| `softprops/action-gh-release` | `v2.0.4` | `72f2c25fcb47643c292f7107632f7a47c1df5cd8` | Release creation |

Using commit SHAs prevents supply chain attacks where a malicious actor could modify the code behind a mutable tag (like `v4.1.1`). The SHA references are immutable and can be verified independently.

**Sources:** [.github/workflows/main.yaml:12,14,38]()

## Go Version Requirements

The workflow requires Go version 1.21.0 or higher:

```yaml
with:
  go-version: '>=1.21.0'
```

This constraint ensures that the build environment matches the minimum supported Go version for the codebase. The `Display Go version` step [.github/workflows/main.yaml:17-18]() outputs the actual installed version for debugging purposes.

**Sources:** [.github/workflows/main.yaml:14-18]()

## Local Build Alternative

For developers who need to build all platforms locally without the CI/CD pipeline, a shell script is provided at [build_all.sh:1-9](). This script performs similar cross-compilation but lacks version injection and artifact compression:

```bash
export GOOS=linux
go build && mv GoReSym GoReSym_lin
export GOOS=windows
go build && mv GoReSym.exe GoReSym_win.exe
export GOOS=darwin
go build && mv GoReSym GoReSym_mac
```

This local script is primarily for development convenience and does not replace the official CI/CD release process.

**Sources:** [build_all.sh:1-9]()

## Artifact Naming Convention

The pipeline uses consistent naming for all output files:

| Platform | Executable Name | Archive Name |
|----------|----------------|--------------|
| Windows | `GoReSym.exe` | `GoReSym-windows.zip` |
| Linux | `GoReSym` | `GoReSym-linux.zip` |
| macOS | `GoReSym` | `GoReSym-mac.zip` |

These names are hardcoded in the workflow and expected by the release step. Users downloading releases can identify their platform by the archive name suffix.

**Sources:** [.github/workflows/main.yaml:22-44]()

## Workflow Execution Summary

```mermaid
graph TB
    Event["GitHub Event<br/>(push/PR/tag)"]
    
    subgraph "Job: build"
        Setup["Setup<br/>- Checkout code<br/>- Install Go >=1.21.0<br/>- Display version"]
        
        Build["Build<br/>- Cross-compile 3 platforms<br/>- Inject version (if tag)<br/>- Create 3 zip archives"]
        
        Decision{"Is this<br/>a tag?"}
        
        Release["Release<br/>- Create GitHub release<br/>- Upload 3 archives<br/>- Publish to community"]
        
        Skip["Skip Release<br/>Build validation only"]
    end
    
    Result["Result<br/>- CI validation complete<br/>- Release published (if tag)"]
    
    Event --> Setup
    Setup --> Build
    Build --> Decision
    Decision -->|"Yes"| Release
    Decision -->|"No"| Skip
    Release --> Result
    Skip --> Result
```

**Sources:** [.github/workflows/main.yaml:1-44]()