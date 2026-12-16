<!-- source: DeepWiki mcp.deepwiki.com · repo LongSoft/UEFITool · page 4 Specialized Parsers · fetched 2026-11-16 -->

# Specialized Parsers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [UEFITool/Info.plist](UEFITool/Info.plist)
- [UEFITool/uefitool.h](UEFITool/uefitool.h)
- [UEFITool/uefitool.ui](UEFITool/uefitool.ui)
- [UEFITool/uefitool_main.cpp](UEFITool/uefitool_main.cpp)
- [common/descriptor.h](common/descriptor.h)
- [common/fitparser.cpp](common/fitparser.cpp)
- [common/fitparser.h](common/fitparser.h)
- [common/me.h](common/me.h)
- [common/meparser.cpp](common/meparser.cpp)
- [common/nvram.cpp](common/nvram.cpp)
- [common/nvram.h](common/nvram.h)
- [common/nvramparser.cpp](common/nvramparser.cpp)

</details>



## Overview

The Specialized Parsers are components that extend UEFITool's parsing capabilities to handle specific firmware structures that require specialized knowledge to interpret. Unlike the general FFS (Firmware File System) parser which handles the standard UEFI structures, these parsers focus on vendor-specific or platform-specific data formats that appear in firmware images.

UEFITool includes three main specialized parsers:

1. **NVRAM Parser** - For parsing Non-Volatile RAM variable stores
2. **ME Parser** - For parsing Intel Management Engine regions
3. **FIT Parser** - For parsing Firmware Interface Tables in Intel platforms

These parsers are integral to UEFITool's ability to provide comprehensive firmware analysis, as they can extract and interpret data that would otherwise appear as opaque binary blobs.

## Architecture and Integration

The specialized parsers work together with the core FFS parser to provide a complete view of firmware components.

```mermaid
flowchart TD
    FirmwareImage["Firmware Image"]
    
    FirmwareImage --> FfsParser["FfsParser"]
    
    subgraph "Specialized Parsers"
        NvramParser["NvramParser"]
        MeParser["MeParser"]
        FitParser["FitParser"]
    end
    
    FfsParser --> TreeModel["TreeModel"]
    FfsParser --> NvramParser
    FfsParser --> MeParser
    FfsParser --> FitParser
    
    NvramParser --> TreeModel
    MeParser --> TreeModel
    FitParser --> TreeModel
    
    TreeModel --> |"Displays in"| UEFIToolGUI["UEFITool GUI"]
    
    subgraph "User Interface"
        UEFIToolGUI
        Messages["Parser Messages"]
        SecurityInfo["Security Info"]
        FitTable["FIT Table"]
    end
    
    NvramParser --> |"Generates"| Messages
    MeParser --> |"Generates"| Messages
    FitParser --> |"Generates"| Messages
    FitParser --> |"Produces"| SecurityInfo
    FitParser --> |"Produces"| FitTable
```

Sources: [common/nvramparser.cpp](), [common/meparser.cpp](), [common/fitparser.cpp](), [UEFITool/uefitool.h:135-150]()

## Parser Enabling Configuration

The specialized parsers can be conditionally compiled into UEFITool through preprocessor definitions:

| Parser | Compilation Flag |
|--------|------------------|
| NVRAM Parser | `U_ENABLE_NVRAM_PARSING_SUPPORT` |
| ME Parser | `U_ENABLE_ME_PARSING_SUPPORT` |
| FIT Parser | `U_ENABLE_FIT_PARSING_SUPPORT` |

Each parser will provide a functional implementation when its flag is defined, or a stub implementation otherwise to maintain API compatibility.

Sources: [common/nvramparser.cpp:15](), [common/meparser.cpp:23](), [common/fitparser.cpp:15-16](), [common/fitparser.h:30-99]()

## NVRAM Parser

The NVRAM Parser handles various types of non-volatile variable stores found in UEFI firmware. These stores contain configuration settings, boot options, and other variables used by the firmware and operating systems.

### NVRAM Store Types

