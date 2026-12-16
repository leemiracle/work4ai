<!-- source: DeepWiki mcp.deepwiki.com · repo joxeankoret/pigaios · page 5 Binary Analysis with IDA Pro · fetched 2026-11-16 -->

# Binary Analysis with IDA Pro

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [exporters/base_support.py](exporters/base_support.py)
- [sourcexp_ida.py](sourcexp_ida.py)

</details>



This section covers the binary feature extraction subsystem of Pigaios, which analyzes compiled binaries using IDA Pro to extract structural features for matching against source code. The `sourcexp_ida.py` plugin iterates through all functions in an IDA database and extracts control flow, data flow, and heuristic features into a SQLite database. This extracted binary database is then used by the matching engine (see [Matching Engine](#6)) to identify correspondences with source code features.

For details on the actual export plugin implementation, see [Binary Export Plugin](#5.1). For information on how individual features are extracted from binary code, see [Feature Extraction Process](#5.2).

## Purpose and Workflow

The binary analysis phase is the first step in using Pigaios with an already-compiled binary. After opening a binary in IDA Pro, the `sourcexp_ida.py` plugin extracts features from each function and stores them in a SQLite database with a schema parallel to the source code database created by the Clang exporter (see [Source Code Processing](#4)).

```mermaid
graph TB
    IDB["IDA Database<br/>.idb/.i64"]
    PLUGIN["sourcexp_ida.py<br/>CBinaryToSourceExporter"]
    EXPORT["do_export()"]
    FEATURES["Feature Extraction"]
    DB[("Binary SQLite DB<br/>functions table<br/>callgraph table<br/>constants table<br/>source_files table")]
    
    IDB --> PLUGIN
    PLUGIN --> EXPORT
    EXPORT --> FEATURES
    FEATURES --> DB
    
    FEATURES --> PARSE_OPS["parse_operands()<br/>Constants, externals, globals"]
    FEATURES --> PARSE_SW["parse_switches()<br/>Switch statements"]
    FEATURES --> TARJAN["Tarjan SCC<br/>Loop detection"]
    FEATURES --> GUESS["guess_function_names()<br/>Heuristic name recovery"]
    FEATURES --> SRCFILES["get_source_strings()<br/>Debug string analysis"]
```

**Sources:** [sourcexp_ida.py:1-782](), [Diagram 2]()

## Core Exporter Class

The `CBinaryToSourceExporter` class is the main component responsible for binary feature extraction. It manages the database connection, iterates through functions, and coordinates feature extraction.

```mermaid
classDiagram
    class CBinaryToSourceExporter {
        +sqlite3.Connection db
        +dict names
        +hooks
        +bool use_decompiler
        +str project_script
        
        +create_database(sqlite_db)
        +create_schema()
        +export(filename)
        +do_export(f)
        +parse_operands(ea, constants, externals)
        +parse_switches(ea, switches)
        +save_source_files(d)
        +save_guessed_function_names(strings)
        +load_hooks()
    }
    
    class PigaiosHooks {
        <<interface>>
        +get_export_range()
        +before_export_function(f, func_name)
        +after_export_function(d)
    }
    
    CBinaryToSourceExporter --> PigaiosHooks : "optional customization"
```

The class can be instantiated with optional project-specific hooks for customization. The main entry point is the `export()` method, which orchestrates the entire extraction process.

**Sources:** [sourcexp_ida.py:317-781]()

## Database Schema

The binary export creates a SQLite database with four main tables that mirror the source code database schema. This parallel structure enables the matching engine to compare equivalent features between source and binary.

```mermaid
erDiagram
    functions ||--o{ constants : "func_id"
    functions ||--o{ callgraph : "caller/callee"
    functions ||--o{ source_files : "ea"
    
    functions {
        integer id PK
        text ea
        text name
        text prototype
        text prototype2
        integer conditions
        text constants_json
        integer loops
        integer switchs
        text switchs_json
        integer calls
        integer externals
        text callees_json
        integer recursive
        integer indirects
        integer globals
        text guessed_name
        text all_guessed_names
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
    
    source_files {
        integer id PK
        text full_path
        text basename
        text ea FK
    }
```

The `functions` table stores per-function features including control flow metrics (conditions, loops, switches), data flow information (constants, externals, globals), and call relationships. The `constants` table provides a normalized view of constant values for efficient searching. The `callgraph` table records caller-callee relationships. The `source_files` table stores debug information extracted from strings.

**Sources:** [sourcexp_ida.py:374-428](), [exporters/base_support.py:234-310]()

## Export Process Flow

The `export()` method orchestrates the extraction process with several phases:

```mermaid
flowchart TD
    START["export(filename)"]
    CREATE_DB["create_database()<br/>Initialize SQLite schema"]
    GET_RANGE["hooks.get_export_range()<br/>or use inf_get_min_ea/max_ea"]
    ITERATE["Iterate Functions()"]
    DO_EXPORT["do_export(f)<br/>Extract features per function"]
    SAVE_CG["Save to callgraph table<br/>Save to constants table"]
    GET_SRC["get_source_strings()<br/>Extract debug strings"]
    SAVE_SRC["save_source_files()<br/>Save source file references"]
    GUESS["guess_function_names()<br/>Heuristic name recovery"]
    SAVE_GUESS["save_guessed_function_names()"]
    INDEX["Create indexes on tables"]
    END["Mark version status = 'done'"]
    
    START --> CREATE_DB
    CREATE_DB --> GET_RANGE
    GET_RANGE --> ITERATE
    ITERATE --> DO_EXPORT
    DO_EXPORT --> SAVE_CG
    SAVE_CG --> |"Next function"| ITERATE
    ITERATE --> |"All done"| GET_SRC
    GET_SRC --> SAVE_SRC
    SAVE_SRC --> GUESS
    GUESS --> SAVE_GUESS
    SAVE_GUESS --> INDEX
    INDEX --> END
```

The process begins by creating the database schema [sourcexp_ida.py:699-703](), then iterates through all functions in the specified range [sourcexp_ida.py:715-733](). For each function, `do_export()` extracts features and saves them to the database. After all functions are processed, debug strings are analyzed to extract source file references and guess function names through heuristics.

**Sources:** [sourcexp_ida.py:699-766]()

## Feature Extraction Per Function

The `do_export()` method is the core feature extraction routine, analyzing each function to extract multiple feature categories:

| Feature Category | Extraction Method | Storage Location |
|-----------------|-------------------|------------------|
| Control Flow | Conditional branches, loops (Tarjan SCC) | `functions.conditions`, `functions.loops` |
| Constants | Immediate operands from `parse_operands()` | `functions.constants_json`, `constants` table |
| Switches | `parse_switches()` with `get_switch_info()` | `functions.switchs_json` |
| Calls | Direct calls via `CodeRefsFrom()` | `functions.callees_json`, `callgraph` table |
| Externals | Global references from data refs | `functions.externals` |
| Prototypes | `get_type()` and `GuessType()` | `functions.prototype`, `functions.prototype2` |
| Recursion | Self-references in call graph | `functions.recursive` |
| Indirect Calls | Calls without code refs | `functions.indirects` |
| Global Uses | Cross-segment data references | `functions.globals` |

**Sources:** [sourcexp_ida.py:494-649]()

## Loop Detection via Tarjan's Algorithm

Pigaios detects loops by building a basic block relationship graph and applying Tarjan's strongly connected components algorithm. This approach reliably identifies both simple loops (self-referencing blocks) and complex multi-block loops.

```mermaid
graph TB
    FLOW["FlowChart(func)<br/>Get basic blocks"]
    BUILD["Build bb_relations dict<br/>block.succs() and block.preds()"]
    TARJAN["strongly_connected_components()<br/>Tarjan SCC algorithm"]
    COUNT["Count SCCs with size > 1<br/>or self-referencing"]
    
    FLOW --> BUILD
    BUILD --> TARJAN
    TARJAN --> COUNT
    
    EXAMPLE["Example bb_relations:<br/>{0x1000: [0x1010, 0x1020],<br/> 0x1010: [0x1020],<br/> 0x1020: [0x1010]}"]
    BUILD -.-> EXAMPLE
    
    RESULT["loops = 1<br/>(0x1010 <-> 0x1020 cycle)"]
    COUNT --> RESULT
```

The algorithm builds the graph by iterating through each basic block and recording successor/predecessor relationships [sourcexp_ida.py:542-554](). It then applies the strongly connected components algorithm from `others/tarjan_sort.py` [sourcexp_ida.py:589-601](). Each strongly connected component with more than one block, or a single block that references itself, represents a loop.

**Sources:** [sourcexp_ida.py:534-601](), [others/tarjan_sort.py:1-90]()

## Constant Filtering

Not all immediate values are meaningful for matching. Pigaios applies the `constant_filter()` heuristic to exclude common patterns:

```mermaid
graph LR
    VALUE["Immediate Value"]
    CHECK1{"value >= 0x10000?"}
    CHECK2{"Single bit set?"}
    CHECK3{"0xFF... pattern?"}
    INCLUDE["Include constant"]
    EXCLUDE["Exclude constant"]
    
    VALUE --> CHECK1
    CHECK1 -->|"No"| EXCLUDE
    CHECK1 -->|"Yes"| CHECK2
    CHECK2 -->|"Yes (2^n)"| EXCLUDE
    CHECK2 -->|"No"| CHECK3
    CHECK3 -->|"Yes (masks)"| EXCLUDE
    CHECK3 -->|"No"| INCLUDE
```

The filter excludes:
- Small values below 0x10000 (likely stack frame sizes) [sourcexp_ida.py:288-289]()
- Single-bit flags (powers of 2) [sourcexp_ida.py:297-299]()
- Mask patterns like 0xFFFFFF00 [sourcexp_ida.py:291-294]()

This heuristic is identical to the one used in source code export, ensuring comparability [exporters/base_support.py:88-111]().

**Sources:** [sourcexp_ida.py:278-301](), [exporters/base_support.py:88-111]()

## Heuristic Function Name Recovery

When binaries contain debug information or descriptive strings, Pigaios attempts to guess function names through two complementary methods:

### Source File String Extraction

The `get_source_strings()` function scans string literals for file paths matching the pattern defined in `SOURCE_FILES_REGEXP`:

```
r"([a-z_\/\\][a-z0-9_/\\:\-\.@]+\.(c|cc|cxx|c\+\+|cpp|h|hpp|m|rs|go|ml))($|:| )"
```

When a source file string is found, data references to it are analyzed to identify which functions reference it [sourcexp_ida.py:164-192](). This creates associations between binary functions and their likely source files, stored in the `source_files` table.

### Function Name Guessing from Strings

The `guess_function_names()` function searches for identifier-like strings using `FUNCTION_NAMES_REGEXP`:

```
r"([a-z_][a-z0-9_]+((::)+[a-z_][a-z0-9_]+)*)"
```

For each candidate string, the function checks if it appears to be a function name using `seems_function_name()` [sourcexp_ida.py:195-199](), which filters out common words in `NOT_FUNCTION_NAMES` and requires at least 6 characters. If the candidate is referenced by exactly one function (rarity check), it becomes a high-confidence guess [sourcexp_ida.py:234-235]().

**Sources:** [sourcexp_ida.py:164-247](), [sourcexp_ida.py:690-697]()

## Integration with IDA API

Pigaios uses several key IDA Python APIs to extract features:

| API Function | Purpose | Used In |
|--------------|---------|---------|
| `Functions()` | Iterate all functions | [sourcexp_ida.py:715-733]() |
| `get_func()` | Get function object | [sourcexp_ida.py:495]() |
| `FlowChart()` | Get basic block flow graph | [sourcexp_ida.py:534]() |
| `decode_insn()` | Decode instruction operands | [sourcexp_ida.py:253-263]() |
| `is_conditional_branch_or_jump()` | Detect conditional branches | [sourcexp_ida.py:266-274]() |
| `is_call_insn()` | Detect call instructions | [sourcexp_ida.py:561]() |
| `CodeRefsFrom()` | Get code references (calls) | [sourcexp_ida.py:571]() |
| `DataRefsFrom()` | Get data references (globals) | [sourcexp_ida.py:444]() |
| `get_switch_info()` | Extract switch statement info | [sourcexp_ida.py:468]() |
| `get_type()` / `GuessType()` | Get function prototype | [sourcexp_ida.py:501-503]() |
| `Strings()` | Get string literals | [sourcexp_ida.py:165-166]() |

The plugin maintains compatibility with both IDA 6.x and 7.x through the `diaphora_decode()` wrapper [sourcexp_ida.py:253-263]().

**Sources:** [sourcexp_ida.py:1-781]()

## Hooks for Project-Specific Customization

The exporter supports optional project-specific customization through a hooks interface. If a Python script path is specified, it's loaded dynamically and must export a `PigaiosHooks` class [sourcexp_ida.py:330-356]().

The hooks interface provides three customization points:

```mermaid
graph TB
    HOOK1["get_export_range()"]
    DESC1["Returns (start_ea, end_ea)<br/>to limit export range"]
    
    HOOK2["before_export_function(f, func_name)"]
    DESC2["Called before exporting each function<br/>Return False to skip function"]
    
    HOOK3["after_export_function(d)"]
    DESC3["Called after feature extraction<br/>Modify feature dictionary<br/>Return modified dict"]
    
    HOOK1 -.-> DESC1
    HOOK2 -.-> DESC2
    HOOK3 -.-> DESC3
    
    EXPORT["do_export(f)"]
    EXPORT --> |"Before extraction"| HOOK2
    EXPORT --> |"After extraction"| HOOK3
    
    MAIN["export()"]
    MAIN --> |"Get range"| HOOK1
```

The feature dictionary passed to `after_export_function()` contains keys matching the database columns: `ea`, `name`, `prototype`, `prototype2`, `conditions`, `constants`, `constants_json`, `loops`, `switchs`, `switchs_json`, `calls`, `externals`, `recursive`, `indirects`, `globals`, `callees_json` [sourcexp_ida.py:651-676]().

For hook implementation examples, see [Customization Hooks](#8.4).

**Sources:** [sourcexp_ida.py:330-356](), [sourcexp_ida.py:505-627]()

## Export Performance Characteristics

The export process is designed for interactive use within IDA Pro. Key performance considerations:

- **Transaction mode**: Uses `PRAGMA synchronous = OFF` and wraps export in single transaction for speed [sourcexp_ida.py:702-703]()
- **Progress display**: Shows wait box with progress percentage and time estimates [sourcexp_ida.py:706-732]()
- **Index creation**: Defers index creation until after all data is inserted [sourcexp_ida.py:750-760]()
- **No parallelization**: Runs in single thread due to IDA API constraints (unlike source export which uses multiprocessing)

Typical export times range from seconds for small binaries to several minutes for large binaries with thousands of functions.

**Sources:** [sourcexp_ida.py:699-766]()

---

