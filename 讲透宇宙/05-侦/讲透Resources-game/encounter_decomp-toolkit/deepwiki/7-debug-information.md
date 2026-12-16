<!-- source: DeepWiki mcp.deepwiki.com · repo encounter/decomp-toolkit · page 7 Debug Information · fetched 2026-11-16 -->

# Debug Information

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/cmd/dwarf.rs](src/cmd/dwarf.rs)
- [src/util/dwarf.rs](src/util/dwarf.rs)
- [src/util/reader.rs](src/util/reader.rs)

</details>



This document details the Debug Information processing capabilities in decomp-toolkit, which handles DWARF 1.1 debug information present in GameCube/Wii compiled objects. The system focuses on parsing, analyzing, and displaying debug information to support the decompilation process.

## Overview of Debug Information Support

The Debug Information system in decomp-toolkit provides tools for extracting and interpreting DWARF 1.1 debugging data, which contains valuable information about variable types, function parameters, structures, and source code mappings. This information is critical for understanding the original source code structure during decompilation.

```mermaid
flowchart TD
    subgraph "Debug Information System"
        DWARF["DWARF Information"] --> Parser["DWARF Parser"]
        Parser --> DataModel["Debug Data Model"]
        DataModel --> Analysis["Type Analysis"]
        DataModel --> Output["Debug Output"]
    end

    subgraph "Command Line Interface"
        DWARFCommands["DWARF Commands"] --> Dump["dwarf dump"]
    end

    DWARFCommands --> Parser
    Output --> Dump
```

Sources: [src/cmd/dwarf.rs:1-67](), [src/util/dwarf.rs:1-60]()

## DWARF Data Model

The DWARF data model represents debugging information through a series of tags, attributes, and hierarchical relationships. The toolkit implements a comprehensive model of DWARF 1.1 specific to the format used in GameCube/Wii development.

### Tags and Attributes

Tags represent program entities like variables, types, and functions, while attributes provide information about these entities.

```mermaid
classDiagram
    class Tag {
        +key: u32
        +kind: TagKind
        +is_erased: bool
        +is_erased_root: bool
        +attributes: Vec<Attribute>
    }
    class Attribute {
        +kind: AttributeKind
        +value: AttributeValue
    }
    class AttributeValue {
        +Address(u32)
        +Reference(u32)
        +Data2(u16)
        +Data4(u32)
        +Data8(u64)
        +Block(Vec<u8>)
        +String(String)
    }
    class TagKind {
        +ArrayType
        +ClassType
        +CompileUnit
        +EnumerationType
        +Subroutine
        +Many more...
    }
    class AttributeKind {
        +Name
        +Location
        +HighPc
        +LowPc
        +Many more...
    }
    
    Tag "1" --> "*" Attribute
    Attribute --> "1" AttributeKind
    Attribute --> "1" AttributeValue
    Tag --> "1" TagKind
```

Sources: [src/util/dwarf.rs:18-336](), [src/util/dwarf.rs:338-372]()

### Type System

The debug information includes a rich type system that can represent fundamental types, pointers, arrays, structures, unions, enumerations, and function types.

```mermaid
classDiagram
    class Type {
        +kind: TypeKind
        +modifiers: Vec<Modifier>
        +size(): u32
    }
    class TypeKind {
        +Fundamental(FundType)
        +UserDefined(u32)
    }
    class FundType {
        +Char
        +Integer
        +Float
        +Many more...
    }
    class Modifier {
        +PointerTo
        +ReferenceTo
        +Const
        +Volatile
    }
    class UserDefinedType {
        +Array(ArrayType)
        +Structure(StructureType)
        +Enumeration(EnumerationType)
        +Union(UnionType)
        +Subroutine(SubroutineType)
        +PtrToMember(PtrToMemberType)
    }
    
    Type --> "1" TypeKind
    Type --> "*" Modifier
    TypeKind --> "0..1" FundType
    TypeKind --> "0..1" UserDefinedType
```

