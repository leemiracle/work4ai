<!-- source: DeepWiki mcp.deepwiki.com · repo GothicKit/ZenKit · page 2 Core Systems · fetched 2026-11-16 -->

# Core Systems

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/zenkit/Archive.hh](include/zenkit/Archive.hh)
- [include/zenkit/Boxes.hh](include/zenkit/Boxes.hh)
- [include/zenkit/Misc.hh](include/zenkit/Misc.hh)
- [include/zenkit/Stream.hh](include/zenkit/Stream.hh)
- [include/zenkit/Vfs.hh](include/zenkit/Vfs.hh)
- [src/Boxes.cc](src/Boxes.cc)
- [src/Stream.cc](src/Stream.cc)
- [src/Vfs.cc](src/Vfs.cc)
- [src/archive/ArchiveAscii.cc](src/archive/ArchiveAscii.cc)
- [src/archive/ArchiveAscii.hh](src/archive/ArchiveAscii.hh)
- [src/archive/ArchiveBinary.cc](src/archive/ArchiveBinary.cc)
- [src/archive/ArchiveBinary.hh](src/archive/ArchiveBinary.hh)
- [src/archive/ArchiveBinsafe.cc](src/archive/ArchiveBinsafe.cc)
- [src/archive/ArchiveBinsafe.hh](src/archive/ArchiveBinsafe.hh)
- [tests/TestVfs.cc](tests/TestVfs.cc)
- [tests/samples/basic_zipped.vdf](tests/samples/basic_zipped.vdf)

</details>



This document describes the foundational systems that underpin all file format handling in ZenKit. These systems provide the infrastructure for accessing game data and serializing/deserializing Gothic engine formats.

