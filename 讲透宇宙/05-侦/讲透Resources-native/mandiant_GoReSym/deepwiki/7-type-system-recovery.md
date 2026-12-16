<!-- source: DeepWiki mcp.deepwiki.com · repo mandiant/GoReSym · page 7 Type System Recovery · fetched 2026-11-16 -->

# Type System Recovery

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [IDAPython/goresym_rename.py](IDAPython/goresym_rename.py)
- [objfile/internals.go](objfile/internals.go)
- [objfile/objfile.go](objfile/objfile.go)

</details>



## Purpose and Scope

This page provides an overview of how GoReSym extracts and reconstructs Go type information from compiled binaries. Type recovery enables reverse engineers to understand complex data structures, function signatures, and interface definitions that would otherwise be opaque in stripped binaries.

For details on the recursive descent algorithm and cycle detection, see [Recursive Type Parsing](#7.1). For information on generating Go-style and C-style type definitions, see [Type Reconstruction](#7.2). For interface-specific recovery mechanisms, see [Interface Recovery](#7.3). For historical context on how Go's type representation has changed, see [Type Representation Changes](#8.4).

## Overview

Go binaries contain rich type metadata embedded in the `moduledata` structure and associated memory regions. This metadata allows the Go runtime to perform reflection, type assertions, and garbage collection. GoReSym exploits this same metadata to reconstruct the original type system, even when binaries are stripped of symbol tables.

The type system recovery operates in three stages:

1. **Discovery**: Locate type metadata via `ModuleData.Types`, `ModuleData.Typelinks`, and `ModuleData.Itablinks`
2. **Parsing**: Read and decode `rtype` structures recursively, handling version-specific layouts
3. **Reconstruction**: Generate human-readable Go definitions and C-style definitions for IDA Pro

Sources: [objfile/objfile.go:1-1471]()

## Entry Points for Type Discovery

GoReSym provides three mechanisms for discovering types in a binary:

```mermaid
graph TB
    subgraph "Entry Points"
        Manual["Manual Type Parse<br/>-m &lt;address&gt; flag<br/>f.ParseType()"]
        Typelinks["Automatic Type Enumeration<br/>f.ParseTypeLinks()"]
        Itablinks["Interface Enumeration<br/>f.ParseITabLinks()"]
    end
    
    subgraph "ModuleData Structure"
        MD["ModuleData<br/>(from moduledata_scan)"]
        Types["Types: uint64<br/>Base address of type region"]
        Typelinks_Slice["Typelinks: GoSlice64<br/>Array of int32 offsets"]
        Itablinks_Slice["Itablinks: GoSlice64<br/>Array of itab pointers"]
        LegacyTypes["LegacyTypes: GoSlice64<br/>(Go 1.5-1.6 only)"]
    end
    
    subgraph "Type Memory Layout"
        TypesRegion["Types Memory Region<br/>(ro data segment)"]
        TypelinksArray["[]int32 offsets<br/>relative to Types base"]
        ItabArray["[]*itab structures<br/>interface tables"]
    end
    
    Manual --> Types
    Typelinks --> Types
    Typelinks --> Typelinks_Slice
    Itablinks --> Itablinks_Slice
    
    MD --> Types
    MD --> Typelinks_Slice
    MD --> Itablinks_Slice
    MD --> LegacyTypes
    
    Types --> TypesRegion
    Typelinks_Slice --> TypelinksArray
    Itablinks_Slice --> ItabArray
    
    TypelinksArray --> TypesRegion
    ItabArray --> TypesRegion
    
    TypesRegion --> ParseType_impl["ParseType_impl()<br/>Recursive parser"]
```

**Title**: Type Discovery Entry Points and ModuleData Layout

### Manual Type Parsing

The `-m <address>` CLI flag triggers `File.ParseType()`, which directly parses a type at a specific virtual address. This is useful for inspecting individual types when the address is known from other analysis.

**Function**: `Entry.ParseType()` [objfile/objfile.go:1315-1337]()

### Automatic Type Enumeration

`File.ParseTypeLinks()` iterates through the `moduledata.Typelinks` array, which contains int32 offsets relative to `moduledata.Types`. This discovers all types referenced by the program.

For Go 1.5-1.6, a legacy path uses `moduleData.LegacyTypes`, which is a slice of direct pointers rather than offsets.

**Functions**: 
- `Entry.ParseTypeLinks()` [objfile/objfile.go:1339-1392]()
- Legacy path [objfile/objfile.go:1354-1367]()
- Modern path [objfile/objfile.go:1370-1391]()

### Interface Enumeration

`File.ParseITabLinks()` walks the `moduledata.Itablinks` array, extracting interface types and their implementing types from `itab` structures. Each `itab` contains pointers to both the interface definition and the concrete type.

**Function**: `Entry.ParseITabLinks()` [objfile/objfile.go:1394-1449]()

Sources: [objfile/objfile.go:139-149](), [objfile/objfile.go:1315-1449]()

## Rtype Layout Selection

Go's type representation has evolved significantly across versions. Before parsing, GoReSym must select the correct `rtype` structure layout:

| Go Version | Rtype Structure | Key Changes |
|------------|----------------|-------------|
| 1.5-1.6 | `Rtype15_{64,32}` | Direct pointers for `Str`, embedded `UncommonType` |
| 1.7-1.15 | `Rtype17_18_19_110_111_112_113_{64,32}` | Introduction of `nameOff`/`typeOff`, `tflag` field |
| 1.16-1.18 | `Rtype114_115_116_117_118_{64,32}` | Added `Equal` function pointer, field reordering |
| 1.20+ | `ABIType{64,32}` | Complete restructure mirroring `internal/abi.Type` |

```mermaid
graph LR
    subgraph "Layout Selection Process"
        ParseType["ParseType_impl(runtimeVersion, ...)"]
        GetLayout["getRtypeLayout(runtimeVersion)"]
        LayoutTable["RtypeLayout struct<br/>BaseSize64, BaseSize32<br/>StrType, FieldOffsets"]
    end
    
    subgraph "Version-Specific Layouts"
        Layout15["Rtype15_{64,32}<br/>Size=64/48 bytes<br/>Str: pointer"]
        Layout17["Rtype17_..._{64,32}<br/>Size=48/32 bytes<br/>Str: nameOff"]
        Layout116["Rtype114_..._{64,32}<br/>Size=48/32 bytes<br/>Equal: pointer"]
        Layout120["ABIType{64,32}<br/>Size=48/32 bytes<br/>internal/abi mirror"]
    end
    
    subgraph "Parsing Infrastructure"
        ReadMem["read_memory(typeAddress, size)"]
        ParseGeneric["parseRtypeGeneric()<br/>Unified parser"]
        RtypeIntermediate["RtypeIntermediate struct<br/>Version-agnostic fields"]
    end
    
    ParseType --> GetLayout
    GetLayout --> LayoutTable
    
    LayoutTable --> Layout15
    LayoutTable --> Layout17
    LayoutTable --> Layout116
    LayoutTable --> Layout120
    
    ParseType --> ReadMem
    ReadMem --> ParseGeneric
    ParseGeneric --> RtypeIntermediate
    
    Layout15 --> ParseGeneric
    Layout17 --> ParseGeneric
    Layout116 --> ParseGeneric
    Layout120 --> ParseGeneric
```

**Title**: Rtype Layout Selection and Generic Parsing Flow

The layout selection occurs at [objfile/objfile.go:660-663]() via `getRtypeLayout()`, which returns a `RtypeLayout` structure describing the binary layout. The generic parser `parseRtypeGeneric()` then decodes the raw bytes into a version-agnostic `RtypeIntermediate` structure.

Sources: [objfile/objfile.go:650-682](), [objfile/internals.go:1056-1422]()

## Type Parsing Process

The core parsing logic is implemented in `Entry.ParseType_impl()`, a recursive descent parser with cycle detection:

```mermaid
graph TB
    Start["ParseType_impl(typeAddress, parsedTypesIn)"]
    CheckCache{"typeAddress in<br/>parsedTypesIn?"}
    
    ReadRtype["Read rtype structure<br/>read_memory(typeAddress, size)"]
    ParseGeneric["parseRtypeGeneric()<br/>Decode to RtypeIntermediate"]
    ReadName["readRTypeName()<br/>Decode type name"]
    
    CreateType["Create Type object<br/>VA, Str, CStr, Kind, flags"]
    InsertCache["parsedTypesIn.Set(typeAddress, Type)"]
    
    KindSwitch{"Type.kindEnum?"}
    
    Primitive["Primitive types<br/>Int, Uint, Float, etc.<br/>Generate typedef"]
    Func["Func<br/>Set CStr = void*"]
    Pointer["Pointer<br/>Recurse on elem<br/>Generate ptr typedef"]
    Array["Array<br/>Recurse on elem, slice<br/>Read len field"]
    Slice["Slice<br/>Recurse on elem<br/>Generate slice struct"]
    Chan["Chan<br/>Recurse on elem<br/>Read direction"]
    Map["Map<br/>Recurse on key, elem, bucket"]
    Interface["Interface<br/>Parse methods slice<br/>Recurse on each method"]
    Struct["Struct<br/>Parse fields slice<br/>Recurse on each field"]
    
    UpdateType["Update Type.Reconstructed<br/>Update Type.CReconstructed"]
    ReturnMap["Return parsedTypesIn"]
    
    Start --> CheckCache
    CheckCache -->|Yes| ReturnMap
    CheckCache -->|No| ReadRtype
    
    ReadRtype --> ParseGeneric
    ParseGeneric --> ReadName
    ReadName --> CreateType
    CreateType --> InsertCache
    
    InsertCache --> KindSwitch
    
    KindSwitch --> Primitive
    KindSwitch --> Func
    KindSwitch --> Pointer
    KindSwitch --> Array
    KindSwitch --> Slice
    KindSwitch --> Chan
    KindSwitch --> Map
    KindSwitch --> Interface
    KindSwitch --> Struct
    
    Pointer --> UpdateType
    Array --> UpdateType
    Slice --> UpdateType
    Chan --> UpdateType
    Map --> UpdateType
    Interface --> UpdateType
    Struct --> UpdateType
    
    Primitive --> ReturnMap
    Func --> ReturnMap
    UpdateType --> ReturnMap
```

**Title**: ParseType_impl Recursive Descent Algorithm

### Cycle Detection

The parser maintains an `orderedmap.OrderedMap` called `parsedTypesIn` that tracks all parsed types by their virtual address. When a type is encountered that's already in the map, recursion terminates immediately. This handles self-referential types like:

```go
type Node struct {
    Next *Node
    Data int
}
```

**Implementation**: [objfile/objfile.go:650-656]()

### Kind-Specific Parsing

Go defines 26 type kinds (enumerated in `Kind` type at [objfile/internals.go:944-974]()). The parser switches on `Type.kindEnum` to apply kind-specific logic:

| Kind | Additional Data | Recursion Depth |
|------|----------------|-----------------|
| `Primitive` | None | 0 |
| `Func` | InCount, OutCount (not parsed) | 0 |
| `Pointer` | elem *_type | 1 |
| `Array` | elem, slice *_type, len uintptr | 2 |
| `Slice` | elem *_type | 1 |
| `Chan` | elem *_type, dir uintptr | 1 |
| `Map` | key, elem, bucket *_type | 3 |
| `Interface` | methods []imethod | N (per method) |
| `Struct` | fields []structField | N (per field) |

**Kind Switch**: [objfile/objfile.go:731-1312]()

Sources: [objfile/objfile.go:650-1313](), [objfile/internals.go:926-1030]()

## Name Decoding

Type names are encoded differently across Go versions, requiring version-specific decoding in `Entry.readRTypeName()`:

```mermaid
graph TB
    subgraph "Name Decoding Path Selection"
        ReadName["readRTypeName(runtimeVersion, typeFlags, namePtr)"]
        VersionSwitch{"Go Version?"}
    end
    
    subgraph "Go 1.5-1.6: Pointer to GoString"
        V15["Read GoString struct<br/>(ptr, len)"]
        V15Deref["Dereference ptr<br/>Read len bytes"]
        V15Return["Return string"]
    end
    
    subgraph "Go 1.7-1.16: Fixed-Length Prefix"
        V17["Read 3 bytes:<br/>flags byte<br/>length (2 bytes, big-endian)"]
        V17Name["Read name bytes<br/>(length specified)"]
        V17Strip{"tflagExtraStar?"}
        V17Return["Return name<br/>(strip leading * if flag set)"]
    end
    
    subgraph "Go 1.17+: Varint-Encoded Length"
        V117["Read flags byte<br/>readVarint() for length"]
        V117Name["Read name bytes<br/>(varint length)"]
        V117Strip{"tflagExtraStar?"}
        V117Return["Return name<br/>(strip leading * if flag set)"]
    end
    
    ReadName --> VersionSwitch
    
    VersionSwitch -->|"1.5-1.6"| V15
    V15 --> V15Deref
    V15Deref --> V15Return
    
    VersionSwitch -->|"1.7-1.16"| V17
    V17 --> V17Name
    V17Name --> V17Strip
    V17Strip --> V17Return
    
    VersionSwitch -->|"1.17+"| V117
    V117 --> V117Name
    V117Name --> V117Strip
    V117Strip --> V117Return
```

**Title**: Version-Specific Type Name Decoding Logic

### tflagExtraStar Optimization

Starting in Go 1.8, the runtime uses the `tflagExtraStar` flag to indicate that a type name has a leading `*` prefix. This optimization allows pointer types to reuse the string data of their element type, saving binary size. When this flag is set, GoReSym strips the leading `*` character.

**Implementation**: [objfile/objfile.go:527-531](), [objfile/objfile.go:558-562]()

### Name Pointer Resolution

For Go 1.5-1.6, `rtype.Str` is a direct pointer to a `GoString` structure. For Go 1.7+, `rtype.Str` is a `nameOff` (int32 offset) relative to `moduleData.Types`. The resolution logic accounts for this at [objfile/objfile.go:686-693]().

Sources: [objfile/objfile.go:446-565](), [objfile/internals.go:1052-1055](), [objfile/internals.go:1309-1335]()

## Type Reconstruction

For each parsed type, GoReSym generates two string representations stored in the `Type` structure:

### Go-Style Reconstruction (`Type.Reconstructed`)

Human-readable Go syntax that mirrors the original type definition. Examples:

- **Pointer**: `type *int`
- **Array**: `[10]byte`
- **Slice**: `struct []int{ ptr *int\nlen int\ncap int }`
- **Struct**: `type MyStruct struct {\n    Field1 string\n    Field2 int\n}`

### C-Style Reconstruction (`Type.CReconstructed`)

C/C++ syntax suitable for import into IDA Pro via `idc_parse_types()`. Examples:

- **Pointer**: `typedef int* _ptr_int;`
- **Array**: `typedef byte _array_byte[10];`
- **Struct**: `struct MyStruct {\n    string Field1;\n    int32 Field2;\n};`

The IDA script uses `CReconstructed` to populate IDA's type database, enabling proper decompilation with named types and struct field access.

**Reconstruction Logic**: [objfile/objfile.go:767-1312]()

### Keyword Sanitization

Field names that collide with C++ keywords are prefixed with `_` via `replace_cpp_keywords()` at [objfile/objfile.go:614-648](). Anonymous fields (`_`) are given unique names like `_anon<random>`.

Sources: [objfile/objfile.go:599-648](), [objfile/objfile.go:731-1312](), [IDAPython/goresym_rename.py:95-146]()

## Integration with ModuleData

The type parsing subsystem depends on a valid `ModuleData` structure obtained from the moduledata scanning phase (see [moduledata Location](#6.2)):

```mermaid
graph TB
    subgraph "ModuleData Fields Used"
        MD["ModuleData Structure"]
        Types["Types: uint64<br/>Base address for nameOff/typeOff resolution"]
        Typelinks["Typelinks: GoSlice64<br/>Automatic type enumeration"]
        Itablinks["Itablinks: GoSlice64<br/>Interface discovery"]
        LegacyTypes["LegacyTypes: GoSlice64<br/>Go 1.5-1.6 fallback"]
    end
    
    subgraph "Type Parsing Functions"
        ParseType["ParseType()<br/>Manual parsing"]
        ParseTypeLinks["ParseTypeLinks()<br/>Enumerate all types"]
        ParseITabLinks["ParseITabLinks()<br/>Enumerate interfaces"]
        ParseType_impl["ParseType_impl()<br/>Recursive core"]
    end
    
    subgraph "Resolution Operations"
        NameRes["Name Resolution<br/>Types + nameOff → name VA"]
        TypeRes["Type Resolution<br/>Types + typeOff → type VA"]
        FieldParse["Field/Method Parsing<br/>Follow embedded pointers"]
    end
    
    MD --> Types
    MD --> Typelinks
    MD --> Itablinks
    MD --> LegacyTypes
    
    ParseType --> Types
    ParseTypeLinks --> Types
    ParseTypeLinks --> Typelinks
    ParseTypeLinks --> LegacyTypes
    ParseITabLinks --> Itablinks
    
    ParseType --> ParseType_impl
    ParseTypeLinks --> ParseType_impl
    ParseITabLinks --> ParseType_impl
    
    ParseType_impl --> NameRes
    ParseType_impl --> TypeRes
    ParseType_impl --> FieldParse
    
    Types --> NameRes
    Types --> TypeRes
```

**Title**: ModuleData Integration Points for Type System Recovery

The `moduleData.Types` field is critical for resolving `nameOff` and `typeOff` values used in Go 1.7+ rtype structures. These offsets are int32 values (which may be negative) that are added to the `Types` base address to locate names and types.

**Offset Resolution**: [objfile/objfile.go:1377-1384]() (typelinks), [objfile/objfile.go:1055-1058]() (interface methods)

Sources: [objfile/objfile.go:135-137](), [objfile/objfile.go:1297-1307]()

## Output Format

Parsed types are aggregated into the `ExtractMetadata` structure's `Types` and `Interfaces` arrays:

```go
type ExtractMetadata struct {
    Types      []Type      // All discovered types
    Interfaces []Type      // Interface types from itablinks
    // ... other fields
}

type Type struct {
    VA             uint64  // Virtual address of rtype structure
    Str            string  // Go type name
    CStr           string  // C-sanitized name
    Kind           string  // Type kind ("Struct", "Pointer", etc.)
    Reconstructed  string  // Go-style definition
    CReconstructed string  // C-style definition for IDA
}
```

The `Types` array preserves insertion order via `orderedmap.OrderedMap` to ensure dependency ordering for IDA import (dependencies must be imported before types that reference them).

**Structure Definitions**: [objfile/internals.go:1280-1293](), [objfile/internals.go:1296-1307]()

Sources: [objfile/objfile.go:1280-1307](), [main.go]() (not in provided files but referenced)

---