```mermaid
classDiagram
    class "NVRAM Parser" {
        +parseNvarStore()
        +parseNvramVolumeBody()
    }
    
    "NVRAM Parser" -- "NVAR Store"
    "NVRAM Parser" -- "VSS Store"
    "NVRAM Parser" -- "VSS2 Store"
    "NVRAM Parser" -- "FTW Store"
    "NVRAM Parser" -- "Apple Stores"
    "NVRAM Parser" -- "EVSA Store"
    
    class "NVAR Store" {
        +Signature: "NVAR"
        +Variables with GUID
        +Variables with names
    }
    
    class "VSS Store" {
        +Signature: "$VSS"
        +Standard variables
        +Authenticated variables
        +Intel legacy variables
        +Apple variables
    }
    
    class "VSS2 Store" {
        +Signature: GUID
        +Similar to VSS but with
        +different alignment
    }
    
    class "FTW Store" {
        +Fault Tolerant Write
        +Working block for safe
        +variable updates
    }
    
    class "Apple Stores" {
        +SYSF/GAID stores
        +Proprietary format
    }
    
    class "EVSA Store" {
        +Phoenix-specific
        +Variable storage
    }
```

Sources: [common/nvramparser.cpp:43-302](), [common/nvramparser.cpp:304-863](), [common/nvram.h:28-307]()

### NVRAM Store Formats

The NVRAM Parser processes several different storage formats:

1. **NVAR Store** - An older variable storage format identified by the "NVAR" signature, used in some UEFI implementations.
2. **VSS Store** - Variable Storage Store format (identified by "$VSS", "$SVS", or "$NSS" signatures) used in UEFI-compliant implementations.
3. **VSS2 Store** - A newer version of the VSS format identified by specific GUIDs rather than a fixed signature.
4. **FTW Store** - Fault Tolerant Write store, used to safely update NVRAM variables.
5. **Vendor-specific stores** - Including Apple SYSF/GAID stores, Insyde FDC stores, and Phoenix EVSA stores.

Each store contains variable entries with headers, names, and data. The parser identifies these structures, validates them, and adds them to the TreeModel for visualization.

Sources: [common/nvram.h:28-176](), [common/nvram.h:177-308]()

### NVRAM Parsing Process

```mermaid
flowchart TD
    NVRAMVolume["NVRAM Volume"]
    NVRAMVolume --> |"Find store header"| DetectStoreType["Detect Store Type"]
    
    DetectStoreType --> |"NVAR signature"| ParseNVAR["Parse NVAR Store"]
    DetectStoreType --> |"$VSS signature"| ParseVSS["Parse VSS Store"]
    DetectStoreType --> |"VSS2 GUID"| ParseVSS2["Parse VSS2 Store"]
    DetectStoreType --> |"FTW signature"| ParseFTW["Parse FTW Store"]
    DetectStoreType --> |"EVSA signature"| ParseEVSA["Parse EVSA Store"]
    DetectStoreType --> |"_FLASH_MAP signature"| ParseFlashMap["Parse Phoenix Flash Map"]
    DetectStoreType --> |"_FDC signature"| ParseFDC["Parse Insyde FDC"]
    DetectStoreType --> |"Fsys/Gaid signature"| ParseApple["Parse Apple Store"]
    
    subgraph "For each variable entry"
        ParseHeader["Parse Entry Header"]
        ExtractName["Extract Variable Name"]
        ExtractGUID["Extract Variable GUID"]
        ExtractData["Extract Variable Data"]
        ValidateEntry["Validate Entry"]
    end
    
    ParseNVAR --> ParseHeader
    ParseVSS --> ParseHeader
    ParseVSS2 --> ParseHeader
    ParseFTW --> ParseHeader
    ParseEVSA --> ParseHeader
    ParseFlashMap --> ParseHeader
    ParseFDC --> ParseHeader
    ParseApple --> ParseHeader
    
    ParseHeader --> ExtractName
    ExtractName --> ExtractGUID
    ExtractGUID --> ExtractData
    ExtractData --> ValidateEntry
    
    ValidateEntry --> |"Valid"| AddToModel["Add to TreeModel"]
    ValidateEntry --> |"Invalid"| MarkInvalid["Mark as Invalid Entry"]
    
    MarkInvalid --> AddToModel
```

