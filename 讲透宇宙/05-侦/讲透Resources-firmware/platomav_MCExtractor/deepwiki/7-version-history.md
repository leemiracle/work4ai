<!-- source: DeepWiki mcp.deepwiki.com · repo platomav/MCExtractor · page 7 Version History · fetched 2026-11-16 -->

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

