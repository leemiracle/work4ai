<!-- source: DeepWiki mcp.deepwiki.com · repo mandiant/flare-ida · page 6 Pattern Generation and Signatures · fetched 2026-11-16 -->

# Pattern Generation and Signatures

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [python/flare/idb2pat.py](python/flare/idb2pat.py)

</details>



## Purpose and Scope

The Pattern Generation and Signatures system provides functionality for extracting function signatures from IDA Pro databases and generating pattern files compatible with IDA's FLIRT (Fast Library Identification and Recognition Technology) signature system. This system enables analysts to create custom signature databases from analyzed binaries, which can then be used to automatically identify known library functions in other samples.

The system is implemented in the `idb2pat.py` module and focuses specifically on converting function patterns from IDA databases into `.pat` files that can be compiled into FLIRT signature files.

## System Overview

The pattern generation system operates as a pipeline that extracts function information from the current IDA database, processes it according to configurable criteria, and outputs structured pattern data. The system supports multiple function selection modes and provides flexible configuration options for different analysis scenarios.

```mermaid
graph TB
    IDB[("IDA Database")] --> CONFIG["Config System"]
    CONFIG --> SELECTOR["Function Selector"]
    SELECTOR --> ANALYZER["Signature Analyzer"]
    ANALYZER --> GENERATOR["Pattern Generator"]
    GENERATOR --> PATFILE[("Pattern File (.pat)")]
    
    CONFIG --> MODES["ConfigMode Options"]
    MODES --> NONAUT["NON_AUTO_FUNCTIONS"]
    MODES --> LIBFUNC["LIBRARY_FUNCTIONS"] 
    MODES --> PUBFUNC["PUBLIC_FUNCTIONS"]
    MODES --> ENTRY["ENTRY_POINT_FUNCTIONS"]
    MODES --> ALLFUNC["ALL_FUNCTIONS"]
    MODES --> USERSEL["USER_SELECT_FUNCTION"]
    
    ANALYZER --> CRC16["CRC16 Calculation"]
    ANALYZER --> VARDETECT["Variable Byte Detection"]
    ANALYZER --> REFTRACK["Reference Tracking"]
```

Sources: [python/flare/idb2pat.py:1-411]()

## Configuration System

The configuration system uses a `Config` class that manages parameters for pattern generation through both programmatic settings and JSON configuration files. The system automatically loads configuration from `.conf` files matching the IDA database name.

### Configuration Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `min_func_length` | int | 6 | Minimum function length in bytes |
| `pointer_size` | int | 4/8 | Pointer size (auto-detected from IDA) |
| `mode` | ConfigMode | ALL_FUNCTIONS | Function selection mode |
| `pat_append` | bool | False | Append to existing pattern file |
| `logfile` | str | "" | Log file path |
| `loglevel` | str | "DEBUG" | Logging level |
| `logenabled` | bool | False | Enable file logging |

```mermaid
graph LR
    CONFFILE[("JSON Config File")] --> CONFIG["Config Class"]
    CONFIG --> MINLEN["min_func_length"]
    CONFIG --> PTRSIZE["pointer_size"] 
    CONFIG --> MODE["mode"]
    CONFIG --> APPEND["pat_append"]
    CONFIG --> LOGGING["Logging Config"]
    
    IDA[("IDA Environment")] --> PTRSIZE
    CONFIG --> FUNCSEL["Function Selection"]
    CONFIG --> PATGEN["Pattern Generation"]
```

Sources: [python/flare/idb2pat.py:32-64](), [python/flare/idb2pat.py:363-383]()

## Function Selection Modes

The system provides six different modes for selecting which functions to include in pattern generation, implemented through the `ConfigMode` enum:

### Selection Mode Details

| Mode | Description | Selection Criteria |
|------|-------------|-------------------|
| `NON_AUTO_FUNCTIONS` | User-defined functions | Functions with names that are not library functions |
| `LIBRARY_FUNCTIONS` | Library functions | Functions marked with `FUNC_LIB` flag |
| `PUBLIC_FUNCTIONS` | Public symbols | Functions with public visibility |
| `ENTRY_POINT_FUNCTIONS` | Entry points | Functions at program entry points |
| `ALL_FUNCTIONS` | All functions | Every function in the database |
| `USER_SELECT_FUNCTION` | Interactive selection | Single function chosen by user |

```mermaid
graph TB
    MODESEL["ConfigMode Selection"] --> NONAUT["NON_AUTO_FUNCTIONS"]
    MODESEL --> LIBFUNC["LIBRARY_FUNCTIONS"]
    MODESEL --> PUBFUNC["PUBLIC_FUNCTIONS"] 
    MODESEL --> ENTRY["ENTRY_POINT_FUNCTIONS"]
    MODESEL --> ALLFUNC["ALL_FUNCTIONS"]
    MODESEL --> USERSEL["USER_SELECT_FUNCTION"]
    
    NONAUT --> HASNAME["has_name() && !(FUNC_LIB)"]
    LIBFUNC --> ISLIBFUNC["has_name() && FUNC_LIB"]
    PUBFUNC --> ISPUBLIC["is_public_name()"]
    ENTRY --> ENTRYPTS["get_entry_ordinal()"]
    ALLFUNC --> ALLFUNCS["get_functions()"]
    USERSEL --> CHOOSER["choose_func()"]
    
    HASNAME --> SIGGEN["make_func_sig()"]
    ISLIBFUNC --> SIGGEN
    ISPUBLIC --> SIGGEN
    ENTRYPTS --> SIGGEN
    ALLFUNCS --> SIGGEN
    CHOOSER --> SIGGEN
```