Sources: [common/nvramparser.cpp:304-863]()

## ME Parser

The ME Parser handles Intel Management Engine regions, which contain firmware for the Intel ME subsystem. This subsystem operates independently from the main CPU and provides platform management features.

### ME Region Formats

```mermaid
classDiagram
    class "MEParser" {
        +parseMeRegionBody()
        +parseFptRegion()
        +parseIfwi16Region()
        +parseIfwi17Region()
    }
    
    "MEParser" -- "FPT Format"
    "MEParser" -- "IFWI 1.6 Format"
    "MEParser" -- "IFWI 1.7 Format"
    
    class "FPT Format" {
        +Signature: "$FPT"
        +Contains partitions
        +Traditional format
    }
    
    class "IFWI 1.6 Format" {
        +Integrated Firmware Image
        +Data and Boot partitions
        +Contains FPT in Data partition
    }
    
    class "IFWI 1.7 Format" {
        +Extended IFWI format
        +Additional fields
        +Contains FPT in Data partition
    }
    
    "FPT Format" -- "Partition"
    "IFWI 1.6 Format" -- "Data Partition"
    "IFWI 1.6 Format" -- "Boot Partitions"
    "IFWI 1.7 Format" -- "Data Partition" 
    "IFWI 1.7 Format" -- "Boot Partitions"
    "IFWI 1.7 Format" -- "Temp Page"
    
    class "Partition" {
        +Name (4 chars)
        +Offset
        +Size
        +Type
    }
    
    class "Data Partition" {
        +Contains FPT
        +ME firmware components
    }
    
    class "Boot Partitions" {
        +Up to 5 partitions
        +BPDT structure
    }
    
    class "Temp Page" {
        +Temporary storage
        +Used during updates
    }
```

Sources: [common/meparser.cpp:39-101](), [common/me.h:21-119]()

### ME Parsing Process

The ME Parser first identifies the format of the ME region:

1. **FPT Format** - Traditional format with a "$FPT" signature (possibly preceded by a ROM bypass vector).
2. **IFWI 1.6 Format** - Integrated Firmware Image with Data and Boot partitions.
3. **IFWI 1.7 Format** - Extended IFWI format with additional header fields.

Once the format is identified, the parser processes the partition table and extracts individual partitions. For data partitions containing FPT, it recursively parses the FPT structure. For boot partitions, it delegates to the FFS parser to handle BPDT (Boot Partition Descriptor Table) structures.

Sources: [common/meparser.cpp:39-101](), [common/meparser.cpp:103-332](), [common/meparser.cpp:334-491]()

## FIT Parser

The FIT (Firmware Interface Table) Parser handles the parsing of the Firmware Interface Table found in Intel platforms. This table contains pointers to critical firmware components needed during the platform initialization process.

### FIT Table Entries

```mermaid
classDiagram
    class "FitParser" {
        +parseFit()
        +parseFitEntryMicrocode()
        +parseFitEntryAcm()
        +parseFitEntryBootGuardKeyManifest()
        +parseFitEntryBootGuardBootPolicy()
    }
    
    "FitParser" -- "FIT Header"
    "FitParser" -- "Microcode Entries"
    "FitParser" -- "ACM Entries"
    "FitParser" -- "Boot Guard Entries"
    "FitParser" -- "Other Entries"
    
    class "FIT Header" {
        +Signature: "_FIT_"
        +Contains table size
        +Contains version
    }
    
    class "Microcode Entries" {
        +CPU microcode updates
        +Processor signatures
        +Revision information
    }
    
    class "ACM Entries" {
        +Authenticated Code Modules
        +Used for secure boot
        +Contains public keys
    }
    
    class "Boot Guard Entries" {
        +Key Manifest
        +Boot Policy
        +Security information
    }
    
    class "Other Entries" {
        +TXT Policy
        +TPM Policy
        +Various firmware components
    }
```

