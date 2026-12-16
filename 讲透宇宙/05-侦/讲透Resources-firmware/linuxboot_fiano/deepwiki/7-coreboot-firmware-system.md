<!-- source: DeepWiki mcp.deepwiki.com · repo linuxboot/fiano · page 7 Coreboot Firmware System · fetched 2026-11-16 -->

# Coreboot Firmware System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/golangci-lint.yml](.github/workflows/golangci-lint.yml)
- [.golangci.yml](.golangci.yml)
- [cmds/cbfs/cbfs.go](cmds/cbfs/cbfs.go)
- [cmds/cbfs/cbfs_test.go](cmds/cbfs/cbfs_test.go)
- [cmds/cbfs/testdata/coreboot.rom](cmds/cbfs/testdata/coreboot.rom)
- [pkg/cbfs/cbfs.go](pkg/cbfs/cbfs.go)
- [pkg/cbfs/data.go](pkg/cbfs/data.go)
- [pkg/cbfs/empty.go](pkg/cbfs/empty.go)
- [pkg/cbfs/file.go](pkg/cbfs/file.go)
- [pkg/cbfs/fns.go](pkg/cbfs/fns.go)
- [pkg/cbfs/image.go](pkg/cbfs/image.go)
- [pkg/cbfs/image_test.go](pkg/cbfs/image_test.go)
- [pkg/cbfs/master.go](pkg/cbfs/master.go)
- [pkg/cbfs/payload.go](pkg/cbfs/payload.go)
- [pkg/cbfs/stage.go](pkg/cbfs/stage.go)
- [pkg/cbfs/testdata/coreboot.rom](pkg/cbfs/testdata/coreboot.rom)
- [pkg/cbfs/types.go](pkg/cbfs/types.go)
- [pkg/intel/metadata/bg/key_signature.go](pkg/intel/metadata/bg/key_signature.go)
- [pkg/intel/microcode/microcode.go](pkg/intel/microcode/microcode.go)
- [pkg/intel/microcode/microcode_test.go](pkg/intel/microcode/microcode_test.go)

</details>



The Coreboot Firmware System provides support for parsing, analyzing, and manipulating Coreboot File System (CBFS) images. CBFS is an alternative firmware file system used in open-source coreboot firmware as a replacement for traditional BIOS implementations. This system enables inspection of CBFS images, extraction of firmware components, and modification operations.

