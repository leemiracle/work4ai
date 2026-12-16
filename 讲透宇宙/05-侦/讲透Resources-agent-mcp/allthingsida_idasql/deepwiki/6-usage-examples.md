<!-- source: DeepWiki mcp.deepwiki.com · repo allthingsida/idasql · page 6 Usage Examples · fetched 2026-11-16 -->

# Usage Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/CMakeLists.txt](examples/CMakeLists.txt)
- [examples/example_basic.cpp](examples/example_basic.cpp)
- [examples/example_custom_vtable.cpp](examples/example_custom_vtable.cpp)
- [examples/example_grep_entities.cpp](examples/example_grep_entities.cpp)
- [examples/example_plugin_style.cpp](examples/example_plugin_style.cpp)
- [src/lib/include/idasql/idasql.hpp](src/lib/include/idasql/idasql.hpp)

</details>



This page provides a comprehensive collection of practical examples demonstrating IDASQL capabilities. Examples cover basic database operations, function analysis, string analysis, instruction patterns, decompiler integration, and custom virtual tables. Each example references specific files and line numbers in the repository.

For configuration of AI agent features, see [AI Agent](#5). For detailed reference of available SQL tables and functions, see [SQL Tables & Functions](#8.1). For CLI command-line options, see [Command-Line Options](#8.2).

## Overview of Example Programs

The repository includes standalone example programs in [examples/](). These programs demonstrate specific IDASQL features using the header-only library interface. All examples are defined and linked using a helper function in the build system [examples/CMakeLists.txt:35-63]().

```mermaid
graph TB
    subgraph "Example Programs [examples/]"
        BASIC["example_basic.cpp<br/>Database Connection & Simple Queries"]
        FUNCS["example_functions.cpp<br/>Function Analysis & Metrics"]
        STRINGS["example_strings.cpp<br/>String Search & References"]
        INSTRS["example_instructions.cpp<br/>Disassembly & Patterns"]
        DECOMP["example_decompiler.cpp<br/>Pseudocode & Hex-Rays"]
        CUSTOM["example_custom_vtable.cpp<br/>Custom Virtual Tables"]
        PLUGIN["example_plugin_style.cpp<br/>Plugin-Style Integration"]
        GREP1["example_grep_search.cpp<br/>Search Logic"]
        GREP2["example_grep_entities.cpp<br/>Grep Table Composability"]
    end
    
    subgraph "Core Library [src/lib/include/idasql/]"
        SESSION["idasql::Session"]
        QE["idasql::QueryEngine"]
        VTABLES["Virtual Table Registration"]
    end
    
    subgraph "Features Demonstrated"
        CONN["Connection Management"]
        EXEC["Query Execution"]
        ITER["Result Iteration"]
        HEXRAYS["Hex-Rays Integration"]
        EXTEND["Extensibility"]
    end
    
    BASIC --> SESSION
    BASIC --> CONN
    BASIC --> EXEC
    
    FUNCS --> QE
    STRINGS --> QE
    INSTRS --> QE
    
    DECOMP --> SESSION
    DECOMP --> HEXRAYS
    
    CUSTOM --> VTABLES
    CUSTOM --> EXTEND
    
    PLUGIN --> QE
    
    GREP2 --> SESSION
    
    SESSION --> QE
```

**Sources**: [examples/CMakeLists.txt:35-63](), [examples/CMakeLists.txt:66-76](), [examples/example_basic.cpp:9-23]()

## Usage Domains

IDASQL capabilities are organized into several analysis domains, each covered by detailed child pages.

### Basic Database Operations
Covers the fundamentals of the three-tier API design (free functions, `QueryEngine`, and `Session`). It demonstrates opening databases in standalone mode versus using the current IDA instance.
For details, see [Basic Database Operations](#6.1).

**Sources**: [examples/example_basic.cpp:35-54](), [examples/example_plugin_style.cpp:28-84]()

### Function Analysis
Demonstrates querying the `funcs`, `blocks`, and `call_graph` tables to extract metrics like function size, complexity, and caller/callee relationships.
For details, see [Function Analysis](#6.2).

**Sources**: [examples/example_basic.cpp:71-92](), [examples/example_plugin_style.cpp:36-40]()

### String Analysis
Focuses on the `strings` table and its relationship with `xrefs`. Examples include searching for sensitive strings (URLs, paths) and identifying the functions that reference them.
For details, see [String Analysis](#6.3).

**Sources**: [examples/example_strings.cpp](), [examples/example_plugin_style.cpp:64-68]()

### Instruction Analysis
Explains how to use the `instructions` and `instruction_operands` tables to perform pattern matching on disassembly, analyze mnemonic distribution, and use the `disasm()` SQL functions.
For details, see [Instruction Analysis](#6.4).

**Sources**: [examples/example_instructions.cpp]()

### Decompiler Integration
Covers working with the Hex-Rays decompiler through the `pseudocode`, `ctree`, and `ctree_lvars` tables. This includes the "mutation loop" pattern for programmatically renaming variables.
For details, see [Decompiler Integration](#6.5).

**Sources**: [examples/example_decompiler.cpp:8-19]()

### Custom Virtual Tables
Demonstrates the extensibility of IDASQL by creating user-defined virtual tables. It uses the `VTableBuilder` fluent API to expose custom data sources to the SQL engine.
For details, see [Custom Virtual Tables](#6.6).

**Sources**: [examples/example_custom_vtable.cpp:38-65]()

## System Integration Diagram

This diagram bridges the Natural Language space (User/Agent intent) to the Code Entity space (IDASQL classes and tables).

```mermaid
graph LR
    subgraph "Natural Language Space"
        USER["User/AI Agent"]
        INTENT["'Find large functions'"]
    end

    subgraph "Code Entity Space"
        SESS["idasql::Session"]
        QE["idasql::QueryEngine"]
        XSQL["xsql::Database"]
        
        subgraph "Virtual Tables"
            T_FUNCS["funcs table"]
            T_GREP["grep table"]
        end
        
        subgraph "IDA SDK"
            SDK_F["get_func_qty()"]
            SDK_N["get_func_name()"]
        end
    end

    USER -- "SQL Query" --> SESS
    SESS -- "Manages" --> QE
    QE -- "Wraps" --> XSQL
    XSQL -- "Queries" --> T_FUNCS
    T_FUNCS -- "Calls" --> SDK_F
    T_FUNCS -- "Calls" --> SDK_N
```

**Sources**: [examples/example_basic.cpp:45-51](), [examples/example_custom_vtable.cpp:90-95](), [examples/example_custom_vtable.cpp:38-65]()

## Initialization Patterns

IDASQL provides different initialization paths depending on whether it is running inside IDA (Plugin) or outside (Standalone/IDALIB).

| Context | Recommended Class | Initialization Method |
| :--- | :--- | :--- |
| **Standalone CLI** | `idasql::Session` | `session.open(path)` [examples/example_basic.cpp:48]() |
| **IDA Plugin** | `idasql::QueryEngine` | Automatic / Free functions [examples/example_plugin_style.cpp:36-44]() |
| **Custom Tool** | `idasql::Session` | `init_library()` + `session.open()` [examples/example_basic.cpp:39-48]() |

### The Grep Table Pattern
The `grep` table provides a high-level, composable interface for searching entities (functions, names, imports) that bridges the gap between raw address lookups and natural language search [examples/example_grep_entities.cpp:9-16]().

```cpp
// Example of Grep table usage for entity discovery
auto result = session.query(
    "SELECT name, kind, address FROM grep "
    "WHERE pattern = 'sub%' AND kind = 'function' "
    "LIMIT 10"
);
```

**Sources**: [examples/example_grep_entities.cpp:48-54](), [examples/example_grep_entities.cpp:71-77]()

## Example Program Reference

| Target Name | Source File | Primary Purpose |
| :--- | :--- | :--- |
| `example_basic` | [examples/example_basic.cpp]() | Basic `Session` usage and scalar queries. |
| `example_plugin_style` | [examples/example_plugin_style.cpp]() | Using `QueryEngine` and free functions as if in a plugin. |
| `example_custom_vtable` | [examples/example_custom_vtable.cpp]() | Implementing and registering new virtual tables. |
| `example_grep_entities` | [examples/example_grep_entities.cpp]() | Composable entity searching and JOINs with `funcs`. |

**Sources**: [examples/CMakeLists.txt:66-76]()

---

