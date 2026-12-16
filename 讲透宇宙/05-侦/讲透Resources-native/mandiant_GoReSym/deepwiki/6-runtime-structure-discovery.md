<!-- source: DeepWiki mcp.deepwiki.com · repo mandiant/GoReSym · page 6 Runtime Structure Discovery · fetched 2026-11-16 -->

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

