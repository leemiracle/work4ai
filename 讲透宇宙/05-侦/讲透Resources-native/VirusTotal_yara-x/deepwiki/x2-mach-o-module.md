<!-- source: DeepWiki mcp.deepwiki.com · repo VirusTotal/yara-x · extra page Mach-O Module · fetched 2026-11-16 -->

# Mach-O Module

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lib/src/modules/macho/mod.rs](lib/src/modules/macho/mod.rs)
- [lib/src/modules/macho/parser.rs](lib/src/modules/macho/parser.rs)
- [lib/src/modules/macho/tests/mod.rs](lib/src/modules/macho/tests/mod.rs)
- [lib/src/modules/macho/tests/testdata/01ac68a14f0ff5faa72bb33e768bfaae4d21de61f776e2405324c498ef52b21b.out](lib/src/modules/macho/tests/testdata/01ac68a14f0ff5faa72bb33e768bfaae4d21de61f776e2405324c498ef52b21b.out)
- [lib/src/modules/macho/tests/testdata/36683ce8ec4ab6c07330930b523ee0d68b2b410f654a30c70250da890cfbf3c9.in.zip](lib/src/modules/macho/tests/testdata/36683ce8ec4ab6c07330930b523ee0d68b2b410f654a30c70250da890cfbf3c9.in.zip)
- [lib/src/modules/macho/tests/testdata/36683ce8ec4ab6c07330930b523ee0d68b2b410f654a30c70250da890cfbf3c9.out](lib/src/modules/macho/tests/testdata/36683ce8ec4ab6c07330930b523ee0d68b2b410f654a30c70250da890cfbf3c9.out)
- [lib/src/modules/macho/tests/testdata/3c7879d0b6419b39f9a3ea6372576c25152d9bbc9edafe4953e3eb8ee3a89bad.in.zip](lib/src/modules/macho/tests/testdata/3c7879d0b6419b39f9a3ea6372576c25152d9bbc9edafe4953e3eb8ee3a89bad.in.zip)
- [lib/src/modules/macho/tests/testdata/3c7879d0b6419b39f9a3ea6372576c25152d9bbc9edafe4953e3eb8ee3a89bad.out](lib/src/modules/macho/tests/testdata/3c7879d0b6419b39f9a3ea6372576c25152d9bbc9edafe4953e3eb8ee3a89bad.out)
- [lib/src/modules/macho/tests/testdata/3d27411e4465ae14ab2d02e1f2a6dafb2bb8114803e8b26c0652ce4afccb94e1.out](lib/src/modules/macho/tests/testdata/3d27411e4465ae14ab2d02e1f2a6dafb2bb8114803e8b26c0652ce4afccb94e1.out)
- [lib/src/modules/macho/tests/testdata/4d0725d5c506c7ec26be89ec12b53a00bae94f868ce65a3352177dd6a75797ff.out](lib/src/modules/macho/tests/testdata/4d0725d5c506c7ec26be89ec12b53a00bae94f868ce65a3352177dd6a75797ff.out)
- [lib/src/modules/macho/tests/testdata/4f57ca1fb8889190bf77c26e0fa5794f5eb6e11606e6ba230caa704ce7d7828f.out](lib/src/modules/macho/tests/testdata/4f57ca1fb8889190bf77c26e0fa5794f5eb6e11606e6ba230caa704ce7d7828f.out)
- [lib/src/modules/macho/tests/testdata/5fad2944f6d9e36f6dc21ad3ea79fa394e400276ef05b93daa78717daffcd803.out](lib/src/modules/macho/tests/testdata/5fad2944f6d9e36f6dc21ad3ea79fa394e400276ef05b93daa78717daffcd803.out)
- [lib/src/modules/macho/tests/testdata/8962a76d0aeaee3326cf840de11543c8beebeb768e712bd3b754b5cd3e151356.out](lib/src/modules/macho/tests/testdata/8962a76d0aeaee3326cf840de11543c8beebeb768e712bd3b754b5cd3e151356.out)
- [lib/src/modules/macho/tests/testdata/a1da3d22c5ec85143faf5f69fb18d79cb0e7394c7b5065f74b7ce8c52ace75f1.out](lib/src/modules/macho/tests/testdata/a1da3d22c5ec85143faf5f69fb18d79cb0e7394c7b5065f74b7ce8c52ace75f1.out)
- [lib/src/modules/macho/tests/testdata/a7f31b44e44700104f1780aca996f094e91f3669fc6f99c8b7047e26ec44c168.in.zip](lib/src/modules/macho/tests/testdata/a7f31b44e44700104f1780aca996f094e91f3669fc6f99c8b7047e26ec44c168.in.zip)
- [lib/src/modules/macho/tests/testdata/a7f31b44e44700104f1780aca996f094e91f3669fc6f99c8b7047e26ec44c168.out](lib/src/modules/macho/tests/testdata/a7f31b44e44700104f1780aca996f094e91f3669fc6f99c8b7047e26ec44c168.out)
- [lib/src/modules/macho/tests/testdata/b4f68a58658ceceb368520dafc35b270272ac27b8890d5b3ff0b968170471e2b.out](lib/src/modules/macho/tests/testdata/b4f68a58658ceceb368520dafc35b270272ac27b8890d5b3ff0b968170471e2b.out)
- [lib/src/modules/macho/tests/testdata/chess.out](lib/src/modules/macho/tests/testdata/chess.out)
- [lib/src/modules/macho/tests/testdata/f3cde7740370819a974d1bc7fbeae1946382e3377e64f3162bcc3a5cb34828b7.out](lib/src/modules/macho/tests/testdata/f3cde7740370819a974d1bc7fbeae1946382e3377e64f3162bcc3a5cb34828b7.out)
- [lib/src/modules/macho/tests/testdata/macho_x86_object_file.out](lib/src/modules/macho/tests/testdata/macho_x86_object_file.out)
- [lib/src/modules/macho/tests/testdata/tiny_universal.out](lib/src/modules/macho/tests/testdata/tiny_universal.out)
- [lib/src/modules/modules.rs](lib/src/modules/modules.rs)
- [lib/src/modules/protos/generated/mod.rs](lib/src/modules/protos/generated/mod.rs)

