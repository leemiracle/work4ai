<!-- source: DeepWiki mcp.deepwiki.com · repo VirusTotal/yara-x · page 2 Core Engine · fetched 2026-11-16 -->

# Core Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lib/src/compiler/atoms/mod.rs](lib/src/compiler/atoms/mod.rs)
- [lib/src/compiler/atoms/quality.rs](lib/src/compiler/atoms/quality.rs)
- [lib/src/compiler/context.rs](lib/src/compiler/context.rs)
- [lib/src/compiler/emit.rs](lib/src/compiler/emit.rs)
- [lib/src/compiler/errors.rs](lib/src/compiler/errors.rs)
- [lib/src/compiler/ir/ast2ir.rs](lib/src/compiler/ir/ast2ir.rs)
- [lib/src/compiler/ir/mod.rs](lib/src/compiler/ir/mod.rs)
- [lib/src/compiler/mod.rs](lib/src/compiler/mod.rs)
- [lib/src/compiler/rules.rs](lib/src/compiler/rules.rs)
- [lib/src/compiler/tests/mod.rs](lib/src/compiler/tests/mod.rs)
- [lib/src/lib.rs](lib/src/lib.rs)
- [lib/src/models.rs](lib/src/models.rs)
- [lib/src/re/fast/fastvm.rs](lib/src/re/fast/fastvm.rs)
- [lib/src/re/fast/instr.rs](lib/src/re/fast/instr.rs)
- [lib/src/re/thompson/compiler.rs](lib/src/re/thompson/compiler.rs)
- [lib/src/re/thompson/instr.rs](lib/src/re/thompson/instr.rs)
- [lib/src/re/thompson/pikevm.rs](lib/src/re/thompson/pikevm.rs)
- [lib/src/re/thompson/tests.rs](lib/src/re/thompson/tests.rs)
- [lib/src/scanner/blocks.rs](lib/src/scanner/blocks.rs)
- [lib/src/scanner/context.rs](lib/src/scanner/context.rs)
- [lib/src/scanner/matches.rs](lib/src/scanner/matches.rs)
- [lib/src/scanner/mod.rs](lib/src/scanner/mod.rs)
- [lib/src/scanner/tests.rs](lib/src/scanner/tests.rs)
- [lib/src/tests/mod.rs](lib/src/tests/mod.rs)
- [lib/src/tests/testdata/jumps.bin](lib/src/tests/testdata/jumps.bin)
- [lib/src/wasm/builder.rs](lib/src/wasm/builder.rs)
- [lib/src/wasm/mod.rs](lib/src/wasm/mod.rs)

</details>



The core engine is the foundational layer of YARA-X that handles the complete lifecycle of YARA rules from source code to execution. It encompasses three primary subsystems: parsing YARA source code into abstract syntax trees, compiling rules into optimized executable form, and scanning data for pattern matches using the compiled rules.

