<!-- source: DeepWiki mcp.deepwiki.com · repo rizinorg/rizin · page 7 Utility Functions · fetched 2026-11-16 -->

# Utility Functions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [librz/bin/dbginfo.c](librz/bin/dbginfo.c)
- [librz/core/ccrypto.c](librz/core/ccrypto.c)
- [librz/core/chash.c](librz/core/chash.c)
- [librz/core/cmd/cmd_plugins.c](librz/core/cmd/cmd_plugins.c)
- [librz/core/cmd_descs/cmd_plugins.yaml](librz/core/cmd_descs/cmd_plugins.yaml)
- [librz/debug/dsession.c](librz/debug/dsession.c)
- [librz/include/rz_util/rz_json.h](librz/include/rz_util/rz_json.h)
- [librz/include/rz_util/rz_pj.h](librz/include/rz_util/rz_pj.h)
- [librz/include/rz_util/rz_print.h](librz/include/rz_util/rz_print.h)
- [librz/include/rz_util/rz_str.h](librz/include/rz_util/rz_str.h)
- [librz/include/rz_util/rz_table.h](librz/include/rz_util/rz_table.h)
- [librz/include/rz_vector.h](librz/include/rz_vector.h)
- [librz/main/rz-ax.c](librz/main/rz-ax.c)
- [librz/util/json_parser.c](librz/util/json_parser.c)
- [librz/util/pj.c](librz/util/pj.c)
- [librz/util/print.c](librz/util/print.c)
- [librz/util/str.c](librz/util/str.c)
- [librz/util/table.c](librz/util/table.c)
- [librz/util/vector.c](librz/util/vector.c)
- [test/db/cmd/cmd_help](test/db/cmd/cmd_help)
- [test/db/cmd/cmd_px](test/db/cmd/cmd_px)
- [test/db/cmd/cmd_pxw](test/db/cmd/cmd_pxw)
- [test/db/cmd/feat_variables](test/db/cmd/feat_variables)
- [test/db/cmd/tables](test/db/cmd/tables)
- [test/db/formats/firmware](test/db/formats/firmware)
- [test/db/rzil/pic](test/db/rzil/pic)
- [test/db/tools/rz_ax](test/db/tools/rz_ax)
- [test/unit/test_bin_lines.c](test/unit/test_bin_lines.c)
- [test/unit/test_json.c](test/unit/test_json.c)
- [test/unit/test_str.c](test/unit/test_str.c)
- [test/unit/test_table.c](test/unit/test_table.c)
- [test/unit/test_util.c](test/unit/test_util.c)
- [test/unit/test_vector.c](test/unit/test_vector.c)

</details>



This page documents the extensive collection of utility functions provided by Rizin that serve as the foundation for many higher-level operations in the framework. These utilities handle common tasks such as string manipulation, data printing, container management, and other fundamental operations used throughout the codebase.

