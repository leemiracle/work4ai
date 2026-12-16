# Page: MCExtractor Overview

# MCExtractor Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Changelog.txt](Changelog.txt)
- [MCE.py](MCE.py)
- [README.md](README.md)

</details>



## Introduction

MCExtractor is a comprehensive tool designed to extract, analyze, and manage microcode binaries for Intel, AMD, VIA, and Freescale processors. It serves as both an end-user utility for extracting microcode information and a research tool for analyzing microcode structures. This document provides an overview of MCExtractor's architecture, components, and workflows.

For detailed information about specific aspects of the system, refer to:
- System Architecture [System Architecture](#2)
- Database Structure [Database Structure](#2.1)
- Microcode Blob Format [Microcode Blob Format](#2.2)
- Command Line Interface [Command Line Interface](#4)

Sources: [MCE.py:4-8](), [README.md:12-14]()

## System Architecture

MCExtractor consists of several interconnected components that work together to process, analyze, and manage microcode binaries.

```mermaid
flowchart TD
    User(["User"]) -->|"Input Files"| MCEpy["MCE.py (Main Script)"]
    User -->|"Command-line Parameters"| MCEpy
    MCEpy <-->|"Store/Query"| MCEDB[("MCE.db Database")]
    MCEpy -->|"Write Changes"| Changelog["Changelog.txt"]
    
    subgraph "Core Functions"
        MCParser["Microcode Parser Module"]
        DBManager["Database Manager"]
        RepoBuilder["Repository Builder"]
        BlobHandler["Microcode Blob Handler"]
        UpdateChecker["Update Checker"]
    end
    
    MCEpy --> MCParser
    MCEpy --> DBManager
    MCEpy --> RepoBuilder
    MCEpy --> BlobHandler
    MCEpy --> UpdateChecker
    
    DBManager <--> MCEDB
    
    subgraph "Vendor-Specific Parsers"
        IntelParser["Intel Parser"]
        AMDParser["AMD Parser"]
        VIAParser["VIA Parser"]
        FSLParser["Freescale Parser"]
    end
    
    MCParser --> IntelParser
    MCParser --> AMDParser
    MCParser --> VIAParser
    MCParser --> FSLParser
    
    subgraph "Output Types"
        TerminalOutput["Terminal Output"]
        ExtractedFiles["Extracted Microcode Files"]
        MCBFile["Microcode Blob (MCB)"]
        Repositories["Microcode Repositories"]
    end
    
    MCEpy --> TerminalOutput
    MCEpy --> ExtractedFiles
    BlobHandler --> MCBFile
    RepoBuilder --> Repositories
```

Sources: [MCE.py:9-66](), [README.md:14-39]()

## Core Components

### MCE.py (Main Script)

The main entry point for the application that handles input processing, parameter parsing, and coordinating the various modules. It initializes the environment, connects to the database, and manages the workflow.

Key components within the script:

- Parameter Handling: The `MCE_Param` class parses command-line arguments to customize behavior.
- Database Connection: Establishes connection to the SQLite database (MCE.db).
- Update Checking: Uses a background thread (`Thread_With_Result`) to check for updates.
- File Processing: Functions to handle various file formats and extract microcodes.

Sources: [MCE.py:1-20](), [MCE.py:97-129]()

### MCE.db (Database)

A SQLite database that stores information about known microcodes. The database has tables for:

- MCE: Contains metadata about the database itself (revision, developer status, etc.)
- Intel: Stores information about Intel microcodes
- AMD: Stores information about AMD microcodes
- VIA: Stores information about VIA microcodes
- FSL: Stores information about Freescale microcodes

The database enables the tool to check if microcodes are up-to-date and identify new releases.

Sources: [MCE.py:1054-1066]()

## Microcode Processing Workflow

MCExtractor follows a structured workflow to process input files and extract microcode information:

```mermaid
flowchart TB
    Start(["Start"]) --> InputFile["Process Input File"]
    InputFile --> DetectFormat{"Detect Format"}
    
    DetectFormat -->|"BIOS/Container"| ConvertBinary["Convert to Binary"]
    DetectFormat -->|"Already Binary"| ScanPatterns["Scan for MC Patterns"]
    ConvertBinary --> ScanPatterns
    
    ScanPatterns --> MCFound{"MC Found?"}
    MCFound -->|"No"| NextFile["Process Next File"]
    MCFound -->|"Yes"| VendorDetect{"Vendor?"}
    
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
    
    ExtractInfo --> DBCheck{"Check DB"}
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
    NextFile --> End(["End"])
```

Sources: [MCE.py:756-915](), [README.md:48-84]()

### Vendor-Specific Header Structures

MCExtractor uses dedicated C-structure-like classes to parse microcode headers for each vendor:

1. **Intel Header Structures**:
   - `Intel_MC_Header`: Base header for Intel microcodes
   - `IntelMicrocodeHeaderExtraBase`: Extended header base structure
   - `IntelMicrocodeHeaderExtraR1`/`R2`: Extended header variants
   - `Intel_MC_Header_Extended`: Additional extended header
   - `Intel_MC_Header_Extended_Field`: Fields for extended headers
   - `IntelMetadataHeader`/`IntelMetadataEntry`: For metadata structures

2. **AMD Header Structure**:
   - `AMD_MC_Header`: Base header for AMD microcodes
   - `AMDMicrocodeHeaderLoadControl`: Load control flags

3. **VIA Header Structure**:
   - `VIA_MC_Header`: Base header for VIA microcodes

4. **Freescale Header Structures**:
   - `FSL_MC_Header`: Main header for Freescale microcodes
   - `FSL_MC_Entry`: Entry structure for Freescale microcodes

Sources: [MCE.py:142-403](), [MCE.py:418-611]()

## Microcode Blob (MCB) Format

The Microcode Blob (MCB) is a custom format created by MCExtractor to combine multiple microcode binaries into a single file. This format allows for quick extraction of the latest compatible microcode based on user input.

```mermaid
flowchart TB
    subgraph "Microcode Blob (MCB) Structure"
        MCBHeader["MCB Header
        - Tag/Identifier ($MCB)
        - Microcode Count
        - Header Revision
        - Vendor (Intel/AMD)
        - Checksum"]
        
        LUT["Entry Look Up Table (LUT)
        - CPUID entries
        - Platform IDs
        - Revision numbers
        - Dates
        - Offsets
        - Sizes
        - Checksums"]
        
        Microcode1["Microcode Binary 1"]
        Microcode2["Microcode Binary 2"]
        Microcode3["Microcode Binary 3"]
        MicrocodeN["Microcode Binary N..."]
    end
    
    MCBHeader --> LUT
    LUT --> Microcode1
    LUT --> Microcode2
    LUT --> Microcode3
    LUT --> MicrocodeN
```

The MCB format is defined by two main classes:
- `MCB_Header`: Defines the header structure with tag, count, revision, vendor, and checksum.
- `MCB_Entry`: Defines the entry structure in the lookup table with CPUID, platform, revision, date, offset, size, and checksum.

Sources: [MCE.py:631-686](), [README.md:73-81]()

## Command Line Interface

MCExtractor provides a command-line interface with various parameters to customize its behavior:

```mermaid
flowchart LR
    MCEpy["MCE.py"]
    
    subgraph "Basic Parameters"
        Help["-? (Help & Usage)"]
        Skip["-skip (Skip welcome screen)"]
        Exit["-exit (Skip exit prompt)"]
        DUC["-duc (Disable update check)"]
    end
    
    subgraph "Input Processing"
        Mass["-mass (Scan directory)"]
        Info["-info (Show MC structure)"]
    end
    
    subgraph "Database Operations"
        Add["-add (Add MC to database)"]
        DBN["-dbn (Rename by DB name)"]
        Search["-search (Search by CPUID)"]
        Last["-last (Show latest status)"]
    end
    
    subgraph "Output Operations"
        Repo["-repo (Build repositories)"]
        Blob["-blob (Build/extract MCB)"]
    end
    
    MCEpy --> Help
    MCEpy --> Skip
    MCEpy --> Exit
    MCEpy --> DUC
    MCEpy --> Mass
    MCEpy --> Info
    MCEpy --> Add
    MCEpy --> DBN
    MCEpy --> Search
    MCEpy --> Last
    MCEpy --> Repo
    MCEpy --> Blob
```

The parameters are parsed by the `MCE_Param` class, which sets appropriate flags to control program flow.

Sources: [MCE.py:74-127](), [README.md:56-71]()

## Database Structure

The MCE.db database is a SQLite database with tables for storing information about microcodes from different vendors:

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

The database enables several key functions:
- Checking if extracted microcodes are the latest versions
- Identifying new microcode releases
- Providing information for repository building
- Supporting search functionality

Sources: [MCE.py:1054-1066](), [README.md:40-42]()

## Utility Functions

MCExtractor includes numerous utility functions for processing microcodes:

- **Checksum Calculation**: Functions like `sha256()`, `adler32()`, `crc32()`, and `checksum32()` for integrity verification.
- **Structure Parsing**: `get_struct()` for parsing binary data into structures.
- **Platform Identification**: `intel_plat()` for interpreting Intel platform flags.
- **Database Operations**: Functions for checking, adding, and querying microcodes in the database.
- **File Operations**: Functions for saving, renaming, and handling microcode files.
- **Date Handling**: `date_check()` for validating microcode dates.
- **Update Checking**: `mce_upd_check()` for checking tool and database updates.

Sources: [MCE.py:737-846](), [MCE.py:857-906]()

## Error Handling and Flow Control

MCExtractor implements comprehensive error handling and flow control:
- Exception handling with detailed error messages
- Color-coded output for warnings and errors
- Parameter validation
- Database integrity checks
- Structured exit routines

During operation, MCExtractor may display:
- **Notes** (yellow/green): Providing additional information
- **Warnings** (purple): Indicating potential issues
- **Errors** (red): Signaling critical problems

Sources: [MCE.py:688-736](), [README.md:83-84]()

## Summary

MCExtractor is a versatile tool for extracting, analyzing, and managing processor microcode binaries. Its modular architecture, comprehensive database, and powerful features make it suitable for both end-users and researchers. The system handles microcodes from all major vendors (Intel, AMD, VIA, and Freescale) and provides extensive functionality for microcode extraction, validation, categorization, and repository management.

Sources: [README.md:14-42]()

---

# Page: System Architecture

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

# Page: Database Structure

# Database Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [MCE.db](MCE.db)
- [MCE.py](MCE.py)

</details>



## Introduction and Purpose

This document details the structure and organization of the SQLite database (MCE.db) used by the MCExtractor tool. The database serves as a centralized repository for storing, indexing, and retrieving microcode information from various CPU vendors, including Intel, AMD, VIA, and Freescale. For information about how microcode repositories are built from this database, see [Repository Management](#5).

The MCE.db database is a critical component of the MCExtractor system, enabling the tool to:
- Store metadata about known microcode binaries
- Check for duplicate or updated microcodes
- Compare versions between extracted and stored microcodes
- Support search functionality based on CPU identifiers
- Facilitate automated naming and organization of microcode files

Sources: [MCE.db:1-6]()

## Database Schema

The database is organized into five main tables, each serving a specific purpose. One table (`MCE`) stores system metadata, while the other four tables store vendor-specific microcode information.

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

Sources: [MCE.db:4-6]()

## Table Descriptions

### 1. MCE Table

The MCE table contains system-wide metadata about the MCExtractor database itself:

| Field | Type | Description |
|-------|------|-------------|
| revision | INTEGER | Database schema revision number |
| developer | INTEGER | Reserved for developer identification (default: 1) |
| minimum | BLOB | Minimum supported MCE version |

This table typically contains only one row and is used to manage database versioning and compatibility checks.

Sources: [MCE.db:4]()

### 2. Intel Table

The Intel table stores microcode information specific to Intel processors:

| Field | Type | Description |
|-------|------|-------------|
| type | BLOB | Microcode type (1 for standard, 2 for In-Field Scan) |
| cpuid | BLOB | CPU identification signature |
| platform | BLOB | Platform compatibility mask |
| version | BLOB | Microcode update version |
| yyyymmdd | TEXT | Release date in YYYY-MM-DD format |
| size | BLOB | Size of the microcode in bytes |
| checksum | BLOB | Original checksum from header |
| adler32 | BLOB | Adler32 checksum of the data |
| sha256 | BLOB | SHA-256 hash of the entire microcode |
| modded | INTEGER | Flag indicating if the microcode has been modified (0: original, 1: modified) |
| notes | TEXT | Additional information or comments |

Intel microcode entries are uniquely identified by the combination of CPUID and platform compatibility mask.

Sources: [MCE.db:5]()

### 3. AMD Table

The AMD table stores microcode information specific to AMD processors:

| Field | Type | Description |
|-------|------|-------------|
| cpuid | BLOB | CPU identification signature |
| nbdevid | BLOB | Northbridge device ID |
| sbdevid | BLOB | Southbridge device ID |
| nbsbrev | BLOB | Northbridge/Southbridge revision ID |
| version | BLOB | Microcode update version |
| yyyymmdd | TEXT | Release date in YYYY-MM-DD format |
| size | BLOB | Size of the microcode in bytes |
| checksum | BLOB | Original checksum from header |
| adler32 | BLOB | Adler32 checksum of the data |
| sha256 | BLOB | SHA-256 hash of the entire microcode |
| modded | INTEGER | Flag indicating if the microcode has been modified (0: original, 1: modified) |
| notes | TEXT | Additional information or comments |

AMD microcode entries are uniquely identified by the combination of CPUID, northbridge ID, southbridge ID, and their respective revision IDs.

Sources: [MCE.db:5]()

### 4. VIA Table

The VIA table stores microcode information specific to VIA processors:

| Field | Type | Description |
|-------|------|-------------|
| cpuid | BLOB | CPU identification signature |
| signature | TEXT | Processor signature string |
| version | BLOB | Microcode update version |
| yyyymmdd | TEXT | Release date in YYYY-MM-DD format |
| size | BLOB | Size of the microcode in bytes |
| checksum | BLOB | Original checksum from header |
| adler32 | BLOB | Adler32 checksum of the data |
| sha256 | BLOB | SHA-256 hash of the entire microcode |
| modded | INTEGER | Flag indicating if the microcode has been modified (0: original, 1: modified) |
| notes | TEXT | Additional information or comments |

VIA microcode entries are uniquely identified by the combination of CPUID and processor signature.

Sources: [MCE.db:5]()

### 5. FSL Table

The FSL table stores microcode information specific to Freescale processors:

| Field | Type | Description |
|-------|------|-------------|
| name | TEXT | Processor name or identifier |
| model | BLOB | Model number or identifier |
| major | BLOB | Major version number |
| minor | BLOB | Minor version number |
| size | BLOB | Size of the microcode in bytes |
| checksum | BLOB | Original checksum from header |
| adler32 | BLOB | Adler32 checksum of the data |
| sha256 | BLOB | SHA-256 hash of the entire microcode |
| modded | INTEGER | Flag indicating if the microcode has been modified (0: original, 1: modified) |
| notes | TEXT | Additional information or comments |

Freescale microcode entries are uniquely identified by the processor name and model.

Sources: [MCE.db:6]()

## Database Integration in MCExtractor Workflow

The MCE.db database is central to the MCExtractor workflow, providing a persistent store of microcode information that enables version comparison, duplicate detection, and repository building.

```mermaid
flowchart TB
    User([User]) -->|"Input File(s)"| MCE["MCE.py"]
    MCE -->|"1. Extract"| Parser["Microcode Parser"]
    Parser -->|"2. Parse Header"| MCE
    MCE -->|"3. Query"| Database[(MCE.db)]
    Database -->|"4. Results"| MCE
    
    subgraph "Database Operations"
        CheckExists{Exists in DB?}
        CompareVersion{Newer Version?}
        AddNew["Add New Entry"]
        UpdateEntry["Update Entry"]
        MarkStatus["Mark Status"]
    end
    
    MCE -->|"5. Process"| CheckExists
    CheckExists -->|"No"| AddNew
    CheckExists -->|"Yes"| CompareVersion
    CompareVersion -->|"Yes"| UpdateEntry
    CompareVersion -->|"No"| MarkStatus
    
    AddNew & UpdateEntry & MarkStatus --> Output
    
    subgraph "Output Options"
        Output["Process Result"]
        Output -->|"-dbn"| RenameFile["Rename by DB Name"]
        Output -->|"-repo"| BuildRepo["Add to Repository"]
        Output -->|"-add"| None["Display Only"]
        Output -->|"-blob"| BuildBlob["Add to MCB"]
    end
    
    RenameFile & BuildRepo & None & BuildBlob --> User
```

Sources: [MCE.py:40-42](), [MCE.py:122-127]()

## Database Operations

The following are the key database operations performed by MCExtractor:

### 1. Database Initialization

MCExtractor performs a connection to the database and ensures it exists with the proper schema when the tool starts.

### 2. Search Operation

When using the `-search` parameter, MCExtractor queries the database to find microcode entries matching specific CPUID patterns.

### 3. Add Operation

When using the `-add` parameter, MCExtractor compares the extracted microcode information against existing database entries and adds new entries as needed.

### 4. Version Checking

For each processed microcode, MCExtractor checks if it already exists in the database and compares versions to determine if the microcode is the latest, outdated, or new.

### 5. Status Tracking

The database helps track which microcodes are the latest for each CPU/platform combination, facilitating the `-last` parameter functionality.

```mermaid
sequenceDiagram
    participant User
    participant MCE as "MCE.py"
    participant Parser as "Microcode Parser"
    participant DB as "MCE.db"
    
    User->>MCE: Run with input file
    MCE->>Parser: Extract microcode
    Parser-->>MCE: Return parsed headers
    
    MCE->>DB: Query for matching entry
    
    alt New Microcode
        DB-->>MCE: No matching entry found
        MCE->>DB: Insert new record
        MCE->>User: Report as "New Microcode"
    else Existing Microcode
        DB-->>MCE: Return matching entry
        MCE->>MCE: Compare versions
        
        alt Newer Version
            MCE->>DB: Update record
            MCE->>User: Report as "Updated Microcode"
        else Same or Older Version
            MCE->>User: Report as "Existing/Outdated Microcode"
        end
    end
    
    opt -dbn Parameter
        MCE->>User: Rename file based on DB name
    end
    
    opt -repo Parameter
        MCE->>User: Add to repository structure
    end
```

Sources: [MCE.py:98-130]()

## Data Types and Storage Format

MCExtractor uses a combination of data types to store microcode information efficiently:

1. **INTEGER**: Used for simple numeric values like flags and revision numbers
2. **TEXT**: Used for human-readable string data like dates and notes
3. **BLOB**: Used for binary data and hexadecimal values like checksums and CPU identifiers

Most binary values are stored in hexadecimal format as BLOB fields to preserve their exact binary representation while allowing for efficient storage and querying.

## Database Maintenance

The MCE.db database is designed to be maintained and updated over time:

1. **Version Tracking**: The MCE table's revision field tracks the database schema version
2. **Update Checking**: MCExtractor can check for database updates when `-duc` is not specified
3. **Data Integrity**: Checksums and SHA-256 hashes ensure data integrity and authenticity
4. **Future Expansion**: The schema allows for future field additions while maintaining backward compatibility

Sources: [MCE.py:127]()

## Conclusion

The MCE.db database provides a robust and structured storage solution for microcode metadata in the MCExtractor system. Its design enables efficient searching, version comparison, and tracking of CPU microcodes across multiple vendors, making it an essential component for the tool's functionality.

The database schema is optimized for the specific needs of microcode management, with vendor-specific tables that capture the unique identifying characteristics of each processor family's microcode format.

---

# Page: Microcode Blob Format

# Microcode Blob Format

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Changelog.txt](Changelog.txt)
- [MCE.py](MCE.py)
- [README.md](README.md)

</details>



## Purpose and Scope

The Microcode Blob (MCB) format is a custom file structure developed for MCExtractor that combines multiple Intel or AMD microcode binaries into a single file. The primary purpose is to provide a compact way to store microcodes and facilitate quick extraction of the latest compatible microcode binary based on user system requirements. This format is distinct from vendor-specific microcode containers and formats covered in other sections of the documentation.

For information about specific microcode processing for different vendors, see [Intel Microcode Processing](#3.1), [AMD Microcode Processing](#3.2), and [VIA and Freescale Microcode Processing](#3.3).

## Overview

The MCB format serves several key functions:

1. Combining multiple microcode binaries from a single vendor (Intel or AMD) into one file
2. Providing quick lookup capabilities through a structured entry table
3. Enabling automatic extraction of the latest compatible microcode
4. Supporting validation through checksums to ensure data integrity
5. Storing essential metadata such as CPU identification, platform information, and version data

The format allows MCExtractor to quickly determine if a user's microcode is outdated and extract the latest compatible version when needed.

Sources: [README.md:73-79]()

## MCB Format Structure

The Microcode Blob consists of three main components arranged sequentially in the file:

1. **MCB Header**: Contains metadata about the entire blob
2. **Entry Look Up Table (LUT)**: Array of entries with information about each microcode
3. **Microcode Binaries**: The actual microcode binary data

```mermaid
graph TD
    subgraph "Microcode Blob Structure"
        MCBHeader["MCB Header
        - Tag Identifier
        - Microcode Count
        - Header Revision
        - Vendor
        - Checksum"]
        
        LUT["Entry Look Up Table
        - CPUID entries
        - Platform IDs
        - Revision numbers
        - Dates
        - Offsets
        - Sizes
        - Checksums"]
        
        Microcode1["Microcode Binary 1"]
        Microcode2["Microcode Binary 2"]
        Microcode3["Microcode Binary 3"]
        MicrocodeN["Microcode Binary N..."]
    end
    
    MCBHeader --> LUT
    LUT --> Microcode1
    LUT --> Microcode2
    LUT --> Microcode3
    LUT --> MicrocodeN
```

Sources: [MCE.py:631-687]()

## MCB Header Structure

The MCB Header is 16 bytes (0x10) in size and begins at offset 0x00 of the file. It contains the following fields:

```mermaid
classDiagram
    class MCB_Header {
        char[4] Tag
        uint16_t MCCount
        uint16_t MCEDBRev
        uint8_t HeaderRev
        uint8_t MCVendor
        char[2] Reserved
        uint32_t Checksum
    }
```

| Field | Size | Description |
|-------|------|-------------|
| Tag | 4 bytes | Identifier string "$MCB" |
| MCCount | 2 bytes | Number of microcode entries in the blob |
| MCEDBRev | 2 bytes | MCE Database revision number |
| HeaderRev | 1 byte | MCB Header revision (current is 2) |
| MCVendor | 1 byte | Microcode vendor (0 = Intel, 1 = AMD) |
| Reserved | 2 bytes | Reserved field (set to "$$") |
| Checksum | 4 bytes | CRC-32 checksum of the entire blob |

The header defines the overall characteristics of the blob, including which vendor's microcodes are stored (Intel or AMD) and how many entries are included.

Sources: [MCE.py:631-642]()

## MCB Entry Structure

Each entry in the Look Up Table (LUT) is 32 bytes (0x20) in size and contains information about a single microcode. The first entry begins immediately after the header at offset 0x10, with subsequent entries following sequentially.

```mermaid
classDiagram
    class MCB_Entry {
        uint32_t CPUID
        uint32_t Platform
        uint32_t Revision
        uint16_t Year
        uint8_t Month
        uint8_t Day
        uint32_t Offset
        uint32_t Size
        uint32_t Checksum
        uint32_t Reserved
    }
```

| Field | Size | Description |
|-------|------|-------------|
| CPUID | 4 bytes | Processor identification |
| Platform | 4 bytes | Platform ID (used for Intel microcodes only) |
| Revision | 4 bytes | Microcode revision number |
| Year | 2 bytes | Year of microcode release |
| Month | 1 byte | Month of microcode release |
| Day | 1 byte | Day of microcode release |
| Offset | 4 bytes | Offset to the microcode binary data in the blob |
| Size | 4 bytes | Size of the microcode binary |
| Checksum | 4 bytes | Checksum of the microcode |
| Reserved | 4 bytes | Reserved field (set to 0) |

The Look Up Table provides a quick way to find specific microcodes by their CPUID and platform ID without having to parse each microcode binary individually.

Sources: [MCE.py:658-672]()

## Microcode Binary Data

Following the header and entry table are the actual microcode binaries. Each binary is stored at the offset specified in its corresponding LUT entry and has the size specified in that entry. The microcodes maintain their original binary format as they would be used for CPU updates.

## Memory Layout Example

Here's an example of how a Microcode Blob containing three microcodes might be structured in memory:

```mermaid
graph TD
    subgraph "MCB File Layout"
        Header["0x00-0x0F: MCB Header"]
        Entry1["0x10-0x2F: Entry 1 (CPUID=0x906EA)"]
        Entry2["0x30-0x4F: Entry 2 (CPUID=0x906EB)"]
        Entry3["0x50-0x6F: Entry 3 (CPUID=0x906EC)"]
        MC1["0x70-0x126F: Microcode Binary 1 (4.5KB)"]
        MC2["0x1270-0x226F: Microcode Binary 2 (4KB)"]
        MC3["0x2270-0x326F: Microcode Binary 3 (4KB)"]
    end
    
    Header -->|Contains metadata| Entry1
    Header -->|Contains metadata| Entry2
    Header -->|Contains metadata| Entry3
    Entry1 -->|Offset=0x70, Size=0x1200| MC1
    Entry2 -->|Offset=0x1270, Size=0x1000| MC2
    Entry3 -->|Offset=0x2270, Size=0x1000| MC3
```

In this example:
- The header specifies that there are 3 microcodes in the blob
- Each entry in the LUT provides information about one microcode
- The microcode binaries follow the LUT in the file, with their locations determined by the offset values in their respective entries

Sources: [MCE.py:631-687]()

## Working with MCB Files

MCExtractor provides functionality to build and extract from MCB files through command-line parameters.

### Building an MCB File

To build a Microcode Blob (MCB.bin), use the `-blob` parameter and input the desired Intel or AMD microcode binaries:

```
python MCE.py microcode1.bin microcode2.bin -blob
```

The resulting MCB.bin file will be created in the same directory as the MCExtractor script.

### Extracting from an MCB File

To extract the latest compatible microcode from an MCB file, use both the `-blob` and `-search` parameters with a microcode binary as reference:

```
python MCE.py your_current_microcode.bin -blob -search
```

MCExtractor will:
1. Validate the detected MCB file
2. Check if your microcode is already up-to-date
3. Extract the latest compatible microcode if needed
4. Notify you of the result

Sources: [README.md:76-79]()

## Implementation Details

The MCB format is implemented in the MCExtractor codebase using two primary C-style structures defined with ctypes:

1. `MCB_Header`: Defines the structure of the MCB header
2. `MCB_Entry`: Defines the structure of each entry in the Look Up Table

These structures ensure proper binary packing and alignment through the `_pack_ = 1` attribute.

```python
# MCB_Header class implemented at:
# MCE.py:631-642

# MCB_Entry class implemented at:
# MCE.py:658-672
```

The following key functions handle MCB operations:

1. `build_mc_blob()`: Creates a new MCB file from input microcodes
2. `extract_from_blob()`: Extracts microcodes from an existing MCB file

The checksum calculation uses the CRC-32 algorithm to validate the integrity of the entire blob:

```python
# crc32 function at:
# MCE.py:748-749
```

Sources: [MCE.py:631-687](), [MCE.py:748-749]()

## Limitations and Constraints

The MCB format has several important limitations to be aware of:

1. **Vendor Limitation**: An MCB file can only contain microcodes from a single vendor (either Intel or AMD, not both)
2. **Format Version**: The current MCB header revision is 2, which may change in future versions
3. **Database Dependency**: The MCB relies on the MCE database revision for version tracking
4. **Platform Field**: The Platform field is only relevant for Intel microcodes; for AMD microcodes, this field is typically set to 0

These constraints are built into the format to maintain simplicity and ensure reliable operation.

## MCB vs. Vendor Microcode Containers

It's important to distinguish the MCB format from vendor-specific microcode containers:

| Feature | MCB Format | Vendor Containers |
|---------|------------|-------------------|
| Purpose | Store multiple microcodes for quick extraction | Distribute official microcode updates |
| Structure | Standardized header, LUT, and binary data | Varies by vendor and container type |
| Compatibility | Cross-platform | May be platform-specific |
| Creation | User-generated through MCExtractor | Official vendor releases |
| Extensibility | Can add any supported microcode | Limited to vendor-released microcodes |

The MCB format provides a unified, vendor-agnostic approach to storing and managing microcodes that complements the official vendor distribution methods.

---

# Page: Microcode Processing

# Microcode Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Changelog.txt](Changelog.txt)
- [MCE.py](MCE.py)
- [README.md](README.md)

</details>



This page explains how MCExtractor identifies, extracts, and processes microcode from various file formats. It covers the general workflow for microcode detection, parsing, validation, and post-processing across all supported CPU vendors (Intel, AMD, VIA, and Freescale). For vendor-specific microcode processing details, see [Intel Microcode Processing](#3.1), [AMD Microcode Processing](#3.2), or [VIA and Freescale Microcode Processing](#3.3).

## Overview of Microcode Processing Flow

MCExtractor processes microcode in a sequential workflow that includes detection, parsing, validation, and post-processing. The process begins with an input file, which may be a raw binary containing microcode or a container format (like a BIOS file or Intel-specific container), and concludes with extracting and validating microcode information, checking it against the database, and performing user-requested actions.

### Microcode Processing Workflow Diagram

```mermaid
flowchart TB
    Start[/"Start Processing"/] --> InputFile["Process Input File"]
    InputFile --> DetectFormat{"Detect Format"}
    
    DetectFormat -->|"BIOS/Container"| ConvertBinary["Convert to Binary"]
    DetectFormat -->|"Already Binary"| ScanPatterns["Scan for MC Patterns"]
    ConvertBinary --> ScanPatterns
    
    ScanPatterns --> MCFound{"Microcode Found?"}
    MCFound -->|"No"| NextFile["Process Next File"]
    MCFound -->|"Yes"| VendorDetect{"Identify Vendor"}
    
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
    
    subgraph Actions ["Post-Processing Actions"]
        DisplayInfo["Display Info"]
        AddToDB["Add to Database"]
        RenameFile["Rename File"]
        BuildRepo["Add to Repository"]
        BuildBlob["Add to MCB"]
    end
    
    Actions --> NextMC{"More Microcodes?"}
    NextMC -->|"Yes"| VendorDetect
    NextMC -->|"No"| NextFile
    NextFile --> End[/"End Processing"/]
```

Sources: [MCE.py:980-1000](), [MCE.py:3500-4100]()

## Microcode Detection

MCExtractor uses different pattern matching techniques to detect microcode signatures in binary data for each CPU vendor. The pattern matching process is critical since microcodes might be embedded in larger firmware files or might need to be distinguished from false positives.

### Pattern Matching Process

```mermaid
flowchart TD
    subgraph "Pattern Matching Process"
        InputData["Raw Binary Data"]
        PatternMatch{"Match Vendor-Specific Patterns"}
        SanityCheck{"Apply Sanity Checks"}
        ValidMC["Valid Microcode Found"]
        FalsePositive["False Positive Rejected"]
        
        InputData --> PatternMatch
        PatternMatch -->|"Pattern Found"| SanityCheck
        PatternMatch -->|"No Match"| FalsePositive
        SanityCheck -->|"Passed"| ValidMC
        SanityCheck -->|"Failed"| FalsePositive
    end
    
    subgraph "Vendor Patterns"
        IntelPattern["Intel Pattern\n(Header Type, Checksum Format)"]
        AMDPattern["AMD Pattern\n(LoaderID, Data Size)"]
        VIAPattern["VIA Pattern\n('RRAS' Signature)"]
        FSLPattern["Freescale Pattern\n('QEF' Signature)"]
    end
    
    PatternMatch --- IntelPattern
    PatternMatch --- AMDPattern
    PatternMatch --- VIAPattern
    PatternMatch --- FSLPattern
```

Sources: [MCE.py:3500-3700]()

### Sanity Checks and Validation

MCExtractor performs several sanity checks to avoid false positives and ensure genuine microcode is detected:

1. **Header Structure Validation**: Ensures headers follow expected formats
2. **Size Validation**: Verifies that declared sizes match actual data sizes
3. **Checksum Verification**: Validates internal checksums for data integrity
4. **Date Validation**: Checks that dates in headers are within reasonable ranges
5. **Cross-over Detection**: Detects if microcodes are crossing over each other

These checks help filter out false positives that might match patterns by coincidence but aren't actual microcodes.

Sources: [MCE.py:750-805](), [MCE.py:869-879]()

## Header Parsing and Structure Analysis

Once a microcode pattern is detected, MCExtractor uses dedicated structures to parse and analyze the header information for each vendor. These structures are defined as `ctypes` classes that map directly to the binary layout of microcode headers.

### Header Structure Classes

```mermaid
classDiagram
    class Intel_MC_Header {
        +HeaderType: uint32_t
        +UpdateRevision: uint32_t
        +Year: uint16_t
        +Day: uint8_t
        +Month: uint8_t
        +ProcessorSignature: uint32_t
        +Checksum: uint32_t
        +LoaderRevision: uint32_t
        +PlatformIDs: uint32_t
        +DataSize: uint32_t
        +TotalSize: uint32_t
        +MetadataSize: uint32_t
        +UpdateRevisionMin: uint32_t
        +Reserved: uint32_t
        +mc_print()
    }
    
    class AMD_MC_Header {
        +Year: uint16_t
        +Day: uint8_t
        +Month: uint8_t
        +UpdateRevision: uint32_t
        +LoaderID: uint16_t
        +DataSize: uint8_t
        +InitializationFlag: uint8_t
        +DataChecksum: uint32_t
        +NorthBridgeVEN_ID: uint16_t
        +NorthBridgeDEV_ID: uint16_t
        +SouthBridgeVEN_ID: uint16_t
        +SouthBridgeDEV_ID: uint16_t
        +ProcessorSignature: uint16_t
        +NorthBridgeREV_ID: uint8_t
        +SouthBridgeREV_ID: uint8_t
        +BiosApiRevision: uint8_t
        +mc_print()
    }
    
    class VIA_MC_Header {
        +Signature: char*4
        +UpdateRevision: uint32_t
        +Year: uint16_t
        +Day: uint8_t
        +Month: uint8_t
        +ProcessorSignature: uint32_t
        +Checksum: uint32_t
        +LoaderRevision: uint32_t
        +CNRRevision: uint8_t
        +Reserved: uint8_t*3
        +DataSize: uint32_t
        +TotalSize: uint32_t
        +Name: char*12
        +mc_print()
    }
    
    class FSL_MC_Header {
        +TotalSize: uint32_t
        +Signature: char*3
        +HeaderVersion: uint8_t
        +Name: char*62
        +IRAM: uint8_t
        +CountMC: uint8_t
        +Model: uint16_t
        +Major: uint8_t
        +Minor: uint8_t
        +Reserved0: uint32_t
        +ExtendedModes: uint64_t
        +VTraps: uint32_t*8
        +Reserved1: uint32_t
        +mc_print()
    }
```

Sources: [MCE.py:142-179](), [MCE.py:418-484](), [MCE.py:499-538](), [MCE.py:539-612]()

These header structures are used to extract important information like:

1. **CPU Identification**: CPUID, processor signatures
2. **Version Information**: Update revision, loader version
3. **Platform Compatibility**: Platform IDs for Intel microcodes
4. **Date Information**: Release date of the microcode
5. **Size Information**: Data size, total size 
6. **Integrity Data**: Checksums for validation

MCExtractor provides detailed header analysis through the `-info` parameter, which displays all parsed header fields for each detected microcode.

## Checksum Validation

Microcode integrity verification is a critical step in the processing flow. Each vendor uses different checksum mechanisms to validate microcodes.

### Checksum Methods

| Vendor | Checksum Type | Implementation |
|--------|---------------|----------------|
| Intel | 32-bit Sum | Sum of all 32-bit values should equal 0 |
| AMD | 32-bit Sum | Checksum field contains calculated sum |
| VIA | 32-bit Sum | Similar to Intel approach |
| Freescale | Various | Specific for each microcode entry |

Additionally, MCExtractor calculates its own checksums for verification:

1. **Adler32**: Used for quick comparison and hash generation
2. **SHA-256**: Used for unique identification and DB storage

Sources: [MCE.py:744-746](), [MCE.py:749-755]()

## Database Integration

MCExtractor integrates with its SQLite database (`MCE.db`) to check if microcodes are latest/outdated and to store new microcode information.

```mermaid
flowchart TB
    subgraph "Database Operations"
        ExtractedMC["Extracted Microcode"]
        QueryDB["Query MCE.db"]
        CheckStatus{"Check Status"}
        AddToDB["Add to Database"]
        MarkLatest["Mark as Latest"]
        MarkOutdated["Mark as Outdated"]
        
        ExtractedMC --> QueryDB
        QueryDB --> CheckStatus
        CheckStatus -->|"Not in DB"| AddToDB
        CheckStatus -->|"Latest in DB"| MarkLatest
        CheckStatus -->|"Outdated"| MarkOutdated
    end
    
    subgraph "MCE.db Schema"
        MCETable["MCE Table\n(revision, developer, minimum)"]
        IntelTable["Intel Table\n(cpuid, platform, version, date, etc.)"]
        AMDTable["AMD Table\n(cpuid, version, date, etc.)"]
        VIATable["VIA Table\n(cpuid, signature, version, etc.)"]
        FSLTable["FSL Table\n(name, model, version, etc.)"]
    end
    
    QueryDB --- MCETable
    QueryDB --- IntelTable
    QueryDB --- AMDTable
    QueryDB --- VIATable
    QueryDB --- FSLTable
```

Sources: [MCE.py:1042-1066](), [MCE.py:881-959]()

### Update Checking

For Intel and AMD microcodes, MCExtractor performs update checks to determine if an extracted microcode is the latest version:

1. **Intel Update Checking**: Compares platform IDs, release date, and version numbers
2. **AMD Update Checking**: Compares release date and version numbers

The functions `mc_upd_chk_intel()` and `mc_upd_chk_amd()` implement this logic to determine if a microcode is the latest version.

Sources: [MCE.py:917-959]()

## Post-Processing Options

After microcode detection and validation, MCExtractor offers several post-processing options:

### Display Information

The default action is to display extracted microcode information in formatted tables, including:
- CPUID and platform information
- Version and date
- Size and checksum
- Status (Latest/Outdated)

### Database Operations

With the `-add` parameter, MCExtractor can add new microcode entries to its database, enabling future update checks.

### File Operations

Several file operations are available:
- **Rename Files** (`-dbn`): Rename microcode files based on their unique database name
- **Build Repositories** (`-repo`): Extract and organize microcodes into vendor-specific repositories
- **Create Microcode Blobs** (`-blob`): Combine multiple microcodes into a single MCB file

### Microcode Blob Creation

The Microcode Blob (MCB) format combines multiple microcodes into a single file with a header and lookup table.

```mermaid
flowchart TD
    subgraph "MCB Structure"
        MCBHeader["MCB_Header Structure\n- Tag ($MCB)\n- Microcode Count\n- MCE DB Revision\n- Header Revision\n- Vendor\n- Checksum"]
        LookupTable["MCB_Entry Structures\n- CPUID\n- Platform\n- Version\n- Date\n- Offset\n- Size\n- Checksum"]
        MC1["Microcode 1 Binary"]
        MC2["Microcode 2 Binary"]
        MCN["Microcode N Binary"]
        
        MCBHeader --> LookupTable
        LookupTable --> MC1
        LookupTable --> MC2
        LookupTable --> MCN
    end
```

Sources: [MCE.py:631-687]()

## Error Handling and Reporting

MCExtractor implements comprehensive error handling to detect and report issues during microcode processing:

1. **Notes** (yellow/green): Provide information about microcode characteristics
2. **Warnings** (purple): Notify about potential issues that might affect system stability
3. **Errors** (red): Indicate critical problems that prevent proper processing

The system also detects modified microcodes (those with unusual or non-standard headers) and reports them accordingly.

Sources: [MCE.py:865-868](), [MCE.py:726-736]()

## Full Microcode Processing Integration

The following diagram shows how the microcode processing functionality integrates with other components of the MCExtractor system:

```mermaid
flowchart TB
    User(["User"]) -->|"Input Files"| MCEMainScript["MCE.py Main Script"]
    User -->|"Command Parameters"| MCEMainScript
    
    subgraph "Core Processing Components"
        MCEMainScript <-->|"Query/Update"| MCEDB[(MCE.db Database)]
        MCEMainScript -->|"Call"| DetectMicrocode["Microcode Detection\n(Pattern Matching)"]
        DetectMicrocode -->|"Found"| ParseHeaders["Header Parsing\n(Vendor-Specific)"]
        ParseHeaders --> ValidateChecksums["Checksum Validation"]
        ValidateChecksums --> ExtractInfo["Extract Information"]
        ExtractInfo --> CheckDB["Database Operations\n(Query/Update)"]
        CheckDB --> OutputActions["Post-Processing Actions"]
    end
    
    subgraph "Vendor-Specific Parsers"
        ParseHeaders -.-> IntelParser["Intel_MC_Header"]
        ParseHeaders -.-> AMDParser["AMD_MC_Header"]
        ParseHeaders -.-> VIAParser["VIA_MC_Header"]
        ParseHeaders -.-> FSLParser["FSL_MC_Header"]
    end
    
    subgraph "Output Types"
        OutputActions -.-> DisplayOutput["Terminal Output\n(Formatted Tables)"]
        OutputActions -.-> ExtractedFiles["Extracted Microcode Files"]
        OutputActions -.-> MCRepo["Microcode Repositories"]
        OutputActions -.-> MCBFile["Microcode Blob (MCB)"]
    end
    
    MCEDB -.-> CheckDB
```

Sources: [MCE.py:1-70](), [MCE.py:980-1000]()

## Summary

The microcode processing functionality within MCExtractor is responsible for detecting, parsing, validating, and processing CPU microcode across multiple vendors. Its key components include:

1. **Pattern Detection**: Finding microcode signatures in binary data
2. **Header Parsing**: Extracting and validating microcode header information
3. **Checksum Validation**: Ensuring microcode integrity
4. **Database Integration**: Checking and updating the microcode database
5. **Post-Processing**: Displaying information and performing user-requested actions

This system enables MCExtractor to effectively handle microcodes from Intel, AMD, VIA, and Freescale processors, regardless of whether they are found in raw binary form or embedded in container formats like BIOS files.

For vendor-specific microcode details, see the related pages: [Intel Microcode Processing](#3.1), [AMD Microcode Processing](#3.2), and [VIA and Freescale Microcode Processing](#3.3).

---

# Page: Intel Microcode Processing

# Intel Microcode Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Changelog.txt](Changelog.txt)
- [MCE.py](MCE.py)

</details>



## Purpose and Scope

This document describes how MCExtractor identifies, parses, validates, and processes Intel microcode binaries. It covers the internal structure of Intel microcode, detection mechanisms, extraction techniques, and handling of extracted microcode information. For information about processing AMD, VIA, or Freescale microcodes, see [AMD Microcode Processing](#3.2) and [VIA and Freescale Microcode Processing](#3.3).

## Intel Microcode Structure

Intel microcode files have a well-defined structure consisting of several key components:

```mermaid
graph TD
    subgraph "Intel Microcode Structure"
        MainHeader["Main Header (0x30 bytes)
        - CPU and Platform information
        - Version and date
        - Size fields"]
        
        ExtraHeader["Extra Header (optional)
        - RSA Signature information
        - Module information
        - Additional CPU IDs"]
        
        ExtendedHeader["Extended Header (optional)
        - Additional CPU signature entries
        - Checksums for each entry"]
        
        PatchData["Patch Data
        - Actual microcode instructions"]

        Metadata["Metadata (IFS only)
        - Test information
        - Image details"]
    end
    
    MainHeader --> ExtraHeader
    MainHeader --> ExtendedHeader
    MainHeader --> PatchData
    MainHeader --> Metadata
```

Sources: [MCE.py:142-180](), [MCE.py:376-416]()

### Main Header Structure

The Intel microcode main header is a 48-byte structure defined by the `Intel_MC_Header` class. It contains essential information about the microcode update:

| Field | Size | Description |
|-------|------|-------------|
| HeaderType | 4 bytes | 1 for standard Microcode, 2 for In-Field Scan (IFS) |
| UpdateRevision | 4 bytes | Version number (signed to indicate PRD/PRE) |
| Year | 2 bytes | Release year |
| Day | 1 byte | Release day |
| Month | 1 byte | Release month |
| ProcessorSignature | 4 bytes | CPUID of target processor |
| Checksum | 4 bytes | Header validation checksum |
| LoaderRevision | 4 bytes | Usually 1 |
| PlatformIDs | 4 bytes | Bitfield of supported platforms |
| DataSize | 4 bytes | Size of Extra header + Patch data |
| TotalSize | 4 bytes | Total size of entire microcode |
| MetadataSize | 4 bytes | Size of IFS metadata (if present) |
| UpdateRevisionMin | 4 bytes | Minimum required version |
| Reserved | 4 bytes | Reserved field (should be 0) |

Sources: [MCE.py:142-180]()

### Extra Header Structure

Intel microcodes may contain an "Extra" header with RSA signature information and additional data. MCExtractor supports two revisions of Extra headers:

1. **Revision 1 (R1)**: 0x204 bytes in size, defined by `IntelMicrocodeHeaderExtraR1`
2. **Revision 2 (R2)**: 0x300 bytes in size, defined by `IntelMicrocodeHeaderExtraR2`

The Extra header contains:
- Module type and size information
- RSA signature details
- Version control information
- Multiple CPU signature support
- Build date

Sources: [MCE.py:181-314]()

### Extended Header Structure

Some microcodes include an Extended header that allows a single microcode to support multiple processor signatures. The Extended header consists of:

1. **Main Extended Header**: Contains count of extended signatures and global checksum
2. **Extended Fields**: One for each additional CPU signature, containing:
   - Processor Signature (CPUID)
   - Platform IDs
   - Checksum for that specific signature

Sources: [MCE.py:376-416]()

### In-Field Scan (IFS) Metadata

Intel microcode type 2 (IFS) contains additional metadata structures that provide information about test procedures:

1. **Metadata Header**: Indicates metadata type and size
2. **Metadata Entry**: Contains test type, FUSA information, image/chunk details

Sources: [MCE.py:328-372]()

## Intel Microcode Detection Process

MCExtractor uses pattern matching to identify Intel microcodes within binary files:

```mermaid
flowchart TD
    Start["Start File Analysis"] --> ReadFile["Read Input File"]
    ReadFile --> DetermineFormat["Determine Format (UEFI, BIOS, Raw)"]
    DetermineFormat --> ConvertToBinary["Convert to Binary (if needed)"]
    ConvertToBinary --> ScanForPattern["Scan for Intel Microcode Pattern"]
    ScanForPattern --> PatternFound{"Pattern Found?"}
    PatternFound -->|"No"| EndOfFile{"End of File?"}
    PatternFound -->|"Yes"| ExtractHeader["Extract Intel_MC_Header"]
    EndOfFile -->|"No"| ContinueScan["Continue Scanning"]
    EndOfFile -->|"Yes"| EndProcessing["End Processing"]
    ContinueScan --> ScanForPattern
    ExtractHeader --> ValidateHeader["Validate Header"]
    ValidateHeader --> HeaderValid{"Header Valid?"}
    HeaderValid -->|"No"| ContinueScan
    HeaderValid -->|"Yes"| ExtractMicrocode["Extract Full Microcode"]
    ExtractMicrocode --> ProcessMicrocode["Process Microcode"]
    ProcessMicrocode --> ContinueScan
```

Sources: [MCE.py:1002-1077]()

The detection pattern for Intel microcodes looks for the characteristic structure of the Intel header, particularly checking fields like `LoaderRevision` (which is typically set to 1) and the `Reserved` field (which should be 0). Additional validation steps ensure that fields like the date have valid values, and the header's overall structure is consistent.

## Microcode Parsing and Validation Process

Once an Intel microcode is detected, MCExtractor parses and validates it through several steps:

```mermaid
flowchart TD
    Start["Start Parsing"] --> ParseHeader["Parse Main Header via Intel_MC_Header"]
    ParseHeader --> ValidateStructure["Validate Header Structure"]
    ValidateStructure --> StructureValid{"Structure Valid?"}
    StructureValid -->|"No"| ReportError["Report Invalid Structure"]
    StructureValid -->|"Yes"| ValidateDate["Validate Date Fields"]
    ValidateDate --> DateValid{"Date Valid?"}
    DateValid -->|"No"| ReportError
    DateValid -->|"Yes"| ValidateChecksum["Validate Checksum"]
    ValidateChecksum --> ChecksumValid{"Checksum Valid?"}
    ChecksumValid -->|"No"| MarkModified["Mark as Modified"]
    ChecksumValid -->|"Yes"| CheckExtended{"Has Extended Header?"}
    MarkModified --> CheckExtended
    CheckExtended -->|"Yes"| ParseExtended["Parse Extended Header"]
    CheckExtended -->|"No"| CheckExtra{"Has Extra Header?"}
    ParseExtended --> ValidateExtended["Validate Extended Fields"]
    ValidateExtended --> CheckExtra
    CheckExtra -->|"Yes"| ParseExtra["Parse Extra Header"]
    CheckExtra -->|"No"| ProcessData["Process Microcode Data"]
    ParseExtra --> ValidateExtra["Validate Extra Fields"]
    ValidateExtra --> ProcessData
    ProcessData --> Complete["Complete Parsing"]
    ReportError --> End["End Parsing"]
    Complete --> End
```

Sources: [MCE.py:142-416](), [MCE.py:749-755]()

### Validation Checks

MCExtractor performs several key validation checks on Intel microcode:

1. **Structure Validation**: Verifies that header fields have valid values
2. **Date Validation**: Ensures the date fields represent a valid date
3. **Checksum Validation**: Calculates and verifies the microcode's checksum using the `checksum32` function
4. **Size Field Validation**: Confirms that size fields match the actual data
5. **Cross-over Check**: Ensures microcodes don't overlap with each other

If any validation check fails, MCExtractor marks the microcode as potentially modified or corrupted and generates appropriate warnings.

Sources: [MCE.py:749-755](), [MCE.py:805-806](), [MCE.py:866-879]()

## Database Operations

MCExtractor stores information about Intel microcodes in the `Intel` table of the SQLite database (MCE.db):

```mermaid
erDiagram
    Intel {
        BLOB type "Microcode type (1=MC, 2=IFS)"
        BLOB cpuid "Processor signature (CPUID)"
        BLOB platform "Platform ID bitfield"
        BLOB version "Update revision"
        TEXT yyyymmdd "Release date"
        BLOB size "Size of microcode"
        BLOB checksum "Header checksum"
        BLOB adler32 "Adler32 hash"
        BLOB sha256 "SHA-256 hash"
        INTEGER modded "Modified flag (0/1)"
        TEXT notes "Additional information"
    }
```

Sources: [MCE.py:1055-1058]()

### Database Operations for Intel Microcodes

The following operations are performed with the database:

1. **Lookup**: Checks if a microcode exists in the database
2. **Latest Check**: Determines if a microcode is the latest version using `mc_upd_chk_intel`
3. **Addition**: Adds new microcodes to the database when the `-add` parameter is used
4. **Search**: Searches for microcodes by CPUID with the `-search` parameter

When checking if a microcode is the latest version, MCExtractor compares release date, platform IDs, and version numbers:

```mermaid
flowchart TD
    Start["Start Update Check"] --> GetFromDB["Get Matching CPUIDs from Database"]
    GetFromDB --> ForEachEntry["For Each DB Entry"]
    ForEachEntry --> CompareRelease["Compare Release Type (PRD/PRE)"]
    CompareRelease --> ReleaseSame{"Same Release?"}
    ReleaseSame -->|"No"| NextEntry["Next Entry"]
    ReleaseSame -->|"Yes"| ComparePlatform["Compare Platform IDs"]
    ComparePlatform --> PlatformSubset{"Input Platforms ⊆ DB Platforms?"}
    PlatformSubset -->|"No"| NextEntry
    PlatformSubset -->|"Yes"| CompareDate["Compare Date"]
    CompareDate --> DateNewer{"DB Date Newer?"}
    DateNewer -->|"Yes"| MarkOutdated["Mark as Outdated"]
    DateNewer -->|"No"| DateSame{"Same Date?"}
    DateSame -->|"No"| NextEntry
    DateSame -->|"Yes"| CompareVersion["Compare Version"]
    CompareVersion --> VersionHigher{"DB Version Higher?"}
    VersionHigher -->|"Yes"| MarkOutdated
    VersionHigher -->|"No"| NextEntry
    MarkOutdated --> SetLatestInfo["Set Latest Info"]
    NextEntry --> MoreEntries{"More Entries?"}
    MoreEntries -->|"Yes"| ForEachEntry
    MoreEntries -->|"No"| End["End Update Check"]
    SetLatestInfo --> MoreEntries
```

Sources: [MCE.py:917-940]()

## Output and File Management

MCExtractor provides several options for handling extracted Intel microcodes:

1. **Information Display**: Shows detailed microcode structure with the `-info` parameter
2. **File Extraction**: Extracts microcodes to individual files
3. **Database Naming**: Renames files based on database entries with `-dbn`
4. **Repository Building**: Creates organized repositories with `-repo`
5. **Blob Creation**: Builds microcode blobs with `-blob`

### Intel Microcode Naming Convention

When extracting or renaming Intel microcodes, MCExtractor uses a specific naming convention:

```
cpu[CPUID]_plat[PlatformID]_ver[Version]_[Date]_[PRD/PRE]_[Checksum].bin
```

Example: `cpuA0671_plat02_ver00000054_2022-03-17_PRD_CE482700.bin`

This naming scheme encodes all essential information into the filename for easy identification.

Sources: [MCE.py:787-793](), [MCE.py:964-965]()

## Implementation Details

### Intel Platform ID Interpretation

Intel microcodes use a bitfield to specify which platforms they support. The `intel_plat` function converts this bitfield into a list of platform numbers:

```mermaid
flowchart TD
    Start["Start Platform Interpretation"] --> CheckZero{"Platform ID = 0?"}
    CheckZero -->|"Yes"| ReturnZero["Return Platform 0 (1995-1998)"]
    CheckZero -->|"No"| InitPlatforms["Initialize Empty Platform List"]
    InitPlatforms --> LoopBits["For Each Bit (0-7)"]
    LoopBits --> CheckBit{"Bit Set?"}
    CheckBit -->|"Yes"| AddPlatform["Add Platform Number to List"]
    CheckBit -->|"No"| NextBit["Next Bit"]
    AddPlatform --> NextBit
    NextBit --> MoreBits{"More Bits?"}
    MoreBits -->|"Yes"| LoopBits
    MoreBits -->|"No"| ReturnList["Return Platform List"]
    ReturnZero --> End["End Platform Interpretation"]
    ReturnList --> End
```

Sources: [MCE.py:775-785]()

### Microcode Header Parsing

MCExtractor uses the Python `ctypes` module to map binary data directly to structured fields, allowing efficient parsing of Intel microcode headers:

```mermaid
flowchart TD
    Start["Start Parsing"] --> GetStruct["Call get_struct Function"]
    GetStruct --> AllocStructure["Allocate Memory for Structure"]
    AllocStructure --> CalculateSize["Calculate Structure Size"]
    CalculateSize --> ExtractData["Extract Binary Data at Offset"]
    ExtractData --> CheckLength{"Enough Data?"}
    CheckLength -->|"No"| ReportError["Report Error: Incomplete Data"]
    CheckLength -->|"Yes"| CopyData["Copy Data to Structure Memory"]
    CopyData --> ReturnStructure["Return Populated Structure"]
    ReturnStructure --> End["End Parsing"]
    ReportError --> ExitProgram["Exit Program"]
    ExitProgram --> End
```

The function `get_struct` takes binary data, an offset, and a class (like `Intel_MC_Header`), and returns an instance of that class populated with the parsed data.

Sources: [MCE.py:758-773]()

## Conclusion

MCExtractor's Intel microcode processing system is a comprehensive solution for working with Intel microcode binaries. It provides robust detection, thorough validation, and detailed analysis capabilities, making it an essential tool for researchers, system administrators, and BIOS/UEFI developers working with Intel processors.

Sources: [MCE.py:142-416](), [MCE.py:749-785](), [MCE.py:917-940](), [MCE.py:1055-1058]()

---

# Page: AMD Microcode Processing

# AMD Microcode Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Changelog.txt](Changelog.txt)
- [MCE.py](MCE.py)

</details>



## Purpose and Scope

This document describes how MCExtractor detects, parses, and processes AMD microcode binaries. It covers the AMD microcode structure, detection patterns, parsing logic, validation methods, and how information is extracted and stored in the database. For information about Intel microcode processing, see [Intel Microcode Processing](#3.1). For VIA and Freescale microcode processing, see [VIA and Freescale Microcode Processing](#3.3).

## AMD Microcode Structure

AMD microcode binaries consist of a 32-byte header followed by the actual microcode data. The header contains metadata about the microcode, including version, date, processor family, and checksum information.

### Header Format

The AMD microcode header is defined by the `AMD_MC_Header` structure in MCExtractor:

```mermaid
classDiagram
    class AMD_MC_Header {
        +uint16_t Year          0x00
        +uint8_t Day            0x02
        +uint8_t Month          0x03
        +uint32_t UpdateRevision 0x04
        +uint16_t LoaderID      0x08
        +uint8_t DataSize       0x0A
        +uint8_t InitializationFlag 0x0B
        +uint32_t DataChecksum  0x0C
        +uint16_t NorthBridgeVEN_ID 0x10
        +uint16_t NorthBridgeDEV_ID 0x12
        +uint16_t SouthBridgeVEN_ID 0x14
        +uint16_t SouthBridgeDEV_ID 0x16
        +uint16_t ProcessorSignature 0x18
        +uint8_t NorthBridgeREV_ID 0x1A
        +uint8_t SouthBridgeREV_ID 0x1B
        +uint8_t BiosApiRevision 0x1C
        +uint8_t LoadControl    0x1D
        +uint8_t Reserved_1E    0x1E
        +uint8_t Reserved_1F    0x1F
    }
```

Sources: [MCE.py:418-441]()

### CPUID Format

AMD CPUIDs follow a specific format based on the `ProcessorSignature` field in the header. The CPUID is formatted as:

`XX0FYY` where:
- `XX` is the upper byte of the ProcessorSignature (Family identifier)
- `0F` is a constant identifier for AMD processors
- `YY` is the lower byte of the ProcessorSignature (Model identifier)

For example, a ProcessorSignature value of `0xA20F` would be represented as `A20F10`.

Sources: [MCE.py:470-471]()

### Data Size Calculation

The microcode data size calculation differs based on the AMD platform generation:

- **AM4 and older platforms**: Data size is directly taken from the `DataSize` field in the header
- **AM5 and newer platforms**: Data size is calculated as `(InitializationFlag << 8 | DataSize) * 16` for LoaderID >= 0x8005

This change was implemented in MCExtractor v1.101.0 to support automatic data size detection for AM5 processors.

```mermaid
flowchart TD
    Start[Start] --> CheckLoaderID{"LoaderID >= 0x8005?"}
    CheckLoaderID -->|Yes| AM5["Data Size = (InitFlag:DataSize) * 0x10"]
    CheckLoaderID -->|No| Legacy["Data Size = DataSize field value"]
    AM5 --> ReturnSize[Return Calculated Size]
    Legacy --> ReturnSize
```

Sources: [MCE.py:449-453](), [Changelog.txt:548-553]()

### Load Control Field

For AM5+ processors, the LoadControl field contains configuration flags that control how the microcode is loaded:

```mermaid
classDiagram
    class AMDMicrocodeHeaderLoadControl {
        +SerializedLoad(1 bit): Patch must be loaded serially across cores
        +LoadOnBothThreads(1 bit): Patch must be loaded on both threads
        +Reserved(6 bits): Reserved bits
    }
```

Sources: [MCE.py:486-497]()

## AMD Microcode Detection

### Pattern Matching

MCExtractor uses pattern matching to detect AMD microcode binaries in files. The pattern was adjusted in v1.76.0 and v1.101.0 to improve detection of AM5 microcode.

The detection process scans binary data for specific signature patterns that match the structure of AMD microcode headers. When a potential AMD microcode is found, the tool validates the header fields to confirm it's actually valid AMD microcode.

### Supported AMD Families

MCExtractor supports a wide range of AMD processor families. Major AMD CPU families supported include:

```
00500F - AMD K8
00610F - AMD K8 (Revision G)
00690F - AMD K8 (Revision G1)
00800F - AMD Family 10h (Barcelona, Phenom)
00810F - AMD Family 11h (Turion)
00830F - AMD Family 15h (Bulldozer)
00850F - AMD Family 16h
00860F - AMD Family 17h (Zen)
00870F - AMD Family 17h (Zen+)
00890F - AMD Family 17h (Early Zen 2)
008A0F - AMD Family 17h (Zen 2)
00A00F - AMD Family 19h (Zen 3)
00A20F - AMD Family 19h (Zen 3+)
00A40F - AMD Family 19h
00A50F - AMD Family 19h
00A60F - AMD Family 19h
00A70F - AMD Family 19h
00AA0F - AMD Family 19h
00B00F - AMD Family 19h
00B10F - AMD Family 19h
00B40F - AMD Family 19h (Zen 4)
```

New families are added periodically as they are released. Recent additions include:
- Family 19h (Zen 3) in v1.46.0
- CPUID 00A60Fxx in v1.75.0
- CPUID 00A70Fxx in v1.92.1
- CPUID 00850Fxx in v1.46.1
- CPUID 00890Fxx in v1.96.0
- CPUID 00AA0Fxx in v1.78.0
- CPUID 00B40Fxx in v1.101.0

Sources: [Changelog.txt:509-553](), [Changelog.txt:1176-1237](), [Changelog.txt:1815-1824](), [Changelog.txt:2119-2166]()

## AMD Microcode Processing Workflow

The overall workflow for processing AMD microcode is illustrated below:

```mermaid
flowchart TD
    Start[Start] --> DetectPattern["Detect AMD Microcode Pattern"]
    DetectPattern --> HeaderFound{AMD Header Found?}
    HeaderFound -->|No| NextOffset[Check Next Offset]
    NextOffset --> DetectPattern
    
    HeaderFound -->|Yes| ParseHeader["Parse AMD_MC_Header"]
    ParseHeader --> ValidateHeader{Valid Header?}
    ValidateHeader -->|No| NextOffset
    
    ValidateHeader -->|Yes| CalculateSize["Calculate Microcode Size"]
    CalculateSize --> ExtractMicrocode["Extract Full Microcode Binary"]
    ExtractMicrocode --> CalculateChecksum["Calculate & Verify Checksum"]
    
    CalculateChecksum --> ChecksumValid{Checksum Valid?}
    ChecksumValid -->|No| MarkInvalid["Mark as Invalid/Corrupted"]
    MarkInvalid --> NextOffset
    
    ChecksumValid -->|Yes| ProcessCPUID["Process CPUID & Version"]
    ProcessCPUID --> CheckDatabase["Check Against Database"]
    
    CheckDatabase --> DbAction{Is Microcode in DB?}
    DbAction -->|New| AddToDb["Add to Database (if -add)"]
    DbAction -->|Exists| CheckLatest["Check if Latest Version"]
    
    CheckLatest --> Actions[Process Actions]
    AddToDb --> Actions
    
    subgraph Actions ["Requested Operations"]
        DisplayInfo["Display Microcode Info"]
        RenameFile["Rename File (if -dbn)"]
        BuildRepo["Add to Repository (if -repo)"]
        BuildBlob["Add to MCB (if -blob)"]
    end
    
    Actions --> Continue{More Potential Microcodes?}
    Continue -->|Yes| NextOffset
    Continue -->|No| End[End]
```

Sources: [MCE.py:418-483]()

## Header Parsing and Validation

### Parsing the Header

AMD microcode headers are parsed using the `AMD_MC_Header` class. The process starts when a potential AMD microcode pattern is detected in the binary data. The header is read and converted to the structure.

### Data Size Determination

The microcode size is determined based on the platform generation:

```mermaid
flowchart TD
    Start[Start] --> CheckLoaderID{"Is LoaderID >= 0x8005?"}
    CheckLoaderID -->|Yes| AM5["Read as AM5+ Format:<br>Combined fields for data size"]
    CheckLoaderID -->|No| Legacy["Read as Legacy Format:<br>DataSize field only"]
    AM5 --> Calculate["Calculate Size:<br>(InitFlag << 8 | DataSize) * 16"]
    Legacy --> UseDirectValue["Use DataSize field directly"]
    Calculate --> ExtractData["Extract Microcode Data"]
    UseDirectValue --> ExtractData
```

The following code handles this logic:

```python
def get_data_size(self):
    if self.LoaderID >= 0x8005:
        return int(f'0x{self.InitializationFlag:X}{self.DataSize:X}', 16) * 0x10
    return self.DataSize
```

Sources: [MCE.py:449-453]()

### Checksum Validation

AMD microcodes include a checksum in the header, calculated over the entire microcode data. MCExtractor validates this checksum to ensure the integrity of the microcode binary.

## Database Integration

The AMD microcode information is stored in the `AMD` table in the SQLite database. The table structure includes:

```
cpuid BLOB - Processor ID
nbdevid BLOB - Northbridge Device ID
sbdevid BLOB - Southbridge Device ID
nbsbrev BLOB - Northbridge/Southbridge Revision
version BLOB - Microcode Update Version
yyyymmdd TEXT - Release Date
size BLOB - Microcode Size
checksum BLOB - Original Checksum
adler32 BLOB - Adler32 Checksum
modded INTEGER - Indicates if microcode was modified
notes TEXT - Additional notes
sha256 BLOB - SHA256 hash of the microcode
```

Sources: [MCE.py:1059-1061]()

### Update Checks

When running with the `-last` parameter, MCExtractor can check if a microcode is the latest version by comparing it against entries in the database. For AMD microcodes, this involves:

1. Checking if the microcode with the same CPUID exists in the database
2. Comparing dates to see if there's a newer version
3. If dates are the same, comparing version numbers

```mermaid
flowchart TD
    Start[Start] --> Query["Query Database for Same CPUID"]
    Query --> CompareDate{"Compare Dates<br>(year/month/day)"}
    CompareDate -->|DB Date Newer| NotLatest["Mark as Not Latest"]
    CompareDate -->|Same Date| CompareVersion{"Compare Version Numbers"}
    CompareDate -->|Input Date Newer| IsLatest["Mark as Latest"]
    CompareVersion -->|DB Version Higher| NotLatest
    CompareVersion -->|Input Version Higher| IsLatest
    NotLatest --> ReturnResult[Return Result]
    IsLatest --> ReturnResult
```

Sources: [MCE.py:941-956]()

## Special Considerations for AMD Microcode

### AM5 Platform Changes

The AMD AM5 platform (introduced with Zen 4 CPUs) uses a different method for specifying the microcode data size. This change was incorporated in MCExtractor v1.101.0:

- For AM4 and older: Size is determined directly from the DataSize field
- For AM5 and newer: Size is calculated using both InitializationFlag and DataSize fields

### False Positive Detection

MCExtractor implements checks to prevent false positives when detecting AMD microcodes. The validation process ensures that:

1. The header fields contain reasonable values (valid dates, reasonable sizes)
2. The checksum matches the calculated value
3. Fields align with known AMD microcode patterns

### Cross-Over Detection

MCExtractor checks for "cross-over" between microcodes, which occurs when one microcode's data extends into the data area of another microcode. This situation might indicate corruption or improper extraction.

Sources: [MCE.py:869-879]()

## Conclusion

AMD microcode processing in MCExtractor involves detecting, parsing, validating, and extracting information from AMD microcode binaries found in various file formats. The implementation has evolved to support newer AMD platforms, particularly the transition to AM5/Zen 4 which introduced changes to the microcode format. The system is designed to be extensible, with regular updates to support new AMD CPU families as they are released.

---

# Page: VIA and Freescale Microcode Processing

# VIA and Freescale Microcode Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Changelog.txt](Changelog.txt)
- [MCE.py](MCE.py)

</details>



## Purpose and Scope

This document details how MCExtractor (MCE) handles microcodes for VIA and Freescale processors. It covers the detection patterns, header structures, validation processes, and database storage mechanisms specific to these vendors. For information about Intel or AMD microcode processing, see [Intel Microcode Processing](#3.1) and [AMD Microcode Processing](#3.2) respectively.

## Overview

VIA and Freescale represent less common but still important processor microcode types supported by MCExtractor. Unlike Intel and AMD microcodes which share some similarities, VIA and Freescale microcodes have unique structures and processing requirements. VIA microcodes are identified by their 'RRAS' signature, while Freescale microcodes use a 'QEF' signature.

The diagram below illustrates where VIA and Freescale processing fits within the overall MCExtractor workflow:

```mermaid
flowchart TD
    Input["Input File"] --> ScanPatterns["Scan for Microcode Patterns"]
    ScanPatterns --> Detect{"Vendor Detection"}
    Detect -->|"RRAS Signature"| VIAProcess["Process VIA Microcode"]
    Detect -->|"QEF Signature"| FSLProcess["Process Freescale Microcode"]
    Detect -->|"Intel/AMD"| OtherProcess["Process Intel/AMD Microcode"]
    
    VIAProcess --> VIAHeader["Parse VIA Header Structure"]
    VIAHeader --> VIAValidate["Validate Header & Checksum"]
    VIAValidate --> VIAExtract["Extract VIA Microcode Data"]
    
    FSLProcess --> FSLMainHeader["Parse Freescale Main Header"]
    FSLMainHeader --> FSLEntryHeader["Parse Freescale Entry Headers"]
    FSLEntryHeader --> FSLValidate["Validate Headers & Checksums"]
    FSLValidate --> FSLExtract["Extract Freescale Microcode Data"]
    
    VIAExtract --> Store["Store/Display Results"]
    FSLExtract --> Store
    Store --> DBCheck{"Check Against Database"}
    DBCheck -->|"If requested"| AddToDB["Add to Database"]
    DBCheck -->|"If requested"| BuildRepo["Add to Repository"]
```

Sources: [MCE.py:499-537](), [MCE.py:539-576](), [MCE.py:578-611]()

## Microcode Header Structures

### VIA Microcode Structure

VIA microcodes use a 48-byte (0x30) header structure that contains processor identification information, version details, and size information. The header is defined by the `VIA_MC_Header` class.

```mermaid
classDiagram
    class VIA_MC_Header {
        +char[4] Signature        %% 'RRAS'
        +uint32_t UpdateRevision  %% Version number
        +uint16_t Year            %% Release year
        +uint8_t Day              %% Release day
        +uint8_t Month            %% Release month
        +uint32_t ProcessorSignature %% CPUID
        +uint32_t Checksum        %% OEM validation checksum
        +uint32_t LoaderRevision  %% Usually 0x00000001
        +uint8_t CNRRevision      %% 0-1 for CNR001 A0/A1
        +uint8_t[3] Reserved      %% Usually 0xFF * 3
        +uint32_t DataSize        %% Size of microcode data
        +uint32_t TotalSize       %% Total size of header + data
        +char[12] Name            %% CPU name/identifier
        +mc_print()               %% Displays the header information
    }
```

Sources: [MCE.py:499-516](), [MCE.py:518-537]()

### Freescale Microcode Structure

Freescale microcode uses a more complex structure with a main header followed by one or more entry headers. A key difference is that Freescale structures use Big Endian byte order, while other vendors use Little Endian.

```mermaid
classDiagram
    class FSL_MC_Header {
        +uint32_t TotalSize       %% Size of entire file
        +char[3] Signature        %% 'QEF'
        +uint8_t HeaderVersion    %% Usually 0x01
        +char[62] Name            %% Null-terminated ID String
        +uint8_t IRAM             %% I-RAM type (0=shared, 1=split)
        +uint8_t CountMC          %% Number of microcode entries
        +uint16_t Model           %% SoC Model
        +uint8_t Major            %% SoC Revision Major
        +uint8_t Minor            %% SoC Revision Minor
        +uint32_t Reserved0       %% Reserved (alignment)
        +uint64_t ExtendedModes   %% Extended Modes
        +uint32_t[8] VTraps       %% Virtual Trap Addresses
        +uint32_t Reserved1       %% Reserved (alignment)
        +mc_print()               %% Displays the header information
    }
    
    class FSL_MC_Entry {
        +char[32] Name            %% Null-terminated ID String
        +uint32_t[16] Traps       %% Trap Addresses (0=ignore)
        +uint32_t ECCR            %% ECCR Register value
        +uint32_t IRAMOffset      %% Code Offset into I-RAM
        +uint32_t CodeLength      %% Length in dwords (*4 for bytes)
        +uint32_t CodeOffset      %% MC Offset from start
        +uint8_t Major            %% Major version
        +uint8_t Minor            %% Minor version
        +uint8_t Revision         %% Revision
        +uint8_t Reserved0        %% Reserved (alignment)
        +uint32_t Reserved1       %% Reserved (future expansion)
        +mc_print()               %% Displays the entry information
    }
    
    FSL_MC_Header "1" -- "1..*" FSL_MC_Entry
```

Sources: [MCE.py:539-556](), [MCE.py:558-576](), [MCE.py:578-593](), [MCE.py:595-611]()

## Detection and Extraction Process

### VIA Microcode Detection

VIA microcodes are detected by scanning for the 'RRAS' signature pattern. Once detected, MCExtractor parses the header using the `VIA_MC_Header` structure class and extracts the important information such as processor signature (CPUID), version, and date.

The detection and validation process for VIA microcodes includes:

1. Scanning for the 'RRAS' signature pattern
2. Verifying the header structure (size, reserved fields)
3. Computing and validating checksums
4. Extracting the processor identification information
5. Parsing the name field (replacing 0x7F with period characters)

If the `-info` parameter is provided, MCExtractor displays the detailed header information using the `mc_print()` method of the `VIA_MC_Header` class.

Sources: [MCE.py:518-537]()

### Freescale Microcode Detection

Freescale microcodes are detected by scanning for the 'QEF' signature pattern. Upon detection, MCExtractor parses the main header using the `FSL_MC_Header` structure and then processes each entry header using the `FSL_MC_Entry` structure.

The detection and validation process for Freescale microcodes includes:

1. Scanning for the 'QEF' signature pattern
2. Verifying the main header structure (sizes, version, reserved fields)
3. Reading the count of microcode entries
4. Processing each entry header
5. Computing and validating checksums
6. Extracting the SoC model and version information

With the `-info` parameter, MCExtractor displays both the main header information and each entry's information using the respective `mc_print()` methods.

Sources: [MCE.py:558-576](), [MCE.py:595-611]()

## Validation and Processing

### VIA Microcode Validation

```mermaid
flowchart TD
    Start["VIA Microcode Detected"] --> CheckSignature{"Check 'RRAS' Signature"}
    CheckSignature -->|"Valid"| ParseHeader["Parse VIA_MC_Header Structure"]
    CheckSignature -->|"Invalid"| Reject["Reject as Invalid Microcode"]
    
    ParseHeader --> ValidateFields{"Validate Header Fields"}
    ValidateFields -->|"Valid"| ComputeChecksum["Compute Header Checksum"]
    ValidateFields -->|"Invalid"| Reject
    
    ComputeChecksum --> ChecksumMatch{"Checksum Match?"}
    ChecksumMatch -->|"Yes"| ExtractInfo["Extract CPUID, Version, Date, Name"]
    ChecksumMatch -->|"No"| MarkModified["Mark as Modified/Custom"]
    
    MarkModified --> ExtractInfo
    ExtractInfo --> ValidateDate{"Validate Date Fields"}
    ValidateDate -->|"Valid"| ProcessComplete["VIA Microcode Processed"]
    ValidateDate -->|"Invalid"| MarkInvalid["Mark as Invalid Date"]
    MarkInvalid --> ProcessComplete
```

VIA microcodes undergo the following validation steps:

1. Signature verification ('RRAS')
2. Header size validation (0x30 bytes)
3. Checksum computation and verification
4. Date fields validation (year, month, day)
5. Processor signature (CPUID) extraction
6. Name field parsing and processing

If the checksum doesn't match the expected value, MCExtractor marks the microcode as potentially modified, but still processes it.

Sources: [MCE.py:518-537]()

### Freescale Microcode Validation

```mermaid
flowchart TD
    Start["Freescale Microcode Detected"] --> CheckSignature{"Check 'QEF' Signature"}
    CheckSignature -->|"Valid"| ParseMainHeader["Parse FSL_MC_Header Structure"]
    CheckSignature -->|"Invalid"| Reject["Reject as Invalid Microcode"]
    
    ParseMainHeader --> ValidateFields{"Validate Main Header Fields"}
    ValidateFields -->|"Valid"| ParseEntryHeaders["Parse Entry Headers (Count from Main Header)"]
    ValidateFields -->|"Invalid"| Reject
    
    ParseEntryHeaders --> ProcessEntries["Process Each Entry Header"]
    ProcessEntries --> ComputeChecksums["Compute Checksums"]
    
    ComputeChecksums --> ChecksumsMatch{"Checksums Match?"}
    ChecksumsMatch -->|"Yes"| ExtractInfo["Extract Model, Version, Name"]
    ChecksumsMatch -->|"No"| MarkModified["Mark as Modified/Custom"]
    
    MarkModified --> ExtractInfo
    ExtractInfo --> ProcessComplete["Freescale Microcode Processed"]
```

Freescale microcodes undergo these validation steps:

1. Signature verification ('QEF')
2. Header version validation (0x01)
3. Validation of main header fields (sizes, count)
4. Processing of each entry header
5. Validation of entry header fields
6. Extraction of SoC model and version information

The total size field from the main header is used to validate the overall microcode file size, and the count field determines how many entry headers should be processed.

Sources: [MCE.py:558-576](), [MCE.py:595-611]()

## Database Integration

### VIA Database Structure

MCExtractor stores VIA microcode information in the `VIA` table of the SQLite database. The table structure includes:

| Field | Description |
|-------|-------------|
| cpuid | CPU Identification (ProcessorSignature) |
| signature | VIA signature identification string |
| version | Microcode update version |
| yyyymmdd | Date in YYYY-MM-DD format |
| size | Size of the microcode |
| checksum | Header checksum value |
| adler32 | Adler32 hash of the microcode |
| modded | Flag indicating if microcode is modified (0=original, 1=modified) |
| notes | Additional notes or information |
| sha256 | SHA-256 hash of the microcode |

This structure allows MCExtractor to:
- Check if a microcode already exists in the database
- Determine if a microcode is the latest version available
- Track potential modifications to microcodes

Sources: [MCE.py:1062-1064]()

### Freescale Database Structure

Freescale microcode information is stored in the `FSL` table, with this structure:

| Field | Description |
|-------|-------------|
| name | Microcode name identification |
| model | SoC model number |
| major | Major version |
| minor | Minor version |
| size | Size of the microcode |
| checksum | Header checksum value |
| adler32 | Adler32 hash of the microcode |
| modded | Flag indicating if microcode is modified (0=original, 1=modified) |
| notes | Additional notes or information |
| sha256 | SHA-256 hash of the microcode |

This structure reflects the different identification method used for Freescale microcodes, which are primarily identified by name and SoC model rather than a CPUID value.

Sources: [MCE.py:1065-1066]()

## Command Line Operations

MCExtractor supports various operations for VIA and Freescale microcodes:

1. **Information Display**: Using the `-info` parameter displays detailed information about the microcode headers.
2. **Database Addition**: The `-add` parameter adds microcodes to the database if they are new or unique.
3. **File Renaming**: The `-dbn` parameter renames the microcode file based on its database identification.
4. **Repository Building**: The `-repo` parameter builds organized repositories of microcodes.
5. **Searching**: The `-search` parameter allows searching for VIA microcodes by CPUID and Freescale microcodes by model number.

## Example Identification Patterns

### VIA Signature Examples

VIA microcodes in the wild can have various signature patterns in their name field, for example:

- VIA cpu307BF_ver00000000_sig[00720E]
- VIA cpu10690_ver00000001_sig[BJ_10690_020]
- VIA cpu006FE_ver00000001_sig[6FE_BJ0210]
- VIA cpu40672_ver00000000_sig[4672302A]

The signature strings are extracted from the name field of the VIA header and can provide additional identification information beyond the CPUID.

Sources: [Changelog.txt:1996-2003](), [Changelog.txt:2194-2199](), [Changelog.txt:2296-2299]()

### Freescale Example

Freescale microcodes are less common in the wild and don't appear frequently in the changelog. They are primarily identified by their SoC model number and version information rather than a CPUID-style identifier.

## Summary

VIA and Freescale microcode processing in MCExtractor provides support for these less common but still important processor types. The unique header structures and identification methods are accommodated by specialized processing code, allowing MCExtractor to detect, validate, and manage these microcodes alongside the more common Intel and AMD variants.

The distinct processing paths and database structures ensure that the unique characteristics of each vendor's microcode format are properly handled while still providing a consistent user experience across all supported microcode types.

---

# Page: Command Line Interface

# Command Line Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Changelog.txt](Changelog.txt)
- [MCE.py](MCE.py)
- [README.md](README.md)

</details>



This document describes the command line parameters available in MCExtractor, their usage, and how they affect the tool's behavior. MCExtractor's command line interface allows users to control extraction, analysis, validation, comparison, and repository building functionality from the command prompt or through scripts.

For information on system architecture and database structure, see [System Architecture](#2) and [Database Structure](#2.1).

## Basic Usage

The basic syntax for using MCExtractor is:

```
MCE.py [FilePath] {Options}
```

Where:
- `[FilePath]` is the path to a file or directory to process
- `{Options}` are command line parameters that modify the tool's behavior

For example, to analyze a single firmware file:

```
MCE.py firmware.bin
```

To process multiple files, you can either provide multiple file paths or use the `-mass` parameter to scan an entire directory recursively.

## Command Line Parameters Overview

MCExtractor supports various parameters that can be combined to customize its operation:

```mermaid
mindmap
    root(["MCE.py Command Parameters"])
        Help
            "-?"["Display help & usage"]
        User Interface
            "-skip"["Skip welcome screen"]
            "-exit"["Skip exit prompt"]
            "-duc"["Disable update check"]
        Input Processing
            "-mass"["Scan directory recursively"]
            "-info"["Show microcode structure"]
        Database Operations
            "-add"["Add to database"]
            "-dbn"["Rename by DB name"]
            "-search"["Search by CPUID"]
            "-last"["Show latest status"]
        Output Operations
            "-repo"["Build repositories"]
            "-blob"["Build/extract MCB"]
```

Sources: [MCE.py:74-95](), [README.md:57-71]()

## Parameter Details

### Help and Display Options

#### `-?`
Displays a help message showing all available command line parameters and their descriptions, then exits.

Example:
```
MCE.py -?
```

#### `-skip`
Skips the welcome screen and options menu, allowing for faster processing in scripts or batch operations.

#### `-exit`
Skips the "Press enter to exit" prompt that appears when processing completes. This is particularly useful for automated scripts.

#### `-duc` (Disable Update Check)
Disables the automatic check for MCE and database updates. Useful in offline environments or to speed up execution.

Sources: [MCE.py:96-130](), [MCE.py:74-95]()

### Input Processing Options

#### `-mass`
Scans all files in a specified directory recursively. This enables batch processing of large firmware collections.

Example:
```
MCE.py C:\firmware\ -mass
```

#### `-info`
Displays detailed information about the microcode structure, including headers and technical details. This is especially valuable for researchers examining microcode structures.

Example:
```
MCE.py microcode.bin -info
```

Sources: [MCE.py:1000-1004](), [MCE.py:1007-1015]()

### Database Operations

#### `-add`
Adds the input microcode to the database if it's new. This helps maintain an up-to-date database of microcodes.

Example:
```
MCE.py new_microcode.bin -add
```

#### `-dbn` (Database Name)
Renames the input file based on its unique database name. This ensures consistent naming across your microcode collection.

Example:
```
MCE.py microcode.bin -dbn
```

#### `-search`
Searches for microcodes based on CPUID. After providing this parameter, you'll be prompted to enter search criteria.

Example:
```
MCE.py -search
```

#### `-last`
Shows the "Latest" status of microcodes based on user input, helping identify the most recent version.

Example:
```
MCE.py microcode.bin -last
```

Sources: [MCE.py:787-793](), [MCE.py:918-939](), [MCE.py:941-959]()

### Output Operations

#### `-repo` (Repository)
Builds microcode repositories from the input files, organizing microcodes in a structured manner.

Example:
```
MCE.py microcode.bin -repo
```

#### `-blob` (Microcode Blob)
Builds or extracts a Microcode Blob (MCB), which combines multiple microcode binaries into a single file for easier distribution.

Example:
```
MCE.py intel_microcode1.bin intel_microcode2.bin -blob
```

Sources: [MCE.py:631-686](), [MCE.py:961-965](), [README.md:72-79]()

## Parameter Processing Flow

The following diagram illustrates how command-line parameters are processed and how they affect the program flow:

```mermaid
flowchart TD
    START(["Start"]) --> PARSE["Parse Command Line Parameters"]
    PARSE --> HELP{"Help requested?"}
    
    HELP -- "-?" --> SHOW_HELP["Display Help & Usage"]
    SHOW_HELP --> EXIT_EARLY(["Exit"])
    
    HELP -- "No" --> INTERFACE["Process UI Parameters\n(-skip, -exit, -duc)"]
    INTERFACE --> INPUT_FILES{"Input Type?"}
    
    INPUT_FILES -- "Single/Multiple Files" --> PROCESS_FILES["Process Input Files"]
    INPUT_FILES -- "-mass" --> SCAN_DIR["Recursively Scan Directory"]
    
    SCAN_DIR --> FILE_LOOP["Process Each File"]
    PROCESS_FILES --> FILE_LOOP
    
    FILE_LOOP --> EXTRACT["Extract Microcode"]
    
    EXTRACT --> SHOW_INFO{"Show Info?"}
    SHOW_INFO -- "-info" --> DISPLAY_STRUCTURE["Display Microcode Structure"]
    SHOW_INFO -- "No" --> SKIP_INFO["Skip Structure Display"]
    
    DISPLAY_STRUCTURE --> DB_OPS["Process Database Operations"]
    SKIP_INFO --> DB_OPS
    
    DB_OPS --> ADD{"Add to DB?"}
    ADD -- "-add" --> ADD_TO_DB["Add to Database"]
    ADD -- "No" --> RENAME{"Rename File?"}
    
    ADD_TO_DB --> RENAME
    
    RENAME -- "-dbn" --> RENAME_FILE["Rename by DB Name"]
    RENAME -- "No" --> OUTPUT_OPS["Process Output Operations"]
    
    RENAME_FILE --> OUTPUT_OPS
    
    OUTPUT_OPS --> REPO{"Build Repo?"}
    REPO -- "-repo" --> BUILD_REPO["Build Repository"]
    REPO -- "No" --> BLOB{"Build/Extract Blob?"}
    
    BUILD_REPO --> BLOB
    
    BLOB -- "-blob" --> PROCESS_BLOB["Build or Extract MCB"]
    BLOB -- "No" --> NEXT_FILE{"More Files?"}
    
    PROCESS_BLOB --> NEXT_FILE
    
    NEXT_FILE -- "Yes" --> FILE_LOOP
    NEXT_FILE -- "No" --> CLEANUP["Cleanup Operations"]
    
    CLEANUP --> EXIT_CHECK{"Skip Exit Prompt?"}
    EXIT_CHECK -- "-exit" --> EXIT(["Exit"])
    EXIT_CHECK -- "No" --> WAIT["Wait for User Input"]
    WAIT --> EXIT
```

Sources: [MCE.py:74-95](), [MCE.py:688-712](), [MCE.py:979-1015]()

## Parameter Interaction with Core Components

The following diagram shows how command line parameters interact with MCExtractor's core components:

```mermaid
graph TD
    User(["User"]) -->|"Input Files & Parameters"| MCEpy["MCE.py (Main Script)"]
    MCEpy <-->|"Store/Query"| MCEDB[("MCE.db Database")]
    MCEpy -->|"Write Changes"| Changelog["Changelog.txt"]
    
    subgraph "Command Parameters"
        Help["-? (Help & Usage)"]
        UI_Params["User Interface\n-skip, -exit, -duc"]
        Input_Params["Input Processing\n-mass, -info"]
        DB_Params["Database Operations\n-add, -dbn, -search, -last"]
        Output_Params["Output Operations\n-repo, -blob"]
    end
    
    Help --> MCEpy
    UI_Params --> MCEpy
    Input_Params --> MCEpy
    DB_Params --> MCEpy
    Output_Params --> MCEpy
    
    subgraph "Core Components"
        Parser["Microcode Parser"]
        DBManager["Database Manager"]
        RepoBuilder["Repository Builder"]
        BlobHandler["MCB Handler"]
        UpdateChecker["Update Checker"]
    end
    
    MCEpy --> Parser
    MCEpy --> DBManager
    MCEpy --> RepoBuilder
    MCEpy --> BlobHandler
    MCEpy --> UpdateChecker
    
    DBManager <--> MCEDB
    
    subgraph "Outputs"
        Terminal["Terminal Output"]
        ExtractedFiles["Extracted Microcodes"]
        MCBFile["Microcode Blob (MCB)"]
        Repositories["Microcode Repositories"]
    end
    
    MCEpy --> Terminal
    Parser --> ExtractedFiles
    BlobHandler --> MCBFile
    RepoBuilder --> Repositories
```

Sources: [MCE.py:96-130](), [MCE.py:619-686](), [MCE.py:961-965]()

## Command Line Examples

### Basic Extraction

Extract and analyze microcodes from a single file:
```
MCE.py firmware.bin
```

### Batch Processing

Process all files in a directory recursively:
```
MCE.py C:\firmware_folder -mass
```

### Adding to Database

Extract microcodes and add new ones to the database:
```
MCE.py firmware.bin -add
```

### Building a Repository

Extract microcodes and build organized repositories:
```
MCE.py firmware.bin -repo
```

### Creating a Microcode Blob

Combine multiple microcode files into a single MCB file:
```
MCE.py intel_cpu1.bin intel_cpu2.bin intel_cpu3.bin -blob
```

### Extracting from a Microcode Blob

Extract the latest compatible microcode from an MCB file:
```
MCE.py user_microcode.bin -blob -search
```

### Automated Scripting

For automated scripts without user interaction:
```
MCE.py firmware.bin -skip -exit -add -dbn
```

### Viewing Detailed Structure

Display detailed microcode header information:
```
MCE.py microcode.bin -info
```

### Searching for Specific CPUIDs

Search the database for microcodes matching a specific CPUID:
```
MCE.py -search
```

## Parameter Combinations

Some parameters are particularly useful when combined:

| Combination | Description |
|-------------|-------------|
| `-skip -exit` | Non-interactive mode, useful for scripts |
| `-add -dbn` | Add to database and rename files in one operation |
| `-mass -repo` | Build repositories from all files in a directory |
| `-blob -search` | Extract the appropriate microcode from a blob |
| `-info -add` | Examine structure and add to database |

## Behind the Scenes: Parameter Handling

MCExtractor processes command line parameters through the `MCE_Param` class [MCE.py:97-130](), which parses input arguments and sets the appropriate flags for the main program to use.

Special dependencies are checked at startup [MCE.py:47-53](), ensuring that required Python modules like `colorama` and `pltable` are installed before attempting to use the command line interface.

Sources: [MCE.py:97-130](), [MCE.py:47-53]()

---

# Page: Repository Management

# Repository Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Changelog.txt](Changelog.txt)
- [MCE.py](MCE.py)
- [README.md](README.md)

</details>



## Purpose and Scope

This page documents the Repository Management functionality in MCExtractor, which enables users to build and maintain organized collections of microcode binaries for Intel, AMD, VIA, and Freescale processors. Repository Management creates structured directories with standardized file naming conventions to facilitate microcode management and retrieval.

This document focuses specifically on how repositories are created, organized, and maintained using the `-repo` parameter. For information about creating combined microcode files, see [Microcode Blob Format](#2.2).

Sources: [MCE.py:97-127](), [README.md:70-71]()

## Repository Structure

When using the `-repo` parameter, MCExtractor automatically creates vendor-specific repository directories within the main MCExtractor directory. Each vendor's microcodes are stored in their respective directories with standardized filenames.

### Repository Directory Hierarchy

```mermaid
graph TD
    MCE["MCExtractor Directory (mce_dir)"]
    RepoIntel["Repo_Intel Directory"]
    RepoAMD["Repo_AMD Directory"]
    RepoVIA["Repo_VIA Directory"]
    RepoFSL["Repo_Freescale Directory"]
    
    MCE --- RepoIntel
    MCE --- RepoAMD
    MCE --- RepoVIA
    MCE --- RepoFSL
    
    RepoIntel --- IntelMC1["cpuC0652_plat82_ver00000118_2025-03-20_PRD_3C03A576.bin"]
    RepoIntel --- IntelMC2["cpuA06D1_plat95_ver010003A5_2025-03-05_PRD_5B08C13C.bin"]
    
    RepoAMD --- AMDMC1["cpu00B40F40_ver0B404032_2025-02-21_D1FBED27.bin"]
    RepoAMD --- AMDMC2["cpu00A90F00_ver0A90000B_2024-11-22_B12FA662.bin"]
    
    RepoVIA --- VIAMC["cpu40670_ver00000000_sig[46700010]_2011-08-09_000CC8E3.bin"]
    
    RepoFSL --- FSLMC["Freescale Microcode Files"]
```

Sources: [MCE.py:962-965](), [Changelog.txt:3-26]()

## Repository Building Implementation

The repository building functionality is implemented through the `build_mc_repo()` function in MCE.py. This function is called when MCExtractor processes a microcode file with the `-repo` parameter set.

### Repository Building Process

```mermaid
sequenceDiagram
    participant User
    participant MCE as "MCExtractor (MCE.py)"
    participant BuildRepo as "build_mc_repo(vendor, mc_name)"
    participant FileSystem as "File System"
    
    User->>MCE: Run with -repo parameter
    Note over MCE: param.build_repo = True
    MCE->>MCE: Process input files
    MCE->>MCE: Extract microcode metadata
    MCE->>MCE: Generate standardized name (mc_name)
    MCE->>BuildRepo: Call with vendor and mc_name
    BuildRepo->>FileSystem: repo_dir = os.path.join(mce_dir, 'Repo_%s' % vendor, '')
    BuildRepo->>FileSystem: if not os.path.isdir(repo_dir): os.mkdir(repo_dir)
    BuildRepo->>FileSystem: shutil.copyfile(in_file, repo_dir + mc_name + '.bin')
    MCE->>User: Display results
```

The `build_mc_repo()` function performs these key operations:
1. Creates a vendor-specific repository directory if it doesn't exist
2. Copies the microcode file to that directory with a standardized name

Sources: [MCE.py:962-965]()

## Standardized Naming Conventions

MCExtractor uses vendor-specific naming conventions for microcode files in repositories. These naming schemes incorporate key metadata that allows for easy identification and version tracking.

### Intel Microcode Naming

Intel microcode files follow this pattern:
```
cpuXXXXX_platXX_verXXXXXXXX_YYYY-MM-DD_TYPE_CHECKSUM.bin
```

| Component | Description | Example |
|-----------|-------------|---------|
| cpu | CPUID | C0652 |
| plat | Platform IDs | 82 |
| ver | Version | 00000118 |
| Date | Date (Year-Month-Day) | 2025-03-20 |
| TYPE | Production (PRD) or Pre-production (PRE) | PRD |
| CHECKSUM | File checksum | 3C03A576 |

Example: `cpuC0652_plat82_ver00000118_2025-03-20_PRD_3C03A576.bin`

Sources: [Changelog.txt:3-18]()

### AMD Microcode Naming

AMD microcode files follow this pattern:
```
cpuXXXXXXXX_verXXXXXXXX_YYYY-MM-DD_CHECKSUM.bin
```

| Component | Description | Example |
|-----------|-------------|---------|
| cpu | CPUID | 00B40F40 |
| ver | Version | 0B404032 |
| Date | Date (Year-Month-Day) | 2025-02-21 |
| CHECKSUM | File checksum | D1FBED27 |

Example: `cpu00B40F40_ver0B404032_2025-02-21_D1FBED27.bin`

Sources: [Changelog.txt:19-26]()

### VIA Microcode Naming

VIA microcode files follow this pattern:
```
cpuXXXXX_verXXXXXXXX_sigXXXXXXXX_YYYY-MM-DD_CHECKSUM.bin
```

| Component | Description | Example |
|-----------|-------------|---------|
| cpu | CPUID | 40670 |
| ver | Version | 00000000 |
| sig | Signature | [46700010] |
| Date | Date (Year-Month-Day) | 2011-08-09 |
| CHECKSUM | File checksum | 000CC8E3 |

Example: `cpu40670_ver00000000_sig[46700010]_2011-08-09_000CC8E3.bin`

Sources: [Changelog.txt:1382]()

### Freescale Microcode Naming

Freescale microcode files follow a pattern based on their unique metadata:
```
nameXXXX_modXXXX_majXX_minXX_CHECKSUM.bin
```

| Component | Description | Example |
|-----------|-------------|---------|
| name | Processor name | P2020 |
| mod | Model number | 2060 |
| maj | Major version | 01 |
| min | Minor version | 00 |
| CHECKSUM | File checksum | A34F8742 |

## Using Repository Management

To build microcode repositories using MCExtractor, follow these steps:

1. Run MCExtractor with the `-repo` parameter:
   ```
   python MCE.py [path/to/input/files] -repo
   ```

2. MCExtractor will process the input files, extract the microcode metadata, and create repositories with properly named files.

3. The repositories are created in the MCExtractor directory, organized by vendor.

You can combine the `-repo` parameter with other parameters for enhanced functionality:
- `-repo -add`: Build repositories and add new microcodes to the database
- `-repo -info`: Build repositories and display detailed microcode information
- `-repo -dbn`: Build repositories and rename input files based on DB naming conventions

Sources: [MCE.py:97-129](), [README.md:70-71]()

## Repository Management Workflow

The following diagram illustrates the complete workflow of repository management in MCExtractor:

```mermaid
graph TD
    A["Start MCExtractor with -repo"] --> B["Parse input files"]
    B --> C["Extract microcode metadata"]
    C --> D["For each microcode"]
    D --> E["Identify vendor (Intel/AMD/VIA/FSL)"]
    E --> F["Generate standardized filename"]
    F --> G["Create vendor repository if needed"]
    G --> H["Save microcode to repository"]
    H --> I{{"More microcodes?"}}
    I -- Yes --> D
    I -- No --> J["Complete - repositories created"]

    subgraph "build_mc_repo Function"
        G
        H
    end
```

Sources: [MCE.py:962-965]()

## Relationship to Microcode Database

The repository management feature works hand-in-hand with MCExtractor's database functionality. The database (MCE.db) maintains information about known microcodes, which helps in:

1. Identifying microcodes when building repositories
2. Determining the correct naming scheme based on vendor and metadata
3. Checking if a microcode is the latest version

When using the `-repo` parameter with `-add`, any new microcodes found will be added to the database, helping to keep both your repositories and the database up-to-date.

```mermaid
graph LR
    Input["Input Files"] --> MCE["MCExtractor"]
    MCE <--> DB[(MCE.db Database)]
    MCE --> Repo["Repository Directories"]
    
    subgraph "Repository Management"
        Repo
    end
    
    subgraph "Database Integration"
        DB
    end
```

Sources: [MCE.py:1041-1066](), [README.md:40-42]()

## Best Practices for Repository Management

1. **Regular Updates**: Periodically check for new microcode releases and update repositories.
2. **Version Control**: Consider using a version control system (e.g., Git) to track changes in your repositories.
3. **Backup**: Regularly back up repository directories to prevent data loss.
4. **Organization**: Maintain the vendor-specific directory structure for easier navigation.
5. **Integration**: Use the `-search` parameter to easily find specific microcodes in your repositories.
6. **Validation**: Use the `-last` parameter to check if your repository contains the latest known microcode versions.

Sources: [README.md:42-46]()

## Repository Management vs. Microcode Blob

MCExtractor offers two ways to organize microcodes: Repository Management and Microcode Blob.

| Feature | Repository Management | Microcode Blob |
|---------|----------------------|---------------|
| Command | `-repo` | `-blob` |
| Storage | Individual files in directories | Single combined file |
| Organization | By vendor | Intel or AMD only |
| Access | Direct file access | Requires extraction |
| Use Case | Organized collection and management | Compact storage and distribution |

For applications requiring individual file access and clear organization, Repository Management is recommended. For compactness and portability, the Microcode Blob format may be preferable.

Sources: [MCE.py:97-127](), [README.md:70-75]()

---

# Page: Update System

# Update System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Changelog.txt](Changelog.txt)
- [MCE.py](MCE.py)

</details>



This page documents how MCExtractor (MCE) checks for and applies updates to both itself and its database. The update system ensures users always have access to the latest features and microcode definitions, which are crucial for accurate microcode analysis and extraction.

## Overview

MCExtractor's update system works by automatically checking for new versions of both the application and its database from the GitHub repository. This check runs in the background when the tool starts, allowing users to continue their work uninterrupted while the system determines if updates are available.

```mermaid
flowchart TD
    Start["Program Start"] --> InitThread["Initialize Update Thread"]
    InitThread --> CheckDisabled{"Check if\nupdate disabled\n(-duc flag)"}
    CheckDisabled -->|No| StartThread["Start Background Thread\nfor Update Check"]
    CheckDisabled -->|Yes| SkipUpdate["Skip Update Check"]
    StartThread --> ContinueProgram["Continue Program Execution"]
    ContinueProgram --> ProgramEnd["Program End"]
    ProgramEnd --> CheckThread{"Is Thread\nComplete?"}
    CheckThread -->|Yes| DisplayResult["Display Update\nCheck Results"]
    CheckThread -->|No| NoDisplay["No Message\nDisplayed"]
    DisplayResult --> Exit["Exit Program"]
    NoDisplay --> Exit
    SkipUpdate --> ContinueProgram
```

Sources: [MCE.py:1031-1033](), [MCE.py:689-692](), [MCE.py:807-847]()

## Update Check Process

The update system performs the following steps to check for updates:

1. Retrieves the latest MCE.py file from GitHub
2. Extracts the version number from the downloaded file
3. Compares it with the current version
4. Downloads the latest MCE.db database file
5. Creates a temporary local copy to check its integrity
6. Compares the database revision with the current local database
7. Generates an appropriate update message if newer versions are available

```mermaid
flowchart TD
    Start["Begin Update Check"] --> FetchMCE["Fetch Latest MCE.py\nfrom GitHub"]
    FetchMCE --> ExtractVer["Extract Version Number"]
    ExtractVer --> CompareVer["Compare with Current Version"]
    CompareVer --> FetchDB["Fetch Latest MCE.db\nfrom GitHub"]
    FetchDB --> CreateTemp["Create Temporary DB Copy"]
    CreateTemp --> CheckDB["Check DB Integrity"]
    CheckDB --> ExtractRev["Extract DB Revision"]
    ExtractRev --> CompareRev["Compare with Current Revision"]
    CompareRev --> BuildMsg["Build Update Message"]
    BuildMsg --> ReturnResult["Return Result"]
```

Sources: [MCE.py:807-847]()

### Version Comparison Logic

The update system uses semantic versioning (X.Y.Z) to determine if an update is available. The comparison logic checks major, minor, and patch versions in sequence.

```mermaid
flowchart TD
    Start["Version Comparison"] --> CompareMajor{"Is Current Major >\nGitHub Major?"}
    CompareMajor -->|Yes| NoUpdate["No Update Needed"]
    CompareMajor -->|No| CheckMajorEqual{"Is Current Major =\nGitHub Major?"}
    CheckMajorEqual -->|No| UpdateNeeded["Update Needed"]
    CheckMajorEqual -->|Yes| CompareMinor{"Is Current Minor >\nGitHub Minor?"}
    CompareMinor -->|Yes| NoUpdate
    CompareMinor -->|No| CheckMinorEqual{"Is Current Minor =\nGitHub Minor?"}
    CheckMinorEqual -->|No| UpdateNeeded
    CheckMinorEqual -->|Yes| ComparePatch{"Is Current Patch >=\nGitHub Patch?"}
    ComparePatch -->|Yes| NoUpdate
    ComparePatch -->|No| UpdateNeeded
```

Sources: [MCE.py:848-855]()

## Database Compatibility Check

When MCExtractor starts, it also checks if the local database is compatible with the current version of the application. This ensures that the database structure and content align with the application's expectations.

```mermaid
flowchart TD
    Start["Program Start"] --> CheckDBExists{"Does MCE.db\nExist?"}
    CheckDBExists -->|No| ErrorMsg["Display Error:\nDatabase Missing"]
    CheckDBExists -->|Yes| ConnectDB["Connect to Database"]
    ConnectDB --> ValidateHealth["Validate DB Health"]
    ValidateHealth --> CheckEmpty{"Is DB Empty?"}
    CheckEmpty -->|Yes| InitializeDB["Initialize DB Tables"]
    CheckEmpty -->|No| Continue1["Continue"]
    InitializeDB --> Continue1
    Continue1 --> CheckCompatibility{"Check MCE-DB\nCompatibility"}
    CheckCompatibility -->|Compatible| Continue2["Continue Program"]
    CheckCompatibility -->|Not Compatible| DisplayError["Display Error:\nIncompatible Version"]
```

Sources: [MCE.py:1042-1086]()

## Multithreaded Update Process

The update check runs in a separate thread, allowing the main program to continue execution without waiting for network operations to complete.

```mermaid
sequenceDiagram
    participant M as "Main Thread"
    participant U as "Update Thread"
    participant G as "GitHub Repository"
    
    M->>M: Initialize Program
    M->>U: Create Thread with mce_upd_check
    M->>U: Start Thread (if not disabled)
    M->>M: Continue Program Execution
    
    U->>G: Request Latest MCE.py
    G-->>U: Return MCE.py
    U->>U: Extract Version Number
    
    U->>G: Request Latest MCE.db
    G-->>U: Return MCE.db
    U->>U: Create Temporary DB
    U->>U: Extract DB Revision
    U->>U: Compare Versions
    U->>U: Store Result
    
    M->>M: Complete Program Tasks
    M->>U: Check if Thread Complete
    U-->>M: Return Update Status (if complete)
    M->>M: Display Update Message (if available)
    M->>M: Exit Program
```

Sources: [MCE.py:131-140](), [MCE.py:1031-1033](), [MCE.py:689-692]()

## Code Implementation

### Thread Implementation

MCExtractor uses a custom thread class `Thread_With_Result` to capture the result of the update check operation:

```python
class Thread_With_Result(threading.Thread):
    def __init__(self, group=None, target=None, name=None, args=(), kwargs=None, *, daemon=None):
        self.result = None
        if kwargs is None: kwargs = {}

        def function():
            self.result = target(*args, **kwargs)

        super().__init__(group=group, target=function, name=name, daemon=daemon)
```

This allows the main thread to access the result of the update check when the program is about to exit.

Sources: [MCE.py:131-140]()

### Update Parameters

The update system can be disabled using the `-duc` command line parameter (Disable Update Check). This parameter is processed by the `MCE_Param` class:

```python
class MCE_Param:
    def __init__(self, source):
        # ... other parameters ...
        self.upd_dis = False
        # ... parameter processing ...
        if '-duc' in source: self.upd_dis = True
```

When this parameter is provided, the update thread is not started.

Sources: [MCE.py:97-127]()

### Update Check Function

The main update check function `mce_upd_check` performs the following operations:

1. Fetches the latest MCE.py from GitHub
2. Extracts the version number
3. Compares it with the current version
4. Downloads the latest MCE.db
5. Creates a temporary database file
6. Extracts the database revision
7. Compares it with the current revision
8. Returns an appropriate message if updates are available

Sources: [MCE.py:807-847]()

### Version Comparison

The version comparison function `mce_is_latest` determines if an update is needed:

```python
def mce_is_latest(ver_before, ver_after):
    # ver_before/ver_after = [X.X.X]
    
    if int(ver_before[0]) > int(ver_after[0]) or (int(ver_before[0]) == int(ver_after[0]) and (int(ver_before[1]) > int(ver_after[1])
    or (int(ver_before[1]) == int(ver_after[1]) and int(ver_before[2]) >= int(ver_after[2])))) :
        return True
    
    return False
```

This function returns `True` if no update is needed and `False` if an update is available.

Sources: [MCE.py:848-855]()

## Update System Integration

The update system is integrated into the program's startup and shutdown processes:

### Startup Integration

```mermaid
flowchart TD
    Start["Program Start"] --> GetParams["Get Command Line Parameters"]
    GetParams --> InitializeThread["Initialize Update Thread"]
    InitializeThread --> CheckDUC{"Is -duc\nParameter Set?"}
    CheckDUC -->|No| StartThread["Start Update Thread"]
    CheckDUC -->|Yes| SkipThread["Skip Update Check"]
    StartThread --> MainProgram["Continue to Main Program"]
    SkipThread --> MainProgram
```

Sources: [MCE.py:1031-1033]()

### Shutdown Integration

```mermaid
flowchart TD
    ShutdownStart["Program Shutdown Initiated"] --> ThreadCheck{"Is Update Thread\nComplete?"}
    ThreadCheck -->|Yes| ResultCheck{"Is Result\nAvailable?"}
    ThreadCheck -->|No| SkipDisplay["Skip Result Display"]
    ResultCheck -->|Yes| DisplayUpdate["Display Update Message"]
    ResultCheck -->|No| SkipDisplay
    DisplayUpdate --> CleanupTemp["Clean Temporary Files"]
    SkipDisplay --> CleanupTemp
    CleanupTemp --> CloseDB["Close Database Connection"]
    CloseDB --> Exit["Exit Program"]
```

Sources: [MCE.py:688-712]()

## User Experience

When an update is available, the user will see a message like this at the end of program execution:

For application updates:
```
Warning: Outdated MC Extractor (v1.101.0 --> v1.102.0)!
         Download the latest from https://github.com/platomav/MCExtractor/
```

For database updates:
```
Warning: Outdated Database (r330 --> r331)!
         Download the latest from https://github.com/platomav/MCExtractor/
```

Or for both:
```
Warning: Outdated MC Extractor (v1.101.0 --> v1.102.0) & Database (r330 --> r331)!
         Download the latest from https://github.com/platomav/MCExtractor/
```

Sources: [MCE.py:840-842]()

## Summary

The MCExtractor Update System provides a user-friendly way to alert users about new versions of both the application and its database. By running the update check in a background thread, the system avoids disrupting the user's workflow while still ensuring they are informed about available updates. The update check is performed against the official GitHub repository, allowing users to easily find and download the latest versions.

---

# Page: Version History

# Version History

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Changelog.txt](Changelog.txt)

</details>



## Purpose and Scope

This document provides a chronological analysis of MCExtractor's codebase evolution across major versions. It tracks how the software architecture, parsing algorithms, database schema, and command-line interface have evolved to support additional microcode formats and capabilities. This page complements the [System Architecture](#2) overview by showing the historical progression of the system's components. For information about the current command-line usage, see [Command Line Interface](#4).

## Release Timeline

The following timeline illustrates the major versions of MCExtractor and their key implementations:

```mermaid
timeline
    title MCExtractor Codebase Evolution Timeline
    v1.0.0 : Initial Release
           : Basic MC Extraction Functions
    v1.7.0 : Implemented -dbname parameter
           : Implemented -verbose parameter
    v1.12.0 : Implemented -search parameter
            : Implemented -add parameter
    v1.24.0 : Implemented -last parameter
    v1.30.0 : Added Intel Container parsing
    v1.34.0 : Implemented MCE Microcode Blob (MCB) handler
    v1.44.0 : Added UEFI BIOS Updater integration
    v1.70.0 : Implemented automatic update checking
            : Deprecated -updchk parameter
    v1.90.0 : Added Intel In-Field Scan pattern recognition
            : Extended database schema with Metadata & Minimum Version
    v1.92.1 : Implemented AMD AM5 header structure definitions
    v1.101.0 : Added automatic data size detection for AMD AM5
```

Sources: Based on the provided System Evolution Timeline diagram

## Command-Line Interface Development

The MCE.py command parser has been continuously enhanced to provide additional functionality:

```mermaid
graph TD
    subgraph "MCE.py Command Parameter Evolution"
        BasicCLI["v1.0.0: Basic CLI Parser"]
        
        DBNameParam["v1.7.0: parse_args() + -dbname
        - db_name_parameter → rename_files_from_db()"]
        
        VerboseParam["v1.7.0: parse_args() + -verbose
        - verbose_parameter → detailed_output()"]
        
        SearchParam["v1.12.0: parse_args() + -search
        - search_parameter → search_db_by_cpuid()"]
        
        AddParam["v1.12.0: parse_args() + -add
        - add_parameter → add_microcode_to_db()"]
        
        LastParam["v1.24.0: parse_args() + -last
        - last_parameter → check_latest_versions()"]
        
        AutoUpdate["v1.70.0: Auto Update
        - check_for_updates() implementation
        - Deprecated -updchk parameter"]
    end
    
    BasicCLI --> DBNameParam
    BasicCLI --> VerboseParam
    DBNameParam --> SearchParam
    VerboseParam --> AddParam
    SearchParam --> LastParam
    AddParam --> LastParam
    LastParam --> AutoUpdate
```

Sources: Based on the Command Line Interface mindmap in the provided diagrams

Key command-line parameter implementations:
- v1.7.0: `-dbname` parameter added to the argument parser for database-based file renaming
- v1.7.0: `-verbose` parameter for controlling output detail level
- v1.12.0: `-search` parameter for database querying by CPUID
- v1.12.0: `-add` parameter for database record addition
- v1.24.0: `-last` parameter for version comparison
- v1.70.0: Automatic update checking implementation, replacing the manual `-updchk` parameter

For complete documentation of the current command-line interface, see [Command Line Interface](#4).

## Microcode Parser Evolution

The microcode parsing subsystem has evolved to support additional formats and enhance detection capabilities:

```mermaid
graph TD
    subgraph "Microcode Parser Module Evolution"
        CoreParser["v1.0.0: MCParser Base Implementation
        - Pattern matching for Intel/AMD/VIA/FSL
        - Basic header parsing
        - Checksum validation"]
        
        IntelContainer["v1.30.0: Intel Container Support
        - Enhanced IntelParser class
        - Container format recognition
        - Extraction methods"]
        
        MCBHandler["v1.34.0: Microcode Blob Handler
        - MCB format implementation
        - BlobHandler class
        - create_blob() & extract_blob() methods"]
        
        UEFIIntegration["v1.44.0: UEFI Integration
        - Interfaces with UEFI BIOS Updater
        - Extract & inject capabilities"]
        
        InFieldParser["v1.90.0: Intel In-Field Support
        - In-Field pattern recognition
        - Metadata parsing
        - Minimum version extraction"]
        
        AM5Support["v1.92.1: AMD AM5 Headers
        - AM5 header structure definitions
        - Extended AMDParser class"]
        
        AM5Detection["v1.101.0: AMD AM5 Auto-Detection
        - Data size detection algorithm
        - Dynamic sizing for AM5 microcode"]
    end
    
    CoreParser --> IntelContainer
    IntelContainer --> MCBHandler
    MCBHandler --> UEFIIntegration
    UEFIIntegration --> InFieldParser
    InFieldParser --> AM5Support
    AM5Support --> AM5Detection
```

Sources: Based on the Microcode Processing Workflow flowchart and Vendor-Specific Parsers section in the system architecture diagram

Notable parser enhancements:
- v1.30.0: Extended the Intel parser to support container formats
- v1.34.0: Implemented the BlobHandler class for MCB format creation and extraction
- v1.90.0: Added pattern recognition for Intel In-Field Scan microcode
- v1.92.1: Extended the AMD parser with AM5 header structure definitions
- v1.101.0: Implemented automatic data size detection algorithm for AMD AM5 microcode

## Database Schema Evolution

The MCE.db database schema has been extended to accommodate new microcode attributes:

```mermaid
graph TD
    subgraph "Database Schema Evolution"
        InitialSchema["Initial Schema
        - Intel, AMD, VIA, FSL tables
        - Basic microcode attributes"]
        
        IntelMetadata["v1.90.0: Intel Schema Extension
        - Added 'metadata' field
        - Added 'minimum' version field
        - Enhanced version tracking"]
        
        AM5Schema["v1.92.1: AMD Schema Update
        - AM5 header structure support
        - Additional platform identifiers"]
    end
    
    InitialSchema --> IntelMetadata
    IntelMetadata --> AM5Schema
```

Sources: Based on the Database Structure ER diagram in the provided material

Major database schema enhancements:
- v1.90.0: Extended the Intel table with metadata and minimum version fields
- v1.92.1: Updated the AMD table to support AM5 header structures

For detailed information about the current database schema, see [Database Structure](#2.1).

## Microcode Blob Format Implementation

Version 1.34.0 introduced the Microcode Blob (MCB) format, a custom container for packaging multiple microcode binaries:

```mermaid
graph TD
    subgraph "MCB Implementation (v1.34.0)"
        MCBHeader["MCB Header Structure
        - 'MCB ' tag identifier
        - Header revision tracking
        - Vendor identification (Intel/AMD/VIA/FSL)
        - Global checksum algorithm"]
        
        LUT["Entry Look Up Table (LUT)
        - CPUID-indexed entries
        - Platform ID mapping 
        - Offset & size fields
        - Individual checksum fields"]
        
        BinStorage["Binary Storage System
        - Microcode alignment (typically 16-byte)
        - Sequential binary placement
        - End-of-file padding"]
        
        BlobHandler["BlobHandler Class
        - create_blob() method
        - extract_blob() method
        - validate_blob() method
        - get_blob_info() method"]
    end
    
    MCBHeader --> LUT
    LUT --> BinStorage
    MCBHeader --> BlobHandler
    LUT --> BlobHandler
    BinStorage --> BlobHandler
```

Sources: Based on the Microcode Blob (MCB) Structure diagram in the provided materials

The MCB format implemented in v1.34.0 includes:
- A header structure with the 'MCB ' tag identifier and version tracking
- An entry lookup table with CPUID-indexed entries for efficient microcode retrieval
- Binary storage system with proper alignment for the actual microcode data
- Handler class with methods for blob creation, extraction, validation, and information retrieval

The format allows for efficient packaging of multiple microcode binaries into a single file while maintaining quick access through the lookup table.

For detailed information about the current MCB format, see [Microcode Blob Format](#2.2).

## Functionality Evolution Summary

The table below summarizes key codebase enhancements across major releases:

| Version | Component | Implementation | Technical Details |
|---------|-----------|----------------|-------------------|
| v1.0.0  | Core Parser | Basic Extraction | Pattern matching algorithms for vendor-specific headers |
| v1.7.0  | Command Parser | Database Parameters | Added -dbname and -verbose to argument parser |
| v1.12.0 | Database Manager | Search & Add | Implemented database query and insertion methods |
| v1.24.0 | Version Tracker | Latest Status | Added version comparison algorithms |
| v1.30.0 | Intel Parser | Container Support | Enhanced pattern recognition for Intel containers |
| v1.34.0 | Blob Handler | MCB Format | Implemented custom binary packaging format |
| v1.44.0 | Integration | UEFI Support | Added interfaces with UEFI BIOS Updater |
| v1.70.0 | Update System | Auto-Update | Implemented automatic update checking mechanism |
| v1.90.0 | Intel Parser | In-Field Scan | Added support for In-Field microcode delivery format |
| v1.90.0 | Database Schema | Extended Fields | Added metadata and minimum version fields |
| v1.92.1 | AMD Parser | AM5 Support | Implemented header structure definitions for AM5 |
| v1.101.0 | AMD Parser | Size Detection | Added algorithm for automatic data size detection |

For more information about specific components:
- Microcode processing: [Microcode Processing](#3)
- Repository management: [Repository Management](#5)
- Update system: [Update System](#6)

---

# Page: Licensing and Contribution

# Licensing and Contribution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [README.md](README.md)

</details>



This document outlines the licensing terms under which MCExtractor is distributed and provides guidelines for those interested in contributing to the project. For information about the technical architecture of MCExtractor, see [System Architecture](#2).

## License Overview

MCExtractor is an open-source project distributed under a permissive BSD-style license with patent provisions. This section explains the key terms of the license and what they mean for users and contributors.

### License Terms

The MCExtractor project uses a BSD-style license with additional patent provisions. The key aspects of this license include:

- **Copyright Holder**: Plato Mavropoulos (2019-2025)
- **Redistribution Rights**: Users may redistribute and use MCExtractor in source and binary forms
- **Required Conditions**: 
  - Source code redistributions must retain the copyright notice, conditions list, and disclaimer
  - Binary redistributions must reproduce the copyright notice, conditions list, and disclaimer in documentation
- **Patent License**: Copyright holders grant recipients a patent license for patents that are necessarily infringed by their contributions
- **Disclaimer**: The software is provided "as is" with no warranties or guarantees

The full license text can be found in the LICENSE file at the project root.

Sources: [LICENSE:1-19]()

### License Implications

This licensing model means that:

1. You can freely use MCExtractor for personal or commercial purposes
2. You can modify the source code and redistribute your modifications
3. You must maintain the copyright notices and disclaimers
4. You receive some protection from patent claims related to the software

```mermaid
flowchart LR
    A["License Terms"] --> B["Use Rights"]
    A --> C["Modification Rights"]
    A --> D["Redistribution Requirements"]
    A --> E["Patent Provisions"]
    
    B --> B1["Personal Use"]
    B --> B2["Commercial Use"]
    
    C --> C1["Code Modifications"]
    C --> C2["Derivative Works"]
    
    D --> D1["Retain Copyright Notices"]
    D --> D2["Include Disclaimers"]
    
    E --> E1["Protection from\nContributor Patents"]
```

Sources: [LICENSE:3-15](), [README.md:38]()

## Contributing to MCExtractor

MCExtractor welcomes contributions from the community. This section outlines the general process and guidelines for contributing to the project.

### Contribution Process

The standard contribution workflow for MCExtractor follows common open-source practices:

1. **Fork the Repository**: Create your own fork of the [MCExtractor repository](https://github.com/platomav/MCExtractor)
2. **Make Changes**: Implement your changes or additions
3. **Test Thoroughly**: Ensure your changes work correctly
4. **Submit Pull Request**: Create a pull request to the main repository
5. **Code Review**: Await feedback and address any requested changes
6. **Merge**: Once approved, your changes will be merged into the main codebase

```mermaid
sequenceDiagram
    participant Contributor
    participant Fork as "Forked Repository"
    participant Main as "Main Repository"
    participant Maintainer
    
    Contributor->>Main: Fork repository
    Main->>Fork: Create fork
    Contributor->>Fork: Make changes
    Contributor->>Fork: Test changes
    Contributor->>Main: Submit pull request
    Maintainer->>Main: Review pull request
    alt Changes need improvement
        Maintainer->>Contributor: Request changes
        Contributor->>Fork: Address feedback
        Contributor->>Main: Update pull request
    else Changes approved
        Maintainer->>Main: Merge changes
    end
    Main->>Contributor: Contribution completed
```

Sources: Common open-source contribution practices

### Contribution Guidelines

While the repository does not contain explicit contribution guidelines, the following best practices are recommended:

1. **Code Style**: Follow the existing code style and conventions used in the project
2. **Documentation**: Include appropriate comments and documentation for new features
3. **Testing**: Thoroughly test your changes before submitting
4. **Commit Messages**: Write clear, descriptive commit messages
5. **Issue Tracking**: Reference relevant issues in your pull requests
6. **License Compliance**: Ensure your contributions comply with the project's license

### Reporting Issues

If you encounter issues with MCExtractor or have feature suggestions:

1. Check the [GitHub Issues](https://github.com/platomav/MCExtractor/issues) page to see if the issue has already been reported
2. If not, create a new issue with a clear description and reproduction steps
3. For discussions, consider using the [MC Extractor Discussion Topic](https://winraid.level1techs.com/t/mc-extractor-intel-amd-via-freescale-microcode-extraction-tool-discussion/31555) mentioned in the README

Sources: [README.md:6]()

## MCExtractor Database Contributions

MCExtractor relies on a database (MCE.db) that contains entries for known microcode binaries. Contributing to this database is particularly valuable to the project.

### Importance of Database Contributions

The database is crucial for MCExtractor's ability to:
1. Check if a microcode is up-to-date
2. Identify new microcode releases
3. Properly categorize microcodes by vendor and type

```mermaid
graph TD
    A["MCE.db Database"] --> B["Microcode Status\nChecking"]
    A --> C["New Microcode\nDetection"]
    A --> D["Microcode\nCategorization"]
    
    subgraph "Contribution Impact"
        B --> E["Improved\nAccuracy"]
        C --> F["Expanded\nCoverage"]
        D --> G["Better\nOrganization"]
    end
```

Sources: [README.md:40-42]()

### How to Contribute to the Database

If you discover a new microcode that is not in the database:

1. Use the `-add` parameter to add the microcode to your local database
2. Report the new microcode to the community through the [Intel, AMD, VIA & Freescale CPU Microcode Repositories Discussion](https://winraid.level1techs.com/t/intel-amd-via-freescale-cpu-microcode-repositories-discussion/32301) thread
3. Alternatively, consider contributing directly to the [CPU Microcodes repository](https://github.com/platomav/CPUMicrocodes) which serves as a collection point for microcode binaries

```mermaid
flowchart LR
    A["Discover New\nMicrocode"] --> B["Use -add\nParameter"]
    B --> C["Local Database\nUpdate"]
    A --> D["Report to\nCommunity"]
    D --> E["CPU Microcodes\nRepository"]
    D --> F["Discussion\nForum"]
    
    subgraph "MCExtractor System"
        C -.-> G["Future MCE.db\nReleases"]
    end
```

Sources: [README.md:65](), [README.md:42]()

## Intellectual Property Considerations

### Copyright

The MCExtractor tool is Copyright (c) 2019-2025 Plato Mavropoulos. When using, modifying, or redistributing MCExtractor, you must respect this copyright.

### Patents

The license includes specific provisions regarding patents:

1. **Patent Grant**: Contributors grant a patent license for patents they hold that are necessarily infringed by their contributions
2. **Scope Limitation**: The patent license applies only to the contribution alone or in combination with the work to which it was added
3. **No Implied Rights**: No other patent rights are granted beyond those explicitly stated

This provides some protection to users of MCExtractor from patent claims by contributors related to the contributed code.

Sources: [LICENSE:9-15]()

## License Compliance

### Requirements for Redistributors

If you redistribute MCExtractor, either in source or binary form, you must:

1. **For Source Code**:
   - Retain the original copyright notice
   - Retain the list of conditions
   - Retain the disclaimer

2. **For Binary Form**:
   - Reproduce the copyright notice in documentation
   - Reproduce the list of conditions in documentation
   - Reproduce the disclaimer in documentation

### Disclaimer of Warranty

It's important to note that MCExtractor comes with a standard disclaimer of warranty, stating that the software is provided "as is" without warranties of any kind. Users accept all risks associated with using the software.

This includes no warranties regarding:
- Merchantability
- Fitness for a particular purpose
- Non-infringement

Additionally, copyright holders and contributors are not liable for damages arising from the use of the software.

Sources: [LICENSE:17-19]()

## Related Resources

For more information on using MCExtractor, refer to these related wiki sections:

- [MCExtractor Overview](#1) - For an introduction to the tool and its features
- [Command Line Interface](#4) - For details on the command-line parameters, including those related to database management
- [Repository Management](#5) - For information on building microcode repositories
- [Version History](#7) - For a chronological record of the project's development