Sources: [src/util/dwarf.rs:58-88](), [src/util/dwarf.rs:164-178](), [src/util/dwarf.rs:820-988]()

## Debug Information Processing

The debug information processing pipeline extracts DWARF data from object files, parses it, and constructs a hierarchical representation that can be analyzed and displayed.

### Processing Pipeline

```mermaid
flowchart TD
    InputFile["Input File (.o/.a)"] --> ReadSection["Read .debug Section"]
    ReadSection --> ApplyRelocations["Apply Relocations"]
    ApplyRelocations --> ParseDWARF["Parse DWARF Data"]
    ParseDWARF --> BuildTags["Build Tag Hierarchy"]
    BuildTags --> ProcessTypes["Process Types"]
    ProcessTypes --> GenerateOutput["Generate Output"]
    
    subgraph "Key Functions"
        read_debug_section["read_debug_section()"]
        read_tags["read_tags()"]
        process_compile_unit["process_compile_unit()"]
        process_cu_tag["process_cu_tag()"]
        tag_type_string["tag_type_string()"]
    end
    
    ReadSection --> read_debug_section
    ParseDWARF --> read_tags
    BuildTags --> process_compile_unit
    ProcessTypes --> process_cu_tag
    GenerateOutput --> tag_type_string
```

Sources: [src/cmd/dwarf.rs:139-321](), [src/util/dwarf.rs:481-502](), [src/util/dwarf.rs:534-623]()

### Tag Hierarchy

DWARF debug information is organized in a hierarchical structure, with compile units containing types, variables, and functions.

```mermaid
flowchart TD
    CompileUnit["CompileUnit Tag"] --> Types["Type Tags"]
    CompileUnit --> Variables["Variable Tags"]
    CompileUnit --> Functions["Function Tags"]
    
    Types --> Structures["Structure/Class Types"]
    Types --> Enums["Enumeration Types"]
    Types --> Arrays["Array Types"]
    Types --> Typedefs["Typedef Tags"]
    
    Functions --> Parameters["Parameter Tags"]
    Functions --> LocalVars["Local Variable Tags"]
    Functions --> Blocks["Lexical Block Tags"]
```

Sources: [src/cmd/dwarf.rs:196-306](), [src/util/dwarf.rs:440-477]()

## Type Representation and Analysis

The system includes robust capabilities for representing and analyzing complex types from DWARF data.

### Type String Generation

One of the key features is converting DWARF type information into human-readable C/C++-like type strings.

```mermaid
flowchart TD
    Type["Type"] --> ApplyModifiers["Apply Modifiers"]
    Type --> TypeKindAnalysis["Analyze Type Kind"]
    
    TypeKindAnalysis --> Fundamental["Fundamental Type"]
    TypeKindAnalysis --> UserDefined["User-Defined Type"]
    
    UserDefined --> Array["Array Type"]
    UserDefined --> Structure["Structure Type"]
    UserDefined --> Enumeration["Enumeration Type"]
    UserDefined --> Union["Union Type"]
    UserDefined --> Subroutine["Subroutine Type"]
    
    Fundamental --> FundString["Generate Fundamental Type String"]
    Array --> ArrayString["Generate Array Type String"]
    Structure --> StructString["Generate Structure Type String"]
    Enumeration --> EnumString["Generate Enumeration Type String"]
    Union --> UnionString["Generate Union Type String"]
    Subroutine --> SubroutineString["Generate Subroutine Type String"]
    
    FundString --> Result["Result Type String"]
    ArrayString --> Result
    StructString --> Result
    EnumString --> Result
    UnionString --> Result
    SubroutineString --> Result
    
    ApplyModifiers --> Result
```

Sources: [src/util/dwarf.rs:992-1087](), [src/util/dwarf.rs:1112-1241]()

### Structure and Union Analysis

The system includes specialized analysis for complex types like structures and unions, including detection of anonymous unions and nested structures.

