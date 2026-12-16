<!-- source: DeepWiki mcp.deepwiki.com · repo GothicKit/ZenKit · extra page Archive Formats · fetched 2026-11-16 -->

# Archive Formats

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/zenkit/Archive.hh](include/zenkit/Archive.hh)
- [include/zenkit/Boxes.hh](include/zenkit/Boxes.hh)
- [include/zenkit/Misc.hh](include/zenkit/Misc.hh)
- [src/Boxes.cc](src/Boxes.cc)
- [src/archive/ArchiveAscii.cc](src/archive/ArchiveAscii.cc)
- [src/archive/ArchiveAscii.hh](src/archive/ArchiveAscii.hh)
- [src/archive/ArchiveBinary.cc](src/archive/ArchiveBinary.cc)
- [src/archive/ArchiveBinary.hh](src/archive/ArchiveBinary.hh)
- [src/archive/ArchiveBinsafe.cc](src/archive/ArchiveBinsafe.cc)
- [src/archive/ArchiveBinsafe.hh](src/archive/ArchiveBinsafe.hh)
- [tests/samples/ascii.zen](tests/samples/ascii.zen)

</details>



This page documents the three serialization formats supported by ZenKit's archive system: ASCII, Binary, and Binsafe. These formats define how ZenGin archives (primarily `.ZEN` world files) encode structured object hierarchies and their properties on disk.

