<!-- source: DeepWiki mcp.deepwiki.com · repo linuxboot/fiano · page 3 UEFI Firmware System · fetched 2026-11-16 -->

# UEFI Firmware System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pkg/uefi/biosregion.go](pkg/uefi/biosregion.go)
- [pkg/uefi/file.go](pkg/uefi/file.go)
- [pkg/uefi/firmwarevolume.go](pkg/uefi/firmwarevolume.go)
- [pkg/uefi/flash.go](pkg/uefi/flash.go)
- [pkg/uefi/flash_test.go](pkg/uefi/flash_test.go)
- [pkg/uefi/fuzz.go](pkg/uefi/fuzz.go)
- [pkg/uefi/fuzz_test.go](pkg/uefi/fuzz_test.go)
- [pkg/uefi/nvram.go](pkg/uefi/nvram.go)
- [pkg/uefi/nvram_test.go](pkg/uefi/nvram_test.go)
- [pkg/uefi/rawregion.go](pkg/uefi/rawregion.go)
- [pkg/uefi/section.go](pkg/uefi/section.go)
- [pkg/uefi/testdata/fuzz_in.txz](pkg/uefi/testdata/fuzz_in.txz)
- [pkg/visitors/assemble.go](pkg/visitors/assemble.go)

</details>



The UEFI Firmware System represents the core functionality of fiano for parsing, analyzing, and manipulating UEFI firmware images. This system implements a hierarchical representation of firmware structure, from the top-level flash image down to individual sections within files.

