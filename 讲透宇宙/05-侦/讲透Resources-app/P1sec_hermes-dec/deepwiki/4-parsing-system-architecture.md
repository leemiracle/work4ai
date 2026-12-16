<!-- source: DeepWiki mcp.deepwiki.com · repo P1sec/hermes-dec · page 4 Parsing System Architecture · fetched 2026-11-16 -->

# Parsing System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/hermes_dec/parsers/hbc_bytecode_parser.py](src/hermes_dec/parsers/hbc_bytecode_parser.py)
- [src/hermes_dec/parsers/hbc_file_parser.py](src/hermes_dec/parsers/hbc_file_parser.py)

</details>



This document provides an architectural overview of the hermes-dec parsing system, which is responsible for reading and interpreting Hermes bytecode (HBC) files. The parsing system implements a multi-layered architecture that handles file structure parsing, bytecode instruction decoding, and version-specific format variations.

For details on specific parsing components, see:
- File structure parsing: [HBCReader and File Structure Parsing](#4.1)
- Instruction parsing: [Bytecode Instruction Parsing](#4.2)
- Regex bytecode: [Regular Expression Bytecode](#4.3)
- Debug information: [Debug Information Parsing](#4.4)
- Version selection: [Version-Specific Parser Selection](#4.5)

For the decompilation pipeline that consumes parsed data, see [Decompilation Pipeline](#5).

## Architecture Overview

The parsing system follows a layered architecture where each layer handles a specific aspect of the HBC file format. The system is designed to accommodate multiple bytecode versions through dynamic parser selection and version-dependent structure generation.

**Diagram: Core Parsing Components and Relationships**

```mermaid
graph TB
    subgraph "Entry Points"
        FileBuffer["BufferedReader<br/>(file_buffer)"]
    end
    
    subgraph "Core Parser Class"
        HBCReader["HBCReader<br/>src/hermes_dec/parsers/hbc_file_parser.py"]
    end
    
    subgraph "Dynamic Structure Generators"
        GetHeaderReader["get_header_reader()"]
        GetSmallFuncHeaderReader["get_small_func_header_reader()"]
        GetStringKindEntryReader["get_string_kind_entry_reader()"]
        GetOffsetLengthPairReader["get_offset_length_pair_reader()"]
    end
    
    subgraph "Parsed Data Structures"
        Header["header: BytecodeFileHeader<br/>CTypesReader instance"]
        FunctionHeaders["function_headers: List[object]<br/>SmallFunctionHeader[]"]
        Strings["strings: List[str]<br/>string_kinds: List[StringKind]"]
        BigInts["bigint_values: List[int]"]
        RegExps["regexp_table: List[object]<br/>regexp_storage: BytesIO"]
        DebugInfo["debug_info_header: object<br/>debug_*_storage: BytesIO"]
    end
    
    subgraph "Instruction Parsing Layer"
        ParseHBCBytecode["parse_hbc_bytecode()<br/>src/hermes_dec/parsers/hbc_bytecode_parser.py"]
        ParsedInstruction["ParsedInstruction<br/>inst, arg1-arg6, original_pos"]
    end
    
    subgraph "Version Selection"
        GetParser["get_parser(bytecode_version)<br/>src/hermes_dec/parsers/hbc_bytecode_parser.py"]
        ParserModule["parser_module<br/>(hbc51, hbc58, ..., hbc99)"]
    end
    
    subgraph "Specialized Parsers"
        ParseRegex["parse_regex()<br/>src/hermes_dec/parsers/regexp_bytecode_parser.py"]
        ReadVarint["read_varint()<br/>src/hermes_dec/parsers/debug_info_parser.py"]
    end
    
    FileBuffer --> HBCReader
    HBCReader --> GetHeaderReader
    HBCReader --> GetSmallFuncHeaderReader
    HBCReader --> GetStringKindEntryReader
    HBCReader --> GetOffsetLengthPairReader
    
    GetHeaderReader --> Header
    GetSmallFuncHeaderReader --> FunctionHeaders
    GetStringKindEntryReader --> Strings
    GetOffsetLengthPairReader --> BigInts
    GetOffsetLengthPairReader --> RegExps
    
    HBCReader --> Header
    HBCReader --> FunctionHeaders
    HBCReader --> Strings
    HBCReader --> BigInts
    HBCReader --> RegExps
    HBCReader --> DebugInfo
    
    Header -.->|provides version| GetParser
    GetParser --> ParserModule
    ParserModule -.->|used by| ParseHBCBytecode
    FunctionHeaders --> ParseHBCBytecode
    HBCReader -.->|provides context| ParseHBCBytecode
    
    ParseHBCBytecode --> ParsedInstruction
    
    RegExps --> ParseRegex
    DebugInfo --> ReadVarint
```

**Sources:** [src/hermes_dec/parsers/hbc_file_parser.py:99-143](), [src/hermes_dec/parsers/hbc_bytecode_parser.py:7-34](), [src/hermes_dec/parsers/hbc_bytecode_parser.py:170-209]()

## Layered Parsing Architecture

The parsing system implements three distinct layers, each responsible for a specific level of abstraction:

### Layer 1: File Structure Parsing

The `HBCReader` class [src/hermes_dec/parsers/hbc_file_parser.py:99-143]() serves as the top-level parser that orchestrates the reading of the entire HBC file. It uses dynamically generated `ctypes.LittleEndianStructure` subclasses to parse binary data in a version-dependent manner.

**Key responsibilities:**
- Magic number validation against `HEADER_MAGIC` [src/hermes_dec/parsers/hbc_file_parser.py:69-71]()
- Version detection from the file header [src/hermes_dec/parsers/hbc_file_parser.py:154]()
- SHA-1 source hash extraction [src/hermes_dec/parsers/hbc_file_parser.py:156-158]()
- Sequential parsing of file sections including strings, functions, and debug info.

**Diagram: HBCReader Data Flow**

```mermaid
graph LR
    subgraph "File Sections in Order"
        Magic["Magic Number<br/>0x1f1903c103bc1fc6"]
        Version["Bytecode Version<br/>uint32"]
        FileHeader["BytecodeFileHeader"]
        FuncTable["Function Headers"]
        StringKinds["String Kinds<br/>(RLE encoded)"]
        IdentHashes["Identifier Hashes"]
        SmallStrings["Small String Table"]
        OverflowStrings["Overflow String Table"]
        StringStorage["String Storage Blob"]
        Arrays["Array/Object Buffers"]
        BigInts["BigInt Table<br/>(version >= 87)"]
        RegExps["RegExp Table/Storage"]
        CJSModules["CommonJS Modules"]
        FuncSources["Function Sources<br/>(version >= 84)"]
        DebugInfo["Debug Information"]
    end
    
    subgraph "HBCReader Methods"
        ReadHeader["get_header_reader()"]
        ReadFunctions["get_small_func_header_reader()"]
        ReadStringKinds["get_string_kind_entry_reader()"]
        ReadOffsetPairs["get_offset_length_pair_reader()"]
    end
    
    Magic --> ReadHeader
    Version --> ReadHeader
    FileHeader --> ReadHeader
    
    FuncTable --> ReadFunctions
    StringKinds --> ReadStringKinds
    SmallStrings --> ReadOffsetPairs
    OverflowStrings --> ReadOffsetPairs
    BigInts --> ReadOffsetPairs
    RegExps --> ReadOffsetPairs
```

**Sources:** [src/hermes_dec/parsers/hbc_file_parser.py:144-212](), [src/hermes_dec/parsers/hbc_file_parser.py:271-294]()

### Layer 2: Bytecode Instruction Parsing

The `parse_hbc_bytecode()` function [src/hermes_dec/parsers/hbc_bytecode_parser.py:212-258]() reads the bytecode stream for a specific function and generates `ParsedInstruction` objects. Each instruction contains its opcode, operands, and metadata.

**ParsedInstruction Structure:**
- `inst`: Reference to the `Instruction` class from the version-specific module [src/hermes_dec/parsers/hbc_bytecode_parser.py:48]()
- `arg1` through `arg6`: Decoded operand values [src/hermes_dec/parsers/hbc_bytecode_parser.py:49-54]()
- `original_pos`: Byte offset in the function [src/hermes_dec/parsers/hbc_bytecode_parser.py:56]()
- `next_pos`: Byte offset of the next instruction [src/hermes_dec/parsers/hbc_bytecode_parser.py:57]()
- `hbc_reader`: Reference to parent `HBCReader` for context lookups [src/hermes_dec/parsers/hbc_bytecode_parser.py:58]()

**Sources:** [src/hermes_dec/parsers/hbc_bytecode_parser.py:47-59](), [src/hermes_dec/parsers/hbc_bytecode_parser.py:212-258]()

### Layer 3: Specialized Data Parsers

Specialized parsers handle domain-specific bytecode formats:

**Regular Expression Parser** [src/hermes_dec/parsers/regexp_bytecode_parser.py:386-437]():
- Parses the separate regex bytecode format using `parse_regex`.
- Decompiles patterns into strings via `decompile_regex`.

**Debug Information Parser** [src/hermes_dec/parsers/debug_info_parser.py:6-31]():
- Decodes variable-length integers (SLEB128 format).
- Parses source location mappings and extracts scope descriptor data via `print_debug_info`.

**Sources:** [src/hermes_dec/parsers/hbc_file_parser.py:35-40](), [src/hermes_dec/parsers/regexp_bytecode_parser.py:35-38]()

## Version Management and Dynamic Parser Selection

The parsing system handles multiple bytecode format versions through a dynamic parser selection mechanism. The `get_parser()` function [src/hermes_dec/parsers/hbc_bytecode_parser.py:170-209]() maps bytecode version numbers to version-specific Python modules.

**Diagram: Version Selection Mechanism**

```mermaid
graph TB
    subgraph "Input"
        VersionNumber["bytecode_version: int<br/>(from file header)"]
    end
    
    subgraph "get_parser Function"
        ParserModuleTbl["parser_module_tbl: dict<br/>version -> module mapping"]
        FallbackLogic["Fallback Logic<br/>Select max version <= target"]
    end
    
    subgraph "Version-Specific Modules"
        HBC51["hbc51<br/>Bytecode v51"]
        HBC84["hbc84<br/>Bytecode v84"]
        HBC95["hbc95<br/>Bytecode v95"]
        HBC99["hbc99<br/>Bytecode v99"]
        Others["hbc58, hbc59, hbc61, hbc62,<br/>hbc68-70, hbc72-73,<br/>hbc76, hbc80-87,<br/>hbc89-90, hbc92, hbc97, hbc98"]
    end
    
    subgraph "Module Contents"
        OpcodeToInst["_opcode_to_instruction: dict<br/>opcode byte -> Instruction class"]
        BuiltinNames["_builtin_function_names: list<br/>Built-in function names"]
        InstructionClasses["Instruction subclasses<br/>LoadParam, Mov, Add, etc."]
    end
    
    VersionNumber --> ParserModuleTbl
    ParserModuleTbl --> FallbackLogic
    
    FallbackLogic --> HBC51
    FallbackLogic --> HBC84
    FallbackLogic --> HBC95
    FallbackLogic --> HBC99
    FallbackLogic --> Others
    
    HBC51 --> OpcodeToInst
    HBC51 --> BuiltinNames
    HBC51 --> InstructionClasses
```

**Sources:** [src/hermes_dec/parsers/hbc_bytecode_parser.py:170-209]()

## Dynamic Structure Generation

The parsing system uses dynamically generated `ctypes.LittleEndianStructure` classes to handle version-dependent binary formats. This approach allows a single codebase to handle multiple format variations without code duplication.

**Example: Version-Dependent Header Structure**

The `get_header_reader()` method [src/hermes_dec/parsers/hbc_file_parser.py:144-212]() generates different header structures based on the bytecode version:

| Version Condition | Added/Changed Fields |
|------------------|--------------|
| `>= 87` | `bigIntCount`, `bigIntStorageSize` |
| `>= 97` | `literalValueBufferSize`, `objShapeTableCount` |
| `>= 98` | `numStringSwitchImms` |
| `< 78` | `cjsModuleOffset` (renamed to `segmentID` later) |

**Sources:** [src/hermes_dec/parsers/hbc_file_parser.py:184-215]()

## Operand Resolution and Context Lookups

The `ParsedInstruction` class provides a `__repr__()` method [src/hermes_dec/parsers/hbc_bytecode_parser.py:60-167]() that resolves operand values into human-readable comments by referencing the parent `HBCReader`:

**Resolution Types:**

| Operand Meaning | Resolution Method | Example Output |
|----------------|------------------|----------------|
| `string_id` | `hbc_reader.strings[operand_value]` | `# String: 'myFunction' (Identifier)` |
| `bigint_id` | `hbc_reader.bigint_values[operand_value]` | `# BigInt: 12345` |
| `function_id` | `hbc_reader.function_headers[operand_value]` | `# Function: [#5 myFunc of 120 bytes]` |
| `Addr8`/`Addr32` | `original_pos + operand_value` | `# Address: 000002a4` |

**Special Instructions:**

- `NewArrayWithBuffer`: Unpacks serialized literal array using `unpack_slp_array` [src/hermes_dec/parsers/hbc_bytecode_parser.py:109-119]().
- `NewObjectWithBuffer`: Unpacks keys and values, handling the structural changes introduced in version 97 [src/hermes_dec/parsers/hbc_bytecode_parser.py:120-148]().
- `CallBuiltin`: Resolves built-in function names from the version-specific module [src/hermes_dec/parsers/hbc_bytecode_parser.py:149-161]().

**Sources:** [src/hermes_dec/parsers/hbc_bytecode_parser.py:75-108](), [src/hermes_dec/parsers/hbc_bytecode_parser.py:120-148]()

---

