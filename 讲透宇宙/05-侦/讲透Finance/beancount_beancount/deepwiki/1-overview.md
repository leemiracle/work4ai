<!-- source: DeepWiki mcp.deepwiki.com · repo beancount/beancount · page 1 Overview · fetched 2026-11-12 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.dir-locals.el](.dir-locals.el)
- [CHANGES](CHANGES)
- [COPYING](COPYING)
- [Makefile](Makefile)
- [README.rst](README.rst)
- [TODO](TODO)
- [beancount/__init__.py](beancount/__init__.py)
- [index.html](index.html)

</details>



## Purpose and Scope

This page provides a high-level introduction to Beancount and its architecture. It describes the system's purpose, major components, and how they interact to process double-entry accounting data from text files.

For installation procedures and dependencies, see [Installation and Setup](#1.1). For basic syntax and examples, see [Getting Started](#1.2). For information about the project's evolution and future direction, see [Version 3 and Project Evolution](#1.3).

**Sources:** [README.rst:18-24](), [beancount/__init__.py:1]()

## What is Beancount?

Beancount is a double-entry bookkeeping system implemented as a computer language. Users define financial transactions in plain text files (`.beancount` files) using a specialized syntax. The system reads these files, processes them through a pipeline of transformations, and generates various reports and outputs.

The core workflow is:
1. **Input**: Users write transactions in text files using Beancount syntax
2. **Parsing**: A high-performance C-based parser (Flex/Bison) converts text to data structures
3. **Processing**: Booking algorithms resolve lot matching, interpolation fills missing values, plugins transform entries
4. **Validation**: Balance assertions and other checks ensure data integrity
5. **Output**: Reports, web interface, SQL queries, or custom scripts access the processed data

**Sources:** [README.rst:18-24](), [index.html:38-43]()

## High-Level Architecture

The following diagram illustrates Beancount's layered architecture and primary data flow:

```mermaid
graph TB
    subgraph "Input Layer"
        TextFiles["Beancount Text Files<br/>(.beancount)"]
        CLI["Command-Line Tools<br/>bean-check, bean-query, etc."]
    end
    
    subgraph "Parsing Layer"
        Parser["C Parser Module<br/>beancount.parser._parser<br/>(lexer.l + grammar.y)"]
        Loader["loader.py<br/>load_file() function"]
        Cache["Pickle Cache<br/>(.beancount.pickle)"]
    end
    
    subgraph "Core Data Structures"
        DataTypes["data.py<br/>Transaction, Balance, Open,<br/>Close, Pad, Document, etc."]
        Amount["amount.py<br/>Amount(number, currency)"]
        Position["position.py<br/>Position(units, cost)"]
        Inventory["inventory.py<br/>Inventory class"]
    end
    
    subgraph "Processing Pipeline"
        Booking["booking.py<br/>booking_full.py<br/>book() function"]
        Interpolate["interpolate.py<br/>BalanceError handling"]
        Plugins["Plugin System<br/>PRE → USER → AUTO → POST"]
        Validation["Balance & Pad<br/>ops.balance, ops.pad"]
    end
    
    subgraph "Output Systems"
        Realization["realize() function<br/>Account tree generation"]
        PriceDB["prices.py<br/>build_price_map()"]
        Query["beancount.query<br/>SQL interface"]
        Reports["Custom scripts<br/>User code"]
    end
    
    TextFiles --> Parser
    CLI --> Loader
    Parser --> Loader
    Cache -.-> Loader
    Loader --> DataTypes
    DataTypes --> Booking
    Amount --> Position
    Position --> Inventory
    Inventory --> DataTypes
    Booking --> Interpolate
    Interpolate --> Plugins
    Plugins --> Validation
    Validation --> Realization
    Validation --> PriceDB
    Validation --> Query
    Validation --> Reports
```

**Sources:** [beancount/loader.py](), [beancount/parser/](), [beancount/core/data.py](), [beancount/ops/]()

## Core Subsystems

### Parser and Loader

The **parser** ([beancount/parser/]()) is a C extension built with Flex and Bison that tokenizes and parses Beancount text files into Python data structures. It handles include directives, option declarations, and all transaction syntax.

The **loader** ([beancount/loader.py]()) orchestrates the loading process: it invokes the parser, applies plugins, manages caching via pickle files, and returns a tuple of `(entries, errors, options_map)`. The primary entry point is the `load_file()` function.

For detailed information about parsing and loading, see [Parsing and Loading](#3).

**Sources:** [beancount/parser/](), [beancount/loader.py](), [TODO:3-23]()

### Core Data Model

The **core data model** ([beancount/core/]()) defines immutable data structures representing financial concepts:

- `Amount`: A decimal number with a currency ([beancount/core/amount.py]())
- `Position`: Units and their cost basis ([beancount/core/position.py]())
- `Inventory`: Collections of positions ([beancount/core/inventory.py]())
- Directives: Transaction, Open, Close, Balance, Pad, Document, Price, Event, Query, Note, Commodity, Custom ([beancount/core/data.py]())

All directives inherit from common base types and use named tuples for immutability. This ensures data integrity throughout the processing pipeline.

For comprehensive coverage of the data model, see [Core Data Model](#2).

**Sources:** [beancount/core/data.py](), [beancount/core/amount.py](), [beancount/core/position.py](), [beancount/core/inventory.py]()

### Booking System

The **booking system** ([beancount/parser/booking.py](), [beancount/parser/booking_full.py]()) resolves cost specifications into concrete costs and matches postings to inventory lots. Two algorithms exist:

- **SIMPLE**: Basic booking without lot matching (legacy)
- **FULL**: Complete lot matching with strategies (STRICT, FIFO, LIFO, HIFO)

The `book()` function in [beancount/parser/booking_full.py]() is the main entry point. It processes transactions with incomplete cost information (CostSpec) and resolves them against account inventory balances.

For details on booking algorithms and lot matching, see [Booking System](#3.2).

**Sources:** [beancount/parser/booking.py](), [beancount/parser/booking_full.py](), [TODO:40-42]()

### Interpolation and Validation

**Interpolation** ([beancount/parser/interpolate.py]()) automatically completes missing posting amounts and infers tolerances. When a transaction has postings that don't balance, the interpolation system fills in the missing amounts while respecting user-specified tolerances.

**Validation** ([beancount/ops/balance.py](), [beancount/ops/pad.py]()) checks balance assertions and generates padding entries. Balance directives assert account balances at specific dates, and Pad directives automatically insert transactions to reconcile differences.

See [Interpolation and Validation](#3.4) for detailed coverage.

**Sources:** [beancount/parser/interpolate.py](), [beancount/ops/balance.py](), [beancount/ops/pad.py]()

### Plugin Architecture

The **plugin system** ([beancount/plugins/]()) provides four extension points in the processing pipeline:

1. **PLUGINS_PRE**: Run before booking (e.g., document directive generation)
2. **User plugins**: Custom transformations specified in the ledger file
3. **PLUGINS_AUTO**: Convenience features (loaded via `plugin "auto"`)
4. **PLUGINS_POST**: Operations requiring complete booking (balance checks, padding)

Each plugin is a function accepting `(entries, options_map)` and returning `(new_entries, errors)`. Users activate plugins with `plugin "module.name"` directives in their ledger files.

For plugin architecture details and how to write plugins, see [Plugin Architecture](#4.2). For documentation of built-in plugins, see [Core Plugins](#4.3).

**Sources:** [beancount/plugins/](), [TODO:18-23]()

### Import Framework

The **import framework** ([beancount/ingest/]()) implements a three-stage process for importing financial data from external sources:

1. **Identify**: Match downloaded files to appropriate importers
2. **Extract**: Generate Beancount transactions from file contents
3. **File**: Organize imported files in a structured directory hierarchy

Users implement the `ImporterProtocol` interface with methods `identify()`, `extract()`, `file_account()`, and `file_name()`. The framework provides tools like CSV importers, PDF text extraction, and duplicate detection.

See [Data Import Framework](#4.1) for complete documentation.

**Sources:** [beancount/ingest/](), [TODO:745-869]()

### Prices and Valuation

The **price system** ([beancount/core/prices.py]()) maintains a database of commodity prices over time. The `build_price_map()` function constructs a mapping from `(currency, date)` to price entries. This supports:

- Historical price lookups
- Currency conversion
- Unrealized gains calculations
- Market value reporting

Price data comes from explicit Price directives and implicit prices on transactions.

For detailed price system documentation, see [Prices and Valuation](#5).

**Sources:** [beancount/core/prices.py](), [TODO:157]()

### Realization and Account Trees

The **realization system** ([beancount/core/realization.py]()) transforms flat lists of directives into hierarchical account trees. The `realize()` function processes entries chronologically and builds a tree where each node represents an account with its computed balance.

This tree structure supports:
- Balance sheets and income statements
- Hierarchical account rollups
- Period-based filtering
- Web interface navigation

See [Realization and Account Trees](#6) for details.

**Sources:** [beancount/core/realization.py]()

## Key File Locations and Entry Points

The following diagram maps major code modules to their responsibilities:

```mermaid
graph TB
    subgraph "Top-Level Structure"
        Init["beancount/__init__.py<br/>Package entry point<br/>Exposes public API"]
        API["beancount/api.py<br/>Public API definitions"]
    end
    
    subgraph "Core Package (beancount/core/)"
        Data["data.py<br/>Directive definitions<br/>Transaction, Open, Balance, etc."]
        Amount_Mod["amount.py<br/>Amount class<br/>Decimal + currency"]
        Position_Mod["position.py<br/>Position class<br/>Units + cost basis"]
        Inventory_Mod["inventory.py<br/>Inventory class<br/>Position collections"]
        Account_Mod["account.py<br/>Account name utilities<br/>Hierarchy functions"]
        Prices_Mod["prices.py<br/>Price database<br/>build_price_map()"]
        Realization_Mod["realization.py<br/>realize()<br/>Account tree builder"]
    end
    
    subgraph "Parser Package (beancount/parser/)"
        Parser_C["_parser.so<br/>C extension<br/>Compiled from lexer.l/grammar.y"]
        Booking_Mod["booking_full.py<br/>book() function<br/>Lot matching"]
        Interpolate_Mod["interpolate.py<br/>Auto-complete postings"]
        Options_Mod["options.py<br/>Configuration management"]
        Printer_Mod["printer.py<br/>Entry serialization"]
    end
    
    subgraph "Operations (beancount/ops/)"
        Balance_Mod["balance.py<br/>Balance validation"]
        Pad_Mod["pad.py<br/>Padding generation"]
        Summarize_Mod["summarize.py<br/>Period closing"]
    end
    
    subgraph "Loader (beancount/)"
        Loader_Mod["loader.py<br/>load_file()<br/>Main entry point"]
    end
    
    Init --> API
    Loader_Mod --> Parser_C
    Loader_Mod --> Booking_Mod
    Loader_Mod --> Interpolate_Mod
    Loader_Mod --> Options_Mod
    Booking_Mod --> Data
    Booking_Mod --> Inventory_Mod
    Data --> Amount_Mod
    Data --> Position_Mod
    Interpolate_Mod --> Data
    Realization_Mod --> Data
    Prices_Mod --> Data
```

**Key Entry Points:**

| Function | Location | Purpose |
|----------|----------|---------|
| `load_file()` | [beancount/loader.py]() | Load and process a Beancount file |
| `book()` | [beancount/parser/booking_full.py]() | Apply booking algorithm to entries |
| `realize()` | [beancount/core/realization.py]() | Build account tree from entries |
| `build_price_map()` | [beancount/core/prices.py]() | Construct price database |
| `parse_file()` | [beancount/parser/parser.py]() | Parse text file (wraps C parser) |

**Sources:** [beancount/__init__.py](), [beancount/loader.py](), [beancount/core/](), [beancount/parser/]()

## Processing Pipeline Details

The following diagram shows the detailed data flow from input to output:

```mermaid
graph LR
    subgraph "Stage 1: Parsing"
        Input["Text File<br/>example.beancount"]
        Lexer["Lexer<br/>(lexer.l)<br/>Tokenization"]
        Grammar["Grammar<br/>(grammar.y)<br/>Syntax tree"]
        RawEntries["Raw Entries<br/>List of directives"]
    end
    
    subgraph "Stage 2: Processing"
        Sort["Sort by date<br/>Chronological order"]
        Book["Booking<br/>book()<br/>Resolve CostSpec"]
        Interp["Interpolation<br/>Fill missing values"]
        PluginChain["Plugin Chain<br/>PRE → USER → AUTO → POST"]
    end
    
    subgraph "Stage 3: Validation"
        BalCheck["Balance Check<br/>balance.py"]
        PadInsert["Pad Insertion<br/>pad.py"]
    end
    
    subgraph "Stage 4: Output"
        Final["Final Entries<br/>Errors<br/>Options"]
    end
    
    Input --> Lexer
    Lexer --> Grammar
    Grammar --> RawEntries
    RawEntries --> Sort
    Sort --> Book
    Book --> Interp
    Interp --> PluginChain
    PluginChain --> BalCheck
    BalCheck --> PadInsert
    PadInsert --> Final
    
    Cache[("Pickle Cache<br/>.beancount.pickle")] -.-> RawEntries
    Cache -.-> Final
```

Each stage operates on a list of directive objects. The pipeline is functional: each transformation produces a new list of entries rather than mutating existing ones (with some exceptions during booking for performance).

**Sources:** [beancount/loader.py](), [beancount/parser/booking_full.py](), [beancount/parser/interpolate.py]()

## Command-Line Tools

Beancount provides several command-line utilities:

| Tool | Purpose | Documentation |
|------|---------|---------------|
| `bean-check` | Validate Beancount file syntax and balance assertions | [Validation and Diagnostic Tools](#8.2) |
| `bean-query` | SQL-like query interface for ledger data | [Utility Tools](#8.4) |
| `bean-format` | Format and align Beancount files | [Formatting and Printing](#8.1) |
| `bean-doctor` | Diagnostic utilities (context, linked) | [Validation and Diagnostic Tools](#8.2) |
| `bean-identify` | Identify importers for downloaded files | [Import Tools](#8.3) |
| `bean-extract` | Extract transactions from external sources | [Import Tools](#8.3) |
| `bean-file` | Organize imported files | [Import Tools](#8.3) |
| `bean-example` | Generate example ledger files | [Utility Tools](#8.4) |
| `bean-price` | Fetch commodity prices | [Utility Tools](#8.4) |

For a complete overview of all command-line tools, see [Command-line Tools](#8).

**Sources:** [beancount/scripts/](), [README.rst:29-31]()

## Version Information

Beancount has three major versions:

- **Version 3** (branches `v3` and `master`): Current stable version since June 2024. This is a cleaned-up version of v2 with many features moved to separate projects. The core is simpler and the FULL booking algorithm is now default. **Use this version.**

- **Version 2** (branch `v2`): Previous stable version (2013-2024), now in maintenance mode and effectively frozen. This branch contains all functionality including bean-web, bean-report, and other tools that have been extracted in v3.

- **Version 1** (branch `v1`): Original version (pre-2013), unmaintained. Do not use.

Additionally, a `cpp` branch exists containing experimental C++ rewrite work. This branch is not intended for production use but contains potentially salvageable components like proto schema definitions.

For detailed information about version strategy and future development, see [Version 3 and Project Evolution](#1.3).

**Sources:** [CHANGES:8-42](), [README.rst:59-79](), [TODO:3-23]()

## Configuration and Options

Beancount's behavior is controlled by options specified in the ledger file using `option` directives:

```
option "title" "My Ledger"
option "operating_currency" "USD"
option "booking_method" "FIFO"
```

The [beancount/parser/options.py]() module defines all available options, their types, default values, and validation rules. Options control:

- Booking algorithm selection (SIMPLE vs FULL)
- Default lot matching method (STRICT, FIFO, LIFO, HIFO)
- Tolerance specifications for balance checks
- Plugin processing mode
- Display precision and formatting
- Account name validation rules

For complete option documentation, see [Configuration and Options](#9).

**Sources:** [beancount/parser/options.py](), [TODO:18-23]()

## Development and Testing

Beancount uses:

- **Build System**: Meson with Ninja backend ([Makefile:19-22]())
- **Parser Generation**: Flex 2.6.4+ and Bison 3.0.5+
- **Testing**: pytest framework
- **CI/CD**: GitHub Actions with multi-platform testing (Ubuntu, Windows, macOS, Python 3.9-3.14)
- **Code Quality**: ruff (linting/formatting), mypy (type checking)

The [beancount/utils/test_utils.py]() module provides extensive testing utilities including temporary file management, output capture, and custom assertions.

For information about building, testing, and contributing, see [Developer Guide](#11).

**Sources:** [Makefile](), [beancount/utils/test_utils.py](), [TODO:383-388]()

## Repository Structure

```
beancount/
├── beancount/           # Main Python package
│   ├── __init__.py      # Package initialization
│   ├── api.py           # Public API exports
│   ├── loader.py        # File loading orchestration
│   ├── core/            # Core data structures
│   │   ├── data.py      # Directive definitions
│   │   ├── amount.py    # Amount class
│   │   ├── position.py  # Position class
│   │   └── inventory.py # Inventory class
│   ├── parser/          # Parsing and processing
│   │   ├── lexer.l      # Flex lexer specification
│   │   ├── grammar.y    # Bison grammar
│   │   ├── booking_full.py # Booking algorithm
│   │   └── interpolate.py  # Auto-completion
│   ├── ops/             # Operations (balance, pad, etc.)
│   ├── plugins/         # Plugin system and built-in plugins
│   ├── ingest/          # Import framework
│   ├── query/           # SQL query interface
│   ├── scripts/         # Command-line tools
│   └── utils/           # Utilities and test helpers
├── examples/            # Example ledger files
├── docs/                # Documentation (if present)
├── Makefile             # Build and development tasks
├── meson.build          # Build system configuration
├── README.rst           # Project README
├── TODO                 # Development priorities
└── CHANGES              # Version history
```

**Sources:** [beancount/](), [Makefile](), [README.rst]()

## Related Resources

- **Installation**: See [Installation and Setup](#1.1) for dependencies and build instructions
- **Basic Usage**: See [Getting Started](#1.2) for syntax introduction and simple examples
- **Data Model**: See [Core Data Model](#2) for detailed information on directives and data structures
- **Processing**: See [Parsing and Loading](#3) for the complete processing pipeline
- **Extensions**: See [Plugins and Extensions](#4) for customization and import framework
- **Querying**: See [Command-line Tools](#8) for available utilities
- **Contributing**: See [Developer Guide](#11) for build system and testing infrastructure

**Sources:** [README.rst](), [index.html]()

---