This page provides an overview of how UEFI firmware is structured and how fiano represents it. For detailed information about specific components:
- Flash descriptor and region parsing, see [Flash Image Structure](#3.2)
- Firmware volume and file internals, see [Firmware Volumes and Files](#3.3)
- Section types and compression, see [Sections and Compression](#3.4)
- NVRAM variable storage, see [NVRAM and Variables](#3.5)
- Visitor pattern implementation, see [Visitor Pattern Framework](#4)

## UEFI Firmware Hierarchy

UEFI firmware images follow a strict hierarchical structure. Fiano parses this hierarchy into a tree of Go structures that can be traversed and manipulated using the visitor pattern.

```mermaid
graph TB
    FlashImage["FlashImage<br/>(flash.go)"]
    FlashDescriptor["FlashDescriptor<br/>(flash.go)"]
    BIOSRegion["BIOSRegion<br/>(biosregion.go)"]
    OtherRegions["Other Regions<br/>(ME, GbE, etc.)"]
    FirmwareVolume["FirmwareVolume<br/>(firmwarevolume.go)"]
    BIOSPadding["BIOSPadding<br/>(biosregion.go)"]
    File["File<br/>(file.go)"]
    Section["Section<br/>(section.go)"]
    NVarStore["NVarStore<br/>(nvram.go)"]
    
    FlashImage --> FlashDescriptor
    FlashImage --> BIOSRegion
    FlashImage --> OtherRegions
    BIOSRegion --> FirmwareVolume
    BIOSRegion --> BIOSPadding
    FirmwareVolume --> File
    File --> Section
    File --> NVarStore
    Section -.recursive.-> FirmwareVolume
    
    style FlashImage fill:#f9f9f9
    style FirmwareVolume fill:#f9f9f9
    style File fill:#f9f9f9
    style Section fill:#f9f9f9
```

**UEFI Firmware Component Hierarchy**

Sources: [pkg/uefi/flash.go:129-172](), [pkg/uefi/biosregion.go:49-62](), [pkg/uefi/firmwarevolume.go:88-105](), [pkg/uefi/file.go:267-280](), [pkg/uefi/section.go:188-214]()

## Core Data Structures

### FlashImage

The `FlashImage` struct represents the entire firmware image. It contains the Intel Flash Descriptor (IFD) and all regions defined within it.

| Field | Type | Description |
|-------|------|-------------|
| `buf` | `[]byte` | Raw flash image buffer |
| `IFD` | `FlashDescriptor` | Intel Flash Descriptor metadata |
| `Regions` | `[]*TypedFirmware` | Parsed flash regions (BIOS, ME, GbE, etc.) |
| `FlashSize` | `uint64` | Total size of flash image |

The flash descriptor contains three key sections:
- **DescriptorMap**: Defines layout and number of regions
- **Region**: Defines base and limit for each flash region
- **Master**: Defines access permissions for different masters

Sources: [pkg/uefi/flash.go:129-143](), [pkg/uefi/flash.go:29-41]()

### BIOSRegion

The `BIOSRegion` represents the BIOS flash region, which contains firmware volumes and padding between them.

| Field | Type | Description |
|-------|------|-------------|
| `buf` | `[]byte` | Raw region buffer |
| `Elements` | `[]*TypedFirmware` | FirmwareVolumes and BIOSPadding |
| `FRegion` | `*FlashRegion` | Pointer to IFD flash region entry |
| `Length` | `uint64` | Total region length |

The BIOS region is discovered by searching for firmware volume signatures using `FindFirmwareVolumeOffset`, which looks for the `_FVH` signature on 8-byte alignment.

Sources: [pkg/uefi/biosregion.go:49-62](), [pkg/uefi/firmwarevolume.go:175-192]()

### FirmwareVolume

The `FirmwareVolume` struct represents a UEFI Firmware Volume, which is a container for files.

```mermaid
graph LR
    FVHeader["Fixed Header<br/>56 bytes"]
    BlockMap["Block Map<br/>Variable"]
    ExtHeader["Extended Header<br/>Optional"]
    Files["Files<br/>Variable"]
    FreeSpace["Free Space<br/>Erased bytes"]
    
    FVHeader --> BlockMap
    BlockMap --> ExtHeader
    ExtHeader --> Files
    Files --> FreeSpace
```

**Firmware Volume Layout**

| Component | Description |
|-----------|-------------|
| **Signature** | `_FVH` (0x4856465F) at offset +40 |
| **FileSystemGUID** | FFS2 or FFS3 GUID indicating version |
| **Length** | Total volume size including header |
| **HeaderLen** | Length of fixed + extended headers |
| **Blocks** | Array describing block count and size |

Key firmware volume GUIDs:
- **FFS2**: `8c8ce578-8a3d-4f1c-9935-896185c32dd3` (standard)
- **FFS3**: `5473c07a-3dcb-4dca-bd6f-1e9689e7349a` (supports files >16MB)

Sources: [pkg/uefi/firmwarevolume.go:17-35](), [pkg/uefi/firmwarevolume.go:63-105](), [pkg/uefi/firmwarevolume.go:194-296]()

### File

The `File` struct represents a Firmware File System (FFS) file within a firmware volume.

| Field | Type | Description |
|-------|------|-------------|
| `Header` | `FileHeaderExtended` | File metadata including GUID and type |
| `Sections` | `[]*Section` | Contained sections (for most file types) |
| `NVarStore` | `*NVarStore` | NVRAM storage (for raw files with NVAR GUID) |
| `DataOffset` | `uint64` | Offset where file data begins |

File types include:
- `FVFileTypeSECCore`, `FVFileTypePEICore`, `FVFileTypeDXECore`: Firmware phase cores
- `FVFileTypeDriver`: DXE and SMM drivers  
- `FVFileTypeApplication`: UEFI applications
- `FVFileTypeRaw`: Raw data (may contain NVRAM)

The file header contains checksums for both the header and body, and supports alignment requirements from 1 byte to 16MB.

Sources: [pkg/uefi/file.go:18-46](), [pkg/uefi/file.go:267-280](), [pkg/uefi/file.go:428-509]()

### Section

The `Section` struct represents a section within a file. Sections contain the actual executable code, data, or encapsulated firmware.

| Section Type | Constant | Purpose |
|--------------|----------|---------|
| PE32 | `SectionTypePE32` | PE32/PE32+ executables |
| Raw | `SectionTypeRaw` | Raw binary data |
| User Interface | `SectionTypeUserInterface` | File name string |
| GUID Defined | `SectionTypeGUIDDefined` | Compressed or processed data |
| Firmware Volume Image | `SectionTypeFirmwareVolumeImage` | Nested firmware volume |
| DXE/PEI DepEx | `SectionTypeDXEDepEx`/`SectionTypePEIDepEx` | Dependency expressions |

GUID-defined sections use specific GUIDs to indicate compression:
- **LZMA**: `ee4e5898-3914-4259-9d6e-dc7bd79403cf`
- **Brotli**: `3d532050-5cda-4fd0-879e-0f7f630d5afb`
- **LZMAX86**: `d42ae6bd-1352-4bfb-909a-ca72a6eae889`

Sources: [pkg/uefi/section.go:28-67](), [pkg/uefi/section.go:356-482]()

## Parsing Flow

Fiano parses UEFI firmware in a top-down manner, constructing the hierarchical structure:

```mermaid
graph TD
    Parse["Parse(buf []byte)"]
    NewFlashImage["NewFlashImage()"]
    ParseFlashDescriptor["ParseFlashDescriptor()"]
    NewBIOSRegion["NewBIOSRegion()"]
    FindFV["FindFirmwareVolumeOffset()"]
    NewFV["NewFirmwareVolume()"]
    NewFile["NewFile()"]
    NewSection["NewSection()"]
    
    Parse --> NewFlashImage
    NewFlashImage --> ParseFlashDescriptor
    NewFlashImage --> NewBIOSRegion
    NewBIOSRegion --> FindFV
    FindFV --> NewFV
    NewFV --> NewFile
    NewFile --> NewSection
    NewSection -.encapsulated.-> NewFV
    
    style Parse fill:#f9f9f9
    style NewFlashImage fill:#f9f9f9
```

**UEFI Firmware Parsing Pipeline**

Key parsing functions:
- `NewFlashImage`: Entry point for flash image parsing [pkg/uefi/flash.go:241-307]()
- `NewBIOSRegion`: Parses BIOS region and discovers firmware volumes [pkg/uefi/biosregion.go:82-132]()
- `NewFirmwareVolume`: Parses firmware volume header and files [pkg/uefi/firmwarevolume.go:194-296]()
- `NewFile`: Parses file header and sections [pkg/uefi/file.go:428-509]()
- `NewSection`: Parses section header and handles compression [pkg/uefi/section.go:356-482]()

Sources: [pkg/uefi/flash.go:241-307](), [pkg/uefi/biosregion.go:82-132](), [pkg/uefi/firmwarevolume.go:194-296]()

## Firmware Interface and Visitor Pattern

All firmware components implement the `Firmware` interface, enabling uniform traversal and manipulation:

```go
type Firmware interface {
    Buf() []byte
    SetBuf([]byte)
    Apply(Visitor) error
    ApplyChildren(Visitor) error
}
```

This interface allows the visitor pattern to traverse and modify the firmware tree:

```mermaid
graph TB
    Firmware["Firmware Interface"]
    FlashImage["FlashImage"]
    BIOSRegion["BIOSRegion"]
    FirmwareVolume["FirmwareVolume"]
    File["File"]
    Section["Section"]
    
    Visitor["Visitor Interface"]
    Table["Table Visitor"]
    Assemble["Assemble Visitor"]
    Find["Find Visitor"]
    
    Firmware --> FlashImage
    Firmware --> BIOSRegion
    Firmware --> FirmwareVolume
    Firmware --> File
    Firmware --> Section
    
    Visitor --> Table
    Visitor --> Assemble
    Visitor --> Find
    
    Visitor -.Apply.-> Firmware
```

**Firmware Interface and Visitor Pattern**

The visitor pattern is described in detail in [Visitor Pattern Framework](#4).

Sources: [pkg/uefi/flash.go:144-172](), [pkg/uefi/biosregion.go:146-159](), [pkg/uefi/firmwarevolume.go:119-132]()

## Assembly and Reconstruction

The `Assemble` visitor reconstructs firmware from the parsed tree structure:

```mermaid
graph BT
    Section["Section Assembly"]
    File["File Assembly"]
    FV["FirmwareVolume Assembly"]
    BIOSRegion["BIOSRegion Assembly"]
    FlashImage["FlashImage Assembly"]
    
    Section --> File
    File --> FV
    FV --> BIOSRegion
    BIOSRegion --> FlashImage
    
    SectionOps["Generate section header<br/>Compress if needed"]
    FileOps["Calculate file size<br/>Checksum header/body<br/>Add padding for alignment"]
    FVOps["Insert files with padding<br/>Update FV header<br/>Checksum header"]
    
    Section -.-> SectionOps
    File -.-> FileOps
    FV -.-> FVOps
```

**Assembly Process (Bottom-Up)**

Key assembly operations:
- **Section**: Generates binary header with size fields [pkg/uefi/section.go:301-344]()
- **File**: Checksums header and body, handles alignment [pkg/uefi/file.go:338-377]()
- **FirmwareVolume**: Inserts files with padding, updates checksums [pkg/visitors/assemble.go:56-178]()
- **FlashImage**: Assembles regions in order, validates gaps [pkg/visitors/assemble.go:432-495]()

Sources: [pkg/visitors/assemble.go:20-501](), [pkg/uefi/section.go:301-344](), [pkg/uefi/file.go:338-377]()

## Key Characteristics

### Erase Polarity

UEFI firmware has an "erase polarity" attribute that determines what value erased flash bytes contain:
- **0xFF**: Most common, flash erased to all 1s
- **0x00**: Flash erased to all 0s

The erase polarity is stored in the firmware volume attributes and must be set before parsing using `SetErasePolarity()`. Free space and padding are filled with bytes matching the erase polarity.

Sources: [pkg/uefi/firmwarevolume.go:134-140](), [pkg/visitors/assemble.go:40-46]()

### Alignment Requirements

Files within firmware volumes have alignment requirements specified in the file header:
- Files are aligned to 8-byte boundaries minimum
- File data can require alignment from 1 byte to 16MB
- Pad files (type `0xF0`) are inserted to meet alignment requirements

Sections are aligned to 4-byte boundaries within files.

Sources: [pkg/uefi/file.go:126-144](), [pkg/visitors/assemble.go:88-118]()

### Size Fields

Firmware structures use both 3-byte and extended size fields:
- **3-byte size**: Standard, stored as `[3]uint8`, max size 16MB-1
- **Extended size**: Used when size ≥ 16MB, stored as `uint64`

When a structure exceeds 16MB, the 3-byte size is set to `0xFFFFFF` and an extended size field follows.

Sources: [pkg/uefi/file.go:192-265](), [pkg/uefi/section.go:86-98]()

### Checksums

Multiple checksum types are used:
- **FV Header Checksum**: 16-bit checksum covering fixed header [pkg/uefi/firmwarevolume.go:63-76]()
- **File Header Checksum**: 8-bit checksum over header fields [pkg/uefi/file.go:242-255]()
- **File Body Checksum**: Optional 8-bit checksum over file data [pkg/uefi/file.go:356-360]()
- **NVAR Checksums**: Fletcher checksum for NVRAM entries [pkg/uefi/nvram.go:295-318]()

Sources: [pkg/visitors/assemble.go:166-175](), [pkg/uefi/file.go:338-377]()

## NVRAM Variable Storage

Some UEFI firmware stores NVRAM variables in a special format called NVAR. These are stored in raw files with the NVAR GUID: `cef5b9a3-476d-497f-9fdc-e98143e0422c`.

NVAR entries form a linked list with the following characteristics:
- Each entry has a header with signature `NVAR` (0x5241564E)
- Entries can be full (name + GUID + data), data-only (linked to previous entry), or link entries
- A GUID store at the end of the region reduces duplication
- Extended headers support checksums and timestamps

For details on NVRAM parsing and manipulation, see [NVRAM and Variables](#3.5).

Sources: [pkg/uefi/nvram.go:45-120](), [pkg/uefi/nvram.go:439-492](), [pkg/uefi/file.go:476-487]()

## Type System

Fiano uses a `TypedFirmware` wrapper to enable JSON marshaling/unmarshaling of the firmware tree while preserving type information:

```go
type TypedFirmware struct {
    Type  string
    Value Firmware
}
```

This allows the heterogeneous firmware tree to be serialized and deserialized correctly. The `MakeTyped()` function creates a wrapper by inferring the type name from the Go type.

Sources: [pkg/uefi/uefi.go:88-136]()

## Usage Example

```go
// Parse a firmware image
image, err := uefi.Parse(firmwareBytes)
if err != nil {
    return err
}

// Cast to FlashImage
flashImage := image.(*uefi.FlashImage)

// Access BIOS region
biosRegion := flashImage.Regions[0].Value.(*uefi.BIOSRegion)

// Access first firmware volume
fv := biosRegion.Elements[0].Value.(*uefi.FirmwareVolume)

// Traverse all files
for _, file := range fv.Files {
    fmt.Printf("File GUID: %s, Type: %s\n", 
        file.Header.GUID, file.Type)
}

// Use visitor pattern for operations
tableVisitor := &visitors.Table{}
err = image.Apply(tableVisitor)
```

For more examples of using visitors to manipulate firmware, see [Visitor Pattern Framework](#4).

Sources: [pkg/uefi/uefi.go:138-172]()

---

