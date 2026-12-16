<!-- source: DeepWiki mcp.deepwiki.com · repo m4b/goblin · page 5 PE Format Support · fetched 2026-11-16 -->

# PE Format Support

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/pe/header.rs](src/pe/header.rs)
- [src/pe/mod.rs](src/pe/mod.rs)
- [src/pe/options.rs](src/pe/options.rs)

</details>



This page provides an overview of goblin's PE (Portable Executable) format parsing capabilities. PE is the executable format used by Windows operating systems for executables, DLLs, object files, and drivers. Goblin supports parsing PE32 (32-bit), PE32+ (64-bit), COFF object files, and TE (Terse Executable) format used in UEFI firmware.

For detailed information about specific PE components, see:
- [PE Headers and Structure](#5.1) - DOS header, COFF header, optional header parsing
- [PE Import and Export Tables](#5.2) - Dynamic linking and symbol resolution
- [PE Sections and Data Directories](#5.3) - Section tables and data directory structure
- [PE Debug and Security Information](#5.4) - Debug data, certificates, and metadata

## PE Format Variants

Goblin provides three primary types for parsing different PE variants:

| Type | Description | Feature Flag | Primary Use Case |
|------|-------------|--------------|------------------|
| `PE<'a>` | Full PE32/PE32+ executable | `pe32`, `pe64` | Windows executables and DLLs |
| `Coff<'a>` | COFF object file | `pe32`, `pe64` | Intermediate build artifacts |
| `TE<'a>` | Terse Executable | `te` | UEFI firmware components |

The main difference between variants is the header structure and the presence of DOS stub information. PE files include a complete DOS header and optional header, COFF files are bare object files without DOS headers, and TE files are stripped-down PE files optimized for size in firmware environments.

Sources: [src/pe/mod.rs:47-95](), [src/pe/mod.rs:602-656](), [src/pe/mod.rs:659-691]()

## The PE Structure

The `PE<'a>` struct is the primary interface for working with PE binaries. It contains parsed representations of all major PE components:

```mermaid
graph TB
    PE["PE<'a>"]
    Header["header: Header<'a>"]
    Sections["sections: Vec<SectionTable>"]
    ExportData["export_data: Option<ExportData<'a>>"]
    ImportData["import_data: Option<ImportData<'a>>"]
    DebugData["debug_data: Option<DebugData<'a>>"]
    TlsData["tls_data: Option<TlsData<'a>>"]
    ExceptionData["exception_data: Option<ExceptionData<'a>>"]
    RelocationData["relocation_data: Option<RelocationData<'a>>"]
    LoadConfigData["load_config_data: Option<LoadConfigData>"]
    Certificates["certificates: CertificateDirectoryTable<'a>"]
    ResourceData["resource_data: Option<ResourceData<'a>>"]
    ClrData["clr_data: Option<ClrData<'a>>"]
    
    PE --> Header
    PE --> Sections
    PE --> ExportData
    PE --> ImportData
    PE --> DebugData
    PE --> TlsData
    PE --> ExceptionData
    PE --> RelocationData
    PE --> LoadConfigData
    PE --> Certificates
    PE --> ResourceData
    PE --> ClrData
    
    Header -.-> DosHeader["dos_header: DosHeader"]
    Header -.-> CoffHeader["coff_header: CoffHeader"]
    Header -.-> OptionalHeader["optional_header: Option<OptionalHeader>"]
```

**PE Structure Components**

The `PE` struct aggregates both raw structural data and synthesized information:

- **Structural Components**: `header`, `sections` - Direct representations of PE format structures
- **Data Directories**: `export_data`, `import_data`, `debug_data`, etc. - Parsed content from data directory entries
- **Synthesized Data**: `exports`, `imports`, `libraries` - High-level representations derived from raw data
- **Metadata**: `is_lib`, `is_64`, `entry`, `image_base` - Computed properties about the binary

Sources: [src/pe/mod.rs:47-95]()

## Parsing Entry Points

### PE::parse

The main entry point for parsing PE binaries is `PE::parse`:

```rust
// Basic parsing with default options
let pe = PE::parse(bytes)?;

// Parsing with custom options
let opts = ParseOptions::default()
    .with_parse_mode(ParseMode::Permissive);
let pe = PE::parse_with_opts(bytes, &opts)?;
```

The parser automatically:
1. Detects PE32 vs PE32+ format based on magic numbers
2. Parses headers (DOS, COFF, Optional)
3. Extracts section table
4. Processes all data directories (exports, imports, debug, etc.)
5. Synthesizes high-level structures like export/import lists

Sources: [src/pe/mod.rs:98-101](), [src/pe/mod.rs:104-411]()

### Coff::parse

For COFF object files without DOS headers:

```rust
let coff = Coff::parse(bytes)?;
```

COFF parsing focuses on sections, symbols, and string tables relevant to object files. COFF symbol tables are deprecated for PE executables but remain important for object files.

Sources: [src/pe/mod.rs:673-690]()

### TE::parse

For UEFI Terse Executable format:

```rust
#[cfg(feature = "te")]
let te = TE::parse(bytes)?;
```

TE parsing handles RVA fixups since TE files have stripped headers. The `rva_offset` field must be applied to addresses not automatically adjusted by the parser.

Sources: [src/pe/mod.rs:625-656]()

## Parsing Options

The `ParseOptions` struct controls parser behavior:

| Option | Type | Default | Description |
|--------|------|---------|-------------|
| `resolve_rva` | `bool` | `true` | Whether to translate RVAs to file offsets |
| `parse_attribute_certificates` | `bool` | `true` | Parse Authenticode certificate table |
| `parse_tls_data` | `bool` | `true` | Parse TLS initialization data |
| `parse_mode` | `ParseMode` | `Strict` | Error handling strategy |

The `parse_mode` setting is particularly important:
- **Strict**: Fail immediately on any parsing error
- **Permissive**: Continue parsing when possible, logging warnings for issues

Permissive mode is useful for analyzing malformed or packed binaries where some structures may be corrupted but others remain valid.

Sources: [src/pe/options.rs:1-47]()

## PE Parsing Architecture

**PE Parser Component Flow**

```mermaid
graph TD
    Input["bytes: &[u8]"]
    ParseEntry["PE::parse / PE::parse_with_opts"]
    HeaderParse["Header::parse_with_opts"]
    DosHeader["DosHeader::parse"]
    DosStub["DosStub::parse"]
    RichHeader["RichHeader::parse"]
    CoffHeader["CoffHeader::parse"]
    OptionalHeader["OptionalHeader::parse"]
    
    SectionParse["CoffHeader::sections_with_opts"]
    DataDirParse["Parse Data Directories"]
    
    ExportParse["ExportData::parse_with_opts"]
    ImportParse["ImportData::parse_with_opts"]
    DebugParse["DebugData::parse_with_opts"]
    TlsParse["TlsData::parse_with_opts"]
    ExceptionParse["ExceptionData::parse_with_opts"]
    RelocationParse["RelocationData::parse_with_opts"]
    LoadConfigParse["LoadConfigData::parse_with_opts"]
    CertParse["enumerate_certificates"]
    ResourceParse["ResourceData::parse_with_opts"]
    ClrParse["ClrData::parse_with_opts"]
    
    PEStruct["PE<'a> struct"]
    
    Input --> ParseEntry
    ParseEntry --> HeaderParse
    HeaderParse --> DosHeader
    HeaderParse --> DosStub
    HeaderParse --> RichHeader
    HeaderParse --> CoffHeader
    HeaderParse --> OptionalHeader
    
    ParseEntry --> SectionParse
    ParseEntry --> DataDirParse
    
    DataDirParse --> ExportParse
    DataDirParse --> ImportParse
    DataDirParse --> DebugParse
    DataDirParse --> TlsParse
    DataDirParse --> ExceptionParse
    DataDirParse --> RelocationParse
    DataDirParse --> LoadConfigParse
    DataDirParse --> CertParse
    DataDirParse --> ResourceParse
    DataDirParse --> ClrParse
    
    HeaderParse --> PEStruct
    SectionParse --> PEStruct
    ExportParse --> PEStruct
    ImportParse --> PEStruct
    DebugParse --> PEStruct
    TlsParse --> PEStruct
    ExceptionParse --> PEStruct
    RelocationParse --> PEStruct
    LoadConfigParse --> PEStruct
    CertParse --> PEStruct
    ResourceParse --> PEStruct
    ClrParse --> PEStruct
```

The parsing process follows a hierarchical approach:

1. **Header Parsing**: DOS header validation, PE signature check, COFF header extraction
2. **Optional Header Processing**: Determine PE32 vs PE32+ format, extract data directory pointers
3. **Section Table Parsing**: Extract section metadata following the optional header
4. **Data Directory Processing**: Parse each populated data directory based on optional header entries
5. **Structure Assembly**: Collect all components into the unified `PE<'a>` struct

Error handling respects the `parse_mode` setting. In permissive mode, failures in individual data directory parsing do not abort the entire parse operation.

Sources: [src/pe/mod.rs:104-411]()

## Architecture-Specific Handling

**PE32 vs PE32+ Dispatch**

```mermaid
graph TB
    OptionalHeader["OptionalHeader magic field"]
    Magic32["MAGIC_32 = 0x10b"]
    Magic64["MAGIC_64 = 0x20b"]
    
    Is64Check["is_64 = container() == Container::Big"]
    
    ImportParse32["ImportData::parse_with_opts<u32>"]
    ImportParse64["ImportData::parse_with_opts<u64>"]
    
    ImportCreate32["Import::parse<u32>"]
    ImportCreate64["Import::parse<u64>"]
    
    TlsParse32["TlsData::parse_with_opts (32-bit)"]
    TlsParse64["TlsData::parse_with_opts (64-bit)"]
    
    LoadConfigParse32["LoadConfigData::parse_with_opts (32-bit)"]
    LoadConfigParse64["LoadConfigData::parse_with_opts (64-bit)"]
    
    OptionalHeader --> Magic32
    OptionalHeader --> Magic64
    
    Magic32 --> Is64Check
    Magic64 --> Is64Check
    
    Is64Check -->|"is_64 = false"| ImportParse32
    Is64Check -->|"is_64 = true"| ImportParse64
    
    ImportParse32 --> ImportCreate32
    ImportParse64 --> ImportCreate64
    
    Is64Check -->|"is_64 = false"| TlsParse32
    Is64Check -->|"is_64 = true"| TlsParse64
    
    Is64Check -->|"is_64 = false"| LoadConfigParse32
    Is64Check -->|"is_64 = true"| LoadConfigParse64
```

Many PE structures differ between 32-bit and 64-bit formats. The parser uses generic programming with the `Bitfield` trait to handle both architectures with shared code. The `is_64` flag, determined from the optional header magic value, controls dispatch to architecture-specific parsing routines.

Key differences between PE32 and PE32+:
- Optional header size and field layout
- Import Address Table (IAT) entry size (4 vs 8 bytes)
- TLS data structure size
- Load configuration structure size and fields
- Image base type (32-bit vs 64-bit)

Sources: [src/pe/mod.rs:134-173](), [src/pe/mod.rs:198-229]()

## Data Directory Processing

The optional header contains a data directories array with pointers to specialized data structures. Each directory entry has a virtual address (RVA) and size:

**Data Directories in PE**

| Directory Index | Name | Parsed Type | Condition |
|----------------|------|-------------|-----------|
| 0 | Export Table | `ExportData` | If present |
| 1 | Import Table | `ImportData` | If present |
| 2 | Resource Table | `ResourceData` | If present |
| 3 | Exception Table | `ExceptionData` | x64 only |
| 4 | Certificate Table | `CertificateDirectoryTable` | If `parse_attribute_certificates` |
| 5 | Base Relocation Table | `RelocationData` | If present |
| 6 | Debug | `DebugData` | If present |
| 10 | Load Config Table | `LoadConfigData` | If present |
| 11 | Bound Import | - | Not parsed |
| 12 | Import Address Table | - | Part of `ImportData` |
| 13 | Delay Import Descriptor | - | Not parsed |
| 14 | CLR Runtime Header | `ClrData` | If present |
| 9 | TLS Table | `TlsData` | If present |

Some data directories are parsed conditionally:
- Exception data is only parsed for x64 binaries (`COFF_MACHINE_X86_64`)
- Certificate table parsing respects the `parse_attribute_certificates` option
- Missing directories result in `None` values rather than errors

Sources: [src/pe/mod.rs:175-378]()

## Permissive Parsing

The permissive parsing mode enables analysis of malformed or packed binaries. This is critical for malware analysis and forensics where binaries may be intentionally corrupted:

```rust
let opts = ParseOptions::default()
    .with_parse_mode(ParseMode::Permissive);
let pe = PE::parse_with_opts(bytes, &opts)?;
```

Permissive mode uses the `.or_permissive_and_default()` pattern throughout the codebase:

```rust
debug_data = debug::DebugData::parse_with_opts(
    bytes, debug_table, &sections, file_alignment, opts,
)
.map(Some)
.or_permissive_and_default(
    opts.parse_mode.is_permissive(),
    "Failed to parse debug data",
)?;
```

This pattern:
1. Attempts to parse the data structure
2. If parsing fails and permissive mode is enabled, logs a warning and returns a default value
3. If parsing fails in strict mode, propagates the error

Common scenarios where permissive parsing helps:
- Packed executables with PE pointers before DOS stub offset
- Corrupted data directories that don't affect other sections
- Malformed debug information in otherwise valid executables

Sources: [src/pe/mod.rs:232-243](), [src/pe/mod.rs:278-283](), [src/pe/mod.rs:296-300](), [src/pe/header.rs:941-946]()

## Writing PE Files

The `PE` struct implements `TryIntoCtx` for writing modified PE files back to bytes:

```rust
use scroll::Pwrite;

let mut output = vec![0u8; pe_size];
output.pwrite_with(pe, 0, scroll::LE)?;
```

The writer:
1. Writes the complete header structure (DOS, COFF, optional)
2. Writes section table entries
3. Writes section data at their specified file offsets
4. Writes certificate table if present
5. Handles file alignment padding

Writing is primarily used for:
- PE file manipulation and patching
- Adding/modifying sections
- Updating certificates or debug information

**Note**: Symbol tables in PE are deprecated and not supported for writing. The assertion at [src/pe/mod.rs:563-566]() enforces this constraint.

Sources: [src/pe/mod.rs:520-600]()

## Module Organization

The PE parser is organized into specialized submodules:

| Module | Purpose | Key Types |
|--------|---------|-----------|
| `header` | Header structures | `DosHeader`, `CoffHeader`, `Header`, `TeHeader`, `RichHeader` |
| `optional_header` | Optional header | `OptionalHeader`, `StandardFields`, `WindowsFields`, `DataDirectories` |
| `section_table` | Section metadata | `SectionTable` |
| `export` | Export directory | `ExportData`, `Export` |
| `import` | Import directory | `ImportData`, `Import`, `SyntheticImportDirectoryEntry` |
| `debug` | Debug information | `DebugData`, `CodeView`, `ImageDebugDirectory` |
| `certificate_table` | Authenticode | `CertificateDirectoryTable`, `AttributeCertificate` |
| `tls` | Thread Local Storage | `TlsData`, `TlsDirectory32`, `TlsDirectory64` |
| `exception` | Exception handling | `ExceptionData`, `RuntimeFunction` |
| `relocation` | Base relocations | `RelocationData`, `BaseRelocation` |
| `load_config` | Load configuration | `LoadConfigData`, `LoadConfigDirectory32`, `LoadConfigDirectory64` |
| `resource` | Resources | `ResourceData`, `ResourceDirectory` |
| `clr` | .NET metadata | `ClrData`, `ClrMetadata` |
| `characteristic` | COFF characteristics | Constants like `IMAGE_FILE_DLL` |
| `dll_characteristic` | DLL characteristics | Constants like `IMAGE_DLLCHARACTERISTICS_NX_COMPAT` |
| `subsystem` | Subsystem types | Constants like `IMAGE_SUBSYSTEM_WINDOWS_GUI` |
| `symbol` | COFF symbols | `SymbolTable`, `Symbol` |
| `utils` | Utilities | RVA translation, alignment helpers |

Each module handles a specific aspect of the PE format, with parsing methods following the pattern `Type::parse_with_opts(bytes, params, opts)`.

Sources: [src/pe/mod.rs:14-34]()

---