| Feature | Description |
|---------|-------------|
| Anonymous Union Detection | Identifies anonymous unions within structures by analyzing member offsets |
| Bit Field Support | Handles structure members with bit field specifications |
| Visibility Analysis | Tracks and applies C++ visibility (public, protected, private) |
| Member Grouping | Groups related members for better output organization |

Sources: [src/util/dwarf.rs:1519-1591](), [src/util/dwarf.rs:1627-1748]()

## Command Line Interface

The Debug Information system is accessible through the command-line interface, primarily via the `dwarf dump` command.

### The `dwarf dump` Command

```
decomp-toolkit dwarf dump [options] <input-file>
```

Options:
- `-o <output>` - Output file or directory
- `--no-color` - Disable color output
- `--include-erased` - Attempt to reconstruct erased tags

This command dumps the DWARF debug information from an object file or archive into a human-readable format, applying syntax highlighting for better readability (when color is enabled).

Sources: [src/cmd/dwarf.rs:30-62](), [src/cmd/dwarf.rs:70-137]()

### Output Format Example

The output includes information about compile units, types, variables, and functions in a structured format:

```
/*
    Compile unit: example.c
    Producer: MetroWerks CodeWarrior C/C++ v3.0
    Compile directory: C:\Project
    Language: C
    Code range: 0x80003100 -> 0x80003200
*/

struct Example {
    // total size: 0x10
    int field1; // offset 0x0, size 0x4
    float field2; // offset 0x4, size 0x4
    union { // inferred
        int unionField1; // offset 0x8, size 0x4
        float unionField2; // offset 0x8, size 0x4
    };
    char* name; // offset 0xC, size 0x4
};
```

Sources: [src/cmd/dwarf.rs:196-305]()

## Integration with Decompilation Process

Debug information provides valuable insights that enhance the decompilation process.

### Benefits for Decompilation

1. **Type Recovery** - Accurate type information assists in reconstructing variable, parameter, and return types
2. **Structure Layout** - Precise structure definitions with field offsets and sizes
3. **Function Signatures** - Complete function prototypes with parameter names and types
4. **Source Mapping** - Links between compiled code and original source files

### Limitations and Challenges

1. **Erased Information** - Debug information may be partially removed during linking
2. **DWARF Version** - Limited to DWARF 1.1 format used in GameCube/Wii development
3. **Optimization Effects** - Compiler optimizations can affect the accuracy of debug information

Sources: [src/cmd/dwarf.rs:58-62](), [src/util/dwarf.rs:357-361]()

## Technical Implementation Details

### Endianness Handling

The system carefully handles endianness differences, as GameCube/Wii uses big-endian byte order while modern systems often use little-endian.

```mermaid
flowchart TD
    Reader["Binary Reader"] --> EndianDetect["Endianness Detection"]
    EndianDetect --> BigEndian["Big Endian (GameCube/Wii)"]
    EndianDetect --> LittleEndian["Little Endian"]
    
    BigEndian --> FromBEBytes["from_be_bytes()"]
    LittleEndian --> FromLEBytes["from_le_bytes()"]
    
    FromBEBytes --> ParsedValue["Parsed Value"]
    FromLEBytes --> ParsedValue
```

Sources: [src/util/reader.rs:1-21](), [src/util/reader.rs:68-98]()

### Relocation Processing

Debug information often contains relocations that must be applied to correctly resolve addresses and references.

```mermaid
flowchart TD
    DebugSection["Debug Section"] --> ExtractRelocations["Extract Relocations"]
    ExtractRelocations --> RelocLoop["Process Each Relocation"]
    RelocLoop --> GetSymbol["Get Target Symbol"]
    GetSymbol --> CalculateAddress["Calculate Target Address"]
    CalculateAddress --> ApplyRelocation["Apply to Debug Data"]
```

Sources: [src/cmd/dwarf.rs:151-165]()

## Conclusion

The Debug Information system in decomp-toolkit provides a robust framework for extracting, analyzing, and utilizing DWARF debug data to support the decompilation process. By providing accurate type information and structural details, it significantly enhances the quality and accuracy of the resulting decompiled code.

---