Core Systems encompasses two major subsystems:
- **I/O and Data Access** ([2.1](#2.1)): Stream abstractions and Virtual File System for accessing game data
- **Serialization System** ([2.2](#2.2)): ZenGin archive format parsers and object serialization framework

For information about specific game data formats that use these systems, see [Game Data Formats](#3). For build configuration, see [Build System](#5.1).

## Architecture Overview

ZenKit's core systems form a three-tier architecture that transforms raw file data into structured objects:

```mermaid
graph TB
    subgraph "Tier 1: Data Sources"
        FS["File System<br/>(paths, FILE*)"]
        MEM["Memory Buffers<br/>(std::byte*, std::vector)"]
        VDF["VDF Archives<br/>(.vdf files)"]
    end
    
    subgraph "Tier 2: Data Access"
        READ["Read Interface<br/>read(), seek(), tell()"]
        WRITE["Write Interface<br/>write(), seek(), tell()"]
        VFS["Vfs<br/>mount_disk(), resolve()"]
        NODE["VfsNode<br/>open_read(), children()"]
    end
    
    subgraph "Tier 3: Serialization"
        RA["ReadArchive<br/>read_object_begin()"]
        WA["WriteArchive<br/>write_object_begin()"]
        ASCII["ReadArchiveAscii"]
        BINARY["ReadArchiveBinary"]
        BINSAFE["ReadArchiveBinsafe"]
    end
    
    subgraph "Application Layer"
        OBJECTS["Game Objects<br/>World, VOB, Mesh, etc."]
    end
    
    FS --> READ
    FS --> WRITE
    MEM --> READ
    MEM --> WRITE
    VDF --> VFS
    VFS --> NODE
    NODE --> READ
    
    READ --> RA
    READ --> OBJECTS
    WRITE --> WA
    
    RA --> ASCII
    RA --> BINARY
    RA --> BINSAFE
    
    ASCII --> OBJECTS
    BINARY --> OBJECTS
    BINSAFE --> OBJECTS
    
    OBJECTS --> WA
    WA --> WRITE
```

**Sources:** [src/Stream.cc:431-463](), [src/Vfs.cc:174-223](), [include/zenkit/Archive.hh:122-243]()

## Stream Abstraction

The stream layer provides a unified interface for reading and writing data regardless of the underlying source. All I/O operations in ZenKit flow through the `Read` and `Write` base classes.

### Read Interface Hierarchy

```mermaid
graph TB
    Read["Read (abstract)<br/>read(), seek(), tell(), eof()"]
    
    ReadFile["ReadFile<br/>wraps FILE*"]
    ReadStream["ReadStream<br/>wraps std::istream*"]
    ReadMemory["ReadMemory<br/>wraps std::byte const*"]
    ReadVector["ReadVector<br/>owns std::vector&lt;std::byte&gt;"]
    ReadMmap["ReadMmap<br/>owns Mmap (memory-mapped file)"]
    ReadZipped["ReadZipped<br/>decompresses ZippedStream blocks"]
    
    Read --> ReadFile
    Read --> ReadStream
    Read --> ReadMemory
    ReadMemory --> ReadVector
    ReadMemory --> ReadMmap
    Read --> ReadZipped
    
    Factory["Read::from() factory methods"]
    Factory --> ReadFile
    Factory --> ReadStream
    Factory --> ReadMemory
    Factory --> ReadVector
    Factory --> ReadMmap
```

**Sources:** [include/zenkit/Stream.hh:77-112](), [src/Stream.cc:213-313](), [src/Stream.cc:431-463]()

### Write Interface Hierarchy

```mermaid
graph TB
    Write["Write (abstract)<br/>write(), seek(), tell()"]
    
    WriteFile["WriteFile<br/>wraps FILE*"]
    WriteStream["WriteStream<br/>wraps std::ostream*"]
    WriteStatic["WriteStatic<br/>wraps std::byte* buffer"]
    WriteDynamic["WriteDynamic<br/>wraps std::vector&lt;std::byte&gt;*"]
    
    Write --> WriteFile
    Write --> WriteStream
    Write --> WriteStatic
    Write --> WriteDynamic
    
    Factory["Write::to() factory methods"]
    Factory --> WriteFile
    Factory --> WriteStream
    Factory --> WriteStatic
    Factory --> WriteDynamic
```

**Sources:** [include/zenkit/Stream.hh:114-143](), [src/Stream.cc:315-428](), [src/Stream.cc:465-483]()

### Primitive I/O Operations

The `Read` and `Write` interfaces provide type-safe methods for reading and writing Gothic engine data types:

| Method | Type | Description |
|--------|------|-------------|
| `read_byte()` / `write_byte()` | `int8_t` | Signed 8-bit integer |
| `read_ubyte()` / `write_ubyte()` | `uint8_t` | Unsigned 8-bit integer |
| `read_short()` / `write_short()` | `int16_t` | Signed 16-bit integer |
| `read_ushort()` / `write_ushort()` | `uint16_t` | Unsigned 16-bit integer |
| `read_int()` / `write_int()` | `int32_t` | Signed 32-bit integer |
| `read_uint()` / `write_uint()` | `uint32_t` | Unsigned 32-bit integer |
| `read_float()` / `write_float()` | `float` | 32-bit floating point |
| `read_vec2()` / `write_vec2()` | `Vec2` | 2D vector (2 floats) |
| `read_vec3()` / `write_vec3()` | `Vec3` | 3D vector (3 floats) |
| `read_mat3()` / `write_mat3()` | `Mat3` | 3×3 matrix (9 floats) |
| `read_mat4()` / `write_mat4()` | `Mat4` | 4×4 matrix (16 floats) |
| `read_string()` | `std::string` | Fixed-length string |
| `read_line()` | `std::string` | Line-delimited string |

All numeric types are stored in **little-endian** byte order. Matrices are stored in column-major order and automatically transposed during read/write operations.

**Sources:** [include/zenkit/Stream.hh:81-96](), [include/zenkit/Stream.hh:118-132](), [src/Stream.cc:29-180]()

### ZippedStream Support

When `ZK_ENABLE_ZIPPED_VDF` is enabled, ZenKit supports reading Union's compressed ZippedStream format used in compressed VDF archives:

```mermaid
graph LR
    VDF["Compressed VDF<br/>volume flag 0xA0"]
    Entry["File Entry<br/>in catalog"]
    Offset["File Offset<br/>in archive"]
    Header["ZippedStream Header<br/>Length | BlockSize | BlocksCount"]
    Block1["Block 1<br/>Header + zlib data"]
    Block2["Block 2<br/>Header + zlib data"]
    BlockN["Block N<br/>Header + zlib data"]
    ReadZipped["ReadZipped<br/>cache_block()"]
    Output["Decompressed Data"]
    
    VDF --> Entry
    Entry --> Offset
    Offset --> Header
    Header --> Block1
    Block1 --> Block2
    Block2 --> BlockN
    BlockN --> ReadZipped
    ReadZipped --> Output
```

Each block contains:
- **Block Header** (12 bytes): `LengthSource (4) | LengthCompressed (4) | BlockSize (4)`
- **Block Data**: `LengthCompressed` bytes of zlib-compressed data

**Sources:** [src/Stream.cc:486-669](), [src/Vfs.cc:251-300](), [include/zenkit/Stream.hh:102-104]()

## Virtual File System

The `Vfs` class provides a unified interface for accessing game files from multiple sources (VDF archives, host directories) with support for mounting, overlaying, and querying a hierarchical file structure.

### VFS Architecture

```mermaid
graph TB
    VFS["Vfs<br/>_m_root: VfsNode"]
    Root["VfsNode '/'<br/>type: DIRECTORY"]
    
    MountDisk["mount_disk(path)<br/>or mount_disk(Read*)"]
    MountHost["mount_host(path, parent)"]
    Mount["mount(node, parent, overwrite)"]
    
    Resolve["resolve(path) → VfsNode*"]
    Find["find(name) → VfsNode*"]
    Mkdir["mkdir(path) → VfsNode&"]
    Remove["remove(path) → bool"]
    
    DirNode["VfsNode<br/>type: DIRECTORY<br/>children: set&lt;VfsNode&gt;"]
    FileNode["VfsNode<br/>type: FILE<br/>VfsFileDescriptor"]
    
    OpenRead["open_read() → Read"]
    
    VFS --> Root
    
    MountDisk --> Mount
    MountHost --> Mount
    Mount --> DirNode
    Mount --> FileNode
    
    Resolve --> DirNode
    Resolve --> FileNode
    Find --> DirNode
    Find --> FileNode
    
    DirNode --> DirNode
    DirNode --> FileNode
    FileNode --> OpenRead
```

**Sources:** [include/zenkit/Vfs.hh:103-220](), [src/Vfs.cc:174-223](), [src/Vfs.cc:450-582]()

### VfsNode Structure

Each node in the virtual file system is represented by a `VfsNode`:

```mermaid
graph TB
    VfsNode["VfsNode"]
    
    Name["_m_name: std::string<br/>node name"]
    Time["_m_time: std::time_t<br/>modification time"]
    Data["_m_data: std::variant"]
    
    ChildContainer["ChildContainer<br/>std::set&lt;VfsNode, VfsNodeComparator&gt;<br/>(for directories)"]
    FileDescriptor["VfsFileDescriptor<br/>(for files)"]
    
    Memory["memory: std::byte const*"]
    Size["size: std::size_t"]
    RawSize["raw_size: std::size_t<br/>(uncompressed size)"]
    Zipped["zipped: bool<br/>(ZippedStream format)"]
    RefCnt["refcnt: size_t*<br/>(reference counting)"]
    
    VfsNode --> Name
    VfsNode --> Time
    VfsNode --> Data
    
    Data --> ChildContainer
    Data --> FileDescriptor
    
    FileDescriptor --> Memory
    FileDescriptor --> Size
    FileDescriptor --> RawSize
    FileDescriptor --> Zipped
    FileDescriptor --> RefCnt
```

Nodes use case-insensitive name comparison via `VfsNodeComparator`, allowing lookups like `vfs.find("CONFIG.YML")` to match files named `config.yml`.

**Sources:** [include/zenkit/Vfs.hh:53-94](), [src/Vfs.cc:60-173]()

### VDF Archive Format

VDF (Virtual Disk File) archives are Gothic's archive format, similar to TAR but with specific headers and metadata:

```mermaid
graph TB
    Header["VDF Header (288 bytes)"]
    Comment["Comment (256 bytes)<br/>null-padded"]
    Signature["Signature (16 bytes)<br/>PSVDSC_V2.00"]
    EntryCount["EntryCount (4)<br/>total entries"]
    FileCount["FileCount (4)<br/>file count"]
    Timestamp["Timestamp (4)<br/>DOS timestamp"]
    ArchiveSize["ArchiveSize (4)<br/>total size"]
    CatalogOffset["CatalogOffset (4)<br/>offset to catalog"]
    VolumeFlags["VolumeFlags (4)<br/>0x50=normal, 0xA0=zipped"]
    
    Catalog["File Catalog<br/>(at CatalogOffset)"]
    Entry["Entry (80 bytes each)"]
    EntryName["Name (64)<br/>space-padded"]
    EntryOffset["Offset (4)"]
    EntrySize["Size (4)<br/>uncompressed"]
    EntryType["Type (4)<br/>0x80000000=dir<br/>0x40000000=last"]
    EntryAttrs["Attributes (4)"]
    
    FileData["File Data<br/>(compressed or raw)"]
    
    Header --> Comment
    Header --> Signature
    Header --> EntryCount
    Header --> FileCount
    Header --> Timestamp
    Header --> ArchiveSize
    Header --> CatalogOffset
    Header --> VolumeFlags
    
    Catalog --> Entry
    Entry --> EntryName
    Entry --> EntryOffset
    Entry --> EntrySize
    Entry --> EntryType
    Entry --> EntryAttrs
    
    Entry --> FileData
```

**Sources:** [src/Vfs.cc:23-33](), [src/Vfs.cc:584-733](), [src/Vfs.cc:406-444]()

### Mount Operations and Overwrite Behavior

The `mount()` operation supports four overwrite behaviors when conflicting files exist:

| Behavior | Enum Value | Description |
|----------|-----------|-------------|
| None | `VfsOverwriteBehavior::NONE` | Keep existing files, skip conflicts |
| All | `VfsOverwriteBehavior::ALL` | Always overwrite with new files |
| Newer | `VfsOverwriteBehavior::NEWER` | Overwrite only if new file is newer |
| Older | `VfsOverwriteBehavior::OLDER` | Overwrite only if new file is older |

When mounting VDF archives, the default behavior is `OLDER` to match Gothic's mod loading behavior.

**Sources:** [include/zenkit/Vfs.hh:96-101](), [src/Vfs.cc:450-500]()

## Archive System

The Archive System provides parsers for the three variants of ZenGin's archive format used in `.ZEN` world files and other structured data.

### Archive Format Hierarchy

```mermaid
graph TB
    ReadArchive["ReadArchive (abstract)<br/>read_object_begin()<br/>read_object_end()<br/>read_string(), read_int(), etc."]
    
    WriteArchive["WriteArchive (abstract)<br/>write_object_begin()<br/>write_object_end()<br/>write_string(), write_int(), etc."]
    
    ASCII["ReadArchiveAscii<br/>Human-readable text format<br/>type annotations"]
    BINARY["ReadArchiveBinary<br/>Binary format with length prefixes<br/>no field names"]
    BINSAFE["ReadArchiveBinsafe<br/>Binary with hash table<br/>field name hashing"]
    
    WASCII["WriteArchiveAscii<br/>Indented text output"]
    WBINARY["WriteArchiveBinary<br/>Compact binary output"]
    WBINSAFE["WriteArchiveBinsafe<br/>Hashed binary output"]
    
    Factory["ReadArchive::from(Read*)<br/>auto-detects format"]
    WFactory["WriteArchive::to(Write*, format)"]
    
    Header["ArchiveHeader<br/>version, archiver, format<br/>save, user, date"]
    
    ReadArchive --> ASCII
    ReadArchive --> BINARY
    ReadArchive --> BINSAFE
    
    WriteArchive --> WASCII
    WriteArchive --> WBINARY
    WriteArchive --> WBINSAFE
    
    Factory --> ASCII
    Factory --> BINARY
    Factory --> BINSAFE
    
    WFactory --> WASCII
    WFactory --> WBINARY
    WFactory --> WBINSAFE
    
    ReadArchive --> Header
    WriteArchive --> Header
```

**Sources:** [include/zenkit/Archive.hh:122-261](), [src/archive/ArchiveAscii.hh:8-40](), [src/archive/ArchiveBinary.hh:10-43](), [src/archive/ArchiveBinsafe.hh:38-76]()

### Archive Header Structure

All ZenGin archives begin with a text header:

```
ZenGin Archive
ver 1
zCArchiverGeneric     (or zCArchiverBinSafe)
ASCII                 (or BINARY or BIN_SAFE)
saveGame 0            (or 1 for save games)
date 27.4.2021 13:24:59
user username
END
```

This header is followed by format-specific content.

**Sources:** [include/zenkit/Archive.hh:29-77](), [src/archive/ArchiveAscii.cc:419-455]()

### ASCII Archive Format

ASCII archives store objects in a human-readable format with explicit type annotations:

```
[object_name class_name version index]
    field_name=type:value
    nested_field=type:value
[]
```

Example:
```
[world zCWorld 47395 0]
    worldName=string:NEWWORLD
    meshCount=int:42
    bbox=rawFloat:0.0 0.0 0.0 1000.0 1000.0 500.0
[]
```

**Sources:** [src/archive/ArchiveAscii.cc:17-241](), [src/archive/ArchiveAscii.hh:8-40]()

### Binary Archive Format

Binary archives store objects compactly without field names. Each object begins with its total size:

```
[uint32 total_size]
[uint16 version]
[uint32 index]
[cstring object_name]
[cstring class_name]
[field_data...]
```

Field data is written sequentially with no separators. The reader must know the expected structure.

**Sources:** [src/archive/ArchiveBinary.cc:11-272](), [src/archive/ArchiveBinary.hh:10-43]()

### Binsafe Archive Format

Binsafe archives use a hash table to map field names to integer keys, reducing redundancy:

```mermaid
graph TB
    BinsafeHeader["Binsafe Header"]
    Version["Version (4)<br/>always 2"]
    ObjectCount["ObjectCount (4)<br/>total objects"]
    HashTableOffset["HashTableOffset (4)<br/>offset to hash table"]
    
    Objects["Object Data<br/>(entries with hashed keys)"]
    Entry["Entry"]
    Hash["HASH type (0x12)<br/>hash_index (4)"]
    Type["Value type (1)<br/>STRING/INT/FLOAT/etc."]
    Value["Value data"]
    
    HashTable["Hash Table<br/>(at end of file)"]
    TableSize["TableSize (4)"]
    HashEntry["Hash Entry"]
    KeyLength["KeyLength (2)"]
    InsertionIndex["InsertionIndex (2)"]
    HashValue["HashValue (4)"]
    Key["Key string"]
    
    BinsafeHeader --> Version
    BinsafeHeader --> ObjectCount
    BinsafeHeader --> HashTableOffset
    
    Objects --> Entry
    Entry --> Hash
    Entry --> Type
    Entry --> Value
    
    HashTable --> TableSize
    HashTable --> HashEntry
    HashEntry --> KeyLength
    HashEntry --> InsertionIndex
    HashEntry --> HashValue
    HashEntry --> Key
    
    Hash -.->|"indexes into"| HashEntry
```

Each field reference consists of:
1. HASH entry type (0x12) with 4-byte index into hash table
2. Value entry type (STRING, INT, FLOAT, etc.) with type-specific data

**Sources:** [src/archive/ArchiveBinsafe.cc:13-473](), [src/archive/ArchiveBinsafe.hh:11-31]()

### Object Serialization Flow

```mermaid
sequenceDiagram
    participant Client
    participant ReadArchive
    participant Parser as Format Parser<br/>(ASCII/Binary/Binsafe)
    participant Stream as Read
    
    Client->>ReadArchive: read_object_begin(obj)
    ReadArchive->>Parser: read_object_begin(obj)
    Parser->>Stream: read data
    Stream-->>Parser: bytes
    Parser-->>ReadArchive: ArchiveObject<br/>(name, class, version, index)
    ReadArchive-->>Client: true
    
    loop For each field
        Client->>ReadArchive: read_string() / read_int() / etc.
        ReadArchive->>Parser: read_string() / read_int() / etc.
        Parser->>Stream: read data
        Stream-->>Parser: bytes
        Parser-->>ReadArchive: parsed value
        ReadArchive-->>Client: value
    end
    
    Client->>ReadArchive: read_object_end()
    ReadArchive->>Parser: read_object_end()
    Parser->>Stream: check for end marker
    Stream-->>Parser: bytes
    Parser-->>ReadArchive: true
    ReadArchive-->>Client: true
```

**Sources:** [include/zenkit/Archive.hh:144-223](), [src/archive/ArchiveAscii.cc:36-88]()

## Data Type Serialization

ZenKit's archive system supports serialization of various data types:

| Type | Archive Entry | Size | Description |
|------|---------------|------|-------------|
| `std::string` | STRING | Variable | Null-terminated or length-prefixed |
| `int32_t` | INTEGER | 4 bytes | Signed 32-bit integer |
| `float` | FLOAT | 4 bytes | IEEE 754 single precision |
| `uint8_t` | BYTE | 1 byte | Unsigned 8-bit integer |
| `uint16_t` | WORD | 2 bytes | Unsigned 16-bit integer |
| `uint32_t` | ENUM | 4 bytes | Enumeration value |
| `bool` | BOOL | 1-4 bytes | Boolean (format-dependent) |
| `Color` | COLOR | 4 bytes | BGRA color (4 bytes) |
| `Vec3` | VEC3 | 12 bytes | 3D vector (3 floats) |
| `Vec2` | RAW_FLOAT | 8 bytes | 2D vector (2 floats) |
| `AxisAlignedBoundingBox` | RAW_FLOAT | 24 bytes | Min/max vectors (6 floats) |
| `Mat3` | RAW | 36 bytes | 3×3 matrix (9 floats) |
| Raw data | RAW | Variable | Arbitrary byte data |

**Sources:** [include/zenkit/Archive.hh:94-120](), [src/archive/ArchiveBinsafe.hh:11-31]()

## Integration Example

The following diagram shows how the core systems integrate to load a Gothic world file:

```mermaid
graph TB
    WorldFile["NEWWORLD.ZEN file"]
    VDF["Gothic's Worlds.vdf"]
    
    ReadPath["Read::from(path)"]
    VfsMount["Vfs::mount_disk(vdf)"]
    
    VfsResolve["vfs.resolve('NEWWORLD.ZEN')"]
    NodeRead["node->open_read()"]
    
    ArchiveFrom["ReadArchive::from(stream)"]
    DetectFormat["Detect format from header"]
    
    AsciiParser["ReadArchiveAscii"]
    BinaryParser["ReadArchiveBinary"]
    BinsafeParser["ReadArchiveBinsafe"]
    
    ReadObjects["read_object_begin()<br/>read fields<br/>read_object_end()"]
    
    WorldObject["World object populated"]
    
    WorldFile --> ReadPath
    VDF --> VfsMount
    
    VfsMount --> VfsResolve
    VfsResolve --> NodeRead
    NodeRead --> ArchiveFrom
    
    ArchiveFrom --> DetectFormat
    
    DetectFormat --> AsciiParser
    DetectFormat --> BinaryParser
    DetectFormat --> BinsafeParser
    
    AsciiParser --> ReadObjects
    BinaryParser --> ReadObjects
    BinsafeParser --> ReadObjects
    
    ReadObjects --> WorldObject
```

**Sources:** [src/Vfs.cc:176-195](), [include/zenkit/Archive.hh:127-131](), [include/zenkit/Stream.hh:106-111]()

## Error Handling

The core systems use exceptions for error conditions:

| Exception | Thrown By | Condition |
|-----------|-----------|-----------|
| `VfsBrokenDiskError` | `Vfs::mount_disk()` | Invalid VDF signature or corrupted archive |
| `VfsFileExistsError` | `Vfs::mkdir()`, `Vfs::mount()` | File already exists at path |
| `VfsNotFoundError` | `Vfs::mount()` | Parent node not found |
| `ParserError` | `ReadArchive::from()` | Invalid archive header or corrupted data |
| `ParserError` | Archive readers | Type mismatch or missing data |

**Sources:** [include/zenkit/Vfs.hh:19-32](), [include/zenkit/Error.hh](), [src/archive/ArchiveAscii.cc:21-32]()

## Memory Management

### VFS Memory Ownership

The `Vfs` class manages memory for mounted data through two mechanisms:

1. **Owned buffers** (`_m_data`): Unique pointers to heap-allocated byte arrays
2. **Memory-mapped files** (`_m_data_mapped`): When `ZK_ENABLE_MMAP` is enabled, uses OS memory mapping

`VfsFileDescriptor` uses reference counting for memory shared between multiple `VfsNode` instances.

**Sources:** [include/zenkit/Vfs.hh:214-218](), [src/Vfs.cc:39-58]()

### Archive Caching

`ReadArchive` maintains an object cache (`_m_cache`) to handle circular references in save games and avoid re-parsing objects:

```cpp
std::unordered_map<uint32_t, std::shared_ptr<Object>> _m_cache;
```

Objects are indexed by their archive index and shared via `std::shared_ptr`.

**Sources:** [include/zenkit/Archive.hh:258-259]()

## Performance Considerations

### Memory-Mapped I/O

When `ZK_ENABLE_MMAP` is enabled, file access uses memory-mapped I/O via the `ReadMmap` implementation. This provides:
- Zero-copy access to file data
- OS-level caching and prefetching
- Reduced memory usage for large files

**Sources:** [src/Stream.cc:303-313](), [src/Vfs.cc:407-418]()

### Chunked Reading

For formats that support it, ZenKit provides `proto::read_chunked()` helper for efficient parsing of chunk-based formats:

```cpp
proto::read_chunked<ChunkType>(r, "Context", [&](Read* r, ChunkType type) {
    // Process chunk
    return false; // continue reading
});
```

This pattern ensures proper cursor positioning even if chunk sizes are incorrect.

**Sources:** [include/zenkit/Stream.hh:145-212]()

---