Sources: [python/flare/idb2pat.py:10-18](), [python/flare/idb2pat.py:264-347]()

## Signature Generation Process

The core signature generation is handled by the `make_func_sig()` function, which analyzes function bytes and creates pattern signatures with variable byte detection and reference tracking.

### Signature Structure

Each function signature consists of several components:

1. **Fixed Pattern Bytes**: First 32 bytes with variable bytes marked as ".."
2. **CRC16 Checksum**: For bytes beyond the first 32 (up to 255 additional bytes)
3. **Function Length**: Total function size in bytes
4. **Public Names**: Named locations within the function
5. **References**: External references with their offsets
6. **Tail Data**: Additional bytes for functions longer than 287 bytes

```mermaid
graph TD
    FUNC["Function Analysis"] --> VARBYTES["Variable Byte Detection"]
    FUNC --> PUBLICS["Public Name Collection"]
    FUNC --> REFS["Reference Tracking"]
    
    VARBYTES --> MEMREF["Memory References (o_mem)"]
    VARBYTES --> CODEREF["Code References (o_far/o_near)"]
    VARBYTES --> CSREG["CS Segment References"]
    
    PUBLICS --> PATTERN["Pattern Generation"]
    REFS --> PATTERN
    VARBYTES --> PATTERN
    
    PATTERN --> FIRST32["First 32 Bytes"]
    PATTERN --> CRC16CALC["CRC16 Calculation"]
    PATTERN --> FUNCLEN["Function Length"]
    PATTERN --> TAIL["Tail Bytes"]
    
    FIRST32 --> SIGNATURE["Final Signature"]
    CRC16CALC --> SIGNATURE
    FUNCLEN --> SIGNATURE
    TAIL --> SIGNATURE
```

Sources: [python/flare/idb2pat.py:137-262]()

## Variable Byte Detection

The system identifies bytes that may vary between different instances of the same function, marking them as variable in the pattern. This is crucial for creating robust signatures that can match functions even when addresses or references change.

### Variable Byte Criteria

Variable bytes are identified when operands meet these conditions:

- Memory operands referencing the CS segment (`operand.specval >> 16 == ida_segregs.R_cs`)
- Code references (far/near calls) to addresses outside the current function
- Any operand that references relocatable addresses

```mermaid
graph LR
    OPERAND["Instruction Operand"] --> MEMTYPE["Memory Type?"]
    OPERAND --> CODEREF["Code Reference?"]
    
    MEMTYPE --> CSREG["CS Segment Reference?"]
    CODEREF --> EXTERNAL["External Function?"]
    
    CSREG --> VARIABLE["Mark as Variable"]
    EXTERNAL --> VARIABLE
    
    VARIABLE --> DOTDOT["Replace with '..'"]
    VARIABLE --> REFTRACK["Track Reference"]
```

Sources: [python/flare/idb2pat.py:164-185]()

## CRC16 Checksum Calculation

For functions longer than 32 bytes, the system calculates a CRC16 checksum of the additional bytes (up to 255 bytes) to provide additional matching confidence while maintaining pattern size efficiency.

### CRC16 Implementation

The CRC16 calculation uses a standard lookup table approach with the polynomial and initial values compatible with IDA's FLIRT system:

- Initial CRC value: `0xFFFF`
- Final CRC is bit-swapped: `(crc << 8) | ((crc >> 8) & 0xFF)`
- Lookup table: 256-entry CRC16 table for fast computation

Sources: [python/flare/idb2pat.py:66-102](), [python/flare/idb2pat.py:199-217]()

## Pattern File Output

The system generates `.pat` files in the standard FLIRT pattern format. Each signature is written as a single line with specific formatting for different components.

### Pattern File Format

```
[32-byte-pattern] [alen] [crc16] [function-length] [:offset name] [^offset name] [tail-bytes]
```

Where:
- `32-byte-pattern`: Hex bytes with ".." for variable bytes
- `alen`: Length of additional bytes used for CRC
- `crc16`: CRC16 checksum (4 hex digits)
- `function-length`: Total function size (8 hex digits)
- `:offset name`: Public names within function
- `^offset name`: External references
- `tail-bytes`: Additional bytes for long functions

The file is terminated with a "---" line separator.

Sources: [python/flare/idb2pat.py:188-261](), [python/flare/idb2pat.py:394-408]()

## Usage Workflow

The typical workflow for using the pattern generation system involves:

1. **Configuration Setup**: Create optional `.conf` file with desired parameters
2. **Execution**: Run `main()` function in IDA Pro environment
3. **File Selection**: Choose output `.pat` file location
4. **Pattern Generation**: System processes functions according to configuration
5. **Output**: Patterns written to specified file

```mermaid
graph TD
    START["Start idb2pat"] --> LOADCONF["Load Configuration"]
    LOADCONF --> GETFILE["Get Pattern File Path"]
    GETFILE --> SELECTFUNC["Select Functions by Mode"]
    SELECTFUNC --> GENSIGS["Generate Signatures"]
    GENSIGS --> WRITEPAT["Write Pattern File"]
    WRITEPAT --> END["Complete"]
    
    GENSIGS --> TOOSHORT["FuncTooShortException"]
    GENSIGS --> ERROR["Other Exceptions"]
    TOOSHORT --> SKIP["Skip Function"]
    ERROR --> LOG["Log Error"]
    SKIP --> GENSIGS
    LOG --> GENSIGS
```

Sources: [python/flare/idb2pat.py:386-410]()

---