For UEFI firmware parsing, see [UEFI Firmware System](#3). For Intel-specific firmware components, see [Intel Firmware System](#6).

## Overview

CBFS organizes firmware components into a file system structure embedded within a flash image. Each CBFS file has a header with metadata (type, size, compression) followed by the actual data. The system relies on Flash Map (FMAP) metadata to locate the COREBOOT region within the overall flash image, then parses individual files within that region.

The fiano implementation provides:
- Image-level parsing and reconstruction via the `Image` structure
- Type-specific file readers registered in a `SegReader` registry
- Compression support (LZMA, LZ4) for file data
- Command-line tools for inspection and extraction
- Modification operations (file removal)

Sources: [pkg/cbfs/types.go:1-332](), [pkg/cbfs/image.go:1-206]()

## CBFS Architecture

```mermaid
graph TB
    subgraph "Flash Image Structure"
        FlashImg["Flash Image<br/>(ROM file)"]
        FMAP["FMAP Metadata<br/>Flash Map Areas"]
        CorebootArea["COREBOOT Area<br/>fmap.Area"]
    end
    
    subgraph "CBFS Image - pkg/cbfs/types.go:323"
        Image["Image struct"]
        ImageFMAP["FMAP *fmap.FMap"]
        ImageArea["Area *fmap.Area"]
        ImageSegs["Segs []ReadWriter"]
        ImageData["Data []byte"]
    end
    
    subgraph "CBFS Files"
        MasterFile["Master Header<br/>TypeMaster (0x2)"]
        StageFile["Stage Files<br/>TypeStage (0x11)"]
        PayloadFile["Payload Files<br/>TypeSELF (0x20)"]
        RawFile["Raw Files<br/>TypeRaw (0x50)"]
        EmptyFile["Empty Space<br/>TypeDeleted (0x0/0xFFFFFFFF)"]
    end
    
    FlashImg --> FMAP
    FMAP --> CorebootArea
    CorebootArea --> Image
    
    Image --> ImageFMAP
    Image --> ImageArea
    Image --> ImageSegs
    Image --> ImageData
    
    ImageSegs --> MasterFile
    ImageSegs --> StageFile
    ImageSegs --> PayloadFile
    ImageSegs --> RawFile
    ImageSegs --> EmptyFile
```

Sources: [pkg/cbfs/types.go:323-331](), [pkg/cbfs/image.go:34-104]()

## Core Data Structures

### Image Structure

The `Image` struct represents a complete CBFS image and serves as the primary interface for all operations.

| Field | Type | Description |
|-------|------|-------------|
| `Segs` | `[]ReadWriter` | Ordered list of CBFS files in the image |
| `FMAP` | `*fmap.FMap` | Flash map structure containing area definitions |
| `FMAPMetadata` | `*fmap.Metadata` | Flash map metadata |
| `Area` | `*fmap.Area` | Pointer to the COREBOOT area within FMAP |
| `Data` | `[]byte` | Complete flash image binary data |

Sources: [pkg/cbfs/types.go:323-331]()

### File Structure

Each CBFS file consists of a header, optional attributes, and data.

```mermaid
graph LR
    subgraph "File Structure - pkg/cbfs/types.go:98"
        FileHdr["FileHeader<br/>24 bytes fixed"]
        FileName["Name<br/>variable length"]
        FileAttr["Attr []byte<br/>optional attributes"]
        FileData["FData []byte<br/>file contents"]
    end
    
    FileHdr --> FileName
    FileName --> FileAttr
    FileAttr --> FileData
    
    subgraph "FileHeader Fields - :90-96"
        Magic["Magic [8]byte<br/>'LARCHIVE'"]
        Size["Size uint32"]
        Type["Type FileType"]
        AttrOff["AttrOffset uint32"]
        SubHdrOff["SubHeaderOffset uint32"]
    end
    
    FileHdr --> Magic
    FileHdr --> Size
    FileHdr --> Type
    FileHdr --> AttrOff
    FileHdr --> SubHdrOff
```

Sources: [pkg/cbfs/types.go:90-104](), [pkg/cbfs/file.go:33-67]()

## File Type System

CBFS supports multiple file types, each with specific semantics and data formats. The system uses a registry pattern to associate types with readers.

### File Type Constants

| Constant | Value | Description |
|----------|-------|-------------|
| `TypeMaster` | 0x2 | CBFS master header with configuration |
| `TypeStage` | 0x11 | Executable stage (compressed code) |
| `TypeLegacyStage` | 0x10 | Legacy stage format |
| `TypeSELF` | 0x20 | Simple Executable and Linkable Format (payload) |
| `TypeRaw` | 0x50 | Raw binary data |
| `TypeBootBlock` | 0x1 | Boot block code |
| `TypeMicroCode` | 0x53 | CPU microcode updates |
| `TypeOptionRom` | 0x30 | Option ROM images |
| `TypeDeleted` | 0x0 | Deleted/empty space marker |
| `TypeDeleted2` | 0xFFFFFFFF | Alternative empty space marker |

Sources: [pkg/cbfs/types.go:36-61]()

### ReadWriter Interface and Registry

```mermaid
graph TB
    subgraph "Type Registry System"
        RWInterface["ReadWriter interface<br/>pkg/cbfs/types.go:316-321"]
        GetFile["GetFile() *File"]
        ReadMethod["Read(io.ReadSeeker) error"]
        WriteMethod["Write(io.Writer) error"]
        StringMethod["String() string"]
        
        RWInterface --> GetFile
        RWInterface --> ReadMethod
        RWInterface --> WriteMethod
        RWInterface --> StringMethod
    end
    
    subgraph "SegReader Registry - :17-32"
        SegReader["SegReader struct"]
        SegType["Type FileType"]
        SegNew["New func(*File) (ReadWriter, error)"]
        SegName["Name string"]
        
        SegReader --> SegType
        SegReader --> SegNew
        SegReader --> SegName
        
        Registry["SegReaders map[FileType]*SegReader"]
        RegisterFunc["RegisterFileReader()"]
    end
    
    subgraph "Concrete Implementations"
        MasterRec["MasterRecord<br/>pkg/cbfs/master.go:19-23"]
        StageRec["StageRecord<br/>pkg/cbfs/stage.go:67-70"]
        PayloadRec["PayloadRecord<br/>pkg/cbfs/payload.go:20-23"]
        EmptyRec["EmptyRecord<br/>pkg/cbfs/empty.go:21-28"]
    end
    
    RWInterface -.implements.-> MasterRec
    RWInterface -.implements.-> StageRec
    RWInterface -.implements.-> PayloadRec
    RWInterface -.implements.-> EmptyRec
    
    RegisterFunc --> Registry
    Registry --> SegReader
    SegNew --> RWInterface
```

Sources: [pkg/cbfs/types.go:17-32,316-321](), [pkg/cbfs/master.go:13-23](), [pkg/cbfs/stage.go:13-19,67-70](), [pkg/cbfs/payload.go:14-23](), [pkg/cbfs/empty.go:12-28]()

## Image Parsing Flow

The `NewImage` function orchestrates the parsing of a CBFS image by locating the COREBOOT region and iterating through files.

```mermaid
graph TD
    Start["NewImage(rs io.ReadSeeker)"]
    ReadAll["Read entire image<br/>io.ReadAll()"]
    ParseFMAP["fmap.Read()<br/>Parse FMAP structure"]
    FindArea["Find 'COREBOOT' area<br/>iterate f.Areas"]
    
    LoopStart["offset = 0"]
    SeekFile["Seek to offset"]
    ParseFile["NewFile(r)<br/>Parse file header"]
    CheckMagic{"Magic found?"}
    Advance16["offset += 16<br/>(align search)"]
    
    LookupType["Lookup SegReaders[f.Type]"]
    CreateReader["sr.New(f)<br/>Create ReadWriter"]
    ReadData["s.Read()<br/>Parse type-specific data"]
    AppendSeg["i.Segs = append(i.Segs, s)"]
    AlignOffset["offset = (offset + 15) & ^15<br/>(16-byte align)"]
    CheckEnd{"offset < Area.Size?"}
    
    ReturnImage["return *Image"]
    
    Start --> ReadAll
    ReadAll --> ParseFMAP
    ParseFMAP --> FindArea
    FindArea --> LoopStart
    
    LoopStart --> SeekFile
    SeekFile --> ParseFile
    ParseFile --> CheckMagic
    CheckMagic -->|No| Advance16
    Advance16 --> CheckEnd
    CheckMagic -->|Yes| LookupType
    
    LookupType --> CreateReader
    CreateReader --> ReadData
    ReadData --> AppendSeg
    AppendSeg --> AlignOffset
    AlignOffset --> CheckEnd
    
    CheckEnd -->|Yes| SeekFile
    CheckEnd -->|No| ReturnImage
```

Sources: [pkg/cbfs/image.go:34-104]()

## Compression Support

CBFS files can be compressed to reduce storage space. Compression is indicated through file attributes.

| Compression Type | Value | Implementation |
|------------------|-------|----------------|
| `None` | 0 | No compression |
| `LZMA` | 1 | LZMA compression via `pkg/compression` |
| `LZ4` | 2 | LZ4 compression via `pkg/compression` |

The `File.Compression()` method inspects file attributes to determine the compression type, and `File.Decompress()` handles decompression transparently.

Sources: [pkg/cbfs/types.go:19-25](), [pkg/cbfs/file.go:166-197]()

## File Attributes

Files can have variable-length attribute lists that provide additional metadata. Attributes are identified by tags.

```mermaid
graph LR
    AttrList["Attribute List<br/>File.Attr []byte"]
    
    subgraph "Attribute Types - pkg/cbfs/types.go:122-132"
        Compressed["Compressed (0x42435a4c)<br/>FileAttrCompression"]
        Hash["Hash (0x68736148)<br/>FileAttrHash"]
        Position["PSCB (0x42435350)<br/>FileAttrPos"]
        Alignment["ALCB (0x42434c41)<br/>FileAttrAlign"]
        StageHdr["SHCB (0x53746748)<br/>FileAttrStageHeader"]
    end
    
    AttrList --> Compressed
    AttrList --> Hash
    AttrList --> Position
    AttrList --> Alignment
    AttrList --> StageHdr
```

Sources: [pkg/cbfs/types.go:114-166](), [pkg/cbfs/file.go:131-164]()

## Command-Line Tool

The `cbfs` command provides inspection and extraction capabilities for CBFS images.

```mermaid
graph TD
    CLI["cbfs command<br/>cmds/cbfs/cbfs.go"]
    
    Open["cbfs.Open(filename)<br/>Open and parse image"]
    
    ListCmd["list command<br/>Display all files"]
    JSONCmd["json command<br/>JSON output"]
    ExtractCmd["extract command<br/>Extract to directory"]
    
    ListOut["i.String()<br/>Formatted table output"]
    JSONOut["json.MarshalIndent(i)<br/>Structured output"]
    ExtractLoop["Iterate i.Segs<br/>Write decompressed files"]
    
    CLI --> Open
    Open --> ListCmd
    Open --> JSONCmd
    Open --> ExtractCmd
    
    ListCmd --> ListOut
    JSONCmd --> JSONOut
    ExtractCmd --> ExtractLoop
```

**Usage Examples:**

```bash
# List all files in CBFS image
cbfs firmware.rom list

# Export to JSON for processing
cbfs firmware.rom json > cbfs.json

# Extract all files to directory
cbfs firmware.rom extract output_dir/
```

Sources: [cmds/cbfs/cbfs.go:26-86]()

## Image Modification

The `Image` structure supports modification operations, primarily file removal.

### Remove Operation

The `Image.Remove(name)` method removes a file by name and consolidates adjacent empty space. The removal process:

1. Locates the file by name in `Segs`
2. Cannot remove the master header (index 0) or final bootblock
3. Merges with adjacent deleted entries to create a single empty record
4. Updates the segment list with the consolidated empty space

After modification, `Image.Update()` writes changes back to the `Data` field, and `Image.WriteFile()` persists to disk.

Sources: [pkg/cbfs/image.go:164-205](), [pkg/cbfs/image.go:113-138](), [pkg/cbfs/image.go:106-111]()

## Key Functions and Entry Points

| Function | File | Purpose |
|----------|------|---------|
| `NewImage(rs io.ReadSeeker)` | pkg/cbfs/image.go:34 | Parse CBFS image from reader |
| `Open(name string)` | pkg/cbfs/cbfs.go:9 | Open and parse CBFS file |
| `NewFile(r io.ReadSeeker)` | pkg/cbfs/file.go:33 | Parse single CBFS file header |
| `RegisterFileReader(f *SegReader)` | pkg/cbfs/image.go:25 | Register type-specific reader |
| `Image.Remove(name string)` | pkg/cbfs/image.go:164 | Remove file from image |
| `Image.Update()` | pkg/cbfs/image.go:115 | Write modifications to Data |
| `Image.WriteFile(name, perm)` | pkg/cbfs/image.go:106 | Save image to file |
| `File.Compression()` | pkg/cbfs/file.go:168 | Get compression type |
| `File.Decompress()` | pkg/cbfs/file.go:185 | Decompress file data |

Sources: [pkg/cbfs/image.go:1-206](), [pkg/cbfs/cbfs.go:9-16](), [pkg/cbfs/file.go:33-197]()

## Integration with FMAP

CBFS relies on the Flash Map (FMAP) system to locate the COREBOOT region within a flash image. The parsing flow:

1. `fmap.Read()` locates and parses the FMAP structure
2. `NewImage()` searches for an area named "COREBOOT"
3. All CBFS parsing occurs within this area's offset and size boundaries
4. The `Image.Area` field maintains a reference to the COREBOOT area

This integration allows CBFS to coexist with other firmware regions (ME, BIOS, etc.) in a single flash image.

Sources: [pkg/cbfs/image.go:42-57]()

## Related Pages

For detailed information on specific topics, see:
- [CBFS Image Format](#7.1) - In-depth explanation of image structure and master records
- [CBFS File Types and Operations](#7.2) - Detailed guide to file types, compression, and operations
- [Command-Line Tools](#2) - Overview of all fiano command-line utilities
- [fmap - Flash Map Parser](#2.2) - Details on FMAP parsing and structure

---

