<!-- source: DeepWiki mcp.deepwiki.com · repo m4b/goblin · page 7 Archive Format Support · fetched 2026-11-16 -->

# Archive Format Support

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/ar.rs](examples/ar.rs)
- [examples/dyldinfo.rs](examples/dyldinfo.rs)
- [examples/lipo.rs](examples/lipo.rs)
- [examples/rdr.rs](examples/rdr.rs)
- [examples/scroll.rs](examples/scroll.rs)
- [src/archive/mod.rs](src/archive/mod.rs)
- [src/error.rs](src/error.rs)
- [tests/archive.rs](tests/archive.rs)
- [tests/compare_dyldinfos.rs](tests/compare_dyldinfos.rs)
- [tests/macho.rs](tests/macho.rs)

</details>



This page documents goblin's support for parsing Unix archive files (`.a` files), commonly used as static libraries. Archives are container formats that bundle multiple object files together with a symbol index for efficient linking. For information about parsing object files contained within archives, see the format-specific pages: [ELF Format Support](#4), [Mach-O Format Support](#6), or [PE Format Support](#5).

Sources: [src/archive/mod.rs:1-7]()

## Overview

Goblin supports three archive format variants:

| Variant | Index Format | Extended Names | Primary Use |
|---------|-------------|----------------|-------------|
| SysV/GNU | `/` member with big-endian offsets | `//` member with name table | Unix, Linux, GNU toolchains |
| BSD | `__.SYMDEF` or `__.SYMDEF SORTED` | `#1/<len>` prefix in member data | BSD systems, macOS |
| Windows | `/` member with little-endian structure | Same as SysV | Windows linkers (MSVC, MinGW) |

All formats share the same basic structure: an 8-byte magic number `!<arch>\n` followed by a sequence of members, each with a 60-byte header followed by member data aligned to 2-byte boundaries.

Sources: [src/archive/mod.rs:1-7](), [src/archive/mod.rs:18-20](), [src/archive/mod.rs:421-431]()

## Archive File Structure

```mermaid
graph TB
    File["Archive File"]
    Magic["Magic: '!<arch>\\n'<br/>8 bytes"]
    
    Index1["Symbol Index Member<br/>(optional)"]
    Index1Hdr["Header: identifier='/'"]
    Index1Data["Index Data<br/>(format varies)"]
    
    Index2["Second Index Member<br/>(Windows only)"]
    Index2Hdr["Header: identifier='/'"]
    Index2Data["Windows Linker Data"]
    
    NameTable["Name Table Member<br/>(SysV optional)"]
    NameTableHdr["Header: identifier='//'"]
    NameTableData["Newline-delimited names"]
    
    Member1["Object File Member 1"]
    Member1Hdr["MemberHeader<br/>60 bytes"]
    Member1Data["Member Data<br/>(ELF/Mach-O/COFF)"]
    
    Member2["Object File Member 2"]
    Member2Hdr["MemberHeader<br/>60 bytes"]
    Member2Data["Member Data"]
    
    Padding1["Padding<br/>(if needed)"]
    Padding2["Padding<br/>(if needed)"]
    
    File --> Magic
    Magic --> Index1
    Index1 --> Index1Hdr
    Index1Hdr --> Index1Data
    Index1Data --> Index2
    Index2 --> Index2Hdr
    Index2Hdr --> Index2Data
    Index2Data --> NameTable
    NameTable --> NameTableHdr
    NameTableHdr --> NameTableData
    NameTableData --> Member1
    Member1 --> Member1Hdr
    Member1Hdr --> Member1Data
    Member1Data --> Padding1
    Padding1 --> Member2
    Member2 --> Member2Hdr
    Member2Hdr --> Member2Data
    Member2Data --> Padding2
```

**Archive File Structure**: Each archive begins with the magic signature, followed by optional special members (symbol indices, name table), then regular object file members. All members are 2-byte aligned with padding inserted as needed.

Sources: [src/archive/mod.rs:18-20](), [src/archive/mod.rs:44-59](), [src/archive/mod.rs:448-508]()

## Member Header Format

The `MemberHeader` structure defines the metadata for each archive member:

```mermaid
graph LR
    subgraph MemberHeader["MemberHeader (60 bytes, repr(C))"]
        Identifier["identifier[16]<br/>ASCII, space-padded"]
        Timestamp["timestamp[12]<br/>Decimal ASCII"]
        OwnerID["owner_id[6]<br/>Decimal ASCII"]
        GroupID["group_id[6]<br/>Decimal ASCII"]
        Mode["mode[8]<br/>Octal ASCII"]
        FileSize["file_size[10]<br/>Decimal ASCII"]
        Terminator["terminator[2]<br/>0x60 0x0A"]
    end
    
    Identifier --> Timestamp
    Timestamp --> OwnerID
    OwnerID --> GroupID
    GroupID --> Mode
    Mode --> FileSize
    FileSize --> Terminator
```

**Member Header Layout**: All numeric fields are stored as ASCII strings, right-padded with spaces. The identifier field contains the member name or a reference to an extended name.

| Field | Offset | Size | Format | Description |
|-------|--------|------|--------|-------------|
| identifier | 0 | 16 | ASCII | Filename or name reference |
| timestamp | 16 | 12 | Decimal | Modification time (Unix timestamp) |
| owner_id | 28 | 6 | Decimal | File owner UID |
| group_id | 34 | 6 | Decimal | File group GID |
| mode | 40 | 8 | Octal | File permissions |
| file_size | 48 | 10 | Decimal | Size of member data (excluding header) |
| terminator | 58 | 2 | Binary | Fixed bytes: `0x60 0x0A` |

Sources: [src/archive/mod.rs:22-59](), [src/archive/mod.rs:67]()

## Archive Parsing Pipeline

```mermaid
flowchart TD
    Start["Archive::parse(buffer)"]
    CheckMagic["Check magic number<br/>'!<arch>\\n'"]
    InitStructures["Initialize:<br/>member_array<br/>index<br/>index_type<br/>sysv_name_index"]
    
    LoopStart["While offset < buffer.len()"]
    AlignOffset["Align offset to<br/>2-byte boundary"]
    ParseMember["Member::parse(buffer, offset)"]
    
    CheckName{"Check member<br/>identifier"}
    
    IndexMember["identifier == '/'"]
    ParseSysV["Index::parse_sysv_index()<br/>Set index_type = SysV"]
    ParseWindows["Index::parse_windows_linker_member()<br/>Set index_type = Windows"]
    
    BSDMember["identifier == '__.SYMDEF'<br/>or '__.SYMDEF SORTED'"]
    ParseBSD["Index::parse_bsd_symdef()<br/>Set index_type = BSD"]
    
    NameTableMember["identifier == '//'"]
    ParseNameTable["NameIndex::parse()"]
    
    RegularMember["Regular member"]
    AddToArray["Add to member_array"]
    
    AdvanceOffset["offset += member.size()"]
    
    BuildMaps["Build members hashmap<br/>Build symbol_index hashmap<br/>Resolve extended names"]
    
    ReturnArchive["Return Archive"]
    ErrorReturn["Return Error"]
    
    Start --> CheckMagic
    CheckMagic -->|Valid| InitStructures
    CheckMagic -->|Invalid| ErrorReturn
    InitStructures --> LoopStart
    
    LoopStart -->|More data| AlignOffset
    LoopStart -->|Done| BuildMaps
    
    AlignOffset --> ParseMember
    ParseMember --> CheckName
    
    CheckName --> IndexMember
    CheckName --> BSDMember
    CheckName --> NameTableMember
    CheckName --> RegularMember
    
    IndexMember -->|First '/'| ParseSysV
    IndexMember -->|Second '/'| ParseWindows
    ParseSysV --> AdvanceOffset
    ParseWindows --> AdvanceOffset
    
    BSDMember --> ParseBSD
    ParseBSD --> AdvanceOffset
    
    NameTableMember --> ParseNameTable
    ParseNameTable --> AdvanceOffset
    
    RegularMember --> AddToArray
    AddToArray --> AdvanceOffset
    
    AdvanceOffset --> LoopStart
    
    BuildMaps --> ReturnArchive
```

**Archive Parsing Flow**: The parser identifies special members (symbol indices, name tables) by their identifier field and processes them separately from regular object file members. The order of special members determines the archive format variant.

