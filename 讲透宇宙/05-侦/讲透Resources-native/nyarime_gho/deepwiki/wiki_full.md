# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [README.md](README.md)
- [go.mod](go.mod)

</details>



`gho` is a pure-Go library and command-line interface (CLI) designed for reading, writing, parsing, and fixing Norton Ghost `GHO` disk images and associated spanned `.ghs` files [README.md:1-10](). Implemented entirely in Go without any C dependencies or CGo requirements, it provides a single-binary utility for interacting with Ghost 11.x through 12.x image formats [README.md:7-19]().

The codebase is organized as a Go module (`github.com/nyarime/gho`) targeting Go 1.21 and later [go.mod:1-3](). It exposes high-level APIs for image inspection, partition decompression, image creation, and header flag modifications [README.md:11-47]().

```mermaid
graph TD
    CLI["CLI Tool (cmd/gho)"] -->|Calls| Lib["Library API (github.com/nyarime/gho)"]
    Lib -->|Parser Pipeline| OpenFn["gho.Open()"]
    Lib -->|Creation Pipeline| CreateFn["gho.Create()"]
    Lib -->|Fixup Pipeline| FixupFn["gho.ModifyHeader()"]
    OpenFn --> ImgStruct["gho.Image Struct"]
    CreateFn --> WriterStruct["gho.Writer Struct"]
    FixupFn --> Cipher["CRC-16 Stream Cipher & PRNG"]

    subgraph "Code Entity Space"
    OpenFn
    CreateFn
    FixupFn
    ImgStruct
    WriterStruct
    Cipher
    end
```
*Sources: [README.md:1-47](), [go.mod:1-3]()*

## Key Capabilities and Supported Formats

The library supports multiple compression tiers and operational workflows, handling standard single-file images as well as multi-file span archives (`.ghs`) [README.md:11-20]().

| Ghost Version | Compression Type | Supported Operations |
|---|---|---|
| 11.x–12.x | None (`Z0`) | Read, Write [README.md:168]() |
| 11.x–12.x | Fast LZ (`Z1`) | Read, Write [README.md:169]() |
| 11.x–12.x | High/zlib (`Z3`–`Z9`) | Read, Write [README.md:170]() |
| Encrypted | CRC-16 Stream Cipher | Read, Write [README.md:171]() |
| Span Files | Multi-file (`.ghs`) | Read [README.md:172]() |

*Sources: [README.md:164-173]()*

```mermaid
graph TD
    UserOps["User Operations"] --> ReadPath["Read Path: gho.Open()"]
    UserOps --> WritePath["Write Path: gho.Create()"]
    UserOps --> FixupPath["Fixup Path: gho.ModifyHeader()"]

    ReadPath --> Decompress["Partition Decompression"]
    WritePath --> Compress["Block Compression Selection"]
    FixupPath --> HeaderMod["PRNG Cipher Header Mutation"]

    Decompress --> FastLZ["FastLZDecompress / ZlibDecompress"]
    Compress --> FastLZComp["FastLZCompress / ZlibCompress"]
    HeaderMod --> CRC16["CRC16Cipher"]

    subgraph "Code Execution Flow"
    ReadPath
    WritePath
    FixupPath
    Decompress
    Compress
    HeaderMod
    FastLZ
    FastLZComp
    CRC16
    end
```
*Sources: [README.md:65-121]()`*

## Child Pages & Detailed Documentation

This parent page serves as a high-level index for the `gho` codebase. Detailed technical specifications, structural layouts, and algorithm internals are documented in the following child pages:

- **[Getting Started](#1.1)** — Covers module installation via `go get`, building the CLI binary, `go.mod` configuration, repository layout, `.gitignore` rules, and the MIT licensing terms [README.md:21-29, 181-183]().
- **[GHO File Format Reference](#1.2)** — Details the low-level on-disk binary format, including the 512-byte file header, 10-byte record headers (`type`, `magic`, `body_len`), Track 0 records, partition descriptors, FEEF partition headers, continuation records, end records, and compressed block framing [README.md:122-154]().

*Sources: [README.md:21-29](), [README.md:122-154](), [README.md:181-183](), [go.mod:1-3]()*

---

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [LICENSE](LICENSE)
- [README.md](README.md)
- [go.mod](go.mod)

</details>



## Purpose and Scope
This page covers the technical setup for the `github.com/nyarime/gho` codebase. It details module configuration (`go.mod`), environment requirements, installation instructions for both the pure-Go library and the command-line interface (`gho`), repository layout, `.gitignore` rules, and licensing details.

Sources: `[go.mod:1-4]`, `[README.md:1-190]`, `[LICENSE:1-22]`, `[.gitignore:1-16]`

---

## Module Path and Prerequisites

The codebase is structured as a standalone Go module. The module path and Go language version constraints are declared in `go.mod`:

- **Module Path:** `github.com/nyarime/gho` [go.mod:1]
- **Language Version:** `go 1.21` [go.mod:3]
- **Dependencies:** Pure Go implementation with **no C dependencies** and **no CGo requirements** [README.md:9].

```go
module github.com/nyarime/gho

go 1.21
```

Sources: `[go.mod:1-4]`, `[README.md:7-9]`

---

## Installation and CLI Build

The module can be consumed as a standard Go library or installed as a standalone command-line binary. 

### Library Installation
To pull the `gho` package into an external Go module, run:
```bash
go get github.com/nyarime/gho
```
[README.md:23-26]

### CLI Tool Build and Installation
To compile and install the `gho` command-line tool into your `GOPATH/bin`:
```bash
go install github.com/nyarime/gho/cmd/gho@latest
```
[README.md:27-29]

```mermaid
graph TD
    User["Developer Terminal"] -->| "go get github.com/nyarime/gho" | ModCache["Go Module Cache"]
    User -->| "go install github.com/nyarime/gho/cmd/gho@latest" | CliBin["Compiled Binary (gho)"]
    ModCache -->| "go.mod (go 1.21)" | RootPkg["Package Root (github.com/nyarime/gho)"]
    RootPkg -->| "Imports cmd/gho" | CliBin
```
Sources: `[README.md:21-29]`, `[go.mod:1-4]`

---

## Repository Layout and File Exclusions

The repository layout separates core parsing, compression, and encryption engines from the CLI frontend (`cmd/gho`). 

### `.gitignore` Configuration
The `.gitignore` file explicitly excludes built binaries, IDE configurations, OS metadata, and local test image files (`*.gho` and `*.ghs`) to prevent accidental check-ins of large disk image artifacts [.gitignore:1-16].

```mermaid
graph TD
    RepoRoot["Repository Root"] --> GoMod["go.mod"]
    RepoRoot --> License["LICENSE"]
    RepoRoot --> GitIgnore[".gitignore"]
    RepoRoot --> Readme["README.md"]
    RepoRoot --> CmdDir["cmd/gho"]
    GitIgnore -->| "Excludes" | BinOutput["/gho (Binary)"]
    GitIgnore -->| "Excludes" | TestImages["*.gho / *.ghs (Disk Images)"]
    GitIgnore -->| "Excludes" | IDEFiles[".idea / .vscode / *.swp"]
```
Sources: `[.gitignore:1-16]`, `[go.mod:1-4]`, `[LICENSE:1-22]`, `[README.md:1-190]`

---

## Licensing

The codebase is distributed under the **MIT License**, permitting free use, modification, and distribution under standard terms [LICENSE:1-22].

- **Copyright holder:** Nyarime (2026) [LICENSE:3]
- **Terms:** Provided "AS IS" without warranty of any kind [LICENSE:15-17]

Sources: `[LICENSE:1-22]`, `[README.md:181-183]`

---

# Page: GHO File Format Reference

# GHO File Format Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [defines.go](defines.go)

</details>



## Purpose and Scope

This page provides a high-level overview of the on-disk binary layout of Norton Ghost GHO disk image files (`github.com/nyarime/gho`). It covers the primary structural components including the 512-byte file header, record framing conventions, Track 0 structures, FEEF partition headers, continuation records, and compressed block framing.

For detailed implementations of constants, struct definitions, and parsing routines, see [Constants, Types and Parsers (defines.go)](#1.2.1).

---

## File-Level Structure and Header

A GHO file begins with a 512-byte `FileHeader` structure [defines.go:91-100] that identifies the image format, compression algorithm, and volume type. The header must start with the magic value `FileMagic` (`0xEFFE`) [defines.go:39-42]. The parsing routine `ParseFileHeader` validates this magic number and extracts file metadata such as `FileType` and `Compression` [defines.go:149-167].

```mermaid
title File Header Parsing and Structure
graph TD
    DiskImage[""DiskImageFile""] -->|"Reads 512 Bytes"| ParseFileHeader[""ParseFileHeader()""]
    ParseFileHeader -->|"Validates Magic (0xEFFE)"| FileHeaderStruct[""FileHeader Struct""]
    FileHeaderStruct -->|"Exposes FileType & Compression"| OpenImg[""gho.Open()""]
```

Sources: `defines.go:39-42`, `defines.go:91-100`, `defines.go:149-167`

---

## Record Headers and Types

Following the initial file header, GHO files are organized into a sequence of variable-length records. Every record is preceded by a fixed 10-byte header (`Record`) [defines.go:49-50, 111-118] that encodes the record type, a verification magic value (`RecordMagic` = `0x012F18D8`) [defines.go:43-44], and the `BodyLen` [defines.go:115]. The function `ParseRecord` reads and validates these headers [defines.go:189-204].

Record type codes are defined in the low 16 bits of the type field [defines.go:28, 119-122], encompassing:
- `RecordTypeTrack0` (`0x0006`) [defines.go:64]
- `RecordTypePartition` (`0x0603`) [defines.go:65]
- `RecordTypeContinuation` (`0x0703`) [defines.go:66]
- `RecordTypeEnd` (`0x0023`) [defines.go:67]

```mermaid
title Record Header Framing and Parsing
graph TD
    ByteStream[""Image Byte Stream""] -->|"Parse 10 Bytes"| ParseRecord[""ParseRecord()""]
    ParseRecord -->|"Validates RecordMagic (0x012F18D8)"| RecordStruct[""Record Struct""]
    RecordStruct -->|"Evaluates TypeCode()"| RecordTypes[""RecordTypeTrack0 / RecordTypePartition / RecordTypeContinuation / RecordTypeEnd""]
```

Sources: `defines.go:28-31`, `defines.go:43-50`, `defines.go:63-68`, `defines.go:111-122`, `defines.go:189-204`

---

## Track 0, Partitions, and FEEF Headers

The image contains boot and partition metadata interspersed with data payloads. Track 0 data is prefixed by a 6-byte `Track0Header` (`Unknown1`, `Sectors`, `Unknown2`) [defines.go:84-89] before storing the MBR and boot sectors. MBR partition entries within the sector are extracted using `ParseMBRPartitions` [defines.go:206-221], returning an array of `MBRPartitionEntry` structs [defines.go:124-132].

Partition data records (`RecordTypePartition`) are followed by a 512-byte `PartitionHeader` (FEEF header) [defines.go:101-110, README.md:134] which governs block-level decompression settings for that specific partition. This header is parsed by `ParsePartitionHeader` [defines.go:169-187].

Sources: `defines.go:84-89`, `defines.go:101-110`, `defines.go:124-132`, `defines.go:169-187`, `defines.go:206-221`, `README.md:134`

---

## Compressed Block Framing

Data partitions are stored as a sequence of compressed or uncompressed blocks following the FEEF partition header. Each block is prefixed by a 2-byte little-endian `stored_len` value [defines.go:21-25] representing the total block length including the length field itself. Contiguous spans of blocks are tracked using the `Span` struct, which defines `DataStart` and `DataEnd` offsets within the file [defines.go:134-138].

Sources: `defines.go:21-25`, `defines.go:134-138`

---

## Child Page Reference

For low-level definitions of data structures, parsing functions, error codes, and field mappings, refer to the child page:
- [Constants, Types and Parsers (defines.go)](#1.2.1)

---

# Page: Constants, Types and Parsers (defines.go)

# Constants, Types and Parsers (defines.go)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [defines.go](defines.go)

</details>



This page details the fundamental constants, data structures, and parsing functions defined in `defines.go` [defines.go:1-231](). This file establishes the core vocabulary and initial parsing logic for interacting with GHO image files, including magic numbers, header sizes, record types, compression schemes, and the structures representing various components of the GHO format.

## GHO File Structure Overview

The `gho` package documentation provides a high-level overview of the GHO file structure, which is crucial for understanding the constants and types defined in `defines.go` [defines.go:7-31]().

```mermaid
graph TD
    A["GHO File"] --> B["512B File Header (FE EF 01 02)"];
    B --> C["Record Type 6: Track 0 / MBR Data"];
    C --> D["Record Type 0x0603: Partition Descriptor (20B body)"];
    D --> E["512B FEEF Partition Header (FE EF 02 02)"];
    E --> F["Compressed Blocks (2B stored_len + block_data)"];
    F --> G["Record Type 0x0703: Continuation (20B body)"];
    G --> H["512B FEEF Header"];
    H --> I["More Compressed Blocks..."];
    I --> J["Record Type 0x23: End Record (24B body)"];