For information about the stream abstraction used to read archive data, see [Stream Abstraction](#2.1.1). For the object serialization framework built on top of these formats, see [Object System](#2.2.2).

## Overview

ZenKit supports three distinct archive formats, all of which represent the same logical structure but differ in their encoding schemes:

| Format | Encoding | Use Case | Key Characteristics |
|--------|----------|----------|---------------------|
| **ASCII** | Text-based | Human-readable, debugging | Field names stored as text, values tagged with type identifiers |
| **Binary** | Pure binary | Compact storage | No field names, fixed-length binary encoding |
| **Binsafe** | Binary with metadata | Space-efficient with validation | Field names hashed, type tags for validation |

All three formats are exposed through a common interface defined by the `ReadArchive` and `WriteArchive` abstract base classes. Format detection occurs automatically during archive loading based on the archive header.

**Sources:** [include/zenkit/Archive.hh:19-27](), [include/zenkit/Archive.hh:29-77]()

## Class Hierarchy

```mermaid
classDiagram
    class ReadArchive {
        <<abstract>>
        +from(Read*) ReadArchive
        +read_object_begin(ArchiveObject&) bool
        +read_object_end() bool
        +read_string() string
        +read_int() int32
        +read_float() float
        #read_header()*
        #skip_entry()*
        #ArchiveHeader header
        #Read* read
    }
    
    class WriteArchive {
        <<abstract>>
        +to(Write*, ArchiveFormat) WriteArchive
        +write_object_begin(string_view, string_view, uint16) uint32
        +write_object_end()
        +write_string(string_view, string_view)
        +write_int(string_view, int32)
        #write_header()*
    }
    
    class ReadArchiveAscii {
        -int32 _m_objects
        +read_header()
        +read_object_begin(ArchiveObject&) bool
        +read_string() string
        -read_entry(string_view) string
    }
    
    class ReadArchiveBinary {
        -stack~uint64~ _m_object_end
        -int32 _m_objects
        +read_header()
        +read_object_begin(ArchiveObject&) bool
        +skip_object(bool)
    }
    
    class ReadArchiveBinsafe {
        -uint32 _m_object_count
        -uint32 _m_bs_version
        -vector~hash_table_entry~ _m_hash_table_entries
        +read_header()
        +read_object_begin(ArchiveObject&) bool
        -get_entry_key() string
        -ensure_entry_meta~ArchiveEntryType~() uint16
    }
    
    class WriteArchiveAscii {
        -Write* _m_write
        -uint32 _m_index
        -uint32 _m_indent
        +write_header()
        +write_object_begin(...) uint32
        -write_indent()
        -write_entry(string_view, string_view, string_view)
    }
    
    class WriteArchiveBinary {
        -Write* _m_write
        -uint32 _m_index
        -stack~size_t~ _m_objects
        +write_header()
        +write_object_begin(...) uint32
    }
    
    class WriteArchiveBinsafe {
        -Write* _m_write
        -uint32 _m_index
        -map~string,uint16~ _m_hash_keys
        +write_header()
        +write_object_begin(...) uint32
        -write_entry(string_view, ArchiveEntryType)
    }
    
    ReadArchive <|-- ReadArchiveAscii
    ReadArchive <|-- ReadArchiveBinary
    ReadArchive <|-- ReadArchiveBinsafe
    WriteArchive <|-- WriteArchiveAscii
    WriteArchive <|-- WriteArchiveBinary
    WriteArchive <|-- WriteArchiveBinsafe
```

**Sources:** [include/zenkit/Archive.hh:122-260](), [include/zenkit/Archive.hh:262-305](), [src/archive/ArchiveAscii.hh:8-81](), [src/archive/ArchiveBinary.hh:10-81](), [src/archive/ArchiveBinsafe.hh:38-128]()

## Common Archive Structure

All three formats share a common logical structure consisting of a header followed by a sequence of serialized objects:

### Archive Header

The `ArchiveHeader` structure contains metadata about the archive:

| Field | Type | Description |
|-------|------|-------------|
| `version` | `int32_t` | Format version (always `1`) |
| `archiver` | `string` | Archive class name (`zCArchiverGeneric` or `zCArchiverBinSafe`) |
| `format` | `ArchiveFormat` | Format identifier (`ASCII`, `BINARY`, or `BINSAFE`) |
| `save` | `bool` | Whether this is a save-game archive |
| `user` | `string` | Username of the creator |
| `date` | `string` | Creation timestamp (German format) |

The header is always stored in ASCII text format, regardless of the format used for the object data. This allows format detection before parsing the body.

**Sources:** [include/zenkit/Archive.hh:38-77]()

### Archive Objects

Each serialized object has metadata represented by `ArchiveObject`:

| Field | Type | Description |
|-------|------|-------------|
| `object_name` | `string` | Internal object identifier |
| `class_name` | `string` | ZenGin class name (for type identification) |
| `version` | `uint16_t` | Object schema version |
| `index` | `uint32_t` | Unique object index within archive |

Objects can be nested hierarchically, with parent-child relationships encoded through sequential nesting in the stream.

**Sources:** [include/zenkit/Archive.hh:79-92]()

### Entry Types

All formats support the following data types, enumerated in `ArchiveEntryType`:

| Type | C++ Type | Description |
|------|----------|-------------|
| `STRING` | `std::string` | Variable-length text |
| `INTEGER` | `int32_t` | Signed 32-bit integer |
| `FLOAT` | `float` | IEEE 754 single-precision |
| `BYTE` | `uint8_t` | Unsigned 8-bit integer |
| `WORD` | `uint16_t` | Unsigned 16-bit integer |
| `BOOL` | `bool` | Boolean value |
| `ENUM` | `uint32_t` | Enumeration constant |
| `VEC3` | `Vec3` | 3D vector (3 floats) |
| `VEC2` | `Vec2` | 2D vector (2 floats) |
| `COLOR` | `Color` | RGBA color (4 bytes) |
| `RAW` | `byte[]` | Arbitrary binary data |
| `RAW_FLOAT` | `float[]` | Array of floats |
| `HASH` | `uint32_t` | Hash key reference (Binsafe only) |

**Sources:** [include/zenkit/Archive.hh:94-120](), [include/zenkit/Misc.hh:19-330](), [include/zenkit/Boxes.hh:14-27]()

## ASCII Format

The ASCII format is a human-readable text encoding that uses indentation to represent hierarchy and labeled key-value pairs for properties.

### File Structure

```
ZenGin Archive
ver 1
zCArchiverGeneric
ASCII
saveGame 0
date 1.1.2001 00:00:00
user username
END
objects <count>
END

[object_name class_name version index]
    field_name=type:value
    [child_object child_class version index]
        field_name=type:value
    []
[]
```

### ASCII Format Diagram

```mermaid
graph TB
    subgraph "ASCII Archive Structure"
        Header["Header (ASCII Text)<br/>version, archiver, format<br/>user, date, saveGame"]
        ObjectCount["Object Count Line<br/>'objects N'"]
        
        subgraph "Object Encoding"
            ObjBegin["Object Begin<br/>'[name class ver idx]'"]
            Entry1["Entry<br/>'field=type:value'"]
            Entry2["Entry<br/>'field=type:value'"]
            ChildObj["Child Object<br/>(recursive)"]
            ObjEnd["Object End<br/>'[]'"]
        end
    end
    
    Header --> ObjectCount
    ObjectCount --> ObjBegin
    ObjBegin --> Entry1
    Entry1 --> Entry2
    Entry2 --> ChildObj
    ChildObj --> ObjEnd
    
    style Header fill:#f9f9f9
    style ObjectCount fill:#f9f9f9
    style ObjBegin fill:#e8e8e8
    style ObjEnd fill:#e8e8e8
```

**Sources:** [tests/samples/ascii.zen:1-36]()

### Entry Format Examples

ASCII entries follow the pattern `name=type:value`:

```
someField0=string:a basic string
someField1=int:672
someField2=float:12.12421
someField6=bool:1
someField7=color:1 2 3 255
someField8=vec3:50 100.123 -150
someField9=rawFloat:111.11 -12.99
someField11=raw:d8a47e3f00000000e584d23d
```

The `raw` type encodes binary data as hexadecimal strings (2 hex characters per byte). The `rawFloat` type stores floating-point arrays as space-separated decimal values.

**Sources:** [src/archive/ArchiveAscii.cc:90-241](), [tests/samples/ascii.zen:13-32]()

### Implementation Details

The `ReadArchiveAscii` parser reads line-by-line from the input stream:

- Object begin/end markers are detected by parsing lines with `sscanf`
- Entry parsing extracts the type tag after the `=` sign and before the `:`
- Type conversion uses `std::stoi`, `std::stof`, etc. for primitive types
- Raw binary data is decoded from hex using `std::from_chars`

The `WriteArchiveAscii` writer maintains an indentation level counter to format nested objects with tabs.

**Sources:** [src/archive/ArchiveAscii.cc:36-89](), [src/archive/ArchiveAscii.cc:243-456](), [src/archive/ArchiveAscii.hh:8-81]()

## Binary Format

The Binary format uses pure binary encoding with no field names, optimized for minimal file size. Field order is strictly defined by the object schema.

### File Structure

```
[ASCII Header]
objects <count>
END\n

[Binary Object 1]
    uint32: total_object_size
    uint16: version
    uint32: index
    string0: object_name
    string0: class_name
    [Binary Entries]
        <direct binary values>
    [Binary Child Objects]
[Binary Object 2]
...
```

### Binary Format Diagram

```mermaid
graph TB
    subgraph "Binary Archive Structure"
        Header["Header (ASCII Text)"]
        
        subgraph "Object Structure"
            Size["uint32: object_size"]
            Version["uint16: version"]
            Index["uint32: index"]
            ObjName["string0: object_name"]
            ClassName["string0: class_name"]
            Data["Binary Entry Data<br/>(no field names)"]
            Children["Child Objects<br/>(recursive)"]
        end
        
        NextObj["Next Object<br/>(same structure)"]
    end
    
    Header --> Size
    Size --> Version
    Version --> Index
    Index --> ObjName
    ObjName --> ClassName
    ClassName --> Data
    Data --> Children
    Children --> NextObj
    
    style Header fill:#f9f9f9
    style Size fill:#e8e8e8
    style Data fill:#d0d0d0
```

**Sources:** [src/archive/ArchiveBinary.cc:11-50]()

### Binary Encoding

The Binary format directly writes values in their native binary representation:

| Type | Encoding |
|------|----------|
| `int32_t` | 4 bytes, little-endian |
| `float` | 4 bytes, IEEE 754 |
| `uint8_t` | 1 byte |
| `uint16_t` | 2 bytes, little-endian |
| `bool` | 1 byte (0 or 1) |
| `Color` | 4 bytes (BGRA order) |
| `Vec3` | 12 bytes (3 floats) |
| `string` | null-terminated C string |

Enumeration values are stored as single bytes rather than 4-byte integers for space efficiency.

**Sources:** [src/archive/ArchiveBinary.cc:52-111](), [src/archive/ArchiveBinary.cc:172-233]()

### Size Prefixes and Skipping

Each object begins with a `uint32_t` size field indicating the total byte length of the object, including all children. This enables efficient object skipping:

```cpp
void skip_object(bool skip_current) {
    if (skip_current) {
        read->seek(_m_object_end.top(), Whence::BEG);
        _m_object_end.pop();
    } else {
        read->seek(read->read_uint() - 4, Whence::CUR);
    }
}
```

The size prefix is updated retroactively during writing by seeking back to the object start position.

**Sources:** [src/archive/ArchiveBinary.cc:117-124](), [src/archive/ArchiveBinary.cc:131-155]()

## Binsafe Format

The Binsafe format combines binary encoding with a hash table for field names, providing both space efficiency and type safety through explicit type tags.

### File Structure

```
[ASCII Header]
uint32: bs_version (always 2)
uint32: object_count
uint32: hash_table_offset

[Binary Object Data]
    HASH entry (field name reference)
    Type tag + value
    ...

[Hash Table at offset]
    uint32: entry_count
    [Hash Entries]
        uint16: key_length
        uint16: insertion_index
        uint32: hash_value
        string: key
```

### Binsafe Format Diagram

```mermaid
graph TB
    subgraph "Binsafe Archive Structure"
        Header["Header (ASCII Text)"]
        Version["uint32: bs_version (2)"]
        ObjCount["uint32: object_count"]
        TableOffset["uint32: hash_table_offset"]
        
        subgraph "Object Data Region"
            ObjHeader["Object Header<br/>(STRING entry)"]
            
            subgraph "Entry Encoding"
                Hash["HASH (0x12)<br/>uint32: key_index"]
                TypeTag["Type Tag<br/>(0x01-0x12)"]
                Value["Value Data"]
            end
            
            MoreEntries["More Entries..."]
        end
        
        subgraph "Hash Table (at end)"
            TableSize["uint32: table_size"]
            Entry1["Entry: len, idx, hash, key"]
            Entry2["Entry: len, idx, hash, key"]
            EntryN["Entry: len, idx, hash, key"]
        end
    end
    
    Header --> Version
    Version --> ObjCount
    ObjCount --> TableOffset
    TableOffset --> ObjHeader
    ObjHeader --> Hash
    Hash --> TypeTag
    TypeTag --> Value
    Value --> MoreEntries
    MoreEntries -.->|jump to| TableSize
    TableSize --> Entry1
    Entry1 --> Entry2
    Entry2 --> EntryN
    
    style Header fill:#f9f9f9
    style Hash fill:#e8e8e8
    style TypeTag fill:#d0d0d0
    style TableSize fill:#e8e8e8
```

**Sources:** [src/archive/ArchiveBinsafe.cc:13-36]()

### Hash Table Structure

The hash table is stored at the end of the archive and maps field names to insertion indices. During reading, the table is loaded into memory first:

```cpp
struct hash_table_entry {
    std::string key;
    uint32_t hash;  // Hash value modulo 0x61
};

vector<hash_table_entry> _m_hash_table_entries;
```

Field names are referenced by their insertion index (a `uint16_t`) rather than being stored inline, reducing redundancy when the same field appears in multiple objects.

**Sources:** [src/archive/ArchiveBinsafe.hh:33-36](), [src/archive/ArchiveBinsafe.cc:17-36]()

### Entry Encoding

Each entry consists of two parts:

1. **HASH entry** (`0x12` byte + `uint32_t` index): References the field name
2. **Type-tagged value**: Type byte + length (for variable types) + data

For example, a string field:
```
12 00 00 00 05  [HASH, index=5]
01 00 0A        [STRING type, length=10]
48 65 6C 6C...  ["Hello..."]
```

The `ensure_entry_meta<T>()` template method validates that the actual type matches the expected type:

```cpp
template <ArchiveEntryType tp>
uint16_t ensure_entry_meta() {
    auto type = read->read_ubyte();
    if (type != ArchiveEntryType::HASH) {
        throw ParserError{"invalid format"};
    }
    read->seek(sizeof(uint32_t), Whence::CUR);  // Skip hash index
    
    type = read->read_ubyte();
    if (type != tp) {
        throw ParserError{"type mismatch"};
    }
    // Return length for variable-length types
}
```

**Sources:** [src/archive/ArchiveBinsafe.cc:100-111](), [src/archive/ArchiveBinsafe.cc:250-273](), [src/archive/ArchiveBinsafe.hh:68-69]()

### Write-Time Hash Table Construction

During writing, the `WriteArchiveBinsafe` maintains a map of encountered field names:

```cpp
map<string, uint16_t> _m_hash_keys;
```

When writing an entry, if the field name hasn't been seen before, it's added to the map with the next available index. At finalization, the hash table is written and the offset is backpatched into the header.

**Sources:** [src/archive/ArchiveBinsafe.cc:459-472](), [src/archive/ArchiveBinsafe.cc:400-457](), [src/archive/ArchiveBinsafe.hh:121-126]()

## Format Selection and Detection

### Reading Archives

Format detection is automatic when using `ReadArchive::from()`:

```mermaid
graph TD
    Start["ReadArchive::from(Read*)"]
    LoadHeader["Load ArchiveHeader<br/>(always ASCII)"]
    CheckFormat{"header.format?"}
    
    CreateAscii["new ReadArchiveAscii"]
    CreateBinary["new ReadArchiveBinary"]
    CreateBinsafe["new ReadArchiveBinsafe"]
    
    CallReadHeader["reader->read_header()"]
    Return["return unique_ptr"]
    
    Start --> LoadHeader
    LoadHeader --> CheckFormat
    CheckFormat -->|"ASCII"| CreateAscii
    CheckFormat -->|"BINARY"| CreateBinary
    CheckFormat -->|"BINSAFE"| CreateBinsafe
    CreateAscii --> CallReadHeader
    CreateBinary --> CallReadHeader
    CreateBinsafe --> CallReadHeader
    CallReadHeader --> Return
```

The header parsing examines the fourth line to determine the format:
- `"ASCII"` → `ArchiveFormat::ASCII`
- `"BINARY"` → `ArchiveFormat::BINARY`
- `"BIN_SAFE"` → `ArchiveFormat::BINSAFE`

**Sources:** [include/zenkit/Archive.hh:131](), [src/archive/Archive.cc:12-51]()

### Writing Archives

Format selection is explicit when creating a writer:

```cpp
auto writer = WriteArchive::to(write_stream, ArchiveFormat::BINSAFE);
// or
auto writer = WriteArchive::to_save(write_stream, ArchiveFormat::ASCII);
```

The `to_save()` variant sets the `save` flag in the archive header, indicating the archive contains save-game data.

**Sources:** [include/zenkit/Archive.hh:266-267](), [src/archive/Archive.cc:53-72]()

## Performance Characteristics

| Format | Read Speed | Write Speed | File Size | Validation | Debugging |
|--------|-----------|-------------|-----------|------------|-----------|
| **ASCII** | Slow | Slow | Largest | None | Excellent |
| **Binary** | Fast | Fast | Smallest | None | None |
| **Binsafe** | Fast | Medium | Small | Strong | None |

**ASCII** is preferred for version control, manual editing, and debugging due to its human readability.

**Binary** is optimal for release builds where minimal file size and maximum I/O performance are priorities.

**Binsafe** provides a middle ground with type validation to catch serialization errors, making it suitable for save-game data where data integrity is critical.

**Sources:** [src/archive/ArchiveAscii.cc:1-456](), [src/archive/ArchiveBinary.cc:1-272](), [src/archive/ArchiveBinsafe.cc:1-473]()

---