Sources: [src/archive/mod.rs:448-544]()

## Member Representation

The `Member` struct represents a parsed archive member with resolved name and location information:

```mermaid
classDiagram
    class Member {
        +Header header
        +u64 header_offset
        +u64 offset
        +Option~str~ bsd_name
        +Option~str~ sysv_name
        +parse(buffer, offset) Member
        +size() usize
        +extended_name() str
        +raw_name() str
    }
    
    class Header {
        +str name
        +usize size
    }
    
    Member --> Header : contains
    
    note for Member "offset points to member data\nheader_offset points to header\nNames resolved from BSD/SysV extensions"
```

**Member Structure**: Each member tracks both the raw header name and any extended name resolution from BSD or SysV naming schemes.

### Extended Name Handling

Different archive variants handle long filenames differently:

**SysV/GNU Extended Names** (`identifier` starts with `/`):
- Member identifier is `/N` where N is a decimal offset into the name table
- Name table is a special member with identifier `//`
- Names in table are newline-delimited
- Example: identifier `/42` → lookup offset 42 in name table

**BSD Extended Names** (`identifier` is `#1/<len>`):
- Identifier encodes the length of the filename
- The actual filename follows immediately after the header (before member data)
- The filename is subtracted from the reported file size
- Example: `#1/24` → next 24 bytes are the filename

Sources: [src/archive/mod.rs:93-195](), [src/archive/mod.rs:127-146](), [src/archive/mod.rs:163-177](), [src/archive/mod.rs:369-415]()

## Symbol Index Formats

Archive symbol indices provide fast lookup from symbol names to the archive members that define them. Goblin supports three distinct formats:

### SysV/GNU Symbol Index

```mermaid
graph TB
    subgraph SysVIndex["SysV Index Member (identifier='/')"]
        Count["Symbol Count<br/>4 bytes, big-endian u32"]
        Offsets["Member Offsets<br/>count * 4 bytes<br/>big-endian u32 array"]
        Strings["String Table<br/>null-terminated strings"]
    end
    
    Count --> Offsets
    Offsets --> Strings
    
    note1["Each offset points to the<br/>header_offset of a member"]
    note2["Symbol i at Offsets[i]<br/>has name Strings[i]"]
    
    Offsets -.-> note1
    Strings -.-> note2
```

**SysV Index Structure**: Symbol count followed by archive offsets (big-endian), then null-terminated symbol names in the same order.

Sources: [src/archive/mod.rs:210-239]()

### BSD Symbol Index

```mermaid
graph TB
    subgraph BSDIndex["BSD Index Member (identifier='__.SYMDEF' or '__.SYMDEF SORTED')"]
        EntryBytes["Entry Table Size<br/>4 bytes, little-endian u32"]
        Entries["Entry Table<br/>entries * 8 bytes"]
        StringBytes["String Table Size<br/>4 bytes, little-endian u32"]
        Strings["String Table<br/>null-terminated strings"]
    end
    
    subgraph Entry["Each Entry (8 bytes)"]
        StrOffset["String Offset<br/>4 bytes, LE u32"]
        MemOffset["Member Offset<br/>4 bytes, LE u32"]
    end
    
    EntryBytes --> Entries
    Entries --> Entry
    Entry --> StringBytes
    StringBytes --> Strings
    
    note1["String offset is relative<br/>to start of string table"]
    note2["Member offset is absolute<br/>archive offset"]
    
    StrOffset -.-> note1
    MemOffset -.-> note2
```

**BSD Index Structure**: Entries table with parallel string offsets and member offsets, followed by string table. Uses little-endian encoding throughout.

Sources: [src/archive/mod.rs:242-315]()

### Windows Second Linker Member

```mermaid
graph TB
    subgraph WindowsIndex["Windows Index Member (second '/' member)"]
        MemberCount["Member Count<br/>4 bytes, little-endian u32"]
        MemberOffsets["Member Offsets<br/>count * 4 bytes, LE u32"]
        SymbolCount["Symbol Count<br/>4 bytes, little-endian u32"]
        SymbolIndices["Symbol Indices<br/>count * 2 bytes, LE u16"]
        Strings["String Table<br/>null-terminated strings"]
    end
    
    MemberCount --> MemberOffsets
    MemberOffsets --> SymbolCount
    SymbolCount --> SymbolIndices
    SymbolIndices --> Strings
    
    note1["SymbolIndices[i] is 1-based<br/>index into MemberOffsets"]
    note2["First member = 1, not 0"]
    
    SymbolIndices -.-> note1
    SymbolIndices -.-> note2
```