```
**Diagram 1: GHO File Structure**

Sources:
- [defines.go:7-17]()

## Constants

The `defines.go` file defines several key constants that represent fixed values within the GHO file format.

| Constant Name        | Value        | Description                                                              |
| :------------------- | :----------- | :----------------------------------------------------------------------- |
| `FileMagic`          | `0xEFFE`     | The first 2 bytes of GHO file headers and FEEF partition headers.        |
| `RecordMagic`        | `0x012F18D8` | Appears at offset 4 in every record header.                              |
| `HeaderSize`         | `512`        | Size of the file header and FEEF partition headers, in bytes.            |
| `RecordHeaderSize`   | `10`         | Fixed size of a record header, in bytes.                                 |
| `BlockSize`          | `32768`      | Default decompressed block size, in bytes.                               |
| `MaxStoredLen`       | `33002`      | Maximum valid stored length for a compressed block (`BlockSize + 4` for uncompressed header `+ 2` for `stored_len`). |
| `FastLZHashSize`     | `4096`       | Hash table size used by the Fast LZ compression algorithm.               |

Sources:
- [defines.go:39-60]()

### Record Types

These constants define the specific types of records found within a GHO file. The record type is encoded in the low 16 bits of the `Type` field in a `Record` structure [defines.go:113]().

| Constant Name           | Value    | Description                     |
| :---------------------- | :------- | :------------------------------ |
| `RecordTypeTrack0`      | `0x0006` | Represents Track 0 / MBR data.  |
| `RecordTypePartition`   | `0x0603` | Describes a partition.          |
| `RecordTypeContinuation`| `0x0703` | Indicates a continuation of partition data, typically in spanned files. |
| `RecordTypeEnd`         | `0x0023` | Marks the end of the image data. |

Sources:
- [defines.go:63-67]()

### Compression Types

These constants define the various compression algorithms that can be used within a GHO file. This value is typically found in byte 3 of the file header [defines.go:95]() and partition header [defines.go:105]().

| Constant Name         | Value | Description                               |
| :-------------------- | :---- | :---------------------------------------- |
| `CompressionNone`     | `0`   | No compression.                           |
| `CompressionOld`      | `1`   | Older, unsupported compression type.      |
| `CompressionFast`     | `2`   | Fast LZ compression (Z1).                 |
| `CompressionHigh3`    | `3`   | High compression (Z3, zlib).              |
| `CompressionHigh4`    | `4`   | High compression (Z4, zlib).              |
| `CompressionHigh5`    | `5`   | High compression (Z5, zlib).              |
| `CompressionHigh6`    | `6`   | High compression (Z6, zlib).              |
| `CompressionHigh7`    | `7`   | High compression (Z7, zlib).              |
| `CompressionHigh8`    | `8`   | High compression (Z8, zlib).              |
| `CompressionHigh9`    | `9`   | High compression (Z9, zlib).              |

Sources:
- [defines.go:70-82]()

## Data Structures

The `defines.go` file defines several Go `struct` types that mirror the on-disk format of GHO files.

### `Track0Header`

The `Track0Header` struct represents a 6-byte mini-header that precedes the actual MBR data within a Track 0 record [defines.go:85-89]().

```go
type Track0Header struct {
	Unknown1 byte   // Usually 0x06
	Sectors  byte   // Sectors per track (e.g., 126)
	Unknown2 uint32 // Usually 0
}
```

Sources:
- [defines.go:85-89]()

### `FileHeader`

The `FileHeader` struct represents the initial 512-byte header of a GHO file [defines.go:92-99]().

```go
type FileHeader struct {
	Magic           uint16    // 0xEFFE
	FileType        byte      // 0x01=first file, 0x09=span file
	Compression     byte      // Compression type (0-9)
	ID              uint32    // CRC/timestamp identifier
	Flags           [3]byte   // bytes 8-10
	Raw             [512]byte // Full raw header
}
```

Sources:
- [defines.go:92-99]()

### `PartitionHeader`

The `PartitionHeader` struct represents the 512-byte FEEF partition header that precedes compressed partition data blocks [defines.go:102-109]().

```go
type PartitionHeader struct {
	Magic       uint16
	SubType     byte
	Compression byte
	ID          uint32
	Flags       [3]byte
	Raw         [512]byte
}
```

Sources:
- [defines.go:102-109]()

### `Record`

The `Record` struct represents the common header for all records within a GHO file [defines.go:112-117](). It includes methods for easy access to its components.

```go
type Record struct {
	Type    uint32 // Full type (low 16 = type code, high 16 = flags)
	Magic   uint32 // Should be RecordMagic
	BodyLen uint16
	Offset  int64  // File offset of this record
}
```

The `TypeCode()` method extracts the lower 16 bits of the `Type` field, which represents the actual record type code [defines.go:120-122]().

```go
func (r Record) TypeCode() uint16 {
	return uint16(r.Type & 0xFFFF)
}
```

Sources:
- [defines.go:112-122]()

### `MBRPartitionEntry`

The `MBRPartitionEntry` struct represents a single 16-byte entry in a Master Boot Record (MBR) partition table [defines.go:125-132]().

```go
type MBRPartitionEntry struct {
	Status   byte
	CHSStart [3]byte
	Type     byte
	CHSEnd   [3]byte
	LBAStart uint32
	LBASize  uint32
}
```

Sources:
- [defines.go:125-132]()

### `Span`

The `Span` struct defines a contiguous range of compressed blocks within a GHO file, typically associated with a partition's data [defines.go:135-138]().

```go
type Span struct {
	DataStart int64 // File offset where compressed blocks begin
	DataEnd   int64 // File offset where this span ends (next record)
}
```

Sources:
- [defines.go:135-138]()

## Errors

The `defines.go` file also declares common error types used throughout the `gho` package [defines.go:141-147]().

| Error Variable            | Description                                     |
| :------------------------ | :---------------------------------------------- |
| `ErrInvalidMagic`         | Returned when `FileMagic` is not found.         |
| `ErrInvalidRecordMagic`   | Returned when `RecordMagic` is not found.       |
| `ErrUnsupportedCompression` | Returned for unsupported compression types.     |
| `ErrCorruptBlock`         | Returned when a compressed block is malformed.  |
| `ErrTruncated`            | Returned when data ends unexpectedly.           |

Sources:
- [defines.go:141-147]()

## Parsing Functions

`defines.go` provides initial parsing functions for the primary header structures. These functions take a byte slice and return the corresponding struct, or an error if parsing fails.

### `ParseFileHeader`

The `ParseFileHeader` function parses a 512-byte byte slice into a `FileHeader` struct [defines.go:150-167](). It validates the `FileMagic` and checks for sufficient data length.

```mermaid
graph TD
    A["Input: data []byte (512 bytes)"] --> B{{"len(data) < HeaderSize?"}};
    B -- "Yes" --> C["Return nil, ErrTruncated"];
    B -- "No" --> D["Read magic: binary.LittleEndian.Uint16(data[0:2])"];
    D --> E{{"magic != FileMagic?"}};
    E -- "Yes" --> F["Return nil, ErrInvalidMagic"];
    E -- "No" --> G["Create FileHeader struct 'h'"];
    G --> H["Populate h.Magic, h.FileType, h.Compression, h.ID"];
    H --> I["Copy data[8:11] to h.Flags"];
    I --> J["Copy data[:HeaderSize] to h.Raw"];
    J --> K["Return h, nil"];
```
**Diagram 2: `ParseFileHeader` Data Flow**

Sources:
- [defines.go:150-167]()

### `ParsePartitionHeader`

The `ParsePartitionHeader` function parses a 512-byte byte slice into a `PartitionHeader` struct [defines.go:169-187](). Similar to `ParseFileHeader`, it validates `FileMagic` and data length.

```mermaid
graph TD
    A["Input: data []byte (512 bytes)"] --> B{{"len(data) < HeaderSize?"}};
    B -- "Yes" --> C["Return nil, ErrTruncated"];
    B -- "No" --> D["Read magic: binary.LittleEndian.Uint16(data[0:2])"];
    D --> E{{"magic != FileMagic?"}};
    E -- "Yes" --> F["Return nil, ErrInvalidMagic"];
    E -- "No" --> G["Create PartitionHeader struct 'h'"];
    G --> H["Populate h.Magic, h.SubType, h.Compression, h.ID"];
    H --> I["Copy data[8:11] to h.Flags"];
    I --> J["Copy data[:HeaderSize] to h.Raw"];
    J --> K["Return h, nil"];
```
**Diagram 3: `ParsePartitionHeader` Data Flow**

Sources:
- [defines.go:169-187]()

### `ParseRecord`

The `ParseRecord` function reads a record header from a byte slice and an associated file offset, returning a `Record` struct [defines.go:190-204](). It validates `RecordMagic` and data length.

```mermaid
graph TD
    A["Input: data []byte, offset int64"] --> B{{"len(data) < RecordHeaderSize?"}};
    B -- "Yes" --> C["Return nil, ErrTruncated"];
    B -- "No" --> D["Create Record struct 'r'"];
    D --> E["Populate r.Type from data[0:4]"];
    E --> F["Populate r.Magic from data[4:8]"];
    F --> G["Populate r.BodyLen from data[8:10]"];
    G --> H["Set r.Offset = offset"];
    H --> I{{"r.Magic != RecordMagic?"}};
    I -- "Yes" --> J["Return nil, ErrInvalidRecordMagic"];
    I -- "No" --> K["Return r, nil"];
```
**Diagram 4: `ParseRecord` Data Flow**

Sources:
- [defines.go:190-204]()

### `ParseMBRPartitions`

The `ParseMBRPartitions` function extracts up to four `MBRPartitionEntry` structs from a 512-byte MBR byte slice [defines.go:206-221](). It first checks for the MBR boot signature (`0x55AA`) at offsets 510-511.

```mermaid
graph TD
    A["Input: mbr []byte (512 bytes)"] --> B{{"len(mbr) < 512?"}};
    B -- "Yes" --> C["Return nil"];
    B -- "No" --> D{{"mbr[510] != 0x55 || mbr[511] != 0xAA?"}};
    D -- "Yes" --> E["Return nil"];
    D -- "No" --> F["Initialize entries []MBRPartitionEntry"];
    F --> G{"For i = 0 to 3"};
    G --> H["Calculate offset: off = 446 + i*16"];
    H --> I["Create MBRPartitionEntry 'e'"];
    I --> J["Populate e.Status, e.Type, e.LBAStart, e.LBASize"];
    J --> K["Append e to entries"];
    K --> G;
    G --> L["Return entries"];
```
**Diagram 5: `ParseMBRPartitions` Data Flow**

Sources:
- [defines.go:206-221]()

---

# Page: Reading Images

# Reading Images

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [reader.go](reader.go)

</details>



This page provides a high-level overview of how `gho` reads and parses GHO image files. It covers the initial opening of a file, the process of scanning and interpreting records, discovering partitions, and the subsequent decompression and verification of partition data. For spanned images, it outlines the mechanism for handling multiple `.ghs` files. Detailed explanations for each of these steps are provided in linked child pages.

## Image Parsing Pipeline

The core of reading a GHO image begins with the `Open` function [reader.go:41-60](), which initializes an `Image` struct [reader.go:10-22]() and triggers the `parse` method [reader.go:88-207](). This pipeline involves:
1. Reading the initial `FileHeader` [reader.go:90-98]().
2. Iteratively scanning the file for `RecordMagic` [reader.go:211-231]() to locate individual records.
3. Handling different record types: `RecordTypeTrack0` [reader.go:128-142](), `RecordTypePartition` [reader.go:144-171](), `RecordTypeContinuation` [reader.go:173-196](), and `RecordTypeEnd` [reader.go:198-200]().
4. Constructing `PartitionInfo` [reader.go:24-30]() objects, which include `PartitionHeader` and `Span` details.

For details on the `Image` struct, the `Open` function, record scanning with `findNextRecord`, and the handling of various record types, see [Image Parsing Pipeline](#2.1).

### Image Parsing Flow
```mermaid
graph TD
    A["gho.Open(path)"] --> B["os.Open(path)"];
    B --> C{"File Opened?"};
    C -- No --> E["Error"];
    C -- Yes --> D["Image{file, fileLen}"];
    D --> F["img.parse()"];
    F --> G["Read FileHeader (512B)"];
    G --> H["Loop: findNextRecord(offset)"];
    H --> I{"Record Found?"};
    I -- No / EOF --> J["Return Image"];
    I -- Yes --> K["Parse Record Header"];
    K --> L{Record Type?};
    L -- Track0 --> M["Read Track0 body, store in img.Track0"];
    L -- Partition --> N["Read Partition Descriptor"];
    N --> O["Read FEEF PartitionHeader"];
    O --> P["Determine DataSpan (start to next record)"];
    P --> Q["Add PartitionInfo to img.Partitions"];
    L -- Continuation --> R["Read Continuation body"];
    R --> S["Append DataSpan to last PartitionInfo"];
    L -- End --> T["Store EndRecord, Exit Loop"];
    L -- Other --> U["Skip Record Body"];
    M --> H;
    Q --> H;
    S --> H;
    U --> H;
```
Sources:
- [reader.go:41-60]()
- [reader.go:10-22]()
- [reader.go:88-207]()
- [reader.go:90-98]()
- [reader.go:211-231]()
- [reader.go:128-142]()
- [reader.go:144-171]()
- [reader.go:173-196]()
- [reader.go:198-200]()
- [reader.go:24-30]()

## Partition Decompression and Verification

Once partitions are identified and their data spans are known, the actual partition data can be accessed. The `DecompressPartition` method (not shown in provided code, but implied by the overall structure) is responsible for iterating through the compressed blocks within a partition's spans. This process involves:
1. Reading `stored_len` framing to determine block sizes.
2. Applying a decryption hook if the image is encrypted (checked via `IsEncrypted` [reader.go:68-70]() and password set via `SetPassword` [reader.go:62-65]()).
3. Dispatching to the appropriate decompression algorithm, such as FastLZ or Zlib, based on the compression type indicated in the partition header.
4. Optionally verifying the decompressed data, often by writing it to `io.Discard` to check for integrity without storing it.

For a detailed breakdown of the `DecompressPartition` block loop, `stored_len` framing, decryption, and dispatch to compression engines, see [Partition Decompression and Verification](#2.2).

Sources:
- [reader.go:68-70]()
- [reader.go:62-65]()

## Spanned Images (.ghs)

GHO images can be split across multiple files, typically with `.ghs` extensions. `gho` handles these "spanned" images through a specialized `OpenSpanned` function (not shown in provided code). This function is responsible for:
1. Discovering all related span files (e.g., `image.gho`, `image.ghs`, `image.ghs001`, etc.).
2. Virtually concatenating these files using a `multiReaderAt` to present them as a single contiguous stream to the parser.
3. Handling a 512-byte header skip in subsequent `.ghs` files, as only the first file contains the full `FileHeader`.
4. Managing temporary files if necessary for certain operations and ensuring their cleanup upon `Close` [reader.go:74-85]().

For details on `OpenSpanned`, the `findSpanFiles` discovery process, `multiReaderAt` concatenation, and temporary file management, see [Spanned Images (.ghs)](#2.3).

Sources:
- [reader.go:74-85]()

---

# Page: Image Parsing Pipeline

# Image Parsing Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [defines.go](defines.go)
- [reader.go](reader.go)

</details>



The Image Parsing Pipeline is responsible for initializing an `Image` instance from a Norton Ghost GHO file path, reading and validating the 512-byte file header, scanning the record stream chunk-by-chunk using magic-byte alignment, extracting Track 0 / MBR data, discovering partition descriptors and FEEF partition headers, and constructing span boundaries across file continuation records.

Sources: `[reader.go:10-22]`, `[reader.go:41-60]`, `[reader.go:88-207]`, `[defines.go:39-60]()`

---

## Image Struct and Lifecycle

The `Image` struct serves as the primary handle for an open GHO file. It maintains pointers to parsed headers, extracted raw Track 0 data, partition descriptors, and internal references for file I/O and span reconstruction.

```go
type Image struct {
	Header      *FileHeader
	Track0      []byte          // Raw Track 0 data (MBR at offset 6)
	Track0Hdr   Track0Header    // 6-byte mini-header
	Partitions  []PartitionInfo // Partition descriptors
	EndRecord   *Record
	file        *os.File
	fileLen     int64  // Cached file size
	password    string // For encrypted images
	spanTmpPath string // Temp file for spanned images (cleaned up on Close)
	spanReader  io.Closer // For multiReaderAt cleanup
}
```
Sources: `[reader.go:10-22]()`

Images are instantiated via the `Open` function, which opens the target file, queries its length via `Stat`, and invokes `img.parse()` to read the file structure `[reader.go:41-60]()`. The `SetPassword` method registers a decryption key prior to block decompression, while `IsEncrypted` delegates header inspection to check for encryption flags `[reader.go:62-71]()`. The `Close` method releases the underlying `os.File`, any active `spanReader`, and cleans up temporary span files (`[reader.go:73-86]()`).

Sources: `[reader.go:41-86]()`

```mermaid
graph TD
    A["Open(path string)"] --> B["os.Open(path)"]
    B --> C["file.Stat()"]
    C --> D["Image{file, fileLen}"]
    D --> E["img.parse()"]
    E --> F["ParseFileHeader"]
    E --> G["findNextRecord"]
    
    sub:Lifecycle
    H["Image.Close()"] --> I["spanReader.Close()"]
    H --> J["file.Close()"]
    H --> K["os.Remove(spanTmpPath)"]