For information about specific file format modules and extensibility, see [Module System](#3). For details about user-facing interfaces and APIs, see [User Interfaces](#4).

## Architecture Overview

The core engine follows a pipeline architecture where YARA source code flows through distinct processing stages. Each stage transforms the data into a form more suitable for the next stage, ultimately producing executable rules that can efficiently scan data.

```mermaid
graph TD
    subgraph "Core Engine Pipeline"
        A["SourceCode"] --> B["Parser"]
        B --> C["AST"] 
        C --> D["Compiler"]
        D --> E["IR"]
        E --> F["WASM Code Generator"]
        F --> G["Rules"]
        G --> H["Scanner"]
        H --> I["ScanResults"]
    end
    
    subgraph "Key Data Structures"
        J["Pattern"]
        K["Expr"]
        L["PatternMatches"]
        M["ScanContext"]
    end
    
    D --> J
    E --> K
    H --> L
    H --> M
```

Sources: [lib/src/compiler/mod.rs:1-50](), [lib/src/scanner/mod.rs:1-40](), [lib/src/compiler/ir/mod.rs:1-30]()

## Component Architecture

The core engine consists of three main components that work together to process YARA rules and scan data. The `Compiler` manages the frontend and middle-end, while the `Scanner` handles the backend execution and pattern matching.

```mermaid
graph TB
    subgraph "Compiler Component"
        A["Compiler"] --> B["Parser"]
        A --> C["IR Builder"]
        A --> D["WasmModuleBuilder"]
        A --> E["PatternInRule"]
        
        B --> F["yara_x_parser::Parser"]
        C --> G["IR"]
        D --> H["walrus::Module"]
        E --> I["Pattern"]
    end
    
    subgraph "Scanner Component" 
        J["Scanner"] --> K["ScanContext"]
        J --> L["MatchTracker"]
        J --> M["WasmState"]
        
        K --> N["RuntimeObject"]
        L --> O["PatternMatches"]
        M --> P["wasm::runtime::Store"]
    end
    
    subgraph "Shared Data"
        Q["Rules"]
        R["StringPool[IdentId]"]
        S["BStringPool[LiteralId]"]
        T["StringPool[RegexId]"]
    end
    
    A --> Q
    Q --> J
    Q --> R
    Q --> S  
    Q --> T
```

Sources: [lib/src/compiler/mod.rs:211-230](), [lib/src/scanner/mod.rs:191-203](), [lib/src/compiler/rules.rs:52-158](), [lib/src/scanner/context.rs:94-170]()

## Subsystems

### Parser
The parser is responsible for converting YARA source code into an Abstract Syntax Tree (AST). It handles lexical analysis using a `logos`-based tokenizer and structural analysis through a recursive descent parser. It also performs error recovery to provide multiple diagnostics in a single pass.

For details, see [Parser](#2.1).

### Compiler
The `Compiler` struct is the main entry point for turning YARA rules into an executable format. It manages namespaces, symbol tables for variable resolution, and the transformation of AST nodes into an Intermediate Representation (IR). It also handles pattern atomization and builds the Aho-Corasick automaton used during scanning.

For details, see [Compiler](#2.2).

### Scanner
The `Scanner` executes the compiled rules against target data. It utilizes a WASM runtime to evaluate rule conditions and a pattern matching engine to find string occurrences. The scanner supports block-based scanning for large files and includes a heartbeat mechanism for timeouts.

For details, see [Scanner](#2.3).

### Regular Expression Engine
YARA-X includes a custom regular expression engine designed for high-performance scanning. It compiles regexes into a Thompson NFA and executes them using either a `PikeVM` for full feature support or a `FastVM` for optimized matching. It also performs atom extraction to allow the Aho-Corasick engine to pre-filter potential matches.

For details, see [Regular Expression Engine](#2.4).

### Intermediate Representation (IR)
The IR serves as a bridge between the high-level AST and the low-level WASM bytecode. During IR generation, the engine performs constant folding, type checking, and various optimizations like loop-invariant code motion (hoisting). The IR is represented as a tree of `Expr` nodes that carry semantic and type information.

For details, see [Intermediate Representation](#2.5).

## Data Flow: Compilation

The compilation process transforms YARA source code through multiple representations.

```mermaid
flowchart TD
    A["SourceCode"] --> B["Parser::into_ast"]
    B --> C["AST Nodes"]
    C --> D["ast2ir::rule_condition_from_ast"]
    D --> E["IR Tree"]
    E --> F["emit::emit_rule_condition"]
    F --> G["WASM Instructions"]
    G --> H["WasmModuleBuilder::build"]
    H --> I["wasm::runtime::Module"]
    
    C --> J["patterns_from_ast"]
    J --> K["Pattern Processing"]
    K --> L["Aho-Corasick Build"]
    
    E --> M["Constant Folding"]
    
    I --> P["Rules Struct"]
    L --> P
    M --> P
```

Sources: [lib/src/compiler/mod.rs:541-608](), [lib/src/compiler/ir/ast2ir.rs:55-86](), [lib/src/compiler/emit.rs:1-7](), [lib/src/compiler/rules.rs:52-100]()

## Data Flow: Scanning

The scanning process uses compiled `Rules` to search for patterns and evaluate rule conditions.

```mermaid
flowchart TD
    A["Scanner::scan"] --> B["ScanContext"]
    B --> C["Aho-Corasick Search"]
    C --> D["Match Confirmation"]
    D --> E["WASM execution (main)"]
    E --> F["rule_match callback"]
    F --> G["ScanResults"]
    
    H["Rules::ac"] --> C
    I["Rules::wasm_mod"] --> E
    
    C --> J["SubPatternAtom"]
    J --> K["MatchTracker"]
    K --> D
```

Sources: [lib/src/scanner/mod.rs:191-230](), [lib/src/scanner/context.rs:65-71](), [lib/src/wasm/mod.rs:8-16]()

## Key Data Structures

### Compiler Types

| Type | Purpose | Location |
|------|---------|----------|
| `Compiler` | Main compilation orchestrator | [lib/src/compiler/mod.rs:211]() |
| `SourceCode` | Input source code with origin tracking | [lib/src/compiler/mod.rs:110]() |
| `CompileContext` | State maintained during AST to IR conversion | [lib/src/compiler/context.rs:21]() |
| `PatternInRule` | Metadata for a pattern within a specific rule | [lib/src/compiler/ir/mod.rs:105]() |

### Scanner Types

| Type | Purpose | Location |
|------|---------|----------|
| `Scanner` | High-level API for scanning data | [lib/src/scanner/mod.rs:191]() |
| `ScanContext` | Per-scan state including WASM store and object handles | [lib/src/scanner/context.rs:94]() |
| `MatchTracker` | Tracks unconfirmed and confirmed pattern matches | [lib/src/scanner/context.rs:65]() |
| `WasmState` | Encapsulates WASM instance and memory access | [lib/src/scanner/context.rs:75]() |
| `Match` | Represents a single occurrence of a pattern | [lib/src/scanner/matches.rs:20]() |

### Shared Types

| Type | Purpose | Location |
|------|---------|----------|
| `Rules` | The final compiled output containing WASM and patterns | [lib/src/compiler/rules.rs:52]() |
| `RuleInfo` | Metadata about a compiled rule (name, namespace) | [lib/src/compiler/rules.rs:91]() |
| `WasmSymbols` | Set of walrus FunctionIds for WASM imports | [lib/src/wasm/builder.rs:12]() |

Sources: [lib/src/compiler/mod.rs:1-500](), [lib/src/scanner/mod.rs:1-300](), [lib/src/compiler/rules.rs:1-150]()

---