**Windows Index Structure**: Two-level indirection—symbol indices point to member offsets which point to actual archive members. Extends the SysV format with more efficient indexing.

Sources: [src/archive/mod.rs:317-362]()

## Archive API

The `Archive` struct provides methods for accessing archive contents:

```mermaid
classDiagram
    class Archive {
        -Vec~Member~ member_array
        -BTreeMap~str, usize~ members
        -BTreeMap~str, usize~ symbol_index
        +parse(buffer) Result~Archive~
        +get(member_name) Option~Member~
        +get_at(index) Option~Member~
        +len() usize
        +extract(member_name, buffer) Result~bytes~
        +summarize() Vec~(str, Member, Vec~str~)~
        +members() Vec~str~
        +member_of_symbol(symbol) Option~str~
    }
    
    class Member {
        +Header header
        +u64 header_offset
        +u64 offset
        +extended_name() str
    }
    
    Archive --> Member : contains many
```

**Archive Methods**: The main interface for working with parsed archives, providing both name-based and index-based access to members and symbol lookups.

### Key Operations

**Member Lookup by Name** (`Archive::get`):
```rust
// Get member by extended name
let member = archive.get("myobject.o")?;
```

**Member Lookup by Index** (`Archive::get_at`):
```rust
// Get member by position (order in file)
let first_member = archive.get_at(0)?;
```

**Extract Member Data** (`Archive::extract`):
```rust
// Extract raw bytes for a member
let bytes = archive.extract("myobject.o", buffer)?;
// Parse extracted object file
let elf = goblin::elf::Elf::parse(bytes)?;
```

**Symbol Resolution** (`Archive::member_of_symbol`):
```rust
// Find which member defines a symbol
if let Some(member_name) = archive.member_of_symbol("_start") {
    println!("_start defined in: {}", member_name);
}
```

**Archive Summary** (`Archive::summarize`):
```rust
// Get (name, member, symbols) for all members
for (name, member, symbols) in archive.summarize() {
    println!("{}: {} symbols", name, symbols.len());
}
```

Sources: [src/archive/mod.rs:437-615]()

## Format Detection and Compatibility

Archive format detection is automatic based on the structure of symbol index members:

```mermaid
flowchart TD
    Start["Parsing special members"]
    
    FirstSlash["First '/' member"]
    CheckIndexType{"index_type<br/>state?"}
    SetSysV["index_type = SysV<br/>Parse as SysV index"]
    SetWindows["index_type = Windows<br/>Parse as Windows extension"]
    ErrorBSD["Error: SysV after BSD"]
    ErrorMulti["Error: >2 Windows members"]
    
    BSDSymdef["'__.SYMDEF' member"]
    CheckNone{"index_type<br/>== None?"}
    SetBSD["index_type = BSD<br/>Parse as BSD index"]
    ErrorSysV["Error: BSD after SysV"]
    
    Start --> FirstSlash
    Start --> BSDSymdef
    
    FirstSlash --> CheckIndexType
    CheckIndexType -->|None| SetSysV
    CheckIndexType -->|SysV| SetWindows
    CheckIndexType -->|BSD| ErrorBSD
    CheckIndexType -->|Windows| ErrorMulti
    
    BSDSymdef --> CheckNone
    CheckNone -->|Yes| SetBSD
    CheckNone -->|No| ErrorSysV
```

**Format Detection Logic**: The parser maintains state about which index format has been encountered. Mixed formats are rejected as malformed.

Format compatibility guarantees:

| Archive Type | Can Parse | Notes |
|--------------|-----------|-------|
| SysV/GNU (.a) | ✓ | Standard Unix archives |
| SysV + Windows extension | ✓ | Second `/` member |
| BSD (.a) | ✓ | `__.SYMDEF` or `__.SYMDEF SORTED` |
| Mixed SysV+BSD | ✗ | Returns `Error::Malformed` |
| Mixed BSD+SysV | ✗ | Returns `Error::Malformed` |

