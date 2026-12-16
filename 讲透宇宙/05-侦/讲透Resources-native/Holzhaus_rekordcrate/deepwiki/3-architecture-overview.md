<!-- source: DeepWiki mcp.deepwiki.com · repo Holzhaus/rekordcrate · page 3 Architecture Overview · fetched 2026-11-16 -->

# Architecture Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [Cargo.lock](Cargo.lock)
- [Cargo.toml](Cargo.toml)
- [README.md](README.md)
- [src/lib.rs](src/lib.rs)
- [src/xor.rs](src/xor.rs)

</details>



## Purpose and Scope

This document describes the high-level architecture of rekordcrate, including its module organization, design patterns, dependencies, and how different components fit together. For details on specific file formats, see [PDB Database Format](#4), [ANLZ Analysis Format](#5), [Setting Files](#6), and [XML Format](#7). For information about using the library or CLI, see [Getting Started](#2) and [API Reference](#9).

## Module Organization

The rekordcrate library is organized into five public modules and one internal module, each handling a specific Rekordbox file format or providing shared functionality. The [src/lib.rs:26-31]() file defines this structure:

```mermaid
graph TB
    subgraph "rekordcrate Crate"
        LibRoot["lib.rs<br/>Public API Root"]
        
        PdbMod["pdb module<br/>(pub mod)"]
        AnlzMod["anlz module<br/>(pub mod)"]
        SettingMod["setting module<br/>(pub mod)"]
        XmlMod["xml module<br/>(pub mod)"]
        UtilMod["util module<br/>(pub mod)"]
        XorMod["xor module<br/>(pub crate mod)"]
        
        LibRoot --> PdbMod
        LibRoot --> AnlzMod
        LibRoot --> SettingMod
        LibRoot --> XmlMod
        LibRoot --> UtilMod
        LibRoot --> XorMod
        
        ErrorReexport["Re-exported:<br/>RekordcrateError"]
        ResultReexport["Re-exported:<br/>RekordcrateResult"]
        
        LibRoot --> ErrorReexport
        LibRoot --> ResultReexport
    end
    
    subgraph "File Formats Handled"
        PdbFiles["*.pdb files<br/>Database tables"]
        AnlzFiles["ANLZ*.DAT files<br/>Track analysis"]
        SettingFiles["*SETTING.DAT files<br/>Device configuration"]
        XmlFiles["*.xml files<br/>Playlist exports"]
    end
    
    PdbMod -.parses.-> PdbFiles
    AnlzMod -.parses.-> AnlzFiles
    SettingMod -.parses.-> SettingFiles
    XmlMod -.parses.-> XmlFiles
    
    AnlzMod -.uses.-> XorMod
```

**Module Responsibilities:**

| Module | Visibility | Purpose | Primary File Types |
|--------|-----------|---------|-------------------|
| `pdb` | Public | Parse hierarchical database structures with Header→Table→Page→Row layout | `export.pdb`, `exportExt.pdb` |
| `anlz` | Public | Parse track analysis data including beatgrids, cues, waveforms, song structure | `ANLZ*.DAT`, `*.EXT`, `*.2EX` |
| `setting` | Public | Parse device and user configuration with CRC validation | `DEVSETTING.DAT`, `MYSETTING.DAT`, `MYSETTING2.DAT`, `DJMMYSETTING.DAT` |
| `xml` | Public | Parse XML-based playlist exports | `*.xml` |
| `util` | Public | Shared error types and utility functions | N/A |
| `xor` | Internal | XOR stream encryption/decryption for ANLZ files | N/A |

**Sources:** [src/lib.rs:1-35](), High-Level System Architecture Diagrams

## Core Design Patterns

### Declarative Binary Parsing with binrw

The library uses the `binrw` crate as its core parsing strategy. All binary formats (PDB, ANLZ, Setting) define their structures using `binrw` derive macros, which provide both deserialization (`BinRead`) and serialization (`BinWrite`) capabilities.

```mermaid
graph LR
    subgraph "Parsing Strategy"
        BinaryFile["Binary File<br/>(bytes on disk)"]
        BinrwReader["binrw::BinRead<br/>trait"]
        RustStruct["Rust Struct<br/>(strongly typed)"]
        BinrwWriter["binrw::BinWrite<br/>trait"]
        
        BinaryFile -->|"read()"| BinrwReader
        BinrwReader -->|"deserialize"| RustStruct
        RustStruct -->|"serialize"| BinrwWriter
        BinrwWriter -->|"write()"| BinaryFile
    end
    
    subgraph "Implementation Examples"
        PdbHeader["pdb::Header"]
        AnlzStruct["anlz::ANLZ"]
        SettingStruct["setting::Setting"]
        
        BinrwReader -.implemented by.-> PdbHeader
        BinrwReader -.implemented by.-> AnlzStruct
        BinrwReader -.implemented by.-> SettingStruct
    end
    
    subgraph "Dependencies"
        ArrayInit["array-init"]
        Bytemuck["bytemuck"]
        BinrwDerive["binrw_derive"]
        
        BinrwReader -.uses.-> ArrayInit
        BinrwReader -.uses.-> Bytemuck
        BinrwReader -.uses.-> BinrwDerive
    end
```

**Key Characteristics:**
- **Declarative syntax:** Structures define their binary layout using `#[derive(BinRead, BinWrite)]` attributes
- **Bidirectional:** Same structures support both reading and writing
- **Type-safe:** Compile-time guarantees about structure sizes and alignment
- **Attribute-driven:** Advanced parsing logic specified via `#[br(...)]` and `#[bw(...)]` attributes

**Sources:** [Cargo.toml:15](), [Cargo.lock:86-94](), Dependency and Module Hierarchy diagram

### Serde Integration

All parsed structures derive `serde::Serialize` to enable conversion to various output formats (JSON, YAML, etc.). This is used extensively by the CLI tool.

```mermaid
graph LR
    subgraph "Serialization Pipeline"
        ParsedData["Parsed Structure<br/>#derive Serialize"]
        SerdeFramework["serde framework"]
        JsonOutput["JSON Output"]
        DebugOutput["Debug/Display Output"]
        
        ParsedData --> SerdeFramework
        SerdeFramework --> JsonOutput
        ParsedData --> DebugOutput
    end
    
    subgraph "CLI Usage"
        DumpPdb["dump-pdb command"]
        DumpAnlz["dump-anlz command"]
        DumpSetting["dump-setting command"]
        DumpXml["dump-xml command"]
        
        DumpPdb -.serializes via.-> SerdeFramework
        DumpAnlz -.serializes via.-> SerdeFramework
        DumpSetting -.serializes via.-> SerdeFramework
        DumpXml -.serializes via.-> SerdeFramework
    end
```

**Sources:** [Cargo.toml:22](), [Cargo.lock:460-487]()

## Dependency Architecture

The library maintains a clean separation between core parsing logic and optional CLI functionality through feature flags.

```mermaid
graph TB
    subgraph "Core Dependencies"
        Binrw["binrw 0.15<br/>Binary parsing"]
        QuickXml["quick-xml 0.38.3<br/>XML parsing"]
        Serde["serde 1.0<br/>Serialization"]
        Chrono["chrono 0.4<br/>Date/time handling"]
        Crc16["crc16 0.4<br/>Checksums"]
        ModularBitfield["modular-bitfield 0.12<br/>Bit manipulation"]
        ParseDisplay["parse-display 0.10<br/>String parsing"]
        Thiserror["thiserror 2.0<br/>Error types"]
    end
    
    subgraph "Feature-Gated Dependencies"
        Clap["clap 4.5<br/>CLI parsing<br/>(optional)"]
    end
    
    subgraph "Build Dependencies"
        Glob["glob 0.3<br/>Test generation"]
    end
    
    subgraph "Dev Dependencies"
        PrettyHex["pretty-hex 0.4<br/>Debug output"]
        PrettyAssertions["pretty_assertions 1<br/>Test assertions"]
    end
    
    subgraph "rekordcrate Modules"
        PdbModule["pdb module"]
        AnlzModule["anlz module"]
        SettingModule["setting module"]
        XmlModule["xml module"]
        UtilModule["util module"]
        CliMain["CLI binary<br/>src/main.rs"]
    end
    
    PdbModule --> Binrw
    PdbModule --> Serde
    PdbModule --> ModularBitfield
    
    AnlzModule --> Binrw
    AnlzModule --> Serde
    
    SettingModule --> Binrw
    SettingModule --> Serde
    SettingModule --> Crc16
    
    XmlModule --> QuickXml
    XmlModule --> Serde
    
    UtilModule --> Thiserror
    UtilModule --> Chrono
    
    PdbModule --> UtilModule
    AnlzModule --> UtilModule
    SettingModule --> UtilModule
    XmlModule --> UtilModule
    
    CliMain --> Clap
    CliMain --> PdbModule
    CliMain --> AnlzModule
    CliMain --> SettingModule
    CliMain --> XmlModule
```

**Dependency Rationale:**

| Dependency | Purpose | Used By |
|-----------|---------|---------|
| `binrw` | Declarative binary parsing and serialization | `pdb`, `anlz`, `setting` |
| `quick-xml` | XML parsing with serde integration | `xml` |
| `serde` | Serialization framework for all data types | All modules |
| `chrono` | DateTime handling for timestamps in databases | All modules |
| `crc16` | CRC checksum validation for Setting files | `setting` |
| `modular-bitfield` | Compact bitfield representations | `pdb` |
| `parse-display` | Derive-based string parsing/formatting | Various |
| `thiserror` | Ergonomic error type definitions | `util` |
| `clap` (optional) | Command-line argument parsing | CLI only |
| `glob` (build-time) | Test file discovery for test generation | `build.rs` |

**Sources:** [Cargo.toml:14-29](), [Cargo.lock:1-775]()

## Feature Flags and Build Configuration

The library uses Cargo features to control optional functionality, primarily the CLI tool.

```mermaid
graph TB
    subgraph "Cargo Features"
        DefaultFeature["default feature"]
        CliFeature["cli feature"]
        
        DefaultFeature --> CliFeature
    end
    
    subgraph "Build Outcomes"
        LibraryOnly["Library-only build<br/>--no-default-features"]
        LibraryWithCli["Library + CLI build<br/>default"]
        
        CliFeature -.enables.-> LibraryWithCli
    end
    
    subgraph "Binary Targets"
        BinaryTarget["[[bin]]<br/>name = rekordcrate<br/>required-features = cli"]
        
        CliFeature -.required by.-> BinaryTarget
        BinaryTarget --> LibraryWithCli
    end
    
    subgraph "Dependencies Affected"
        ClapDependency["clap<br/>optional = true"]
        
        CliFeature -.activates.-> ClapDependency
    end
```

**Configuration Details:**

The [Cargo.toml:31-37]() file defines:
- **`default` feature:** Enables `cli` by default
- **`cli` feature:** Pulls in `clap` dependency and enables binary compilation
- **Binary target:** Requires `cli` feature to build

**Usage Examples:**
```bash
# Library only (no CLI dependencies)
cargo build --lib --no-default-features

# Library + CLI (default)
cargo build

# CLI binary only
cargo build --bin rekordcrate
```

**Sources:** [Cargo.toml:31-37](), CLI and Library Integration diagram

## Error Handling System

All modules share a unified error handling system defined in the `util` module. The [src/lib.rs:33-34]() file re-exports these types at the crate root for convenience.

```mermaid
graph TB
    subgraph "Error Type Hierarchy"
        RekordcrateError["RekordcrateError<br/>(enum)"]
        
        IoVariant["Io(std::io::Error)"]
        BinrwVariant["Binrw(binrw::Error)"]
        XmlVariant["Xml(quick_xml::Error)"]
        Crc16Variant["Crc16(String)"]
        InvalidDataVariant["InvalidData(String)"]
        
        RekordcrateError --> IoVariant
        RekordcrateError --> BinrwVariant
        RekordcrateError --> XmlVariant
        RekordcrateError --> Crc16Variant
        RekordcrateError --> InvalidDataVariant
    end
    
    subgraph "Type Aliases"
        RekordcrateResult["RekordcrateResult&lt;T&gt;<br/>= Result&lt;T, RekordcrateError&gt;"]
    end
    
    subgraph "Usage in Modules"
        PdbFunctions["pdb::Header::read_pages()"]
        AnlzFunctions["anlz::ANLZ::parse()"]
        SettingFunctions["setting::Setting::from_bytes()"]
        XmlFunctions["xml::Document::from_reader()"]
        
        PdbFunctions -.returns.-> RekordcrateResult
        AnlzFunctions -.returns.-> RekordcrateResult
        SettingFunctions -.returns.-> RekordcrateResult
        XmlFunctions -.returns.-> RekordcrateResult
    end
    
    subgraph "Error Conversion"
        ThiserrorDerive["#derive Error<br/>thiserror crate"]
        StdError["std::error::Error"]
        
        RekordcrateError --> ThiserrorDerive
        ThiserrorDerive --> StdError
    end
```

**Error Handling Patterns:**
- **Unified type:** All public functions return `RekordcrateResult<T>`
- **Automatic conversion:** `thiserror` provides `From` implementations for underlying errors
- **Contextual information:** Each error variant carries relevant context (file paths, offsets, etc.)
- **Display implementation:** All errors have human-readable messages

**Sources:** [src/lib.rs:33-34](), Data Flow and File Processing Pipeline diagram

## Integration Points

### Internal Module Dependencies

```mermaid
graph TB
    subgraph "Module Dependency Graph"
        Util["util module<br/>Error types, common functions"]
        Xor["xor module<br/>XOR stream encryption"]
        
        Pdb["pdb module<br/>Database parsing"]
        Anlz["anlz module<br/>Analysis parsing"]
        Setting["setting module<br/>Config parsing"]
        Xml["xml module<br/>XML parsing"]
    end
    
    Pdb --> Util
    Anlz --> Util
    Anlz --> Xor
    Setting --> Util
    Xml --> Util
    
    subgraph "Visibility"
        PublicApi["Public API:<br/>pdb, anlz, setting,<br/>xml, util"]
        InternalApi["Internal API:<br/>xor"]
        
        Xor -.marked as.-> InternalApi
    end
```

**Key Dependencies:**
- **All modules → `util`:** Shared error types, utility functions
- **`anlz` → `xor`:** Song structure encryption (Rekordbox 6+)
- **`xor` visibility:** Marked `pub(crate)` in [src/lib.rs:31](), making it internal-only

### External Library Usage

The library is designed for two usage patterns:

```mermaid
graph LR
    subgraph "Library Usage Pattern"
        ExternalApp["External Application"]
        CrateImport["use rekordcrate"]
        
        ExternalApp --> CrateImport
        
        PdbApi["rekordcrate::pdb::*"]
        AnlzApi["rekordcrate::anlz::*"]
        SettingApi["rekordcrate::setting::*"]
        XmlApi["rekordcrate::xml::*"]
        ErrorTypes["rekordcrate::Error<br/>rekordcrate::Result"]
        
        CrateImport --> PdbApi
        CrateImport --> AnlzApi
        CrateImport --> SettingApi
        CrateImport --> XmlApi
        CrateImport --> ErrorTypes
    end
    
    subgraph "CLI Usage Pattern"
        CliUser["User"]
        BinaryTool["rekordcrate CLI binary"]
        Commands["dump-pdb<br/>dump-anlz<br/>dump-setting<br/>dump-xml<br/>list-playlists"]
        
        CliUser --> BinaryTool
        BinaryTool --> Commands
        Commands --> PdbApi
        Commands --> AnlzApi
        Commands --> SettingApi
        Commands --> XmlApi
    end
```

**Library API Surface:**
- **Parsing functions:** Each module provides entry points to parse files from `Read` streams
- **Type exports:** All row types, section types, and configuration structures are public
- **Error handling:** Unified `Result` and `Error` types for consistent error propagation
- **Serialization:** All structures implement `Serialize` for flexible output formats

**CLI Interface:**
- **Feature-gated:** Only built when `cli` feature is enabled
- **Command-based:** Five commands for different file types (see [CLI Commands Reference](#8.1))
- **Output formats:** Pretty-printed debug output and JSON serialization

**Sources:** [src/lib.rs:1-35](), [README.md:13-31](), CLI and Library Integration diagram

## Build System

The [build.rs]() script generates parameterized tests at compile time by scanning test data directories and applying templates. This system is documented in detail in [Build System](#10.1).

```mermaid
graph LR
    subgraph "Build-Time Test Generation"
        BuildScript["build.rs"]
        TestData["data/ directory"]
        Templates["tests/*.rs.in"]
        
        BuildScript -->|scans| TestData
        BuildScript -->|reads| Templates
        BuildScript -->|generates| GeneratedTests["OUT_DIR/tests_*.rs"]
    end
    
    subgraph "Test Execution"
        CargoTest["cargo test"]
        GeneratedTests --> CargoTest
        ManualTests["tests/test_*.rs"] --> CargoTest
    end
```

**Sources:** Build and Test Infrastructure diagram, [Cargo.toml:24-25]()

## Summary

The rekordcrate architecture follows these key principles:

1. **Modularity:** Each file format has a dedicated module with clear responsibilities
2. **Declarative parsing:** `binrw` provides type-safe, bidirectional binary parsing
3. **Unified error handling:** Shared error types across all modules
4. **Optional CLI:** Feature-gated binary tool built on top of library functionality
5. **Serialization support:** All structures can be serialized via `serde`
6. **Internal encapsulation:** Encryption utilities kept internal via `pub(crate)`

This design enables rekordcrate to serve as both a standalone CLI tool for inspecting Rekordbox files and a library for building DJ software integrations.

**Sources:** [src/lib.rs:1-35](), [Cargo.toml:1-38](), All architecture diagrams

---

