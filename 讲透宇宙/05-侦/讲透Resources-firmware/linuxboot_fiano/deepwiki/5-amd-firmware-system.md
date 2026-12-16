<!-- source: DeepWiki mcp.deepwiki.com · repo linuxboot/fiano · page 5 AMD Firmware System · fetched 2026-11-16 -->

# AMD Firmware System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [go.mod](go.mod)
- [go.sum](go.sum)
- [pkg/amd/manifest/bios_directory_table.go](pkg/amd/manifest/bios_directory_table.go)
- [pkg/amd/manifest/bios_directory_table_test.go](pkg/amd/manifest/bios_directory_table_test.go)
- [pkg/amd/manifest/checksum.go](pkg/amd/manifest/checksum.go)
- [pkg/amd/manifest/checksum_test.go](pkg/amd/manifest/checksum_test.go)
- [pkg/amd/manifest/embedded_firmware_structure.go](pkg/amd/manifest/embedded_firmware_structure.go)
- [pkg/amd/manifest/embedded_firmware_structure_test.go](pkg/amd/manifest/embedded_firmware_structure_test.go)
- [pkg/amd/manifest/firmware.go](pkg/amd/manifest/firmware.go)
- [pkg/amd/manifest/internal.go](pkg/amd/manifest/internal.go)
- [pkg/amd/manifest/psp_directory_table.go](pkg/amd/manifest/psp_directory_table.go)
- [pkg/amd/manifest/psp_directory_table_test.go](pkg/amd/manifest/psp_directory_table_test.go)
- [pkg/amd/manifest/psp_header.go](pkg/amd/manifest/psp_header.go)
- [pkg/amd/manifest/psp_header_test.go](pkg/amd/manifest/psp_header_test.go)
- [pkg/amd/psb/biosentries.go](pkg/amd/psb/biosentries.go)
- [pkg/amd/psb/common.go](pkg/amd/psb/common.go)
- [pkg/amd/psb/entries.go](pkg/amd/psb/entries.go)
- [pkg/amd/psb/entries_test.go](pkg/amd/psb/entries_test.go)
- [pkg/amd/psb/errors.go](pkg/amd/psb/errors.go)
- [pkg/amd/psb/keys.go](pkg/amd/psb/keys.go)
- [pkg/amd/psb/keys_test.go](pkg/amd/psb/keys_test.go)
- [pkg/amd/psb/keyset.go](pkg/amd/psb/keyset.go)
- [pkg/amd/psb/psbbinary.go](pkg/amd/psb/psbbinary.go)
- [pkg/amd/psb/psbbinary_test.go](pkg/amd/psb/psbbinary_test.go)
- [pkg/amd/psb/pspbinary_artifacts_test.go](pkg/amd/psb/pspbinary_artifacts_test.go)
- [pkg/amd/psb/pspentries.go](pkg/amd/psb/pspentries.go)
- [pkg/amd/psb/signature.go](pkg/amd/psb/signature.go)
- [pkg/amd/psb/util.go](pkg/amd/psb/util.go)

</details>



## Purpose and Scope

This page provides an overview of AMD-specific firmware components and structures within the fiano repository. AMD firmware for modern processors (Family 17h and 19h) contains multiple security-critical components including the Platform Security Processor (PSP), cryptographic key management, and configuration data. This document introduces the architectural organization and parsing infrastructure.