Sources: [src/archive/mod.rs:471-508]()

## Error Handling

Common parsing errors:

| Error Type | Cause | Example |
|------------|-------|---------|
| `Error::BadMagic` | Invalid magic number | Not an archive file |
| `Error::Malformed` | Invalid structure | "SysV index occurs after BSD index" |
| `Error::BufferTooShort` | Index size exceeds buffer | Truncated or corrupted index |
| `Error::Scroll` | Read error | Buffer too small for header |

The parser validates:
- Magic number matches `!<arch>\n`
- Symbol index counts don't exceed buffer capacity
- Member offsets are valid
- Extended name references resolve correctly
- Format consistency (no mixed SysV/BSD indices)

Sources: [src/archive/mod.rs:452-454](), [src/archive/mod.rs:224-226](), [src/archive/mod.rs:282-284](), [src/archive/mod.rs:328-330](), [src/archive/mod.rs:484-489](), [tests/archive.rs:679-701]()

## Usage Examples

### Basic Parsing and Member Extraction

```rust
use goblin::archive::Archive;

// Parse archive
let buffer = std::fs::read("libfoo.a")?;
let archive = Archive::parse(&buffer)?;

// List members
println!("Archive contains {} members:", archive.len());
for member_name in archive.members() {
    println!("  {}", member_name);
}

// Extract specific member
let bytes = archive.extract("object.o", &buffer)?;
let obj = goblin::Object::parse(bytes)?;
```

Sources: [examples/ar.rs:9-42](), [tests/archive.rs:38-55]()

### Symbol Lookup

```rust
// Find which member defines a symbol
if let Some(member_name) = archive.member_of_symbol("_start") {
    let member = archive.get(member_name).unwrap();
    println!("_start is in {} at offset 0x{:x}", 
             member_name, member.offset);
}
```

Sources: [tests/archive.rs:38-54](), [examples/ar.rs:28]()

### Full Archive Inspection

```rust
// Get comprehensive summary
for (name, member, symbols) in archive.summarize() {
    println!("Member: {}", name);
    println!("  Size: {} bytes", member.size());
    println!("  Offset: 0x{:x}", member.offset);
    println!("  Symbols: {}", symbols.len());
    for symbol in &symbols {
        println!("    {}", symbol);
    }
}
```

Sources: [src/archive/mod.rs:581-595](), [tests/archive.rs:68-109]()

### Iterating All Members

```rust
// Access members by index
for i in 0..archive.len() {
    if let Some(member) = archive.get_at(i) {
        let name = member.extended_name();
        // Extract and parse member
        let bytes = &buffer[member.offset as usize..][..member.size()];
        match goblin::Object::parse(bytes) {
            Ok(obj) => println!("{}: {:?}", name, obj),
            Err(e) => eprintln!("{}: parse error: {}", name, e),
        }
    }
}
```

Sources: [tests/archive.rs:94-108]()

## Implementation Notes

### Memory Efficiency

The `Archive` struct uses zero-copy parsing—all strings and data reference the original buffer via lifetimes. The internal maps use `BTreeMap` for deterministic ordering and `no_std` compatibility.

- `member_array`: Original parse order preserved
- `members`: Name → index mapping (sorted)
- `symbol_index`: Symbol → member index mapping (sorted)

Sources: [src/archive/mod.rs:437-445]()

### Alignment Handling

Archive members must start on 2-byte boundaries. The parser:
1. Checks alignment after parsing each header: `if offset & 1 == 1 { offset += 1 }`
2. Skips padding bytes inserted by the archiver
3. Member size excludes padding (size is actual data, not including alignment bytes)

Sources: [src/archive/mod.rs:40-43](), [src/archive/mod.rs:122-125](), [src/archive/mod.rs:461-463]()

### Name Resolution Priority

When multiple name schemes are present, `extended_name()` returns in order:
1. BSD extended name (`bsd_name`)
2. SysV extended name (`sysv_name`)
3. Raw identifier (trimmed)

This ensures correct behavior regardless of archive format variant.

Sources: [src/archive/mod.rs:180-188]()

---

