<!-- source: DeepWiki mcp.deepwiki.com · repo platomav/MCExtractor · page 1 MCExtractor Overview · fetched 2026-11-16 -->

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

