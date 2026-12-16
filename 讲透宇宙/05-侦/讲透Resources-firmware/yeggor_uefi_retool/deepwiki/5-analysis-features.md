<!-- source: DeepWiki mcp.deepwiki.com · repo yeggor/uefi_retool · page 5 Analysis Features · fetched 2026-11-16 -->

# Analysis Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ida_plugin/uefi_analyser/analyser.py](ida_plugin/uefi_analyser/analyser.py)
- [ida_plugin/uefi_analyser/tables.py](ida_plugin/uefi_analyser/tables.py)
- [tools/utils.py](tools/utils.py)

</details>



This section covers the core analysis capabilities of UEFI_RETool, including protocol detection, boot services identification, and dependency analysis. The system provides both automated batch analysis through the CLI tool and interactive analysis through the IDA Pro plugin.

For detailed coverage of protocol identification and GUID matching, see [Protocol Analysis](#5.1). For module relationship analysis, see [Dependency Analysis](#5.2). For UEFI Boot Services detection, see [Boot Services Analysis](#5.3).

## Analysis Architecture Overview

The analysis engine is built around the `Analyser` class in the IDA Pro plugin, which provides the core functionality for detecting and identifying UEFI components. The system supports both x86 and x64 architectures and can identify standard and proprietary UEFI protocols.

```mermaid
graph TB
    subgraph "Analysis Engine"
        ANALYSER["Analyser Class"]
        ARCH_DETECT["Architecture Detection"]
        OFFSET_TABLES["Service Offset Tables"]
        GUID_DATABASES["GUID Databases"]
    end
    
    subgraph "Analysis Types"
        BOOT_SERVICES["Boot Services Detection"]
        PROTOCOL_ANALYSIS["Protocol Analysis"]
        GUID_MATCHING["GUID Matching"]
        DATA_ANALYSIS["Data GUID Analysis"]
    end
    
    subgraph "Output Enhancement"
        COMMENTS["IDA Comments"]
        NAMING["Symbol Naming"]
        TYPING["Type Application"]
        STRUCT_APPLICATION["Structure Application"]
    end
    
    subgraph "Data Sources"
        PE_HEADERS["PE/TE Headers"]
        CODE_SEGMENTS["Code Segments"]
        DATA_SEGMENTS["Data Segments"]
        XREF_DATA["Cross References"]
    end
    
    ANALYSER --> ARCH_DETECT
    ANALYSER --> BOOT_SERVICES
    ANALYSER --> PROTOCOL_ANALYSIS
    ANALYSER --> GUID_MATCHING
    ANALYSER --> DATA_ANALYSIS
    
    ARCH_DETECT --> OFFSET_TABLES
    BOOT_SERVICES --> OFFSET_TABLES
    PROTOCOL_ANALYSIS --> GUID_DATABASES
    GUID_MATCHING --> GUID_DATABASES
    
    BOOT_SERVICES --> COMMENTS
    PROTOCOL_ANALYSIS --> NAMING
    GUID_MATCHING --> NAMING
    DATA_ANALYSIS --> STRUCT_APPLICATION
    
    PE_HEADERS --> ARCH_DETECT
    CODE_SEGMENTS --> BOOT_SERVICES
    CODE_SEGMENTS --> PROTOCOL_ANALYSIS
    DATA_SEGMENTS --> DATA_ANALYSIS
    XREF_DATA --> PROTOCOL_ANALYSIS
    
    COMMENTS --> TYPING
    NAMING --> TYPING
```

*Sources: [ida_plugin/uefi_analyser/analyser.py:30-79]()*

## Core Analysis Workflow

The analysis process follows a systematic approach to identify and classify UEFI components within firmware modules. The workflow begins with architecture detection and proceeds through service identification to protocol classification.

```mermaid
flowchart TD
    START["Module Analysis Start"]
    
    subgraph "Initialization"
        HEADER_CHECK["get_header_idb() / get_header_file()"]
        ARCH_DETECT["get_machine_type()"]
        SUBSYSTEM_CHECK["check_subsystem()"]
        OFFSET_SELECT["Select BOOT_SERVICES_OFFSET"]
    end
    
    subgraph "Service Detection"
        SCAN_CODE["Scan Code Segments"]
        FIND_CALLS["Find 'call' Instructions"]
        MATCH_OFFSETS["Match Against Service Offsets"]
        BUILD_SERVICE_LIST["Build gBServices Dictionary"]
    end
    
    subgraph "Protocol Identification"
        TRACE_BACK["Trace Back from Service Calls"]
        FIND_GUID_REFS["Find GUID References"]
        EXTRACT_GUIDS["Extract GUID Values"]
        BUILD_PROTOCOL_LIST["Build Protocols Dictionary"]
    end
    
    subgraph "GUID Classification"
        MATCH_KNOWN["Match Against Known GUIDs"]
        EDK2_CHECK["Check edk2_guids"]
        VENDOR_CHECK["Check Vendor GUIDs"]
        MARK_PROPRIETARY["Mark as ProprietaryProtocol"]
    end
    
    subgraph "Data Analysis"
        SCAN_SEGMENTS["Scan .text and .data Segments"]
        FIND_DATA_GUIDS["Find GUID Structures"]
        IDENTIFY_DATA_GUIDS["Identify Known Data GUIDs"]
    end
    
    subgraph "Database Enhancement"
        APPLY_COMMENTS["make_comments()"]
        APPLY_NAMES["make_names()"]
        APPLY_TYPES["set_types()"]
        APPLY_STRUCTS["Apply EFI_GUID Structures"]
    end
    
    START --> HEADER_CHECK
    HEADER_CHECK --> ARCH_DETECT
    ARCH_DETECT --> SUBSYSTEM_CHECK
    SUBSYSTEM_CHECK --> OFFSET_SELECT
    
    OFFSET_SELECT --> SCAN_CODE
    SCAN_CODE --> FIND_CALLS
    FIND_CALLS --> MATCH_OFFSETS
    MATCH_OFFSETS --> BUILD_SERVICE_LIST
    
    BUILD_SERVICE_LIST --> TRACE_BACK
    TRACE_BACK --> FIND_GUID_REFS
    FIND_GUID_REFS --> EXTRACT_GUIDS
    EXTRACT_GUIDS --> BUILD_PROTOCOL_LIST
    
    BUILD_PROTOCOL_LIST --> MATCH_KNOWN
    MATCH_KNOWN --> EDK2_CHECK
    EDK2_CHECK --> VENDOR_CHECK
    VENDOR_CHECK --> MARK_PROPRIETARY
    
    MARK_PROPRIETARY --> SCAN_SEGMENTS
    SCAN_SEGMENTS --> FIND_DATA_GUIDS
    FIND_DATA_GUIDS --> IDENTIFY_DATA_GUIDS
    
    IDENTIFY_DATA_GUIDS --> APPLY_COMMENTS
    APPLY_COMMENTS --> APPLY_NAMES
    APPLY_NAMES --> APPLY_TYPES
    APPLY_TYPES --> APPLY_STRUCTS
```

*Sources: [ida_plugin/uefi_analyser/analyser.py:99-116](), [ida_plugin/uefi_analyser/analyser.py:118-156](), [ida_plugin/uefi_analyser/analyser.py:157-187]()*

## Architecture Support

The analysis engine supports both x86 and x64 UEFI modules through architecture-specific service offset tables. Architecture detection is performed automatically by examining PE headers, with manual override available for edge cases.

| Architecture | Boot Services Table | Register Usage | GUID Reference Pattern |
|--------------|---------------------|----------------|------------------------|
| x86 | `BOOT_SERVICES_OFFSET_x86` | Stack-based (`push`) | `push` instruction with GUID address |
| x64 | `BOOT_SERVICES_OFFSET_x64` | Register-based (`lea`) | `lea` instruction with GUID address |

The offset tables define the specific byte offsets within the EFI Boot Services table where each service function pointer is located:

```mermaid
graph LR
    subgraph "x64 Architecture"
        BS64["BOOT_SERVICES_OFFSET_x64"]
        INSTALL64["InstallProtocolInterface: 0x80"]
        LOCATE64["LocateProtocol: 0x140"]
        OPEN64["OpenProtocol: 0x118"]
    end
    
    subgraph "x86 Architecture"
        BS86["BOOT_SERVICES_OFFSET_x86"]
        INSTALL86["InstallProtocolInterface: 0x4C"]
        LOCATE86["LocateProtocol: 0xAC"]
        OPEN86["OpenProtocol: 0x98"]
    end
    
    subgraph "Detection Logic"
        HEADER["PE Header Analysis"]
        MACHINE_TYPE["Machine Type Field"]
        ARCH_SELECT["Architecture Selection"]
    end
    
    HEADER --> MACHINE_TYPE
    MACHINE_TYPE --> ARCH_SELECT
    ARCH_SELECT --> BS64
    ARCH_SELECT --> BS86
    
    BS64 --> INSTALL64
    BS64 --> LOCATE64
    BS64 --> OPEN64
    
    BS86 --> INSTALL86
    BS86 --> LOCATE86
    BS86 --> OPEN86
```

*Sources: [ida_plugin/uefi_analyser/tables.py:3-33](), [ida_plugin/uefi_analyser/analyser.py:32-47]()*

## GUID Database Integration

The analysis system integrates multiple GUID databases to identify both standard and vendor-specific UEFI protocols. The system searches through databases in a hierarchical manner, marking unmatched GUIDs as proprietary protocols.

| Database | Purpose | Example Protocols |
|----------|---------|-------------------|
| `edk2_guids` | Standard EDK2 protocols | `EFI_LOADED_IMAGE_PROTOCOL_GUID` |
| `ami_guids` | AMI-specific protocols | AMI boot manager protocols |
| `dell_guids` | Dell-specific protocols | Dell system management protocols |
| `asrock_guids` | ASRock-specific protocols | ASRock hardware protocols |
| `lenovo_guids` | Lenovo-specific protocols | Lenovo ThinkPad protocols |

The GUID matching process follows this priority order:

```mermaid
flowchart TD
    FOUND_GUID["Found GUID in Module"]
    
    subgraph "Database Search Order"
        EDK2_SEARCH["Search edk2_guids"]
        AMI_SEARCH["Search ami_guids"]  
        ASROCK_SEARCH["Search asrock_guids"]
        DELL_SEARCH["Search dell_guids"]
        LENOVO_SEARCH["Search lenovo_guids"]
        EDK_SEARCH["Search edk_guids"]
    end
    
    subgraph "Classification Results"
        STANDARD_PROTOCOL["Standard Protocol"]
        VENDOR_PROTOCOL["Vendor Protocol"]
        PROPRIETARY_PROTOCOL["ProprietaryProtocol"]
    end
    
    FOUND_GUID --> EDK2_SEARCH
    EDK2_SEARCH -->|"Match Found"| STANDARD_PROTOCOL
    EDK2_SEARCH -->|"No Match"| AMI_SEARCH
    
    AMI_SEARCH -->|"Match Found"| VENDOR_PROTOCOL
    AMI_SEARCH -->|"No Match"| ASROCK_SEARCH
    
    ASROCK_SEARCH -->|"Match Found"| VENDOR_PROTOCOL
    ASROCK_SEARCH -->|"No Match"| DELL_SEARCH
    
    DELL_SEARCH -->|"Match Found"| VENDOR_PROTOCOL
    DELL_SEARCH -->|"No Match"| LENOVO_SEARCH
    
    LENOVO_SEARCH -->|"Match Found"| VENDOR_PROTOCOL
    LENOVO_SEARCH -->|"No Match"| EDK_SEARCH
    
    EDK_SEARCH -->|"Match Found"| STANDARD_PROTOCOL
    EDK_SEARCH -->|"No Match"| PROPRIETARY_PROTOCOL
```

*Sources: [ida_plugin/uefi_analyser/analyser.py:69-78](), [ida_plugin/uefi_analyser/analyser.py:162-187]()*

## Analysis Output Enhancement

The analysis engine enhances the IDA Pro database with meaningful names, comments, and type information to improve reverse engineering workflow. This includes applying EFI-specific structure types and creating descriptive symbol names.

### Database Enhancement Methods

| Method | Purpose | Enhancement Type |
|--------|---------|------------------|
| `make_comments()` | Add service call annotations | Comments |
| `make_names()` | Apply protocol names to GUIDs | Symbol naming |
| `set_types()` | Apply EFI structure types | Type information |
| `get_data_guids()` | Identify data segment GUIDs | Structure application |

The enhancement process applies these improvements systematically:

```mermaid
graph TB
    subgraph "Analysis Results"
        BOOT_SERVICES_LIST["gBServices Dictionary"]
        PROTOCOLS_LIST["Protocols Dictionary"]
        DATA_GUIDS_LIST["Data GUIDs List"]
    end
    
    subgraph "Enhancement Operations"
        COMMENT_CALLS["Comment Service Calls"]
        NAME_PROTOCOLS["Name Protocol GUIDs"]
        TYPE_VARIABLES["Type Global Variables"]
        STRUCT_DATA["Structure Data GUIDs"]
    end
    
    subgraph "IDA Database Updates"
        SERVICE_COMMENTS["EFI_BOOT_SERVICES->ServiceName"]
        PROTOCOL_NAMES["ProtocolName_ADDRESS"]
        BS_TYPES["EFI_BOOT_SERVICES *"]
        ST_TYPES["EFI_SYSTEM_TABLE *"]
        GUID_STRUCTS["EFI_GUID Structures"]
    end
    
    BOOT_SERVICES_LIST --> COMMENT_CALLS
    BOOT_SERVICES_LIST --> TYPE_VARIABLES
    
    PROTOCOLS_LIST --> NAME_PROTOCOLS
    DATA_GUIDS_LIST --> STRUCT_DATA
    
    COMMENT_CALLS --> SERVICE_COMMENTS
    NAME_PROTOCOLS --> PROTOCOL_NAMES
    TYPE_VARIABLES --> BS_TYPES
    TYPE_VARIABLES --> ST_TYPES
    STRUCT_DATA --> GUID_STRUCTS
```

*Sources: [ida_plugin/uefi_analyser/analyser.py:243-256](), [ida_plugin/uefi_analyser/analyser.py:258-280](), [ida_plugin/uefi_analyser/analyser.py:282-330]()*

## Interactive Analysis Features

The analysis system provides both automated batch processing and interactive exploration capabilities. The interactive features are accessible through the IDA Pro plugin interface and provide real-time analysis and visualization.

### Analysis Modes

| Mode | Trigger | Output |
|------|---------|--------|
| Automatic Analysis | `analyse_all()` | Database enhancement |
| Protocol Listing | `list_protocols()` | Tabular protocol display |
| Boot Services Listing | `list_boot_services()` | Service call locations |
| Combined Display | `print_all()` | Complete analysis summary |

The analysis workflow integrates seamlessly with IDA Pro's interface, providing immediate feedback and allowing for iterative exploration of UEFI modules.

*Sources: [ida_plugin/uefi_analyser/analyser.py:332-378](), [ida_plugin/uefi_analyser/analyser.py:380-388]()*

---

