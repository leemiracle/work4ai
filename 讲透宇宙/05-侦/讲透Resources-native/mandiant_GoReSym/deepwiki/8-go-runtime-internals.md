<!-- source: DeepWiki mcp.deepwiki.com · repo mandiant/GoReSym · page 8 Go Runtime Internals · fetched 2026-11-16 -->

# Go Runtime Internals

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [debug/gosym/pclntab.go](debug/gosym/pclntab.go)
- [objfile/internals.go](objfile/internals.go)

</details>



This page provides reference documentation for Go runtime structures that GoReSym parses from compiled Go binaries. It serves as a guide to understanding the binary representation of Go's internal metadata structures and how they have evolved across different Go versions.

For information about how GoReSym discovers these structures in binaries, see [Runtime Structure Discovery](#6). For details on how types are parsed and reconstructed, see [Type System Recovery](#7).

## Purpose and Scope

Go binaries contain runtime metadata that enables reflection, stack traces, and garbage collection. This metadata includes:
- **pclntab**: Program counter-to-line number table mapping code addresses to source locations
- **ModuleData**: Structure describing the binary's memory layout and containing pointers to all metadata
- **Type Descriptors**: Runtime type information (Rtype) for all types used in the program

GoReSym extracts this metadata by parsing the binary representations of these structures. This page documents the structure layouts as they exist in memory, which vary significantly across Go versions 1.2 through 1.24.

## Go Runtime Metadata Overview

The Go runtime embeds several critical metadata structures in every compiled binary:

```mermaid
graph TB
    subgraph "Binary Sections"
        Text[".text section<br/>(executable code)"]
        Data[".data / .rodata sections<br/>(initialized data)"]
        Gopclntab[".gopclntab / __gopclntab<br/>(PC-line table)"]
    end
    
    subgraph "Runtime Metadata Structures"
        Pclntab["pclntab<br/>LineTable struct<br/>Maps PC to source lines"]
        ModData["moduledata<br/>ModuleData struct<br/>Root metadata structure"]
        Types["Type Descriptors<br/>Rtype variants<br/>Reflection metadata"]
        Functab["functab<br/>Function table<br/>Function boundaries"]
        Filetab["filetab<br/>File table<br/>Source file paths"]
    end
    
    ModData -->|"pclntable (GoSlice)"| Pclntab
    ModData -->|"typelinks (GoSlice)"| Types
    ModData -->|"text/etext (pvoid)"| Text
    ModData -->|"types/etypes (pvoid)"| Types
    
    Pclntab -->|"functab ([]byte)"| Functab
    Pclntab -->|"filetab ([]byte)"| Filetab
    Pclntab -->|"funcnametab ([]byte)"| FuncNames["Function Names"]
    
    Gopclntab -.->|"contains"| Pclntab
    Data -.->|"contains"| ModData
    Data -.->|"contains"| Types
    
    Functab -->|"PC range"| Text
```

**Sources:** [objfile/internals.go:1-1423](), [debug/gosym/pclntab.go:53-96]()

### Metadata Discovery Flow

GoReSym locates these structures through a multi-step process:

1. **Find pclntab**: Located by section name, magic byte scanning, or signature scanning
2. **Parse pclntab header**: Determines Go version from magic number and extracts metadata offsets
3. **Locate ModuleData**: Found via signature scanning or by searching for pclntab pointer
4. **Extract types**: Parse type descriptors from ModuleData.Typelinks and ModuleData.Itablinks

## Core Runtime Structures

### Basic Go Types

GoReSym defines several fundamental types that mirror Go's internal representations:

| GoReSym Type | Description | 64-bit | 32-bit |
|--------------|-------------|---------|---------|
| `GoSlice64/32` | Slice header: data pointer, length, capacity | 24 bytes | 12 bytes |
| `GoString64/32` | String header: data pointer, length | 16 bytes | 8 bytes |
| `GoBitVector64/32` | Bit vector for GC metadata | 12 bytes | 8 bytes |
| `pvoid64/32` | Pointer-sized integer | 8 bytes | 4 bytes |
| `size_t64/32` | Size-type integer | 8 bytes | 4 bytes |

**Sources:** [objfile/internals.go:9-76]()

### Version-Dependent Structures

The layout of runtime structures changes across Go versions. GoReSym handles this by defining separate struct types for each major version:

```mermaid
graph LR
    subgraph "Go Version Detection"
        Magic["Magic Number<br/>in pclntab header"]
    end
    
    Magic -->|"0xFFFFFFFB"| V12["Go 1.2-1.15"]
    Magic -->|"0xFFFFFFFA"| V116["Go 1.16-1.17"]
    Magic -->|"0xFFFFFFF0"| V118["Go 1.18-1.19"]
    Magic -->|"0xFFFFFFF1"| V120["Go 1.20-1.24"]
    
    subgraph "Structure Variants"
        V12 --> MD12["ModuleData12<br/>Rtype17<br/>FuncTab12"]
        V116 --> MD116["ModuleData116<br/>Rtype114_118<br/>FuncTab116"]
        V118 --> MD118["ModuleData118<br/>Rtype114_118<br/>FuncTab118"]
        V120 --> MD120["ModuleData120/121<br/>ABIType<br/>FuncTab118"]
    end
```

**Sources:** [debug/gosym/pclntab.go:196-201](), [debug/gosym/pclntab.go:242-263]()

## Structure Layout Versions

### ModuleData Evolution

The `ModuleData` structure is the root metadata structure in Go binaries. It contains pointers to all other metadata and has evolved significantly:

| Go Version | Struct Name | Key Changes | Size (64-bit) |
|------------|-------------|-------------|---------------|
| 1.5-1.6 | `ModuleData12_r15_r16_64` | Legacy typelinks as slice | ~280 bytes |
| 1.7 | `ModuleData12_r17_64` | Added Types/Etypes pointers, Itablinks | ~304 bytes |
| 1.8-1.15 | `ModuleData12_64` | Added Textsectmap for multiple text sections | ~360 bytes |
| 1.16-1.17 | `ModuleData116_64` | Added PcHeader, Funcnametab, Cutab, Pctab slices | ~368 bytes |
| 1.18-1.19 | `ModuleData118_64` | Added Rodata, Gofunc pointers | ~376 bytes |
| 1.20 | `ModuleData120_64` | Added Covctrs, Ecovctrs for coverage | ~384 bytes |
| 1.21-1.24 | `ModuleData121_64` | Added InitTasks slice | ~392 bytes |

**Sources:** [objfile/internals.go:134-886]()

### Rtype (Type Descriptor) Evolution

Type descriptors have undergone several layout changes to improve memory efficiency:

| Go Version | Struct Name | Key Changes | Size (64-bit) |
|------------|-------------|-------------|---------------|
| 1.5-1.6 | `Rtype15_64` | Pointer-based, UncommonType embedded | 80 bytes |
| 1.6 | `Rtype16_64` | Removed Zero field | 72 bytes |
| 1.7-1.13 | `Rtype17_18_19_110_111_112_113_64` | nameOff/typeOff instead of pointers, tflag introduced | 48 bytes |
| 1.14-1.18 | `Rtype114_115_116_117_118_64` | Equal function pointer, field reordering | 48 bytes |
| 1.20+ | `ABIType64` | Mirrors internal/abi.Type, rtype is now a pointer | 48 bytes |

**Sources:** [objfile/internals.go:1056-1422]()

### pclntab Format Evolution

The PC-line table format has evolved to support more efficient encoding:

```mermaid
graph TB
    subgraph "pclntab Header"
        Magic["Magic Number<br/>4 bytes"]
        Reserved["Reserved<br/>2 bytes (0x00)"]
        Quantum["PC Quantum<br/>1 byte (1/2/4)"]
        PtrSize["Pointer Size<br/>1 byte (4/8)"]
    end
    
    Magic --> Ver{Version?}
    
    Ver -->|"1.2-1.15"| Layout12["8-byte header<br/>+ nfunctab (uintptr)<br/>+ functab array<br/>+ inline filetab"]
    
    Ver -->|"1.16-1.17"| Layout116["8-byte header<br/>+ 6 offset fields<br/>+ separate tables:<br/>funcnametab, cutab,<br/>filetab, pctab, funcdata"]
    
    Ver -->|"1.18-1.19"| Layout118["8-byte header<br/>+ 7 offset fields<br/>+ textStart field<br/>+ 32-bit functab entries"]
    
    Ver -->|"1.20+"| Layout120["Same as 1.18<br/>but with updated<br/>ModuleData"]
    
    Layout12 --> Features12["- Functab: uintptr sized<br/>- Inline file table<br/>- Function names in data"]
    Layout116 --> Features116["- Separate cutab (CU table)<br/>- External file table<br/>- Quantum unchanged"]
    Layout118 --> Features118["- 32-bit functab entries<br/>- textStart for offset base<br/>- More efficient packing"]
    Layout120 --> Features120["- Same pclntab format<br/>- Compatible with 1.18"]
```

**Sources:** [debug/gosym/pclntab.go:196-347]()

## Version Detection Logic

GoReSym determines the Go version by examining the pclntab magic number and applying version overrides when needed:

```mermaid
graph TB
    Start["Parse pclntab header"]
    
    Start --> CheckMagic{Read first 4 bytes}
    
    CheckMagic -->|"0xFFFFFFFB"| SetV12["possibleVersion = ver12"]
    CheckMagic -->|"0xFFFFFFFA"| SetV116["possibleVersion = ver116"]
    CheckMagic -->|"0xFFFFFFF0"| SetV118["possibleVersion = ver118"]
    CheckMagic -->|"0xFFFFFFF1"| SetV120["possibleVersion = ver120"]
    CheckMagic -->|"Other"| Error["Return ver11 (error)"]
    
    SetV12 --> Override{versionOverride<br/>string set?}
    SetV116 --> Override
    SetV118 --> Override
    SetV120 --> Override
    
    Override -->|"No"| UseDetected["Use possibleVersion"]
    Override -->|"Yes"| ParseOverride["Parse override string"]
    
    ParseOverride --> Match121{Contains<br/>1.21-1.24?}
    Match121 -->|"Yes"| Final120["version = ver120"]
    Match121 -->|"No"| Match120{Contains<br/>1.20?}
    Match120 -->|"Yes"| Final120
    Match120 -->|"No"| Match119{Contains<br/>1.18-1.19?}
    Match119 -->|"Yes"| Final118["version = ver118"]
    Match119 -->|"No"| Match116{Contains<br/>1.16-1.17?}
    Match116 -->|"Yes"| Final116["version = ver116"]
    Match116 -->|"No"| Final12["version = ver12"]
    
    UseDetected --> SelectLayout["Select structure layouts"]
    Final120 --> SelectLayout
    Final118 --> SelectLayout
    Final116 --> SelectLayout
    Final12 --> SelectLayout
```

**Sources:** [debug/gosym/pclntab.go:213-296]()

## Structure Selection Matrix

GoReSym maintains a matrix of structure definitions for different combinations of Go version and architecture:

| Structure Type | Go 1.5-1.6 | Go 1.7-1.15 | Go 1.16-1.17 | Go 1.18-1.19 | Go 1.20+ |
|----------------|------------|-------------|--------------|--------------|----------|
| **ModuleData (64-bit)** | `ModuleData12_r15_r16_64` | `ModuleData12_64` | `ModuleData116_64` | `ModuleData118_64` | `ModuleData120_64` / `ModuleData121_64` |
| **ModuleData (32-bit)** | `ModuleData12_r15_r16_32` | `ModuleData12_32` | `ModuleData116_32` | `ModuleData118_32` | `ModuleData120_32` / `ModuleData121_32` |
| **Rtype (64-bit)** | `Rtype15_64` / `Rtype16_64` | `Rtype17_18_19_110_111_112_113_64` | `Rtype114_115_116_117_118_64` | `Rtype114_115_116_117_118_64` | `ABIType64` |
| **Rtype (32-bit)** | `Rtype15_32` / `Rtype16_32` | `Rtype17_18_19_110_111_112_113_32` | `Rtype114_115_116_117_118_32` | `Rtype114_115_116_117_118_32` | `ABIType32` |
| **FuncTab (64-bit)** | `FuncTab12_116_64` | `FuncTab12_116_64` | `FuncTab12_116_64` | `FuncTab118` | `FuncTab118` |
| **FuncTab (32-bit)** | `FuncTab12_116_32` | `FuncTab12_116_32` | `FuncTab12_116_32` | `FuncTab118` | `FuncTab118` |

**Sources:** [objfile/internals.go:79-1422]()

## Common Fields Across Versions

Despite layout changes, certain fields remain consistent across versions:

### ModuleData Common Fields

All `ModuleData` variants contain:
- **Pclntable** (`GoSlice`): Points to the pclntab data
- **Text/Etext** (`pvoid`): Start and end addresses of .text section
- **Types/Etypes** (`pvoid`): Start and end addresses of type information (Go 1.7+)
- **Typelinks** (`GoSlice`): Array of offsets into Types section
- **Itablinks** (`GoSlice`): Array of interface table pointers (Go 1.7+)

### Rtype Common Fields

All `Rtype` variants contain:
- **Size** (`size_t`): Size of the type in bytes
- **Ptrdata** (`size_t`): Number of bytes that can contain pointers (for GC)
- **Hash** (`uint32`): Type hash for map lookups
- **Kind** (`Kind` enum): Type category (struct, pointer, slice, etc.)
- **Align** (`uint8`): Alignment requirement
- **FieldAlign** (`uint8`): Field alignment in structs

**Sources:** [objfile/internals.go:1280-1307]()

## Type Kind Enumeration

The `Kind` enumeration identifies type categories and has remained stable across all Go versions:

```mermaid
graph TB
    subgraph "Type Kinds (objfile.Kind)"
        K0["Invalid (0)"]
        K1["Bool (1)"]
        K2_7["Integers (2-7)<br/>Int, Int8, Int16, Int32, Int64"]
        K8_12["Unsigned (8-12)<br/>Uint, Uint8, Uint16, Uint32, Uint64"]
        K13["Uintptr (13)"]
        K14_15["Floats (14-15)<br/>Float32, Float64"]
        K16_17["Complex (16-17)<br/>Complex64, Complex128"]
        K18["Array (18)"]
        K19["Chan (19)"]
        K20["Func (20)"]
        K21["Interface (21)"]
        K22["Map (22)"]
        K23["Pointer (23)"]
        K24["Slice (24)"]
        K25["String (25)"]
        K26["Struct (26)"]
        K27["UnsafePointer (27)"]
    end
    
    subgraph "Kind-Specific Data"
        K18 --> ArrayType["ArrayType:<br/>elem, slice, len"]
        K19 --> ChanType["ChanType:<br/>elem, dir"]
        K20 --> FuncType["FuncType:<br/>inCount, outCount"]
        K21 --> InterfaceType["InterfaceType:<br/>methods slice"]
        K22 --> MapType["MapType:<br/>key, elem, bucket"]
        K23 --> PtrType["PtrType:<br/>elem"]
        K24 --> SliceType["SliceType:<br/>elem"]
        K26 --> StructType["StructType:<br/>fields slice"]
    end
```

**Sources:** [objfile/internals.go:944-1030]()

## TFlag Bit Flags

The `tflag` field (introduced in Go 1.7) contains bit flags providing additional type information:

| Flag | Value | Meaning |
|------|-------|---------|
| `tflagUncommon` | 0x01 | Type has UncommonType data following the base Rtype |
| `tflagExtraStar` | 0x02 | Type name has extra '*' prefix (optimization for pointer types) |
| `tflagNamed` | 0x04 | Type has a name (not anonymous) |
| `tflagRegularMemory` | 0x08 | Type is regular memory (can use simple equality/hash) |

**Sources:** [objfile/internals.go:1309-1335]()

## Memory Layout Examples

### GoSlice64 in Memory

```
Offset  Field      Type      Value (example)
------  -----      ----      ---------------
0x00    Data       uint64    0x00000000004B2C00  (pointer to first element)
0x08    Len        uint64    0x000000000000002A  (42 elements)
0x10    Capacity   uint64    0x0000000000000040  (64 capacity)

Total size: 24 bytes
```

### ModuleData12_64 in Memory (partial)

```
Offset  Field          Type          Description
------  -----          ----          -----------
0x00    Pclntable      GoSlice64     Pointer to pclntab + len + cap (24 bytes)
0x18    Ftab           GoSlice64     Function table slice (24 bytes)
0x30    Filetab        GoSlice64     File table slice (24 bytes)
0x48    Findfunctab    uint64        Pointer to findfunc helper
0x50    Minpc          uint64        Minimum PC value
0x58    Maxpc          uint64        Maximum PC value
0x60    Text           uint64        Start of .text section
0x68    Etext          uint64        End of .text section
...     ...            ...           (continues for ~360 bytes total)
```

**Sources:** [objfile/internals.go:324-373]()

### Rtype17_18_19_110_111_112_113_64 in Memory

```
Offset  Field        Type      Size    Description
------  -----        ----      ----    -----------
0x00    Size         uint64    8       Type size in bytes
0x08    Ptrdata      uint64    8       Bytes containing pointers
0x10    Hash         uint32    4       Type hash
0x14    Tflag        uint8     1       Type flags
0x15    Align        uint8     1       Alignment
0x16    FieldAlign   uint8     1       Field alignment
0x17    Kind         uint8     1       Type kind (masked with 0x1F)
0x18    Alg          uint64    8       Algorithm table pointer (unused in parsing)
0x20    Gcdata       uint64    8       GC data pointer (unused in parsing)
0x28    Str          int32     4       nameOff: offset to name string
0x2C    PtrToThis    int32     4       typeOff: offset to pointer-to-this type

Total size: 48 bytes
```

**Sources:** [objfile/internals.go:1170-1195]()

## Parsing Methodology

GoReSym uses Go's `encoding/binary` package to parse these structures from raw binary data:

```mermaid
graph LR
    RawBytes["Raw Binary Data<br/>([]byte)"]
    Buffer["bytes.Buffer<br/>(reader wrapper)"]
    BinaryRead["binary.Read<br/>(deserializer)"]
    Struct["Populated Struct<br/>(Go object)"]
    
    RawBytes --> Buffer
    Buffer --> BinaryRead
    ByteOrder["ByteOrder<br/>(LittleEndian/BigEndian)"] --> BinaryRead
    StructType["Struct Type<br/>(e.g. ModuleData12_64)"] --> BinaryRead
    BinaryRead --> Struct
    
    Struct --> Access["Field Access<br/>(e.g. md.Typelinks.Data)"]
```

Each structure type has a `parse()` method that handles endianness:

```go
func (moduledata *ModuleData12_64) parse(rawData []byte, littleEndian bool) error {
    srcBytes := bytes.NewBuffer(rawData)
    var byteOrder binary.ByteOrder
    if littleEndian {
        byteOrder = binary.LittleEndian
    } else {
        byteOrder = binary.BigEndian
    }
    return binary.Read(srcBytes, byteOrder, moduledata)
}
```

**Sources:** [objfile/internals.go:362-373]()

## Cross-References

For detailed information on specific aspects:
- **Structure field definitions**: See [Runtime Structure Definitions](#8.1)
- **pclntab format details**: See [pclntab Format Evolution](#8.2)
- **ModuleData changes by version**: See [ModuleData Evolution](#8.3)
- **Type representation details**: See [Type Representation Changes](#8.4)
- **Discovery algorithms**: See [Runtime Structure Discovery](#6)
- **Type parsing logic**: See [Type System Recovery](#7)

---

