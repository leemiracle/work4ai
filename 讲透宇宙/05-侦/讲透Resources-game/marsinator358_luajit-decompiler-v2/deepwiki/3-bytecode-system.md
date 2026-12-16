<!-- source: DeepWiki mcp.deepwiki.com · repo marsinator358/luajit-decompiler-v2 · page 3 Bytecode System · fetched 2026-11-16 -->

# Bytecode System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bytecode/bytecode.cpp](bytecode/bytecode.cpp)
- [bytecode/bytecode.h](bytecode/bytecode.h)
- [bytecode/constants.h](bytecode/constants.h)

</details>



## Purpose and Scope

The Bytecode System is the foundational component of the LuaJIT Decompiler v2, responsible for reading and parsing LuaJIT bytecode files. This system extracts the bytecode structure, instructions, constants, and metadata needed for decompilation. The parsed data serves as input for the [Abstract Syntax Tree](#4) system, which transforms it into a higher-level representation.

For details about specific components, see [Bytecode Prototypes](#3.1) and [Bytecode Instructions](#3.2).

## LuaJIT Bytecode Structure

LuaJIT bytecode follows a specific format that must be parsed systematically for successful decompilation.

### File Format Overview

```mermaid
graph TD
    BFile["Bytecode File"] --> Header["Header Section"]
    Header --> Prototypes["Prototypes Section"]
    Prototypes --> MainProto["Main Prototype"]
    MainProto --> ChildProto1["Child Prototype 1"]
    MainProto --> ChildProto2["Child Prototype 2"]
    MainProto --> ChildProtoN["Child Prototype N"]
```

Sources: [bytecode/bytecode.cpp:25-40](), [bytecode/bytecode.cpp:42-59]()

### Header Format

The bytecode header contains vital validation and configuration information:

| Field | Type | Description | Code Reference |
|-------|------|-------------|----------------|
| Magic Bytes | 3 bytes | `\x1B`, `L`, `J` | [bytecode/constants.h:1]() |
| Version | 1 byte | 1 or 2 | [bytecode/constants.h:2-3]() |
| Flags | 1 byte | Bit flags for properties | [bytecode/constants.h:4-7]() |
| Chunk name | string | Name of the chunk (if not stripped) | [bytecode/bytecode.h:25]() |

Sources: [bytecode/constants.h:1-7](), [bytecode/bytecode.h:22-26]()

The header flags include:

| Flag | Value | Description |
|------|-------|-------------|
| BC_F_BE | 0x01 | Big endian byte order |
| BC_F_STRIP | 0x02 | Debug information is stripped |
| BC_F_FFI | 0x04 | Contains FFI information |
| BC_F_FR2 | 0x08 | Uses FR2 (only for version 2) |

Sources: [bytecode/constants.h:4-7]()

## Bytecode Parsing Process

The bytecode parsing process follows a systematic approach:

```mermaid
flowchart TD
    Start["Bytecode::operator()"] --> OpenFile["open_file()"]
    OpenFile --> ReadHeader["read_header()"]
    ReadHeader --> CalcSize["Calculate prototypesTotalSize"]
    CalcSize --> ReadProto["read_prototypes()"]
    ReadProto --> CloseFile["close_file()"]
    CloseFile --> CleanBuffer["Clear fileBuffer"]
    CleanBuffer --> End["Parsing Complete"]
    
    subgraph "read_prototypes()"
        RP1["Initialize unlinkedPrototypes"] --> RP2["Loop while buffer_next_block()"]
        RP2 --> RP3["Create new Prototype"]
        RP3 --> RP4["Process prototype"]
        RP4 --> RP5["Update progress bar"]
        RP5 --> RP2
        RP2 -- "When done" --> RP6["Set main prototype"]
        RP6 --> RP7["Validate main prototype"]
    end
```

Sources: [bytecode/bytecode.cpp:13-23](), [bytecode/bytecode.cpp:42-59]()

The parsing process is orchestrated by the `Bytecode::operator()` method, which:

1. Displays a progress bar
2. Opens the bytecode file
3. Reads and validates the header
4. Calculates the total size of prototypes
5. Reads all function prototypes from the file
6. Closes the file and cleans up resources
7. Updates the progress bar

During prototype reading, each prototype is read as a block of data, parsed, and linked to its parent prototype if applicable.

## Key Components

### Bytecode Class

The `Bytecode` class is the central component of the Bytecode System:

```mermaid
classDiagram
    class Bytecode {
        +string filePath
        +struct header
        +Prototype* main
        +uint64_t prototypesTotalSize
        +vector~Prototype*~ prototypes
        +Bytecode(string filePath)
        +~Bytecode()
        +operator()()
        -read_header()
        -read_prototypes()
        -open_file()
        -close_file()
        -read_file(uint32_t byteCount)
        -read_uleb128()
        -buffer_next_block()
    }
```

Sources: [bytecode/bytecode.h:1-49](), [bytecode/bytecode.cpp:3-112]()

### Constant Types

The system handles various constant types found in LuaJIT bytecode:

```mermaid
classDiagram
    class Constant {
        +BC_KGC type
        +Prototype* prototype
        +vector~TableConstant~ array
        +vector~TableNode~ table
        +uint64_t cdata
        +string string
    }
    
    class NumberConstant {
        +BC_KNUM type
        +union integerOrNumber
    }
    
    class TableConstant {
        +BC_KTAB type
        +union integerOrNumber
        +string string
    }
    
    class TableNode {
        +TableConstant key
        +TableConstant value
    }
    
    Constant o-- TableNode
    TableNode o-- TableConstant
```

Sources: [bytecode/constants.h:14-69]()

Constants can be of the following types:

| Constant Type | Enum | Description |
|---------------|------|-------------|
| Primitive | BC_KTAB_NIL, BC_KTAB_FALSE, BC_KTAB_TRUE | Basic Lua values |
| Integer | BC_KTAB_INT | Integer value |
| Number | BC_KTAB_NUM | Floating-point value |
| String | BC_KTAB_STR | String value |
| Child Prototype | BC_KGC_CHILD | Nested function |
| Table | BC_KGC_TAB | Lua table |
| C data | BC_KGC_I64, BC_KGC_U64, BC_KGC_COMPLEX | C data types |

Sources: [bytecode/constants.h:14-46]()

### Variable Information

If debug information is available (not stripped), the bytecode contains details about local variables:

```mermaid
classDiagram
    class VariableInfo {
        +BC_VAR type
        +string name
        +bool isParameter
        +uint32_t scopeBegin
        +uint32_t scopeEnd
    }
```

Sources: [bytecode/constants.h:71-88]()

Variable types include:

| Variable Type | Description |
|---------------|-------------|
| BC_VAR_STR | Standard local variable |
| BC_VAR_FOR_IDX | For loop index |
| BC_VAR_FOR_STOP | For loop limit |
| BC_VAR_FOR_STEP | For loop step |
| BC_VAR_FOR_GEN | Generic for loop generator |
| BC_VAR_FOR_STATE | Generic for loop state |
| BC_VAR_FOR_CTL | Generic for loop control |

Sources: [bytecode/constants.h:71-80]()

## File Reading Utilities

The Bytecode System includes several utility methods for reading data from bytecode files:

```mermaid
flowchart TD
    OpenFile["open_file()"] --> Validate["Validate file handle"]
    Validate --> GetSize["Get file size"]
    GetSize --> ValidateSize["Validate minimum size"]
    
    ReadFile["read_file(byteCount)"] --> CheckSpace["Check bytesUnread"]
    CheckSpace --> AllocBuffer["Resize fileBuffer"]
    AllocBuffer --> ActualRead["ReadFile API call"]
    ActualRead --> UpdateUnread["Update bytesUnread"]
    
    ReadULEB["read_uleb128()"] --> ReadOneByte["Read one byte"]
    ReadOneByte --> CheckMSB["Check if MSB set"]
    CheckMSB -- "MSB set" --> ContinueReading["Continue reading bytes"]
    CheckMSB -- "MSB not set" --> ReturnValue["Return value"]
    ContinueReading --> ReturnValue
    
    BufferBlock["buffer_next_block()"] --> ReadSize["Read block size"]
    ReadSize -- "Size > 0" --> ReadBlock["Read block"]
    ReadSize -- "Size = 0" --> ValidateEnd["Validate end of file"]
    ReadBlock --> ReturnTrue["Return true"]
    ValidateEnd --> ReturnFalse["Return false"]
```

Sources: [bytecode/bytecode.cpp:61-112]()

These utilities handle:
- Opening and validating the bytecode file
- Reading specified byte counts from the file
- Parsing ULEB128 (Unsigned Little Endian Base 128) encoded values
- Buffering blocks of data for processing

## Integration with Decompilation Pipeline

The Bytecode System sits at the beginning of the decompilation pipeline and provides the foundation for subsequent stages:

```mermaid
flowchart LR
    BytecodeFile["LuaJIT Bytecode File"] --> BytecodeSystem["Bytecode System"]
    
    subgraph "Bytecode System"
        direction TB
        Parser["Bytecode::operator()"] --> ReadHeader["read_header()"]
        ReadHeader --> ReadProto["read_prototypes()"]
        ReadProto --> Validate["Validate structures"]
    end
    
    BytecodeSystem --> PrototypeData["Prototype Data"]
    PrototypeData --> Instructions["Instructions"]
    PrototypeData --> Constants["Constants"]
    PrototypeData --> DebugInfo["Debug Info"]
    
    Instructions --> ASTSystem["AST System"]
    Constants --> ASTSystem
    DebugInfo --> ASTSystem
```

Sources: [bytecode/bytecode.cpp:13-23](), [bytecode/bytecode.cpp:42-59]()

This diagram shows how the Bytecode System extracts structured data from the raw bytecode file and prepares it for the AST Construction stage, which is the next step in the decompilation pipeline.

## Error Handling

The Bytecode System employs assertion-based error handling to ensure valid bytecode processing:

| Assertion Check | Purpose | Code Reference |
|-----------------|---------|----------------|
| Magic bytes validation | Verify file is LuaJIT bytecode | [bytecode/bytecode.cpp:27-30]() |
| Version validation | Ensure supported version (1 or 2) | [bytecode/bytecode.cpp:32]() |
| Flags validation | Check for valid flag combinations | [bytecode/bytecode.cpp:34]() |
| Big endian check | Currently not supported | [bytecode/bytecode.cpp:35]() |
| Prototype size | Ensure prototype meets minimum size | [bytecode/bytecode.cpp:46]() |
| Main prototype link | Ensure main prototype is properly linked | [bytecode/bytecode.cpp:52]() |
| Main prototype validation | Verify main prototype has expected properties | [bytecode/bytecode.cpp:54-57]() |
| File size validation | Ensure minimum file size | [bytecode/bytecode.cpp:66]() |
| Read boundary check | Prevent reading beyond file end | [bytecode/bytecode.cpp:77]() |
| Read success | Verify file read operation succeeded | [bytecode/bytecode.cpp:80]() |
| File end check | Verify all data was read | [bytecode/bytecode.cpp:106]() |

Sources: [bytecode/bytecode.cpp:27-106]()

These assertions provide early detection of invalid bytecode files or unsupported formats, preventing decompilation of files that cannot be properly processed.

---

