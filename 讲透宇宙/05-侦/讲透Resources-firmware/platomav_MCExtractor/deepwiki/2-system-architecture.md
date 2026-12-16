<!-- source: DeepWiki mcp.deepwiki.com · repo platomav/MCExtractor · page 2 System Architecture · fetched 2026-11-16 -->

# System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [MCE.db](MCE.db)
- [MCE.py](MCE.py)
- [README.md](README.md)

</details>



## Purpose and Scope

This document describes the overall architecture of the MCExtractor system, detailing the main components, their interactions, and the data flow through the system. It provides a technical overview of how MCExtractor parses, validates, and processes microcode binaries from Intel, AMD, VIA, and Freescale processors. For specific implementation details about microcode processing for each vendor, see [Microcode Processing](#3).

Sources: [MCE.py:3-8]()

## High-Level Architecture Overview

The MCExtractor system consists of several interconnected components that work together to extract, process, and manage microcode binaries. The system is designed to handle different vendor formats, validate microcode integrity, and provide various outputs including extracted binaries, repository structures, and microcode blobs.

### System Components Diagram

```mermaid
flowchart TB
    User([User]) -->|"Input Files & Parameters"| MCEpy["MCE.py (Main Script)"]
    MCEpy <-->|"Query/Store"| MCEDB[("MCE.db\nSQLite Database")]
    
    subgraph "Core Components"
        MCEpy --> MCParser["Microcode Parser"]
        MCEpy --> DBManager["Database Manager"]
        MCEpy --> RepoBuilder["Repository Builder"]
        MCEpy --> BlobHandler["MCB Handler"]
        MCEpy --> UpdateChecker["Update Checker"]
    end
    
    subgraph "Vendor-Specific Parsers"
        MCParser --> IntelParser["Intel Parser\n(Intel_MC_Header class)"]
        MCParser --> AMDParser["AMD Parser\n(AMD_MC_Header class)"]
        MCParser --> VIAParser["VIA Parser\n(VIA_MC_Header class)"]
        MCParser --> FSLParser["Freescale Parser\n(FSL_MC_Header class)"]
    end
    
    subgraph "Output Types"
        MCEpy --> TerminalOutput["Terminal Output"]
        MCEpy --> ExtractedFiles["Extracted Microcode Files"]
        BlobHandler --> MCBFile["Microcode Blob (MCB)"]
        RepoBuilder --> Repositories["Microcode Repositories"]
    end
```

Sources: [MCE.py:9-10](), [MCE.py:41-46](), [MCE.py:142-741]()

## Core Components

### Main Script (MCE.py)

MCE.py serves as the entry point and main processing engine of the system. It handles user inputs, orchestrates the processing flow, and manages the interactions between different components.

Key responsibilities:
- Parsing command-line parameters
- Processing input files
- Coordinating microcode extraction and validation
- Interacting with the database
- Generating appropriate outputs

### Command Line Interface

The system provides a command-line interface that accepts various parameters to control its behavior:

```mermaid
mindmap
    root(("MCE.py Command Parameters"))
        Basic Operations
            -skip["Skip welcome screen"]
            -exit["Skip exit prompt"]
            -info["Show microcode structure"]
            -mass["Scan directory recursively"]
        Database Operations
            -add["Add to database"]
            -dbn["Rename by DB name"]
            -search["Search by CPUID"]
            -last["Show latest status"]
        Repository Operations
            -repo["Build repositories"]
            -blob["Build/extract MCB"]
        System
            -duc["Disable update check"]
            -?["Display help"]
```

The parameters are processed by the `MCE_Param` class, which sets appropriate flags to control program behavior.

Sources: [MCE.py:74-95](), [MCE.py:97-130]()

### Database (MCE.db)

MCE.db is a SQLite database that stores information about microcode binaries from different vendors. It enables the system to:
- Check if extracted microcode is up-to-date
- Identify new microcode releases
- Store metadata about known microcodes

The database schema includes the following tables:

```mermaid
erDiagram
    MCE {
        INTEGER revision
        INTEGER developer
        BLOB minimum
    }
    
    Intel {
        BLOB type
        BLOB cpuid
        BLOB platform
        BLOB version
        TEXT yyyymmdd
        BLOB size
        BLOB checksum
        BLOB adler32
        BLOB sha256
        INTEGER modded
        TEXT notes
    }
    
    AMD {
        BLOB cpuid
        BLOB nbdevid
        BLOB sbdevid
        BLOB nbsbrev
        BLOB version
        TEXT yyyymmdd
        BLOB size
        BLOB checksum
        BLOB adler32
        BLOB sha256
        INTEGER modded
        TEXT notes
    }
    
    VIA {
        BLOB cpuid
        TEXT signature
        BLOB version
        TEXT yyyymmdd
        BLOB size
        BLOB checksum
        BLOB adler32
        BLOB sha256
        INTEGER modded
        TEXT notes
    }
    
    FSL {
        TEXT name
        BLOB model
        BLOB major
        BLOB minor
        BLOB size
        BLOB checksum
        BLOB adler32
        BLOB sha256
        INTEGER modded
        TEXT notes
    }
```

Sources: [MCE.db:1-20]()

## Microcode Processing Flow

The system follows a structured workflow to process microcode files:

```mermaid
flowchart TD
    Start([Start]) --> InputFile["Process Input File"]
    InputFile --> DetectFormat{"Detect Format"}
    
    DetectFormat -->|"BIOS/Container"| ConvertBinary["Convert to Binary"]
    DetectFormat -->|"Already Binary"| ScanPatterns["Scan for MC Patterns"]
    ConvertBinary --> ScanPatterns
    
    ScanPatterns --> MCFound{"Microcode Found?"}
    MCFound -->|"No"| NextFile["Process Next File"]
    MCFound -->|"Yes"| VendorDetect{"Determine Vendor"}
    
    VendorDetect -->|"Intel"| ParseIntel["Parse Intel Header"]
    VendorDetect -->|"AMD"| ParseAMD["Parse AMD Header"]
    VendorDetect -->|"VIA"| ParseVIA["Parse VIA Header"]
    VendorDetect -->|"Freescale"| ParseFSL["Parse Freescale Header"]
    
    ParseIntel --> ValidateIntel["Validate Header & Checksum"]
    ParseAMD --> ValidateAMD["Validate Header & Checksum"]
    ParseVIA --> ValidateVIA["Validate Header & Checksum"]
    ParseFSL --> ValidateFSL["Validate Header & Checksum"]
    
    ValidateIntel --> ExtractInfo["Extract MC Information"]
    ValidateAMD --> ExtractInfo
    ValidateVIA --> ExtractInfo
    ValidateFSL --> ExtractInfo
    
    ExtractInfo --> DBCheck{"Check Against DB"}
    DBCheck -->|"Latest"| MarkLatest["Mark as Latest"]
    DBCheck -->|"Outdated"| MarkOutdated["Mark as Outdated"]
    DBCheck -->|"New MC"| ProcessNew["Process New MC"]
    
    MarkLatest --> Actions
    MarkOutdated --> Actions
    ProcessNew --> Actions
    
    subgraph Actions
        DisplayInfo["Display Info"]
        AddToDB["Add to Database"]
        RenameFile["Rename File"]
        BuildRepo["Add to Repository"]
        BuildBlob["Add to MCB"]
    end
    
    Actions --> NextMC{"More MC?"}
    NextMC -->|"Yes"| VendorDetect
    NextMC -->|"No"| NextFile
    NextFile --> End([End])
```

Sources: [MCE.py:688-712]()

## Vendor-Specific Microcode Structures

The system supports various CPU vendor microcode formats, each with its own structure:

### Intel Microcode Structure

Intel microcode has a defined structure represented by the `Intel_MC_Header` class:

| Field | Description |
|-------|-------------|
| HeaderType | 1 for Microcode, 2 for In-Field Scan |
| UpdateRevision | Version number, signed for PRD/PRE |
| Year, Month, Day | Release date |
| ProcessorSignature | CPUID information |
| Checksum | For OEM validation |
| LoaderRevision | Typically 1 |
| PlatformIDs | Supported platforms |
| DataSize | Size of Extra + Patch |
| TotalSize | Size of Header + Extra + Patch + Extended |
| MetadataSize | For In-Field Scan metadata |
| UpdateRevisionMin | Minimum required version |

Intel microcode may include extended structures with additional processor signatures and platform IDs.

Sources: [MCE.py:142-180](), [MCE.py:181-316](), [MCE.py:328-373]()

### AMD Microcode Structure

AMD microcode structure is represented by the `AMD_MC_Header` class:

| Field | Description |
|-------|-------------|
| Year, Month, Day | Release date |
| UpdateRevision | Version number |
| LoaderID | Loader identifier |
| DataSize | Size of the data section |
| InitializationFlag | Initialization control |
| DataChecksum | For validation |
| NorthBridgeVEN_ID | Northbridge vendor ID |
| NorthBridgeDEV_ID | Northbridge device ID |
| SouthBridgeVEN_ID | Southbridge vendor ID |
| SouthBridgeDEV_ID | Southbridge device ID |
| ProcessorSignature | CPUID information |
| NorthBridgeREV_ID | Northbridge revision |
| SouthBridgeREV_ID | Southbridge revision |
| BiosApiRevision | BIOS API version |
| LoadControl | Loading behavior flags |

Sources: [MCE.py:418-484](), [MCE.py:486-497]()

### VIA Microcode Structure

VIA microcode structure is represented by the `VIA_MC_Header` class:

| Field | Description |
|-------|-------------|
| Signature | "RRAS" |
| UpdateRevision | Version number |
| Year, Month, Day | Release date |
| ProcessorSignature | CPUID information |
| Checksum | For validation |
| LoaderRevision | Typically 1 |
| CNRRevision | CNR revision information |
| DataSize | Size of the data section |
| TotalSize | Total microcode size |
| Name | Microcode name |

Sources: [MCE.py:499-537]()

### Freescale Microcode Structure

Freescale microcode consists of a main header (`FSL_MC_Header`) and entry headers (`FSL_MC_Entry`):

Main header fields:
- TotalSize: Entire file size
- Signature: "QEF"
- HeaderVersion: Typically 1
- Name: Microcode identifier
- IRAM: I-RAM configuration
- CountMC: Number of microcode entries
- Model, Major, Minor: SoC information

Entry header fields include name, trap addresses, code offset, size, and version information.

Sources: [MCE.py:539-611]()

## Microcode Blob (MCB) Format

The Microcode Blob (MCB) format is a custom container designed to store multiple microcode binaries in a single file. It consists of:

```mermaid
flowchart TD
    subgraph "MCB Structure"
        Header["MCB Header\n- Tag ($MCB)\n- Microcode Count\n- MCE DB Revision\n- Header Revision\n- Vendor\n- Checksum"]
        
        LUT["LUT (Look Up Table)\n- Multiple entries with:\n- CPUID\n- Platform\n- Revision\n- Date\n- Offset\n- Size\n- Checksum"]
        
        MC1["Microcode Binary 1"]
        MC2["Microcode Binary 2"]
        MCN["Microcode Binary N"]
    end
    
    Header --> LUT
    LUT --> MC1
    LUT --> MC2
    LUT --> MCN
```

The blob format is implemented through two classes:
- `MCB_Header`: Defines the header structure with identification and metadata
- `MCB_Entry`: Defines the look-up table entries for each microcode

The MCB format enables quick extraction of the latest compatible microcode based on the user's input microcode.

Sources: [MCE.py:631-686]()

## Utility Functions and Helper Systems

The system includes various utility functions and helper systems:

### Checksum Verification

Multiple checksum algorithms are implemented to verify microcode integrity:
- `adler32`: Adler-32 checksum calculation
- `crc32`: CRC-32 checksum calculation
- `checksum32`: Custom 32-bit checksum used by some vendors
- `sha256`: SHA-256 hash calculation

Sources: [MCE.py:740-756]()

### Structure Parsing

The `get_struct` function handles the parsing of binary structures into Python objects, enabling the extraction of header information from binary files.

Sources: [MCE.py:758-773]()

### Update Checker

The system includes functionality to check for updates to both the MCExtractor tool itself and its database:

```mermaid
flowchart TD
    Start([Start]) --> Thread["Create Update Check Thread"]
    Thread --> CheckPy["Check GitHub for MCE.py Updates"]
    CheckPy --> CheckDB["Check GitHub for MCE.db Updates"]
    CheckDB --> Compare["Compare Versions"]
    Compare --> Notify["Notify User if Updates Available"]
    Notify --> End([End])
```

This runs in a separate thread to avoid delaying the main program operation.

Sources: [MCE.py:131-140](), [MCE.py:807-828]()

## System Interactions and Data Flow

The complete system operates through the following interaction model:

```mermaid
sequenceDiagram
    participant User
    participant MCE as "MCE.py (Main Script)"
    participant Parser as "Microcode Parser"
    participant DB as "MCE.db"
    participant Output as "Output Handler"
    
    User->>MCE: Input file & parameters
    MCE->>Parser: Process input file
    
    alt Intel Microcode
        Parser->>Parser: Parse Intel header
    else AMD Microcode
        Parser->>Parser: Parse AMD header
    else VIA Microcode
        Parser->>Parser: Parse VIA header
    else Freescale Microcode
        Parser->>Parser: Parse Freescale header
    end
    
    Parser->>Parser: Validate checksum
    Parser->>MCE: Return microcode info
    
    MCE->>DB: Query microcode status
    DB-->>MCE: Return status (Latest/Outdated/New)
    
    alt Add to database
        MCE->>DB: Store new microcode
    end
    
    alt Build repository
        MCE->>Output: Add to repository
    end
    
    alt Build MCB
        MCE->>Output: Add to Microcode Blob
    end
    
    MCE->>User: Display results
```

This diagram illustrates how user inputs are processed, how microcode is extracted and validated, and how the system interacts with its database and output components.

Sources: [MCE.py:688-712](), [README.md:48-55]()

## Error Handling and Reporting

The system implements a comprehensive error handling mechanism to gracefully manage unexpected situations:

- `show_exception_and_exit`: Handles uncaught exceptions, provides detailed error information
- `mce_exit`: Performs clean exit operations including closing database connections and removing temporary files
- Color-coded output for different message types (informational, warnings, errors)

Sources: [MCE.py:725-735](), [MCE.py:688-712]()

---

