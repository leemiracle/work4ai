<!-- source: DeepWiki mcp.deepwiki.com · repo yeggor/uefi_retool · page 6 GUID Databases · fetched 2026-11-16 -->

# GUID Databases

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [conf/edk2_guids.py](conf/edk2_guids.py)
- [ida_plugin/uefi_analyser/guids/ami_guids.py](ida_plugin/uefi_analyser/guids/ami_guids.py)
- [ida_plugin/uefi_analyser/guids/edk2_guids.py](ida_plugin/uefi_analyser/guids/edk2_guids.py)
- [ida_plugin/uefi_analyser/guids/edk_guids.py](ida_plugin/uefi_analyser/guids/edk_guids.py)

</details>



The GUID (Globally Unique Identifier) databases are central reference systems that enable uefi_retool to identify and classify UEFI protocols, components, and services during firmware analysis. These databases map 128-bit GUID values to human-readable names and provide the foundation for protocol analysis and dependency tracking.

For information about how GUIDs are used during protocol analysis, see [Protocol Analysis](#5.1). For details on updating GUID databases, see [GUID Database Management](#6.3).

## GUID Structure and Data Format

UEFI GUIDs are 128-bit identifiers stored as arrays of 11 integer values in the uefi_retool databases. The first three values represent the standard GUID structure (Data1, Data2, Data3), while the remaining eight values represent the Data4 array.

```mermaid
graph LR
    GUIDVAL["GUID Value Array"]
    DATA1["Data1 (32-bit)"]
    DATA2["Data2 (16-bit)"]
    DATA3["Data3 (16-bit)"]
    DATA4["Data4[8] (8 bytes)"]
    
    GUIDVAL --> DATA1
    GUIDVAL --> DATA2
    GUIDVAL --> DATA3
    GUIDVAL --> DATA4
    
    DATA4 --> B0["Byte 0"]
    DATA4 --> B1["Byte 1"]
    DATA4 --> B2["Byte 2"]
    DATA4 --> B3["Byte 3"]
    DATA4 --> B4["Byte 4"]
    DATA4 --> B5["Byte 5"]
    DATA4 --> B6["Byte 6"]
    DATA4 --> B7["Byte 7"]
```

Each GUID database is implemented as a Python dictionary where keys are descriptive names and values are lists containing the GUID components.

**Sources:** [ida_plugin/uefi_analyser/guids/edk2_guids.py:2-16](), [ida_plugin/uefi_analyser/guids/ami_guids.py:4-16]()

## EDK2 GUID Database

The EDK2 GUID database contains standard UEFI protocol and component identifiers extracted from the EDK2 project. This database serves as the primary reference for identifying well-known UEFI components and protocols.

```mermaid
graph TB
    subgraph "EDK2 Package Sources"
        ARMPKG["ArmPkg.dec"]
        CRYPTOPKG["CryptoPkg.dec"]
        MDEMODULE["MdeModulePkg.dec"]
        EMBEDDED["EmbeddedPkg.dec"]
        EMULATOR["EmulatorPkg.dec"]
        FSP["IntelFsp2Pkg.dec"]
        OTHER["Other Packages"]
    end
    
    subgraph "Generated Database"
        EDK2DB["edk2_guids dictionary"]
    end
    
    subgraph "GUID Categories"
        PROTOCOLS["Protocol GUIDs"]
        PPIS["PPI GUIDs"]
        VARIABLES["Variable GUIDs"]
        HOBS["HOB GUIDs"]
        EVENTS["Event GUIDs"]
    end
    
    ARMPKG --> EDK2DB
    CRYPTOPKG --> EDK2DB
    MDEMODULE --> EDK2DB
    EMBEDDED --> EDK2DB
    EMULATOR --> EDK2DB
    FSP --> EDK2DB
    OTHER --> EDK2DB
    
    EDK2DB --> PROTOCOLS
    EDK2DB --> PPIS
    EDK2DB --> VARIABLES
    EDK2DB --> HOBS
    EDK2DB --> EVENTS
```

The `edk2_guids` dictionary contains entries organized by source package, with comments indicating the originating `.dec` files. Key categories include:

| Category | Examples | Usage |
|----------|----------|-------|
| Protocol GUIDs | `gEdkiiCryptoProtocolGuid`, `gEfiBootScriptExecutorVariableGuid` | Service interface identification |
| PPI GUIDs | `gPeiUsbIoPpiGuid`, `gEfiPeiSmmCommunicationPpiGuid` | PEI phase service identification |
| Variable GUIDs | `gEfiVariableGuid`, `gEfiAuthenticatedVariableGuid` | NVRAM variable classification |
| HOB GUIDs | `gPcdDataBaseHobGuid`, `gEfiMemoryTypeInformationGuid` | Hand-off block identification |

**Sources:** [ida_plugin/uefi_analyser/guids/edk2_guids.py:1-2](), [ida_plugin/uefi_analyser/guids/edk2_guids.py:3-95]()

## Vendor-Specific GUID Databases

Vendor-specific GUID databases contain proprietary identifiers used by firmware vendors beyond the standard EDK2 protocols. These databases enable identification of vendor-specific components and services.

```mermaid
graph TB
    subgraph "Vendor Databases"
        AMIDB["ami_guids.py"]
        DELLDB["dell_guids.py"]
        ASROCKDB["asrock_guids.py"]
        LENOVODB["lenovo_guids.py"]
    end
    
    subgraph "AMI GUID Categories"
        AMIPROTOCOLS["AMI Protocol GUIDs"]
        AMIVARIABLES["AMI Variable GUIDs"]
        AMIPEI["AMI PEI GUIDs"]
        AMISMM["AMI SMM GUIDs"]
        AMIHOBS["AMI HOB GUIDs"]
    end
    
    subgraph "Vendor Extensions"
        SETUP["Setup/Configuration"]
        SECURITY["Security Services"]
        MANAGEMENT["System Management"]
        RECOVERY["Recovery Services"]
        PLATFORM["Platform Services"]
    end
    
    AMIDB --> AMIPROTOCOLS
    AMIDB --> AMIVARIABLES
    AMIDB --> AMIPEI
    AMIDB --> AMISMM
    AMIDB --> AMIHOBS
    
    AMIPROTOCOLS --> SETUP
    AMIPROTOCOLS --> SECURITY
    AMIPROTOCOLS --> MANAGEMENT
    AMIPROTOCOLS --> RECOVERY
    AMIPROTOCOLS --> PLATFORM
```

### AMI GUID Database

The AMI database contains hundreds of vendor-specific identifiers covering:

- **Setup and Configuration**: `AMITSESETUP_GUID`, `ADVANCED_FORM_SET_GUID`
- **Security Services**: `AMI_DIGITAL_SIGNATURE_PROTOCOL_GUID`, `AMI_TCG_PLATFORM_PROTOCOL_GUID`
- **System Management**: `AMI_SMM_INFO_PROTOCOL_GUID`, `AMI_SB_SMI_PROTOCOL_GUID`
- **Recovery Services**: `AMI_FW_RECOVERY_CAPSULE_GUID`, `AMI_RECOVERY_IMAGE_HOB_GUID`

**Sources:** [ida_plugin/uefi_analyser/guids/ami_guids.py:1-3](), [ida_plugin/uefi_analyser/guids/ami_guids.py:4-1096]()

## GUID Database Integration

The GUID databases integrate with the analysis engine to provide protocol identification and classification during both CLI and IDA plugin operations.

```mermaid
graph LR
    subgraph "Analysis Engine"
        ANALYZER["analyser.py"]
        GUIDMATCH["GUID Matching Logic"]
        PROTIDENT["Protocol Identification"]
    end
    
    subgraph "GUID Sources"
        EDK2GUIDS["edk2_guids.py"]
        AMIGUIDS["ami_guids.py"]
        DELLGUIDS["dell_guids.py"]
        GUIDDB["guid_db.py"]
    end
    
    subgraph "Analysis Output"
        KNOWNPROTS["Known Protocols"]
        PROPRIETARY["Proprietary Protocols"]
        CLASSIFICATION["Protocol Classification"]
    end
    
    ANALYZER --> GUIDMATCH
    GUIDMATCH --> PROTIDENT
    
    EDK2GUIDS --> GUIDDB
    AMIGUIDS --> GUIDDB
    DELLGUIDS --> GUIDDB
    GUIDDB --> GUIDMATCH
    
    PROTIDENT --> KNOWNPROTS
    PROTIDENT --> PROPRIETARY
    PROTIDENT --> CLASSIFICATION
```

The analysis process follows this workflow:

1. **GUID Extraction**: Boot Services calls are analyzed to extract GUID values
2. **Database Lookup**: Extracted GUIDs are matched against known databases
3. **Classification**: GUIDs are classified as known standard, vendor-specific, or proprietary
4. **Annotation**: IDA comments and symbol names are updated with identified protocol names

**Sources:** System architecture diagrams, [File path references would be to analyser.py and guid_db.py based on the system overview]

## Database Management

GUID databases require periodic updates to maintain coverage of new protocols and vendor-specific components. The system provides automation for EDK2 database updates while supporting manual maintenance of vendor databases.

```mermaid
graph TB
    subgraph "Update Sources"
        EDK2SRC["EDK2 Repository"]
        VENDORSRC["Vendor Sources"]
        MANUAL["Manual Analysis"]
    end
    
    subgraph "Update Process"
        UPDATESCRIPT["update_edk2_guids.py"]
        EXTRACTION["GUID Extraction"]
        VALIDATION["Format Validation"]
        GENERATION["Database Generation"]
    end
    
    subgraph "Generated Databases"
        EDK2CONF["edk2_guids.conf"]
        EDK2PY["edk2_guids.py"]
        VENDORPY["vendor_guids.py files"]
    end
    
    EDK2SRC --> UPDATESCRIPT
    VENDORSRC --> EXTRACTION
    MANUAL --> EXTRACTION
    
    UPDATESCRIPT --> EXTRACTION
    EXTRACTION --> VALIDATION
    VALIDATION --> GENERATION
    
    GENERATION --> EDK2CONF
    GENERATION --> EDK2PY
    GENERATION --> VENDORPY
```

The `update_edk2_guids.py` script automates the process of:
- Parsing EDK2 `.dec` files for GUID definitions
- Extracting GUID names and values
- Generating both configuration and Python database files
- Maintaining package source attribution

**Sources:** [ida_plugin/uefi_analyser/guids/edk2_guids.py:1](), System architecture overview

---

