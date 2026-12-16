<!-- source: DeepWiki mcp.deepwiki.com · repo nyarime/gho · extra page Constants, Types and Parsers (defines.go) · fetched 2026-11-16 -->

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

