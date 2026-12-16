<!-- source: DeepWiki mcp.deepwiki.com · repo joxeankoret/pigaios · page 4 Source Code Processing · fetched 2026-11-16 -->

# Source Code Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [exporters/base_support.py](exporters/base_support.py)
- [exporters/clang_exporter.py](exporters/clang_exporter.py)
- [srcbindiff.py](srcbindiff.py)

</details>



## Purpose and Scope

This document describes the source code processing subsystem of Pigaios, which parses C/C++ source files and extracts function-level features into a SQLite database. This database serves as the "source" side of the matching process, containing structural and semantic metadata about functions that can be compared against binary features.

The source processing workflow consists of two phases: (1) project creation, which discovers source files and generates a configuration file, and (2) source export, which parses files using Clang and populates the database. For information about the matching process that consumes this database, see [Core Matching Algorithm](#6.1). For the binary-side feature extraction, see [Binary Analysis with IDA Pro](#5).

Individual subsystems covered here are documented in detail in the following pages:
- For the CLI tool and project configuration: see [srcbindiff.py Command-Line Tool](#4.1)
- For Clang-based AST parsing: see [Clang Exporter](#4.2)
- For the common exporter infrastructure: see [Base Exporter Framework](#4.3)
- For macro processing: see [Macro Parser and Fuzzy Hashing](#4.4)
- For expression evaluation: see [Expression Evaluator](#4.5)

---

## Source Processing Architecture

The source processing system follows a pipeline architecture where source files flow through discovery, parsing, feature extraction, and database storage stages.

```mermaid
graph TB
    subgraph Discovery["Phase 1: Project Discovery"]
        SRCFILES["Source Files<br/>.c/.cpp/.m"]
        CREATE["CSBDProject.create_project()"]
        CONFIG["sbd.project<br/>ConfigParser format"]
    end
    
    subgraph Export["Phase 2: Source Export"]
        SBDEXP["CSBDExporter"]
        CLANGEXP["CClangExporter<br/>extends CBaseExporter"]
        PARSER["CLangParser<br/>Clang Python bindings"]
        VISITOR["CCLangVisitor<br/>AST traversal"]
        MACRO["CMacroExtractor<br/>Macro processing"]
    end
    
    subgraph Storage["Database Storage"]
        SCHEMA["CBaseExporter.create_schema()"]
        FUNCTIONS["functions table"]
        CALLGRAPH["callgraph table"]
        CONSTANTS["constants table"]
        DEFINITIONS["definitions table"]
    end
    
    subgraph PostProcess["Post-Processing"]
        BUILDCG["build_callgraphs()"]
        BUILDCONST["build_constants_list()"]
        BUILDINLINE["build_inlines()"]
        INDEXES["create_indexes()"]
    end
    
    SRCFILES --> CREATE
    CREATE --> CONFIG
    CONFIG --> SBDEXP
    SBDEXP --> CLANGEXP
    CLANGEXP --> PARSER
    PARSER --> VISITOR
    CLANGEXP --> MACRO
    
    CLANGEXP --> SCHEMA
    SCHEMA --> FUNCTIONS
    SCHEMA --> CALLGRAPH
    SCHEMA --> CONSTANTS
    SCHEMA --> DEFINITIONS
    
    FUNCTIONS --> BUILDCG
    BUILDCG --> CALLGRAPH
    FUNCTIONS --> BUILDCONST
    BUILDCONST --> CONSTANTS
    FUNCTIONS --> BUILDINLINE
    BUILDINLINE --> FUNCTIONS
    DEFINITIONS --> INDEXES
```

**Sources**: [srcbindiff.py:50-105](), [exporters/base_support.py:211-310](), [exporters/clang_exporter.py:373-666]()

---

## Core Components

The source processing system consists of several key classes that work together to transform source code into database records.

### Project Management Classes

| Class | File | Purpose |
|-------|------|---------|
| `CSBDProject` | [srcbindiff.py:50-105]() | Creates project configuration files by discovering source files |
| `CSBDExporter` | [srcbindiff.py:108-132]() | Orchestrates the export process, manages Clang exporter instance |

### Exporter Classes

| Class | File | Purpose |
|-------|------|---------|
| `CBaseExporter` | [exporters/base_support.py:211-699]() | Base class providing database schema, parallel processing, post-processing |
| `CClangExporter` | [exporters/clang_exporter.py:373-666]() | Clang-based implementation that parses C/C++ source files |

### Parser Classes

| Class | File | Purpose |
|-------|------|---------|
| `CLangParser` | [exporters/clang_exporter.py:301-371]() | Wraps Clang Python bindings, manages translation units and diagnostics |
| `CCLangVisitor` | [exporters/clang_exporter.py:105-299]() | AST visitor that extracts features from function definitions |
| `CMacroExtractor` | exporters/simple_macro_parser.py | Extracts and groups macros into logical enumerations |

**Sources**: [srcbindiff.py:50-132](), [exporters/base_support.py:211-699](), [exporters/clang_exporter.py:105-666]()

---

## Database Schema

The source processing system creates a SQLite database with four main tables that store extracted features. The schema is defined in `CBaseExporter.create_schema()`.

```mermaid
erDiagram
    functions ||--o{ callgraph : "caller/callee"
    functions ||--o{ constants : "contains"
    
    functions {
        integer id PK
        text ea
        text name
        text filename
        text basename
        text prototype
        text prototype2
        integer conditions
        text conditions_json
        integer constants
        text constants_json
        integer loops
        integer switchs
        text switchs_json
        integer calls
        integer externals
        text callees_json
        text source
        integer recursive
        integer indirect
        integer globals
        integer inlined
        integer static
    }
    
    callgraph {
        integer id PK
        text caller FK
        text callee FK
    }
    
    constants {
        integer id PK
        integer func_id FK
        text constant
    }
    
    definitions {
        integer id PK
        text type
        text name
        text source
    }
```

### Functions Table

Stores comprehensive metadata about each function discovered in the source code. Key fields include:

- **Structural features**: `conditions`, `loops`, `switchs` - counts of control flow constructs
- **Constants**: `constants_json` - JSON array of literal values found in the function
- **Call information**: `calls`, `callees_json`, `externals` - function call metadata
- **Source metadata**: `filename`, `basename`, `source` - file location and full source text
- **Function properties**: `recursive`, `indirect`, `inlined`, `static` - behavioral flags

### Callgraph Table

Records caller-callee relationships between functions. Built during post-processing by `build_callgraphs()` after all functions are discovered. Has a unique index on `(callee, caller)` to prevent duplicates.

### Constants Table

Stores individual constant values extracted from functions. Built by `build_constants_list()` from the `constants_json` field. Only constants longer than 4 characters are stored to reduce noise.

### Definitions Table

Stores type definitions (structs, enums, unions, typedefs) discovered in the source code. Populated by parsing AST nodes of type `STRUCT_DECL`, `ENUM_DECL`, `UNION_DECL`, and `TYPEDEF_DECL`.

**Sources**: [exporters/base_support.py:234-310](), [exporters/base_support.py:401-432](), [exporters/base_support.py:583-598](), [exporters/base_support.py:600-646]()

---

## Feature Extraction Pipeline

The feature extraction process uses Clang's AST (Abstract Syntax Tree) to analyze source code and extract function-level features. This process is implemented in `CClangExporter` and `CCLangVisitor`.

```mermaid
graph TB
    SRCFILE["Source File<br/>example.c"]
    PARSE["CLangParser.parse()<br/>Clang Python bindings"]
    TU["Translation Unit<br/>tu.cursor"]
    
    TRAVERSE["CLangParser.visitor()<br/>Recursive AST traversal"]
    
    subgraph Visitors["CCLangVisitor Feature Extractors"]
        IF["visit_IF_STMT<br/>Count conditions"]
        LOOP["visit_FOR_STMT<br/>visit_WHILE_STMT<br/>visit_DO_STMT"]
        SWITCH["visit_SWITCH_STMT<br/>Extract case values"]
        CALL["visit_CALL_EXPR<br/>Record function calls"]
        LITERAL["visit_LITERAL<br/>Extract constants"]
        BINOP["visit_BINARY_OPERATOR<br/>Detect conditions"]
        ENUM["visit_ENUM_DECL<br/>Parse enumerations"]
        VAR["visit_VAR_DECL<br/>visit_PARM_DECL<br/>Track local variables"]
        REF["visit_DECL_REF_EXPR<br/>Detect global usage"]
    end
    
    FEATURES["CCLangVisitor State<br/>conditions, loops,<br/>switches, calls,<br/>constants, externals"]
    
    INSERT["insert_row()<br/>SQL INSERT"]
    FUNCDB[("functions table")]
    
    SRCFILE --> PARSE
    PARSE --> TU
    TU --> TRAVERSE
    
    TRAVERSE --> IF
    TRAVERSE --> LOOP
    TRAVERSE --> SWITCH
    TRAVERSE --> CALL
    TRAVERSE --> LITERAL
    TRAVERSE --> BINOP
    TRAVERSE --> ENUM
    TRAVERSE --> VAR
    TRAVERSE --> REF
    
    IF --> FEATURES
    LOOP --> FEATURES
    SWITCH --> FEATURES
    CALL --> FEATURES
    LITERAL --> FEATURES
    BINOP --> FEATURES
    ENUM --> FEATURES
    VAR --> FEATURES
    REF --> FEATURES
    
    FEATURES --> INSERT
    INSERT --> FUNCDB
```

### AST Traversal Process

The `CLangParser.visitor()` method implements a recursive AST traversal pattern:

1. **Node Dispatch**: For each AST node, constructs a method name `visit_<NODE_TYPE>` and checks if it exists in the visitor object
2. **Visitor Invocation**: If the method exists, calls it with the current cursor position
3. **Early Termination**: If the visitor method returns `True`, stops descending into child nodes
4. **Literal Handling**: Special case for literal expressions (`INTEGER_LITERAL`, `FLOATING_LITERAL`, `STRING_LITERAL`) which all invoke `visit_LITERAL()`
5. **Recursive Descent**: If no visitor handles the node, recursively processes all children

**Sources**: [exporters/clang_exporter.py:344-371]()

### Feature Extraction Details

The `CCLangVisitor` class maintains state during traversal and extracts specific features:

#### Conditional Logic
- **IF statements**: Counts conditions by parsing tokens for `(`, `)`, `&&`, `||` operators - [exporters/clang_exporter.py:188-216]()
- **Binary operators**: Detects comparison operators (`==`, `!=`, `<`, `>`, `>=`, `<=`, `?`) - [exporters/clang_exporter.py:278-287]()

#### Loops
- Counts `for`, `while`, and `do-while` loops via dedicated visitors - [exporters/clang_exporter.py:236-248]()

#### Switch Statements
- Extracts case values and default case presence by parsing tokens - [exporters/clang_exporter.py:249-277]()
- Stores results as `[num_cases, [case_values]]` tuples

#### Function Calls
- Records called function names and maintains call counts - [exporters/clang_exporter.py:218-235]()
- Detects recursive calls by comparing with current function name
- Identifies indirect calls when token spelling differs from cursor spelling

#### Constants and Literals
- Extracts integer, floating-point, and string literals - [exporters/clang_exporter.py:133-162]()
- Evaluates constant expressions using `simple_eval()` from SimpleEval module
- String literals are added to both `constants` and `externals` sets

#### Global Variables
- Tracks parameter declarations and local variable declarations - [exporters/clang_exporter.py:288-292]()
- Detects global variable usage when referenced names aren't in local scope - [exporters/clang_exporter.py:294-299]()

**Sources**: [exporters/clang_exporter.py:105-299]()

---

## Parallel Processing

The source processing system supports parallel compilation to improve performance on multi-core systems. This is managed by `CBaseExporter.export_parallel()`.

```mermaid
graph TB
    CONFIG["sbd.project<br/>ConfigParser"]
    ARGS["Build argument lists<br/>c_args, cpp_args"]
    
    POOL["multiprocessing.Pool<br/>cpu_count() workers"]
    
    subgraph Workers["Worker Processes"]
        W1["do_export_one()<br/>Thread 1"]
        W2["do_export_one()<br/>Thread 2"]
        WN["do_export_one()<br/>Thread N"]
    end
    
    subgraph PerWorker["Per-Worker Database"]
        DB1["SQLite connection<br/>pid-tid identifier"]
        DB2["SQLite connection<br/>pid-tid identifier"]
        DBN["SQLite connection<br/>pid-tid identifier"]
    end
    
    MANAGER["Manager.list()<br/>Shared lists:<br/>to_insert_rows<br/>header_files<br/>src_definitions"]
    
    BATCH["executemany()<br/>Batch insert"]
    MAINDB[("Main SQLite DB")]
    
    CONFIG --> ARGS
    ARGS --> POOL
    
    POOL --> W1
    POOL --> W2
    POOL --> WN
    
    W1 --> DB1
    W2 --> DB2
    WN --> DBN
    
    DB1 --> MANAGER
    DB2 --> MANAGER
    DBN --> MANAGER
    
    MANAGER --> BATCH
    BATCH --> MAINDB
```

### Thread-Safe Database Access

Each worker thread gets its own SQLite connection identified by `pid-tid`:

- `CBaseExporter.get_db()` creates connections on-demand using `os.getpid()` and `current_thread().ident` - [exporters/base_support.py:225-232]()
- Connections stored in `self.db` dictionary keyed by `"<pid>-<tid>"` string
- Configured with `isolation_level=None` for autocommit and `check_same_thread=False` for multi-threaded access

### Shared Memory Collections

Three `Manager.list()` objects are shared across workers:

1. `to_insert_rows` - Accumulated SQL INSERT statements and their arguments
2. `header_files` - Discovered header file paths
3. `src_definitions` - Type definitions (structs, enums, typedefs)

After all workers complete, the main thread performs a single `executemany()` batch insert - [exporters/base_support.py:385-393]()

### Performance Optimizations

- **PRAGMA settings**: `synchronous = OFF`, `journal_mode = MEMORY`, `threads = cpu_count()` - [exporters/base_support.py:371-374]()
- **Batch inserts**: Accumulate rows in shared list, insert all at once
- **Connection pooling**: Reuse connections within each thread
- **Minimal locking**: Only lock during shared list append operations

**Sources**: [exporters/base_support.py:338-400]()

---

## Post-Processing Phase

After all source files are parsed, `CBaseExporter.final_steps()` performs several post-processing operations to enrich the database.

### Callgraph Construction

The `build_callgraphs()` method builds the callgraph table from JSON data:

1. Query all functions with `calls > 0`
2. For each function, parse `callees_json` to get called function names
3. Look up callee IDs by name in the functions table
4. Insert `(caller_id, callee_id)` pairs into callgraph table
5. Ignore unique constraint violations for duplicate edges

**Sources**: [exporters/base_support.py:401-432]()

### Constants List Population

The `build_constants_list()` method extracts individual constants:

1. Query all functions and their `constants_json` field
2. Parse JSON array of constants for each function
3. Insert each constant longer than 4 characters into constants table with `func_id` reference
4. Filters out short constants to reduce noise

**Sources**: [exporters/base_support.py:583-598]()

### Inline Function Synthesis

The `build_inlines()` method creates synthetic function entries representing inlined combinations:

1. Find all static or explicitly inlined functions
2. For each caller of these functions, generate all combinations of callee sets
3. Create new function entries with names like `function_with_inlines`
4. Merge feature counts (conditions, loops, constants, etc.) from callee into synthetic function
5. Limit to 10 callees and 10 combinations per function to prevent combinatorial explosion

This enables matching against binaries where static/inline functions have been inlined into their callers.

**Sources**: [exporters/base_support.py:523-582]()

### Index Creation

The `create_indexes()` method builds indexes for query optimization:

- `idx_functions_01`: `(name, conditions, constants_json)` - for attribute matching
- `idx_functions_02`: `(conditions, constants_json)` - for rare constant searches
- `idx_functions_03`: `(basename)` - for source file matching

**Sources**: [exporters/base_support.py:433-442]()

### Type Definitions Export

The `build_definitions()` method generates a C header file containing all discovered type definitions:

1. Iterate through `src_definitions` list (populated during parsing)
2. Insert each definition into definitions table
3. Optionally write to export header file (configured in `export-header` setting)
4. Format with `clang-format` if configured in `export-indent` setting
5. Mark redefined structs with `/** Redefined ... */` comments

**Sources**: [exporters/base_support.py:600-646]()

---

## Configuration File Format

The `sbd.project` file uses INI format with three main sections:

### GENERAL Section

- `includes`: Path to Clang system includes (auto-detected via `clang -print-file-name=include`)
- `inlines`: Boolean flag (0/1) to enable inline function synthesis

### PROJECT Section

- `cflags`: C compiler flags (include paths, defines, etc.)
- `cxxflags`: C++ compiler flags
- `export-file`: Output SQLite database filename
- `export-header`: Output header file for type definitions
- `export-indent`: Command to format the output header (e.g., `clang-format -i`)

### FILES Section

- Key-value pairs where key is source file path and value is "1" (enabled) or "0" (disabled)
- Paths can be quoted if they contain spaces
- Auto-discovered by walking the source tree for `.c`, `.cpp`, `.cc`, `.cxx`, `.m` files

**Example**:
```ini
[GENERAL]
includes = /usr/lib/clang/10.0.0/include
inlines = 0

[PROJECT]
cflags = -I. -Iinclude
cxxflags = -I. -Iinclude
export-file = myproject.sqlite
export-header = myproject-exported.h
export-indent = clang-format -i

[FILES]
src/main.c = 1
src/util.c = 1
"src/path with spaces.c" = 1
```

**Sources**: [srcbindiff.py:59-105]()

---

## Error Handling and Diagnostics

The source processing system captures and reports compilation diagnostics from Clang.

### Diagnostic Severity Levels

The `CLangParser` class tracks four severity levels:

- **Warnings**: Non-fatal issues (e.g., unused variables)
- **Errors**: Compilation errors that prevent code generation
- **Fatals**: Catastrophic failures (e.g., cannot open file)
- **Notes**: Informational messages

Each level is counted separately in `parser.warnings`, `parser.errors`, `parser.fatals` - [exporters/clang_exporter.py:307-327]()

### Macro Stripping Fallback

When fatal errors or errors occur and no AST nodes are discovered, `CClangExporter` attempts a fallback strategy:

1. Strip all preprocessor directives (except `#include`) from the source
2. Re-parse the stripped source code
3. This can recover from macro-related parsing failures

Implemented in `strip_macros()` and invoked in `export_one()` - [exporters/clang_exporter.py:406-414](), [exporters/clang_exporter.py:559-576]()

### Colored Output

When the `colorama` library is available, diagnostic messages are color-coded:

- `CC`, `CXX`, `OBJC`: Green (successful compilation)
- `warning`, `error`, `fatal`: Red (problems detected)

Implemented in `export_log()` using `COLOR_SUBSTRS` dictionary - [exporters/base_support.py:50-172]()

**Sources**: [exporters/base_support.py:150-172](), [exporters/clang_exporter.py:52-65](), [exporters/clang_exporter.py:317-327](), [exporters/clang_exporter.py:406-414]()

---

## File Type Detection

The system uses file extension-based detection to determine language and appropriate compiler flags:

| Function | Extensions | Purpose |
|----------|-----------|---------|
| `is_source_file()` | `.c`, `.cc`, `.cpp`, `.cxx`, `.c++`, `.cp`, `.m` | Identifies source files for export |
| `is_header_file()` | `.h`, `.hpp` | Identifies headers (normally excluded unless `--analyze-headers`) |
| `is_c_source()` | `.c`, `.i` | Determines if C flags should be used |
| `is_objc_source()` | `.m` | Identifies Objective-C sources |

C sources use `cflags`, C++/Objective-C++ use `cxxflags`, and Objective-C uses C flags with special handling.

**Sources**: [exporters/base_support.py:47-85](), [exporters/base_support.py:354-367]()

---

## Constant Filtering

The `constant_filter()` function implements heuristics to exclude uninteresting constants:

- Values less than `0x1000` (4096) - too common
- Values with high byte set to `0xFF` - likely error codes or -1
- Single-bit values (powers of 2) - likely flags or defines

Only constants passing these filters are considered "rare" and useful for matching.

**Sources**: [exporters/base_support.py:87-112]()

---