For information about specialized utilities like those for binary analysis, see [Binary Analysis](#3), or for debugging utilities, see [Debug Subsystem](#4).

## Overview

Rizin's utility functions are primarily located in the `librz/util/` directory and provide reusable functionality that forms the building blocks of the entire framework. These utilities are designed to be efficient, consistent, and provide a common ground for the rest of the codebase.

```mermaid
graph TD
    subgraph "Rizin Core System"
        Core["RzCore"]
        Analysis["RzAnalysis"]
        Bin["RzBin"]
        IO["RzIO"]
        Debug["RzDebug"]
    end

    subgraph "Utility Functions"
        StringUtils["String Utilities"]
        PrintUtils["Print Utilities"]
        DataContainers["Data Containers"]
        JSONUtils["JSON Utilities"]
        MiscUtils["Miscellaneous"]
    end

    Core --> StringUtils
    Core --> PrintUtils
    Core --> DataContainers
    Core --> JSONUtils
    Core --> MiscUtils
    
    Analysis --> StringUtils
    Analysis --> DataContainers
    
    Bin --> StringUtils
    Bin --> DataContainers
    Bin --> JSONUtils
    
    IO --> StringUtils
    IO --> DataContainers
    
    Debug --> StringUtils
    Debug --> PrintUtils
    Debug --> DataContainers
```

Sources: [librz/util/str.c](librz/util/str.c), [librz/util/print.c](librz/util/print.c), [librz/include/rz_vector.h](librz/include/rz_vector.h), [librz/util/table.c](librz/util/table.c)

## String Utilities

String utilities provide a comprehensive set of functions for string manipulation, comparison, conversion, and other string-related operations. These functions are extensively used throughout the codebase for handling textual data.

### Core String Functions

#### String Duplication and Allocation

```mermaid
graph TD
    subgraph "String Allocation Functions"
        rz_str_dup["rz_str_dup()"]
        rz_str_ndup["rz_str_ndup()"]
        rz_str_newlen["rz_str_newlen()"]
        rz_str_newf["rz_str_newf()"]
    end

    rz_str_dup --> "Returns duplicate of string"
    rz_str_ndup --> "Returns duplicate with limited length"
    rz_str_newlen --> "Creates new string with specific length"
    rz_str_newf --> "Creates new formatted string"
```

Sources: [librz/util/str.c:1088-1091](librz/util/str.c:1088-1091), [librz/util/str.c:1066-1078](librz/util/str.c:1066-1078), [librz/util/str.c:921-931](librz/util/str.c:921-931), [librz/util/str.c:947-966](librz/util/str.c:947-966)

* `rz_str_dup()` - Duplicates a string, with NULL handling
* `rz_str_ndup()` - Duplicates a string with a maximum length
* `rz_str_newlen()` - Creates a new string of specified length
* `rz_str_newf()` - Creates a new string using printf-style formatting

#### String Comparison

* `rz_str_cmp()` - Compares strings with NULL pointer handling
* `rz_str_casecmp()` - Case-insensitive string comparison
* `rz_str_ncasecmp()` - Case-insensitive string comparison with length limit
* `rz_str_ccmp()` - Compare strings up to a specific character

Sources: [librz/util/str.c:1034-1048](librz/util/str.c:1034-1048), [librz/util/str.c:125-131](librz/util/str.c:125-131), [librz/util/str.c:133-139](librz/util/str.c:133-139), [librz/util/str.c:991-999](librz/util/str.c:991-999)

#### String Modification

* `rz_str_append()` - Appends a string to another, handling memory allocation
* `rz_str_appendf()` - Appends a formatted string
* `rz_str_prepend()` - Prepends a string to another
* `rz_str_replace()` - Replaces occurrences of a substring
* `rz_str_replace_char()` - Replaces all occurrences of a character
* `rz_str_trim()` - Removes whitespace from beginning and end of a string

Sources: [librz/util/str.c:1135-1152](librz/util/str.c:1135-1152), [librz/util/str.c:1164-1185](librz/util/str.c:1164-1185), [librz/util/str.c:1093-1107](librz/util/str.c:1093-1107), [librz/util/str.c:1203-1251](librz/util/str.c:1203-1251), [librz/util/str.c:173-175](librz/util/str.c:173-175), [librz/util/str.c:162-164](librz/util/str.c:162-164)

### String Parsing and Tokenizing

```mermaid
graph TD
    subgraph "String Parsing"
        rz_str_split["rz_str_split()"]
        rz_str_word_set0["rz_str_word_set0()"]
        rz_str_word_get0["rz_str_word_get0()"]
        rz_str_split_list["rz_str_split_list()"]
    end

    rz_str_split --> "Splits string by delimiter"
    rz_str_word_set0 --> "Tokenizes string in place"
    rz_str_word_get0 --> "Gets nth token from string"
    rz_str_split_list --> "Returns tokens as list"
```

Sources: [librz/util/str.c:410-421](librz/util/str.c:410-421), [librz/util/str.c:427-473](librz/util/str.c:427-473), [librz/util/str.c:602-612](librz/util/str.c:602-612), [librz/include/rz_util/rz_str.h:104-108](librz/include/rz_util/rz_str.h:104-108)

* `rz_str_split()` - Splits a string by a delimiter character
* `rz_str_word_set0()` - Tokenizes a string in place, replacing delimiters with null bytes
* `rz_str_word_get0()` - Gets the n-th token from a tokenized string
* `rz_str_split_list()` - Returns tokens as a list of strings

### String Encoding and Conversion

* `rz_str_case()` - Converts a string to upper or lower case
* `rz_str_escape_utf8()` - Escapes UTF-8 strings
* `rz_str_unescape()` - Unescapes escaped sequences in a string
* `rz_str_utf16_decode()` - Decodes UTF-16 strings to UTF-8
* `rz_str_rwx()` / `rz_str_rwx_i()` - Converts between string permissions and integers

Sources: [librz/util/str.c:345-356](librz/util/str.c:345-356), [librz/include/rz_util/rz_str.h:218](librz/include/rz_util/rz_str.h:218), [librz/util/str.c:1393-1472](librz/util/str.c:1393-1472), [librz/include/rz_util/rz_str.h:226](librz/include/rz_util/rz_str.h:226), [librz/util/str.c:322-333](librz/util/str.c:322-333), [librz/util/str.c:336-341](librz/util/str.c:336-341)

## Print Utilities

The print utilities provide functions for formatted output of data, such as hexadecimal dumps, binary representation, and colorized output. These functions are primarily used for displaying data to the user in a readable format.

### RzPrint Structure

The `RzPrint` structure is a comprehensive printing context that contains configuration, state, and callbacks for various printing operations.

```mermaid
classDiagram
    class RzPrint {
        +void *user
        +RzIOBind iob
        +bool pava
        +RzCoreBind coreb
        +const char *cfmt
        +char datefmt[32]
        +int datezone
        +int width
        +int limit
        +int bits
        +bool cur_enabled
        +int cur
        +int ocur
        +int cols
        +int flags
        +bool bytespace
        +bool pairs
        +bool resetbg
        +RzPrintZoom *zoom
        +PrintfCallback cb_printf
        +char io_unalloc_ch
        +void rz_print_addr(ut64 addr)
        +void rz_print_hexdump(ut64 addr, const ut8 *buf, int len, int base, int step)
        +void rz_print_hexii(ut64 addr, const ut8 *buf, int len, int step)
        +void rz_print_set_cursor(int enable, int ocursor, int cursor)
    }
```

Sources: [librz/include/rz_util/rz_print.h:107-178](librz/include/rz_util/rz_print.h:107-178)

### Hexadecimal Dumping

Rizin provides several functions for generating hexadecimal dumps of binary data:

* `rz_print_hexdump_str()` - Generates a hexadecimal dump as a string
* `rz_print_hexii()` - Generates a more readable hexadecimal dump with ASCII representation
* `rz_print_bytes()` - Prints bytes in a custom format

```mermaid
graph TD
    subgraph "Hexdump Functions"
        rz_print_hexdump_str["rz_print_hexdump_str()"]
        rz_print_hexii["rz_print_hexii()"]
        rz_print_bytes["rz_print_bytes()"]
    end

    rz_print_hexdump_str --> "Generates hex dump string"
    rz_print_hexii --> "Creates readable hex dump"
    rz_print_bytes --> "Prints bytes in custom format"
```

Sources: [librz/util/print.c:543-1087](librz/util/print.c:543-1087), [librz/util/print.c:294-341](librz/util/print.c:294-341), [librz/include/rz_util/rz_print.h:199](librz/include/rz_util/rz_print.h:199)

### Address and Offset Printing

* `rz_print_addr()` - Prints a memory address
* `rz_print_offset()` - Prints an offset with configurable format
* `rz_print_section_str()` - Prints section information for an address

Sources: [librz/util/print.c:459-467](librz/util/print.c:459-467), [librz/include/rz_util/rz_print.h:222-223](librz/include/rz_util/rz_print.h:222-223), [librz/util/print.c:481-487](librz/util/print.c:481-487)

### Cursor and Display Handling

* `rz_print_set_cursor()` - Sets cursor position for visual mode
* `rz_print_cursor_pointer()` - Checks if cursor is at a specific position
* `rz_print_set_screenbounds()` - Sets screen bounds for visual display

Sources: [librz/util/print.c:110-120](librz/util/print.c:110-120), [librz/util/print.c:141-153](librz/util/print.c:141-153), [librz/util/print.c:352-377](librz/util/print.c:352-377)

## Data Containers

Rizin provides several data container types for efficiently organizing and manipulating various kinds of data.

### Vectors

Vectors in Rizin come in two primary forms:

1. `RzVector` - A generic vector for arbitrary-sized elements
2. `RzPVector` - A specialized vector for pointers (void*)

```mermaid
classDiagram
    class RzVector {
        +void *a
        +size_t len
        +size_t capacity
        +size_t elem_size
        +RzVectorFree free
        +void *free_user
        +void rz_vector_init(size_t elem_size, RzVectorFree free, void *free_user)
        +void rz_vector_clear()
        +void *rz_vector_push(void *x)
        +void rz_vector_pop(void *into)
        +void rz_vector_sort(RzVectorComparator cmp, bool reverse, void *user)
    }

    class RzPVector {
        +RzVector v
        +void rz_pvector_init(RzPVectorFree free)
        +void rz_pvector_push(void *x)
        +void *rz_pvector_at(size_t index)
        +void **rz_pvector_contains(const void *x)
    }

    RzPVector *-- RzVector : contains
```

Sources: [librz/include/rz_vector.h:46-106](librz/include/rz_vector.h:46-106), [librz/include/rz_vector.h:56-58](librz/include/rz_vector.h:56-58), [librz/util/vector.c:36-52](librz/util/vector.c:36-52), [librz/util/vector.c:76-83](librz/util/vector.c:76-83)

Key Vector Operations:

* **Initialization**: `rz_vector_init()`, `rz_pvector_init()`
* **Cleanup**: `rz_vector_clear()`, `rz_vector_free()`, `rz_pvector_clear()`, `rz_pvector_free()`
* **Element Access**: `rz_vector_index_ptr()`, `rz_pvector_at()`
* **Modification**: `rz_vector_push()`, `rz_vector_pop()`, `rz_pvector_push()`, `rz_pvector_pop()`
* **Iteration**: `rz_vector_foreach` macro, `rz_pvector_foreach` macro

Sources: [librz/include/rz_vector.h:188-196](librz/include/rz_vector.h:188-196), [librz/include/rz_vector.h:337-346](librz/include/rz_vector.h:337-346), [librz/util/vector.c:154-158](librz/util/vector.c:154-158), [librz/util/vector.c:148-151](librz/util/vector.c:148-151)

### Tables

The `RzTable` structure provides functionality for creating, manipulating, and displaying tabular data.

```mermaid
classDiagram
    class RzTable {
        +RzVector *cols
        +RzVector *rows
        +bool showHeader
        +bool showFancy
        +bool showJSON
        +bool showCSV
        +bool showSum
        +int totalCols
        +void rz_table_add_column(RzTableColumnType *type, const char *name, int maxWidth)
        +void rz_table_add_row(const char *name, ...)
        +void rz_table_add_rowf(const char *fmt, ...)
        +char *rz_table_tofancystring()
        +char *rz_table_tostring()
        +char *rz_table_tocsv()
        +char *rz_table_tojson()
    }

    class RzTableColumn {
        +char *name
        +RzTableColumnType *type
        +int align
        +int width
        +int maxWidth
        +bool forceUppercase
        +int total
    }

    class RzTableRow {
        +RzPVector *items
    }

    RzTable *-- RzTableColumn : contains
    RzTable *-- RzTableRow : contains
```

Sources: [librz/include/rz_util/rz_table.h:40-57](librz/include/rz_util/rz_table.h:40-57), [librz/util/table.c:107-116](librz/util/table.c:107-116), [librz/util/table.c:159-157](librz/util/table.c:159-157), [librz/util/table.c:371-391](librz/util/table.c:371-391)

Key Table Operations:

* **Creation**: `rz_table_new()`
* **Column Management**: `rz_table_add_column()`, `rz_table_set_columnsf()`
* **Row Management**: `rz_table_add_row()`, `rz_table_add_rowf()`
* **Output Formatting**: `rz_table_tostring()`, `rz_table_tofancystring()`, `rz_table_tocsv()`, `rz_table_tojson()`

Sources: [librz/util/table.c:107-116](librz/util/table.c:107-116), [librz/util/table.c:138-157](librz/util/table.c:138-157), [librz/util/table.c:371-391](librz/util/table.c:371-391), [librz/util/table.c:453-515](librz/util/table.c:453-515), [librz/util/table.c:562-576](librz/util/table.c:562-576)

## JSON Utilities

Rizin provides utilities for parsing, manipulating, and generating JSON data.

```mermaid
graph TD
    subgraph "JSON Utilities"
        RzJson["RzJson"]
        RzJsonType["RzJsonType Enum"]
        rz_json_parse["rz_json_parse()"]
        rz_json_free["rz_json_free()"]
        rz_json_get["rz_json_get()"]
    end

    RzJsonType --> "NULL | BOOLEAN | NUMBER | STRING | ARRAY | OBJECT | DUPLICATE"
    RzJson --> "Complex JSON data structure"
    rz_json_parse --> "Parses JSON string"
    rz_json_free --> "Frees JSON structure"
    rz_json_get --> "Retrieves value by key"
```

Sources: [librz/util/json_parser.c](librz/util/json_parser.c)

Additionally, the `RzPJ` API provides a more user-friendly interface for generating JSON output:

* `pj_o()` - Opens a JSON object
* `pj_a()` - Opens a JSON array
* `pj_s()` - Adds a string value
* `pj_n()` - Adds a number value
* `pj_end()` - Closes the current object or array

Sources: [librz/util/pj.c](librz/util/pj.c)

## Miscellaneous Utilities

Rizin provides various other utility functions for common tasks:

### Number Handling

* `rz_num_math()` - Evaluates mathematical expressions
* `rz_num_get()` - Converts string to number
* `rz_num_units()` - Formats numbers with human-readable units

### File System Utilities

* `rz_file_is_directory()` - Checks if a path is a directory
* `rz_file_exists()` - Checks if a file exists
* `rz_file_size()` - Gets the size of a file

### Encoding and Conversion

* `rz_base64_encode()` - Encodes data to Base64
* `rz_base64_decode()` - Decodes Base64 data
* `rz_hex_to_byte()` - Converts hex string to byte
* `rz_hex_from_c()` - Converts C string with hex escapes to bytes

## Utility Function Usage Example

The following diagram illustrates how the utility functions are used in a typical Rizin operation:

```mermaid
sequenceDiagram
    participant User
    participant RzCore as "RzCore"
    participant StringUtils as "String Utilities"
    participant PrintUtils as "Print Utilities"
    participant DataContainers as "Data Containers"
    
    User->>RzCore: Execute "px 32" command
    RzCore->>RzCore: Parse command
    RzCore->>PrintUtils: Call rz_print_hexdump_str()
    PrintUtils->>StringUtils: Format addresses (rz_str_newf)
    PrintUtils->>DataContainers: Store formatted output
    PrintUtils->>RzCore: Return formatted hexdump
    RzCore->>User: Display output
```

This example shows how a simple hexdump command (`px 32`) leverages multiple utility systems to produce the final output.

## Summary

Rizin's utility functions provide a comprehensive foundation for the framework's higher-level operations. They handle common tasks like string manipulation, data printing, container management, and more, enabling consistent behavior and reducing code duplication throughout the codebase.

The modular design of these utilities allows them to be used independently or in combination, providing flexibility for both internal framework needs and external tool development.

Sources: [librz/util/str.c](librz/util/str.c), [librz/util/print.c](librz/util/print.c), [librz/include/rz_vector.h](librz/include/rz_vector.h), [librz/util/vector.c](librz/util/vector.c), [librz/util/table.c](librz/util/table.c), [librz/util/json_parser.c](librz/util/json_parser.c), [librz/util/pj.c](librz/util/pj.c)

---

