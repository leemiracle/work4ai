<!-- source: DeepWiki mcp.deepwiki.com · repo suleram/View8 · page 3 Parser System · fetched 2026-11-16 -->

# Parser System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Bin/VersionDetector.exe](Bin/VersionDetector.exe)
- [Parser/parse_v8cache.py](Parser/parse_v8cache.py)
- [Parser/sfi_file_parser.py](Parser/sfi_file_parser.py)
- [Parser/shared_function_info.py](Parser/shared_function_info.py)

</details>



The Parser System is the first major component in the View8 decompilation pipeline, responsible for processing V8 cache files into structured data that can be used by downstream systems. It handles version detection, disassembly, and parsing of V8 bytecode into a structured representation that serves as the foundation for the Translation System ([4](#4)) and Simplification System ([5](#5)).

## System Overview

The Parser System processes a V8 cache file through three key stages:

1. **Version Detection**: Identifies the V8 bytecode version to determine the appropriate disassembler
2. **Disassembly**: Invokes the correct version-specific disassembler binary on the cache file 
3. **Parsing**: Converts the disassembled output into structured `SharedFunctionInfo` objects

```mermaid
flowchart TD
    subgraph "Parser System"
        direction LR
        Input["V8 Cache File"] --> VersionDetector["VersionDetector.exe"]
        VersionDetector -- "Version Number" --> DisassemblerBinary["Version-specific Disassembler"]
        Input --> DisassemblerBinary
        DisassemblerBinary -- "Disassembled Text" --> SFIParser["sfi_file_parser.py"]
        SFIParser -- "SharedFunctionInfo Objects" --> Output["Parsed Functions"]
    end
    
    Output --> TranslationSystem["Translation System"]
    TranslationSystem --> SimplificationSystem["Simplification System"]
```

Sources: `Parser/parse_v8cache.py`, `Parser/sfi_file_parser.py`, `Bin/VersionDetector.exe`

## Parser System Components

The Parser System consists of three primary components, each handling a specific stage of the parsing process:

| Component | File | Responsibility |
|-----------|------|----------------|
| Version Detector | `Bin/VersionDetector.exe` | Identifies the V8 bytecode version of a given cache file |
| V8 Cache Parser | `Parser/parse_v8cache.py` | Orchestrates the parsing process, calling the appropriate disassembler and parsing the output |
| SFI File Parser | `Parser/sfi_file_parser.py` | Parses the disassembled output into `SharedFunctionInfo` objects |

These components work together to transform raw V8 bytecode into structured data that can be processed by the subsequent stages of the View8 system.

Sources: `Parser/parse_v8cache.py`, `Parser/sfi_file_parser.py`, `Parser/shared_function_info.py`

## Parsing Process Flow

The following diagram illustrates the sequential flow of data through the Parser System:

```mermaid
sequenceDiagram
    participant App as "view8.py"
    participant Parser as "parse_v8cache.py"
    participant VD as "VersionDetector.exe"
    participant DB as "Disassembler Binary"
    participant SFI as "sfi_file_parser.py"
    
    App->>Parser: parse_v8cache_file(file, out_name, view8_dir, binary_path)
    
    alt No binary path specified
        Parser->>VD: get_version(view8_dir, file)
        VD-->>Parser: version (e.g., "7.9.317.31")
        Parser->>Parser: binary_path = "Bin/{version}.exe"
    end
    
    Parser->>DB: run_disassembler_binary(binary_path, file, out_name)
    Note over DB: Disassembles V8 bytecode to text
    DB-->>Parser: writes disassembled file to out_name
    
    Parser->>SFI: parse_disassembled_file(out_name)
    SFI->>SFI: parse_file(out_name)
    Note over SFI: Parses disassembled text into structured objects
    SFI-->>Parser: all_functions dictionary
    
    Parser-->>App: all_functions
```

Sources: `Parser/parse_v8cache.py:46-63`

## Version Detection

The version detection process is critical for ensuring that the correct disassembler binary is used for a given V8 cache file. The `VersionDetector.exe` binary is responsible for analyzing the cache file and determining its V8 version.

### Version Detection Flow

```mermaid
flowchart TD
    Start["get_version(view8_dir, file_name)"] --> CheckBinary["Check if VersionDetector.exe exists"]
    CheckBinary --> |Yes| RunBinary["Run VersionDetector.exe with -f flag"]
    CheckBinary --> |No| Error["Raise FileNotFoundError"]
    RunBinary --> ParseOutput["Return version string (e.g., '7.9.317.31')"]
    RunBinary --> |Error| ExecError["Raise RuntimeError"]
```

The version string is then used to construct the path to the appropriate version-specific disassembler binary (e.g., `Bin/7.9.317.31.exe`).

Sources: `Parser/parse_v8cache.py:7-21`, `Bin/VersionDetector.exe`

## Disassembly Process

The disassembly process involves invoking a version-specific binary to convert the raw V8 bytecode into a human-readable disassembled text format. This process is managed by the `run_disassembler_binary` function in `parse_v8cache.py`.

```mermaid
flowchart TD
    Start["run_disassembler_binary(binary_path, file_name, out_file_name)"] --> CheckBinary["Check if binary exists"]
    CheckBinary --> |Yes| OpenOutput["Open output file"]
    CheckBinary --> |No| Error["Raise FileNotFoundError"]
    OpenOutput --> RunBinary["Run binary with file_name as argument"]
    RunBinary --> |Success| Done["Return"]
    RunBinary --> |Error| ExecError["Raise RuntimeError"]
```

Sources: `Parser/parse_v8cache.py:24-43`

## SharedFunctionInfo Model

The core data structure of the Parser System is the `SharedFunctionInfo` class, which represents a function in the V8 bytecode. This class encapsulates all the necessary information about a function, including its bytecode, constant pool, and exception table.

```mermaid
classDiagram
    class SharedFunctionInfo {
        +string name
        +string declarer
        +int argument_count
        +int register_count
        +List~CodeLine~ code
        +List const_pool
        +Dict exception_table
        +is_fully_parsed()
        +create_function_header()
        +translate_bytecode()
        +simplify_bytecode()
        +replace_const_pool()
        +decompile()
        +export()
    }
    
    class CodeLine {
        +string v8_opcode
        +string line_num
        +string v8_instruction
        +string translated
        +string decompiled
        +boolean visible
    }
    
    SharedFunctionInfo "1" *-- "*" CodeLine
```

The `SharedFunctionInfo` class is the bridge between the Parser System and the downstream Translation and Simplification systems. After parsing, each function in the V8 cache file is represented as a `SharedFunctionInfo` object in the `all_functions` dictionary.

Sources: `Parser/shared_function_info.py:5-72`

## Parsing Disassembled Code

The `sfi_file_parser.py` module contains the logic for parsing the disassembled text output into `SharedFunctionInfo` objects. This process involves several key functions that handle different aspects of the parsing:

```mermaid
flowchart TD
    Start["parse_file(file)"] --> ReadFile["Read disassembled file"]
    ReadFile --> FindStart["Find 'Start SharedFunctionInfo'"]
    FindStart --> ParseSFI["parse_shared_function_info(lines, 'start')"]
    
    subgraph "Parse SharedFunctionInfo"
        ParseSFI --> ParseParams["Parse parameter count"]
        ParseSFI --> ParseRegs["Parse register count"]
        ParseSFI --> ParseConst["parse_const_pool(line, lines, func_name)"]
        ParseSFI --> ParseExceptions["parse_handler_table(line, lines)"]
        ParseSFI --> ParseCode["parse_bytecode(line, lines)"]
    end
    
    ParseSFI --> StoreFunction["Store in all_functions dictionary"]
    StoreFunction --> Return["Return all_functions"]
```

The parser handles a variety of data structures found in the disassembled output:

1. **Bytecode**: Each bytecode instruction is parsed into a `CodeLine` object
2. **Constant Pool**: Various constants used by the function, including strings, numbers, arrays, and objects
3. **Exception Table**: Information about exception handlers in the function
4. **Function Metadata**: Information such as parameter count, register count, and function name

Sources: `Parser/sfi_file_parser.py:9-186`

## Integration with Translation System

The Parser System's output (the `SharedFunctionInfo` objects) serves as the input for the Translation System. The `SharedFunctionInfo` class provides a `translate_bytecode` method that calls into the Translation System:

```python
def translate_bytecode(self):
    translate_bytecode(self.name, self.code, self.exception_table)
```

This method invokes the `translate_bytecode` function from the `Translate.translate` module, passing the function name, code, and exception table as arguments.

Sources: `Parser/shared_function_info.py:37-38`

## Parsing Complex Data Structures

The Parser System can handle various complex data structures that appear in the V8 bytecode disassembly:

| Data Structure | Parser Function | Description |
|----------------|----------------|-------------|
| Arrays | `parse_array` | Parses array literals from the disassembly |
| Objects | `parse_object` | Parses object literals from the disassembly |
| Strings | `parse_const_line` | Parses string constants from the disassembly |
| SharedFunctionInfo | `parse_shared_function_info` | Parses nested function definitions |
| Exception Tables | `parse_handler_table` | Parses exception handler information |
| Bytecode | `parse_bytecode` | Parses bytecode instructions |

This allows the Parser System to create a complete representation of the V8 bytecode, including all its complex data structures.

Sources: `Parser/sfi_file_parser.py:27-146`

## Parser Output Example

The final output of the Parser System is a dictionary of `SharedFunctionInfo` objects, indexed by function name. Here's an example of the structure:

```
{
    "func_start_0x1234": SharedFunctionInfo(
        name="func_start_0x1234",
        argument_count=1,
        register_count=3,
        code=[CodeLine(...), CodeLine(...), ...],
        const_pool=["null", "\"hello\"", "42", ...],
        exception_table={0: [10, 20]}
    ),
    "func_inner_0x5678": SharedFunctionInfo(...)
}
```

This dictionary is returned to the main application and serves as the foundation for the subsequent Translation and Simplification stages.

Sources: `Parser/sfi_file_parser.py:172-186`, `Parser/shared_function_info.py:5-72`

---