```
Sources: `[reader.go:41-86]`, `[reader.go:88-207]()`

---

## Record Scanning and Chunked Alignment (`findNextRecord`)

GHO files interleave records consisting of a 10-byte record header and a variable-length body `[defines.go:26-31]()`. Because records are not strictly indexed at fixed offsets, the parser scans the file stream using `findNextRecord` to locate the record magic value `0x012F18D8` at offset 4 of every candidate header `[reader.go:211-231]`, `[defines.go:43]()`.

The scanning algorithm reads chunks of size `scanChunkSize` (65536 bytes) via `ReadAt` and searches for matching record magic sequences `[reader.go:209-231]()`. Once a candidate offset is found, `ParseRecord` reads and validates the 10-byte header structure (`Type`, `Magic`, `BodyLen`) and assigns its file offset `[defines.go:189-204]()`.

Sources: `[reader.go:209-231]`, `[defines.go:43]`, `[defines.go:189-204]()`

---

## Track 0, Partition, and Continuation Handling

Inside `img.parse()`, a continuous loop consumes records based on their low 16-bit type code (`rec.TypeCode()`) `[reader.go:88-207]`, `[defines.go:120-122]()`:

* **`RecordTypeTrack0` (`0x0006`)**: Reads the record body containing a 6-byte `Track0Header` (`Unknown1`, `Sectors`, `Unknown2`) followed by the raw MBR and track sectors `[reader.go:129-142]`, `[defines.go:64]`, `[defines.go:84-89]()`.
* **`RecordTypePartition` (`0x0603`)**: Reads the 20-byte partition descriptor body (`PartitionInfo.DescBody`), advances the offset, and parses the subsequent 512-byte `PartitionHeader` (FEEF header with magic `0xEFFE`) `[reader.go:144-161]`, `[defines.go:65]`, `[defines.go:101-109]`, `[defines.go:169-187]()`. The compressed block payload begins immediately following the FEEF header and extends until the next record marker `[reader.go:162-170]()`.
* **`RecordTypeContinuation` (`0x0703`)**: Handles continuation records that extend partition data across block boundaries or multiple span files `[reader.go:172-196]`, `[defines.go:66]()`. It accounts for nested 512-byte file headers if a continuation crosses a span file boundary `[reader.go:179-184]()`, appending a new `Span` to the current partition `[reader.go:192-195]()`.
* **`RecordTypeEnd` (`0x0023`)**: Captures the final end record and terminates the parsing loop `[reader.go:198-201]`, `[defines.go:67]()`.

Sources: `[reader.go:88-207]`, `[defines.go:62-68]`, `[defines.go:84-89]`, `[defines.go:101-109]`, `[defines.go:169-187]()`

```mermaid
graph TD
    A["Image.parse()"] --> B["ParseFileHeader(hdrBuf)"]
    B --> C["findNextRecord()"]
    C --> D["ParseRecord(recBuf)"]
    D --> E{"rec.TypeCode()"}
    
    E -->|"RecordTypeTrack0 (0x0006)"| F["Read Track0 Body & Track0Header"]
    E -->|"RecordTypePartition (0x0603)"| G["Read Partition Descriptor & ParsePartitionHeader"]
    E -->|"RecordTypeContinuation (0x0703)"| H["Read Continuation Body & Append Span"]
    E -->|"RecordTypeEnd (0x0023)"| I["Store EndRecord & Return"]
    E -->|"Default"| J["Skip Record Body"]
```
Sources: `[reader.go:88-207]`, `[defines.go:62-68]`

---

## PartitionInfo, Spans, and MBR Partition Tables

Each discovered partition is represented by a `PartitionInfo` struct holding its raw descriptor, FEEF partition header, and an array of data `Span` structures `[reader.go:24-30]()`. A `Span` defines a contiguous range of compressed blocks bounded by `DataStart` and `DataEnd` file offsets `[defines.go:134-138]()`. The helper method `TotalCompressedSize()` sums the lengths of all component spans `[reader.go:33-39]()`.

```go
type PartitionInfo struct {
	Descriptor *Record          // Type 0x0603 record
	Header     *PartitionHeader // FEEF partition header
	Spans      []Span           // Data spans (may span multiple continuation records)
	DescBody   [20]byte         // Raw descriptor body
}

type Span struct {
	DataStart int64 // File offset where compressed blocks begin
	DataEnd   int64 // File offset where this span ends (next record)
}
```
Sources: `[reader.go:24-30]`, `[defines.go:134-138]()`

Partition table entries embedded within Track 0 are parsed via `ParseMBRPartitions`, which inspects the 512-byte MBR sector for the boot signature (`0x55AA` at offset 510) and extracts up to four 16-byte partition table entries (`MBRPartitionEntry`) starting at offset 446 `[defines.go:206-221]()`.

Sources: `[defines.go:206-221]()`

```mermaid
graph LR
    A["Image"] --> B["Partitions []PartitionInfo"]
    B --> C["PartitionInfo"]
    C --> D["Descriptor *Record (0x0603)"]
    C --> E["Header *PartitionHeader (FEEF)"]
    C --> F["Spans []Span"]
    F --> G["Span{DataStart, DataEnd}"]
    
    H["Track0 []byte"] --> I["ParseMBRPartitions()"]
    I --> J["MBRPartitionEntry[]"]
```
Sources: `[reader.go:10-30]`, `[defines.go:206-221]()`

---

# Page: Partition Decompression and Verification

# Partition Decompression and Verification

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [fastlz.go](fastlz.go)
- [reader.go](reader.go)
- [zlib.go](zlib.go)

</details>



## Purpose and Scope
This section covers the technical implementation of partition data processing within the `gho` library (`https://github.com/nyarime/gho`), specifically focusing on how compressed data blocks within partition spans are read, decrypted, decoded, and verified. It details the iterative block decompression loop, `stored_len` framing conventions, the decryption hook for encrypted images, codec dispatching between FastLZ (`Z1`) and Zlib (`Z3–Z9`), and partition integrity verification using `io.Discard`.

Sources: [reader.go:1-231](), [zlib.go:1-65](), [fastlz.go:1-166]()

---

## Partition Spans and Block Loop Architecture
Partition data in a Norton Ghost image is distributed across one or more data spans defined during image parsing [reader.go:24-30](). Each `PartitionInfo` struct contains a slice of `Span` objects that demarcate byte offsets (`DataStart` and `DataEnd`) within the underlying image file or spanned `.ghs` segments [reader.go:25-30](). 

During decompression, the engine iterates through these spans, reading blocks sequentially. Each compressed block adheres to a specific framing structure consisting of a header (identifying compression type and stored length) followed by the payload.

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Partition Descriptor"] --> B["Span Collection"]
        B --> C["Block Stream Loop"]
        C --> D["Decryption Hook"]
        D --> E["Codec Dispatch"]
    end
    subgraph "Code Entity Space"
        A --> F["gho.PartitionInfo"]:::code
        F --> G["gho.Span"]:::code
        C --> H["gho.Image.parse"]:::code
        D --> I["gho.IsEncrypted"]:::code
        E --> J["gho.FastLZDecompress"]:::code
        E --> K["gho.ZlibDecompress"]:::code
    end
    classDef code font-family:monospace;
```
*Figure 1: Mapping partition processing concepts to internal code structures.*

Sources: [reader.go:24-40](), [reader.go:144-171]()

---

## Decryption Hook and Framing
Before blocks are passed to individual decompression codecs, encrypted images invoke a decryption pass. Images indicate encryption status via image header flags evaluated by `IsEncrypted` [reader.go:68-71](). 

When processing encrypted blocks, a stream cipher (such as the CRC-16 stream cipher) intercepts the raw bytes read from the span stream. The decryption hook decrypts the block frame in-place or into a working buffer before `stored_len` framing and block headers are parsed.

```mermaid
graph TD
    DataSource["Raw Span Data"] --> ReadBlock["Read Block Header & Payload"]
    ReadBlock --> CheckEnc{"Image.IsEncrypted()"}
    CheckEnc -->|Yes| Decrypt["Apply CRC16Cipher Decryption"]
    CheckEnc -->|No| ParseFraming["Evaluate stored_len & Codec Type"]
    Decrypt --> ParseFraming
    ParseFraming --> Dispatch{"Compression Type"}
    Dispatch -->|Z1 FastLZ| FastLZ["gho.FastLZDecompress"]
    Dispatch -->|Z3-Z9 Zlib| Zlib["gho.ZlibDecompress"]
```
*Figure 2: Data flow through decryption and block parsing.*

Sources: [reader.go:68-71](), [fastlz.go:8-40](), [zlib.go:13-30]()

---

## Codec Dispatch: FastLZ vs Zlib
Once block framing is validated and decrypted, the engine inspects the block type indicator (typically `byte[0] == 1` for uncompressed blocks or specific codec identifiers) to dispatch the payload to the appropriate decompression routine [fastlz.go:13-40](), [zlib.go:13-30]().

### FastLZ (`Z1`) Decompression
Blocks compressed with Norton Ghost's custom Fast LZ variant (`Z1`) are routed to `FastLZDecompress` [fastlz.go:8-24](). 
- **Control Words**: Uses 16-bit control words where bit flags indicate literal bytes or match references [fastlz.go:17-20]().
- **Hash Table**: Maintains a 4096-entry hash table initialized with `fastLZSentinel` to track LZ77 match positions without excessive memory allocation [fastlz.go:3-48]().

### Zlib (`Z3–Z9`) Decompression
Blocks compressed using standard Zlib deflate algorithms are routed to `ZlibDecompress` [zlib.go:13-17]().
- **Pool Reuse**: Utilizes a package-level `sync.Pool` (`zlibReaderPool`) to recycle `zlib.Resetter` instances, minimizing GC pressure during high-throughput extraction [zlib.go:10-12](), [zlib.go:36-61]().
- **Uncompressed Fallback**: If `byte[0] == 1`, the block payload is copied directly to the destination buffer without decompression [zlib.go:23-30]().

Sources: [fastlz.go:8-166](), [zlib.go:10-65]()

---

## Verification via `io.Discard`
To validate partition integrity without writing potentially gigabytes of extracted disk images to disk, the `gho` verification pipeline streams decompressed partition blocks directly into `io.Discard`.

- **Stream Validation**: The verification loop reads every span belonging to a `PartitionInfo`, passes them through the decryption hook, decompresses them via the respective codec (`FastLZDecompress` or `ZlibDecompress`), and writes the output destination to an `io.Writer` initialized as `io.Discard`.
- **Error Propagation**: Any corruption detected via checksum mismatches, truncated blocks (`ErrTruncated`), or malformed control sequences (`ErrCorruptBlock`) halts the stream and returns an explicit error.

Sources: [fastlz.go:25-39](), [zlib.go:18-29]()

---

---

# Page: Spanned Images (.ghs)

# Spanned Images (.ghs)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [span.go](span.go)

</details>



## Purpose and Scope

Norton Ghost splits large disk images across multiple files when they exceed storage limits or configured partition sizes. The primary file uses the `.gho` extension, while subsequent continuation files use the `.ghs` extension (`FileType=0x01` vs span files) [span.go:12-16](). 

This section details how the library discovers span files, creates a virtual concatenated reader (`multiReaderAt`) across multiple file handles while stripping the 512-byte headers from continuation files, and uses a streaming temporary-file workaround to interface with the existing `Image` parsing pipeline [span.go:21-39,span.go:79-124,span.go:204-260]().

---

## Span Discovery and Opening Pipeline

When opening an image, the client can call `OpenSpanned(primaryPath)` [span.go:23] to automatically detect and aggregate multi-part archives. 

### Implementation Details

1. **Primary Open**: `OpenSpanned` first calls `Open(primaryPath)` to parse the primary `.gho` header [span.go:24-27]().
2. **File Type Validation**: If `img.Header.FileType` is not `0x01`, no spans are expected, and the single image is returned directly [span.go:29-31]().
3. **Discovery**: `findSpanFiles(primaryPath)` [span.go:43] scans the directory of the primary file, extracting the base stem, filtering out directory entries and non-`.ghs` files, matching filenames that share the primary file's stem prefix, and sorting them lexicographically [span.go:44-76]().
4. **Transition**: If span files are discovered, the initial primary file handle is closed, and `openWithSpans` is invoked [span.go:33-39]().

```mermaid
graph TD
    A["OpenSpanned(primaryPath string)"] --> B["Open(primaryPath)"]
    B --> C{{"img.Header.FileType == 0x01?"}}
    C -- "No" --> D["Return *Image (Single File)"]
    C -- "Yes" --> E["findSpanFiles(primaryPath)"]
    E --> F{{"len(spanFiles) > 0?"}}
    F -- "No" --> D
    F -- "Yes" --> G["img.Close()"]
    G --> H["openWithSpans(primaryPath, spanFiles)"]

    style OpenSpanned file:span.go
    style findSpanFiles file:span.go
    style openWithSpans file:span.go
