<!-- source: DeepWiki mcp.deepwiki.com · repo dscharrer/innoextract · page 4 Core Processing Engine · fetched 2026-11-16 -->

# Core Processing Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/loader/exereader.cpp](src/loader/exereader.cpp)
- [src/loader/exereader.hpp](src/loader/exereader.hpp)
- [src/loader/offsets.cpp](src/loader/offsets.cpp)
- [src/loader/offsets.hpp](src/loader/offsets.hpp)
- [src/setup/header.cpp](src/setup/header.cpp)
- [src/setup/header.hpp](src/setup/header.hpp)
- [src/setup/version.cpp](src/setup/version.cpp)

</details>



The Core Processing Engine is the central component responsible for parsing Inno Setup installer files and extracting their structured data. This engine handles version detection, header parsing, bootstrap data extraction, and the construction of data structures that represent the installer's contents. It serves as the bridge between raw installer files and the structured data needed by the stream processing pipeline.

For information about the command-line interface that drives this engine, see [Command Line Interface](#2). For details about the stream processing that handles the actual file extraction, see [Stream Processing Pipeline](#5).

## Architecture Overview

The Core Processing Engine consists of three main subsystems that work together to parse Inno Setup files:

```mermaid
graph TB
    subgraph "Core Processing Engine"
        VER["Version Detection System<br/>setup::version"]
        HDR["Header Parsing System<br/>setup::header"] 
        LDR["File Loading System<br/>loader::offsets"]
    end

    subgraph "Input Sources"
        EXE["Installer Executable<br/>.exe files"]
        BIN["External Setup Data<br/>setup-0.bin files"]
    end

    subgraph "Output Data Structures"
        INFO["Setup Information<br/>setup::info"]
        ENTRIES["Setup Entries<br/>Files, Registry, etc."]
    end

    EXE --> LDR
    BIN --> LDR
    LDR --> VER
    VER --> HDR
    HDR --> INFO
    INFO --> ENTRIES

    LDR -.-> EXE_READER["exe_reader<br/>PE/NE/LE parser"]
    VER -.-> VERSION_DB["Version Database<br/>Known version strings"]
    HDR -.-> STORED_ENUM["Stored Enum System<br/>Binary format parsing"]
```

**Core Processing Engine Architecture**

The engine processes files in a sequential pipeline where each component depends on the output of the previous one. The `loader::offsets` system first extracts bootstrap information from installer executables, then `setup::version` identifies the specific Inno Setup version, and finally `setup::header` parses the version-specific header format.

Sources: [src/setup/version.cpp:39-431](), [src/setup/header.cpp:32-771](), [src/loader/offsets.cpp:39-239]()

## Version Detection System

The version detection system identifies the specific Inno Setup version used to create an installer. This is critical because different versions use different file formats and data structures.

```mermaid
graph LR
    subgraph "Version Detection Process"
        INPUT["Raw Version Data<br/>64-byte string"]
        LEGACY["Legacy Version Check<br/>stored_legacy_version"]
        KNOWN["Known Version Lookup<br/>known_version array"]
        PARSE["Version String Parsing<br/>Regex-like extraction"]
        OUTPUT["setup::version<br/>Parsed version + flags"]
    end

    INPUT --> LEGACY
    LEGACY -->|"Not legacy"| KNOWN
    KNOWN -->|"Not found"| PARSE
    LEGACY -->|"Found"| OUTPUT
    KNOWN -->|"Found"| OUTPUT  
    PARSE --> OUTPUT

    subgraph "Version Database"
        V_LEGACY["Legacy Versions<br/>1.2.10 (16/32-bit)"]
        V_KNOWN["Known Versions<br/>1.3.3 to 6.4.0.1"]
        V_VARIANTS["Version Variants<br/>Unicode, ISX, BlackBox"]
    end

    LEGACY -.-> V_LEGACY
    KNOWN -.-> V_KNOWN
    OUTPUT -.-> V_VARIANTS
```

**Version Detection Pipeline**

The system maintains a comprehensive database of known Inno Setup versions, including legacy formats and third-party variants. The `version::load()` function first checks for legacy 12-byte version strings, then searches the known versions array, and finally attempts to parse unknown version strings.

Sources: [src/setup/version.cpp:56-189](), [src/setup/version.cpp:215-360]()

## Header Parsing System

The header parsing system reads version-specific binary data and constructs the main `setup::header` structure that contains all installer metadata.

```mermaid
graph TB
    subgraph "Header Parsing Components"
        LOAD["header::load()<br/>Main parsing function"]
        FLAGS["header::load_flags()<br/>Option flags parsing"]
        DECODE["header::decode()<br/>Character encoding"]
    end

    subgraph "Version-Specific Parsing"
        STRINGS["String Fields<br/>app_name, app_version, etc."]
        COUNTS["Entry Counts<br/>file_count, registry_entry_count"]
        COLORS["UI Colors<br/>back_color, image_back_color"]
        WINVER["Windows Version Range<br/>winver.load()"]
        PASSWORD["Password Hash<br/>MD5/SHA1/SHA256/PBKDF2"]
    end

    subgraph "Binary Format Helpers"
        STORED_ENUM["stored_enum<br/>Enum value mapping"]
        STORED_FLAGS["stored_flags<br/>Bitfield parsing"]
        UTIL_LOAD["util::load<br/>Binary data reading"]
    end

    LOAD --> STRINGS
    LOAD --> COUNTS
    LOAD --> COLORS
    LOAD --> WINVER
    LOAD --> PASSWORD
    LOAD --> FLAGS

    FLAGS -.-> STORED_FLAGS
    STRINGS -.-> UTIL_LOAD
    COUNTS -.-> UTIL_LOAD
    COLORS -.-> STORED_ENUM
```

**Header Parsing System Architecture**

The header parsing system uses a version-aware approach where different code paths are taken based on the detected Inno Setup version. The `header::load()` function contains extensive version checking logic to handle format changes across different releases.

Sources: [src/setup/header.cpp:146-567](), [src/setup/header.cpp:569-734]()

## File Loading and Offset Management

The file loading system locates and extracts bootstrap data from Inno Setup executables, handling both embedded and external data storage methods.

```mermaid
graph TB
    subgraph "Bootstrap Data Discovery"
        MAGIC["Magic Number Search<br/>SetupLoaderHeaderMagic"]
        RESOURCE["PE Resource Search<br/>ResourceNameInstaller"]
        EXTERNAL["External File Mode<br/>setup-0.bin"]
    end

    subgraph "Executable Parsing"
        EXE_READER["exe_reader<br/>PE/NE/LE parser"]
        PE_READER["pe_reader<br/>Win32 binaries"]
        NE_READER["ne_reader<br/>OS/2 binaries"]
        LE_READER["le_reader<br/>VXD binaries"]
    end

    subgraph "Offset Structure"
        OFFSETS["loader::offsets<br/>Bootstrap data"]
        EXE_OFFSET["exe_offset<br/>Compressed installer"]
        HEADER_OFFSET["header_offset<br/>Setup headers"]
        DATA_OFFSET["data_offset<br/>File data"]
    end

    MAGIC --> OFFSETS
    RESOURCE --> OFFSETS
    EXTERNAL --> OFFSETS

    EXE_READER --> PE_READER
    EXE_READER --> NE_READER
    EXE_READER --> LE_READER

    RESOURCE -.-> PE_READER
    OFFSETS --> EXE_OFFSET
    OFFSETS --> HEADER_OFFSET
    OFFSETS --> DATA_OFFSET
```

**File Loading and Bootstrap Data Extraction**

The loading system tries multiple methods to find bootstrap data: first looking for a magic number at a fixed offset, then searching PE resources, and finally falling back to external file mode. The `exe_reader` component provides a unified interface for parsing different executable formats.

Sources: [src/loader/offsets.cpp:69-237](), [src/loader/exereader.cpp:481-525]()

## Data Flow Through the Engine

The complete data flow through the Core Processing Engine follows a well-defined sequence:

```mermaid
sequenceDiagram
    participant CLI as "CLI Application"
    participant LOAD as "loader::offsets"
    participant VER as "setup::version"
    participant HDR as "setup::header"
    participant INFO as "setup::info"

    CLI->>LOAD: load(input_stream)
    LOAD->>LOAD: load_from_exe_file()
    LOAD->>LOAD: load_from_exe_resource()
    LOAD-->>CLI: Bootstrap offsets

    CLI->>VER: load(header_stream)
    VER->>VER: Check legacy versions
    VER->>VER: Check known versions
    VER->>VER: Parse version string
    VER-->>CLI: Parsed version + flags

    CLI->>HDR: load(header_stream, version)
    HDR->>HDR: Load version-specific fields
    HDR->>HDR: load_flags(version)
    HDR->>HDR: decode(codepage)
    HDR-->>CLI: Complete header structure

    CLI->>INFO: load(header_stream, version)
    INFO->>INFO: Load all entry types
    INFO-->>CLI: Complete setup information
```

**Core Processing Engine Data Flow**

The engine processes data in a strict sequence where each component builds upon the previous one's output. The `loader::offsets` system provides the foundational bootstrap data, `setup::version` identifies the format version, and `setup::header` parses the complete installer metadata.

Sources: [src/loader/offsets.cpp:205-237](), [src/setup/version.cpp:215-360](), [src/setup/header.cpp:146-567]()

## Key Data Structures

The Core Processing Engine produces several key data structures that represent the parsed installer:

| Structure | Purpose | Key Fields |
|-----------|---------|------------|
| `setup::version` | Version identification | `value`, `variant`, `known` |
| `setup::header` | Main installer metadata | `app_name`, `options`, `compression` |
| `loader::offsets` | Bootstrap information | `header_offset`, `data_offset`, `exe_offset` |
| `setup::header::flags` | Installer options | `Password`, `EncryptionUsed`, `CreateAppDir` |

The `setup::header` structure contains over 50 fields representing every aspect of the installer configuration, from application metadata to UI colors to compression settings. The `flags` bitfield contains boolean options that control installer behavior.

Sources: [src/setup/version.hpp:39-431](), [src/setup/header.hpp:47-290](), [src/loader/offsets.hpp:51-133]()

---