Sources: [common/fitparser.cpp:32-201](), [common/fitparser.cpp:251-277](), [common/fitparser.cpp:279-392](), [common/fitparser.cpp:394-627](), [common/fitparser.cpp:629-869]()

### FIT Security Validation

A key feature of the FIT Parser is its ability to validate the Boot Guard security components:

1. **ACM (Authenticated Code Module)** - Contains the code that initializes the platform security.
2. **Key Manifest** - Contains the keys used to verify the Boot Policy.
3. **Boot Policy** - Contains the policy for secure boot validation.

The parser extracts and validates these components, checking that:
- If an ACM is present, a Key Manifest should also be present
- If both are present, a Boot Policy should also be present
- The Key Manifest hash should match the hash of the public key in the Boot Policy

This validation helps identify potential security issues in the firmware's secure boot implementation.

Sources: [common/fitparser.cpp:182-198]()

### FIT Parsing Process

```mermaid
flowchart TD
    FirmwareImage["Firmware Image"]
    FirmwareImage --> |"Search for signature"| FindFitTable["Find FIT Table"]
    FindFitTable --> |"Validate signature"| ParseHeader["Parse FIT Header"]
    ParseHeader --> |"For each entry"| ProcessEntries["Process FIT Entries"]
    
    ProcessEntries --> |"Type: Microcode"| ParseMicrocode["Parse Microcode Entry"]
    ProcessEntries --> |"Type: ACM"| ParseACM["Parse ACM Entry"]
    ProcessEntries --> |"Type: Key Manifest"| ParseKeyManifest["Parse Key Manifest"]
    ProcessEntries --> |"Type: Boot Policy"| ParseBootPolicy["Parse Boot Policy"]
    ProcessEntries --> |"Other types"| StoreOtherEntry["Store Basic Entry Info"]
    
    ParseMicrocode --> |"Extract CPU info"| AddToTable["Add to FIT Table"]
    ParseACM --> |"Extract ACM info"| AddToTable
    ParseKeyManifest --> |"Extract key info"| AddToTable
    ParseBootPolicy --> |"Extract policy info"| AddToTable
    StoreOtherEntry --> AddToTable
    
    AddToTable --> ValidateBootGuard["Validate Boot Guard Components"]
    ValidateBootGuard --> |"Display results"| SecurityInfo["Security Info Tab"]
```

Sources: [common/fitparser.cpp:32-201](), [common/fitparser.cpp:203-249](), [UEFITool/uefitool.h:166-171]()

## Integration with UEFITool GUI

The specialized parsers are integrated into the UEFITool GUI through dedicated tabs and features:

1. **Parser Messages Tab** - Displays messages from all parsers, including specialized ones.
2. **FIT Tab** - Shows the parsed Firmware Interface Table entries.
3. **Security Tab** - Displays security-related information extracted by the FIT parser.

The parsers deliver their results to the TreeModel, which is displayed in the main UI structure tree. They also provide messages that are shown in the parser messages tab, and specialized information like the FIT table and security details.

Sources: [UEFITool/uefitool.h:135-171](), [UEFITool/uefitool.ui:139-246]()

## Practical Usage

The specialized parsers extend UEFITool's capabilities for advanced firmware analysis:

1. **NVRAM Analysis** - Extract and inspect configuration variables stored in NVRAM.
2. **ME Region Analysis** - Examine Intel ME firmware components.
3. **Security Analysis** - Validate Boot Guard implementation and security features.

These capabilities are essential for various firmware analysis tasks:
- Recovering lost BIOS passwords stored in NVRAM
- Examining vendor-specific firmware components
- Verifying proper implementation of security features
- Troubleshooting firmware configuration issues

## Conclusion

The specialized parsers in UEFITool provide the capability to analyze complex, vendor-specific structures within UEFI firmware. By handling NVRAM stores, ME regions, and FIT tables, these parsers enable comprehensive firmware analysis beyond the standard UEFI structures.

These parsers work together with the core FFS parser to build a complete representation of the firmware in the TreeModel, which is then presented to the user through the UEFITool GUI. The combination of standard UEFI parsing and specialized parsing makes UEFITool a powerful tool for firmware analysis and modification.

---