```
*Figure 1: Natural Language Space to Code Entity Space mapping for `OpenSpanned` and span file discovery.*

Sources: [span.go:23-77]()

---

## Virtual Concatenation (`multiReaderAt`)

Because span files contain internal framing headers, reading them sequentially requires skipping header blocks on all files past the primary index [span.go:79-88](). The `multiReaderAt` struct implements an `io.ReaderAt` interface over a slice of open `*os.File` instances [span.go:81-85]().

### Offset Mapping and Header Stripping

- **Header Skip**: During `newMultiReaderAt(paths []string)` [span.go:89], each file is stat'd [span.go:102]. For indices `i > 0` (span files), `HeaderSize` (512 bytes) is subtracted from the effective file size [span.go:113-116]().
- **Cumulative Offsets**: A table of cumulative virtual offsets (`m.offsets`) is maintained so that any virtual read offset can be translated to a physical file index and local file offset [span.go:83,span.go:90-123]().
- **`ReadAt` Resolution**: `multiReaderAt.ReadAt(p, off)` [span.go:127] determines which underlying file contains the requested virtual offset using reverse lookup on `m.offsets`, adjusts the target position by adding `HeaderSize` if `fileIdx > 0`, and reads chunks across file boundaries transparently [span.go:143-191]().

```mermaid
graph TD
    A["multiReaderAt.ReadAt(p []byte, off int64)"] --> B["Locate fileIdx via m.offsets"]
    B --> C["Calculate posInVirt = virtOff - m.offsets[fileIdx]"]
    C --> D{{"fileIdx > 0?"}}
    D -- "Yes" --> E["posInFile = posInVirt + HeaderSize"]
    D -- "No" --> F["posInFile = posInVirt"]
    E --> G["m.files[fileIdx].ReadAt(...)"]
    F --> G
    G --> H{{"More bytes needed?"}}
    H -- "Yes" --> B
    H -- "No" --> I["Return totalRead, err"]

    style multiReaderAt file:span.go
    style ReadAt file:span.go
```
*Figure 2: Natural Language Space to Code Entity Space mapping for virtual `io.ReaderAt` address translation.*

Sources: [span.go:79-202]()

---

## Temporary File Workaround and Lifecycle

The current `Image` parser relies directly on `*os.File` and its `ReadAt` method [span.go:204-208](). To support spanned images without rewriting the core parsing engine to use abstract `io.ReaderAt` interfaces, `openWithSpans` implements a streaming temporary file workaround [span.go:204-260]().

### Workflow

1. **Virtual Initialization**: `newMultiReaderAt` creates the unified multi-file reader handle [span.go:212]().
2. **Temp File Allocation**: `os.CreateTemp` generates a temporary file on disk with the pattern `gho-spanned-*.gho` [span.go:218]().
3. **Streaming Copy**: Data is streamed from the `multiReaderAt` instance into the temporary file in 1MB chunks (`1024 * 1024` bytes) [span.go:225-248]().
4. **Parsing & Cleanup**: `Open(tmpPath)` parses the materialized temporary file [span.go:252](). The temporary file path is saved in `img.spanTmpPath` [span.go:258]() so that subsequent lifecycle closes can remove the temporary file from disk.

Sources: [span.go:209-260]()

---

# Page: Writing Images

# Writing Images

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [fixup.go](fixup.go)
- [writer.go](writer.go)

</details>



## Purpose and Scope

This page provides an architectural overview of the GHO image write path and header modification utilities. The write pipeline handles the creation of valid Norton Ghost disk images, sequence management via `Writer` [writer.go:17-23](), record serialization, compression, optional CRC-16 encryption, and post-creation header flag manipulation via `ModifyHeader` [fixup.go:35-91]().

This is a parent page. Detailed implementations are covered in the child pages:
- [Writer Internals](#3.1)
- [Header Fixup (ghofixup replication)](#3.2)

---

## 3.1. Writer Internals Overview

The `Writer` struct [writer.go:17-23]() manages the creation of a new GHO image file. Initialization occurs through `Create` or `NewWriter` [writer.go:25-46](), which immediately serializes the 512-byte file header via `writeFileHeader` [writer.go:73-82](). 

The writer processes structural records sequentially:
- **Track 0 / MBR data:** Written as type-6 records via `WriteTrack0` [writer.go:87-94]().
- **Partition data:** Streamed through `WritePartition` [writer.go:96-140](), which chunks raw partition streams into `BlockSize` blocks, dispatches compression (`FastLZCompress` or `ZlibCompress`) inside `writeBlock` [writer.go:142-182](), applies optional `CRC16Cipher` encryption, and prefixes each block with a 2-byte `stored_len` header.
- **Finalization:** The file is concluded via `Close` [writer.go:208-219](), which appends a `RecordTypeEnd` marker.

For deep dives into block loop mechanics, compression selection, and record framing, see [Writer Internals](#3.1).

```mermaid
---
title: "GHO Write Path Execution Flow"
---
graph TD
    A["Create path"] -->|calls| B["NewWriter writer.go:35-46"]
    B -->|invokes| C["writeFileHeader writer.go:73-82"]
    D["Writer writer.go:17-23"] -->|WriteTrack0 writer.go:87-94| E["writeRecord writer.go:184-206"]
    D -->|WritePartition writer.go:96-140| F["writeBlock writer.go:142-182"]
    F -->|applies| G["FastLZCompress or ZlibCompress"]
    F -->|applies| H["NewCRC16Cipher writer.go:117"]
    D -->|Close writer.go:208-219| E
```

Sources: [writer.go:1-219]()

---

## 3.2. Header Fixup Overview

The `ModifyHeader` function [fixup.go:35-91]() replicates the functionality of Norton Ghost's `ghofixup.exe` utility, enabling in-place modification of GHO file headers. It supports three primary modes:
- `FixupCD` ("cd"): Sets the spanned/CD bit at file offset 584 [fixup.go:12-15]().
- `FixupCDOff` ("cd-"): Clears the spanned/CD bit at offset 584 [fixup.go:12-15]().
- `FixupSpan` ("span"): Toggles the CD flag byte at header offset 55 [fixup.go:12-15]().

Because GHO headers are protected by a PRNG-based word-rotation cipher using the seed `0xFA08FD9E` [fixup.go:17-22](), `ModifyHeader` reads the header region, decrypts it in-place using `decryptHeader` [fixup.go:117-125](), applies the bitwise modification, re-encrypts using `encryptHeader` [fixup.go:127-136](), and writes the updated bytes back using `f.WriteAt` [fixup.go:87]().

For detailed PRNG byte calculations, word rotation implementations, and file offset mappings, see [Header Fixup (ghofixup replication)](#3.2).

```mermaid
---
title: "Header Fixup and PRNG Cipher Pipeline"
---
graph TD
    A["ModifyHeader fixup.go:35-91"] -->|reads header| B["io.ReadFull fixup.go:57"]
    B -->|passes bytes| C["decryptHeader fixup.go:117-125"]
    C -->|uses PRNG| D["fixupPRNG fixup.go:93-112"]
    C -->|modifies data| E["Bitwise Operations fixup.go:71-81"]
    E -->|passes bytes| F["encryptHeader fixup.go:127-136"]
    F -->|uses PRNG| D
    F -->|writes back| G["f.WriteAt fixup.go:87"]
```

Sources: [fixup.go:1-136]()

---

# Page: Writer Internals

# Writer Internals

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [file_helpers.go](file_helpers.go)
- [writer.go](writer.go)

</details>



This section covers the internal mechanics of image creation and writing within the `gho` library. It details the `Writer` struct lifecycle, header initialization, partition data chunking, block compression/encryption dispatch, record formatting, and file finalization.

---

## 1. The `Writer` Struct and Lifecycle

The `Writer` struct encapsulates an underlying `io.WriteSeeker` along with configuration state such as the compression algorithm, image identifier (`id`), optional password for encryption, and a running tally of written bytes (`written`) [writer.go:17-23]().

### Initialization Flow

To start writing an image, callers invoke either `Create` (which wraps `createFile`) or `NewWriter` directly [writer.go:25-46]():

* **`createFile(path string)`**: A thin wrapper around `os.Create` that initializes a new file on disk [file_helpers.go:5-8]().
* **`Create(path string, compression byte)`**: Opens the file at the given path and delegates to `NewWriter` [writer.go:25-32]().
* **`NewWriter(w io.WriteSeeker, compression byte)`**: Initializes a `Writer` instance with a default image ID of `0x12345678` and immediately writes the 512-byte GHO file header via `writeFileHeader()` [writer.go:34-46]().

```mermaid
graph TD
    A["Create(path, compression)"] --> B["createFile(path)"]
    B --> C["NewWriter(w, compression)"]
    C --> D["writeFileHeader()"]
    D --> E["Writer ready"]

    style A fill:#fff,stroke:#000,stroke-width:2px
    style B fill:#fff,stroke:#000,stroke-width:2px
    style C fill:#fff,stroke:#000,stroke-width:2px
    style D fill:#fff,stroke:#000,stroke-width:2px
    style E fill:#fff,stroke:#000,stroke-width:2px
```
*Sources: [writer.go:25-46](), [file_helpers.go:5-8]()*

### Header Management and Metadata Updates

* **`writeFileHeader()`**: Constructs a 512-byte header buffer (`HeaderSize`). It writes the file magic (`FileMagic`), file type (`0x01` for single files), compression byte, and the 4-byte little-endian image ID [writer.go:73-82]().
* **`SetID(id uint32)`**: Updates the image identifier mid-stream. It seeks back to offset `4` in the underlying stream, overwrites the 4-byte ID field using little-endian encoding, and restores the write pointer back to the end of the file [writer.go:48-66]().
* **`SetPassword(password string)`**: Registers a password string on the `Writer` struct. This activates the `CRC16Cipher` hook for subsequent partition blocks [writer.go:68-71]().

---

## 2. Writing Records and Track 0

All non-header contents in a GHO file are encapsulated inside records. The low-level record serialization is handled by `writeRecord(recType uint16, body []byte)` [writer.go:184-206]().

### Record Framing
`writeRecord` prepends a 10-byte record header (`RecordHeaderSize`) consisting of:
1. **Record Type** (4 bytes, little-endian): e.g., `RecordTypeTrack0`, `RecordTypePartition`, or `RecordTypeEnd`.
2. **Record Magic** (4 bytes, little-endian): `RecordMagic`.
3. **Body Length** (2 bytes, little-endian): Length of the subsequent body payload.

If the body length exceeds `0xFFFF`, an error is returned [writer.go:184-187]().

### Track 0 Serialization
MBR and boot sectors are written using `WriteTrack0(track0Data []byte, sectors byte)` [writer.go:84-94]():
* Constructs a mini-header body where byte `0` is set to `0x06` and byte `1` contains the sector count.
* Appends raw MBR/track data starting at offset `6`.
* Dispatches the payload using `gw.writeRecord(RecordTypeTrack0, body)` [writer.go:93]().

```mermaid
graph TD
    A["WriteTrack0(track0Data, sectors)"] --> B["Build mini-header: type 0x06 + sectors"]
    B --> C["writeRecord(RecordTypeTrack0, body)"]
    C --> D["Write 10-byte RecordHeader"]
    C --> E["Write body payload to io.WriteSeeker"]

    style A fill:#fff,stroke:#000,stroke-width:2px
    style B fill:#fff,stroke:#000,stroke-width:2px
    style C fill:#fff,stroke:#000,stroke-width:2px
    style D fill:#fff,stroke:#000,stroke-width:2px
    style E fill:#fff,stroke:#000,stroke-width:2px
```
*Sources: [writer.go:84-94](), [writer.go:184-206]()*

---

## 3. Partition Data Flow and Block Compression

Partitions are streamed into the writer block-by-block via `WritePartition(r io.Reader)` [writer.go:96-140]().

### Partition Lifecycle Execution
1. Writes an initial partition descriptor record (`RecordTypePartition`) with a 20-byte descriptor body [writer.go:98-101]().
2. Writes a secondary FEEF-style file header (`512` bytes) mirroring the main file header configuration [writer.go:103-112]().
3. Initializes a `CRC16Cipher` if a password has been configured via `SetPassword` [writer.go:114-121]().
4. Enters a read loop, reading chunks of size `BlockSize` from `r` and passing them to `writeBlock` [writer.go:123-137]().

### Block Compression and Encryption (`writeBlock`)

The `writeBlock(data []byte, cipher *CRC16Cipher)` function processes each chunk according to the selected compression level [writer.go:142-182]():

* **Compression Selection**:
  * `CompressionNone`: Passes raw data through [writer.go:146-147]().
  * `CompressionFast`: Compresses using `FastLZCompress` [writer.go:148-149]().
  * `CompressionHigh3` through `CompressionHigh9`: Dispatches to `ZlibCompress` with the corresponding level [writer.go:150-153]().
* **Encryption**: If a cipher instance is present, `cipher.Encrypt(blockData)` is executed in-place on the compressed buffer [writer.go:158-161]().
* **Stored Length Framing**: Calculates `storedLen = len(blockData) + 2` [writer.go:164](). If it exceeds `0xFFFF`, an error is returned [writer.go:165-167](). It writes the 2-byte stored length prefix followed by the block data itself [writer.go:169-180]().

```mermaid
graph TD
    A["WritePartition(r io.Reader)"] --> B["writeRecord(RecordTypePartition)"]
    B --> C["Write 512B FEEF Header"]
    C --> D["Read BlockSize chunk from io.Reader"]
    D --> E{"EOF reached?"}
    E -- No --> F["writeBlock(buf, cipher)"]
    F --> G["Compress data (FastLZ / Zlib)"]
    G --> H{"cipher != nil?"}
    H -- Yes --> I["cipher.Encrypt(blockData)"]
    H -- No --> J["Write 2-byte stored_len"]
    I --> J
    J --> K["Write blockData to io.WriteSeeker"]
    K --> D
    E -- Yes --> L["Return nil"]

    style A fill:#fff,stroke:#000,stroke-width:2px
    style B fill:#fff,stroke:#000,stroke-width:2px
    style C fill:#fff,stroke:#000,stroke-width:2px
    style D fill:#fff,stroke:#000,stroke-width:2px
    style E fill:#fff,stroke:#000,stroke-width:2px
    style F fill:#fff,stroke:#000,stroke-width:2px
    style G fill:#fff,stroke:#000,stroke-width:2px
    style H fill:#fff,stroke:#000,stroke-width:2px
    style I fill:#fff,stroke:#000,stroke-width:2px
    style J fill:#fff,stroke:#000,stroke-width:2px
    style K fill:#fff,stroke:#000,stroke-width:2px
    style L fill:#fff,stroke:#000,stroke-width:2px
