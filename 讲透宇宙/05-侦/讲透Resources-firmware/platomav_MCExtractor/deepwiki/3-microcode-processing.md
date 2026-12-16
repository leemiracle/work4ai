<!-- source: DeepWiki mcp.deepwiki.com · repo platomav/MCExtractor · page 3 Microcode Processing · fetched 2026-11-16 -->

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