For detailed information on specific subsystems, see:
- **Platform Secure Boot (PSB) key management and signature validation**: [5.1](#5.1) and [5.2](#5.2)
- **Firmware manifest structures and directory tables**: [5.3](#5.3)
- **APCB configuration parsing**: [5.4](#5.4)

For UEFI firmware parsing, see [3](#3). For Intel-specific firmware, see [6](#6).

## Architecture Overview

AMD firmware consists of multiple hierarchical structures that reference firmware components stored in the flash image. The system centers around directory tables that point to various firmware entries.

**AMD Firmware Component Architecture**

```mermaid
graph TB
    subgraph "Entry Point"
        ParseAMDFirmware["ParseAMDFirmware()"]
        AMDFirmware["AMDFirmware"]
    end
    
    subgraph "Core Structures"
        PSPFirmware["PSPFirmware"]
        Firmware["Firmware interface"]
    end
    
    subgraph "Discovery"
        EFS["EmbeddedFirmwareStructure"]
    end
    
    subgraph "Directory Tables"
        PSPDir1["PSPDirectoryTable Level 1"]
        PSPDir2["PSPDirectoryTable Level 2"]
        BIOSDir1["BIOSDirectoryTable Level 1"]
        BIOSDir2["BIOSDirectoryTable Level 2"]
    end
    
    subgraph "Security Components"
        KeyDB["Key Database"]
        KeySet["KeySet"]
        PSBEntries["PSB-signed Entries"]
    end
    
    subgraph "Configuration"
        APCB["APCB Data"]
    end
    
    ParseAMDFirmware --> AMDFirmware
    AMDFirmware --> PSPFirmware
    AMDFirmware --> Firmware
    
    PSPFirmware --> EFS
    PSPFirmware --> PSPDir1
    PSPFirmware --> PSPDir2
    PSPFirmware --> BIOSDir1
    PSPFirmware --> BIOSDir2
    
    EFS --> PSPDir1
    EFS --> BIOSDir1
    PSPDir1 --> PSPDir2
    BIOSDir1 --> BIOSDir2
    
    PSPDir2 --> KeyDB
    KeyDB --> KeySet
    KeySet --> PSBEntries
    
    BIOSDir2 --> APCB
```

Sources: [pkg/amd/manifest/firmware.go:1-186](), [pkg/amd/psb/common.go:1-21]()

## Firmware Layout

AMD firmware images contain structures at predefined physical addresses. The `EmbeddedFirmwareStructure` serves as the discovery mechanism, providing pointers to PSP and BIOS directory tables.

**Physical Memory Layout**

```mermaid
graph TD
    subgraph "Flash Image Physical Addresses"
        EFS_Addrs["EmbeddedFirmwareStructure<br/>Searched at:<br/>0xFFFA0000<br/>0xFFF20000<br/>0xFFE20000<br/>0xFFC20000<br/>0xFF820000<br/>0xFF020000"]
        
        PSPDir1_Ptr["PSPDirectoryTablePointer<br/>Points to PSP Level 1"]
        
        BIOSDir_Ptrs["BIOS Directory Pointers<br/>Family 17h Models 00h-0Fh<br/>Family 17h Models 10h-1Fh<br/>Family 17h Models 30h-3Fh<br/>Family 17h Models 60h-6Fh"]
    end
    
    subgraph "Directory Tables"
        PSP1["PSP Directory Level 1<br/>Cookie: 0x50535024 '$PSP'"]
        PSP2["PSP Directory Level 2<br/>Cookie: 0x324C5024 '$PL2'"]
        BIOS1["BIOS Directory Level 1<br/>Cookie: 0x44484224 '$BHD'"]
        BIOS2["BIOS Directory Level 2<br/>Cookie: 0x324C4224 '$BL2'"]
    end
    
    EFS_Addrs --> PSPDir1_Ptr
    EFS_Addrs --> BIOSDir_Ptrs
    PSPDir1_Ptr --> PSP1
    BIOSDir_Ptrs --> BIOS1
    PSP1 --> PSP2
    BIOS1 --> BIOS2
```

The firmware search process scans known physical addresses for the `EmbeddedFirmwareStructureSignature` (`0x55aa55aa`). The `Firmware` interface provides `PhysAddrToOffset()` to convert physical addresses to image offsets.

**EmbeddedFirmwareStructure Fields**

| Field | Type | Purpose |
|-------|------|---------|
| `Signature` | uint32 | Magic value `0x55aa55aa` |
| `PSPDirectoryTablePointer` | uint32 | Offset to PSP Directory Level 1 |
| `BIOSDirectoryTableFamily17hModels*` | uint32 | Offsets to BIOS Directory for specific CPU models |

Sources: [pkg/amd/manifest/embedded_firmware_structure.go:1-77](), [pkg/amd/manifest/firmware.go:163-186]()

## Directory Tables

Directory tables enumerate firmware components with their types, sizes, and locations. Each table has a header with a cookie value, checksum, and entry count, followed by variable-length entry arrays.

**PSP Directory Structure**

```mermaid
graph LR
    subgraph "PSPDirectoryTable"
        Header["PSPDirectoryTableHeader<br/>PSPCookie: uint32<br/>Checksum: uint32<br/>TotalEntries: uint32<br/>AdditionalInfo: uint32"]
        
        Entries["Entries []PSPDirectoryTableEntry"]
    end
    
    subgraph "PSPDirectoryTableEntry"
        Type["Type: PSPDirectoryTableEntryType<br/>0x00: AMD Public Key<br/>0x0A: ABL Public Key<br/>0x40: Level 2 Pointer<br/>0x50: Key Database<br/>..."]
        Subprogram["Subprogram: uint8"]
        ROMId["ROMId: uint8"]
        Size["Size: uint32"]
        LocationOrValue["LocationOrValue: uint64"]
    end
    
    Header --> Entries
    Entries --> Type
    Entries --> Subprogram
    Entries --> ROMId
    Entries --> Size
    Entries --> LocationOrValue
```

**BIOS Directory Structure**

```mermaid
graph LR
    subgraph "BIOSDirectoryTable"
        BHeader["BIOSDirectoryTableHeader<br/>BIOSCookie: uint32<br/>Checksum: uint32<br/>TotalEntries: uint32"]
        
        BEntries["Entries []BIOSDirectoryTableEntry"]
    end
    
    subgraph "BIOSDirectoryTableEntry"
        BType["Type: BIOSDirectoryTableEntryType<br/>0x05: OEM Signing Key<br/>0x60: APCB Data<br/>0x62: RTM Volume<br/>0x70: Level 2 Pointer<br/>..."]
        BFlags["ResetImage, CopyImage,<br/>ReadOnly, Compressed: bool<br/>Instance: uint8"]
        BAddrs["SourceAddress: uint64<br/>DestinationAddress: uint64<br/>Size: uint32"]
    end
    
    BHeader --> BEntries
    BEntries --> BType
    BEntries --> BFlags
    BEntries --> BAddrs
```

Checksums use the Fletcher CRC32 algorithm implemented in `fletcherCRC32()`.

Sources: [pkg/amd/manifest/psp_directory_table.go:1-182](), [pkg/amd/manifest/bios_directory_table.go:1-231](), [pkg/amd/manifest/checksum.go:1-54]()

## Major Components

### Platform Secure Boot (PSB)

The PSB subsystem handles cryptographic key management and signature validation for firmware components. Keys are organized in a hierarchy and stored in multiple locations.

**Key Types and Storage**

| Key Type | Source | Validation |
|----------|--------|------------|
| AMD Root Key | PSP Directory Entry `0x00` | Self-signed (KeyID == CertifyingKeyID) |
| Token Keys | PSP/BIOS Directory entries | Signed by parent key in KeySet |
| Database Keys | PSP Directory Entry `0x50` | Database signed by AMD Root Key |
| OEM Key | BIOS Directory Entry `0x05` | Signed by AMD Root Key |
| ABL Key | PSP Directory Entry `0x0A` | Signed by AMD Root Key |

The `KeySet` structure maintains a mapping of `KeyID` to `Key` objects and categorizes keys by `KeyType` for lookup operations.

Sources: [pkg/amd/psb/keys.go:1-511](), [pkg/amd/psb/keyset.go:1-215]()

### Firmware Entries and Validation

PSP and BIOS directory entries point to signed firmware components. Each component has a PSP header containing signature metadata.

**PSPBinary Structure**

```mermaid
graph TD
    subgraph "PSPBinary Components"
        Header["PspHeader<br/>256 bytes"]
        SignedData["Signed Payload<br/>Variable size"]
        Signature["RSA-PSS Signature<br/>Size from signing key modulus"]
    end
    
    subgraph "PspHeader Key Fields"
        SizeSigned["SizeSigned: uint32<br/>Length of signed data"]
        SignatureParameters["SignatureParameters: Buf16B<br/>Signing KeyID"]
        CompressionOptions["CompressionOptions: uint32<br/>0 = uncompressed"]
    end
    
    Header --> SignedData
    SignedData --> Signature
    
    Header --> SizeSigned
    Header --> SignatureParameters
    Header --> CompressionOptions
```

The validation flow:
1. Extract entry using `ExtractPSPEntry()` or `ExtractBIOSEntry()`
2. Create `PSPBinary` with `newPSPBinary()`
3. Call `getSignedBlob()` which:
   - Extracts signing `KeyID` from header
   - Looks up key in `KeySet`
   - Validates signature using `NewSignedBlob()`
   - Returns `SignedBlob` on success

Sources: [pkg/amd/psb/psbbinary.go:1-180](), [pkg/amd/psb/signature.go:1-148](), [pkg/amd/psb/pspentries.go:249-299]()

## Parsing Flow

The main entry point for parsing AMD firmware is `ParseAMDFirmware()`, which constructs an `AMDFirmware` object.

**Parsing Sequence**

```mermaid
graph TD
    Start["ParseAMDFirmware(image []byte)"]
    
    CreateFW["Create FirmwareImage from bytes"]
    NewAMD["NewAMDFirmware(firmware)"]
    ParsePSP["parsePSPFirmware(firmware)"]
    
    FindEFS["FindEmbeddedFirmwareStructure()"]
    
    subgraph "Parse PSP Directories"
        ParsePSP1["ParsePSPDirectoryTable()<br/>from EFS pointer"]
        FindPSP2["Find Level 2 entry (0x40)<br/>in Level 1"]
        ParsePSP2["ParsePSPDirectoryTable()<br/>Level 2"]
    end
    
    subgraph "Parse BIOS Directories"
        ParseBIOS1["ParseBIOSDirectoryTable()<br/>from EFS pointers"]
        FindBIOS2["Find Level 2 entry (0x70)<br/>in Level 1"]
        ParseBIOS2["ParseBIOSDirectoryTable()<br/>Level 2"]
    end
    
    BuildPSPFW["Build PSPFirmware<br/>with all structures"]
    ReturnAMD["Return AMDFirmware"]
    
    Start --> CreateFW
    CreateFW --> NewAMD
    NewAMD --> ParsePSP
    ParsePSP --> FindEFS
    FindEFS --> ParsePSP1
    ParsePSP1 --> FindPSP2
    FindPSP2 --> ParsePSP2
    
    FindEFS --> ParseBIOS1
    ParseBIOS1 --> FindBIOS2
    FindBIOS2 --> ParseBIOS2
    
    ParsePSP2 --> BuildPSPFW
    ParseBIOS2 --> BuildPSPFW
    BuildPSPFW --> ReturnAMD
```

Sources: [pkg/amd/psb/common.go:13-20](), [pkg/amd/manifest/firmware.go:154-161](), [pkg/amd/manifest/firmware.go:59-151]()

## Core Data Structures

### AMDFirmware and PSPFirmware

The `AMDFirmware` struct wraps a `Firmware` interface and holds parsed PSP firmware metadata.

```
AMDFirmware
├── firmware: Firmware          // Generic firmware interface
└── pspFirmware: *PSPFirmware   // AMD-specific structures

PSPFirmware
├── EmbeddedFirmware: EmbeddedFirmwareStructure
├── EmbeddedFirmwareRange: bytes2.Range
├── PSPDirectoryLevel1: *PSPDirectoryTable
├── PSPDirectoryLevel1Range: bytes2.Range
├── PSPDirectoryLevel2: *PSPDirectoryTable
├── PSPDirectoryLevel2Range: bytes2.Range
├── BIOSDirectoryLevel1: *BIOSDirectoryTable
├── BIOSDirectoryLevel1Range: bytes2.Range
├── BIOSDirectoryLevel2: *BIOSDirectoryTable
└── BIOSDirectoryLevel2Range: bytes2.Range
```

The `Firmware` interface defines:
- `ImageBytes()` - returns raw firmware bytes
- `PhysAddrToOffset(physAddr uint64)` - converts physical address to offset
- `OffsetToPhysAddr(offset uint64)` - converts offset to physical address

The `FirmwareImage` type implements this interface with a simple 4GB-based mapping where the image is assumed to be mapped at `(4GB - imageSize)`.

Sources: [pkg/amd/manifest/firmware.go:14-55](), [pkg/amd/manifest/firmware.go:163-186]()

### Entry Extraction

Helper functions extract specific entries from directory tables:

**PSP Entry Extraction Functions**

| Function | Purpose |
|----------|---------|
| `GetPSPEntry()` | Get single entry by type, errors if multiple found |
| `GetPSPEntries()` | Get all entries of a given type |
| `ExtractPSPEntry()` | Extract raw bytes for an entry |
| `DumpPSPEntry()` | Write entry bytes to io.Writer |
| `PatchPSPEntry()` | Replace entry contents in firmware image |

**BIOS Entry Extraction Functions**

| Function | Purpose |
|----------|---------|
| `GetBIOSEntry()` | Get single entry by type and instance |
| `GetBIOSEntries()` | Get all entries of a given type |
| `ExtractBIOSEntry()` | Extract raw bytes for an entry |
| `DumpBIOSEntry()` | Write entry bytes to io.Writer |
| `PatchBIOSEntry()` | Replace entry contents in firmware image |

The `DirectoryType` enum identifies which directory to operate on:
- `PSPDirectoryLevel1`
- `PSPDirectoryLevel2`
- `BIOSDirectoryLevel1`
- `BIOSDirectoryLevel2`

Sources: [pkg/amd/psb/entries.go:1-409](), [pkg/amd/psb/pspentries.go:1-300](), [pkg/amd/psb/biosentries.go:1-286]()

## Error Handling

The PSB subsystem defines specialized error types for different failure conditions:

**Error Types**

| Error Type | Purpose | Key Fields |
|------------|---------|------------|
| `ErrNotFound` | Item not present in firmware | `item: FirmwareItem` |
| `ErrInvalidFormat` | Parsing failure | `item: FirmwareItem`, `err: error` |
| `SignatureCheckError` | Signature validation failed | `signingKey: *Key`, `signedElement: FirmwareItem` |
| `UnknownSigningKeyError` | KeyID not in KeySet | `keyID: KeyID`, `signedElement: FirmwareItem` |

The `FirmwareItem` interface can be:
- `DirectoryType` - references a directory table
- `PSPDirectoryEntryItem` - specific PSP entry (level, type)
- `BIOSDirectoryEntryItem` - specific BIOS entry (level, type, instance)

This provides context about which firmware component caused an error.

Sources: [pkg/amd/psb/errors.go:1-195]()

## Usage Examples

### Parsing Firmware

```go
// Load firmware image
image := []byte{...} // firmware bytes

// Parse AMD structures
amdFw, err := ParseAMDFirmware(image)
if err != nil {
    return err
}

// Access directory tables
pspDir1 := amdFw.PSPFirmware().PSPDirectoryLevel1
biosDir2 := amdFw.PSPFirmware().BIOSDirectoryLevel2
```

### Extracting Keys

```go
// Get all keys from firmware (Level 2 directories)
keySet, err := GetKeys(amdFw, 2)
if err != nil {
    return err
}

// Get specific key by ID
keyID := KeyID{0x94, 0xc3, 0x8e, ...}
key := keySet.GetKey(keyID)

// Get keys by type
oemKeySet, err := keySet.KeysetFromType(OEMKey)
```

### Validating Signatures

```go
// Validate specific PSP entries
validationResults, err := ValidatePSPEntries(
    amdFw, 
    keySet, 
    PSPDirectoryLevel2, 
    []uint32{0x12, 0x39}, // SMU firmware, SEV code
)

for _, result := range validationResults {
    if result.Error() != nil {
        fmt.Printf("Validation failed: %v\n", result)
    } else {
        fmt.Printf("Valid signature by key: %s\n", 
            result.SigningKey().data.KeyID.Hex())
    }
}
```

### Extracting Entry Data

```go
// Extract key database from PSP Directory Level 2
keyDB, err := ExtractPSPEntry(amdFw, 2, KeyDatabaseEntry)

// Extract APCB data from BIOS Directory Level 2, instance 0
apcb, err := ExtractBIOSEntry(amdFw, 2, APCBDataEntry, 0)
```

Sources: [pkg/amd/psb/keys.go:465-510](), [pkg/amd/psb/pspentries.go:249-271](), [pkg/amd/psb/entries.go:281-312]()

## Entry Type Reference

### Common PSP Directory Entry Types

| Type | Name | Description |
|------|------|-------------|
| 0x00 | AMD_PUBLIC_KEY | AMD root public key |
| 0x0A | ABL_PUBLIC_KEY | ABL signing key |
| 0x12 | SMU_OFF_CHIP_FIRMWARE | SMU firmware image |
| 0x24 | SEC_POLICY_BINARY | Security policy |
| 0x39 | SEV_CODE | SEV firmware code |
| 0x40 | PSP_DIRECTORY_LEVEL_2 | Pointer to Level 2 directory |
| 0x50 | SPI_ROM_PUBLIC_KEYS | Key database |

### Common BIOS Directory Entry Types

| Type | Name | Description |
|------|------|-------------|
| 0x05 | BIOS_PUBLIC_KEY | OEM signing key |
| 0x07 | BIOS_RTM_SIGNATURE | RTM volume signature |
| 0x60 | AGESA_PSP_CUSTOMIZATION_BLOCK | APCB data |
| 0x62 | BIOS_BINARY | RTM volume |
| 0x66 | MICROCODE_PATCH | CPU microcode |
| 0x70 | BIOS_DIRECTORY_TABLE_LEVEL_2 | Pointer to Level 2 directory |

Sources: [pkg/amd/psb/pspentries.go:18-189](), [pkg/amd/psb/biosentries.go:18-67]()

---