```
*Sources: [writer.go:96-182]()*

---

## 4. Closing the Image

To properly terminate a GHO file, `Close()` performs the final record write and underlying resource cleanup [writer.go:208-219]():

* Emits a termination record by calling `gw.writeRecord(RecordTypeEnd, endBody[:])`, where `endBody` is a 24-byte zero-initialized array [writer.go:210-213]().
* Checks if the underlying `io.WriteSeeker` implements `io.Closer`. If so, it invokes `closer.Close()` to finalize the file descriptor [writer.go:215-217]().

Sources: [writer.go:208-219]()

---

# Page: Header Fixup (ghofixup replication)

# Header Fixup (ghofixup replication)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [fixup.go](fixup.go)

</details>



This section details the implementation of `ModifyHeader` [fixup.go:35-91] within the `gho` library, which replicates the functionality of Norton Ghost's legacy `ghofixup.exe` utility. The feature allows modification of disk image header flags (such as spanned CD-ROM status bits) in-place without requiring a full decompression or recreation of the archive.

## Overview of Header Fixup

Norton Ghost uses an encrypted header region for configuration and spanning metadata. The `gho` library replicates the proprietary PRNG stream cipher and word-rotation logic found in `ghofixup.exe` to decode, modify, and re-encode headers.

The `ModifyHeader` function supports three distinct modes:
* `cd`: Sets the spanned/CD bit (`0x01`) at file offset 584 (extended header area).
* `cd-`: Clears the spanned/CD bit at file offset 584.
* `span`: Toggles the CD flag byte (`0x01`) at header offset 55.

Sources: [fixup.go:10-34]()

```mermaid
graph TD
    A["ModifyHeader path mode"] --> B{Mode Check}
    B -->|FixupSpan| C["Read 512 Bytes HeaderSize"]
    B -->|FixupCD / FixupCDOff| D["Read 1024 Bytes fixupExtended"]
    C --> E["Verify FileMagic"]
    D --> E
    E --> F["decryptHeader hdr"]
    F --> G{Apply Mode}
    G -->|cd| H["hdr[584] |= 0x01"]
    G -->|cd-| I["hdr[584] &^= 0x01"]
    G -->|span| J["hdr[55] ^= 0x01"]
    H --> K["encryptHeader hdr"]
    I --> K
    J --> K
    K --> L["f.WriteAt hdr, 0"]
```
*Diagram: Control flow and data transformation in `ModifyHeader`.*

Sources: [fixup.go:35-91]()

---

## PRNG Cipher and Word Rotations

The header encryption scheme uses a pseudo-random number generator (PRNG) initialized with a fixed seed (`0xFA08FD9E`) derived from `ghofixup.exe` reverse-engineering [fixup.go:17-21].

### PRNG Implementation

The generator state updates iteratively using a 32-bit right-rotation and addition [fixup.go:108-112]:

```go
func (p *fixupPRNG) next() uint32 {
	rotated := (p.state >> 7) | (p.state << (32 - 7))
	p.state += rotated
	return p.state
}
```

Sources: [fixup.go:108-112]()

### Decryption and Encryption

The cipher operates on 16-bit little-endian words starting at offset `2` (skipping the initial 2-byte file magic) [fixup.go:117-136]. Each word is rotated left (for decryption) or right (for encryption) by an amount determined by `p.next() & 7`.

```mermaid
graph TD
    sub:CodeEntitySpace["Code Entity Space"]
    sub:CodeEntitySpace --> A["ModifyHeader"]
    sub:CodeEntitySpace --> B["newFixupPRNG"]
    sub:CodeEntitySpace --> C["decryptHeader"]
    sub:CodeEntitySpace --> D["encryptHeader"]
    
    A -->|"Calls"| C
    A -->|"Calls"| D
    C -->|"Uses"| B
    D -->|"Uses"| B
    B -->|"Advances state via next()"| E["fixupPRNG struct"]
```
*Diagram: Relationship between `ModifyHeader`, cipher routines, and the `fixupPRNG` structure.*

Sources: [fixup.go:35-136]()

| Function | Role | Operation per Word | Sources |
| :--- | :--- | :--- | :--- |
| `decryptHeader` | Unmasks header for modification | `word = (word << key) \| (word >> (16 - key))` | [fixup.go:117-125]() |
| `encryptHeader` | Restores obfuscation before writing | `word = (word >> key) \| (word << (16 - key))` | [fixup.go:127-136]() |
| `fixupPRNG` | Generates per-word rotation key (`key = state & 7`) | State update with `ROR(state, 7)` | [fixup.go:93-112]() |

Sources: [fixup.go:93-136]()

---

## In-Place Modification via `WriteAt`

To preserve file integrity and avoid rewriting the entire disk image (which can be gigabytes in size), `ModifyHeader` opens the target file with read-write permissions (`os.O_RDWR`) [fixup.go:36]:

1. **Stat & Size Validation**: Verifies that the file size is at least equal to `readSize` (`512` bytes for `span`, `1024` bytes for `cd`/`cd-`) [fixup.go:48-54].
2. **Read**: Loads only the header region into memory [fixup.go:56-59].
3. **Decode & Modify**: Decrypts the byte slice, applies bitwise modifications at the target offsets (`55` or `584`), and re-encrypts [fixup.go:68-84].
4. **`WriteAt`**: Flushes the modified buffer back to disk starting precisely at file offset `0` using `f.WriteAt(data, 0)` [fixup.go:86-89].

Sources: [fixup.go:35-91]()

Sources: [fixup.go:35-91]()

---

# Page: Compression and Encryption Engines

# Compression and Encryption Engines

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crypto.go](crypto.go)
- [fastlz.go](fastlz.go)
- [zlib.go](zlib.go)

</details>



## Purpose and Scope

This page provides a high-level overview of the block-level compression codecs (`Z1` Fast LZ and `Z3–Z9` Zlib) and the password-dependent CRC-16 stream cipher (`CRC16Cipher`) used across both the read and write paths of the `gho` codebase. 

In Norton Ghost GHO disk images, data blocks are either stored raw or compressed using custom variants of LZ77 (Fast LZ) or standard Zlib. When encryption is enabled, blocks and headers are further processed using a CRC-16 keystream.

```
Title: "CompressionAndEncryptionArchitecture"

graph TD
    subgraph "ReadPath"
        Open["gho.Open / DecompressPartition"] --> CheckEnc{"IsEncrypted(header)"}
        CheckEnc -->|Yes| Decrypt["CRC16Cipher.Decrypt"]
        CheckEnc -->|No| ParseBlock["Parse Block Header"]
        Decrypt --> ParseBlock
        ParseBlock -->|Z1| FastDecomp["FastLZDecompress"]
        ParseBlock -->|Z3-Z9| ZlibDecomp["ZlibDecompress"]
    end

    subgraph "WritePath"
        Create["gho.NewWriter / WritePartition"] --> SelectComp{"writeBlock"}
        SelectComp -->|FastLZ| FastComp["FastLZCompress"]
        SelectComp -->|Zlib| ZlibComp["ZlibCompress"]
        FastComp --> CheckWriteEnc{"Password Set?"}
        ZlibComp --> CheckWriteEnc
        CheckWriteEnc -->|Yes| Encrypt["CRC16Cipher.Encrypt"]
        CheckWriteEnc -->|No| FinalWrite["Write to Disk"]
        Encrypt --> FinalWrite
    end

    style Open fill:none,stroke:#000,stroke-width:1px
    style Create fill:none,stroke:#000,stroke-width:1px
```
Sources: [fastlz.go:8-166](), [zlib.go:13-95](), [crypto.go:18-98]()

---

## 4.1 Fast LZ (Z1) Decompressor

The Fast LZ decompressor implements a custom LZ77 compression variant reverse-engineered from Norton Ghost 11.5.1 [fastlz.go:8-23](). It uses a 4096-entry hash table initialized with a sentinel buffer (`fastLZSentinel`) to map literal runs and match references efficiently [fastlz.go:3-48]().

For deep technical details on control words, token packing, and match copying logic, see [Fast LZ (Z1) Decompressor](#4.1).

Sources: [fastlz.go:1-173]()

---

## 4.2 Fast LZ (Z1) Compressor

The Fast LZ compressor mirrors the decompressor's token layout, packing literals and match references into 16-bit control words while maintaining hash-table synchronization [fastlz.go:1-173](). If the compression ratio fails to reduce block size, it falls back to storing the block uncompressed (indicated by `byte[0] == 1`) [zlib.go:15-30]().

For deep technical details on token generation and hash state updates, see [Fast LZ (Z1) Compressor](#4.2).

Sources: [fastlz.go:1-173](), [zlib.go:11-95]()

---

## 4.3 Zlib (Z3–Z9) Codec

The Zlib codec handles standard compression levels `Z3` through `Z9` via `ZlibCompress` and `ZlibDecompress` [zlib.go:13-95](). To minimize heap allocations during bulk extraction operations, `ZlibDecompress` utilizes a global `sync.Pool` (`zlibReaderPool`) for reader reuse [zlib.go:10-64]().

For deep technical details on block header handling, pool management, and error semantics, see [Zlib (Z3–Z9) Codec](#4.3).

Sources: [zlib.go:1-95]()

---

## 4.4 CRC-16 Stream Cipher

Encryption in GHO archives is handled by `CRC16Cipher`, a stream cipher based on the CRC-16/ARC polynomial (`0xA001`) [crypto.go:8-37](). The password initializes the CRC state, and each plaintext or ciphertext byte updates the running state while generating the XOR keystream [crypto.go:39-78](). Header encryption flags are verified using `IsEncrypted` [crypto.go:88-98]().

For deep technical details on state initialization, in-place `Encrypt`/`Decrypt` routines, and header flag detection, see [CRC-16 Stream Cipher](#4.4).

Sources: [crypto.go:1-98]()

---

# Page: Fast LZ (Z1) Decompressor

# Fast LZ (Z1) Decompressor

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [fastlz.go](fastlz.go)

</details>



## Purpose and Scope

This page documents the Fast LZ (Z1) decompression engine implemented in `fastlz.go`. The engine processes custom LZ77-compressed blocks encountered in Norton Ghost GHO disk images. It handles 16-bit control words, a 4096-entry hash table for fast match lookups, literal runs, match references, and a sentinel buffer fallback mechanism.

Sources: [fastlz.go:1-173]()

---

## Block Framing and Control Words

The decompressor entry point is `FastLZDecompress`, which inspects the first byte of the input buffer (`data[0]`) to determine if the block is stored uncompressed or compressed [fastlz.go:24-40]():

- **Uncompressed Block (`data[0] == 1`)**: The engine extracts the uncompressed payload starting at offset `4` (`data[4:4+n]`), validating bounds against `dst` and `compLen` [fastlz.go:30-40]().
- **Compressed Block (`data[0] != 1`)**: The engine processes the block using 16-bit control words loaded dynamically from the input stream [fastlz.go:58-66]().

Control words are loaded into a bit-shift register initialized with a sentinel bit (`0x10000`) to trigger an initial reload [fastlz.go:54-66](). For each token (up to 16 tokens per control word, or 1 token if near the end of the source buffer), the least significant bit of `control` dictates the operation [fastlz.go:68-80]():
- `control & 1 != 0`: **Match Reference** [fastlz.go:80]()
- `control & 1 == 0`: **Literal Byte** [fastlz.go:137]()

```mermaid
graph TD
    Start["FastLZDecompress(data, compLen, dst)"] --> CheckType{"data[0] == 1?"}
    CheckType -->|Yes| Uncompressed["Copy uncompressed payload from data[4:4+n]"]
    CheckType -->|No| InitHash["Initialize hashTable with sentinelIdx (-1)"]
    InitHash --> ControlLoop["Load 16-bit control word if control == 1"]
    ControlLoop --> TokenEval{"control & 1 != 0?"}
    TokenEval -->|Yes| MatchRef["Process Match Reference (hashIdx + extraLen)"]
    TokenEval -->|No| LiteralByte["Process Literal Byte (dst[outPos] = data[src])"]
    MatchRef --> ShiftControl["control >>= 1"]
    LiteralByte --> ShiftControl
    ShiftControl --> EndCheck{"src < srcEnd?"}
    EndCheck -->|Yes| ControlLoop
    EndCheck -->|No| Done["Return outPos, nil"]

    sub:Sources["Sources: fastlz.go:24-166"]
    style sub:Sources fill:none,stroke:none
```
Sources: [fastlz.go:24-166]()

---

## Hash Table and Sentinel Buffer

To reconstruct LZ77 matches without excessive CPU overhead, the decompressor maintains a 4096-entry integer hash table (`hashTable`) [fastlz.go:42-48]():

- **Sentinel Index (`sentinelIdx = -1`)**: Uninitialized hash entries point to `-1` [fastlz.go:44]().
- **Sentinel Buffer (`fastLZSentinel`)**: When a match reference points to a hash index containing `-1`, the decompressor falls back to reading bytes from the predefined string literal `[]byte("123456789012345678")` [fastlz.go:3-6](), [fastlz.go:101-106](). If the match length exceeds the sentinel buffer length, it pads with zeroes [fastlz.go:104-106]().

The hash function `fastLZHash` computes a rolling 3-byte hash index used to populate and query the hash table during literal and match processing [fastlz.go:168-173]():

$$\text{v} = b_2 \oplus (16 \times (b_1 \oplus (16 \times b_0)))$$
$$h = \left(\frac{-24993 \times \text{v}}{16}\right) \pmod{4096}$$

```mermaid
graph TD
    CodeEntitySpace["Code Entity Space: fastLZHash & Hash Table"] --> CallHash["fastLZHash(b0, b1, b2)"]
    CallHash --> CalcV["v := int32(b2) ^ (16 * (int32(b1) ^ (16 * int32(b0))))"]
    CalcV --> CalcH["h := int((uint32(int32(-24993)*v) >> 4) & 0xFFF)"]
    CalcH --> UpdateTable["hashTable[h] = pos"]
    
    UpdateTable --> MatchResolution{"matchPos == sentinelIdx?"}
    MatchResolution -->|Yes| UseSentinel["Read from fastLZSentinel bytes"]
    MatchResolution -->|No| UseDst["Read from dst[matchPos + j]"]

    sub:Sources["Sources: fastlz.go:3-6, 101-114, 168-173"]
    style sub:Sources fill:none,stroke:none