</details>



The Mach-O module provides parsing and analysis capabilities for Apple's Mach-O (Mach Object) binary format used on macOS, iOS, and other Apple platforms. This module extracts metadata from both single-architecture and multi-architecture (FAT/Universal) binaries, including headers, load commands, segments, sections, dynamic libraries, symbols, code signatures, and entitlements.

For information about other file format modules, see [Other Modules](#3.1.3). For general module system architecture, see [Module System](#1.3).

## Module Architecture

The Mach-O module follows a layered architecture that transforms binary data into structured Protocol Buffer messages accessible to YARA rules.

### Parser Pipeline

```mermaid
flowchart TD
    A["Binary Data"] --> B["MachO::parse()"]
    B --> C{"Magic Number Check"}
    C -->|"FAT_MAGIC variants"| D["parse_fat_macho_file()"]
    C -->|"MH_MAGIC variants"| E["parse_macho_file()"]
    
    D --> F["FatArch Structure Array"]
    F --> G["Individual MachOFile Parsing"]
    E --> H["Single MachOFile"]
    G --> H
    
    H --> I["Load Command Processing"]
    I --> J["MachOFile::command()"]
    J --> K["Segment/Section Parsing"]
    J --> L["Dylib Parsing"]
    J --> M["Symbol Table Parsing"]
    J --> N["Code Signature Parsing"]
    
    K --> O["Protobuf Conversion"]
    L --> O
    M --> O
    N --> O
    O --> P["Macho Protocol Buffer"]
```

Sources: [lib/src/modules/macho/parser.rs:157-172](), [lib/src/modules/macho/parser.rs:177-239](), [lib/src/modules/macho/parser.rs:241-451]()

### Data Structure Hierarchy

```mermaid
classDiagram
    class MachO {
        +Option~u32~ fat_magic
        +Vec~FatArch~ archs
        +Vec~MachOFile~ files
        +parse(data) MachO
    }
    
    class MachOFile {
        +Endianness endianness
        +bool is_32_bits
        +MachOHeader header
        +Vec~Segment~ segments
        +Vec~Dylib~ dylibs
        +Option~Symtab~ symtab
        +Vec~String~ exports
        +Vec~String~ imports
        +rva_to_offset(rva) Option~u64~
    }
    
    class FatArch {
        +u32 cputype
        +u32 cpusubtype
        +u64 offset
        +u64 size
        +u32 align
        +u32 reserved
    }
    
    class Segment {
        +&[u8] segname
        +u64 vmaddr
        +u64 vmsize
        +Vec~Section~ sections
    }
    
    class Dylib {
        +&[u8] name
        +u32 timestamp
        +u32 current_version
        +u32 compatibility_version
    }
    
    MachO "1" --> "*" FatArch
    MachO "1" --> "*" MachOFile
    MachOFile "1" --> "*" Segment
    MachOFile "1" --> "*" Dylib
    Segment "1" --> "*" Section
```

Sources: [lib/src/modules/macho/parser.rs:140-154](), [lib/src/modules/macho/parser.rs:454-480](), [lib/src/modules/macho/parser.rs:482-492]()

## Core Components

### Parser Implementation

The main parsing logic is implemented in the `MachO` struct with two primary entry points:

- `parse_fat_macho_file()` - Handles multi-architecture binaries with magic numbers `FAT_MAGIC`, `FAT_CIGAM`, `FAT_MAGIC_64`, or `FAT_CIGAM_64`.
- `parse_macho_file()` - Handles single-architecture binaries with magic numbers `MH_MAGIC`, `MH_CIGAM`, `MH_MAGIC_64`, or `MH_CIGAM_64`.

The parser uses the `nom` crate for binary parsing and automatically detects endianness and 32/64-bit architecture from magic numbers.

Sources: [lib/src/modules/macho/parser.rs:32-41](), [lib/src/modules/macho/parser.rs:159-172](), [lib/src/modules/macho/parser.rs:177-239](), [lib/src/modules/macho/parser.rs:241-451]()

### Load Command Processing

The `MachOFile::command()` method processes various load command types using `nom` parsers:

| Load Command | Constant | Purpose |
|--------------|----------|---------|
| LC_SEGMENT/LC_SEGMENT_64 | 0x01/0x19 | Memory segments and sections |
| LC_LOAD_DYLIB | 0x0c | Dynamic library dependencies |
| LC_SYMTAB | 0x02 | Symbol table information |
| LC_CODE_SIGNATURE | 0x1d | Code signature data |
| LC_MAIN | 0x28 | Entry point and stack size |
| LC_UUID | 0x1b | Unique identifier |
| LC_RPATH | 0x1c | Runtime search paths |

Sources: [lib/src/modules/macho/parser.rs:556-681](), [lib/src/modules/macho/parser.rs:92-121]()

### Multi-Architecture Support

Fat binaries contain multiple architectures in a single file. The parser extracts architecture information and processes each embedded Mach-O file independently:

```mermaid
flowchart LR
    A["FAT Binary"] --> B["fat_header"]
    B --> C["fat_arch[0]<br/>x86_64"]
    B --> D["fat_arch[1]<br/>ARM64"]
    
    C --> E["MachO File 1<br/>offset: fat_arch[0].offset<br/>size: fat_arch[0].size"]
    D --> F["MachO File 2<br/>offset: fat_arch[1].offset<br/>size: fat_arch[1].size"]
    
    E --> G["Individual Parsing"]
    F --> G
```

Sources: [lib/src/modules/macho/parser.rs:214-238]()

## Exported Functions

The module provides several functions accessible from YARA rules, defined in `lib/src/modules/macho/mod.rs`.

### Architecture-Specific Functions

- `file_index_for_arch(type_arg)` - Returns index of Mach-O file for CPU type.
- `file_index_for_arch(type_arg, subtype_arg)` - Returns index for CPU type and subtype.
- `entry_point_for_arch(type_arg)` - Returns entry point offset for architecture.
- `entry_point_for_arch(type_arg, subtype_arg)` - Returns entry point for architecture and subtype.

Sources: [lib/src/modules/macho/mod.rs:50-191]()

### Content Analysis Functions

- `has_entitlement(entitlement)` - Checks for specific entitlements (case-insensitive).
- `has_dylib(dylib_name)` - Checks for dynamic library dependencies (case-insensitive).
- `has_rpath(rpath)` - Checks for runtime paths (case-insensitive).
- `has_import(import)` - Checks for imported symbols (case-insensitive).
- `has_export(export)` - Checks for exported symbols (case-insensitive).

Sources: [lib/src/modules/macho/mod.rs:197-333]()

### Hash Functions

The module provides MD5 hash functions with caching for performance:

- `dylib_hash()` - MD5 hash of sorted, normalized dylib names.
- `entitlement_hash()` - MD5 hash of sorted, normalized entitlements.
- `export_hash()` - MD5 hash of sorted, normalized exports.
- `import_hash()` - MD5 hash of sorted, normalized imports.
- `sym_hash()` - MD5 hash of sorted, normalized symbol table entries.

Sources: [lib/src/modules/macho/mod.rs:336-579](), [lib/src/modules/macho/mod.rs:22-33]()

## Code Signature Processing

The module parses Apple code signatures using the `cs_superblob()` method:

```mermaid
flowchart TD
    A["Code Signature Data"] --> B["CSSuperBlob"]
    B --> C["CSBlobIndex Array"]
    C --> D{"Blob Type"}
    D -->|"CS_MAGIC_EMBEDDED_ENTITLEMENTS"| E["XML Entitlements"]
    D -->|"CS_MAGIC_BLOBWRAPPER"| F["Certificate Data"]
    
    E --> G["roxmltree::Document::parse()"]
    G --> H["Extract Entitlement Keys"]
    
    F --> I["der_parser Parsing"]
    I --> J["X.509 Certificate Chain"]
    J --> K["Extract Subject/Issuer Names"]
```

The parser extracts:
- Entitlements as XML key-value pairs.
- Certificate chains with subject/issuer information.
- Code directory hashes and metadata.

Sources: [lib/src/modules/macho/parser.rs:939-1085](), [lib/src/modules/macho/parser.rs:44-50]()

## Integration with YARA-X

The module integrates with the YARA-X module system through:

1. **Module Registration**: Registered via the feature flag `macho-module` in the central module registry.
2. **Main Entry Point**: The `main()` function in `mod.rs` processes binary data from `ScanContext` and returns a `Macho` protobuf message.
3. **Function Exports**: Functions marked with `#[module_export]` attribute are exposed to YARA rules.
4. **Caching**: Thread-local storage (`DYLIB_MD5_CACHE`, etc.) is used for MD5 hash caching to avoid redundant computations during a scan.

Sources: [lib/src/modules/modules.rs:18-19](), [lib/src/modules/macho/mod.rs:581-593](), [lib/src/modules/macho/mod.rs:22-33]()

## Test Data

The module includes extensive test data located in `lib/src/modules/macho/tests/testdata/`. This includes:
- Multi-architecture binaries (e.g., `tiny_universal.in.zip`).
- Architecture-specific files for x86 and ARM.
- Expected output files (`.out`) in YAML format used for validation.

Sources: [lib/src/modules/macho/tests/mod.rs:7-25](), [lib/src/modules/macho/tests/testdata/tiny_universal.out:1-15]()

---

