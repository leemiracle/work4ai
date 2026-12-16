<!-- source: DeepWiki mcp.deepwiki.com · repo mandiant/GoReSym · page 5 Binary Format Support · fetched 2026-11-16 -->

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