```
Sources: [fastlz.go:3-6](), [fastlz.go:101-114](), [fastlz.go:168-173]()

---

## Literal Runs and Match References

The inner decoding loop handles two distinct token types governed by the control word bits:

### Match References
When `control & 1 != 0`, the engine reads a 2-byte token from `data[src]` and `data[src+1]` [fastlz.go:80-88]():
- `hashIdx`: extracted from `b1` and the upper nibble of `b0` (`int(b1) | (int(b0&0xF0) << 4)`) [fastlz.go:89]().
- `extraLen`: extracted from the lower nibble of `b0` (`int(b0 & 0x0F)`) [fastlz.go:90]().
- Total bytes copied is calculated as `3 + extraLen` [fastlz.go:96]().
- After copying the match, accumulated literal runs are committed to the hash table, and the hash entry for `hashIdx` is updated to point to the match start position [fastlz.go:120-136]().

### Literal Bytes
When `control & 1 == 0`, a single raw byte is copied from `data[src]` to `dst[outPos]` [fastlz.go:137-145]():
- `literalRun` counter is incremented [fastlz.go:142]().
- When `literalRun` reaches 3, a hash entry is created for the 3-byte sequence ending at the current position, and the run counter is reset to 2 to support overlapping hash updates [fastlz.go:148-154]().

Sources: [fastlz.go:80-155]()

---

# Page: Fast LZ (Z1) Compressor

# Fast LZ (Z1) Compressor

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [fastlz.go](fastlz.go)
- [fastlz_compress.go](fastlz_compress.go)

</details>



This page covers the implementation details of the Fast LZ (Z1) compression engine (`gho` format version Z1), focusing on `FastLZCompress`, `fastLZCompressInner` token/control-bit packing, hash-table synchronization with the decompressor, and uncompressed fallback logic [fastlz_compress.go:3-130]().

## Purpose and Scope

The Fast LZ compressor implements the compression half of Norton Ghost's custom LZ77-based Z1 codec. It works in lockstep with `FastLZDecompress` [fastlz.go:8-166]() by strictly mirroring how the decompressor updates its 4096-entry hash table [fastlz.go:42-48](), token control-bit packing, and literal/match processing. If a compressed block fails to achieve size reduction or falls below minimum length thresholds, it gracefully falls back to an uncompressed block container [fastlz_compress.go:10-23]().

---

## 1. Compression Pipeline & Uncompressed Fallback

When `FastLZCompress` is invoked on a source buffer `src`, it subjects the data to size validation checks and determines whether compression is worthwhile [fastlz_compress.go:10-23]().

```
+---------------------------------------------------------+
|                  FastLZCompress(src)                    [fastlz_compress.go:10]
+---------------------------------------------------------+
                           |
            +--------------+--------------+
            |                             |
      len(src) == 0               len(src) < 18
            |                             |
     (Return nil)                [fastlzStoreUncompressed] [fastlz_compress.go:25]
                                          |
                                    (Return out)
```

### Fallback Rules
1. **Empty Input**: If `len(src) == 0`, it returns `nil` [fastlz_compress.go:11-13]().
2. **Short Input**: If `len(src) < 18`, compression overhead outweighs benefits; it immediately wraps the data using `fastLZStoreUncompressed` [fastlz_compress.go:14-16]().
3. **Expansion Check**: If `fastLZCompressInner` produces a compressed buffer larger than or equal to `len(src) + 4`, it discards the result and falls back to `fastLZStoreUncompressed` [fastlz_compress.go:18-21]().

Sources: [fastlz_compress.go:10-30]()

---

## 2. Token and Control-Bit Packing (`fastLZCompressInner`)

The compressed format organizes streams into blocks prefixed with a 4-byte header (where byte `0` is `1` for uncompressed and `0` for compressed streams) followed by sequences of 16-bit control words and token data [fastlz_compress.go:34-35](), [fastlz.go:13-16]().

### Control-Bit Mechanism
* Every 16-bit control word dictates the type of up to 16 sequential tokens.
* Bit set to `1`: Represents a **match reference** (stored as a 2-byte token comprising hash index and extra length) [fastlz_compress.go:80-87]().
* Bit set to `0`: Represents a **literal byte** (stored as a single raw byte) [fastlz_compress.go:107]().

```
Diagram: Token Control-Bit Packing Flow
+---------------------------------------------------------------------------------+
|                       fastLZCompressInner(src []byte)                           [fastlz_compress.go:32]
+---------------------------------------------------------------------------------+
                                       |
                   +-------------------+-------------------+
                   | Initialize hashTable to -1 (sentinel) | [fastlz_compress.go:39-42]
                   +---------------------------------------+
                                       |
                                       v
                   +---------------------------------------+
                   | Loop while pos < n (batches of <=16)  | [fastlz_compress.go:51-56]
                   +---------------------------------------+
                                       |
            +--------------------------+--------------------------+
            | Match found? (ml >= 3)                              | Literal byte
            v                                                     v
+-----------------------+                             +-----------------------+
| Pack match token (2B) |                             | Append literal byte   |
| Set control bit = 1   |                             | Increment literalRun  |
| Update hash table     |                             | Set control bit = 0   |
+-----------------------+                             +-----------------------+
            |                                                     |
            +--------------------------+--------------------------+
                                       |
                                       v
                   +---------------------------------------+
                   | Append 16-bit control word & tokens   | [fastlz_compress.go:125-126]
                   +---------------------------------------+
```

Sources: [fastlz_compress.go:32-130](), [fastlz.go:13-21]()

---

## 3. Hash-Table Synchronization with the Decompressor

To maintain interoperability with `FastLZDecompress`, the compressor's hash table updates must precisely mirror the decompressor's state transitions. Both components utilize:
* **Hash Size**: `4096` entries (`FastLZHashSize`) [fastlz_compress.go:37](), [fastlz.go:45]().
* **Hash Function**: `fastLZHash(b0, b1, b2 byte)` [fastlz_compress.go:61](), [fastlz.go:170-173]()
  $$\text{v} = b_2 \oplus (16 \times (b_1 \oplus (16 \times b_0)))$$
  $$\text{h} = ((-24993 \times \text{v}) \gg 4) \ \& \ 0xFFF$$
* **Sentinel Initialization**: Uninitialized or missing matches fall back to sentinel logic, matching the string buffer `fastLZSentinel` in the decompressor [fastlz.go:3-6]().

When a match of length $\ge 3$ is processed, accumulated literal runs trigger deferred hash table insertions for past literal sequences precisely as implemented in `FastLZDecompress` [fastlz_compress.go:91-103](), [fastlz.go:121-133]().

```
Diagram: Compressor-Decompressor Hash Synchronization Architecture
+--------------------------------------------------------------------------+
|                       gho Codebase Entity Space                          |
+--------------------------------------------------------------------------+
|                                                                          |
|  +------------------------------+       +------------------------------+ |
|  |     FastLZCompress           |       |     FastLZDecompress         | |
|  |   [fastlz_compress.go:10]    |       |      [fastlz.go:8]           | |
|  +------------------------------+       +------------------------------+ |
|                 |                                      |                 |
|                 v                                      v                 |
|  +------------------------------+       +------------------------------+ |
|  |    fastLZCompressInner       |       |       hashTable array        | |
|  |   [fastlz_compress.go:32]    |       |      [fastlz.go:45]          | |
|  +------------------------------+       +------------------------------+ |
|                 |                                      |                 |
|                 +------------------+-------------------+                 |
|                                    |                                     |
|                                    v                                     |
|                         +----------------------+                         |
|                         |     fastLZHash       |                         |
|                         |   [fastlz.go:170]    |                         |
|                         +----------------------+                         |
|                                                                          |
+--------------------------------------------------------------------------+
```

Sources: [fastlz_compress.go:32-120](), [fastlz.go:42-155](), [fastlz.go:170-173]()

---

## 4. Summary of Key Functions

| Function Name | File Path | Role |
| :--- | :--- | :--- |
| `FastLZCompress` | `[fastlz_compress.go:10-23]()` | Entry point for Z1 compression; checks minimum length requirements and triggers uncompressed fallbacks. |
| `fastLZStoreUncompressed` | `[fastlz_compress.go:25-30]()` | Prepends the `1` uncompressed byte flag and copies raw payload data. |
| `fastLZCompressInner` | `[fastlz_compress.go:32-130]()` | Performs LZ77 sliding-dictionary matching, hash updates, and 16-bit control-word packing. |
| `fastLZHash` | `[fastlz.go:170-173]()` | Computes the 12-bit hash value from 3 consecutive bytes using Ghost's constant multiplier (`-24993`). |

Sources: [fastlz_compress.go:1-130](), [fastlz.go:170-173]()

---

# Page: Zlib (Z3–Z9) Codec

# Zlib (Z3–Z9) Codec

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [zlib.go](zlib.go)

</details>



### Purpose and Scope
This section details the Zlib (Z3–Z9) compression and decompression codecs implemented in `gho`. The codec handles block-level framing compatible with Norton Ghost's high-compression formats, utilizes `sync.Pool` for memory optimization and object reuse, handles fallbacks to uncompressed block storage when compression is ineffective, and enforces strict error semantics for truncated or corrupt blocks.

Sources: [zlib.go:10-95]()

---

### Block Header Conventions and Decompression Flow
The Zlib decompression routine, `ZlibDecompress`, processes compressed blocks prefixed with a 4-byte header identical in layout to the Fast LZ block format [zlib.go:13-17](). 

If `data[0] == 1`, the block is stored uncompressed, and the payload is read directly starting from offset 4 [zlib.go:23-30](). Otherwise, the data starting at offset 4 is treated as a zlib stream [zlib.go:32-33]().

```mermaid
graph TD
    Start["ZlibDecompress"] --> CheckLen["Check compLen <= 0 or len(data) < compLen"]
    CheckLen -->|Invalid| ErrT["Return ErrTruncated"]
    CheckLen -->|Valid| CheckMode{"data[0] == 1?"}
    CheckMode -->|Yes Uncompressed| ParseUncomp["Read n = compLen - 4 and copy data[4:4+n] to dst"]
    CheckMode -->|No Compressed| GetReader["Lookup zlibReaderPool.Get()"]
    GetReader --> HasPooled{"Reader found?"}
    HasPooled -->|Yes| TryReset["Reset rr.(zlib.Resetter) with bytes.NewReader"]
    TryReset --> ResetSuccess{"Reset successful?"}
    ResetSuccess -->|Yes| UsePooled["Use pooled reader"]
    ResetSuccess -->|No| NewReader["Fallback to zlib.NewReader"]
    HasPooled -->|No| NewReader
    UsePooled --> ReadFull["io.ReadFull(r, dst)"]
    NewReader --> ReadFull
    ReadFull --> HandleEOF["Ignore io.ErrUnexpectedEOF for last block"]
    HandleEOF --> ReleaseReader["zlibReaderPool.Put(r) and r.Close()"]
    ReleaseReader --> ReturnResult["Return n, err"]
    ParseUncomp --> ReturnResult
```
*Figure 1: Control flow and decoding sequence for `ZlibDecompress`.*

Sources: [zlib.go:17-65]()

---

### Reader Pooling (`sync.Pool`)
To minimize allocations during heavy read operations across large disk images, `gho` maintains a package-level `sync.Pool` named `zlibReaderPool` [zlib.go:10-11]().

When decompressing a block:
1. The pool is queried using `zlibReaderPool.Get()` [zlib.go:36]().
2. If an existing reader is retrieved, it is type-asserted to `zlib.Resetter` and reset with the new block payload via `rr.Reset(br, nil)` [zlib.go:37-38]().
3. If the reset fails or the pool is empty, a fresh reader is instantiated via `zlib.NewReader(br)` [zlib.go:40-44, 48-52]().
4. After reading into the destination buffer, the reader is returned to the pool via `zlibReaderPool.Put(r)` and closed [zlib.go:61-62]().

Sources: [zlib.go:10-65]()

---

### Compression and Uncompressed Fallback
The `ZlibCompress` function compresses a source byte slice at a specified zlib level (3 through 9) [zlib.go:67-71](). It writes a 4-byte header placeholder `[0, 0, 0, 0]` before initializing the zlib writer [zlib.go:76-78]().

```mermaid
graph TD
    StartC["ZlibCompress(src, level)"] --> CheckEmpty{"len(src) == 0?"}
    CheckEmpty -->|Yes| RetNil["Return nil"]
    CheckEmpty -->|No| InitBuf["Initialize bytes.Buffer with 4-byte header [0,0,0,0]"]
    InitBuf --> NewW["zlib.NewWriterLevel(&buf, level)"]
    NewW --> WriteSrc["w.Write(src)"]
    WriteSrc --> CloseW["w.Close()"]
    CloseW --> CheckSize{"buf.Len() >= len(src) + 4?"}
    CheckSize -->|Yes (No Compression Gain)| Fallback["fastLZStoreUncompressed(src)"]
    CheckSize -->|No (Compressed Successfully)| ReturnBuf["Return buf.Bytes()"]
    NewW -->|Error| Fallback
    WriteSrc -->|Error| Fallback
    CloseW -->|Error| Fallback
```
*Figure 2: Compression pipeline and fallback logic in `ZlibCompress`.*

Sources: [zlib.go:71-95]()

---

### Error Semantics
The Zlib codec defines and utilizes specific error conditions during processing:
* **`ErrTruncated`**: Returned if `compLen` is less than or equal to zero, or if `len(data)` is smaller than `compLen` [zlib.go:18-20]().
* **`ErrCorruptBlock`**: Returned during uncompressed block parsing if the calculated payload length `n` is non-positive or exceeds the destination buffer length `len(dst)` [zlib.go:25-27]().
* **`io.ErrUnexpectedEOF`**: Explicitly intercepted and normalized to `nil` when reading the final block, as partial reads are permitted for the trailing block of a partition [zlib.go:56-59]().

Sources: [zlib.go:18-27, 56-59]()

---

# Page: CRC-16 Stream Cipher

# CRC-16 Stream Cipher

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crypto.go](crypto.go)

</details>



This section details the cryptographic subsystem used within the `gho` library, reverse-engineered from Norton Ghost 11.5.1 encryption routines [crypto.go:8-17](). The CRC-16 stream cipher provides password-dependent encryption and decryption of disk image blocks and record payloads.

---

## Purpose and Scope

The CRC-16 stream cipher relies on a running 16-bit CRC state initialized via a user-supplied password [crypto.go:10-15](). Each byte of plaintext or ciphertext interacts with the low byte of the CRC state, which updates dynamically to form a pseudo-random keystream [crypto.go:10-15](). 

This page covers:
* The lookup table initialization using the CRC-16/ARC polynomial (`0xA001`) [crypto.go:22-37]().
* The `CRC16Cipher` state management and initialization structure via `NewCRC16Cipher` and `Reset` [crypto.go:38-51](), [crypto.go:80-86]().
* In-place block transformation mechanics using `Encrypt` and `Decrypt` [crypto.go:58-78]().
* Image encryption detection via `IsEncrypted` [crypto.go:88-98]().

Sources: [crypto.go:1-98]()

---

## Cipher State & Polynomial Initialization

The cipher utilizes a pre-computed 256-entry lookup table (`crc16Table`) based on the CRC-16/ARC polynomial (`0xA001`, which is the bit-reversed representation of `0x8005`) [crypto.go:22-23](). 

When `NewCRC16Cipher` is called, it validates the password (returning `ErrBadPassword` if empty) and initializes the cipher state (`state` set to `0xFFFF`) [crypto.go:39-45](). It then iterates through each byte of the password string, updating the internal CRC state sequentially using `crc16Update` [crypto.go:46-50]().

```mermaid
graph TD
    A["Password Input"] --> B["NewCRC16Cipher"]
    B --> C["Initialize state = 0xFFFF"]
    C --> D["Iterate Password Bytes"]
    D --> E["crc16Update"]
    E --> F["crc16Table Lookup 0xA001"]
    F --> G["*CRC16Cipher State Ready"]

    style A fill:none,stroke:#000,stroke-width:1px
    style B fill:none,stroke:#000,stroke-width:1px
    style C fill:none,stroke:#000,stroke-width:1px
    style D fill:none,stroke:#000,stroke-width:1px
    style E fill:none,stroke:#000,stroke-width:1px
    style F fill:none,stroke:#000,stroke-width:1px
    style G fill:none,stroke:#000,stroke-width:1px
```
*Figure 4.4.1: Password initialization pipeline bridging the input to `NewCRC16Cipher` and `crc16Update`.*

Sources: [crypto.go:5-56]()

---

## Encryption and Decryption Operations

The cipher transforms data in-place [crypto.go:58-78](). Because it is a stream cipher, the same core math applies symmetrically, though the update order differs between encryption and decryption to maintain correct state transitions.

* **Decryption (`Decrypt`)**: Each byte in the input slice is XORed with the low byte of the current `c.state` to yield the plaintext [crypto.go:61-63](). The `c.state` is then updated using the newly recovered *plaintext* byte [crypto.go:64](), and the buffer is overwritten [crypto.go:65]().
* **Encryption (`Encrypt`)**: Each plaintext byte updates the `c.state` first [crypto.go:75](), and is then XORed with the low byte of the *previous* CRC state to produce the ciphertext [crypto.go:74]().
* **State Reset (`Reset`)**: Resets the state back to `0xFFFF` and replays a new password string through `crc16Update` [crypto.go:80-86]().

```mermaid
graph TD
    sub-graph-1["Stream Transform Loop"]
        I["Input Data Byte"] --> J["Decrypt / Encrypt"]
        J --> K["XOR with low byte of c.state"]
        K --> L["Update c.state via crc16Update"]
        L --> M["Write Output Byte In-Place"]
    end

    style I fill:none,stroke:#000,stroke-width:1px
    style J fill:none,stroke:#000,stroke-width:1px
    style K fill:none,stroke:#000,stroke-width:1px
    style L fill:none,stroke:#000,stroke-width:1px
    style M fill:none,stroke:#000,stroke-width:1px
```
*Figure 4.4.2: In-place byte transformation loop utilizing `CRC16Cipher.Decrypt`, `CRC16Cipher.Encrypt`, and `crc16Update`.*

Sources: [crypto.go:58-86]()

---

## Header Flag Detection

To determine if a GHO image requires password decryption during reading operations, the parser checks the file header via `IsEncrypted` [crypto.go:88-91](). 

The function verifies that the header slice is at least 14 bytes long [crypto.go:92-94]() and evaluates byte 12, bit 1 (`header[12] & 0x02`) [crypto.go:97](). Generic flags located at bytes 8–10 are ignored [crypto.go:96]().

Sources: [crypto.go:88-98]()

---

# Page: Command-Line Tool

# Command-Line Tool

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cmd/gho/main.go](cmd/gho/main.go)

</details>



The `cmd/gho` package implements the command-line interface (CLI) for the module, enabling users to inspect metadata, extract partition images, create archives, and adjust disk image headers for Norton Ghost GHO files [cmd/gho/main.go:1-9]. Argument routing is handled by `main` [cmd/gho/main.go:21-61], which parses CLI arguments, validates minimum parameter lengths, and delegates execution to subcommand handlers (`cmdInfo`, `cmdExtract`, `cmdCreate`, and `cmdFixup`) [cmd/gho/main.go:27-60].

```mermaid
graph TD
    A["CLI Entrypoint: main()"] -->|Open os.Args[1]| B{"Subcommand Match"}
    B -->|"info"| C["cmdInfo()"]
    B -->|"extract"| D["cmdExtract()"]
    B -->|"create"| E["cmdCreate()"]
    B -->|"fixup"| F["cmdFixup()"]
    B -->|Default| G["usage() & os.Exit(1)"]

    C -->|Calls| H["gho.Open()"]
    D -->|Calls| I["gho.OpenSpanned() / gho.Open()"]
    E -->|Calls| J["gho.Create()"]
    F -->|Calls| K["gho.ModifyHeader()"]

    style A fill:#fff,stroke:#333,stroke-width:2px
    style B fill:#fff,stroke:#333,stroke-width:2px
    style C fill:#fff,stroke:#333,stroke-width:1px
    style D fill:#fff,stroke:#333,stroke-width:1px
    style E fill:#fff,stroke:#333,stroke-width:1px
    style F fill:#fff,stroke:#333,stroke-width:1px
```
*Figure 5.1: High-level argument routing flow from `main` [cmd/gho/main.go:21-61] to subcommand functions.*

Sources: `cmd/gho/main.go:1-61`

---

## Subcommand Overview

The CLI exposes four primary subcommands configured via `usage()` [cmd/gho/main.go:63-82]:

*   `info`: Inspects metadata and displays MBR partition tables using `cmdInfo` [cmd/gho/main.go:96-116].
*   `extract`: Decompresses partition data and optionally writes Track 0 data, handling `--password` and `--spanned` flags via `cmdExtract` [cmd/gho/main.go:118-174] and `parseFlags` [cmd/gho/main.go:84-94].
*   `create`: Compresses partition images and optional MBR blobs into a new GHO archive using `cmdCreate` [cmd/gho/main.go:176-226].
*   `fixup`: Modifies image header flags via `cmdFixup` [cmd/gho/main.go:228-234].

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        N1["Show Metadata"]
        N2["Extract Partitions"]
        N3["Create Archive"]
        N4["Fix Header Flags"]
    end

    subgraph "CodeEntitySpace"
        C1["cmdInfo(path string)"]
        C2["cmdExtract(ghoPath, outDir, password string, spanned bool)"]
        C3["cmdCreate(ghoPath, partPath, mbrPath string)"]
        C4["cmdFixup(ghoPath, mode string)"]
    end

    N1 --> C1
    N2 --> C2
    N3 --> C3
    N4 --> C4

    style N1 fill:#fff,stroke:#333,stroke-width:1px
    style N2 fill:#fff,stroke:#333,stroke-width:1px
    style N3 fill:#fff,stroke:#333,stroke-width:1px
    style N4 fill:#fff,stroke:#333,stroke-width:1px
    style C1 fill:#fff,stroke:#333,stroke-width:1px
    style C2 fill:#fff,stroke:#333,stroke-width:1px
    style C3 fill:#fff,stroke:#333,stroke-width:1px
    style C4 fill:#fff,stroke:#333,stroke-width:1px
```
*Figure 5.2: Mapping of user-facing operations to implementation functions in `cmd/gho/main.go`.*

Sources: `cmd/gho/main.go:63-234`

---

## Child Command Pages

For detailed documentation on specific subcommand implementations, execution steps, and flag behaviors, refer to the child pages:

*   **[info and extract Commands](#5.1)** — Covers `cmdInfo` metadata reporting, MBR table decoding, `cmdExtract` output generation (`partition-N.img` and `track0.bin`), password decryption hooks, and spanned-image discovery (`--spanned`).
*   **[create and fixup Commands](#5.2)** — Covers `cmdCreate` writer instantiation, MBR inclusion, partition stream compression, compression ratio reporting, and `cmdFixup` mode propagation to `gho.ModifyHeader`.

Sources: `cmd/gho/main.go:96-234`

---

# Page: info and extract Commands

# info and extract Commands

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cmd/gho/main.go](cmd/gho/main.go)
- [reader.go](reader.go)
- [span.go](span.go)

</details>



This page details the functionality of the `info` and `extract` commands within the `gho` command-line interface (CLI) tool. The `info` command provides a summary of a GHO image's metadata and partition layout, including Master Boot Record (MBR) details. The `extract` command facilitates the extraction of decompressed partition data and the raw Track 0 (MBR) into specified output files, with support for encrypted and spanned images.

## The `info` Command

The `gho info` command is used to display high-level information about a GHO image file. It takes a single argument: the path to the GHO image.

### Usage

```bash
gho info <image.gho>
```

### Functionality

The `cmdInfo` function [cmd/gho/main.go:96-115]() is responsible for handling the `info` command. It performs the following steps:

1.  **Open Image**: It calls `gho.Open(path)` [cmd/gho/main.go:97]() to parse the GHO image file. If the image is part of a spanned set, `gho.OpenSpanned` [gho/span.go:23-40]() would be used by the `extract` command, but `info` only opens the primary `.gho` file.
2.  **Display Summary**: It prints a summary of the image using `img.Summary()` [cmd/gho/main.go:104](). This summary includes details from the `FileHeader` [gho/reader.go:12]() and general image properties.
3.  **Display MBR Partition Table**: If the image contains Track 0 data, it retrieves the MBR partition entries using `img.MBRPartitions()` [cmd/gho/main.go:107]() and then iterates through them, printing details such as partition status, type, LBA start/end, and size in MB [cmd/gho/main.go:109-114]().

### Data Flow

```mermaid
graph TD
    A[User executes `gho info <image.gho>`] --> B{`main()` function in `cmd/gho/main.go`};
    B -- "Calls `cmdInfo`" --> C{`cmdInfo(path string)`};
    C -- "Calls `gho.Open(path)`" --> D[GHO Image Parsing (`gho.Image.parse()`)];
    D -- "Returns `*gho.Image`" --> C;
    C -- "Calls `img.Summary()`" --> E[Generate Image Summary String];
    E --> F[Print Summary to stdout];
    C -- "Calls `img.MBRPartitions()`" --> G[Extract MBR Partition Entries];
    G --> H[Format and Print MBR Partition Details to stdout];
    C -- "Calls `img.Close()`" --> I[Close Image File];
```

Sources:
- [cmd/gho/main.go:96-115]()
- [gho/reader.go:12]()
- [gho/span.go:23-40]()

## The `extract` Command

The `gho extract` command is used to extract the raw, decompressed data from a GHO image. It supports extracting individual partitions and the Track 0 (MBR) data. It also includes options for handling encrypted and spanned images.

### Usage

```bash
gho extract <image.gho> <output-dir> [--password=PWD] [--spanned]
```

### Functionality

The `cmdExtract` function [cmd/gho/main.go:118-174]() orchestrates the extraction process:

1.  **Output Directory Creation**: It first ensures the specified output directory exists, creating it if necessary [cmd/gho/main.go:119-122]().
2.  **Open Image (Spanned Support)**:
    *   If the `--spanned` flag is provided, it calls `gho.OpenSpanned(ghoPath)` [cmd/gho/main.go:127]() to handle multi-file GHO images (e.g., `.gho` and `.ghs` files). `OpenSpanned` [gho/span.go:23-40]() discovers and virtually concatenates the span files.
    *   Otherwise, it uses `gho.Open(ghoPath)` [cmd/gho/main.go:129]() for single-file images.
3.  **Password Handling**: If a `--password` is provided, it sets the decryption password using `img.SetPassword(password)` [cmd/gho/main.go:138](). It also warns the user if an encrypted image is detected but no password was supplied [cmd/gho/main.go:141-143]().
4.  **Display Summary**: Similar to `info`, it prints the image summary [cmd/gho/main.go:145]().
5.  **Extract Track 0**: If `img.Track0` [gho/reader.go:13]() contains data, it writes the raw Track 0 (MBR) content to a file named `track0.bin` within the output directory [cmd/gho/main.go:148-155]().
6.  **Extract Partitions**: It iterates through each `PartitionInfo` [gho/reader.go:24]() in `img.Partitions` [gho/reader.go:15](). For each partition:
    *   It calls `img.DecompressPartition(i, &buf)` [cmd/gho/main.go:161]() to decompress the partition data into a `bytes.Buffer`.
    *   The decompressed data is then written to a file named `partition-N.img` (where N is the partition index) in the output directory [cmd/gho/main.go:166-172]().

### Spanned Image Handling (`--spanned`)

When the `--spanned` flag is used, `gho.OpenSpanned` [gho/span.go:23-40]() is invoked. This function:

1.  Calls `gho.Open` [gho/span.go:24]() on the primary `.gho` file to get initial image information.
2.  If the `FileType` [gho/reader.go:96]() in the header indicates a primary file (0x01) and span files exist, it proceeds to discover them.
3.  `findSpanFiles(primaryPath)` [gho/span.go:43-77]() scans the directory of the primary file for `.ghs` files with a matching stem, sorting them alphabetically to maintain the correct order.
4.  `openWithSpans` [gho/span.go:204-260]() is then called. This is a crucial part:
    *   It creates a `multiReaderAt` [gho/span.go:79-85]() which provides a virtual `io.ReaderAt` interface across all the `.gho` and `.ghs` files.
    *   The `multiReaderAt` [gho/span.go:79-85]() implementation `newMultiReaderAt` [gho/span.go:88-124]() opens all files and calculates cumulative offsets. Importantly, for `.ghs` span files (index > 0), it skips the initial `HeaderSize` (512 bytes) [gho/span.go:115]() to virtually concatenate only the data segments.
    *   Because the `gho.Image.parse()` [gho/reader.go:88-207]() method currently expects an `*os.File` (which implements `io.ReaderAt` but also has other methods like `Read`), `openWithSpans` [gho/span.go:204-260]() creates a temporary file. It then streams the concatenated data from the `multiReaderAt` [gho/span.go:225-248]() into this temporary file.
    *   Finally, `gho.Open` [gho/span.go:252]() is called on this temporary file, and the `Image.spanTmpPath` [gho/reader.go:20]() is set so the temporary file can be cleaned up on `img.Close()` [gho/reader.go:74-85]().

### Output Files

The `extract` command generates the following files in the specified output directory:

*   `track0.bin`: Contains the raw bytes of the Track 0 record, which typically includes the MBR.
*   `partition-N.img`: For each partition found in the GHO image, a file named `partition-0.img`, `partition-1.img`, etc., is created. These files contain the fully decompressed, raw disk image data for the respective partition.

### Data Flow

```mermaid
graph TD
    A[User executes `gho extract <image.gho> <out-dir> [--password=PWD] [--spanned>`] --> B{`main()` function in `cmd/gho/main.go`};
    B -- "Calls `cmdExtract`" --> C{`cmdExtract(ghoPath, outDir, password, spanned)`};
    C -- "Create `outDir`" --> D[Output Directory];
    C -- "If `spanned` flag" --> E{`gho.OpenSpanned(ghoPath)`};
    E -- "Discovers .ghs files, creates `multiReaderAt`, streams to temp file" --> F[Temporary Concatenated GHO File];
    F -- "Calls `gho.Open(tempPath)`" --> G[GHO Image Parsing (`gho.Image.parse()`)];
    C -- "Else (not spanned)" --> H{`gho.Open(ghoPath)`};
    H --> G;
    G -- "Returns `*gho.Image`" --> C;
    C -- "If `password` provided" --> I{`img.SetPassword(password)`};
    C -- "Prints `img.Summary()`" --> J[Print Summary to stdout];
    C -- "If `img.Track0` exists" --> K{Write `img.Track0` to `outDir/track0.bin`};
    C -- "For each `partition` in `img.Partitions`" --> L{`img.DecompressPartition(idx, &buf)`};
    L -- "Decompressed data" --> M[Write `buf.Bytes()` to `outDir/partition-N.img`];
    C -- "Calls `img.Close()`" --> N[Close Image File and Clean up Temp File];
```

Sources:
- [cmd/gho/main.go:118-174]()
- [gho/reader.go:13]()
- [gho/reader.go:15]()
- [gho/reader.go:20]()
- [gho/reader.go:24]()
- [gho/reader.go:74-85]()
- [gho/reader.go:96]()
- [gho/reader.go:88-207]()
- [gho/span.go:23-40]()
- [gho/span.go:43-77]()
- [gho/span.go:79-85]()
- [gho/span.go:88-124]()
- [gho/span.go:115]()
- [gho/span.go:204-260]()
- [gho/span.go:225-248]()
- [gho/span.go:252]()

---

# Page: create and fixup Commands

# create and fixup Commands

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cmd/gho/main.go](cmd/gho/main.go)
- [fixup.go](fixup.go)
- [writer.go](writer.go)

</details>



This leaf page details the implementation and data flow of the `create` and `fixup` command-line utilities within the `gho` CLI (`cmd/gho/main.go`), along with their underlying library counterparts (`gho.Create`, `gho.NewWriter`, and `gho.ModifyHeader`). These commands enable the generation of new Norton Ghost GHO archives from raw partition images and MBR files, as well as the post-processing modification of image header flags to replicate the behavior of `ghofixup.exe`.

---

## 1. The `create` Command & Writer Workflow

The `create` CLI command parses user arguments for the output GHO file path, source partition image, and an optional MBR/Track 0 binary file (`[cmd/gho/main.go:176-182]()`). It initializes a new writer using `gho.Create` with `gho.CompressionFast` (`[cmd/gho/main.go:177]()`).

If an MBR file path is provided, `cmdCreate` reads the raw sector data, calculates the sector count (`len(mbrData) / 512`), and invokes `Writer.WriteTrack0` (`[cmd/gho/main.go:184-199]()`). Partition data is then streamed from the source image file via `Writer.WritePartition`, which segments the input into blocks, applies the selected compression algorithm (`FastLZ` or `Zlib`), and frames each block with a 16-bit `stored_len` prefix (`[writer.go:97-140]()`, `[cmd/gho/main.go:202-215]()`).

Upon completion, `Writer.Close` appends a record of type `RecordTypeEnd` and closes the underlying file descriptor (`[writer.go:208-219](), [cmd/gho/main.go:217-220]()`). Finally, `cmdCreate` computes and reports the resulting compression ratio by comparing the output file size to the input partition size (`[cmd/gho/main.go:222-225]()`).

### Diagram: CLI Create Routing to Writer Methods

```mermaid
graph TD
  CLIcreate["cmdCreate"] --> CreateAPI["gho.Create"]
  CreateAPI --> NewWriterAPI["gho.NewWriter"]
  NewWriterAPI --> FileHdr["Writer.writeFileHeader"]
  CLIcreate --> WriteT0["Writer.WriteTrack0"]
  CLIcreate --> WritePart["Writer.WritePartition"]
  WritePart --> WriteBlk["Writer.writeBlock"]
  WriteBlk --> Compress["FastLZCompress / ZlibCompress"]
  CLIcreate --> CloseAPI["Writer.Close"]
  CloseAPI --> EndRecord["writeRecord(RecordTypeEnd)"]
```
*Sources: [cmd/gho/main.go:176-226](), [writer.go:25-219]()*

### Summary of Writer Lifecycle Functions

| Function / Method | File Path & Line Range | Role |
|-------------------|------------------------|------|
| `cmdCreate` | `[cmd/gho/main.go:176-226]()` | CLI orchestrator for image creation and compression reporting. |
| `Create` | `[writer.go:25-32]()` | Opens output file and delegates to `NewWriter`. |
| `NewWriter` | `[writer.go:34-46]()` | Instantiates `Writer` struct and writes the 512-byte file header. |
| `WriteTrack0` | `[writer.go:87-94]()` | Packages MBR data into a type-6 record (`RecordTypeTrack0`). |
| `WritePartition` | `[writer.go:97-140]()` | Writes partition descriptor, FEEF sub-header, and loops through compressed block writes. |
| `Close` | `[writer.go:208-219]()` | Appends `RecordTypeEnd` and closes the underlying stream. |

Sources: `[cmd/gho/main.go:176-226]()`, `[writer.go:25-219]()`

---

## 2. The `fixup` Command & Header Modification

The `fixup` CLI command invokes `gho.ModifyHeader`, replicating the header-patching logic of Norton Ghost's legacy `ghofixup.exe` utility (`[cmd/gho/main.go:228-234](), [fixup.go:23-35]()`). 

### Modification Modes and Offsets

`ModifyHeader` supports three operational modes (`[fixup.go:10-15](), [fixup.go:71-81]()`):
1. **`cd`**: Sets the spanned/CD bit (`| 0x01`) at file offset `584` (`[fixup.go:12](), [fixup.go:72-73]()`). Requires reading the extended header region (`1024` bytes) (`[fixup.go:43]()`).
2. **`cd-`**: Clears the spanned/CD bit (`&^ 0x01`) at file offset `584` (`[fixup.go:13](), [fixup.go:74-75]()`). Requires `1024` bytes (`[fixup.go:43]()`).
3. **`span`**: Toggles the CD flag (`^ 0x01`) at header offset `55` (`[fixup.go:14](), [fixup.go:76-77]()`). Requires only the standard 512-byte `HeaderSize` (`[fixup.go:45]()`).

### PRNG Cipher and In-Place Update Pipeline

Because GHO headers are obfuscated, `ModifyHeader` follows a strict transform pipeline (`[fixup.go:35-91]()`):
1. Opens the target image file in read-write mode (`os.O_RDWR`) (`[fixup.go:36]()`).
2. Reads the required header block (`512` or `1024` bytes depending on the mode) (`[fixup.go:43-59]()`).
3. Validates the file magic header (`FileMagic`) (`[fixup.go:61-65]()`).
4. Decrypts the header in-place using `decryptHeader`, which advances a `fixupPRNG` instance seeded with `0xFA08FD9E` (`[fixup.go:68](), [fixup.go:93-125]()`). Each 16-bit word is rotated right by `(prng & 7)` bits (`[fixup.go:119-124]()`).
5. Applies the bitwise flag modification based on the requested mode (`[fixup.go:71-81]()`).
6. Re-encrypts the header in-place using `encryptHeader`, performing the inverse left-rotation (`[fixup.go:84](), [fixup.go:127-136]()`).
7. Writes the modified header back to the file at offset `0` using `WriteAt` (`[fixup.go:86-89]()`).

### Diagram: CLI Fixup Routing to ModifyHeader and PRNG Cipher

```mermaid
graph TD
  CLIfixup["cmdFixup"] --> ModifyHdr["gho.ModifyHeader"]
  ModifyHdr --> OpenFile["os.OpenFile(O_RDWR)"]
  ModifyHdr --> ReadBytes["io.ReadFull"]
  ModifyHdr --> Decrypt["decryptHeader"]
  Decrypt --> PRNG["fixupPRNG.next (seed 0xFA08FD9E)"]
  ModifyHdr --> ModeSwitch["Apply Mode cd / cd- / span"]
  ModeSwitch --> Encrypt["encryptHeader"]
  Encrypt --> WriteAt["f.WriteAt"]
```
*Sources: [cmd/gho/main.go:228-234](), [fixup.go:35-136]()*

### Summary of Fixup Symbols

| Symbol / Function | File Path & Line Range | Role |
|-------------------|------------------------|------|
| `cmdFixup` | `[cmd/gho/main.go:228-234]()` | CLI wrapper calling `gho.ModifyHeader`. |
| `ModifyHeader` | `[fixup.go:35-91]()` | Core fixup entry point handling file I/O, decryption, mutation, and re-encryption. |
| `fixupPRNG` | `[fixup.go:93-112]()` | Deterministic pseudo-random number generator for header scrambling. |
| `decryptHeader` | `[fixup.go:117-125]()` | In-place 16-bit word right-rotation decryption. |
| `encryptHeader` | `[fixup.go:127-136]()` | In-place 16-bit word left-rotation encryption. |

Sources: `[cmd/gho/main.go:228-234]`, `[fixup.go:35-136]`

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [crypto.go](crypto.go)
- [defines.go](defines.go)
- [fastlz.go](fastlz.go)
- [span.go](span.go)

</details>



## Purpose and Scope

This page provides precise technical definitions for format terms, architectural concepts, and core codebase entities used throughout the `gho` pure-Go Norton Ghost disk image library and CLI tool. Each entry references the specific Go symbols, constants, and files where the concept is implemented or parsed.

Sources: [README.md:1-20](), [defines.go:1-32]()

---

## Format and Disk Image Terms

### GHO
The primary file extension and format for single-file Norton Ghost disk or partition images (versions 11.x–12.x). A GHO file begins with a 512-byte file header containing the `0xEFFE` magic bytes (`FileMagic`), a file type identifier (`FileType`), and a compression type (`Compression`).

Sources: [README.md:7-19](), [defines.go:39-60](), [defines.go:91-100]()

### GHS
The file extension used for span continuation files created when Norton Ghost splits a large image across multiple volumes. Span files are discovered automatically alongside the primary `.gho` file via `OpenSpanned` and concatenated virtually using `multiReaderAt`.

Sources: [span.go:12-40](), [span.go:79-124]()

### FEEF Header
A 512-byte partition header prefixed with the `0xEFFE` magic value (`FileMagic`) that appears immediately before a sequence of compressed blocks for a given partition. It mirrors the structure of the primary file header, carrying per-partition compression modes and metadata.

Sources: [README.md:134-135](), [defines.go:46-48](), [defines.go:101-110]()

### Track 0
The initial disk region stored in a GHO image under record type `0x0006` (`RecordTypeTrack0`). It includes a 6-byte mini-header (`Track0Header`) followed by the Master Boot Record (MBR) and cylinder/sector boot records.

Sources: [README.md:130](), [defines.go:64-68](), [defines.go:84-90]()

### Record Types
Control structures marking the boundaries of different data sections within a GHO file. Every record features a 10-byte header (`Record`) consisting of a 32-bit type/flags field, a 32-bit magic value (`0x012F18D8`), and a 16-bit body length (`BodyLen`).

```
+-------------------------------------------------------+
| Record Field Mapping & Struct                         |
|                                                       |
| [4B Type (TypeCode() & 0xFFFF)] -> Record.Type        |
| [4B Magic (0x012F18D8)]        -> Record.Magic       |
| [2B BodyLen]                    -> Record.BodyLen     |
+-------------------------------------------------------+
```

Sources: [defines.go:26-31](), [defines.go:62-68](), [defines.go:111-123]()

### Spans
In the context of the file format, a contiguous range of compressed blocks bounded by file offsets (`Span` struct). In the context of multi-file sets, `.ghs` volumes managed by `OpenSpanned`.

Sources: [span.go:12-40](), [defines.go:134-138]()

### stored_len
A 2-byte little-endian length prefix prepended to every compressed block within a GHO image. It represents the total length of the block frame including the 2-byte length field itself. The actual payload length (`comp_len`) is calculated as `stored_len - 2`.

Sources: [README.md:136-137](), [defines.go:19-25]()

---

## Compression and Cipher Terms

### Fast LZ (Z1)
A custom LZ77 compression variant reverse-engineered from Norton Ghost 11.5.1. It uses 16-bit control words (where bit 0 represents a literal byte and bit 1 represents a match reference) along with a 4096-entry hash table (`FastLZHashSize`) and a specialized hash function. Implemented by `FastLZDecompress` and `FastLZCompress`.

Sources: [README.md:149-163](), [fastlz.go:8-173]()

### Z0–Z9
Compression modes ranging from uncompressed (`CompressionNone` / Z0, value `0`), Fast LZ (`CompressionFast` / Z1, value `2`), up to zlib high-compression variants (`CompressionHigh3` through `CompressionHigh9`, values `3`–`9`).

Sources: [README.md:166-170](), [defines.go:70-82]()

### Sentinel
A fixed 18-byte buffer (`fastLZSentinel = []byte("123456789012345678")`) used by the Fast LZ decompressor to initialize hash entries and handle out-of-bounds references gracefully during early decompression cycles.

Sources: [fastlz.go:3-7](), [fastlz.go:101-106]()

### PRNG Cipher / CRC-16 Stream Cipher
A stream cipher implementation (`CRC16Cipher`) used for encrypting and decrypting GHO images. It feeds password bytes into a running CRC-16 state (using the ARC polynomial `0xA001`) and XORs each data byte with the low byte of the state. Header manipulation functions also employ a PRNG cipher seeded with `0xFA08FD9E` for flag updates.

Sources: [README.md:171](), [crypto.go:8-86]()

---

## Architecture and Reader Terms

### multiReaderAt
An internal type (`multiReaderAt`) that implements a virtual `io.ReaderAt` across multiple concatenated files (`.gho` and `.ghs` span files) while automatically skipping the 512-byte header on all span files past index zero.

Sources: [span.go:79-124](), [span.go:127-192]()

---

## Natural Language to Code Entity Mappings

The following diagrams bridge natural language concepts to concrete code entities within the repository.

### Diagram 1: Reader and Span Pipeline Mapping

```mermaid
graph TD
    A["Natural Language: Spanned Image Set (.gho + .ghs)"] --> B["Code: OpenSpanned(primaryPath) [span.go:23]"]
    B --> C["Code: findSpanFiles(primaryPath) [span.go:43]"]
    C --> D["Code: newMultiReaderAt(allPaths) [span.go:89]"]
    D --> E["Code: multiReaderAt struct [span.go:79]"]
    E --> F["Code: ReadAt(p []byte, off int64) [span.go:127]"]
    
    style A fill:#fff,stroke:#000,stroke-width:1px
    style F fill:#fff,stroke:#000,stroke-width:1px
```

Sources: [span.go:23-192]()

### Diagram 2: Decompression and Cipher Code Entity Mapping

```mermaid
graph TD
    A["Natural Language: Fast LZ Compressed Block (Z1)"] --> B["Code: FastLZDecompress() [fastlz.go:24]"]
    B --> C["Code: fastLZHash() [fastlz.go:170]"]
    B --> D["Code: fastLZSentinel [fastlz.go:6]"]
    
    E["Natural Language: Encrypted GHO Stream"] --> F["Code: CRC16Cipher struct [crypto.go:18]"]
    F --> G["Code: NewCRC16Cipher() [crypto.go:40]"]
    G --> H["Code: Decrypt() / Encrypt() [crypto.go:58,72]"]

    style A fill:#fff,stroke:#000,stroke-width:1px
    style E fill:#fff,stroke:#000,stroke-width:1px
```

Sources: [fastlz.go:6-173](), [crypto.go:18-78]()