# Page: Overview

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

# Page: Installation and Setup

# Installation and Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.dir-locals.el](.dir-locals.el)
- [.github/workflows/install.yaml](.github/workflows/install.yaml)
- [.github/workflows/linting.yaml](.github/workflows/linting.yaml)
- [.github/workflows/tests.yaml](.github/workflows/tests.yaml)
- [.github/workflows/wheels.yaml](.github/workflows/wheels.yaml)
- [COPYING](COPYING)
- [README.rst](README.rst)
- [beancount/core/amount_test.py](beancount/core/amount_test.py)
- [beancount/ops/summarize_test.py](beancount/ops/summarize_test.py)
- [experiments/docs/framedocs.py](experiments/docs/framedocs.py)
- [index.html](index.html)
- [meson.build](meson.build)
- [meson.options](meson.options)
- [tools/generate_unicode_category_regexps.py](tools/generate_unicode_category_regexps.py)

</details>



This document details the process for installing Beancount and setting up the environment required to run it. Beancount is a double-entry accounting system that works with plain text files, requiring specific dependencies and build tools for proper installation.

## System Requirements

Before installing Beancount, ensure your system meets these requirements:

- Python 3.9 or newer (supports up to Python 3.14)
- External dependencies: Bison 3.8.0+ and Flex 2.6.4+
- Build tools: `meson-python` and `ninja`

### Supported Platforms

Beancount can be installed on the following operating systems:

| Platform | Supported Architectures | Notes |
|----------|-------------------------|-------|
| Linux    | x86_64, aarch64         | Most distributions supported |
| macOS    | x86_64, arm64           | Requires Homebrew for dependencies |
| Windows  | AMD64, x86, ARM64       | Requires MSYS2 for dependencies |

Sources: [.github/workflows/tests.yaml:9-23](), [.github/workflows/wheels.yaml:20-34](), [meson.build:3-4]()

## Installation Methods

Beancount can be installed either from PyPI using pip or built from source code.

### Installation Flow

```mermaid
flowchart TD
    subgraph InstallMethods["Installation Methods"]
        pip["pip install beancount"]
        source["git clone + pip install"]
    end
    
    subgraph BuildProcess["Build Process via meson-python"]
        lexer["beancount/parser/lexer.l"]
        grammar["beancount/parser/grammar.y"]
        
        lexer --> flex_gen["flex generator"]
        grammar --> bison_gen["bison generator"]
        
        flex_gen --> lexer_c["lexer.c"]
        bison_gen --> grammar_c["grammar.c"]
        
        lexer_c --> parser_ext["_parser extension"]
        grammar_c --> parser_ext
        parser_c["beancount/parser/parser.c"] --> parser_ext
        decimal_c["beancount/parser/decimal.c"] --> parser_ext
        tokens_c["beancount/parser/tokens.c"] --> parser_ext
        
        parser_ext --> install_dir["beancount/parser/_parser.so"]
    end
    
    pip --> wheels["Pre-built Wheels<br/>(cibuildwheel)"]
    wheels --> complete["Installation Complete"]
    
    source --> deps["Install bison/flex"]
    deps --> meson_setup["meson-python build"]
    meson_setup --> BuildProcess
    install_dir --> complete
```

Sources: [meson.build:215-246](), [.github/workflows/wheels.yaml:53-73]()

## Installing from PyPI

The simplest way to install Beancount is using pip:

```bash
pip install beancount
```

This will download and install the appropriate pre-built wheel for your platform if available, or build from source if needed.

Sources: [.github/workflows/install.yaml:8-21]()

## Installing from Source

### Prerequisites

Different platforms require different setup procedures for the dependencies:

#### Dependency Requirements

| Dependency | Version Required | Purpose |
|------------|------------------|---------|
| Python | 3.9 - 3.14 | Core runtime |
| Bison | ≥ 3.8.0 | Grammar parser generation |
| Flex | ≥ 2.6.4 | Lexical scanner generation |
| meson-python | latest | Build backend (PEP 517) |
| ninja | latest | Build execution |

```mermaid
flowchart TB
    subgraph PlatformSetup["Platform-Specific Dependency Setup"]
        direction TB
        
        linux["Linux<br/>(Ubuntu/Debian)"]
        macos["macOS"]
        windows["Windows"]
        
        linux --> linux_install["Pre-built packages:<br/>apt-get install bison flex"]
        
        macos --> brew_install["Homebrew:<br/>brew install bison"]
        brew_install --> brew_path["Add to PATH:<br/>/opt/homebrew/opt/bison/bin"]
        
        windows --> msys2["MSYS2 required"]
        msys2 --> msys2_install["pacman -S bison flex"]
        msys2_install --> msys2_path["Add C:\\msys64\\usr\\bin to PATH"]
    end
    
    subgraph BuildInputs["Build System Inputs"]
        lexer_l["lexer.l"]
        grammar_y["grammar.y"]
        meson_build["meson.build"]
    end
    
    linux_install --> bison_exe["bison"]
    linux_install --> flex_exe["flex"]
    brew_path --> bison_exe
    msys2_path --> bison_exe
    msys2_path --> flex_exe
    
    bison_exe --> BuildInputs
    flex_exe --> BuildInputs
    meson_build --> mesonpy["meson-python"]
    mesonpy --> extension["_parser.so/.pyd"]
```

Sources: [.github/workflows/tests.yaml:31-43](), [.github/workflows/wheels.yaml:59-73](), [meson.build:3-4]()

### Linux Installation

#### Standard Installation (Recommended)

Install directly from PyPI. Pre-built wheels are available for x86_64 and aarch64:

```bash
pip install beancount
```

#### Development Installation from Source

1. Clone the repository:
   ```bash
   git clone https://github.com/beancount/beancount.git
   cd beancount
   ```

2. Install build dependencies:
   ```bash
   # On Ubuntu/Debian
   sudo apt-get install python3-dev bison flex
   
   # Install Python build tools
   pip install meson-python ninja pytest
   ```

3. Build and install in editable mode:
   ```bash
   pip install -v --no-build-isolation -Cbuild-dir=build -Csetup-args=-Dtests=enabled -e .
   ```

   The `-Csetup-args=-Dtests=enabled` option enables building the native test suite defined in [meson.build:265-276]().

4. Run tests to verify:
   ```bash
   pytest beancount
   meson test -C build/
   ```

Sources: [.github/workflows/tests.yaml:45-49](), [.github/workflows/install.yaml:8-21](), [meson.build:265-277]()

### macOS Installation

#### Standard Installation (Recommended)

Install directly from PyPI. Pre-built wheels are available for both Intel (x86_64) and Apple Silicon (arm64):

```bash
pip install beancount
```

#### Development Installation from Source

1. Install Homebrew (if not already installed):
   ```bash
   /bin/bash -c "$(curl -fsSL https://raw.githubusercontent.com/Homebrew/install/master/install.sh)"
   ```

2. Install bison via Homebrew:
   ```bash
   brew install bison
   ```

3. Add Homebrew's bison to your PATH (required, as macOS includes an older bison):
   ```bash
   # For Apple Silicon Macs
   echo 'export PATH="/opt/homebrew/opt/bison/bin:$PATH"' >> ~/.zshrc
   
   # For Intel Macs
   echo 'export PATH="/usr/local/opt/bison/bin:$PATH"' >> ~/.zshrc
   
   source ~/.zshrc
   ```

4. Clone and build:
   ```bash
   git clone https://github.com/beancount/beancount.git
   cd beancount
   pip install meson-python ninja pytest
   pip install -v --no-build-isolation -Cbuild-dir=build -Csetup-args=-Dtests=enabled -e .
   ```

5. Verify the installation:
   ```bash
   pytest beancount
   meson test -C build/
   ```

Sources: [.github/workflows/tests.yaml:40-43](), [.github/workflows/wheels.yaml:66-69](), [.github/workflows/wheels.yaml:25-28]()

### Windows Installation

#### Standard Installation (Recommended)

Install directly from PyPI. Pre-built wheels are available for AMD64, x86, and ARM64:

```bash
pip install beancount
```

#### Development Installation from Source

Building from source on Windows requires MSYS2 for bison and flex, and Microsoft Visual Studio for the C compiler:

1. Install MSYS2 from https://www.msys2.org/

2. Open an MSYS2 terminal and install bison/flex:
   ```bash
   pacman --noconfirm -S bison flex
   ```

3. Add MSYS2 bin directory to your system PATH:
   ```cmd
   set PATH=%PATH%;C:\msys64\usr\bin
   ```

4. Open a Visual Studio Developer Command Prompt (required for C compilation):
   - The build process expects `cl.exe` to be available
   - See [.github/workflows/tests.yaml:35-38]() and [.github/workflows/wheels.yaml:43-50]() for the CI setup

5. Install build tools:
   ```cmd
   pip install meson-python ninja pytest
   ```

6. Clone and build:
   ```cmd
   git clone https://github.com/beancount/beancount.git
   cd beancount
   pip install -v --no-build-isolation -Cbuild-dir=build -Csetup-args=-Dtests=enabled -e .
   ```

7. Verify:
   ```cmd
   pytest beancount
   meson test -C build\
   ```

**Note**: The meson build configuration automatically adds the `YY_NO_UNISTD_H` flag on Windows (see [meson.build:211-213]()) to handle platform differences in the generated lexer code.

Sources: [.github/workflows/tests.yaml:31-38](), [.github/workflows/wheels.yaml:43-73](), [meson.build:211-213]()

## Build System Architecture

Beancount uses a C-based parser for performance, built as a Python extension module. The build system is based on Meson and meson-python (PEP 517 compliant).

### Build Process Overview

```mermaid
graph TB
    subgraph SourceFiles["Source Files"]
        lexer_l["beancount/parser/lexer.l"]
        grammar_y["beancount/parser/grammar.y"]
        decimal_c["beancount/parser/decimal.c"]
        parser_c["beancount/parser/parser.c"]
        tokens_c["beancount/parser/tokens.c"]
    end
    
    subgraph Generators["Code Generators"]
        flex["flex generator<br/>(find_program)"]
        bison["bison generator<br/>(find_program)"]
    end
    
    subgraph Generated["Generated Code"]
        lexer_c["lexer.c + lexer.h"]
        grammar_c["grammar.c + grammar.h"]
    end
    
    subgraph ExtensionModule["Extension Module Build"]
        parser_ext["py.extension_module<br/>('_parser')"]
        install["Install to:<br/>beancount/parser/_parser.so"]
    end
    
    lexer_l --> flex
    grammar_y --> bison
    
    flex --> lexer_c
    bison --> grammar_c
    
    lexer_c --> parser_ext
    grammar_c --> parser_ext
    decimal_c --> parser_ext
    parser_c --> parser_ext
    tokens_c --> parser_ext
    
    parser_ext --> install
    
    meson_build["meson.build"] -.configures.-> flex
    meson_build -.configures.-> bison
    meson_build -.configures.-> parser_ext
```

### Key Build Configuration Details

The build is orchestrated by [meson.build](), which:

1. **Locates build tools** ([meson.build:3-4]()):
   ```python
   bison = find_program('bison', 'win_bison', version: '>=3.8.0')
   flex = find_program('flex', 'win_flex', version: '>=2.6.4')
   ```

2. **Generates parser code** ([meson.build:215-235]()):
   - Uses `flex_gen` generator to convert `lexer.l` → `lexer.c` + `lexer.h`
   - Uses `bison_gen` generator to convert `grammar.y` → `grammar.c` + `grammar.h`
   - Bison is invoked with `--report=itemset --verbose -Wall -Werror` flags

3. **Builds the extension module** ([meson.build:237-246]()):
   - Creates `_parser` extension module from:
     - `beancount/parser/decimal.c`
     - `beancount/parser/parser.c`
     - `beancount/parser/tokens.c`
     - Generated `lexer.c` and `grammar.c`
   - Installs to `beancount/parser/` subdirectory

4. **Computes parser source hash** ([meson.build:198-209]()):
   - The build system computes a hash of parser source files using `hashsrc.py`
   - This hash is embedded as `PARSER_SOURCE_HASH` macro in compiled code
   - Used for cache validation in the loader

5. **Platform-specific flags** ([meson.build:211-213]()):
   - On Windows, adds `-DYY_NO_UNISTD_H` to handle missing unistd.h

### Python Module Installation

The build also installs ([meson.build:8-99]()):
- All Python source files from `beancount/` subdirectories
- Source grammar files (`lexer.l`, `grammar.y`) for runtime hash checking
- Test files (when tests are enabled via `-Dtests=enabled`)

### In-Place Development Build

For development workflows, a custom target ([meson.build:251-263]()) supports building the extension in-place:

```bash
meson setup build
ninja -C build build_ext
```

This copies the built `_parser` module directly into the source tree for immediate use.

Sources: [meson.build:1-277](), [.github/workflows/wheels.yaml:59-73]()

## Verifying the Installation

After installation, verify that Beancount is correctly installed by testing the command-line tools:

```bash
bean-check --help
bean-doctor --help
bean-example --help
bean-format --help
```

Each command should display help information without errors.

### Testing the Parser Module

To verify the C extension module loaded correctly:

```python
python -c "from beancount.parser import parser; print('Parser module loaded successfully')"
```

### Running the Test Suite

If you installed from source with tests enabled, run the test suite:

```bash
# Python tests via pytest
pytest beancount

# Native C tests via meson
meson test -C build/
```

The native tests include a test executable for the tokens module ([meson.build:268-276]()).

Sources: [.github/workflows/install.yaml:17-21](), [.github/workflows/install.yaml:33-37](), [.github/workflows/tests.yaml:47-49](), [meson.build:265-277]()

## Version Information

Beancount has three major versions with distinct characteristics:

| Version | Branch | Status | Notes |
|---------|--------|--------|-------|
| Version 3 | v3 (= master) | **Current stable** | Released June 2024; core library only, tools split to separate projects |
| Version 2 | v2 | Frozen | Stable 2020-2024, now obsolete; included many bundled tools |
| Version 1 | v1 | Deprecated | Original implementation, development halted in 2013 |

**Important for v3 users**: Many tools that were bundled in v2 are now separate projects:
- **beangulp**: Import/ingest framework (formerly `beancount.ingest`)
- **beanquery**: SQL query tool (formerly `bean-query`)
- **beanprice**: Price fetching (formerly part of core)
- **beangrow**: Returns analysis tool
- **Fava**: Web interface (recommended over built-in `bean-web`)

Version 3 focuses on the core accounting engine: parsing, booking, validation, and the plugin system. Install additional tools as needed from their respective PyPI packages.

The master branch tracks v3 development. For details on v3 architectural changes, see [Version 3 and Project Evolution](#1.3).

Sources: [README.rst:59-78](), [index.html:69-84]()

## Troubleshooting Common Issues

### Build Tool Not Found

**Error**: `Program 'bison' not found` or `Program 'flex' not found`

**Solution**: Install the required build tools for your platform:
- **Linux**: `sudo apt-get install bison flex`
- **macOS**: `brew install bison` (and add to PATH)
- **Windows**: Install via MSYS2: `pacman -S bison flex`

The build requires Bison ≥ 3.8.0 and Flex ≥ 2.6.4 ([meson.build:3-4]()).

### Python Version Issues

**Error**: Python version compatibility errors

**Solution**: Beancount supports Python 3.9 through 3.14 ([.github/workflows/tests.yaml:17-23]()). Verify your Python version:

```bash
python --version  # Should show 3.9.x through 3.14.x
```

### C Compiler Not Available (Windows)

**Error**: `error: Microsoft Visual C++ 14.0 or greater is required`

**Solution**: On Windows, you need a C compiler:
1. Install Visual Studio with C++ build tools
2. Use the "Developer Command Prompt for VS" when building
3. The CI uses `msdevshell` action to set up the compiler environment ([.github/workflows/tests.yaml:35-38]())

### Parser Module Import Errors

**Error**: `ImportError: cannot import name '_parser'`

**Solution**: The C extension module failed to build or install. For development builds:

```bash
# Rebuild the extension in-place
cd beancount
meson setup build
ninja -C build build_ext
```

This uses the custom target defined in [meson.build:251-263]() to copy the built module into the source tree.

### PATH Issues on macOS

**Error**: Wrong version of bison being used (macOS ships with bison 2.3)

**Solution**: Homebrew's bison must be first in PATH:

```bash
which bison  # Should show /opt/homebrew/opt/bison/bin/bison or /usr/local/opt/bison/bin/bison
bison --version  # Should show 3.8.x or newer
```

Add to shell profile:
```bash
export PATH="/opt/homebrew/opt/bison/bin:$PATH"  # Apple Silicon
# or
export PATH="/usr/local/opt/bison/bin:$PATH"     # Intel
```

### Test Failures

If tests fail after installation, check:

1. **Parser hash mismatch**: The embedded parser source hash may be stale. Clean and rebuild:
   ```bash
   rm -rf build/
   pip install -v --no-build-isolation -Cbuild-dir=build -e .
   ```

2. **Missing test data**: Ensure you're running tests from the repository root directory.

Sources: [meson.build:3-4](), [meson.build:198-209](), [meson.build:251-263](), [.github/workflows/tests.yaml:17-23](), [.github/workflows/tests.yaml:35-43]()

## Next Steps

After successfully installing Beancount, you may want to learn about basic usage. For more information on getting started with Beancount, see [Getting Started](#1.2).

---

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.dir-locals.el](.dir-locals.el)
- [COPYING](COPYING)
- [README.rst](README.rst)
- [examples/README](examples/README)
- [examples/example.beancount](examples/example.beancount)
- [examples/simple/basic.beancount](examples/simple/basic.beancount)
- [examples/simple/starter.beancount](examples/simple/starter.beancount)
- [index.html](index.html)

</details>



This document introduces basic Beancount syntax and fundamental concepts for new users. Beancount is a double-entry accounting system that uses plain text files with the `.beancount` extension. For installation instructions, see page 1.1.

## What is Beancount?

Beancount is a double-entry bookkeeping system where financial transactions are recorded in plain text files. The system parses these files using a C-based parser (Flex/Bison lexer and grammar), validates the entries, and generates various reports.

**System Flow from Text to Reports**

```mermaid
flowchart LR
    Input["Text File<br/>example.beancount"]
    Parser["C Parser<br/>lexer.l + grammar.y"]
    Loader["loader.load_file()"]
    Entries["List of Directive objects<br/>Transaction, Open, Balance"]
    BookingInterp["Booking + Interpolation"]
    Validation["Balance Validation"]
    Output["Reports, Web UI, Queries"]
    
    Input --> Parser
    Parser --> Loader
    Loader --> Entries
    Entries --> BookingInterp
    BookingInterp --> Validation
    Validation --> Output
```

The parser converts text into Python data structures defined in `beancount.core.data`, including `Transaction`, `Open`, `Balance`, `Pad`, `Price`, and other directive types. Each directive is processed through booking, interpolation, and validation before being used for reports.

Sources: [README.rst:18-23](), [index.html:38-42]()

## File Format Basics

### File Extension and Encoding

Beancount files use the `.beancount` extension and should be UTF-8 encoded. The first line can optionally specify Emacs mode settings.

Sources: [examples/example.beancount:1-2](), [examples/simple/starter.beancount:1-2]()

### Comments

Lines starting with `;` are comments and are ignored by the parser:

```
;; This is a comment
; This is also a comment
```

Sources: [examples/example.beancount:1-4](), [examples/simple/starter.beancount:6-22]()

## Core Accounting Concepts

### Account Types and Hierarchy

Beancount requires accounts to start with one of five account types. The account name is hierarchical, with components separated by colons (`:`).

**Five Required Account Types**

| Account Type | Purpose | Balance Sign | Examples |
|--------------|---------|--------------|----------|
| `Assets` | Things you own | Positive | `Assets:US:BofA:Checking`, `Assets:Cash` |
| `Liabilities` | Things you owe | Negative | `Liabilities:CreditCard`, `Liabilities:Mortgage` |
| `Equity` | Net worth adjustments | Negative | `Equity:Opening-Balances` |
| `Income` | Money received | Negative | `Income:Salary`, `Income:Dividends` |
| `Expenses` | Money spent | Positive | `Expenses:Food:Restaurant`, `Expenses:Home:Rent` |

**Account Hierarchy Example**

```mermaid
graph TD
    Root["Account Namespace"]
    
    Root --> Assets["Assets"]
    Root --> Liabilities["Liabilities"]
    Root --> Equity["Equity"]
    Root --> Income["Income"]
    Root --> Expenses["Expenses"]
    
    Assets --> AssetCountry["Assets:US"]
    AssetCountry --> BofA["Assets:US:BofA"]
    BofA --> Checking["Assets:US:BofA:Checking"]
    BofA --> Savings["Assets:US:BofA:Savings"]
    
    Expenses --> ExpenseHome["Expenses:Home"]
    ExpenseHome --> Rent["Expenses:Home:Rent"]
    ExpenseHome --> Electric["Expenses:Home:Electricity"]
```

The parser validates that all account names start with one of these five types. The remaining components are arbitrary and user-defined.

Sources: [examples/example.beancount:71-76](), [examples/simple/starter.beancount:29-50](), [examples/simple/basic.beancount:44-49]()

### Transaction Directive Structure

A `Transaction` directive is parsed into a Python `Transaction` object (defined in `beancount.core.data`). The syntax is:

```
YYYY-MM-DD <flag> "<payee>" "<narration>"
  <account>  <amount> <currency>
  <account>  <amount> <currency>
  ...
```

**Transaction Components**

```mermaid
graph TD
    TxnLine["Transaction Line:<br/>2013-01-06 * 'RiverBank Properties' 'Paying the rent'"]
    
    TxnLine --> Date["date: datetime.date<br/>2013-01-06"]
    TxnLine --> Flag["flag: str<br/>'*' or '!'"]
    TxnLine --> Payee["payee: Optional[str]<br/>'RiverBank Properties'"]
    TxnLine --> Narration["narration: str<br/>'Paying the rent'"]
    
    Postings["Postings: List[Posting]"]
    Post1["Posting 1:<br/>Assets:US:BofA:Checking<br/>-2400.00 USD"]
    Post2["Posting 2:<br/>Expenses:Home:Rent<br/>2400.00 USD"]
    
    TxnLine --> Postings
    Postings --> Post1
    Postings --> Post2
```

**Flag Values**
- `*`: Cleared/completed transaction
- `!`: Pending/uncleared transaction

**Posting Structure**

Each posting (represented by the `Posting` class) contains:
- `account`: Account name string
- `units`: `Amount` object (number + currency)
- `cost`: Optional `CostSpec` (for purchases with cost basis)
- `price`: Optional `Amount` (for price conversion)

Sources: [examples/example.beancount:78-80](), [examples/example.beancount:88-90](), [examples/simple/basic.beancount:172-178]()

## Creating Your First Beancount File

### Basic File Structure

A Beancount file typically contains directives in chronological order, though order is not strictly required. Common structure:

1. **Options**: Global configuration via `option` directives
2. **Commodity declarations**: Define currencies and commodities  
3. **Account opening**: `open` directives for each account
4. **Transactions and other directives**: The accounting data

**Directive Types Parsed by Beancount**

| Directive | Purpose | Example |
|-----------|---------|---------|
| `option` | Configuration settings | `option "operating_currency" "USD"` |
| `open` | Declare an account | `open Assets:Checking USD` |
| `close` | Close an account | `close Assets:OldBank:Checking` |
| `commodity` | Define currency/commodity | `commodity USD` |
| `txn` (or `*`/`!`) | Record transaction | `2023-01-15 * "Payee" "Description"` |
| `balance` | Assert account balance | `balance Assets:Checking 1000.00 USD` |
| `pad` | Auto-calculate balance | `pad Assets:Checking Equity:Opening-Balances` |
| `price` | Record market price | `price USD 1.25 CAD` |
| `event` | Track events/metadata | `event "location" "New York"` |
| `note` | Add notes to account | `note Assets:Checking "Account note"` |
| `document` | Link documents | `document Assets:Checking "path/to/statement.pdf"` |

Sources: [examples/example.beancount:5-8](), [examples/simple/starter.beancount:52-59]()

### Step 1: Define Options

The `option` directive configures global behavior. Common options:

```
option "title" "My Personal Finances"
option "operating_currency" "USD"
```

You can see all available options with `bean-doctor list_options`.

Sources: [examples/example.beancount:7-8](), [examples/simple/starter.beancount:56-59](), [examples/simple/basic.beancount:22-24]()

### Step 1b: Declare Commodities (Optional)

The `commodity` directive declares currencies and investment commodities. This is optional but allows you to add metadata:

```
1792-01-01 commodity USD
  name: "US Dollar"
  export: "CASH"

2004-01-20 commodity ITOT
  name: "iShares Core S&P Total U.S. Stock Market ETF"
  export: "NYSEARCA:ITOT"
```

Sources: [examples/example.beancount:15-38]()

### Step 2: Declare Accounts with `open`

The `open` directive declares an account and optionally constrains the commodities it can hold:

```
2023-01-01 open Assets:US:BofA:Checking    USD
2023-01-01 open Assets:US:BofA:Savings     USD
2023-01-01 open Expenses:Home:Rent
2023-01-01 open Income:Salary:EmployerName
2023-01-01 open Equity:Opening-Balances
```

**Syntax**: `YYYY-MM-DD open Account [Commodity1, Commodity2, ...]`

The commodity constraint is optional. If specified, the booking system will reject postings with other commodities to that account.

You can also add metadata to account declarations:

```
2013-01-01 open Assets:US:BofA
  address: "123 America Street, LargeTown, USA"
  institution: "Bank of America"
  phone: "+1.012.345.6789"
```

Sources: [examples/example.beancount:71-76](), [examples/simple/starter.beancount:107](), [examples/simple/basic.beancount:53-61]()

### Step 3: Record Opening Balances

There are two ways to establish opening balances:

**Method 1: Explicit Transaction**

```
2013-01-01 * "Opening Balance for checking account"
  Assets:US:BofA:Checking          3219.17 USD
  Equity:Opening-Balances         -3219.17 USD
```

**Method 2: Pad Directive + Balance Assertion**

The `pad` directive automatically inserts a transaction to make the balance assertion true:

```
2013-01-01 pad Assets:US:BofA:Checking Equity:Opening-Balances
2013-01-02 balance Assets:US:BofA:Checking 3219.17 USD
```

The system will automatically generate an opening balance transaction dated on the pad date to achieve the asserted balance. This is processed during the loading phase by `beancount.ops.pad`.

Sources: [examples/example.beancount:78-82](), [examples/simple/starter.beancount:112-118](), [examples/simple/basic.beancount:150-155]()

## Recording Common Transactions

### Basic Income Transaction

Income accounts have negative balances (credit accounts). When you receive income, you debit an asset and credit income:

```
2013-02-07 * "Payroll Deposit - February"
  Assets:US:BofA:Checking      2550.00 USD
  Income:US:Employer:Salary   -2550.00 USD
```

Sources: [examples/example.beancount:1016-1018]()

### Basic Expense Transaction

Expense accounts have positive balances (debit accounts). When you spend money:

```
2013-01-09 * "EDISON POWER" ""
  Assets:US:BofA:Checking      -65.00 USD
  Expenses:Home:Electricity     65.00 USD
```

Sources: [examples/example.beancount:92-94]()

### Implicit Amounts

You can omit one posting amount and Beancount will infer it automatically (interpolation):

```
2013-01-06 * "RiverBank Properties" "Paying the rent"
  Assets:US:BofA:Checking    -2400.00 USD
  Expenses:Home:Rent          2400.00 USD
```

Or more commonly, omit the balancing posting:

```
2013-01-09 * "EDISON POWER" ""
  Assets:US:BofA:Checking      -65.00 USD
  Expenses:Home:Electricity
```

The interpolation system (in `beancount.core.interpolate`) automatically fills in the missing 65.00 USD.

Sources: [examples/example.beancount:88-90](), [examples/simple/basic.beancount:159-161]()

### Credit Card Transactions

Recording a purchase on credit card:

```
2014-03-17 * "SPROUT GELATO" ""
  Liabilities:US:Amex:BlueCash    -6.20 USD
  Expenses:Food:Restaurant         6.20 USD
```

Paying the credit card bill:

```
2014-03-28 * "Paying off credit card"
  Liabilities:US:Amex:BlueCash   1500.00 USD
  Assets:US:BofA:Checking       -1500.00 USD
```

Sources: [examples/example.beancount:918-920](), [examples/example.beancount:930-932]()

### Bank Fees

```
2013-01-04 * "BANK FEES" "Monthly bank fee"
  Assets:US:BofA:Checking        -4.00 USD
  Expenses:Financial:Fees         4.00 USD
```

Sources: [examples/example.beancount:84-86]()

### Cash Withdrawals

```
2013-08-18 * "ATM withdrawal"
  Assets:US:BofA:Checking    -500.00 USD
  Assets:Cash                 500.00 USD
```

Sources: [examples/simple/basic.beancount:197-199]()

### Transfers Between Accounts

```
2013-08-16 * "Transferring accumulated savings to other account"
  Assets:US:BofA:Checking    -3000 USD
  Assets:US:ETrade:Cash       3000 USD
```

Sources: [examples/example.beancount:252-254]()

## Balance Assertions and Validation

### Balance Directive

The `balance` directive asserts that an account has a specific balance on a date. The validation happens after all transactions are processed:

```
2013-01-23 balance Assets:US:BofA:Checking 3202.49 USD
```

**Validation Process**

```mermaid
flowchart TD
    LoadEntries["Load all entries<br/>from file"]
    SortByDate["Sort entries<br/>chronologically"]
    BookingInterp["Apply booking<br/>and interpolation"]
    ComputeBal["Compute account<br/>balances"]
    CheckAssert["Check balance assertions"]
    GenerateError["Generate error if<br/>balance doesn't match"]
    
    LoadEntries --> SortByDate
    SortByDate --> BookingInterp
    BookingInterp --> ComputeBal
    ComputeBal --> CheckAssert
    CheckAssert -->|"Mismatch"| GenerateError
    CheckAssert -->|"Match"| Success["Continue"]
```

If the computed balance doesn't match the assertion, Beancount generates an error. This is handled by `beancount.ops.balance` during the validation phase.

**Checking Multiple Commodities**

You can assert balances for each commodity in an account:

```
2008-03-01 balance Assets:UTrade:Account     40138.45 USD
2008-03-01 balance Assets:UTrade:Account:EWJ      100 EWJ
```

Sources: [examples/example.beancount:82](), [examples/example.beancount:104](), [examples/simple/basic.beancount:155](), [examples/simple/basic.beancount:438-440]()

## Understanding Double-Entry Bookkeeping

### Transaction Balance Rule

Every transaction must balance to zero. The sum of all posting amounts must equal zero:

```
2013-01-06 * "RiverBank Properties" "Paying the rent"
  Assets:US:BofA:Checking    -2400.00 USD   ; Debit (decrease asset)
  Expenses:Home:Rent          2400.00 USD   ; Credit (increase expense)
  ; Sum: -2400 + 2400 = 0 ✓
```

**Money Flow Visualization**

```mermaid
flowchart LR
    subgraph Salary["Income Transaction:<br/>Receive Salary"]
        IncSalary["Income:Salary<br/>(Credit: -2550 USD)"]
        AssetCheck1["Assets:Checking<br/>(Debit: +2550 USD)"]
        IncSalary -->|"2550 USD"| AssetCheck1
    end
    
    subgraph Expense["Expense Transaction:<br/>Pay Rent"]
        AssetCheck2["Assets:Checking<br/>(Credit: -2400 USD)"]
        ExpRent["Expenses:Rent<br/>(Debit: +2400 USD)"]
        AssetCheck2 -->|"2400 USD"| ExpRent
    end
    
    subgraph CreditCard["Credit Card:<br/>Purchase and Payment"]
        ExpFood["Expenses:Restaurant<br/>(Debit: +6.20 USD)"]
        LiabCC1["Liabilities:CreditCard<br/>(Credit: -6.20 USD)"]
        LiabCC2["Liabilities:CreditCard<br/>(Debit: +1500 USD)"]
        AssetCheck3["Assets:Checking<br/>(Credit: -1500 USD)"]
        
        ExpFood -->|"6.20 USD"| LiabCC1
        AssetCheck3 -->|"1500 USD"| LiabCC2
    end
```

Sources: [examples/example.beancount:88-90](), [examples/example.beancount:918-920](), [examples/example.beancount:930-932]()

## Organizing Your Chart of Accounts

### Typical Account Structure

A comprehensive chart of accounts includes all areas of your financial life. Here's a recommended structure:

**Asset Accounts**
```
Assets:US:BofA:Checking          ; Bank checking account
Assets:US:BofA:Savings           ; Bank savings account
Assets:US:ETrade:Cash            ; Brokerage cash account
Assets:US:ETrade:Investment:AAPL ; Individual stock positions
Assets:Cash                      ; Physical cash
Assets:AccountsReceivable        ; Money owed to you
```

**Liability Accounts**
```
Liabilities:US:BofABank:Mortgage:Loan    ; Mortgage loan
Liabilities:US:Amex:BlueCash             ; Credit card
Liabilities:AccountsPayable              ; Money you owe
```

**Equity Accounts**
```
Equity:Opening-Balances          ; For initial balances
```

**Income Accounts**
```
Income:US:Employer:Salary        ; Salary income
Income:Interest:Checking         ; Interest from bank accounts
Income:Dividends                 ; Investment dividends
Income:Capital-Gains             ; Capital gains from sales
```

**Expense Accounts**
```
Expenses:Home:Rent               ; Housing rent
Expenses:Home:Electricity        ; Utilities
Expenses:Food:Restaurant         ; Dining out
Expenses:Food:Grocery            ; Groceries
Expenses:Home:Phone              ; Phone bill
Expenses:Home:Internet           ; Internet bill
Expenses:Financial:Fees          ; Bank fees
Expenses:Financial:Commissions   ; Trading commissions
```

**Account Naming Conventions**

The examples use a hierarchy: `Type:Country:Institution:Account`. This is optional but recommended:
- **Type**: Required (`Assets`, `Liabilities`, etc.)
- **Country**: Useful for international finances (e.g., `US`, `CA`)
- **Institution**: Bank or company name (e.g., `BofA`, `Amex`)
- **Account**: Specific account or sub-category

Sources: [examples/example.beancount:71-76](), [examples/simple/starter.beancount:89-158](), [examples/simple/basic.beancount:52-116]()

## Next Steps

Once you've created your basic Beancount file, you can:

1. Validate it using the `bean-check` command
2. Generate reports using the `bean-report` command
3. View your data through the web interface with `bean-web`
4. Explore more complex features like price tracking, investment handling, and importing from external sources

For more information on these topics, see other sections of this wiki such as [Command-line Tools](#7).

Sources: [examples/README:7-8]()

---

# Page: Version 3 and Project Evolution

# Version 3 and Project Evolution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.dir-locals.el](.dir-locals.el)
- [CHANGES](CHANGES)
- [COPYING](COPYING)
- [Makefile](Makefile)
- [README.rst](README.rst)
- [TODO](TODO)
- [index.html](index.html)

</details>



## Purpose and Scope

This document explains Beancount's version strategy, branch management, and the evolution from Version 2 to Version 3. It covers the architectural changes in V3, the experimental C++ rewrite branch, potential future directions including Rust, and the sub-project ecosystem that emerged from the V3 reorganization.

For information about installing Beancount, see [Installation and Setup](#1.1). For details on the build system and CI/CD infrastructure that supports these versions, see [Build System and CI/CD](#11.2).

---

## Version History and Branch Strategy

Beancount has evolved through three major versions, each representing a significant architectural milestone.

### The Three Versions

| Version | Branch | Status | Description |
|---------|--------|--------|-------------|
| **Version 1** | `v1` | Obsolete (frozen 2013) | Original implementation, Ledger-compatible design |
| **Version 2** | `v2` | Maintenance-only (frozen 2024) | Complete rewrite with new grammar and constraints |
| **Version 3** | `v3`/`master` | Current stable (June 2024+) | Trimmed core, sub-projects separated |
| **C++ Experiments** | `cpp` | Experimental | C++ rewrite prototypes, proto schema work |

Sources: [README.rst:59-78](), [CHANGES:8-42](), [index.html:69-84]()

### Branch Management Strategy

```mermaid
graph TB
    v1["v1 Branch<br/>(2007-2013)<br/>Obsolete"]
    v2["v2 Branch<br/>(2013-2024)<br/>Frozen/Maintenance"]
    cpp["cpp Branch<br/>(Experimental)<br/>C++ Rewrite + Bazel"]
    v3["v3 Branch<br/>(June 2024+)<br/>Official Release"]
    master["master Branch<br/>Tracks v3"]
    
    v1 -->|"Complete rewrite"| v2
    v2 -->|"Architecture evolution"| v3
    v2 -.->|"Experimental fork"| cpp
    cpp -.->|"Salvage proto schema<br/>Salvage reFlex parser"| v3
    v3 <-->|"Synchronized"| master
    
    pypi["PyPI Releases<br/>beancount 3.x"]
    v3 --> pypi
    
    subprojects["Sub-projects<br/>beangulp, beanquery<br/>beanprice, beangrow"]
    v3 --> subprojects
```

**Branch Strategy Decision (2024-06-16)**

The current branch structure was established to address confusion about versioning and to provide a clear path forward:

- **`v2`**: Remains frozen except for critical bug fixes. The default response to patches is "move that to v3"
- **`cpp`**: Contains the previous master branch's C++ and Bazel build experiments. C++ rewrite work continues here if needed, with potential future Rust migration
- **`v3`**: The new official release branch, containing v2's Python codebase minus the C++ experiments
- **`master`**: Tracks v3 for active development (purpose may evolve)

Sources: [CHANGES:8-42](), [TODO:3-23]()

---

## V3 Release and Major Changes

Version 3 represents a philosophy shift toward a **minimal core** with **extensible plugins** and **independent sub-projects**.

### Core Changes from V2 to V3

```mermaid
graph LR
    subgraph "Version 2 (Monolithic)"
        v2core["beancount Core<br/>Parser, Loader, Data<br/>Booking, Interpolation"]
        v2web["bean-web<br/>Web Interface"]
        v2report["bean-report<br/>Report Generation"]
        v2ingest["Ingest Framework"]
        v2query["bean-query<br/>SQL Interface"]
        v2price["Price Fetching"]
        v2returns["Returns Analysis"]
    end
    
    subgraph "Version 3 (Modular)"
        v3core["beancount Core<br/>Minimal Parser/Loader<br/>Data Structures<br/>Plugin Architecture"]
        
        beangulp["beangulp<br/>PyPI Package<br/>Import Framework"]
        beanquery["beanquery<br/>PyPI Package<br/>SQL Queries"]
        beanprice["beanprice<br/>PyPI Package<br/>Price Fetching"]
        beangrow["beangrow<br/>PyPI Package<br/>Returns Analysis"]
        fava["Fava<br/>(External)<br/>Web Interface"]
        
        v3core --> beangulp
        v3core --> beanquery
        v3core --> beanprice
        v3core --> beangrow
        v3core -.-> fava
    end
    
    v2core --> v3core
    v2web -.->|"Removed"| fava
    v2report -.->|"Removed<br/>Use bean-query"| beanquery
    v2ingest --> beangulp
    v2query --> beanquery
    v2price --> beanprice
    v2returns --> beangrow
```

**Key Removals in V3:**

1. **bean-web and bean-bake removed**: Users should use Fava as the modern web interface
2. **bean-report removed**: Replaced by bean-query capabilities and external tools
3. **Reporting infrastructure removed**: The `beancount.reports` and `beancount.web` modules were eliminated

Sources: [CHANGES:202-218](), [CHANGES:31-38](), [README.rst:64-78]()

### Sub-Project Ecosystem

V3 normalized versioning by publishing separate PyPI packages:

| Package | Purpose | PyPI URL |
|---------|---------|----------|
| `beancount` | Core parser, data structures, plugins | https://pypi.org/project/beancount/ |
| `beangulp` | Import/ingest framework | https://pypi.org/project/beangulp/ |
| `beanquery` | SQL query interface | https://pypi.org/project/beanquery/ |
| `beanprice` | Price fetching from sources | https://pypi.org/project/beanprice/ |
| `beangrow` | Investment returns analysis | https://pypi.org/project/beangrow/ |
| `beancount2ledger` | Ledger format converter | https://pypi.org/project/beancount2ledger/ |

Sources: [CHANGES:31-38]()

---

## Architectural Goals for V3

Version 3 pursues several long-term architectural objectives documented in the TODO file.

### Plugin Migration Strategy

A central V3 goal is migrating features from the core into plugins for better modularity:

```mermaid
graph TB
    subgraph "V2 Architecture"
        v2loader["Loader<br/>(beancount.loader)"]
        v2booking["Booking<br/>(Core)"]
        v2balance["Balance Checks<br/>(Core)"]
        v2pad["Pad Processing<br/>(Core)"]
        v2doc["Document Finding<br/>(Core)"]
        
        v2loader --> v2booking
        v2booking --> v2balance
        v2balance --> v2pad
        v2pad --> v2doc
    end
    
    subgraph "V3 Architecture"
        v3loader["Loader<br/>(beancount.loader)"]
        v3booking["Booking<br/>(Core)"]
        v3plugins["Plugin Chain"]
        
        balance_plugin["beancount.ops.balance<br/>(PLUGINS_POST)"]
        pad_plugin["beancount.ops.pad<br/>(PLUGINS_POST)"]
        doc_plugin["beancount.ops.documents<br/>(PLUGINS_PRE)"]
        user_plugins["User Plugins<br/>(Custom)"]
        
        v3loader --> v3booking
        v3booking --> v3plugins
        v3plugins --> doc_plugin
        doc_plugin --> user_plugins
        user_plugins --> pad_plugin
        pad_plugin --> balance_plugin
    end
    
    v2balance -.->|"Migrate"| balance_plugin
    v2pad -.->|"Migrate"| pad_plugin
    v2doc -.->|"Migrate"| doc_plugin
```

**Features to Migrate:**

- **Document Directives** → Plugin that auto-generates Document directives from files
- **Balance Directives** → Plugin for balance assertion checking
- **Pad Directives** → Plugin for automatic padding entries
- **Open/Close Directives** → Potentially optional plugin (allow auto-creation without strict requirements)

Sources: [TODO:591-714]()

### plugin_processing_mode Option

The `plugin_processing_mode` option will provide preset plugin configurations:

```mermaid
graph LR
    option["plugin_processing_mode<br/>in options.py"]
    
    default["DEFAULT<br/>Basic plugins only"]
    pedantic["PEDANTIC<br/>All validation plugins<br/>(V3 target default)"]
    auto["AUTO<br/>Convenience features"]
    custom["CUSTOM<br/>User-defined"]
    
    option --> default
    option --> pedantic
    option --> auto
    option --> custom
    
    pedantic --> docs["Document checks"]
    pedantic --> balance["Balance assertions"]
    pedantic --> open["Open/Close validation"]
    pedantic --> commodity["Commodity checks"]
```

**Current Status:**

The TODO file indicates making `PEDANTIC` the default for V3:
> "TODO(blais): Make the default include all the core plugins, as PEDANTIC. Let that be the default. Make DEFAULT some other name. V3 should include all the pedantry by default."

Sources: [TODO:18-22]()

### Booking Algorithm Refinements

V3 aims to make the `FULL` booking algorithm the default, providing more sophisticated lot matching:

| Algorithm | Description | V2 Status | V3 Target |
|-----------|-------------|-----------|-----------|
| `SIMPLE` | Basic cost basis tracking | Default | Deprecated |
| `FULL` | Complete lot matching with strategies | Available | **Default** |

The FULL booking algorithm supports multiple lot matching strategies (STRICT, FIFO, LIFO, HIFO) and provides more accurate cost basis calculations.

Sources: [TODO:3-23](), See [Booking System](#3.2) for implementation details

---

## Experimental C++ Branch

The `cpp` branch contains experimental work on rewriting performance-critical components in C++.

### Branch Purpose and Status

```mermaid
graph TB
    cpp["cpp Branch<br/>Experimental C++ Rewrite"]
    
    bazel["Bazel Build System<br/>Multi-language support"]
    proto["Proto Schema<br/>Language-agnostic<br/>data structures"]
    reflex["reFlex Scanner<br/>C++ lexer"]
    parser["C++ Parser<br/>Performance-critical"]
    
    cpp --> bazel
    cpp --> proto
    cpp --> reflex
    cpp --> parser
    
    salvage["Salvageable Artifacts"]
    proto -.->|"Document & preserve"| salvage
    reflex -.->|"May be useful"| salvage
    
    future["Future Languages?"]
    rust["Rust<br/>Consideration"]
    salvage -.-> rust
    future --> rust
```

**Key Components in cpp Branch:**

1. **Bazel Build**: Multi-language build system replacing Meson for C++ components
2. **Proto Schema**: Well-documented schema distinguishing pre/post interpolation states
3. **reFlex Scanner**: Modern C++ lexer using reFlex library
4. **C++ Parser**: Performance-optimized parser implementation

Sources: [CHANGES:16-21](), [TODO:3-23]()

### Proto Schema Design

The proto schema work is considered valuable regardless of C++ adoption:

- **Language-Agnostic**: Defines data structures independent of Python
- **Pre/Post Interpolation**: Explicitly distinguishes between parsed entries and fully-interpolated entries
- **Well-Documented**: Clear specifications for all directive types

**Potential Use:**
- Rust implementation
- Alternative language bindings
- API versioning and stability

Sources: [CHANGES:19-20](), [TODO:3-10]()

### Build System Artifacts

The cpp branch uses Bazel, while v3 continues with Meson:

| Branch | Build System | Primary Language |
|--------|-------------|------------------|
| v2, v3 | Meson + Ninja | Python + C extensions |
| cpp | Bazel | C++ + Python |

Sources: [Makefile:19-22](), [CHANGES:16-17]()

---

## Future Direction

### Rust Consideration

The TODO file and CHANGES mention Rust as a potential future direction:

```mermaid
graph TB
    current["Current State<br/>Python + C Extensions"]
    
    cpp["cpp Branch<br/>C++ Experiments"]
    rust["Potential Rust Branch<br/>Future"]
    
    artifacts["Salvageable Artifacts<br/>Proto Schema<br/>reFlex Parser Ideas"]
    
    current --> cpp
    cpp -.->|"Manual salvage"| artifacts
    artifacts -.->|"Potential migration"| rust
    
    reasons["Rust Benefits<br/>Memory safety<br/>Modern tooling<br/>Performance<br/>Better C integration"]
    rust -.-> reasons
```

**Considerations for Rust:**

- Modern systems programming language with safety guarantees
- Better tooling than C++ for memory management
- Potential to rewrite parser and booking algorithms
- Could leverage proto schema from cpp branch

Sources: [CHANGES:18](), [TODO:3-23]()

### Continued V3 Evolution

Current development priorities from TODO file:

1. **Display Context Improvements**: Complete review of precision rendering across all modules
2. **Plugin System Maturation**: Continue migrating core features to plugins
3. **API Cleanup**: Reduce dependencies and simplify core APIs
4. **Documentation**: Complete pending cookbook entries and API documentation

Sources: [TODO:484-590](), [TODO:591-714]()

---

## Migration Guide from V2 to V3

### Breaking Changes

**Removed Components:**

1. **bean-web**: Use Fava (https://github.com/beancount/fava)
2. **bean-report**: Use bean-query or custom scripts
3. **beancount.reports module**: Extract data using core APIs
4. **beancount.web module**: Removed entirely

**Import Path Changes:**

```
V2: from beancount.scripts import bake
V3: No longer available (removed)

V2: from beancount.reports import holdings
V3: Use beancount.core APIs directly

V2: from beancount.web import scrape
V3: from beancount.utils import scrape
```

Sources: [CHANGES:202-218]()

### Installing Sub-Projects

```bash
# V2: Everything in one package
pip install beancount==2.3.6

# V3: Core + optional sub-projects
pip install beancount  # Core only
pip install beangulp   # If you need import functionality
pip install beanquery  # If you need SQL queries
pip install beanprice  # If you need price fetching
pip install beangrow   # If you need returns analysis
```

Sources: [CHANGES:31-38](), [README.rst:64-67]()

### Compatibility Path

For users migrating gradually:

```mermaid
graph LR
    v2ledger["V2 Ledger File"]
    v3core["V3 Core<br/>beancount 3.x"]
    
    v2ledger --> v3core
    
    fava["Fava<br/>(Replaces bean-web)"]
    scripts["Custom Scripts<br/>(Replace bean-report)"]
    query["bean-query<br/>(Enhanced SQL)"]
    
    v3core --> fava
    v3core --> scripts
    v3core --> query
    
    compatible["Ledger syntax<br/>remains compatible"]
    v2ledger -.-> compatible
```

**Key Points:**

- Ledger file syntax remains compatible between v2 and v3
- Parser behavior is consistent
- Core data structures are unchanged
- Only reporting and web interfaces differ

Sources: [README.rst:64-78]()

---

## Version Detection in Code

The version system uses Git-based versioning:

```python
# Version detection in setup.py
# Uses git describe or falls back to hardcoded version
```

All command-line tools support `--version` flag:

```bash
$ bean-check --version
$ bean-query --version
$ bean-format --version
```

Sources: [CHANGES:827-835]()

---

**Summary:**

Version 3 represents a maturation of Beancount's architecture, moving toward a minimal core with strong plugin extensibility and independent sub-projects. The experimental cpp branch explores performance improvements through C++, with valuable proto schema work that may inform future language implementations including potential Rust work. The modular design allows users to install only the components they need while maintaining backward compatibility with v2 ledger files.

---

# Page: Core Data Model

# Core Data Model

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [beancount/core/account.py](beancount/core/account.py)
- [beancount/core/account_types.py](beancount/core/account_types.py)
- [beancount/core/amount.py](beancount/core/amount.py)
- [beancount/core/compare.py](beancount/core/compare.py)
- [beancount/core/convert_test.py](beancount/core/convert_test.py)
- [beancount/core/data.py](beancount/core/data.py)
- [beancount/core/display_context.py](beancount/core/display_context.py)
- [beancount/core/display_context_test.py](beancount/core/display_context_test.py)
- [beancount/core/getters.py](beancount/core/getters.py)
- [beancount/core/interpolate.py](beancount/core/interpolate.py)
- [beancount/core/interpolate_test.py](beancount/core/interpolate_test.py)
- [beancount/core/inventory.py](beancount/core/inventory.py)
- [beancount/core/inventory_test.py](beancount/core/inventory_test.py)
- [beancount/core/number.py](beancount/core/number.py)
- [beancount/core/number_test.py](beancount/core/number_test.py)
- [beancount/core/position.py](beancount/core/position.py)
- [beancount/core/prices.py](beancount/core/prices.py)
- [beancount/core/prices_test.py](beancount/core/prices_test.py)
- [beancount/core/realization.py](beancount/core/realization.py)
- [beancount/loader.py](beancount/loader.py)
- [beancount/loader_test.py](beancount/loader_test.py)
- [beancount/ops/balance.py](beancount/ops/balance.py)
- [beancount/ops/documents.py](beancount/ops/documents.py)
- [beancount/ops/pad.py](beancount/ops/pad.py)
- [beancount/parser/booking.py](beancount/parser/booking.py)
- [beancount/parser/booking_full.py](beancount/parser/booking_full.py)
- [beancount/parser/booking_full_test.py](beancount/parser/booking_full_test.py)
- [beancount/parser/booking_method.py](beancount/parser/booking_method.py)
- [beancount/parser/booking_test.py](beancount/parser/booking_test.py)
- [beancount/parser/options.py](beancount/parser/options.py)
- [beancount/parser/options_test.py](beancount/parser/options_test.py)
- [beancount/plugins/check_average_cost.py](beancount/plugins/check_average_cost.py)
- [experiments/docs_rst/old/docs.py](experiments/docs_rst/old/docs.py)
- [pyproject.toml](pyproject.toml)

</details>



## Purpose and Scope

This document describes the fundamental data structures that represent financial information in Beancount. These immutable types form the foundation upon which all other processing—parsing, booking, validation, and reporting—is built.

For information about account naming conventions and commodity declarations, see [Accounts and Commodities](#2.1). For details on inventory operations and lot matching, see [Inventory and Position Management](#2.2). For the various directive types and their specific usage, see [Directives and Transactions](#2.4).

---

## Data Model Hierarchy

The core data model follows a strict layered architecture, where each layer builds upon the previous one. All types are implemented as immutable `NamedTuple` instances to ensure data integrity throughout the processing pipeline.

**Foundation Layer: Precise Numbers**

```mermaid
graph TB
    Decimal["Decimal<br/>(from decimal module)"]
    Number["beancount.core.number<br/>D(), ZERO, MISSING"]
    
    Decimal --> Number
    
    style Decimal fill:#f9f9f9
    style Number fill:#f9f9f9
```

The foundation uses Python's `Decimal` type for all numeric values. The [`beancount/core/number.py`](beancount/core/number.py:1-93) module provides the `D()` function for creating Decimal instances and constants like `ZERO`, `ONE`, and the special `MISSING` marker for incomplete data.

**Sources:** [beancount/core/number.py:1-93]()

**Typed Amount Layer**

```mermaid
graph TB
    Number["Decimal + Constants<br/>(number.py)"]
    Amount["Amount<br/>(number: Decimal, currency: str)"]
    
    Number --> Amount
    
    style Number fill:#f9f9f9
    style Amount fill:#e8f4f8
```

An `Amount` pairs a `Decimal` number with a currency string, defined in [`beancount/core/amount.py:40-152`](beancount/core/amount.py:40-152). This is the fundamental typed quantity in the system.

**Sources:** [beancount/core/amount.py:40-152]()

**Position and Cost Layer**

```mermaid
graph TB
    Amount["Amount"]
    Cost["Cost<br/>(number, currency, date, label)"]
    CostSpec["CostSpec<br/>(number_per, number_total, currency,<br/>date, label, merge)"]
    Position["Position<br/>(units: Amount, cost: Cost | None)"]
    
    Amount --> Position
    Cost --> Position
    CostSpec --> Position
    
    style Amount fill:#e8f4f8
    style Cost fill:#fff4e6
    style CostSpec fill:#fff4e6
    style Position fill:#e6f3ff
```

A `Position` represents units held at an optional cost basis. The `Cost` type stores complete lot information, while `CostSpec` is used during parsing for incomplete specifications that will be resolved during booking.

**Sources:** [beancount/core/position.py:28-68](), [beancount/core/position.py:159-295]()

**Inventory Layer**

```mermaid
graph TB
    Position["Position"]
    Inventory["Inventory<br/>dict[(currency, cost), Position]"]
    
    Position --> Inventory
    
    style Position fill:#e6f3ff
    style Inventory fill:#f0e6ff
```

An `Inventory` is a specialized dictionary that aggregates positions, keyed by `(currency, cost)` tuples. It provides operations for adding positions, checking balances, and performing conversions.

**Sources:** [beancount/core/inventory.py:81-555]()

---

## Type Definitions and Key Classes

### Number and Amount

The number system uses `Decimal` exclusively to avoid floating-point errors in financial calculations.

| Type | Purpose | Defined In | Key Operations |
|------|---------|------------|----------------|
| `Decimal` | Arbitrary precision decimal | Python stdlib | All arithmetic |
| `ZERO`, `ONE`, `HALF` | Constants | [number.py:22-25](beancount/core/number.py:22-25) | Comparisons |
| `MISSING` | Incomplete data marker | [number.py:31-32](beancount/core/number.py:31-32) | Parser output |
| `D()` | Constructor function | [number.py:41-71](beancount/core/number.py:41-71) | Strips commas, handles None |

**Amount Structure:**

```python
# From beancount/core/amount.py:40
class Amount(NamedTuple):
    number: Optional[Decimal]
    currency: str
```

Key characteristics:
- Immutable `NamedTuple` instance
- `number` can be `None` or `MISSING` for incomplete postings
- `currency` is a string matching `[A-Z][A-Z0-9'._-]*[A-Z0-9]?`
- Implements comparison, hashing, and negation operators

**Sources:** [beancount/core/number.py:1-93](), [beancount/core/amount.py:1-234]()

### Position, Cost, and CostSpec

**Position** combines units with optional cost basis:

```mermaid
graph LR
    Position["Position"]
    Units["units: Amount"]
    CostInfo["cost: Cost | CostSpec | None"]
    
    Position --> Units
    Position --> CostInfo
    
    style Position fill:#e6f3ff
    style Units fill:#e8f4f8
    style CostInfo fill:#fff4e6
```

**Cost** represents a fully-specified lot:

```python
# From beancount/core/position.py:28
class Cost(NamedTuple):
    number: Decimal        # Per-unit cost
    currency: str          # Cost currency
    date: datetime.date    # Lot acquisition date
    label: Optional[str]   # User-defined label
```

**CostSpec** represents a potentially incomplete cost specification from the parser:

```python
# From beancount/core/position.py:45
class CostSpec(NamedTuple):
    number_per: Optional[Decimal]      # Per-unit cost
    number_total: Optional[Decimal]    # Total cost
    currency: Optional[str]            # Cost currency
    date: Optional[datetime.date]      # Lot date
    label: Optional[str]               # Lot label
    merge: Optional[bool]              # Average cost flag
```

The distinction between `Cost` and `CostSpec` is crucial:
- **Cost**: Always complete, used after booking resolution
- **CostSpec**: May have `None` fields, resolved during booking in [`beancount/parser/booking_full.py`](beancount/parser/booking_full.py:1-130)

**Sources:** [beancount/core/position.py:28-68](), [beancount/core/position.py:159-400]()

### Inventory

The `Inventory` class is a specialized dictionary for tracking positions:

```python
# From beancount/core/inventory.py:81
class Inventory(dict[tuple[str, Optional[Cost]], Position]):
    """An Inventory is a set of positions, indexed for efficiency."""
```

**Key Structure:**

```mermaid
graph TB
    Inv["Inventory"]
    Key1["Key: ('USD', None)"]
    Key2["Key: ('HOOL', Cost(...))"]
    Pos1["Position(Amount(100, 'USD'), None)"]
    Pos2["Position(Amount(10, 'HOOL'), Cost(...))"]
    
    Inv --> Key1
    Inv --> Key2
    Key1 --> Pos1
    Key2 --> Pos2
    
    style Inv fill:#f0e6ff
    style Key1 fill:#fff9e6
    style Key2 fill:#fff9e6
    style Pos1 fill:#e6f3ff
    style Pos2 fill:#e6f3ff
```

**Core Operations:**

| Method | Purpose | Defined At |
|--------|---------|------------|
| `add_amount(units, cost)` | Add to inventory with lot matching | [inventory.py:402-457](beancount/core/inventory.py:402-457) |
| `add_position(position)` | Add a Position instance | [inventory.py:459-483](beancount/core/inventory.py:459-483) |
| `reduce(reducer, *args)` | Convert inventory (e.g., to cost) | [inventory.py:336-350](beancount/core/inventory.py:336-350) |
| `get_currency_units(currency)` | Sum all positions in currency | [inventory.py:277-290](beancount/core/inventory.py:277-290) |
| `is_empty()` | Check if inventory has positions | [inventory.py:132-138](beancount/core/inventory.py:132-138) |
| `is_mixed()` | Check for mixed +/- positions | [inventory.py:171-184](beancount/core/inventory.py:171-184) |

**MatchResult Enumeration:**

When adding positions, `add_amount()` returns a `MatchResult` indicating how the operation was applied:

```python
# From beancount/core/inventory.py:66
class MatchResult(enum.Enum):
    CREATED = 1      # New lot created
    REDUCED = 2      # Existing lot reduced
    AUGMENTED = 3    # Existing lot augmented
    IGNORED = 4      # No change (zero amount)
```

**Sources:** [beancount/core/inventory.py:81-555]()

---

## Directives: The Entry Types

All parsed data is represented as **directives**—dated entries that form the ledger. Each directive type is an immutable `NamedTuple` defined in [`beancount/core/data.py`](beancount/core/data.py:1-849).

### Common Attributes

Every directive has these fields prepended:

| Field | Type | Purpose |
|-------|------|---------|
| `meta` | `dict[str, Any]` | Metadata including `filename` and `lineno` |
| `date` | `datetime.date` | The directive's date |

**Metadata Requirements:**

```python
# From beancount/core/data.py:84-90
# Common Attributes (prepended to declared list):
#   meta: A dict of strings to objects... always present: 'filename' and 'lineno'.
#   date: A datetime.date instance; all directives have an associated date.
```

### Directive Type Hierarchy

```mermaid
graph TB
    Directive["Directive<br/>(Union type)"]
    
    Open["Open<br/>(account, currencies, booking)"]
    Close["Close<br/>(account)"]
    Commodity["Commodity<br/>(currency)"]
    Transaction["Transaction<br/>(flag, payee, narration, tags,<br/>links, postings)"]
    
    Balance["Balance<br/>(account, amount, tolerance,<br/>diff_amount)"]
    Pad["Pad<br/>(account, source_account)"]
    
    Price["Price<br/>(currency, amount)"]
    Event["Event<br/>(type, description)"]
    Query["Query<br/>(name, query_string)"]
    Note["Note<br/>(account, comment, tags, links)"]
    Document["Document<br/>(account, filename, tags, links)"]
    Custom["Custom<br/>(type, values)"]
    
    Directive --> Open
    Directive --> Close
    Directive --> Commodity
    Directive --> Transaction
    Directive --> Balance
    Directive --> Pad
    Directive --> Price
    Directive --> Event
    Directive --> Query
    Directive --> Note
    Directive --> Document
    Directive --> Custom
    
    style Directive fill:#e6f3e6
    style Transaction fill:#ffe6e6
```

**All Directive Types:**

| Type | Purpose | Key Fields | Defined At |
|------|---------|------------|------------|
| `Open` | Open an account | `account`, `currencies`, `booking` | [data.py:93-115](beancount/core/data.py:93-115) |
| `Close` | Close an account | `account` | [data.py:118-130](beancount/core/data.py:118-130) |
| `Commodity` | Declare a commodity | `currency` | [data.py:133-152](beancount/core/data.py:133-152) |
| `Pad` | Auto-pad between balances | `account`, `source_account` | [data.py:155-174](beancount/core/data.py:155-174) |
| `Balance` | Assert account balance | `account`, `amount`, `tolerance` | [data.py:177-203](beancount/core/data.py:177-203) |
| `Transaction` | Financial transaction | `postings`, `flag`, `payee`, `narration` | [data.py:239-269](beancount/core/data.py:239-269) |
| `Note` | Attach text to account | `account`, `comment` | [data.py:287-310](beancount/core/data.py:287-310) |
| `Event` | Track variable changes | `type`, `description` | [data.py:313-347](beancount/core/data.py:313-347) |
| `Query` | Stored query | `name`, `query_string` | [data.py:350-369](beancount/core/data.py:350-369) |
| `Price` | Market price declaration | `currency`, `amount` | [data.py:372-394](beancount/core/data.py:372-394) |
| `Document` | Attach file to account | `account`, `filename` | [data.py:397-424](beancount/core/data.py:397-424) |
| `Custom` | User-extensible directive | `type`, `values` | [data.py:427-448](beancount/core/data.py:427-448) |

**Sources:** [beancount/core/data.py:80-499]()

### Transaction and Posting Structure

The `Transaction` directive is the most complex, containing multiple `Posting` legs:

```mermaid
graph TB
    Txn["Transaction"]
    Meta["meta: Meta<br/>(dict with filename, lineno)"]
    Date["date: datetime.date"]
    Flag["flag: str | None"]
    Payee["payee: str | None"]
    Narration["narration: str | None"]
    Tags["tags: frozenset[str]"]
    Links["links: frozenset[str]"]
    Postings["postings: list[Posting]"]
    
    Txn --> Meta
    Txn --> Date
    Txn --> Flag
    Txn --> Payee
    Txn --> Narration
    Txn --> Tags
    Txn --> Links
    Txn --> Postings
    
    P1["Posting"]
    P2["Posting"]
    P3["Posting"]
    
    Postings --> P1
    Postings --> P2
    Postings --> P3
    
    Account["account: str"]
    Units["units: Amount | None"]
    Cost["cost: Cost | CostSpec | None"]
    PriceInfo["price: Amount | None"]
    PFlag["flag: str | None"]
    PMeta["meta: Meta | None"]
    
    P1 --> Account
    P1 --> Units
    P1 --> Cost
    P1 --> PriceInfo
    P1 --> PFlag
    P1 --> PMeta
    
    style Txn fill:#ffe6e6
    style Postings fill:#fff9e6
    style P1 fill:#e6f3ff
    style P2 fill:#e6f3ff
    style P3 fill:#e6f3ff
```

**Posting Structure:**

```python
# From beancount/core/data.py:206
class Posting(NamedTuple):
    account: Account
    units: Optional[Amount]
    cost: Optional[Union[Cost, CostSpec]]
    price: Optional[Amount]
    flag: Optional[Flag]
    meta: Optional[Meta]
```

**Key Points:**

- **units**: The amount being posted. Can be `None` for auto-postings that balance the transaction
- **cost**: For held-at-cost postings (e.g., stock purchases). During parsing, this is a `CostSpec`; after booking, it's a `Cost`
- **price**: For price conversions without cost basis
- **flag**: Optional posting-level flag (e.g., `!` for pending)

**Sources:** [beancount/core/data.py:206-236](), [beancount/core/data.py:239-269]()

### Type Aliases and Protocols

The module defines several type aliases and protocols:

```python
# From beancount/core/data.py:28-32
Account = str
Currency = str
Flag = str
Meta = dict[str, Any]

# From beancount/core/data.py:468-481
Directive = Union[Open, Close, Commodity, Pad, Balance, 
                 Transaction, Note, Event, Query, Price, 
                 Document, Custom]

# From beancount/core/data.py:503-505
Entries = list[Directive]
Directives = list[Directive]
Options = dict[str, Any]
```

**BeancountError Protocol:**

```python
# From beancount/core/data.py:35-43
class BeancountError(Protocol):
    @property
    def source(self) -> Meta: ...
    @property
    def message(self) -> str: ...
    @property
    def entry(self) -> Directive | None: ...
```

All error types in Beancount follow this protocol, providing consistent error handling across the system.

**Sources:** [beancount/core/data.py:28-50](), [beancount/core/data.py:468-505]()

---

## Booking Methods and Special Fields

### Booking Enumeration

The `Booking` enum defines how lots are matched when reducing positions:

```python
# From beancount/core/data.py:54-78
class Booking(enum.Enum):
    STRICT = "STRICT"                    # Reject ambiguous matches
    STRICT_WITH_SIZE = "STRICT_WITH_SIZE"  # Disambiguate with size
    NONE = "NONE"                        # Allow mixed inventories
    AVERAGE = "AVERAGE"                  # Merge all matching lots
    FIFO = "FIFO"                        # First-in first-out
    LIFO = "LIFO"                        # Last-in first-out
    HIFO = "HIFO"                        # Highest-in first-out
```

This is specified on `Open` directives and controls how the booking algorithm in [`beancount/parser/booking_full.py`](beancount/parser/booking_full.py:108-246) resolves reductions.

**Sources:** [beancount/core/data.py:54-78]()

### Empty Sets and Constants

```python
# From beancount/core/data.py:46-49
EMPTY_SET: frozenset[str] = frozenset()
```

Used for `tags` and `links` fields to ensure they're never `None`, simplifying processing code.

**Sources:** [beancount/core/data.py:46-49]()

---

## Data Transformation Flow

The following diagram shows how data structures flow through the system from parsing to final output:

```mermaid
graph LR
    Input["Text File<br/>.beancount"]
    Parser["C Parser<br/>(lexer.l, grammar.y)"]
    
    RawEntries["Raw Entries<br/>(with CostSpec)"]
    Booking["Booking<br/>(booking_full.py)"]
    BookedEntries["Booked Entries<br/>(with Cost)"]
    
    Interpolation["Interpolation<br/>(interpolate.py)"]
    CompleteEntries["Complete Entries<br/>(all postings filled)"]
    
    Validation["Validation<br/>(balance.py, pad.py)"]
    Plugins["Plugins<br/>(transformations)"]
    FinalEntries["Final Entries"]
    
    Realization["Realization<br/>(realization.py)"]
    RealAccounts["RealAccount Tree<br/>(with balances)"]
    
    Input --> Parser
    Parser --> RawEntries
    RawEntries --> Booking
    Booking --> BookedEntries
    BookedEntries --> Interpolation
    Interpolation --> CompleteEntries
    CompleteEntries --> Validation
    Validation --> Plugins
    Plugins --> FinalEntries
    FinalEntries --> Realization
    Realization --> RealAccounts
    
    style Input fill:#f9f9f9
    style Parser fill:#ff9999
    style RawEntries fill:#ffe6e6
    style BookedEntries fill:#fff4e6
    style CompleteEntries fill:#fffacd
    style FinalEntries fill:#e6ffe6
    style RealAccounts fill:#e6f3ff
```

**Key Transformations:**

1. **Parsing** → Produces directives with `CostSpec` (incomplete cost specifications)
2. **Booking** → Resolves `CostSpec` to `Cost` by matching against inventory
3. **Interpolation** → Fills in missing amounts in postings
4. **Validation** → Checks balances and inserts padding entries
5. **Plugins** → User-defined transformations
6. **Realization** → Converts flat list to hierarchical account tree with computed balances

**Sources:** [beancount/loader.py:563-636](), [beancount/parser/booking_full.py:108-246](), [beancount/core/interpolate.py:1-539]()

---

## Immutability and Modification Patterns

All core data structures are **immutable** `NamedTuple` instances. Modification uses the `_replace()` method:

```python
# Example from beancount/core/data.py:822-826
new_entry = entry._replace(
    postings=[p for p in entry.postings if p.account != account]
)
```

This pattern ensures:
- Thread safety
- Predictable behavior in transformations
- Easy debugging and testing
- No accidental mutations

**Helper Functions:**

| Function | Purpose | Defined At |
|----------|---------|------------|
| `create_simple_posting()` | Create posting with units only | [data.py:526-562](beancount/core/data.py:526-562) |
| `create_simple_posting_with_cost()` | Create posting with cost | [data.py:565-597](beancount/core/data.py:565-597) |
| `new_metadata()` | Create metadata dict | [data.py:508-521](beancount/core/data.py:508-521) |

**Sources:** [beancount/core/data.py:508-597](), [beancount/core/data.py:809-828]()

---

## Sorting and Ordering

Directives are sorted by date, with special ordering for directives on the same day:

```python
# From beancount/core/data.py:695-705
SORT_ORDER = {
    Open: -2,        # Open entries first
    Balance: -1,     # Balance before transactions
    Document: 1,     # Document after transactions
    Close: 2         # Close entries last
}
```

The `entry_sortkey()` function returns `(date, sort_order, lineno)` for stable sorting:

```python
# From beancount/core/data.py:708-719
def entry_sortkey(entry: Directive) -> tuple[datetime.date, int, int]:
    return (entry.date, SORT_ORDER.get(type(entry), 0), entry.meta["lineno"])
```

**Rationale:**
- `Open` must come first to define accounts
- `Balance` assertions apply at the start of the day
- `Close` must come last after all transactions
- `Document` directives typically reference end-of-day statements

**Sources:** [beancount/core/data.py:695-730]()

---

## Summary: Key Data Types Reference

**Foundation Types:**

| Type | Module | Purpose |
|------|--------|---------|
| `Decimal` | `decimal` | Arbitrary precision arithmetic |
| `D()` | `beancount.core.number` | Create Decimal with comma stripping |
| `ZERO`, `ONE`, `MISSING` | `beancount.core.number` | Numeric constants |

**Basic Types:**

| Type | Module | Structure | Purpose |
|------|--------|-----------|---------|
| `Amount` | `beancount.core.amount` | `(number, currency)` | Typed quantity |
| `Cost` | `beancount.core.position` | `(number, currency, date, label)` | Complete lot specification |
| `CostSpec` | `beancount.core.position` | `(number_per, number_total, ...)` | Incomplete lot (from parser) |
| `Position` | `beancount.core.position` | `(units, cost)` | Units with optional cost |
| `Inventory` | `beancount.core.inventory` | `dict[(currency, cost), Position]` | Collection of positions |

**Directive Types:**

All defined in `beancount.core.data` with `(meta, date, ...)` prepended:

- **Account lifecycle**: `Open`, `Close`, `Commodity`
- **Transactions**: `Transaction` (with `Posting` list)
- **Assertions**: `Balance`, `Pad`
- **Metadata**: `Note`, `Document`, `Event`
- **Prices**: `Price`
- **Queries**: `Query`
- **Extensibility**: `Custom`

**Type Aliases:**

```python
Account = str
Currency = str
Flag = str
Meta = dict[str, Any]
Directive = Union[Open, Close, ...]
Entries = list[Directive]
```

**Sources:** [beancount/core/data.py:1-849](), [beancount/core/amount.py:1-234](), [beancount/core/position.py:1-400](), [beancount/core/inventory.py:1-555](), [beancount/core/number.py:1-93]()

---

# Page: Accounts and Commodities

# Accounts and Commodities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [beancount/core/account.py](beancount/core/account.py)
- [beancount/core/account_types.py](beancount/core/account_types.py)
- [beancount/core/amount.py](beancount/core/amount.py)
- [beancount/core/data.py](beancount/core/data.py)
- [beancount/core/getters.py](beancount/core/getters.py)
- [beancount/core/inventory.py](beancount/core/inventory.py)
- [beancount/core/inventory_test.py](beancount/core/inventory_test.py)
- [beancount/core/number.py](beancount/core/number.py)
- [beancount/core/number_test.py](beancount/core/number_test.py)
- [beancount/core/position.py](beancount/core/position.py)
- [beancount/core/prices.py](beancount/core/prices.py)
- [beancount/core/realization.py](beancount/core/realization.py)
- [beancount/loader.py](beancount/loader.py)
- [beancount/loader_test.py](beancount/loader_test.py)
- [beancount/parser/booking_full.py](beancount/parser/booking_full.py)
- [beancount/parser/booking_full_test.py](beancount/parser/booking_full_test.py)
- [beancount/parser/booking_method.py](beancount/parser/booking_method.py)
- [examples/example.beancount](examples/example.beancount)
- [examples/simple/basic.beancount](examples/simple/basic.beancount)
- [examples/simple/starter.beancount](examples/simple/starter.beancount)
- [pyproject.toml](pyproject.toml)

</details>



This page documents the fundamental data structures for accounts and commodities in Beancount. Accounts are hierarchical string identifiers (`Account = str`) that organize postings, while commodities are string identifiers (`Currency = str`) representing units of value (USD, AAPL, etc.). These types form the foundation of Beancount's core data model, appearing in directives like `Open`, `Transaction`, `Amount`, `Position`, and `Inventory`.

## Account Structure

In Beancount, accounts are represented as string identifiers with a hierarchical structure. The components of an account name are separated by colons (`:`) and follow specific naming conventions.

```mermaid
graph TD
    subgraph "Account Type: str"
        AccStr["'Assets:US:BankA:Checking'"]
        AccStr --> Func1["account.split()"]
        Func1 --> Parts["['Assets', 'US', 'BankA', 'Checking']"]
        
        AccStr --> Func2["account.root(1, ...)"]
        Func2 --> Root["'Assets'"]
        
        AccStr --> Func3["account.parent()"]
        Func3 --> Par["'Assets:US:BankA'"]
        
        AccStr --> Func4["account.leaf()"]
        Func4 --> Lf["'Checking'"]
    end

    subgraph "AccountTypes NamedTuple"
        AT["AccountTypes"] --> ATAssets["assets: str = 'Assets'"]
        AT --> ATLiab["liabilities: str = 'Liabilities'"]
        AT --> ATEquity["equity: str = 'Equity'"]
        AT --> ATIncome["income: str = 'Income'"]
        AT --> ATExpenses["expenses: str = 'Expenses'"]
    end

    subgraph "Validation Functions"
        Val1["account.is_valid(str)"] --> Regex["Matches ACCOUNT_RE"]
        Val2["account.is_valid_root(str)"] --> RootRE["Matches ACC_COMP_TYPE_RE"]
    end
```

Sources: [beancount/core/account.py:87-135](), [beancount/core/account_types.py:26-39]()

### Account Name Rules

Account names are validated using regular expressions in `account.py`. The validation rules are:

1. Root component must match `ACC_COMP_TYPE_RE`: `[\p{Lu}][\p{L}\p{Nd}\-]*`
2. Subsequent components must match `ACC_COMP_NAME_RE`: `[\p{Lu}\p{Nd}][\p{L}\p{Nd}\-]*`
3. Components are joined by `account.sep` (`:` by default)

The complete pattern in `ACCOUNT_RE` is:
```
(?:[\p{Lu}][\p{L}\p{Nd}\-]*)(?::[\p{Lu}\p{Nd}][\p{L}\p{Nd}\-]*)+
```

This allows Unicode uppercase letters (`\p{Lu}`) in root components and both uppercase letters and decimal numbers (`\p{Nd}`) in other components.

| Function | Purpose |
|----------|---------|
| `account.is_valid(string)` | Validates full account name against `ACCOUNT_RE` |
| `account.is_valid_root(string)` | Validates root component against `ACC_COMP_TYPE_RE` |
| `account.is_valid_leaf(string)` | Validates leaf components against `ACC_COMP_NAME_RE` |

Sources: [beancount/core/account.py:28-84]()

### Account Types

Beancount defines five standard account types which form the root components of account names:

| Account Type | Purpose |
|-------------|---------|
| Assets | Resources owned (cash, investments, property) |
| Liabilities | Debts owed (credit cards, loans, mortgages) |
| Equity | Net worth (difference between assets and liabilities) |
| Income | Money earned (salary, interest, dividends) |
| Expenses | Money spent (groceries, rent, utilities) |

These types are defined in `account_types.py` as the `DEFAULT_ACCOUNT_TYPES` constant.

Sources: [beancount/core/account_types.py:36-39](https://github.com/beancount/beancount/blob/master/beancount/core/account_types.py#L36-L39)

### Account Operations

The `account.py` module provides several functions for working with account names:

| Function | Description |
|----------|-------------|
| `join(*components)` | Joins components with colons to form an account name |
| `split(account_name)` | Splits an account name into its components |
| `parent(account_name)` | Returns the parent account name |
| `leaf(account_name)` | Returns the leaf component of the account name |
| `has_component(account_name, component)` | Checks if an account contains a specific component |
| `commonprefix(accounts)` | Returns the common prefix of a list of accounts |

Sources: [beancount/core/account.py:87-194](https://github.com/beancount/beancount/blob/master/beancount/core/account.py#L87-L194)

## Commodities

Commodities in Beancount represent currencies, stocks, and any other tradable assets. They are represented as strings and are used to denote the units of amounts in the accounting system.

```mermaid
classDiagram
    class "Currency (type alias)" {
        str
    }
    
    class "Commodity (NamedTuple)" {
        meta: Meta
        date: datetime.date
        currency: Currency
    }
    
    class "Amount (NamedTuple)" {
        number: Optional~Decimal~
        currency: str
        __new__(number, currency)
        to_string(dformat)
        from_string(string) Amount
    }
    
    class "Cost (NamedTuple)" {
        number: Decimal
        currency: str
        date: datetime.date
        label: Optional~str~
    }
    
    class "Position (NamedTuple)" {
        units: Amount
        cost: Optional~Cost~
        to_string(dformat)
        from_string(string) Position
        from_amounts(units, cost_amount) Position
    }
    
    "Currency (type alias)" -- "Commodity (NamedTuple)"
    "Currency (type alias)" -- "Amount (NamedTuple)"
    "Currency (type alias)" -- "Cost (NamedTuple)"
    "Amount (NamedTuple)" -- "Position (NamedTuple)"
    "Cost (NamedTuple)" -- "Position (NamedTuple)"
```

Sources: [beancount/core/data.py:28-31](), [beancount/core/data.py:133-152](), [beancount/core/amount.py:40-152](), [beancount/core/position.py:28-400]()

### Commodity Representation

Commodities are represented as strings (type alias `Currency = str` in `data.py`). The `CURRENCY_RE` pattern in `amount.py` defines valid commodity names:

```python
CURRENCY_RE = "|".join([
    r"[A-Z][A-Z0-9\'\.\_\-]*[A-Z0-9]?\b",
    r"/[A-Z0-9\'\.\_\-]*[A-Z](?:[A-Z0-9\'\.\_\-]*[A-Z0-9])?",
])
```

This allows:
- Standard codes: `USD`, `EUR`, `AAPL`, `GOOG`
- Slash-prefixed: `/USD`, `/FUTURES-GC`
- With special chars: `MUTF:VBMPX`, `SPY.US`

The pattern is kept in sync with the lexer in `beancount/parser/lexer.l`.

Sources: [beancount/core/amount.py:30-37](), [beancount/core/data.py:29-31]()

### Commodity Directive

While commodities can be used without explicit declaration, Beancount allows declaring commodities using the `Commodity` directive:

```
YYYY-MM-DD commodity CURRENCY
```

This directive is mainly used to attach metadata to commodities. The `Commodity` class is defined in `data.py`:

```python
class Commodity(NamedTuple):
    meta: Meta
    date: datetime.date
    currency: Currency
```

Sources: [beancount/core/data.py:133-153](https://github.com/beancount/beancount/blob/master/beancount/core/data.py#L133-L153)

## Amounts and Positions

Amounts and positions are fundamental building blocks that connect accounts and commodities.

### Amount

An `Amount` represents a quantity of a specific commodity:

```python
class Amount(NamedTuple):
    number: Decimal  # The quantity
    currency: str    # The commodity
```

Sources: [beancount/core/amount.py:40-95](https://github.com/beancount/beancount/blob/master/beancount/core/amount.py#L40-L95)

### Cost

A `Cost` represents the cost basis of a position:

```python
class Cost(NamedTuple):
    number: Decimal       # Per-unit cost
    currency: str         # Cost currency
    date: datetime.date   # Acquisition date
    label: Optional[str]  # Optional lot label
```

Sources: [beancount/core/position.py:28-43](https://github.com/beancount/beancount/blob/master/beancount/core/position.py#L28-L43)

### Position

A `Position` combines an amount with an optional cost:

```python
class Position(NamedTuple):
    units: Amount      # The number of units and currency
    cost: Optional[Cost]  # The cost basis, if any
```

A position might represent, for example, 10 shares of AAPL purchased at $150 per share on a specific date.

Sources: [beancount/core/position.py:159-259](https://github.com/beancount/beancount/blob/master/beancount/core/position.py#L159-L259)

## Account Directives and Commodities

Accounts interact with commodities through several directive types.

```mermaid
classDiagram
    class "Open (NamedTuple)" {
        meta: Meta
        date: datetime.date
        account: Account
        currencies: list~Currency~
        booking: Optional~Booking~
    }
    
    class "Close (NamedTuple)" {
        meta: Meta
        date: datetime.date
        account: Account
    }
    
    class "Transaction (NamedTuple)" {
        meta: Meta
        date: datetime.date
        flag: Optional~Flag~
        payee: Optional~str~
        narration: Optional~str~
        tags: frozenset~str~
        links: frozenset~str~
        postings: list~Posting~
    }
    
    class "Posting (NamedTuple)" {
        account: Account
        units: Optional~Amount~
        cost: Optional~Union[Cost, CostSpec]~
        price: Optional~Amount~
        flag: Optional~Flag~
        meta: Optional~Meta~
    }
    
    class "Booking (enum.Enum)" {
        STRICT
        STRICT_WITH_SIZE
        NONE
        AVERAGE
        FIFO
        LIFO
        HIFO
    }
    
    "Open (NamedTuple)" -- "Booking (enum.Enum)"
    "Transaction (NamedTuple)" -- "Posting (NamedTuple)"
```

Sources: [beancount/core/data.py:93-270]()

### Open Directive

The `Open` directive declares an account and specifies the allowed currencies:

```python
class Open(NamedTuple):
    meta: Meta
    date: datetime.date
    account: Account
    currencies: list[Currency]  # Allowed currencies, or None for any
    booking: Optional[Booking]  # Booking method for the account
```

Example:
```
2020-01-01 open Assets:Checking USD,EUR
```

This opens an account that can hold USD and EUR. If `currencies` is `None`, any commodity is allowed.

Sources: [beancount/core/data.py:93-116](https://github.com/beancount/beancount/blob/master/beancount/core/data.py#L93-L116)

### Booking Method

The `booking` attribute of an `Open` directive specifies how inventory reductions are matched to existing lots. The `Booking` enum is defined in `data.py`:

```python
@enum.unique
class Booking(enum.Enum):
    STRICT = "STRICT"                    # Reject ambiguous matches
    STRICT_WITH_SIZE = "STRICT_WITH_SIZE"  # Disambiguate by size
    NONE = "NONE"                        # Allow mixed inventory
    AVERAGE = "AVERAGE"                  # Merge matching lots
    FIFO = "FIFO"                        # First-in-first-out
    LIFO = "LIFO"                        # Last-in-first-out
    HIFO = "HIFO"                        # Highest-in-first-out
```

The booking method determines how `booking_full.book_reductions()` matches reducing postings to inventory positions. Each method is implemented in `booking_method.py` as `booking_method_STRICT()`, `booking_method_FIFO()`, etc.

Sources: [beancount/core/data.py:54-78](), [beancount/parser/booking_method.py:31-294]()

### Posting

Postings connect accounts to commodities in transactions:

```python
class Posting(NamedTuple):
    account: Account
    units: Optional[Amount]
    cost: Optional[Union[Cost, CostSpec]]
    price: Optional[Amount]
    flag: Optional[Flag]
    meta: Optional[Meta]
```

A posting represents a change to the balance of an account in terms of a specific commodity, optionally with cost information.

Sources: [beancount/core/data.py:206-237](https://github.com/beancount/beancount/blob/master/beancount/core/data.py#L206-L237)

## Booking Process

When reducing inventory (e.g., selling stocks), the `booking_full.book()` function matches reductions to existing lots using the account's booking method.

```mermaid
flowchart TD
    TX["Transaction entry"] --> Cat["booking_full.categorize_by_currency()"]
    Cat --> Groups["posting_groups by currency"]
    Groups --> BookRed["booking_full.book_reductions()"]
    
    BookRed --> Inv["Query balances dict"]
    Inv --> Match{"Match postings<br/>to inventory"}
    
    Match -- "Ambiguous" --> Method["booking_method.handle_ambiguous_matches()"]
    Match -- "Unambiguous" --> Booked["Booked postings with Cost"]
    
    Method --> MethodImpl["_BOOKING_METHODS[method]"]
    MethodImpl --> BM1["booking_method_STRICT()"]
    MethodImpl --> BM2["booking_method_FIFO()"]
    MethodImpl --> BM3["booking_method_LIFO()"]
    MethodImpl --> BM4["booking_method_HIFO()"]
    MethodImpl --> BM5["booking_method_AVERAGE()"]
    
    BM1 --> Booked
    BM2 --> Booked
    BM3 --> Booked
    BM4 --> Booked
    BM5 --> Booked
    
    Booked --> Interp["booking_full.interpolate_group()"]
    Interp --> Final["Final postings with Cost instances"]
```

Sources: [beancount/parser/booking_full.py:108-246](), [beancount/parser/booking_method.py:31-294]()

### Booking Methods Explained

| Method | Description |
|--------|-------------|
| `STRICT` | Rejects ambiguous matches; requires exact matching or fails |
| `STRICT_WITH_SIZE` | Like STRICT but uses size to disambiguate |
| `NONE` | Disables matching; allows mixed inventories |
| `AVERAGE` | Merges matching lots; performs average-cost booking |
| `FIFO` | First-in-first-out; oldest lots are used first |
| `LIFO` | Last-in-first-out; newest lots are used first |
| `HIFO` | Highest-in-first-out; highest cost lots are used first |

Example usage in an account opening:

```
2020-01-01 open Assets:Investments:Stocks FIFO
```

This sets the booking method for the account to FIFO, meaning that when reducing inventory (selling stocks), the oldest lots will be used first.

Sources: [beancount/parser/booking_method.py:75-294](https://github.com/beancount/beancount/blob/master/beancount/parser/booking_method.py#L75-L294)

## Accounts and Commodity Relationships

Here's a diagram showing how accounts, commodities, and related entities interact in the Beancount data model:

```mermaid
classDiagram
    class "Account (type alias)" {
        str
    }
    
    class "Currency (type alias)" {
        str
    }
    
    class "Amount (NamedTuple)" {
        number: Optional~Decimal~
        currency: str
        to_string(dformat) str
        from_string(string) Amount
    }
    
    class "Cost (NamedTuple)" {
        number: Decimal
        currency: str
        date: datetime.date
        label: Optional~str~
    }
    
    class "Position (NamedTuple)" {
        units: Amount
        cost: Optional~Cost~
        to_string() str
        currency_pair() tuple
    }
    
    class "Inventory (dict)" {
        dict~tuple[str, Optional[Cost]], Position~
        add_amount(units, cost) tuple
        add_position(position) tuple
        add_inventory(other) Inventory
        reduce(reducer, *args) Inventory
        average() Inventory
    }
    
    class "Open (NamedTuple)" {
        meta: Meta
        date: datetime.date
        account: Account
        currencies: list~Currency~
        booking: Optional~Booking~
    }
    
    class "Commodity (NamedTuple)" {
        meta: Meta
        date: datetime.date
        currency: Currency
    }
    
    class "Posting (NamedTuple)" {
        account: Account
        units: Optional~Amount~
        cost: Optional~Union[Cost, CostSpec]~
        price: Optional~Amount~
        flag: Optional~Flag~
        meta: Optional~Meta~
    }
    
    class "Transaction (NamedTuple)" {
        meta: Meta
        date: datetime.date
        flag: Optional~Flag~
        payee: Optional~str~
        narration: Optional~str~
        tags: frozenset~str~
        links: frozenset~str~
        postings: list~Posting~
    }
    
    "Account (type alias)" <-- "Open (NamedTuple)"
    "Currency (type alias)" <-- "Commodity (NamedTuple)"
    "Currency (type alias)" <-- "Amount (NamedTuple)"
    "Currency (type alias)" <-- "Cost (NamedTuple)"
    "Amount (NamedTuple)" <-- "Position (NamedTuple)"
    "Cost (NamedTuple)" <-- "Position (NamedTuple)"
    "Position (NamedTuple)" <-- "Inventory (dict)"
    "Account (type alias)" <-- "Posting (NamedTuple)"
    "Amount (NamedTuple)" <-- "Posting (NamedTuple)"
    "Cost (NamedTuple)" <-- "Posting (NamedTuple)"
    "Posting (NamedTuple)" <-- "Transaction (NamedTuple)"
```

Sources: [beancount/core/data.py:28-31](), [beancount/core/data.py:93-270](), [beancount/core/amount.py:40-152](), [beancount/core/position.py:28-400](), [beancount/core/inventory.py:81-555]()

## Account and Commodity Operations

Beancount provides several utility functions for working with accounts and commodities.

### Account Operations

Functions in `account.py` for manipulating account strings:

| Function | Return Type | Description |
|----------|-------------|-------------|
| `account.join(*components)` | `Account` | Joins components with `account.sep` (`:`) |
| `account.split(account_name)` | `list[str]` | Splits account into components |
| `account.parent(account_name)` | `Account \| None` | Returns parent account or None if root |
| `account.leaf(account_name)` | `Account \| None` | Returns leaf component |
| `account.sans_root(account_name)` | `Account \| None` | Returns account without root component |
| `account.root(num_components, account_name)` | `Account` | Returns first N components |
| `account.has_component(account_name, component)` | `bool` | Checks for component presence |
| `account.commonprefix(accounts)` | `Account` | Returns common account prefix |
| `account.parents(account_name)` | `Iterator[Account]` | Yields all parent accounts |

Sources: [beancount/core/account.py:87-248]()

### Commodity Operations

Functions for working with commodities:

| Function | Module | Description |
|----------|--------|-------------|
| `getters.get_accounts(entries)` | `getters.py` | Extracts all `Account` references |
| `getters.get_account_components(entries)` | `getters.py` | Gets unique account components |
| `getters.get_all_tags(entries)` | `getters.py` | Gets all transaction tags |
| `getters.get_all_payees(entries)` | `getters.py` | Gets all unique payees |
| `amount.from_string(string)` | `amount.py` | Parses "number currency" into `Amount` |
| `position.from_string(string)` | `position.py` | Parses position with cost into `Position` |
| `inventory.from_string(string)` | `inventory.py` | Parses inventory string into `Inventory` |

Sources: [beancount/core/getters.py:135-226](), [beancount/core/amount.py:135-152](), [beancount/core/position.py:305-376](), [beancount/core/inventory.py:518-538]()

## Summary

Accounts and commodities are fundamental concepts in Beancount:

1. **Accounts** are hierarchical structures that organize financial data, with components separated by colons (`:`). The five standard account types are Assets, Liabilities, Equity, Income, and Expenses.

2. **Commodities** represent currencies, stocks, and other assets, identified by string codes like "USD" or "AAPL". They can be declared with `Commodity` directives, primarily to attach metadata.

3. **Amounts** combine a decimal number with a commodity, representing quantities like "100 USD" or "5 AAPL".

4. **Positions** combine an amount with an optional cost basis, allowing Beancount to track assets with varying costs like stocks.

5. **Booking methods** determine how inventory reductions are matched with existing positions, using strategies like FIFO, LIFO, or AVERAGE.

Together, accounts and commodities form the foundation of Beancount's double-entry accounting system, enabling precise tracking of financial transactions across different asset types.

---

# Page: Inventory and Position Management

# Inventory Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [beancount/core/account.py](beancount/core/account.py)
- [beancount/core/account_types.py](beancount/core/account_types.py)
- [beancount/core/amount.py](beancount/core/amount.py)
- [beancount/core/compare.py](beancount/core/compare.py)
- [beancount/core/convert_test.py](beancount/core/convert_test.py)
- [beancount/core/data.py](beancount/core/data.py)
- [beancount/core/display_context.py](beancount/core/display_context.py)
- [beancount/core/display_context_test.py](beancount/core/display_context_test.py)
- [beancount/core/getters.py](beancount/core/getters.py)
- [beancount/core/interpolate.py](beancount/core/interpolate.py)
- [beancount/core/interpolate_test.py](beancount/core/interpolate_test.py)
- [beancount/core/inventory.py](beancount/core/inventory.py)
- [beancount/core/inventory_test.py](beancount/core/inventory_test.py)
- [beancount/core/number.py](beancount/core/number.py)
- [beancount/core/number_test.py](beancount/core/number_test.py)
- [beancount/core/position.py](beancount/core/position.py)
- [beancount/core/prices.py](beancount/core/prices.py)
- [beancount/core/prices_test.py](beancount/core/prices_test.py)
- [beancount/core/realization.py](beancount/core/realization.py)
- [beancount/loader.py](beancount/loader.py)
- [beancount/loader_test.py](beancount/loader_test.py)
- [beancount/ops/balance.py](beancount/ops/balance.py)
- [beancount/ops/documents.py](beancount/ops/documents.py)
- [beancount/ops/pad.py](beancount/ops/pad.py)
- [beancount/parser/booking.py](beancount/parser/booking.py)
- [beancount/parser/booking_full.py](beancount/parser/booking_full.py)
- [beancount/parser/booking_full_test.py](beancount/parser/booking_full_test.py)
- [beancount/parser/booking_method.py](beancount/parser/booking_method.py)
- [beancount/parser/booking_test.py](beancount/parser/booking_test.py)
- [beancount/parser/options.py](beancount/parser/options.py)
- [beancount/parser/options_test.py](beancount/parser/options_test.py)
- [beancount/plugins/check_average_cost.py](beancount/plugins/check_average_cost.py)
- [experiments/docs_rst/old/docs.py](experiments/docs_rst/old/docs.py)
- [pyproject.toml](pyproject.toml)

</details>



This document explains how Beancount tracks and manages positions and inventories, which are core concepts in the double-entry accounting system. Inventories are collections of positions (like shares of stock or units of currency) that can be augmented or reduced through transactions. Understanding inventory management is critical to working with investments and multi-currency transactions in Beancount.

For information about booking (the process of matching specific lots when reducing inventory), see [Booking System](#3.2). For account management details, see [Accounts and Commodities](#2.1).

## Core Data Structures

Beancount's inventory management is built on a hierarchy of data structures:

```mermaid
classDiagram
    class Amount {
        +Decimal number
        +String currency
        +to_string()
        +__str__()
        +__neg__()
    }
    
    class Cost {
        +Decimal number
        +String currency
        +datetime.date date
        +String label
    }
    
    class CostSpec {
        +Decimal number_per
        +Decimal number_total
        +String currency
        +datetime.date date
        +String label
        +bool merge
    }
    
    class Position {
        +Amount units
        +Cost|None cost
        +to_string()
        +__str__()
        +currency_pair()
        +get_negative()
        +is_negative_at_cost()
    }
    
    class Inventory {
        +dict[(currency, cost), Position] _positions
        +add_amount(Amount, Cost)
        +add_position(Position)
        +add_inventory(Inventory)
        +reduce(reducer, *args)
        +average()
        +currencies()
        +is_empty()
        +is_small(tolerances)
        +split()
    }
    
    Position "1" *-- "1" Amount : contains
    Position "1" *-- "0..1" Cost : optionally has
    Inventory "1" *-- "0..*" Position : contains
    Cost --|> CostSpec : specializes
```

Sources: [beancount/core/inventory.py:80-91](), [beancount/core/position.py:28-43](), [beancount/core/position.py:45-67](), [beancount/core/position.py:159-172](), [beancount/core/amount.py:40-56]()

### Amount

An `Amount` represents a quantity of a particular currency or commodity. It is a simple pairing of a number and a currency string:

```
Amount(number=Decimal('100.00'), currency='USD')
```

Sources: [beancount/core/amount.py:40-56]()

### Cost

A `Cost` is a variant of `Amount` that also includes a date and an optional label. It represents the cost basis of a position:

```
Cost(number=Decimal('10.50'), currency='USD', date=datetime.date(2022, 6, 15), label=None)
```

There's also a `CostSpec` class, which is an "incomplete" `Cost` used during parsing where some fields may be left unspecified.

Sources: [beancount/core/position.py:28-43](), [beancount/core/position.py:45-67]()

### Position

A `Position` pairs units (an `Amount`) with an optional cost. This is used to track holdings in inventories:

```
Position(units=Amount(Decimal('10'), 'AAPL'), 
         cost=Cost(Decimal('150.00'), 'USD', datetime.date(2022, 6, 15), None))
```

Sources: [beancount/core/position.py:159-303]()

### Inventory

An `Inventory` is a collection of positions, indexed by a (currency, cost) tuple. It represents the combined holdings of an account:

```
Inventory({
    ('AAPL', Cost(...)): Position(...),
    ('USD', None): Position(...),
})
```

Sources: [beancount/core/inventory.py:80-91]()

## Inventory Operations

The `Inventory` class provides several operations for managing positions:

```mermaid
flowchart TD
    subgraph "Adding Operations"
        direction TB
        add_amount["add_amount(Amount, Cost)"] --> matched{{"MatchResult"}}
        add_position["add_position(Position)"] --> matched
        add_inventory["add_inventory(Inventory)"] --> inventory1
        
        matched --> CREATED["CREATED: New lot"]
        matched --> REDUCED["REDUCED: Reduced existing lot"]
        matched --> AUGMENTED["AUGMENTED: Added to existing lot"]
        matched --> IGNORED["IGNORED: Zero units, no change"]
    end
    
    subgraph "Query Operations"
        currencies["currencies()"] --> curr_list["List of currencies"]
        cost_currencies["cost_currencies()"] --> cost_curr["List of cost currencies"]
        get_positions["get_positions()"] --> pos_list["List of positions"]
        is_empty["is_empty()"] --> empty["Boolean"]
        is_small["is_small(tolerances)"] --> small["Boolean"]
        is_mixed["is_mixed()"] --> mixed["Boolean"]
    end
    
    subgraph "Transformation Operations"
        reduce["reduce(converter)"] --> new_inv["New Inventory"]
        average["average()"] --> avg_inv["New averaged Inventory"]
        split["split()"] --> currency_invs["Dict of currency to Inventory"]
    end
    
    inventory1["Inventory"] --> add_amount
    inventory1 --> add_position
    inventory1 --> add_inventory
    
    inventory2["Inventory"] --> currencies
    inventory2 --> cost_currencies
    inventory2 --> get_positions
    inventory2 --> is_empty
    inventory2 --> is_small
    inventory2 --> is_mixed
    
    inventory3["Inventory"] --> reduce
    inventory3 --> average
    inventory3 --> split
```

Sources: [beancount/core/inventory.py:399-455](), [beancount/core/inventory.py:456-469](), [beancount/core/inventory.py:482-499](), [beancount/core/inventory.py:233-324](), [beancount/core/inventory.py:336-393]()

### Adding to Inventory

The core operations for building an inventory include:

1. `add_amount(units, cost)`: Adds an amount with optional cost to the inventory
2. `add_position(position)`: Adds a position to the inventory 
3. `add_inventory(other)`: Adds all positions from another inventory

Each addition operation returns a tuple with information about how the position was matched to existing positions and the result of the operation (created, reduced, augmented, or ignored).

Sources: [beancount/core/inventory.py:399-469](), [beancount/core/inventory.py:482-499]()

### Querying Inventory

Inventory provides various methods to access its contents:

1. `currencies()`: Get all the currencies held
2. `cost_currencies()`: Get all the cost currencies
3. `get_positions()`: Get all the positions
4. `get_currency_units(currency)`: Get the total units of a specific currency
5. `is_empty()`: Check if the inventory has no positions
6. `is_small(tolerances)`: Check if all positions are small (within tolerances)
7. `is_mixed()`: Check if there are both positive and negative lots for any currency

Sources: [beancount/core/inventory.py:132-202](), [beancount/core/inventory.py:234-290]()

### Transforming Inventory

Several operations transform an inventory:

1. `reduce(reducer, *args)`: Apply a conversion function to all positions (e.g., to convert to market value)
2. `average()`: Average all lots of the same currency together
3. `split()`: Split positions by currency
4. Arithmetic operations: `__neg__()`, `__abs__()`, `__mul__()`

Sources: [beancount/core/inventory.py:336-393](), [beancount/core/inventory.py:204-232]()

## Inventory Management in Transaction Processing

Beancount uses inventories throughout the transaction processing pipeline:

```mermaid
flowchart TD
    subgraph "Transaction Creation"
        tx["Transaction with Postings"] --> posting_processing
    end
    
    subgraph "Posting Processing"
        posting_processing["Process postings"] --> categorize
        categorize["Categorize by currency"] --> book_reductions
        book_reductions["Book reductions"] --> handle_ambiguous
        handle_ambiguous["Handle ambiguous matches"] --> interpolate
        interpolate["Interpolate missing data"] --> final_postings
    end
    
    subgraph "Inventory Management"
        final_postings["Final Postings"] --> update_balances
        update_balances["Update account balances"] --> balances["Account Balances (Inventories)"]
    end
    
    balances -. "Used for next transaction" .-> book_reductions
```

Sources: [beancount/parser/booking_full.py:108-235]()

### Inventory in Booking

During transaction processing, Beancount uses the inventory of each account to book reductions against existing positions. The booking system takes the ante-inventory (the inventory before the transaction) and tries to match reductions to specific lots based on the booking method.

1. First, postings are categorized by currency
2. Reductions are matched against the ante-inventory
3. For ambiguous matches, the account's booking method is used
4. The resulting booked and interpolated postings update the inventory

Different booking methods (FIFO, LIFO, AVERAGE, etc.) determine how positions are matched when there are multiple possibilities.

Sources: [beancount/parser/booking_full.py:108-235](), [beancount/parser/booking_method.py:31-73]()

## Advanced Inventory Techniques

### Averaging Inventories

The `average()` method combines all lots of the same currency into a single averaged position. This is useful for simplifying reports or when implementing average-cost accounting methods:

```python
# Original inventory with multiple lots
inventory = Inventory([
    Position(A("5 HOOL"), Cost(D("100"), "USD", date(2020, 1, 1), None)),
    Position(A("5 HOOL"), Cost(D("120"), "USD", date(2020, 2, 1), None))
])

# Averaged inventory
avg_inventory = inventory.average()
# Results in a single position with cost of 110 USD
```

Sources: [beancount/core/inventory.py:349-393]()

### Reducing Inventories

The `reduce(reducer, *args)` method applies a conversion function to create a new inventory:

- `convert.get_units`: Sums all positions by currency, ignoring costs
- `convert.get_cost`: Converts positions to their cost basis
- `convert.get_value`: Converts positions to their market value using a price map

This is how Beancount produces balance sheets at cost or market value.

Sources: [beancount/core/inventory.py:336-347]()

### Tolerances

When comparing inventories, Beancount uses tolerances to handle small rounding differences. The `is_small(tolerances)` method checks if all positions are smaller than specified tolerances:

```python
# Check if all positions are smaller than 0.01 in their respective currencies
inventory.is_small(D("0.01"))

# Or with specific tolerances per currency
inventory.is_small({"USD": D("0.01"), "EUR": D("0.02")})
```

Sources: [beancount/core/inventory.py:152-169](), [beancount/ops/balance.py:20-45]()

## Integration with the Rest of Beancount

Inventory management is a foundational part of Beancount's architecture:

```mermaid
flowchart TB
    subgraph "Input Processing"
        parser["Parser"] --> entries["Raw Entries"]
        entries --> plugins["Plugins"]
    end
    
    subgraph "Core Processing"
        plugins --> booking["Booking System"]
        booking --> validation["Validation"]
    end
    
    subgraph "Inventory Management"
        booking --> inventories["Account Inventories"]
        inventories --> realization["Realization"]
        realization --> reports["Reports"]
    end
    
    subgraph "Balance Assertions"
        balance["Balance Directive"] --> check_balance["Check Balance"]
        inventories --> check_balance
        check_balance --> errors["Errors if mismatch"]
    end
```

Sources: [beancount/loader.py:108-128](), [beancount/core/realization.py:1-17](), [beancount/ops/balance.py:48-120]()

### Account Realization

The realization system builds a tree structure that contains both account hierarchies and their inventory balances. This makes it easy to generate reports that show account balances at different levels of the hierarchy.

Sources: [beancount/core/realization.py:1-17](), [beancount/core/realization.py:45-68]()

### Balance Assertions

Beancount uses the inventory system to validate balance assertions. When a `Balance` directive is encountered, the current inventory of the account is checked against the asserted amount, with appropriate tolerances applied.

Sources: [beancount/ops/balance.py:48-120]()

## Conclusion

The inventory management system in Beancount is the foundation for tracking positions across accounts and handling complex scenarios like multi-currency transactions and investments. Understanding how inventories work is key to effectively using Beancount for financial tracking, especially for investment portfolios.

The system balances simplicity (for common cases like currency-only transactions) with the power to handle complex scenarios (like tracking specific lots of securities with different cost bases).

Sources: [beancount/core/inventory.py:1-35]()

---

# Page: Display Context and Number Formatting

# Display Context and Number Formatting

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGES](CHANGES)
- [Makefile](Makefile)
- [TODO](TODO)
- [beancount/core/compare.py](beancount/core/compare.py)
- [beancount/core/convert_test.py](beancount/core/convert_test.py)
- [beancount/core/display_context.py](beancount/core/display_context.py)
- [beancount/core/display_context_test.py](beancount/core/display_context_test.py)
- [beancount/core/interpolate.py](beancount/core/interpolate.py)
- [beancount/core/interpolate_test.py](beancount/core/interpolate_test.py)
- [beancount/core/prices_test.py](beancount/core/prices_test.py)
- [beancount/ops/balance.py](beancount/ops/balance.py)
- [beancount/ops/documents.py](beancount/ops/documents.py)
- [beancount/ops/pad.py](beancount/ops/pad.py)
- [beancount/parser/booking.py](beancount/parser/booking.py)
- [beancount/parser/booking_test.py](beancount/parser/booking_test.py)
- [beancount/parser/options.py](beancount/parser/options.py)
- [beancount/parser/options_test.py](beancount/parser/options_test.py)
- [beancount/plugins/check_average_cost.py](beancount/plugins/check_average_cost.py)
- [experiments/docs_rst/old/docs.py](experiments/docs_rst/old/docs.py)

</details>



## Purpose and Scope

This document describes Beancount's display context system for managing numerical precision and formatting throughout the application. The `DisplayContext` accumulates statistical information about numbers seen in the input file to infer appropriate precision for each currency, then provides consistent formatting across all output mechanisms (printing, reports, web interface, etc.).

For information about how numbers are validated and balanced in transactions, see [Interpolation and Validation](#3.4). For details on the configuration options, see [Configuration and Options](#9).

---

## Core Components

The display context system consists of several key classes and enums that work together to provide intelligent number formatting:

```mermaid
classDiagram
    class DisplayContext {
        +ccontexts: dict[str, _ContextBase]
        +commas: bool
        +update(number, currency)
        +update_from(other)
        +set_fixed_precision(currency, digits)
        +quantize(number, currency, precision)
        +build(alignment, precision, commas, reserved)
    }
    
    class _ContextBase {
        +has_sign: bool
        +integer_max: int
        +update(number)
        +get_fractional(precision)
    }
    
    class _CurrencyContext {
        +fractional_dist: Distribution
        +get_fractional_digits_common()
        +get_fractional_digits_max()
    }
    
    class _FixedPrecisionContext {
        +fractional_digits: int
        +get_fractional(precision)
    }
    
    class DisplayFormatter {
        +dcontext: DisplayContext
        +precision: Precision
        +fmtstrings: dict[str, str]
        +format(number, currency)
        +quantize(number, currency)
    }
    
    class Precision {
        <<enumeration>>
        MOST_COMMON
        MAXIMUM
    }
    
    class Align {
        <<enumeration>>
        NATURAL
        DOT
        RIGHT
    }
    
    DisplayContext --> _ContextBase
    _ContextBase <|-- _CurrencyContext
    _ContextBase <|-- _FixedPrecisionContext
    DisplayContext --> DisplayFormatter : builds
    DisplayFormatter --> Precision : uses
    DisplayFormatter --> Align : uses
```

**Sources:** [beancount/core/display_context.py:1-501]()

---

## Precision Modes

The `Precision` enum defines two strategies for determining how many fractional digits to display:

| Mode | Description | Use Case |
|------|-------------|----------|
| `MOST_COMMON` | Uses the most frequently seen number of fractional digits | Default for amounts and balances |
| `MAXIMUM` | Uses the maximum number of fractional digits seen | Useful for prices requiring higher precision |

The precision is learned by accumulating a frequency distribution of fractional digits for each currency. For example, if most USD amounts have 2 decimal places but occasionally 3 appear, `MOST_COMMON` renders 2 digits while `MAXIMUM` renders 3.

**Sources:** [beancount/core/display_context.py:81-86](), [beancount/core/display_context.py:212-224]()

---

## Alignment Modes

The `Align` enum defines three alignment strategies for rendering columns of numbers:

```mermaid
graph LR
    subgraph "NATURAL Alignment"
        N1["'1.2345'"]
        N2["'764'"]
        N3["'-7,409.01'"]
        N4["'0.00000125'"]
    end
    
    subgraph "DOT Alignment"
        D1["'     1.2345    '"]
        D2["'   764         '"]
        D3["'-7,409.01      '"]
        D4["'     0.00000125'"]
    end
    
    subgraph "RIGHT Alignment"
        R1["'     1.2345'"]
        R2["'        764'"]
        R3["'  -7,409.01'"]
        R4["' 0.00000125'"]
    end
```

- **NATURAL**: No padding, numbers rendered as small as possible at their currency's precision
- **DOT**: Decimal points vertically aligned with left and right padding for uniform column width
- **RIGHT**: Right-aligned with left padding for uniform column width

**Sources:** [beancount/core/display_context.py:88-94](), [beancount/core/display_context.py:14-59]()

---

## DisplayContext Class

### Overview

`DisplayContext` is a builder class that accumulates statistical information about numbers and produces `DisplayFormatter` instances configured for consistent rendering.

```mermaid
graph TD
    Parse["Parser reads input file"] --> Update["DisplayContext.update(number, currency)"]
    Update --> Accumulate["Accumulate statistics:<br/>- fractional_dist<br/>- has_sign<br/>- integer_max"]
    Accumulate --> Build["DisplayContext.build(alignment, precision)"]
    Build --> Formatter["DisplayFormatter instance"]
    Formatter --> Render["Format numbers for output"]
    
    Options["Options map:<br/>display_precision<br/>render_commas"] --> Build
```

**Sources:** [beancount/core/display_context.py:252-296]()

### Precision Learning

When numbers are parsed, `update()` is called for each amount:

```mermaid
sequenceDiagram
    participant Parser
    participant DisplayContext
    participant CurrencyContext
    participant Distribution
    
    Parser->>DisplayContext: update(Decimal("123.45"), "USD")
    DisplayContext->>CurrencyContext: get/create context for "USD"
    CurrencyContext->>CurrencyContext: extract exponent from Decimal
    Note over CurrencyContext: exponent = -2 (2 fractional digits)
    CurrencyContext->>Distribution: update(-exponent)
    Distribution->>Distribution: increment count for 2
    
    Parser->>DisplayContext: update(Decimal("100.123"), "USD")
    CurrencyContext->>Distribution: update(3)
    Distribution->>Distribution: increment count for 3
    
    Note over Distribution: Distribution: {2: 1, 3: 1}<br/>mode() = 2, max() = 3
```

**Sources:** [beancount/core/display_context.py:148-164](), [beancount/core/display_context.py:201-205]()

### Fixed Precision

Users can override learned precision with explicit settings via the `display_precision` option:

```beancount
option "display_precision" "USD:0.01"
option "display_precision" "CHF:0.05"
```

This creates `_FixedPrecisionContext` instances instead of `_CurrencyContext`:

**Sources:** [beancount/core/display_context.py:227-250](), [beancount/core/display_context.py:295-296](), [beancount/parser/options.py:450-482]()

---

## DisplayFormatter Class

### Building Formatters

The `build()` method converts accumulated statistics into pre-computed format strings for each currency:

```mermaid
graph TB
    Build["DisplayContext.build()"] --> CheckAlign{"alignment mode?"}
    
    CheckAlign -->|NATURAL| BuildNat["_build_natural():<br/>No padding,<br/>just precision"]
    CheckAlign -->|RIGHT| BuildRight["_build_right():<br/>Compute max width,<br/>right-align all"]
    CheckAlign -->|DOT| BuildDot["_build_dot():<br/>Align decimal points,<br/>pad left & right"]
    
    BuildNat --> FmtStrings["Format strings dict:<br/>{'USD': '{:,.2f}', 'EUR': '{:,.4f}'}"]
    BuildRight --> FmtStrings
    BuildDot --> FmtStrings
    
    FmtStrings --> Formatter["DisplayFormatter(dcontext, precision, fmtstrings)"]
```

Example format strings generated:

| Alignment | Currency | Format String | Example Output |
|-----------|----------|---------------|----------------|
| NATURAL | USD (2 digits) | `{:,.2f}` | `1,234.56` |
| RIGHT | USD (2 digits) | `{:>12,.2f}` | `   1,234.56` |
| DOT | USD (2 digits) | `{ 10,.2f}  ` | ` 1,234.56  ` |

**Sources:** [beancount/core/display_context.py:333-364](), [beancount/core/display_context.py:366-458]()

### Formatting and Quantization

Once built, the formatter provides two key methods:

1. **format()**: Renders a number as a string according to the precomputed format
2. **quantize()**: Rounds a number to the appropriate precision for its currency

```python
# Simplified usage example (not actual code)
dcontext = DisplayContext()
dcontext.update(Decimal("123.45"), "USD")
formatter = dcontext.build(Align.NATURAL, Precision.MOST_COMMON)

# Formatting
formatter.format(Decimal("1234.567"), "USD")  # "1234.57"

# Quantization
formatter.quantize(Decimal("1234.567"), "USD")  # Decimal("1234.57")
```

**Sources:** [beancount/core/display_context.py:461-495](), [beancount/core/display_context.py:298-331]()

---

## Integration with Options

Several options control display context behavior:

### Option: display_precision

Sets fixed precision for specific currencies, overriding learned precision:

```beancount
option "display_precision" "USD:0.01"
option "display_precision" "BTC:0.00000001"
```

The parser processes these during parsing and calls `set_fixed_precision()` on the global display context.

**Sources:** [beancount/parser/options.py:450-482]()

### Option: render_commas

Boolean flag controlling whether thousand separators are rendered:

```beancount
option "render_commas" "TRUE"
```

This affects the comma component of format strings: `{:,.2f}` vs `{:.2f}`.

**Sources:** [beancount/parser/options.py:608-613](), [beancount/core/display_context.py:266-268]()

### Option: tolerance_multiplier

While primarily for balance validation (see [Interpolation and Validation](#3.4)), this affects precision inference. Default is `0.5`, meaning tolerance is half the smallest digit:

```beancount
option "tolerance_multiplier" "0.5"
```

**Sources:** [beancount/parser/options.py:515-543]()

---

## Usage Throughout the Codebase

### Parser Integration

During parsing, the parser creates and populates a `DisplayContext` which becomes part of the options map:

```mermaid
sequenceDiagram
    participant Parser
    participant OptionsMap
    participant DisplayContext
    participant Entry
    
    Parser->>OptionsMap: Initialize with defaults
    OptionsMap->>DisplayContext: Create DisplayContext()
    Parser->>Entry: Parse directive
    Entry->>Entry: Extract amounts
    Parser->>DisplayContext: update(amount.number, amount.currency)
    Parser->>OptionsMap: Store DisplayContext as 'dcontext'
    Note over OptionsMap: options_map['dcontext'] = DisplayContext
```

**Sources:** [beancount/parser/options.py:224-265]()

### Printer Module

The printer module uses `DisplayContext` to render entries back to text format consistently:

```mermaid
graph LR
    Entry["Transaction entry"] --> Printer["printer.py"]
    DContext["DisplayContext from<br/>options_map"] --> Printer
    Printer --> Format["DisplayFormatter.format()"]
    Format --> Output["Formatted transaction text"]
```

**Sources:** [beancount/parser/options.py:262-265]()

### Balance Checking

Balance assertions use the display context for tolerance calculations and precision:

```mermaid
graph TD
    Balance["Balance directive"] --> Infer["infer_tolerances()<br/>from postings"]
    Infer --> ToleranceMap["Per-currency tolerance map"]
    ToleranceMap --> Compare["Compare balance vs<br/>expected amount"]
    Compare --> DContext["Use DisplayContext<br/>to format error messages"]
```

**Sources:** [beancount/core/interpolate.py:97-218](), [beancount/ops/balance.py:20-45]()

### Reports and Query

All reporting modules should use the display context from options map:

- `bean-query`: Formats query results using display context
- `bean-report`: Uses display context for all numeric output (deprecated)
- `bean-web`: Uses display context for web interface (deprecated)

**Sources:** [TODO:517-589]()

---

## Tolerance and Precision

The display context system is closely related to tolerance inference for transaction validation:

```mermaid
graph TB
    Number["Input: 123.45 USD"] --> ExtractExpo["Extract exponent: -2"]
    ExtractExpo --> TwoUses{"Two uses"}
    
    TwoUses -->|Display| DisplayPrec["Display precision: 2 digits"]
    TwoUses -->|Tolerance| CalcTol["Tolerance = 0.01 * multiplier<br/>= 0.01 * 0.5 = 0.005"]
    
    DisplayPrec --> Format["Format for output:<br/>'123.45'"]
    CalcTol --> Validate["Validate balance within<br/>±0.005 USD"]
```

Key distinctions:

- **Display Precision**: How many digits to show when rendering
- **Tolerance**: How much variance to allow in balance checks
- **Quantization**: Rounding numbers to display precision for output

**Sources:** [beancount/core/interpolate.py:46-59](), [beancount/core/interpolate.py:350-380]()

---

## Examples

### Example 1: Learning Precision from Input

Given this input file:

```beancount
2020-01-01 open Assets:Checking
2020-01-01 open Expenses:Groceries

2020-01-15 * "Grocery Store"
  Expenses:Groceries    45.67 USD
  Assets:Checking      -45.67 USD

2020-01-16 * "Grocery Store"  
  Expenses:Groceries    32.5 USD
  Assets:Checking      -32.5 USD

2020-01-17 * "Grocery Store"
  Expenses:Groceries    18.99 USD
  Assets:Checking      -18.99 USD
```

The `DisplayContext` accumulates:
- USD fractional distribution: {2: 2, 1: 1}
- Mode = 2, Maximum = 2
- `MOST_COMMON` precision = 2 digits
- All numbers formatted as `XX.XX`

**Sources:** [beancount/core/display_context.py:148-164]()

### Example 2: Fixed Precision Override

With this configuration:

```beancount
option "display_precision" "USD:0.01"
option "display_precision" "BTC:0.00000001"

2020-01-01 * "Buy Bitcoin"
  Assets:Crypto        0.12345678 BTC
  Assets:Bank       -4567.891234 USD
```

Despite the high-precision USD amount (6 fractional digits), output will show:
- USD amounts: 2 decimal places (e.g., `4567.89`)
- BTC amounts: 8 decimal places (e.g., `0.12345678`)

**Sources:** [beancount/core/display_context.py:227-250](), [beancount/parser/options.py:450-482]()

### Example 3: Different Alignment Modes

Same transaction rendered with different alignments:

**NATURAL (no padding):**
```
Assets:Checking   1234.56 USD
Expenses:Food       45.7 USD
Expenses:Rent     1500 USD
```

**DOT (decimal aligned):**
```
Assets:Checking   1234.56 USD
Expenses:Food       45.7  USD
Expenses:Rent     1500    USD
```

**RIGHT (right aligned):**
```
Assets:Checking   1234.56 USD
Expenses:Food       45.7 USD
Expenses:Rent       1500 USD
```

**Sources:** [beancount/core/display_context.py:366-458]()

---

## Known Issues and Future Work

According to the TODO file, several improvements are planned:

1. **Incomplete adoption**: Not all reports and tools consistently use `DisplayContext`. Some code has its own formatting logic that should be migrated.

2. **Multiple number types**: Currently formatters are built per-currency, but transactions can have units, cost, and price all in different formats. Need formatters that can handle all three.

3. **Caching**: Format string generation should be cached to improve performance when rendering large reports.

4. **Maximum width calculation**: The algorithm for computing maximum integral digits for `Align.RIGHT` doesn't correctly handle accumulated balances; it should sum absolute values.

5. **Precision warnings**: Need option to warn when numbers lose precision during rendering.

6. **Explicit tolerance syntax**: The printer should support outputting explicit tolerance syntax for round-trip parsing.

**Sources:** [TODO:484-589]()

---

## Summary Tables

### Key Classes

| Class | Purpose | Key Methods |
|-------|---------|-------------|
| `DisplayContext` | Accumulate statistics, build formatters | `update()`, `build()`, `quantize()` |
| `DisplayFormatter` | Format numbers consistently | `format()`, `quantize()` |
| `_CurrencyContext` | Learn precision from input | `get_fractional()` |
| `_FixedPrecisionContext` | Fixed precision override | `get_fractional()` |

### Key Options

| Option | Type | Default | Purpose |
|--------|------|---------|---------|
| `display_precision` | Currency:Precision | `{}` | Override learned precision |
| `render_commas` | Boolean | `False` | Enable thousand separators |
| `tolerance_multiplier` | Decimal | `0.5` | Scale tolerance from precision |

**Sources:** [beancount/core/display_context.py:1-501](), [beancount/parser/options.py:450-613]()

---

# Page: Directives and Transactions

# Directives and Transactions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [beancount/core/account.py](beancount/core/account.py)
- [beancount/core/account_types.py](beancount/core/account_types.py)
- [beancount/core/amount.py](beancount/core/amount.py)
- [beancount/core/data.py](beancount/core/data.py)
- [beancount/core/getters.py](beancount/core/getters.py)
- [beancount/core/inventory.py](beancount/core/inventory.py)
- [beancount/core/inventory_test.py](beancount/core/inventory_test.py)
- [beancount/core/number.py](beancount/core/number.py)
- [beancount/core/number_test.py](beancount/core/number_test.py)
- [beancount/core/position.py](beancount/core/position.py)
- [beancount/core/prices.py](beancount/core/prices.py)
- [beancount/core/realization.py](beancount/core/realization.py)
- [beancount/loader.py](beancount/loader.py)
- [beancount/loader_test.py](beancount/loader_test.py)
- [beancount/parser/booking_full.py](beancount/parser/booking_full.py)
- [beancount/parser/booking_full_test.py](beancount/parser/booking_full_test.py)
- [beancount/parser/booking_method.py](beancount/parser/booking_method.py)
- [examples/example.beancount](examples/example.beancount)
- [examples/simple/basic.beancount](examples/simple/basic.beancount)
- [examples/simple/starter.beancount](examples/simple/starter.beancount)
- [pyproject.toml](pyproject.toml)

</details>



## Purpose and Scope

This page documents the core data structures that represent directives and transactions in Beancount. These are the fundamental building blocks of a Beancount ledger—immutable NamedTuple instances defined in [beancount/core/data.py](). All directives share common attributes (`meta`, `date`) and represent dated events in the accounting system. Transactions, the most complex directive type, contain multiple Posting instances that describe the movement of funds between accounts.

For information about account hierarchies and commodity declarations, see [Accounts and Commodities](#2.1). For details on how positions and inventories track holdings, see [Inventory and Position Management](#2.2). For the parsing and loading process that creates these structures, see [Parsing and Loading](#3).

## Directive Hierarchy

All Beancount directives are immutable NamedTuple subclasses that represent dated events. The system processes a flat list of directives sorted chronologically.

```mermaid
graph TB
    Directive["Directive<br/>(Union Type)"]
    
    Directive --> Open["Open<br/>Account declaration"]
    Directive --> Close["Close<br/>Account closure"]
    Directive --> Commodity["Commodity<br/>Optional commodity metadata"]
    Directive --> Transaction["Transaction<br/>Financial transactions"]
    Directive --> Balance["Balance<br/>Balance assertions"]
    Directive --> Pad["Pad<br/>Auto-fill gaps"]
    Directive --> Note["Note<br/>Account notes"]
    Directive --> Document["Document<br/>File attachments"]
    Directive --> Price["Price<br/>Price declarations"]
    Directive --> Event["Event<br/>Time-varying data"]
    Directive --> Query["Query<br/>Named queries"]
    Directive --> Custom["Custom<br/>User extensions"]
    
    Transaction --> Posting["Posting<br/>(list of postings)"]
    Transaction --> TxnPosting["TxnPosting<br/>(txn, posting) pair"]
```

**Sources:** [beancount/core/data.py:452-481](), [beancount/core/data.py:468-481]()

## Common Directive Attributes

All directives share two mandatory attributes prepended to their specific fields:

| Attribute | Type | Description |
|-----------|------|-------------|
| `meta` | `Meta` (dict[str, Any]) | Metadata dictionary containing at minimum `'filename'` and `'lineno'` keys. May contain additional user-defined metadata. |
| `date` | `datetime.date` | The date of the directive. Beancount operates at date resolution only, not time-of-day. |

The `meta` dictionary provides source location tracking and allows arbitrary metadata attachment via the `key: "value"` syntax in input files.

**Sources:** [beancount/core/data.py:83-90](), [beancount/core/data.py:508-521]()

## Directive Types

### Open

Declares an account as open for use. Accounts must be opened before they can be used in transactions.

```python
Open(
    meta: Meta,
    date: datetime.date,
    account: Account,              # String account name
    currencies: list[Currency],    # Allowed currencies, or None for no restriction
    booking: Optional[Booking]     # Booking method enum (STRICT, FIFO, LIFO, etc.)
)
```

The `booking` attribute specifies how lots should be matched when reducing positions. In most cases, this should be left as `None` to use the default behavior. Available booking methods are defined in the `Booking` enum.

**Sources:** [beancount/core/data.py:93-116]()

### Close

Declares an account as closed. No transactions should post to this account after its close date.

```python
Close(
    meta: Meta,
    date: datetime.date,
    account: Account
)
```

**Sources:** [beancount/core/data.py:118-131]()

### Commodity

Optional declaration of a commodity with attached metadata. Commodities do not need to be declared explicitly—this directive exists primarily to attach per-commodity metadata.

```python
Commodity(
    meta: Meta,
    date: datetime.date,
    currency: Currency  # The commodity symbol
)
```

**Sources:** [beancount/core/data.py:133-153]()

### Transaction

The primary directive for recording financial transactions. A transaction contains a list of Postings that must balance according to the double-entry accounting equation.

```python
Transaction(
    meta: Meta,
    date: datetime.date,
    flag: Optional[Flag],           # Single character: '*' (cleared), '!' (pending), etc.
    payee: Optional[str],           # Who the transaction was with
    narration: Optional[str],       # Description (never None)
    tags: frozenset[str],           # Set of tags without '#' prefix
    links: frozenset[str],          # Set of links without '^' prefix
    postings: list[Posting]         # The legs of the transaction
)
```

The `flag` attribute indicates transaction state. Common flags from [beancount/core/flags.py]() include:
- `'*'`: Cleared/completed transaction
- `'!'`: Pending/uncleared transaction

Tags and links are always stored as `frozenset` instances, never `None`. Empty sets are represented by `EMPTY_SET` constant.

**Sources:** [beancount/core/data.py:239-270](), [beancount/core/data.py:46-49]()

### Balance

Asserts that an account should have a specific balance at the beginning of the given date. This acts as a checkpoint to catch data entry errors.

```python
Balance(
    meta: Meta,
    date: datetime.date,
    account: Account,
    amount: Amount,                  # Expected balance
    tolerance: Optional[Decimal],    # Acceptable difference
    diff_amount: Optional[Amount]    # Set to difference if check fails
)
```

The `diff_amount` field is `None` if the assertion succeeds. If it fails during validation, this field is populated with the difference between expected and actual balance.

**Sources:** [beancount/core/data.py:177-204]()

### Pad

Automatically inserts transactions to make the next Balance directive succeed. This is a convenience feature for filling gaps in historical data.

```python
Pad(
    meta: Meta,
    date: datetime.date,
    account: Account,           # Account to be padded
    source_account: Account     # Account to debit from
)
```

The booking system generates a transaction that transfers the required amount from `source_account` to `account` to satisfy the next chronological Balance assertion.

**Sources:** [beancount/core/data.py:155-175]()

### Note

Attaches a text note to an account at a specific date. Notes appear in account journals and reports.

```python
Note(
    meta: Meta,
    date: datetime.date,
    account: Account,
    comment: str,                      # The note text
    tags: Optional[frozenset[str]],
    links: Optional[frozenset[str]]
)
```

**Sources:** [beancount/core/data.py:287-311]()

### Event

Tracks time-varying string values for reporting purposes (e.g., location, employer, address).

```python
Event(
    meta: Meta,
    date: datetime.date,
    type: str,          # Variable name (e.g., 'location', 'employer')
    description: str    # Variable value at this date
)
```

Events create a timeline of values that can be queried to compute metrics like "days spent in country" for tax purposes.

**Sources:** [beancount/core/data.py:313-348]()

### Query

Declares a named query that can be run against the ledger data.

```python
Query(
    meta: Meta,
    date: datetime.date,  # All directives after this date are ignored
    name: str,            # Unique query identifier
    query_string: str     # SQL query string
)
```

**Sources:** [beancount/core/data.py:350-370]()

### Price

Declares the price of one commodity in terms of another at a specific date.

```python
Price(
    meta: Meta,
    date: datetime.date,
    currency: Currency,  # The commodity being priced
    amount: Amount       # Price (number and currency)
)
```

Price directives build a historical price database used for market value calculations and unrealized gains. Only one price per currency pair per day is meaningful since Beancount operates at date resolution.

**Sources:** [beancount/core/data.py:372-395]()

### Document

Associates a document file with an account at a specific date.

```python
Document(
    meta: Meta,
    date: datetime.date,
    account: Account,
    filename: str,                      # Absolute filename
    tags: Optional[frozenset[str]],
    links: Optional[frozenset[str]]
)
```

Documents can be auto-generated from a file hierarchy using the `beancount.ops.documents` plugin, which scans directories mirroring the account structure for files matching `YYYY-MM-DD.*`.

**Sources:** [beancount/core/data.py:397-425]()

### Custom

Experimental directive for user-defined extensions. Allows arbitrary lists of values.

```python
Custom(
    meta: Meta,
    date: datetime.date,
    type: str,          # Custom directive type identifier
    values: list[Any]   # Arbitrary values supported by grammar
)
```

**Sources:** [beancount/core/data.py:427-449]()

## Transaction Structure and Postings

Transactions are composed of multiple Posting instances that describe transfers between accounts. The postings must balance according to double-entry accounting rules.

```mermaid
graph TB
    subgraph "Transaction Structure"
        Txn["Transaction"]
        Txn --> Meta["meta: Meta"]
        Txn --> Date["date: datetime.date"]
        Txn --> Flag["flag: Optional[Flag]"]
        Txn --> Payee["payee: Optional[str]"]
        Txn --> Narration["narration: str"]
        Txn --> Tags["tags: frozenset[str]"]
        Txn --> Links["links: frozenset[str]"]
        Txn --> Postings["postings: list[Posting]"]
    end
    
    Postings --> P1["Posting"]
    Postings --> P2["Posting"]
    Postings --> PN["..."]
    
    subgraph "Posting Structure"
        P1 --> Acct["account: Account"]
        P1 --> Units["units: Optional[Amount]"]
        P1 --> Cost["cost: Optional[Cost|CostSpec]"]
        P1 --> Price["price: Optional[Amount]"]
        P1 --> PFlag["flag: Optional[Flag]"]
        P1 --> PMeta["meta: Optional[Meta]"]
    end
    
    Units --> Amount["Amount(number, currency)"]
    Cost --> CostObj["Cost(number, currency, date, label)"]
    Price --> PriceAmt["Amount(number, currency)"]
```

**Sources:** [beancount/core/data.py:239-270](), [beancount/core/data.py:206-237]()

### Posting Structure

Postings are the individual legs of a transaction. Each posting affects a single account.

```python
Posting(
    account: Account,                        # Account being modified
    units: Optional[Amount],                 # Units of the position (None = auto-filled)
    cost: Optional[Union[Cost, CostSpec]],   # Cost/lot specification
    price: Optional[Amount],                 # Conversion price (for price conversions)
    flag: Optional[Flag],                    # Per-posting flag
    meta: Optional[Meta]                     # Per-posting metadata
)
```

Key characteristics:
- **`units`**: Can be `None` for automatic postings that balance the transaction
- **`cost`**: If present, creates a position held at cost (lot tracking). May be `Cost` (fully resolved) or `CostSpec` (needs booking) before/during booking
- **`price`**: Used for price conversions without cost tracking. Mutually exclusive conceptual use with `cost` (though price can annotate a cost)
- **`flag`**: Allows marking individual postings as pending ('!') or problematic

**Sources:** [beancount/core/data.py:206-237]()

### Cost vs CostSpec

During parsing, postings with cost specifications use `CostSpec` instances that may have incomplete information:

```python
CostSpec(
    number_per: Optional[Decimal],      # Per-unit cost
    number_total: Optional[Decimal],    # Total cost
    currency: Optional[str],            # Cost currency
    date: Optional[datetime.date],      # Lot date
    label: Optional[str],               # Lot label
    merge: Optional[bool]               # Average cost flag
)
```

The booking process ([beancount/parser/booking_full.py]()) resolves `CostSpec` instances to fully-specified `Cost` instances:

```python
Cost(
    number: Decimal,              # Per-unit cost (always present)
    currency: str,                # Cost currency (always present)
    date: datetime.date,          # Lot date (always present)
    label: Optional[str]          # Lot label
)
```

**Sources:** [beancount/core/position.py:28-67](), [beancount/core/data.py:206-237]()

### TxnPosting: Pairing Transactions with Postings

The `TxnPosting` type pairs a posting with its parent transaction, used in realization and reporting:

```python
TxnPosting(
    txn: Transaction,      # Parent transaction
    posting: Posting       # Individual posting
)
```

This structure appears in account journals where individual postings need to reference their originating transaction for context.

**Sources:** [beancount/core/data.py:272-285]()

## Booking Method Enumeration

The `Booking` enum defines strategies for matching postings against inventory positions:

| Method | Description |
|--------|-------------|
| `STRICT` | Reject ambiguous matches with an error |
| `STRICT_WITH_SIZE` | Like STRICT but disambiguate with exact size matches |
| `NONE` | Disable matching, accept mixed inventories |
| `AVERAGE` | Merge all matching lots before and after |
| `FIFO` | First-in first-out disambiguation |
| `LIFO` | Last-in first-out disambiguation |
| `HIFO` | Highest-in first-out disambiguation |

These methods are used when a posting reduces an inventory position and multiple lots could match the specification. See [Booking System](#3.2) for detailed algorithm descriptions.

**Sources:** [beancount/core/data.py:54-78]()

## Directive Sorting and Ordering

Directives are sorted by a three-tuple key: `(date, sort_order, lineno)`.

The `SORT_ORDER` mapping ensures specific directive types process in the correct order on the same date:

```python
SORT_ORDER = {
    Open: -2,       # Open accounts first
    Balance: -1,    # Balance checks before transactions
    Document: 1,    # Documents after transactions
    Close: 2        # Close accounts last
}
```

All other directives (including Transaction) use order `0`. This ensures:
1. Accounts are opened before use
2. Balance assertions check beginning-of-day balances before transactions
3. Documents can reference transactions on the same date
4. Accounts close after all transactions

**Sources:** [beancount/core/data.py:695-719](), [beancount/core/data.py:722-731]()

## Data Manipulation Functions

### Creating Directives

**`new_metadata(filename, lineno, kvlist=None)`**

Creates a metadata dictionary with required `'filename'` and `'lineno'` keys.

**Sources:** [beancount/core/data.py:508-521]()

### Creating Postings

**`create_simple_posting(entry, account, number, currency)`**

Creates a simple posting with units only (no cost or price):

```python
posting = create_simple_posting(entry, 'Assets:Checking', D('100.00'), 'USD')
# Results in: Posting('Assets:Checking', Amount(D('100.00'), 'USD'), None, None, None, None)
```

**`create_simple_posting_with_cost(entry, account, number, currency, cost_number, cost_currency)`**

Creates a posting with both units and cost:

```python
posting = create_simple_posting_with_cost(
    entry, 'Assets:Investments', D('10'), 'HOOL', D('100.00'), 'USD'
)
# Results in posting with Cost(D('100.00'), 'USD', entry.date, None)
```

**Sources:** [beancount/core/data.py:526-598]()

### Filtering and Selection

**`filter_txns(entries)`**

Generator that yields only Transaction directives from a list:

```python
for transaction in filter_txns(entries):
    process_transaction(transaction)
```

**`sorted(entries)`**

Returns directives sorted by `entry_sortkey()`:

```python
sorted_entries = sorted(entries)
```

**`iter_entry_dates(entries, date_begin, date_end)`**

Iterates over entries within a date range using binary search for efficiency:

```python
for entry in iter_entry_dates(entries, date(2023, 1, 1), date(2023, 12, 31)):
    process_entry(entry)
```

**Sources:** [beancount/core/data.py:750-765](), [beancount/core/data.py:722-731](), [beancount/core/data.py:831-849]()

### Transaction Analysis

**`transaction_has_conversion(transaction)`**

Returns `True` if any posting has a price conversion (price without cost):

```python
if transaction_has_conversion(txn):
    # Handle currency conversion
```

**`posting_has_conversion(posting)`**

Returns `True` if posting has price but no cost:

```python
if posting_has_conversion(posting):
    # This is a price conversion posting
```

**Sources:** [beancount/core/data.py:646-678]()

### Account Operations

**`has_entry_account_component(entry, component)`**

Checks if any posting account contains a specific component:

```python
if has_entry_account_component(entry, 'Restaurant'):
    # Entry posts to a Restaurant account
```

**`remove_account_postings(account, entries)`**

Returns new entries with all postings for the specified account removed:

```python
filtered_entries = remove_account_postings('Assets:Checking', entries)
```

**Sources:** [beancount/core/data.py:767-781](), [beancount/core/data.py:809-829]()

## Type Validation

**`sanity_check_types(entry, allow_none_for_tags_and_links=False)`**

Validates that a directive and its postings have correct types. Raises `AssertionError` on type mismatches:

```python
sanity_check_types(transaction)  # Validates structure
```

This function checks:
- Directive is one of `ALL_DIRECTIVES` types
- `meta` is a dict with `'filename'` and `'lineno'` keys
- `date` is `datetime.date`
- For transactions: validates flag, payee, narration, tags, links, postings
- For postings: validates account, units, cost, price, flag types

**Sources:** [beancount/core/data.py:603-644]()

## Directive Type Definitions

The module exports several useful type definitions:

```python
# Core types
Account = str
Currency = str
Flag = str
Meta = dict[str, Any]

# Directive union type
Directive = Union[Open, Close, Commodity, Pad, Balance, Transaction, 
                  Note, Event, Query, Price, Document, Custom]

# Lists of directives
Entries = list[Directive]
Directives = list[Directive]

# Options map
Options = dict[str, Any]
```

The `ALL_DIRECTIVES` tuple contains all directive classes for type checking:

```python
ALL_DIRECTIVES = (Open, Close, Commodity, Pad, Balance, Transaction,
                  Note, Event, Query, Price, Document, Custom)
```

**Sources:** [beancount/core/data.py:28-33](), [beancount/core/data.py:451-506]()

## Example: Complete Transaction Flow

```mermaid
graph LR
    subgraph "Input File"
        Text["2023-01-15 * 'Coffee' 'Morning coffee'<br/>  Assets:Checking  -4.50 USD<br/>  Expenses:Food:Coffee"]
    end
    
    subgraph "Parsing"
        Parser["parser.parse_string()"]
        Text --> Parser
    end
    
    subgraph "Data Structures"
        Parser --> Txn["Transaction(<br/>  date=2023-01-15,<br/>  flag='*',<br/>  payee=None,<br/>  narration='Morning coffee',<br/>  postings=[...]<br/>)"]
        
        Txn --> Post1["Posting(<br/>  'Assets:Checking',<br/>  Amount(-4.50, 'USD'),<br/>  None, None, None, None<br/>)"]
        
        Txn --> Post2["Posting(<br/>  'Expenses:Food:Coffee',<br/>  None,  # Auto-filled<br/>  None, None, None, None<br/>)"]
    end
    
    subgraph "Processing"
        Txn --> Booking["booking.book()"]
        Booking --> Interp["interpolate.compute()"]
        Interp --> Post2Complete["Posting with<br/>Amount(4.50, 'USD')"]
    end
```

**Sources:** [beancount/loader.py:563-637](), [beancount/parser/booking_full.py:108-128]()

---

# Page: Parsing and Loading

# Parsing and Loading

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [beancount/core/account.py](beancount/core/account.py)
- [beancount/core/account_types.py](beancount/core/account_types.py)
- [beancount/core/amount.py](beancount/core/amount.py)
- [beancount/core/data.py](beancount/core/data.py)
- [beancount/core/getters.py](beancount/core/getters.py)
- [beancount/core/inventory.py](beancount/core/inventory.py)
- [beancount/core/inventory_test.py](beancount/core/inventory_test.py)
- [beancount/core/number.py](beancount/core/number.py)
- [beancount/core/number_test.py](beancount/core/number_test.py)
- [beancount/core/position.py](beancount/core/position.py)
- [beancount/core/prices.py](beancount/core/prices.py)
- [beancount/core/realization.py](beancount/core/realization.py)
- [beancount/loader.py](beancount/loader.py)
- [beancount/loader_test.py](beancount/loader_test.py)
- [beancount/parser/booking_full.py](beancount/parser/booking_full.py)
- [beancount/parser/booking_full_test.py](beancount/parser/booking_full_test.py)
- [beancount/parser/booking_method.py](beancount/parser/booking_method.py)
- [beancount/parser/grammar.py](beancount/parser/grammar.py)
- [beancount/parser/grammar.y](beancount/parser/grammar.y)
- [beancount/parser/grammar_test.py](beancount/parser/grammar_test.py)
- [beancount/parser/lexer.l](beancount/parser/lexer.l)
- [beancount/parser/lexer.py](beancount/parser/lexer.py)
- [beancount/parser/lexer_test.py](beancount/parser/lexer_test.py)
- [beancount/parser/parser.c](beancount/parser/parser.c)
- [beancount/parser/parser.h](beancount/parser/parser.h)
- [beancount/parser/parser.py](beancount/parser/parser.py)
- [pyproject.toml](pyproject.toml)

</details>



This page explains how Beancount reads and processes input files. The parsing and loading system is responsible for transforming plain text input files into in-memory data structures that other parts of Beancount can operate on. For information about the core data model, see [Core Data Model](#2), and for booking system details, see [Booking System](#3.2).

## Overview

The parsing and loading system performs these key tasks:

1. Reading input files and handling includes
2. Tokenizing input (lexical analysis)
3. Parsing tokens according to the grammar 
4. Building Beancount directives and entries
5. Applying plugins and transformations
6. Booking transactions (cost basis calculations)
7. Validating the resulting entries

The entire process converts plain text files into a list of directive entries, which represent transactions, balance assertions, account open/close directives, and other financial events.

## Architecture

The parsing and loading system consists of several key components that work together to process Beancount input files:

```mermaid
flowchart TD
    subgraph "Parsing"
        direction LR
        file[".beancount Files"] --> lexer["Lexer (C)"]
        lexer --> tokens["Tokens"]
        tokens --> parser["Parser (C)"]
        parser --> builder["Builder (Python)"]
        builder --> entries["Raw Entries"]
    end
    
    subgraph "Loading"
        direction LR
        entries --> includes["Process Includes"]
        includes --> plugins["Apply Plugins"]
        plugins --> booking["Booking"]
        booking --> validation["Validation"]
        validation --> finalEntries["Final Entries"]
    end
```

Sources: [beancount/parser/parser.py:1-108](), [beancount/parser/lexer.l:1-18](), [beancount/parser/grammar.y:1-58]()

### Parsing Flow

Here's a detailed view of how the parsing system processes an input file:

```mermaid
graph TD
    subgraph "Parser Components"
        direction TB
        Input["Beancount Input File"] --> Lexer["Lexer (lexer.l)"]
        Lexer --> |"DATE, ACCOUNT, etc."| Parser["Parser (grammar.y)"]
        Parser --> Builder["Builder (grammar.py)"]
        
        Builder --> Output1["Entries"]
        Builder --> Output2["Errors"]
        Builder --> Output3["Options Map"]
    end
    
    subgraph "Implementation Details"
        direction TB
        Lexer --> |"generates"| Tokens["Tokens:
          - DATE: 2013-05-18
          - ASTERISK: *
          - STRING: Nice dinner
          - ACCOUNT: Expenses:Food
          - NUMBER: 100.00
          - CURRENCY: USD"]
        
        Parser --> |"applies rules for"| Rules["Grammar Rules:
          - Transaction
          - Balance
          - Open/Close
          - Posting
          - etc."]
        
        Builder --> |"creates"| Objects["Beancount Objects:
          - Transaction
          - Posting
          - Balance
          - Open
          - Close
          - etc."]
    end
```

Sources: [beancount/parser/lexer.l:78-186](), [beancount/parser/grammar.y:139-206](), [beancount/parser/grammar.py:1-144]()

## Lexical Analysis

The lexer is implemented in C using Flex, which scans the input file character by character and produces tokens. These tokens represent fundamental elements of the Beancount syntax, such as dates, account names, currency symbols, numbers, and strings.

Key token types include:

| Token Type | Description | Example | 
|------------|-------------|---------|
| DATE | Calendar date | 2013-05-18 |
| ACCOUNT | Account name | Assets:Checking |
| CURRENCY | Currency name | USD, AAPL |
| NUMBER | Decimal number | 123.45 |
| STRING | Quoted string | "Dinner at Restaurant" |
| TXN, BALANCE, etc. | Keywords | txn, balance |
| INDENT | Indentation | (spaces) |

The lexer also handles:
- Comments (lines starting with semicolons)
- Whitespace and indentation
- Special characters like @, {, }, #, ^

Sources: [beancount/parser/lexer.l:121-294](), [beancount/parser/lexer_test.py:53-178]()

## Syntactic Analysis

The parser is implemented in C using Bison, which takes the token stream from the lexer and applies grammar rules to build structured data. It constructs a parse tree according to the Beancount grammar, which defines the syntax for transactions, balance assertions, accounts, and other directives.

A simplified view of the grammar structure:

```mermaid
graph TD
    subgraph "Grammar Hierarchy"
        direction TB
        file["File"] --> declarations["Declarations"]
        declarations --> |"zero or more"| entry["Entry"]
        
        entry --> transaction["Transaction"]
        entry --> open["Open"]
        entry --> close["Close"]
        entry --> balance["Balance"]
        entry --> other["Other directives..."]
        
        transaction --> |"has"| postings["Postings"]
        postings --> |"zero or more"| posting["Posting"]
        
        posting --> account["Account"]
        posting --> |"optional"| amount["Amount"]
        posting --> |"optional"| costSpec["Cost Spec"]
        posting --> |"optional"| priceAnnotation["Price Annotation"]
    end
```

Sources: [beancount/parser/grammar.y:353-870](), [beancount/parser/grammar_test.py:63-216]()

## The Builder Pattern

The parser uses a Builder pattern to construct Beancount objects from the parsed tokens. The `Builder` class in `grammar.py` provides methods that are called by the parser to create and accumulate various Beancount entities.

Key responsibilities of the Builder:
- Creating Beancount directive objects (Transaction, Balance, Open, etc.)
- Handling metadata for entries
- Managing tags and links
- Tracking and reporting parsing errors
- Building the options map

Sources: [beancount/parser/grammar.py:145-209](), [beancount/parser/grammar_test.py:259-336]()

## Special Parser Features

### Incomplete Entries and MISSING Values

The parser produces "incomplete" entries that may contain placeholder values (represented by the `MISSING` constant) for attributes that need to be calculated later during the booking phase:

```
Assets:Account                    USD  # Missing number
Assets:Account         MISSING    USD  # Internal representation
```

These incomplete entries are later completed during the booking process, which calculates missing values based on the other entries in the file.

Sources: [beancount/parser/parser.py:1-108]()

### Metadata and Options

The parser also processes metadata (key-value pairs associated with entries) and options (global settings for the Beancount file). These are accumulated in the Builder and returned as part of the parsing results.

## Loading Process

The loading process extends beyond parsing to handle file includes, apply plugins, perform booking, and validate entries. This is coordinated by functions in the `loader.py` module.

Key loading steps:

1. **Parsing**: Convert input files to raw entries
2. **Include Processing**: Load and merge included files
3. **Plugin Application**: Apply transformations via plugins
4. **Booking**: Calculate missing values and match inventory lots
5. **Validation**: Verify the correctness of all entries

Sources: [beancount/loader_test.py:112-141]()

### Include Directives

The `include` directive allows Beancount files to reference other files, creating a hierarchical structure. The loader recursively processes included files, merging their entries with the main file.

Sources: [beancount/parser/grammar.py:422-430]()

### Plugin System

Plugins are Python modules that can transform the list of entries. They can add, modify, or remove entries, and are specified in the input file using the `plugin` directive. The loader applies these plugins in the order they are specified.

Sources: [beancount/parser/grammar.py:432-442]()

## Error Handling

The parsing and loading system carefully tracks and reports errors at different stages:

1. **Lexical Errors**: Invalid tokens or characters
2. **Syntax Errors**: Invalid grammar structures
3. **Semantic Errors**: Valid syntax but invalid meaning
4. **Loading Errors**: Problems with includes or plugins

Errors are accumulated and returned along with the entries and options, rather than immediately raising exceptions. This allows for a more comprehensive error report.

Sources: [beancount/parser/grammar.py:246-267](), [beancount/parser/lexer.py:21-44]()

## Parsing and Loading API

The main functions for parsing and loading Beancount files are:

- `parser.parse_file()`: Parse a single file
- `parser.parse_string()`: Parse a string containing Beancount data
- `loader.load_file()`: Load a file and apply the full processing pipeline
- `loader.load_string()`: Load from a string and apply the full pipeline

Example of the results from these functions:

```python
# Result format:
# (entries, errors, options_map)

# Where:
# - entries: List of directive entries (Transaction, Balance, etc.)
# - errors: List of error objects
# - options_map: Dictionary of options
```

Sources: [beancount/parser/parser_test.py:72-112](), [beancount/loader_test.py:112-141]()

## Summary

The parsing and loading system is the foundation of Beancount, transforming human-readable text files into structured data that can be processed by the rest of the system. It handles the complex task of turning financial transactions written in a domain-specific language into well-structured Python objects.

The use of a C-based lexer and parser (implemented with Flex and Bison) provides efficient processing, while the Python-based Builder and loader offer flexibility for handling the complex semantics of financial data.

---

# Page: Lexer and Grammar

# Lexer and Grammar

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [beancount/core/amount_test.py](beancount/core/amount_test.py)
- [beancount/ops/summarize_test.py](beancount/ops/summarize_test.py)
- [beancount/parser/grammar.py](beancount/parser/grammar.py)
- [beancount/parser/grammar.y](beancount/parser/grammar.y)
- [beancount/parser/grammar_test.py](beancount/parser/grammar_test.py)
- [beancount/parser/lexer.l](beancount/parser/lexer.l)
- [beancount/parser/lexer.py](beancount/parser/lexer.py)
- [beancount/parser/lexer_test.py](beancount/parser/lexer_test.py)
- [beancount/parser/parser.c](beancount/parser/parser.c)
- [beancount/parser/parser.h](beancount/parser/parser.h)
- [beancount/parser/parser.py](beancount/parser/parser.py)
- [meson.build](meson.build)
- [meson.options](meson.options)
- [tools/generate_unicode_category_regexps.py](tools/generate_unicode_category_regexps.py)

</details>



## Purpose and Scope

This page documents Beancount's C-based lexer and grammar implementation, which converts plain text Beancount files into internal data structures. The parser uses Flex for lexical analysis and Bison for grammar parsing, wrapped in a Python C extension for integration with the rest of the system.

For information about what happens after parsing (booking, interpolation, validation), see [Booking System](#3.2) and [Interpolation and Validation](#3.4). For the higher-level loading process that invokes the parser, see [Loader and Caching](#3.3).

---

## Architecture Overview

The parsing system follows a three-stage pipeline: tokenization → grammar parsing → entry construction.

```mermaid
graph TB
    Input["Beancount Text File<br/>.beancount"]
    Lexer["Flex Lexer<br/>lexer.l<br/>yylex()"]
    Parser["Bison Parser<br/>grammar.y<br/>yyparse()"]
    Builder["Python Builder<br/>grammar.Builder"]
    Entries["Directive Objects<br/>Transaction, Open, Balance, etc."]
    
    Input --> Lexer
    Lexer -->|"Tokens:<br/>DATE, ACCOUNT, NUMBER"| Parser
    Parser -->|"Builder callbacks:<br/>transaction(), open(), balance()"| Builder
    Builder --> Entries
    
    ErrorLex["Lexer Errors<br/>LexerError"]
    ErrorParse["Parser Errors<br/>ParserSyntaxError"]
    
    Lexer -.->|"Invalid tokens"| ErrorLex
    Parser -.->|"Syntax errors"| ErrorParse
```

**Sources:** [beancount/parser/lexer.l](), [beancount/parser/grammar.y](), [beancount/parser/grammar.py:145-175]()

---

## Lexer Implementation

### Overview

The lexer is implemented in [beancount/parser/lexer.l]() using Flex. It scans UTF-8 encoded text and produces tokens consumed by the grammar parser. The lexer is reentrant and thread-safe.

### Token Types

The lexer generates the following categories of tokens:

| Token Type | Description | Example Input | Semantic Value |
|------------|-------------|---------------|----------------|
| `DATE` | ISO 8601 date | `2024-01-15` | Python `datetime.date` object |
| `ACCOUNT` | Account name | `Assets:Checking` | Interned string |
| `CURRENCY` | Currency/commodity | `USD`, `/NQH21` | String |
| `NUMBER` | Decimal number | `123.45`, `1,234.56` | Python `Decimal` object |
| `STRING` | Quoted string | `"Description"` | String with escapes processed |
| `TAG` | Transaction tag | `#trip` | String (without `#` prefix) |
| `LINK` | Transaction link | `^invoice-123` | String (without `^` prefix) |
| `KEY` | Metadata key | `location:` | String |
| `FLAG` | Single-char flag | `!`, `&`, `?`, `%` | Character |
| `CAPITAL` | Single capital letter | `P`, `C` | Character (can be flag or currency) |
| Keywords | Directive types | `open`, `close`, `balance` | Token type only |

**Sources:** [beancount/parser/lexer.l:164-303](), [beancount/parser/tokens.h]()

### Lexer Architecture

```mermaid
graph LR
    File["File Object<br/>io.BaseIO"]
    Scanner["yylex_new()<br/>yyscan_t scanner"]
    Extra["yyextra_t<br/>filename, missing_obj"]
    YYInput["YY_INPUT macro<br/>pyfile_read_into()"]
    Tokens["Token Stream<br/>(YYSTYPE, YYLTYPE)"]
    
    File --> YYInput
    YYInput --> Scanner
    Extra -.->|"Attached to"| Scanner
    Scanner --> Tokens
    
    Init["yylex_initialize()"]
    Free["yylex_free()"]
    
    Init -.->|"Setup"| Scanner
    Free -.->|"Cleanup"| Scanner
```

**Sources:** [beancount/parser/lexer.l:30-76](), [beancount/parser/lexer.l:333-405]()

### Pattern Matching Rules

#### Account Names
Accounts match the pattern `{ACCOUNTTYPE}(:{ACCOUNTNAME})+` where:
- `ACCOUNTTYPE`: Starts with uppercase letter or UTF-8 character, contains letters, digits, hyphens
- `ACCOUNTNAME`: Starts with uppercase letter/digit or UTF-8, contains letters, digits, hyphens

**Sources:** [beancount/parser/lexer.l:129-274]()

#### Currency/Commodity Names
Two patterns are supported:
1. **Letter-start:** `[A-Z][A-Z0-9\'\.\_\-]*[A-Z0-9]` - Examples: `USD`, `AAPL`, `NT.TO`
2. **Slash-start:** `\/[A-Z0-9\'\.\_\-]*[A-Z]([A-Z0-9\'\.\_\-]*[A-Z0-9])?` - Examples: `/NQH21`, `/6J`

These patterns must contain at least one letter and end with a letter or number.

**Sources:** [beancount/parser/lexer.l:166-208]()

#### Numbers
Numbers match `([0-9]+|[0-9][0-9,]+[0-9])(\.[0-9]*)?`, supporting:
- Integer: `123`
- Decimal: `123.45`
- With commas: `1,234.56` (commas must separate groups of three digits)

Negative numbers are handled as a `MINUS` token followed by a `NUMBER` token.

**Sources:** [beancount/parser/lexer.l:282-284]()

### UTF-8 Support

The lexer implements full UTF-8 support using explicit byte patterns:

```c
UTF-8-1         [\x80-\xbf]
UTF-8-2         [\xc2-\xdf]{UTF-8-1}
UTF-8-3         \xe0[\xa0-\xbf]{UTF-8-1}|[\xe1-\xec]{UTF-8-1}{UTF-8-1}|...
UTF-8-4         \xf0[\x90-\xbf]{UTF-8-1}{UTF-8-1}|...
```

Account names and account types can contain any UTF-8 character outside the ASCII range.

**Sources:** [beancount/parser/lexer.l:121-131]()

### Input Reading

The lexer reads from Python file objects using custom input handling:

```mermaid
graph TB
    PyFile["Python File Object<br/>io.BaseIO / file-like"]
    ReadInto["pyfile_read_into()<br/>YY_INPUT macro"]
    Buffer["Flex Input Buffer<br/>char* buf"]
    PyPy["PyPy Check"]
    CPython["CPython Path<br/>PyMemoryView + readinto()"]
    PyPyPath["PyPy Path<br/>read() + memcpy()"]
    
    PyFile --> ReadInto
    ReadInto --> PyPy
    PyPy -->|"Not PyPy"| CPython
    PyPy -->|"Is PyPy"| PyPyPath
    CPython --> Buffer
    PyPyPath --> Buffer
```

The PyPy path uses `read()` because PyPy does not support `readinto()` on memory views.

**Sources:** [beancount/parser/lexer.l:99-104](), [beancount/parser/lexer.l:444-498]()

### Error Handling

When the lexer encounters invalid input:
1. Uses the `<INVALID>` state to consume characters until whitespace
2. Calls `build_lexer_error()` to report the error via the builder
3. Returns `YYerror` token to continue parsing

**Sources:** [beancount/parser/lexer.l:308-325](), [beancount/parser/lexer.l:407-426]()

### Special Line Handling

Lines starting with certain characters are ignored to support org-mode and prose:
- `*` - Org-mode titles
- `:` - Org-mode drawers  
- `#` - Comments (though `#tag` syntax takes precedence)
- Flag characters (`!`, `&`, `?`, `%`)

**Sources:** [beancount/parser/lexer.l:304-305]()

---

## Grammar Implementation

### Overview

The grammar is specified in [beancount/parser/grammar.y]() using Bison. It defines the syntactic structure of Beancount files and invokes Python builder methods to construct directive objects.

### Grammar Structure

```mermaid
graph TB
    File["file<br/>(start symbol)"]
    Entries["declarations"]
    Entry["entry"]
    
    File --> Entries
    Entries -->|"list"| Entry
    
    Entry --> Txn["transaction"]
    Entry --> Open["open"]
    Entry --> Close["close"]
    Entry --> Balance["balance"]
    Entry --> Other["pad, price, note,<br/>document, event, etc."]
    
    Txn --> TxnLine["DATE txn txn_strings<br/>tags_links"]
    Txn --> Postings["posting_or_kv_list"]
    
    Postings --> Posting["posting"]
    Postings --> KV["key_value"]
    
    Posting --> Account["account"]
    Posting --> Amount["incomplete_amount"]
    Posting --> Cost["cost_spec"]
    Posting --> Price["price_annotation"]
```

**Sources:** [beancount/parser/grammar.y:277-690]()

### Entry Types

The grammar supports these directive types:

| Directive | Grammar Rule | Builder Method | Purpose |
|-----------|--------------|----------------|---------|
| `open` | `DATE OPEN account currency_list opt_booking` | `Builder.open()` | Open an account |
| `close` | `DATE CLOSE account` | `Builder.close()` | Close an account |
| `commodity` | `DATE COMMODITY currency` | `Builder.commodity()` | Declare a commodity |
| `balance` | `DATE BALANCE account amount_tolerance` | `Builder.balance()` | Balance assertion |
| `pad` | `DATE PAD account account` | `Builder.pad()` | Pad directive |
| `transaction` | `DATE txn txn_strings tags_links posting_or_kv_list` | `Builder.transaction()` | Transaction |
| `price` | `DATE PRICE currency amount` | `Builder.price()` | Price directive |
| `event` | `DATE EVENT STRING STRING` | `Builder.event()` | Event |
| `note` | `DATE NOTE account STRING tags_links` | `Builder.note()` | Note |
| `document` | `DATE DOCUMENT account filename tags_links` | `Builder.document()` | Document |
| `query` | `DATE QUERY STRING STRING` | `Builder.query()` | Query |
| `custom` | `DATE CUSTOM STRING custom_value_list` | `Builder.custom()` | Custom directive |

**Sources:** [beancount/parser/grammar.y:571-691]()

### Transaction Grammar

The transaction rule is the most complex:

```
transaction:
  DATE txn txn_strings tags_links eol posting_or_kv_list
```

Components:
- **`DATE`**: Transaction date (required)
- **`txn`**: Flag character (`*`, `!`, `txn` keyword, or capital letter)
- **`txn_strings`**: 0-2 strings (payee and/or narration)
- **`tags_links`**: Accumulated `#tags` and `^links`
- **`posting_or_kv_list`**: List of postings and/or key-value metadata

**Sources:** [beancount/parser/grammar.y:397-402]()

### Posting Grammar

Postings have four variants:

```
posting:
  INDENT optflag account incomplete_amount cost_spec eol
  INDENT optflag account incomplete_amount cost_spec AT price_annotation eol
  INDENT optflag account incomplete_amount cost_spec ATAT price_annotation eol
  INDENT optflag account eol
```

The `incomplete_amount` can be:
- Full amount: `100 USD`
- Amount with missing number: `USD` (becomes `Amount(MISSING, "USD")`)
- Missing entirely: (becomes `MISSING`)

**Sources:** [beancount/parser/grammar.y:430-450]()

### Cost Specification

The `cost_spec` rule handles cost basis specification within `{...}` or `{{...}}`:

```mermaid
graph TB
    CostSpec["cost_spec"]
    Empty["Empty<br/>None"]
    SingleCurly["{ cost_comp_list }"]
    DoubleCurly["{{ cost_comp_list }}"]
    
    CostSpec --> Empty
    CostSpec --> SingleCurly
    CostSpec --> DoubleCurly
    
    Components["cost_comp_list"]
    CompAmount["compound_amount<br/>(number # number currency)"]
    CompDate["DATE"]
    CompLabel["STRING (label)"]
    CompMerge["ASTERISK (*)<br/>merge cost"]
    
    SingleCurly --> Components
    DoubleCurly --> Components
    Components --> CompAmount
    Components --> CompDate
    Components --> CompLabel
    Components --> CompMerge
```

The builder method `cost_spec()` returns a `CostSpec` object with fields:
- `number_per`: Per-unit cost (may be `MISSING`)
- `number_total`: Total cost (may be `None`)
- `currency`: Cost currency (may be `MISSING`)
- `date`: Lot date (may be `None`)
- `label`: Lot label (may be `None`)
- `merge`: Boolean for merge cost (`*`)

**Sources:** [beancount/parser/grammar.y:641-690](), [beancount/parser/grammar.py:503-611]()

### Number Expressions

The grammar supports arithmetic expressions for numbers:

```
number_expr:
  NUMBER
  | number_expr PLUS number_expr
  | number_expr MINUS number_expr
  | number_expr ASTERISK number_expr
  | number_expr SLASH number_expr
  | MINUS number_expr %prec NEGATIVE
  | PLUS number_expr %prec NEGATIVE
  | LPAREN number_expr RPAREN
```

This allows input like: `Assets:Account  (100 + 50) * 1.5 USD`

**Sources:** [beancount/parser/grammar.y:316-350]()

### Builder Callbacks

The grammar uses the `BUILDY` macro to invoke builder methods:

```c
#define BUILDY(clean, target, method_name, format, ...)
  target = PyObject_CallMethod(builder, method_name, "Oi" format,
                               FILENAME, LINENO, ## __VA_ARGS__);
  clean;
  if (target == NULL) {
      build_grammar_error_from_exception(&yyloc, builder);
      YYERROR;
  }
```

This pattern:
1. Calls the Python builder method
2. Cleans up reference counts
3. Handles exceptions by converting them to parser errors
4. Continues parsing after errors

**Sources:** [beancount/parser/grammar.y:72-79]()

### Error Recovery

When a syntax error occurs:
1. `yyerror()` is called with the error location and message
2. The error is passed to `Builder.build_grammar_error()`
3. The builder accumulates the error in `self.errors`
4. Parsing continues to find more errors

**Sources:** [beancount/parser/grammar.y:120-132]()

---

## Python Builder Interface

### Builder Class

The `Builder` class in [beancount/parser/grammar.py:145-234]() serves as the bridge between the C parser and Python data structures.

```mermaid
graph TB
    Builder["grammar.Builder"]
    
    State["State:<br/>• entries: list<br/>• errors: list<br/>• options: dict<br/>• tags: list<br/>• meta: dict<br/>• accounts: dict<br/>• account_regexp<br/>• dcontext"]
    
    Methods["Builder Methods"]
    Transaction["transaction(date, flag, strings, tags_links, postings)"]
    Open["open(date, account, currencies, booking, kvlist)"]
    Balance["balance(date, account, amount, tolerance, kvlist)"]
    Amount["amount(number, currency)"]
    Posting["posting(account, units, cost, price, istotal, flag)"]
    Account["account(account_string)"]
    
    Builder --> State
    Builder --> Methods
    Methods --> Transaction
    Methods --> Open
    Methods --> Balance
    Methods --> Amount
    Methods --> Posting
    Methods --> Account
    
    Finalize["finalize() →<br/>(entries, errors, options)"]
    Builder --> Finalize
```

**Sources:** [beancount/parser/grammar.py:145-234]()

### Key Builder Methods

#### `transaction()`
Constructs a `Transaction` directive from parsed components:
- Processes `txn_strings` to extract payee and narration
- Merges tags from `tags_links` and pushed tags
- Merges metadata from key-value pairs and pushed metadata
- Creates postings list

**Sources:** [beancount/parser/grammar.py:938-1046]()

#### `posting()`
Creates a `Posting` with:
- Account name (validated)
- Units (may be `MISSING` or have `MISSING` components)
- Cost specification (`CostSpec` object)
- Price annotation (may be `MISSING` or have `MISSING` components)
- Per-posting flag

Validates that:
- Prices are not negative
- Total price syntax is valid

**Sources:** [beancount/parser/grammar.py:868-922]()

#### `cost_spec()`
Converts `cost_comp_list` into a `CostSpec` namedtuple:
- Handles compound amounts (per-unit and total)
- Handles dates and labels
- Validates no duplicates
- Distinguishes `{...}` from `{{...}}` syntax

**Sources:** [beancount/parser/grammar.py:503-611]()

#### `amount()`
Creates an `Amount` and updates the display context:
```python
def amount(self, filename, lineno, number, currency):
    self._dcupdate(number, currency)
    return Amount(number, currency)
```

The `_dcupdate()` method tracks the precision of numbers for later display formatting.

**Sources:** [beancount/parser/grammar.py:461-475]()

### Tag and Metadata Stack

The builder maintains stacks for pushed tags and metadata:

| Feature | Directive | State | Purpose |
|---------|-----------|-------|---------|
| Tags | `pushtag #tag` / `poptag #tag` | `self.tags: list` | Apply tags to subsequent transactions |
| Metadata | `pushmeta key: value` / `popmeta key:` | `self.meta: dict[str, list]` | Apply metadata to subsequent directives |

These allow block-level tagging/metadata without repeating on each transaction.

**Sources:** [beancount/parser/grammar.py:307-365]()

### Account Name Validation

Account names are validated against a regex built from options:
```python
self.account_regexp = valid_account_regexp(self.options)
```

The regex ensures accounts start with one of the valid account type names (Assets, Liabilities, etc.) and follow the naming rules.

Account names are also interned in `self.accounts` to reduce memory usage.

**Sources:** [beancount/parser/grammar.py:109-128](), [beancount/parser/grammar.py:276-293]()

### Display Context Building

The builder accumulates precision information as numbers are parsed:
```python
self.display_context_update(number, currency)
```

This builds a `DisplayContext` that tracks the maximum precision seen for each currency, used later for formatting output.

**Sources:** [beancount/parser/grammar.py:171-178]()

---

## Python Parser Interface

### Parser Class

The C extension module `_parser` provides a `Parser` class:

```mermaid
graph LR
    ParserClass["_parser.Parser"]
    Builder["builder<br/>(Python object)"]
    Scanner["scanner<br/>(yyscan_t)"]
    
    ParserClass -->|"holds"| Builder
    ParserClass -->|"holds"| Scanner
    
    ParseMethod["parse(file, filename, lineno)<br/>→ None"]
    LexMethod["lex(file, filename, lineno)<br/>→ iterator"]
    
    ParserClass --> ParseMethod
    ParserClass --> LexMethod
    
    ParseMethod -.->|"calls"| YYParse["yyparse(scanner, builder)"]
    LexMethod -.->|"calls"| YYLex["yylex() repeatedly"]
```

**Sources:** [beancount/parser/parser.c:19-261]()

### High-Level Python API

The module [beancount/parser/parser.py]() provides convenience functions:

#### `parse_file()`
```python
def parse_file(file, report_filename=None, report_firstline=1, 
               encoding=None, debug=False, **kw):
    # Opens file, creates Builder, invokes Parser
    return (entries, errors, options_map)
```

**Sources:** [beancount/parser/parser.py:188-227]()

#### `parse_string()`
```python
def parse_string(string, report_filename=None, dedent=False, **kw):
    # Wraps string in BytesIO, calls parse_file()
    return (entries, errors, options_map)
```

**Sources:** [beancount/parser/parser.py:230-255]()

#### `parse_doc()`
Decorator for test functions that parses the function's docstring:
```python
@parser.parse_doc()
def test_example(self, entries, errors, options_map):
    """
    2024-01-15 * "Test transaction"
      Assets:Checking  100 USD
      Income:Salary   -100 USD
    """
    self.assertEqual(len(entries), 1)
```

**Sources:** [beancount/parser/parser.py:258-320]()

### Token Iteration

The parser can be used as an iterator to examine tokens:
```python
builder = grammar.Builder()
parser = _parser.Parser(builder)
for token_name, lineno, matched_bytes, value in parser.lex(file):
    print(f"{token_name}: {value}")
```

**Sources:** [beancount/parser/parser.c:162-204](), [beancount/parser/lexer.py:47-86]()

---

## Build Process

### Flex and Bison Invocation

The build system ([meson.build]()) handles code generation:

```mermaid
graph TB
    LexerL["beancount/parser/lexer.l<br/>(Flex source)"]
    GrammarY["beancount/parser/grammar.y<br/>(Bison source)"]
    
    FlexGen["flex_gen generator<br/>--outfile --header-file"]
    BisonGen["bison_gen generator<br/>--report=itemset --verbose"]
    
    LexerL --> FlexGen
    GrammarY --> BisonGen
    
    LexerC["lexer.c"]
    LexerH["lexer.h"]
    GrammarC["grammar.c"]
    GrammarH["grammar.h"]
    
    FlexGen --> LexerC
    FlexGen --> LexerH
    BisonGen --> GrammarC
    BisonGen --> GrammarH
    
    Sources["Other C sources:<br/>• decimal.c<br/>• parser.c<br/>• tokens.c"]
    
    Extension["_parser.so<br/>(Python extension)"]
    
    LexerC --> Extension
    GrammarC --> Extension
    Sources --> Extension
```

**Sources:** [meson.build:215-246]()

### Version Requirements

| Tool | Minimum Version | Purpose |
|------|-----------------|---------|
| Bison | 3.8.0 | Grammar parser generator |
| Flex | 2.6.4 | Lexer generator |
| Python | 3.9 | Runtime |

**Sources:** [meson.build:3-4]()

### Source Hash Verification

The build system computes a hash of parser source files and embeds it in the extension:
```python
parser_source_hash = run_command(
    [py, '-c', 'from hashsrc import hash_parser_source_files; print(...)'],
    ...
)
add_project_arguments('-DPARSER_SOURCE_HASH=@0@'.format(parser_source_hash), ...)
```

At import time, the module verifies this hash matches to ensure the installed extension corresponds to the current source code.

**Sources:** [meson.build:198-209](), [beancount/parser/parser.py:139-141]()

### Platform-Specific Handling

Windows builds require the `YY_NO_UNISTD_H` flag:
```python
if host_machine.system() == 'windows'
    add_project_arguments('-DYY_NO_UNISTD_H', language: 'c')
endif
```

**Sources:** [meson.build:211-213]()

---

## Error Handling

### Error Types

The system defines three error types:

| Error Type | Module | Purpose | Example |
|------------|--------|---------|---------|
| `LexerError` | lexer.py | Invalid tokens | `"Invalid token: '`'"` |
| `ParserSyntaxError` | grammar.py | Syntax errors | `"syntax error, unexpected DATE"` |
| `ParserError` | grammar.py | Semantic errors | `"Invalid account name: Assets:foo"` |

All are `NamedTuple` subclasses with `source` (metadata), `message`, and `entry` fields.

**Sources:** [beancount/parser/lexer.py:21-27](), [beancount/parser/grammar.py:47-62]()

### Error Accumulation

Errors are accumulated in the `Builder.errors` list and never raise exceptions during parsing. This allows finding multiple errors in a single parse pass:

```python
builder = grammar.Builder()
parser = _parser.Parser(builder)
parser.parse(file)
entries, errors, options = builder.finalize()
# errors may contain multiple issues
```

**Sources:** [beancount/parser/grammar.py:180-215]()

### Exception Handling in Builder

When a builder method raises an exception, it's caught and converted to a `ParserSyntaxError`:
```c
if (target == NULL) {
    build_grammar_error_from_exception(&yyloc, builder);
    YYERROR;
}
```

The `build_grammar_error_from_exception()` function fetches the Python exception context and creates an error object.

**Sources:** [beancount/parser/grammar.y:86-118]()

---

## Testing

### Lexer Tests

[beancount/parser/lexer_test.py]() provides comprehensive lexer testing:

| Test Category | Example Test | Purpose |
|--------------|--------------|---------|
| Token recognition | `test_lex_iter()` | Verify all token types |
| Unicode support | `test_lex_unicode_account()` | UTF-8 account names |
| Number parsing | `test_valid_commas_in_number()` | Comma formatting |
| Currency patterns | `test_currency_dash()` | Futures symbols |
| Error handling | `test_invalid_token()` | Invalid input recovery |
| String literals | `test_string_escaped()` | Escape sequences |

The `@lex_tokens` decorator parses the test function's docstring and passes tokens to the test.

**Sources:** [beancount/parser/lexer_test.py]()

### Grammar Tests

[beancount/parser/grammar_test.py]() tests grammar parsing:

| Test Category | Example Test | Purpose |
|--------------|--------------|---------|
| Entry types | `test_entry_transaction_one_string()` | Each directive type |
| Incomplete input | `test_entry_transaction_imbalance()` | Missing postings |
| Tags/links | `test_tag_left_unclosed()` | Push/pop mechanics |
| Metadata | `test_pushmeta_normal()` | Push/pop metadata |
| Multiline | `test_multiline_narration()` | String continuations |
| Error recovery | `test_lexer_default_rule_2()` | Continue after errors |

The `@parser.parse_doc()` decorator parses the docstring and provides entries/errors to the test.

**Sources:** [beancount/parser/grammar_test.py]()

---

## Performance Considerations

### Why C Implementation?

The parser is implemented in C for performance:
- Lexer tokenizes at native speed (no Python bytecode overhead)
- Grammar rules execute compiled C code
- Only builder callbacks cross the C/Python boundary
- Typical files parse in milliseconds

From the system overview: "importance: 172.41" indicates this is a critical performance component.

**Sources:** Overview diagrams

### Memory Optimization

The parser uses several memory optimization techniques:

1. **Account name interning**: Account strings are deduplicated in `Builder.accounts`
   ```python
   return self.accounts.setdefault(account, account)
   ```

2. **Reference counting discipline**: The `DECREF()` macro ensures proper cleanup
   ```c
   #define DECREF(...) _CC_FUNC(Py_DECREF, __VA_ARGS__)
   ```

3. **Reentrant scanner**: Multiple files can be parsed concurrently with separate scanner states

**Sources:** [beancount/parser/grammar.py:291-293](), [beancount/parser/grammar.y:134]()

### Caching

While the parser itself doesn't cache, the loader ([Loader and Caching](#3.3)) uses pickle caching to avoid re-parsing unchanged files. The parser's source hash is used to invalidate the cache when the parser implementation changes.

**Sources:** [meson.build:198-209]()

---

# Page: Booking System

# Booking System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGES](CHANGES)
- [Makefile](Makefile)
- [TODO](TODO)
- [beancount/core/account.py](beancount/core/account.py)
- [beancount/core/account_types.py](beancount/core/account_types.py)
- [beancount/core/amount.py](beancount/core/amount.py)
- [beancount/core/data.py](beancount/core/data.py)
- [beancount/core/getters.py](beancount/core/getters.py)
- [beancount/core/inventory.py](beancount/core/inventory.py)
- [beancount/core/inventory_test.py](beancount/core/inventory_test.py)
- [beancount/core/number.py](beancount/core/number.py)
- [beancount/core/number_test.py](beancount/core/number_test.py)
- [beancount/core/position.py](beancount/core/position.py)
- [beancount/core/prices.py](beancount/core/prices.py)
- [beancount/core/realization.py](beancount/core/realization.py)
- [beancount/loader.py](beancount/loader.py)
- [beancount/loader_test.py](beancount/loader_test.py)
- [beancount/parser/booking_full.py](beancount/parser/booking_full.py)
- [beancount/parser/booking_full_test.py](beancount/parser/booking_full_test.py)
- [beancount/parser/booking_method.py](beancount/parser/booking_method.py)
- [pyproject.toml](pyproject.toml)

</details>



The Booking System in Beancount is responsible for matching inventory reductions (like selling assets) against existing positions in an account's inventory. This critical component determines which specific lots are being sold or reduced, enabling accurate cost basis tracking and capital gains calculation. 

This document explains how the booking system works, which is crucial for correctly handling investments, commodities with cost basis information, and any transactions involving inventory tracking. For information about Inventory Management in general, see [Inventory Management](#2.2).

## Booking in the Beancount Pipeline

```mermaid
flowchart TD
    subgraph "Beancount Processing Pipeline"
        A["Parsed Entries"] --> B["Loader"]
        B --> C["Booking System"]
        C --> D["Interpolation"]
        D --> E["Validation"]
        E --> F["Final Entries"]
    end
```

Sources: [beancount/loader.py:304-307](). [beancount/parser/booking_full.py:108-116]()

## Core Concepts

Booking is the process of matching postings that reduce an inventory (e.g., selling shares) with specific lots in the existing inventory. When you have multiple lots of the same commodity acquired at different costs or dates, booking determines which specific lots are being reduced.

For example, if you have acquired 10 shares of AAPL on different dates at different prices, when you sell 5 shares, the booking system determines which specific lot(s) those 5 shares come from, which affects your capital gains.

```mermaid
flowchart TD
    subgraph "Account Inventory Before"
        B1["10 AAPL {100 USD, 2023-01-01}"]
        B2["15 AAPL {110 USD, 2023-02-15}"]
    end
    
    T["Transaction: -12 AAPL"]
    
    subgraph "Booking Method: FIFO"
        FIFO["Apply FIFO"]
        FIFO --> F1["-10 AAPL {100 USD, 2023-01-01}"]
        FIFO --> F2["-2 AAPL {110 USD, 2023-02-15}"]
    end
    
    subgraph "Account Inventory After"
        A1["0 AAPL {100 USD, 2023-01-01}"]
        A2["13 AAPL {110 USD, 2023-02-15}"]
    end
    
    B1 --> T
    B2 --> T
    T --> FIFO
    FIFO --> A1
    FIFO --> A2
```

Sources: [beancount/parser/booking_full.py:3-70](), [beancount/parser/booking_method.py:31-73]()

## Booking Methods

Beancount supports several booking methods that can be specified on an account:

| Method | Description |
|--------|-------------|
| `STRICT` | Rejects ambiguous matches with an error. A lot must be explicitly specified or there must be only one matching lot. |
| `STRICT_WITH_SIZE` | Like `STRICT` but disambiguates with sizes. If a lot matches the size exactly, it uses the oldest matching lot. |
| `NONE` | Disables matching and allows mixed inventories to be created. No lot matching is performed. |
| `AVERAGE` | Average cost booking: merges all matching lots before and after. |
| `FIFO` | First-in first-out. The oldest lots are used first. |
| `LIFO` | Last-in first-out. The newest lots are used first. |
| `HIFO` | Highest-in first-out. The lots with the highest cost are used first. |

Booking methods are specified in the `open` directive when creating an account:

```
2020-01-01 open Assets:Investments:Stocks FIFO
```

Sources: [beancount/core/data.py:52-77](), [beancount/parser/booking_method.py:75-261]()

## Core Data Structures

```mermaid
classDiagram
    class Position {
        +units: Amount
        +cost: Cost|CostSpec|None
        +to_string()
        +currency_pair()
    }
    
    class Amount {
        +number: Decimal
        +currency: str
        +to_string()
    }
    
    class Cost {
        +number: Decimal
        +currency: str
        +date: date
        +label: str
    }
    
    class CostSpec {
        +number_per: Decimal
        +number_total: Decimal
        +currency: str
        +date: date
        +label: str
        +merge: bool
    }
    
    class Inventory {
        +positions: dict
        +add_position(position) : Position, MatchResult
        +add_amount(amount, cost) : Position, MatchResult
        +reduce(reducer, *args)
        +average()
    }
    
    class MatchResult {
        <<enumeration>>
        CREATED
        REDUCED
        AUGMENTED
        IGNORED
    }
    
    Position *-- Amount : contains
    Position o-- Cost : may contain
    Position o-- CostSpec : may contain
    Inventory o-- Position : contains many
```

Sources: [beancount/core/position.py:28-44](), [beancount/core/position.py:128-172](), [beancount/core/amount.py:40-104](), [beancount/core/inventory.py:66-77](), [beancount/core/inventory.py:81-536]()

## Booking Process in Detail

```mermaid
flowchart TD
    A["Transaction Entry"] --> B["Categorize By Currency"]
    B --> C["Replace Currencies"]
    C --> D["Book Reductions"]
    D --> E["Interpolate Missing Data"]
    E --> F["Final Booked Transaction"]
    
    subgraph "Book Reductions Process"
        D1["Identify Inventory Reductions"] --> D2["Match Against Inventory Balance"]
        D2 --> D3{"Ambiguous Matches?"}
        D3 -->|"Yes"| D4["Apply Account's Booking Method"]
        D3 -->|"No"| D5["Create Booked Posting"]
        D4 --> D5
    end
    
    D --> D1
```

Sources: [beancount/parser/booking_full.py:119-235](), [beancount/parser/booking_method.py:31-73]()

### Detailed Steps

1. **Categorization by Currency**: Postings are grouped by currency to ensure that the balancing constraint can be applied correctly.

2. **Currency Resolution**: Missing currencies may be inferred from other postings or from account balances.

3. **Booking Reductions**: This is the core of the process:
   - Identify postings that reduce inventory (negative amount)
   - Match these against existing positions in the account's inventory
   - Apply the account's booking method if the match is ambiguous
   - Convert the posting's cost from `CostSpec` to `Cost` with specific values

4. **Interpolation**: After booking reductions, any remaining postings with missing values are filled in through interpolation.

Sources: [beancount/parser/booking_full.py:152-216](), [beancount/parser/booking_method.py:31-261]()

## Handling Ambiguous Matches

When multiple lots in an inventory could match a reduction, the booking method determines which lots to use:

```mermaid
flowchart TD
    A["Ambiguous Match"] --> B{"Which Booking Method?"}
    
    B -->|"STRICT"| C["Error: Ambiguous Matches"]
    B -->|"FIFO"| D["Select Oldest Lots First"]
    B -->|"LIFO"| E["Select Newest Lots First"]
    B -->|"HIFO"| F["Select Highest Cost Lots First"]
    B -->|"AVERAGE"| G["Average Cost of All Matching Lots"]
    B -->|"NONE"| H["Create Mixed Inventory"]
    
    D --> I["Return Booked Postings"]
    E --> I
    F --> I
    G --> I
    H --> I
```

Sources: [beancount/parser/booking_method.py:31-73](), [beancount/parser/booking_method.py:75-261]()

## The Relationship Between Booking and Interpolation

Booking and interpolation feed on each other:
- Booking converts postings with incomplete specifications to specific lots
- Interpolation can fill in missing values that might be needed for booking

For example:
- Booking can determine the cost of a reduction, which helps interpolate missing values in other postings
- Interpolation can determine the number of units, which helps booking match to the correct lots

This relationship is why the booking process first handles reductions, then applies interpolation.

Sources: [beancount/parser/booking_full.py:3-70](), [beancount/parser/booking_full.py:196-216]()

## Implementation Details

The booking implementation is spread across several files:

- `booking_full.py`: The main booking algorithm
- `booking_method.py`: Implementation of specific booking methods
- `inventory.py`: The `Inventory` class that manages positions
- `position.py`: Classes for `Position`, `Cost`, and `CostSpec`
- `data.py`: The `Booking` enum that defines available booking methods

Key functions:
- `_book`: Main entry point for the booking process
- `categorize_by_currency`: Groups postings by currency
- `book_reductions`: Books inventory reductions against existing positions
- `handle_ambiguous_matches`: Applies booking methods to resolve ambiguity

Sources: [beancount/parser/booking_full.py:119-235](), [beancount/parser/booking_method.py:31-73](), [beancount/core/inventory.py:399-455]()

## Example Usage

To specify a booking method for an account, use the `open` directive:

```
2020-01-01 open Assets:Investments:Stocks FIFO
2020-01-01 open Assets:Investments:Crypto AVERAGE
2020-01-01 open Assets:Investments:Bonds STRICT
```

To explicitly specify which lot to reduce (bypassing the booking method):

```
2020-06-15 * "Sell specific lot"
  Assets:Investments:Stocks  -10 AAPL {100.00 USD, 2020-01-15}
  Assets:Bank                1000.00 USD
```

Sources: [beancount/core/data.py:93-116](), [beancount/parser/booking_full.py:196-202]()

## Common Issues and Troubleshooting

1. **Ambiguous Matches**: When using `STRICT` booking, you'll get an error if there are multiple potential lots that could match.

2. **Insufficient Lots**: If you try to reduce more units than are available in matching lots, you'll get an error.

3. **Unintended Lot Selection**: If using `FIFO`, `LIFO`, or `HIFO`, make sure you understand which lots will be selected to avoid surprise capital gains.

4. **Mixed Inventories**: The `NONE` booking method allows mixed inventories, which can lead to unexpected results when computing gains.

Sources: [beancount/parser/booking_method.py:23-29](), [beancount/parser/booking_method.py:58-70]()

---

# Page: Loader and Caching

# Loader and Caching

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGES](CHANGES)
- [Makefile](Makefile)
- [TODO](TODO)
- [beancount/core/account.py](beancount/core/account.py)
- [beancount/core/account_types.py](beancount/core/account_types.py)
- [beancount/core/amount.py](beancount/core/amount.py)
- [beancount/core/data.py](beancount/core/data.py)
- [beancount/core/getters.py](beancount/core/getters.py)
- [beancount/core/inventory.py](beancount/core/inventory.py)
- [beancount/core/inventory_test.py](beancount/core/inventory_test.py)
- [beancount/core/number.py](beancount/core/number.py)
- [beancount/core/number_test.py](beancount/core/number_test.py)
- [beancount/core/position.py](beancount/core/position.py)
- [beancount/core/prices.py](beancount/core/prices.py)
- [beancount/core/realization.py](beancount/core/realization.py)
- [beancount/loader.py](beancount/loader.py)
- [beancount/loader_test.py](beancount/loader_test.py)
- [beancount/parser/booking_full.py](beancount/parser/booking_full.py)
- [beancount/parser/booking_full_test.py](beancount/parser/booking_full_test.py)
- [beancount/parser/booking_method.py](beancount/parser/booking_method.py)
- [pyproject.toml](pyproject.toml)

</details>



## Purpose and Scope

The loader module ([beancount/loader.py]()) is the main entry point for loading and processing Beancount ledger files. It orchestrates the complete pipeline from raw text files to validated, booked entries. This includes:

- Parsing text files and strings into directives
- Resolving include files recursively
- Caching parsed results to disk for performance
- Running plugin transformations
- Executing validation checks

For information about the parsing stage (lexer and grammar), see [3.1](#3.1). For details on booking algorithms, see [3.2](#3.2). For interpolation and validation, see [3.4](#3.4).

## Entry Point Functions

The loader provides three main entry points for loading Beancount data:

| Function | Purpose | Use Case |
|----------|---------|----------|
| `load_file()` | Load from a file path | Standard file loading with caching |
| `load_string()` | Parse from a string | Testing, dynamic content |
| `load_encrypted_file()` | Load encrypted files | Secure storage of sensitive data |

All functions return the same triple: `(entries, errors, options_map)`.

**Sources:** [beancount/loader.py:89-128](), [beancount/loader.py:131-161](), [beancount/loader.py:341-373]()

### Load File Flow

```mermaid
graph TB
    loadFile["load_file(filename)"]
    expandPath["Expand vars & make absolute"]
    checkEncrypted{"Is file<br/>encrypted?"}
    loadEncrypted["load_encrypted_file()"]
    loadCached["_load_file()<br/>(with caching)"]
    logErrors["_log_errors()"]
    return["Return (entries,<br/>errors,<br/>options_map)"]
    
    loadFile --> expandPath
    expandPath --> checkEncrypted
    checkEncrypted -->|Yes| loadEncrypted
    checkEncrypted -->|No| loadCached
    loadEncrypted --> logErrors
    loadCached --> logErrors
    logErrors --> return
```

**Sources:** [beancount/loader.py:89-128]()

## Loading Pipeline

The internal `_load()` function implements the complete loading pipeline:

```mermaid
graph TB
    start["_load(sources, log_timings,<br/>extra_validations, encoding)"]
    parseRecursive["_parse_recursive()<br/>Parse files + includes"]
    runTransforms["run_transformations()<br/>Execute plugins"]
    validate["validation.validate()<br/>Run validators"]
    finish["Return (entries,<br/>errors,<br/>options_map)"]
    
    start --> parseRecursive
    parseRecursive --> runTransforms
    runTransforms --> validate
    validate --> finish
    
    style parseRecursive fill:#f9f9f9
    style runTransforms fill:#f9f9f9
    style validate fill:#f9f9f9
```

The pipeline processes directives through several stages:

1. **Parsing**: Convert text to directive objects
2. **Transformation**: Apply plugins (PRE → USER → AUTO → POST)
3. **Validation**: Check constraints and generate errors

**Sources:** [beancount/loader.py:440-562]()

## Include File Handling

The `_parse_recursive()` function handles recursive include file resolution:

```mermaid
graph TB
    start["_parse_recursive(sources)"]
    initState["Initialize:<br/>• entries = []<br/>• parse_errors = []<br/>• filenames_seen = set()"]
    popSource["Pop source from stack"]
    checkType{"Is file or<br/>string?"}
    checkEncrypted{"Is encrypted?"}
    readEncrypted["encryption.read_encrypted_file()"]
    normalizeFile["Normalize absolute path"]
    checkDuplicate{"Already<br/>parsed?"}
    checkExists{"File<br/>exists?"}
    parseSource["parser.parse_file()<br/>or parse_string()"]
    processIncludes["Process 'include' directives<br/>Add to source_stack"]
    checkStack{"More<br/>sources?"}
    finish["Return (entries,<br/>errors,<br/>options_map)"]
    
    start --> initState
    initState --> checkStack
    checkStack -->|Yes| popSource
    checkStack -->|No| finish
    popSource --> checkType
    checkType -->|File| checkEncrypted
    checkType -->|String| parseSource
    checkEncrypted -->|Yes| readEncrypted
    checkEncrypted -->|No| normalizeFile
    readEncrypted --> parseSource
    normalizeFile --> checkDuplicate
    checkDuplicate -->|Yes| checkStack
    checkDuplicate -->|No| checkExists
    checkExists -->|No| checkStack
    checkExists -->|Yes| parseSource
    parseSource --> processIncludes
    processIncludes --> checkStack
```

Key features:
- Handles both absolute and relative include paths
- Detects and prevents circular includes
- Supports glob patterns in include directives
- Tracks all included files in `options_map['include']`

**Sources:** [beancount/loader.py:376-522]()

### Include File Resolution

Include directives are resolved using these rules:

1. **Relative paths**: Resolved relative to the directory of the file containing the include
2. **Absolute paths**: Used as-is
3. **Glob patterns**: Expanded and all matching files are included
4. **Duplicates**: Each file is parsed only once; duplicates generate errors

**Sources:** [beancount/loader.py:427-456]()

## Pickle Cache Mechanism

The loader implements a sophisticated caching system to speed up repeated loads:

### Cache File Structure

```mermaid
graph LR
    ledgerFile["example.beancount"]
    cacheFile[".example.beancount.picklecache"]
    pickleData["Pickled tuple:<br/>(entries,<br/>errors,<br/>options_map)"]
    
    ledgerFile -.generates.-> cacheFile
    cacheFile -.contains.-> pickleData
```

The cache filename pattern is defined as:
```python
PICKLE_CACHE_FILENAME = ".{filename}.picklecache"
```

**Sources:** [beancount/loader.py:75]()

### Cache Decorator

The `pickle_cache_function()` decorator wraps the loading function:

```mermaid
graph TB
    call["Function call with<br/>toplevel_filename"]
    getCacheName["get_cache_filename()"]
    cacheExists{"Cache<br/>exists?"}
    loadCache["Load pickle"]
    checkValid{"Valid<br/>pickle?"}
    checkRefresh["needs_refresh()<br/>Check timestamps"]
    needUpdate{"Needs<br/>update?"}
    removeCache["Remove old cache"]
    runFunction["Execute original function"]
    checkThreshold{"Runtime ><br/>threshold?"}
    writeCache["Write new pickle"]
    returnResult["Return result"]
    
    call --> getCacheName
    getCacheName --> cacheExists
    cacheExists -->|No| runFunction
    cacheExists -->|Yes| loadCache
    loadCache --> checkValid
    checkValid -->|No| removeCache
    checkValid -->|Yes| checkRefresh
    checkRefresh --> needUpdate
    needUpdate -->|Yes| removeCache
    needUpdate -->|No| returnResult
    removeCache --> runFunction
    runFunction --> checkThreshold
    checkThreshold -->|No| returnResult
    checkThreshold -->|Yes| writeCache
    writeCache --> returnResult
```

The cache is only written if parsing takes longer than `PICKLE_CACHE_THRESHOLD` (default: 1.0 seconds).

**Sources:** [beancount/loader.py:198-277]()

### Cache Configuration

The cache system can be controlled through:

| Mechanism | Description |
|-----------|-------------|
| `BEANCOUNT_DISABLE_LOAD_CACHE` env var | Completely disable caching |
| `BEANCOUNT_LOAD_CACHE_FILENAME` env var | Override cache filename pattern |
| `--no-cache` flag (bean-check) | Disable and delete cache |
| `--cache-filename` flag (bean-check) | Specify cache location |

**Sources:** [beancount/loader.py:534-560](), [CHANGES:272-277]()

## Cache Invalidation

The cache invalidation system ensures stale caches are detected and refreshed:

### Input Hash Computation

```mermaid
graph TB
    start["compute_input_hash(filenames)"]
    initMD5["md5 = hashlib.md5()"]
    sortFiles["Sort filenames"]
    loopFiles["For each filename"]
    hashName["Hash filename"]
    checkExists{"File<br/>exists?"}
    statFile["os.stat(filename)"]
    hashMeta["Hash st_mtime_ns<br/>and st_size"]
    nextFile["Next file"]
    done{"More<br/>files?"}
    hexdigest["Return md5.hexdigest()"]
    
    start --> initMD5
    initMD5 --> sortFiles
    sortFiles --> loopFiles
    loopFiles --> hashName
    hashName --> checkExists
    checkExists -->|Yes| statFile
    checkExists -->|No| nextFile
    statFile --> hashMeta
    hashMeta --> nextFile
    nextFile --> done
    done -->|Yes| loopFiles
    done -->|No| hexdigest
```

The hash includes:
- **Filename**: UTF-8 encoded path
- **Modified time**: Nanosecond precision (`st_mtime_ns`)
- **File size**: Byte count

This ensures any change to any included file invalidates the cache.

**Sources:** [beancount/loader.py:323-338]()

### Refresh Detection

The `needs_refresh()` predicate compares stored and current hashes:

```python
def needs_refresh(options_map: OptionsMap) -> bool:
    if options_map is None:
        return True
    input_hash = compute_input_hash(options_map["include"])
    return "input_hash" not in options_map or input_hash != options_map["input_hash"]
```

The `input_hash` is stored in `options_map` during parsing and compared on cache load.

**Sources:** [beancount/loader.py:309-320]()

## Plugin Transformation Pipeline

The loader executes plugins in four distinct phases:

### Plugin Phases

```mermaid
graph LR
    raw["Raw Parsed<br/>Entries"]
    pre["PLUGINS_PRE<br/>beancount.ops.documents"]
    user["User Plugins<br/>(from 'plugin' directives)"]
    auto["PLUGINS_AUTO<br/>beancount.plugins.auto"]
    post["PLUGINS_POST<br/>• beancount.ops.pad<br/>• beancount.ops.balance"]
    final["Final Entries"]
    
    raw --> pre
    pre --> user
    user --> auto
    auto --> post
    post --> final
    
    style pre fill:#ffe0e0
    style user fill:#e0f0ff
    style auto fill:#e0ffe0
    style post fill:#fff0e0
```

**Phase Definitions:**

| Phase | Constant | Purpose | Default Plugins |
|-------|----------|---------|-----------------|
| PRE | `PLUGINS_PRE` | Run before booking | `beancount.ops.documents` |
| USER | (from file) | User-specified plugins | Loaded from `plugin` directives |
| AUTO | `PLUGINS_AUTO` | Automatic features | `beancount.plugins.auto` (if enabled) |
| POST | `PLUGINS_POST` | Final processing | `beancount.ops.pad`, `beancount.ops.balance` |

**Sources:** [beancount/loader.py:54-68]()

### Transformation Execution

```mermaid
graph TB
    start["run_transformations(entries,<br/>errors, options_map)"]
    getPlugins["Extract plugin list<br/>from options_map"]
    loopPlugin["For each (module_name, config)"]
    importModule["importlib.import_module()"]
    checkRenamed{"Is renamed<br/>module?"}
    warnRename["warnings.warn()"]
    getCallables["Extract __plugins__"]
    loopCallable["For each plugin_func"]
    try["Try plugin execution"]
    catch["Catch exceptions"]
    handleError["Create LoadError"]
    nextPlugin["Next plugin"]
    done{"More<br/>plugins?"}
    return["Return (entries, errors)"]
    
    start --> getPlugins
    getPlugins --> loopPlugin
    loopPlugin --> importModule
    importModule --> checkRenamed
    checkRenamed -->|Yes| warnRename
    checkRenamed -->|No| getCallables
    warnRename --> getCallables
    getCallables --> loopCallable
    loopCallable --> try
    try --> catch
    catch --> handleError
    handleError --> nextPlugin
    nextPlugin --> done
    done -->|Yes| loopPlugin
    done -->|No| return
```

Each plugin receives `(entries, options_map)` and returns `(entries, errors)`. Plugins can:
- Transform existing entries
- Insert new entries
- Generate errors
- Modify the options map

**Sources:** [beancount/loader.py:565-656]()

## Configuration and Options

The loader behavior is controlled by several mechanisms:

### Options Map

The `options_map` dictionary contains:

| Key | Type | Description |
|-----|------|-------------|
| `include` | list[str] | All parsed files (for cache invalidation) |
| `input_hash` | str | MD5 hash of included files |
| `documents` | list[str] | Document root directories |
| `operating_currency` | list[str] | Default currencies |
| `plugin` | list[tuple] | Plugin specifications |
| `plugin_processing_mode` | str | Plugin execution mode |

**Sources:** [beancount/parser/options.py:95-174]()

### Environment Variables

| Variable | Effect |
|----------|--------|
| `BEANCOUNT_DISABLE_LOAD_CACHE` | Disables caching if set |
| `BEANCOUNT_LOAD_CACHE_FILENAME` | Override cache filename pattern |

**Sources:** [beancount/loader.py:534-543]()

### Logging and Timing

The loader supports optional logging:

```python
# Log timing information
entries, errors, options_map = load_file(
    filename,
    log_timings=logging.info  # or any callable
)

# Log errors
entries, errors, options_map = load_file(
    filename,
    log_errors=sys.stderr  # or any file-like object
)
```

Timing logs show duration for:
- `beancount.parser.parser`: Parsing time
- Each plugin execution
- Validation phase

**Sources:** [beancount/loader.py:89-128](), [beancount/loader.py:412]()

## Error Handling

The loader collects errors from multiple sources:

```mermaid
graph TB
    parseErrors["Parser Errors<br/>(syntax, semantic)"]
    includeErrors["Include Errors<br/>(missing files, cycles)"]
    pluginErrors["Plugin Errors<br/>(exceptions, invalid output)"]
    validationErrors["Validation Errors<br/>(balance checks, constraints)"]
    errorList["Combined Error List"]
    
    parseErrors --> errorList
    includeErrors --> errorList
    pluginErrors --> errorList
    validationErrors --> errorList
```

All errors implement the `BeancountError` protocol with:
- `source`: Metadata dict with `filename` and `lineno`
- `message`: Human-readable error description
- `entry`: Optional reference to the problematic directive

**Sources:** [beancount/core/data.py:35-43](), [beancount/loader.py:45-51]()

### Error Reporting

Errors can be formatted for display:

```python
from beancount.parser import printer

# Print errors to stderr
printer.print_errors(errors, file=sys.stderr)

# Format as string
error_string = printer.format_error(error)
```

**Sources:** [beancount/loader.py:164-177]()

## Testing and Development

The loader provides utilities for testing:

### load_doc Decorator

```python
from beancount import loader

@loader.load_doc()
def test_my_feature(self, entries, errors, options_map):
    """
    2020-01-01 open Assets:Checking
    2020-01-15 * "Test"
      Assets:Checking  100.00 USD
      Income:Salary   -100.00 USD
    """
    self.assertEqual(2, len(entries))
    self.assertFalse(errors)
```

The decorator parses the docstring and provides the parsed results as arguments.

**Sources:** [beancount/loader.py:661-727](), [beancount/loader_test.py:166-193]()

### Cache Control in Tests

Tests can disable caching to ensure fresh parses:

```python
import os
os.environ['BEANCOUNT_DISABLE_LOAD_CACHE'] = '1'

# Or use --no-cache flag with bean-check
```

**Sources:** [beancount/loader.py:534-560](), [CHANGES:272-277]()

---

# Page: Interpolation and Validation

# Interpolation and Validation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [beancount/core/account.py](beancount/core/account.py)
- [beancount/core/account_types.py](beancount/core/account_types.py)
- [beancount/core/amount.py](beancount/core/amount.py)
- [beancount/core/compare.py](beancount/core/compare.py)
- [beancount/core/convert_test.py](beancount/core/convert_test.py)
- [beancount/core/data.py](beancount/core/data.py)
- [beancount/core/display_context.py](beancount/core/display_context.py)
- [beancount/core/display_context_test.py](beancount/core/display_context_test.py)
- [beancount/core/getters.py](beancount/core/getters.py)
- [beancount/core/interpolate.py](beancount/core/interpolate.py)
- [beancount/core/interpolate_test.py](beancount/core/interpolate_test.py)
- [beancount/core/inventory.py](beancount/core/inventory.py)
- [beancount/core/inventory_test.py](beancount/core/inventory_test.py)
- [beancount/core/number.py](beancount/core/number.py)
- [beancount/core/number_test.py](beancount/core/number_test.py)
- [beancount/core/position.py](beancount/core/position.py)
- [beancount/core/prices.py](beancount/core/prices.py)
- [beancount/core/prices_test.py](beancount/core/prices_test.py)
- [beancount/core/realization.py](beancount/core/realization.py)
- [beancount/loader.py](beancount/loader.py)
- [beancount/loader_test.py](beancount/loader_test.py)
- [beancount/ops/balance.py](beancount/ops/balance.py)
- [beancount/ops/documents.py](beancount/ops/documents.py)
- [beancount/ops/pad.py](beancount/ops/pad.py)
- [beancount/parser/booking.py](beancount/parser/booking.py)
- [beancount/parser/booking_full.py](beancount/parser/booking_full.py)
- [beancount/parser/booking_full_test.py](beancount/parser/booking_full_test.py)
- [beancount/parser/booking_method.py](beancount/parser/booking_method.py)
- [beancount/parser/booking_test.py](beancount/parser/booking_test.py)
- [beancount/parser/options.py](beancount/parser/options.py)
- [beancount/parser/options_test.py](beancount/parser/options_test.py)
- [beancount/plugins/check_average_cost.py](beancount/plugins/check_average_cost.py)
- [experiments/docs_rst/old/docs.py](experiments/docs_rst/old/docs.py)
- [pyproject.toml](pyproject.toml)

</details>



## Purpose and Scope

This page explains how Beancount automatically completes incomplete transaction postings (interpolation) and validates that transactions balance correctly (validation). This occurs after parsing and booking, as part of the core processing pipeline.

For information about the booking process that precedes interpolation, see [Booking System](#3.2). For validation of plugins and the plugin chain, see [Plugin Architecture](#4.2). For balance assertions and padding operations, see [Core Plugins](#4.3).

## Overview

Interpolation and validation are critical steps in the Beancount processing pipeline, occurring after parsing and booking but before plugin execution:

```mermaid
graph LR
    Parse["Parsed<br/>Transactions"] --> Book["Booking<br/>booking.book()"]
    Book --> Interp["Interpolation<br/>interpolate_group()"]
    Interp --> Plugins["Plugin Chain<br/>run_transformations()"]
    Plugins --> Valid["Validation<br/>validation.validate()"]
    Valid --> Final["Final Entries"]
```

**Sources:** [beancount/loader.py:563-637](), [beancount/parser/booking_full.py:108-246]()

## Key Concepts

### Missing Values

Beancount allows users to omit certain values in transaction postings. The special constant `MISSING` (defined in [beancount/core/number.py:31-32]()) marks unspecified values:

- **Missing amounts**: One posting per currency group can have its units auto-calculated
- **Missing per-unit costs**: Can be inferred from total cost specification
- **Missing total costs**: Can be calculated from per-unit cost

```python
# Example: MISSING is a class, not None
class MISSING:
    pass
```

**Sources:** [beancount/core/number.py:28-32](), [beancount/core/interpolate.py:20]()

### Tolerances

Tolerances define acceptable rounding differences when checking if transactions balance. They are:

- **Inferred** from the precision of numbers in the input
- **Specified** explicitly via options or balance directives  
- **Currency-specific**: Each currency can have different tolerances
- **Computed per-transaction**: Based on the numbers present in each transaction

The maximum tolerance is bounded by `MAXIMUM_TOLERANCE = Decimal('0.5')` to prevent unreasonable values.

**Sources:** [beancount/core/interpolate.py:28-35](), [beancount/parser/options.py:513-578]()

### Residuals

A residual is the sum of all postings in a transaction for a particular currency. For a balanced transaction, the residual should be zero within tolerance. The `compute_residual()` function calculates this.

**Sources:** [beancount/core/interpolate.py:72-146]()

## Interpolation Process

The interpolation process fills in missing amounts in transactions. The main entry point is `balance_incomplete_postings()` in [beancount/core/interpolate.py:318-449]().

### Processing Flow

```mermaid
graph TB
    Start["Transaction with<br/>incomplete postings"] --> InferTol["infer_tolerances()<br/>Determine precision"]
    InferTol --> GroupCurr["Group postings<br/>by currency"]
    GroupCurr --> Residual["compute_residual()<br/>Sum all weights"]
    Residual --> CheckBal{"Residual within<br/>tolerance?"}
    CheckBal -->|Yes| Balanced["Transaction balanced"]
    CheckBal -->|No| HasAuto{"Has auto-posting<br/>(units=MISSING)?"}
    HasAuto -->|Yes| Fill["fill_residual_posting()<br/>Assign residual"]
    HasAuto -->|No| Error["BalanceError"]
    Fill --> Finalize["Convert CostSpec<br/>to Cost"]
    Balanced --> Finalize
    Finalize --> Complete["Complete transaction"]
```

**Sources:** [beancount/core/interpolate.py:318-449](), [beancount/parser/booking_full.py:220-227]()

### Step 1: Tolerance Inference

The `infer_tolerances()` function examines all postings to determine appropriate tolerance values for each currency:

```mermaid
graph TB
    Start["Transaction Postings"] --> ExtractAmounts["Extract all Amount<br/>instances"]
    ExtractAmounts --> GetPrecision["Get precision<br/>from exponent"]
    GetPrecision --> BaseTol["Base tolerance =<br/>precision × multiplier"]
    BaseTol --> CostCheck{"infer_tolerance_from_cost<br/>enabled?"}
    CostCheck -->|Yes| CostTol["Add cost-implied<br/>tolerance"]
    CostCheck -->|No| Merge
    CostTol --> Merge["Merge with defaults"]
    Merge --> Expand["Expand to max<br/>per currency"]
    Expand --> Result["Tolerance Map"]
```

The tolerance for a currency is calculated as:
```
tolerance = 10^(-precision) × tolerance_multiplier
```

Where `precision` is the number of decimal places and `tolerance_multiplier` defaults to 0.5.

**Sources:** [beancount/core/interpolate.py:80-169]()

### Step 2: Compute Residual

The `compute_residual()` function [beancount/core/interpolate.py:72-146]() converts each posting to its weight and sums by currency:

```mermaid
graph LR
    P1["Posting 1"] --> W1["convert.get_weight()"]
    P2["Posting 2"] --> W2["convert.get_weight()"]
    P3["Posting 3"] --> W3["convert.get_weight()"]
    W1 --> Sum["Sum by currency"]
    W2 --> Sum
    W3 --> Sum
    Sum --> Inv["Residual Inventory"]
```

A posting's **weight** is:
- For simple postings: the units amount
- For postings at cost: units × cost
- For postings with price: units × price (converted weight)

**Sources:** [beancount/core/interpolate.py:72-146](), [beancount/core/convert.py]()

### Step 3: Fill Auto-Postings

If a posting has `units=MISSING`, the `fill_residual_posting()` function assigns it the negative of the residual:

```python
# Simplified logic from fill_residual_posting()
if posting.units is MISSING:
    posting = posting._replace(
        units=Amount(-residual.number, residual.currency)
    )
```

Only **one auto-posting per currency group** is allowed. Multiple auto-postings in the same currency result in an error.

**Sources:** [beancount/core/interpolate.py:269-316]()

### Step 4: Resolve Cost Specifications

After interpolation, incomplete `CostSpec` instances are converted to complete `Cost` instances. This happens in `interpolate_group()` within the booking module.

| CostSpec Field | Resolution |
|----------------|------------|
| `number_per` | Used directly if present |
| `number_total` | Converted to per-unit: `total / units` |
| `currency` | Already resolved by categorization |
| `date` | Set to transaction date if missing |
| `label` | Preserved if present |

**Sources:** [beancount/core/position.py:45-67](), [beancount/parser/booking_full.py:220-227]()

## Tolerance System

### Tolerance Hierarchy

```mermaid
graph TB
    Check["Need tolerance<br/>for currency"] --> Explicit{"Balance directive<br/>has tolerance?"}
    Explicit -->|Yes| Use1["Use explicit<br/>tolerance"]
    Explicit -->|No| TxnLevel{"Transaction has<br/>inferred tolerance?"}
    TxnLevel -->|Yes| Use2["Use inferred:<br/>precision × multiplier"]
    TxnLevel -->|No| OptDefault{"Currency in<br/>inferred_tolerance_default?"}
    OptDefault -->|Yes| Use3["Use option default"]
    OptDefault -->|No| Fallback{"'*' fallback<br/>in options?"}
    Fallback -->|Yes| Use4["Use fallback"]
    Fallback -->|No| Zero["Use ZERO"]
```

**Sources:** [beancount/parser/options.py:483-560](), [beancount/ops/balance.py:20-45]()

### Configuration Options

| Option | Purpose | Default | Example |
|--------|---------|---------|---------|
| `tolerance_multiplier` | Scale factor for inferred tolerances | `0.5` | `"0.5"` |
| `inferred_tolerance_default` | Explicit per-currency tolerances | `{}` | `"USD:0.01"` |
| `infer_tolerance_from_cost` | Include cost-implied tolerances | `False` | `"TRUE"` |

**Sources:** [beancount/parser/options.py:535-578]()

### Cost-Implied Tolerances

When `infer_tolerance_from_cost` is enabled, postings with costs contribute additional tolerance:

```
cost_tolerance = units_precision × cost_value × multiplier
```

**Example:** A posting `2.345 RGAGX {45.00 USD}` implies:
```
0.001 × 45.00 × 0.5 = 0.0225 USD
```

This additional tolerance is merged with the base tolerance for USD.

**Sources:** [beancount/parser/options.py:561-578]()

## Validation Process

### Balance Assertion Checking

The `beancount.ops.balance.check()` plugin validates Balance directives:

```mermaid
sequenceDiagram
    participant Loader
    participant Realize
    participant Balance as balance.check()
    participant Account as RealAccount

    Loader->>Balance: Entries + Options
    Balance->>Realize: realize(entries)
    Realize-->>Balance: Account tree
    loop For each Balance directive
        Balance->>Account: Get balance at date
        Account-->>Balance: Current inventory
        Balance->>Balance: Extract currency amount
        Balance->>Balance: get_balance_tolerance()
        Balance->>Balance: Compare: abs(diff) <= tol
        alt Mismatch
            Balance->>Balance: Set diff_amount
            Balance->>Balance: Generate BalanceError
        end
    end
    Balance-->>Loader: Modified entries + errors
```

**Sources:** [beancount/ops/balance.py:48-174](), [beancount/core/realization.py:211-258]()

### Balance Tolerance Calculation

From `get_balance_tolerance()` [beancount/ops/balance.py:20-45]():

```python
if balance_entry.tolerance is not None:
    # Use explicit tolerance from Balance directive
    tolerance = balance_entry.tolerance
else:
    # Infer from the precision of the expected amount
    expo = balance_entry.amount.number.as_tuple().exponent
    if expo < 0:
        # Use 2× multiplier for Balance directives (more generous)
        tolerance = options_map["tolerance_multiplier"] * 2
        tolerance = ONE.scaleb(expo) * tolerance
    else:
        tolerance = ZERO
```

Note: Balance directives use **2× the tolerance multiplier** compared to transaction interpolation.

**Sources:** [beancount/ops/balance.py:20-45]()

### Validation Errors

When balance validation fails, the Balance directive is modified:

- `diff_amount` field is set to the difference between expected and actual
- A `BalanceError` is added to the errors list
- The transaction continues processing (errors are non-fatal)

```python
class BalanceError(NamedTuple):
    source: Meta      # File location
    message: str      # Description with expected/actual/diff
    entry: Balance    # The Balance directive
```

**Sources:** [beancount/core/interpolate.py:38-44](), [beancount/ops/balance.py:48-174]()

## Integration with Booking

Interpolation is tightly integrated with the booking process. The full booking algorithm in `booking_full.py` orchestrates this:

```mermaid
sequenceDiagram
    participant Parser
    participant Book as booking_full._book()
    participant Reduce as book_reductions()
    participant Interp as interpolate_group()

    Parser->>Book: Entries with CostSpec
    loop For each Transaction
        Book->>Book: categorize_by_currency()
        Book->>Book: infer_tolerances()
        loop For each currency group
            Book->>Reduce: Postings + balances
            Note over Reduce: Match reductions<br/>to lots
            Reduce-->>Book: CostSpec → Cost<br/>(for reductions)
            Book->>Interp: Postings + balances + tolerances
            Note over Interp: Fill missing amounts<br/>Resolve CostSpec
            Interp-->>Book: Complete postings<br/>(all Cost)
        end
        Book->>Book: Update balances
    end
    Book-->>Parser: Complete entries + errors
```

**Key ordering insight from** [beancount/parser/booking_full.py:52-70]():

1. **Book reductions first**: Match inventory reductions to specific lots, converting matched `CostSpec` to `Cost`
2. **Leave augmentations as CostSpec**: Allow interpolation to resolve them
3. **Interpolate**: Fill missing amounts, including on augmentations  
4. **Finalize**: Convert all remaining `CostSpec` to `Cost`

**Sources:** [beancount/parser/booking_full.py:108-246]()

## Error Types and Handling

### Interpolation Errors

**BalanceError** [beancount/core/interpolate.py:38-44]():
```python
class BalanceError(NamedTuple):
    source: Meta
    message: str
    entry: Balance
```

Common causes:
- No auto-posting and residual exceeds tolerance
- Multiple auto-postings in same currency group
- Contradictory cost specifications

### Categorization Errors

**CategorizationError** [beancount/parser/booking_full.py:249-255]():
- Failed to determine currency bucket for a posting
- Ambiguous currency references
- Missing inventory information

### Booking Errors

**AmbiguousMatchError** [beancount/parser/booking_method.py:23-29]():
- Multiple lots match reduction posting
- Insufficient lots to reduce
- Booking method cannot disambiguate

**Sources:** [beancount/core/interpolate.py:38-44](), [beancount/parser/booking_full.py:249-255](), [beancount/parser/booking_method.py:23-29]()

## Key Data Structures

### Posting States

```mermaid
graph LR
    Parsed["Posting with MISSING"] --> Booked["Posting with CostSpec"]
    Booked --> Interpolated["Posting with Cost"]
    
    Parsed2["Posting with Amount"] --> Booked2["Posting with Cost"]
    Booked2 --> Interpolated2["Posting with Cost"]
```

### CostSpec vs Cost

```python
# CostSpec: Incomplete (during processing)
CostSpec(
    number_per=Decimal('100.00'),
    number_total=None,           # Can be missing
    currency='USD',
    date=None,                   # Can be missing
    label=None,
    merge=False
)

# Cost: Complete (after interpolation)
Cost(
    number=Decimal('100.00'),
    currency='USD',
    date=date(2024, 1, 1),      # Always present
    label=None
)
```

**Sources:** [beancount/core/position.py:28-67]()

### Tolerance Map

Stored in transaction metadata as `interpolate.AUTOMATIC_TOLERANCES`:

```python
tolerances = {
    'USD': Decimal('0.005'),
    'EUR': Decimal('0.01'),
    'HOOL': Decimal('0.0001'),
}
```

**Sources:** [beancount/core/interpolate.py:172-173](), [beancount/parser/booking_full.py:231]()

## Pipeline Context

### Loader Integration

From [beancount/loader.py:598-637](), the complete pipeline:

```python
# 1. Parse all files
entries, parse_errors, options_map = _parse_recursive(sources, ...)
entries.sort(key=data.entry_sortkey)

# 2. Booking (includes interpolation)
with misc_utils.log_time("booking", log_timings, indent=1):
    entries, balance_errors = booking.book(entries, options_map)
    parse_errors.extend(balance_errors)

# 3. Run plugins
with misc_utils.log_time("run_transformations", log_timings, indent=1):
    entries, errors = run_transformations(entries, parse_errors, ...)

# 4. Validation
with misc_utils.log_time("beancount.ops.validate", log_timings, indent=1):
    valid_errors = validation.validate(entries, options_map, ...)
    errors.extend(valid_errors)
```

**Sources:** [beancount/loader.py:598-637]()

### Booking Function Call

The `booking.book()` function [beancount/parser/booking.py:83-120]() dispatches to the appropriate algorithm:

```python
def book(entries, options_map):
    method = options_map.get('booking_method')
    if method == Booking.SIMPLE or method is None:
        return booking_simple.book(entries, options_map)
    else:
        # Uses booking_full with interpolation
        return booking_full.book(entries, options_map, ...)
```

**Sources:** [beancount/parser/booking.py:83-120]()

## Practical Examples

### Example 1: Simple Auto-Posting

**Input:**
```
2024-01-15 * "Grocery shopping"
  Expenses:Food:Groceries   45.67 USD
  Assets:Checking
```

**After Interpolation:**
```
2024-01-15 * "Grocery shopping"
  Expenses:Food:Groceries   45.67 USD
  Assets:Checking          -45.67 USD  ; Auto-filled
```

The residual is `45.67 USD`, which is assigned negatively to the auto-posting.

### Example 2: Cost Interpolation with Total

**Input:**
```
2024-01-15 * "Buy stock"
  Assets:Investments   10 HOOL {100 # 9.95 USD}
  Assets:Cash
```

**After Interpolation:**
```
2024-01-15 * "Buy stock"
  Assets:Investments   10 HOOL {100.995 USD}  ; (1000 + 9.95) / 10
  Assets:Cash        -1009.95 USD             ; Auto-filled
```

The `#` syntax specifies total cost. Per-unit cost = `(10 × 100 + 9.95) / 10 = 100.995`.

**Sources:** [beancount/parser/booking_full_test.py:77-94]()

### Example 3: Tolerance Boundary

**Input:**
```
option "tolerance_multiplier" "0.5"

2024-01-15 * "Transaction with rounding"
  Assets:Account1   100.004 USD  ; Precision = 0.001
  Assets:Account2  -100.006 USD  ; Precision = 0.001
```

**Analysis:**
- Inferred tolerance: `0.001 × 0.5 = 0.0005 USD`
- Residual: `-0.002 USD`
- Check: `abs(-0.002) = 0.002 > 0.0005`
- **Result:** BalanceError - transaction doesn't balance

### Example 4: Balance Assertion

**Input:**
```
2024-01-01 * "Opening"
  Assets:Checking  1000.00 USD
  Equity:Opening

2024-01-15 * "Deposit"
  Assets:Checking   500.00 USD
  Income:Salary

2024-01-31 balance Assets:Checking  1500.00 USD
```

**Validation:**
- Expected: `1500.00 USD`
- Actual: `1500.00 USD` (from realization)
- Tolerance: `0.01 × 0.5 × 2 = 0.01 USD`
- Check: `abs(0) = 0 <= 0.01`
- **Result:** Passes

**Sources:** [beancount/ops/balance.py:48-174]()

## Configuration

### Options in Ledger File

```
option "tolerance_multiplier" "0.5"
option "infer_tolerance_from_cost" "TRUE"
option "inferred_tolerance_default" "USD:0.01"
option "inferred_tolerance_default" "EUR:0.01"
option "inferred_tolerance_default" "*:0.001"
```

### Explicit Balance Tolerance

```
2024-01-31 balance Assets:Checking  1500.00 ~ 0.10 USD
```

The `~ 0.10` syntax specifies explicit tolerance of ±0.10 USD.

**Sources:** [beancount/parser/options.py:483-578](), [beancount/core/data.py:177-204]()

## Testing and Debugging

### Accessing Interpolated Tolerances

After loading, tolerances are stored in transaction metadata:

```python
from beancount import loader
from beancount.core import data, interpolate

entries, errors, options_map = loader.load_file('example.beancount')

for entry in entries:
    if isinstance(entry, data.Transaction):
        tolerances = entry.meta.get(interpolate.AUTOMATIC_TOLERANCES)
        if tolerances:
            print(f"{entry.date}: {tolerances}")
```

**Sources:** [beancount/core/interpolate.py:172-173](), [beancount/parser/booking_full.py:231]()

### Common Issues and Solutions

| Issue | Cause | Solution |
|-------|-------|----------|
| "Transaction does not balance" | Residual exceeds tolerance | Check amounts, ensure one auto-posting |
| "Balance check failed" | Mismatch between expected and actual | Verify prior transactions are complete |
| "Failed to categorize posting" | Ambiguous currency determination | Add explicit currencies |
| "Multiple auto-postings" | Two postings with missing units | Leave only one posting blank per currency |
| "Could not resolve units currency" | Missing currency with cost/price | Specify the units currency explicitly |

**Sources:** [beancount/parser/booking_full.py:422-426](), [beancount/core/interpolate.py:413-438]()

### Debugging Tips

1. **Enable timing logs** to see where processing time is spent:
   ```python
   entries, errors, options = loader.load_file(
       'file.beancount', 
       log_timings=print
   )
   ```

2. **Check residuals manually** using `interpolate.compute_residual()`

3. **Inspect posting weights** using `convert.get_weight(posting)`

4. **Review tolerance map** from transaction metadata

**Sources:** [beancount/loader.py:89-128](), [beancount/core/interpolate.py:72-146]()

---

# Page: Plugins and Extensions

# Plugins and Extensions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGES](CHANGES)
- [Makefile](Makefile)
- [TODO](TODO)
- [beancount/core/compare.py](beancount/core/compare.py)
- [beancount/core/convert_test.py](beancount/core/convert_test.py)
- [beancount/core/display_context.py](beancount/core/display_context.py)
- [beancount/core/display_context_test.py](beancount/core/display_context_test.py)
- [beancount/core/interpolate.py](beancount/core/interpolate.py)
- [beancount/core/interpolate_test.py](beancount/core/interpolate_test.py)
- [beancount/core/prices_test.py](beancount/core/prices_test.py)
- [beancount/ops/balance.py](beancount/ops/balance.py)
- [beancount/ops/documents.py](beancount/ops/documents.py)
- [beancount/ops/pad.py](beancount/ops/pad.py)
- [beancount/parser/booking.py](beancount/parser/booking.py)
- [beancount/parser/booking_test.py](beancount/parser/booking_test.py)
- [beancount/parser/options.py](beancount/parser/options.py)
- [beancount/parser/options_test.py](beancount/parser/options_test.py)
- [beancount/plugins/check_average_cost.py](beancount/plugins/check_average_cost.py)
- [experiments/docs_rst/old/docs.py](experiments/docs_rst/old/docs.py)

</details>



## Purpose and Overview

This document provides a technical overview of Beancount's plugin system, which allows for extending and customizing the core behavior of Beancount. Plugins provide a powerful mechanism to transform, validate, and enhance financial data as it flows through the system. They operate between the parsing of entries and the validation phase, allowing for modifications to the stream of directives.

For information on importing external financial data, see [Data Import Framework](#4.1).

## Plugin System Architecture

Plugins form a crucial part of Beancount's processing pipeline, acting as transformation steps that can modify the stream of directives. The plugin system is orchestrated by [beancount/loader.py]() and operates on directives after parsing and booking but before final validation.

### Four-Stage Plugin Pipeline

Beancount's plugin architecture provides four distinct extension points, executed in sequence:

```mermaid
flowchart TD
    subgraph "Plugin Pipeline Stages"
        raw["Parsed Entries"] --> pre["PLUGINS_PRE Stage"]
        pre --> book["Booking & Interpolation"]
        book --> user["User Plugins Stage"]
        user --> auto["PLUGINS_AUTO Stage"]
        auto --> post["PLUGINS_POST Stage"]
        post --> final["Final Entries"]
    end
    
    subgraph "Stage Examples"
        pre_ex["beancount.ops.documents"] -.-> pre
        user_ex["User-defined plugins\n(via 'plugin' option)"] -.-> user
        auto_ex["beancount.plugins.auto"] -.-> auto
        post_ex["beancount.ops.pad\nbeancount.ops.balance"] -.-> post
    end
```

**Plugin Stage Characteristics:**

| Stage | Timing | Purpose | Examples |
|-------|--------|---------|----------|
| `PLUGINS_PRE` | Before booking | Auto-generate directives from files | `beancount.ops.documents` |
| User Plugins | After booking | Custom transformations | User-specified via `plugin` option |
| `PLUGINS_AUTO` | After user plugins | Convenience auto-features | `beancount.plugins.auto` |
| `PLUGINS_POST` | Final stage | Operations requiring complete booking | `beancount.ops.pad`, `beancount.ops.balance` |

The `plugin_processing_mode` option in [beancount/parser/options.py:625]() controls which stages are active. Future versions will support preset configurations like `PEDANTIC` and `AUTO`.

Sources: [beancount/parser/options.py:625-631](), [TODO:18-22](), Diagram 4 from context

Each plugin receives the complete list of entries, options map, and optional configuration string. Plugins can:

1. Add new entries (e.g., automatic transactions, padding)
2. Remove or filter existing entries
3. Modify entry attributes (postings, metadata, tags)
4. Validate entries and generate errors/warnings
5. Generate implicit entries from existing data

## Plugin Processing Mechanism

### Plugin Function Signature

Every Beancount plugin module must define a `__plugins__` attribute listing the transformation functions to run. Each function has this signature:

```python
def my_plugin(entries, options_map, config=None):
    """
    Args:
      entries: A list of directive instances.
      options_map: A dict of options parsed from the input file.
      config: Optional configuration string provided by user.
    Returns:
      A tuple of (new_entries, errors) where:
        new_entries: Modified list of directives
        errors: List of new error instances
    """
    new_entries = []
    errors = []
    # Transform entries...
    return new_entries, errors
```

The `__plugins__` attribute at module level specifies which functions to invoke:

```python
__plugins__ = ('my_plugin',)  # Tuple of function names
```

Sources: [beancount/parser/options.py:276-299](), [beancount/ops/pad.py:18](), [beancount/ops/balance.py:17]()

### Sequential Processing Flow

```mermaid
flowchart LR
    subgraph "Sequential Plugin Execution"
        entries0["entries₀"] --> plugin1["Plugin₁(entries, options)"]
        plugin1 --> entries1["entries₁\nerrors₁"]
        entries1 --> plugin2["Plugin₂(entries, options)"]
        plugin2 --> entries2["entries₂\nerrors₂"]
        entries2 --> pluginN["PluginN(entries, options)"]
        pluginN --> entriesN["entriesN\nerrorsN"]
    end
    
    errors1 -.accumulated.-> error_list["Combined\nError List"]
    errors2 -.accumulated.-> error_list
    errorsN -.accumulated.-> error_list
```

Plugins are processed sequentially, with each plugin receiving the output entries from the previous plugin. Errors accumulate across all plugins and are reported together.

### Processing Modes

The `plugin_processing_mode` option in [beancount/parser/options.py:625-630]() controls plugin execution:

```
option "plugin_processing_mode" "default"
```

| Mode | Behavior | Use Case |
|------|----------|----------|
| `default` | Runs preset plugins + user plugins | Standard usage |
| `raw` | Only user plugins, no presets | Full control over plugin ordering |

Future modes under development (per [TODO:18-22]()):
- `pedantic`: Include all validation plugins by default
- Additional preset configurations for common use cases

Sources: [beancount/parser/options.py:615-631](), [TODO:18-22]()

## Plugin Configuration

### Adding Plugins via Options

Plugins are configured in the Beancount file using the `plugin` option:

```
plugin "beancount.plugins.plugin_name"
plugin "beancount.plugins.plugin_name" "custom_config_string"
```

The configuration is validated by [beancount/parser/options.py:39-57]():
- First argument: Python module path (e.g., `beancount.plugins.check_commodity`)
- Second argument (optional): Configuration string passed to the plugin function

### Plugin Loading Process

```mermaid
flowchart TD
    option["'plugin' option in .beancount file"] --> validate["options_validate_plugin()"]
    validate --> tuple["(plugin_name, plugin_config)"]
    tuple --> store["Stored in options_map['plugin']"]
    store --> load["loader.py imports module"]
    load --> extract["Extract __plugins__ functions"]
    extract --> invoke["Invoke each function with\n(entries, options_map, config)"]
```

The loader [beancount/loader.py]() imports each plugin module and invokes the functions listed in its `__plugins__` attribute. Configuration strings are passed as the third argument to plugin functions.

### Configuration Example: check_average_cost

```python
# In .beancount file:
plugin "beancount.plugins.check_average_cost" "0.01"

# In plugin module:
def validate_average_cost(entries, options_map, config_str=None):
    if config_str and config_str.strip():
        tolerance = float(config_str)
    else:
        tolerance = DEFAULT_TOLERANCE
    # ... validation logic
```

Sources: [beancount/parser/options.py:39-57](), [beancount/parser/options.py:289-298](), [beancount/plugins/check_average_cost.py:38-57]()

## Core Plugins

Beancount includes several built-in plugins organized by their processing stage and purpose.

### PLUGINS_PRE Stage

These run before booking and are located in [beancount/ops/]():

| Plugin | Module | Purpose |
|--------|--------|---------|
| `process_documents` | [beancount/ops/documents.py:35-67]() | Auto-generates Document directives from files in configured directories matching pattern `YYYY-MM-DD.*` |
| `verify_document_files_exist` | [beancount/ops/documents.py:70-89]() | Validates that Document directives reference existing files |

The `documents` plugin uses the `documents` option from [beancount/parser/options.py:580-586]() to locate document directories.

### PLUGINS_POST Stage

These run after booking is complete and are located in [beancount/ops/]():

| Plugin | Module | Purpose |
|--------|--------|---------|
| `pad` | [beancount/ops/pad.py:29-203]() | Inserts Transaction entries to fulfill Balance checks by padding accounts |
| `check` | [beancount/ops/balance.py:48-185]() | Validates Balance directives against computed account balances |

Both plugins use tolerances from [beancount/core/interpolate.py:97-218]() to determine acceptable balance differences.

### User-Stage Plugins

These are explicitly loaded via `plugin` options and located in [beancount/plugins/]():

#### Validation Plugins

| Plugin | File | Purpose | Configuration |
|--------|------|---------|---------------|
| `check_commodity` | [beancount/plugins/check_commodity.py]() | Validates commodity declarations and metadata | None |
| `unique_prices` | [beancount/plugins/unique_prices.py]() | Ensures Price entries are unique | None |
| `commodity_attr` | [beancount/plugins/commodity_attr.py]() | Asserts metadata attributes on Commodity directives | Attribute name and valid values |
| `check_average_cost` | [beancount/plugins/check_average_cost.py:38-97]() | Validates cost basis in NONE booking accounts | Tolerance (default: 0.01) |

#### Automation Plugins

| Plugin | File | Purpose |
|--------|------|---------|
| `implicit_prices` | [beancount/plugins/implicit_prices.py]() | Generates Price directives from transaction costs |
| `auto_accounts` | [beancount/plugins/auto_accounts.py]() | Auto-creates Open directives for referenced accounts |
| `fill_account` | [beancount/plugins/fill_account.py]() | Inserts posting with default account for single-posting transactions |

#### Transaction Modification Plugins

| Plugin | File | Purpose | Configuration |
|--------|------|---------|---------------|
| `split_expenses` | [beancount/plugins/split_expenses.py]() | Splits expenses across accounts by ratio | Account mapping |
| `divert_expenses` | [beancount/plugins/divert_expenses.py]() | Diverts expenses to alternate accounts | Account/pattern pairs |
| `currency_accounts` | [beancount/plugins/currency_accounts.py]() | Implements trading accounts for currency conversions | None |
| `onecommodity` | [beancount/plugins/onecommodity.py]() | Enforces single commodity per account | Regex pattern for accounts |

The `onecommodity` plugin (per [CHANGES:287-290]()) supports options to:
- Skip accounts with explicit commodity declarations
- Exclude via `onecommodity: FALSE` metadata
- Filter accounts by regex pattern

#### Forecasting

| Plugin | File | Purpose |
|--------|------|---------|
| `forecast` | [beancount/plugins/forecast.py]() | Projects recurring transactions into the future |

Sources: [beancount/ops/documents.py:17](), [beancount/ops/pad.py:18](), [beancount/ops/balance.py:17](), [beancount/plugins/check_average_cost.py:25](), [CHANGES:155-156](), [CHANGES:287-290](), [CHANGES:401](), [CHANGES:435-447](), [CHANGES:761-765]()

## Creating Custom Plugins

### Plugin Module Structure

A Beancount plugin is a Python module with this structure:

```python
"""Plugin description."""

__plugins__ = ('plugin_function_name',)

# Define error types as NamedTuples
from typing import NamedTuple
from beancount.core import data

class MyPluginError(NamedTuple):
    source: data.Meta
    message: str
    entry: data.Directive

def plugin_function_name(entries, options_map, config=None):
    """Plugin implementation.
    
    Args:
      entries: List of directive instances.
      options_map: Dict from beancount.parser.options.
      config: Optional configuration string from 'plugin' option.
    Returns:
      Tuple of (new_entries, errors).
    """
    new_entries = []
    errors = []
    
    for entry in entries:
        # Transform/validate entries
        pass
    
    return new_entries, errors
```

### Error Reporting

Plugins report errors using NamedTuple classes with these fields:
- `source`: `data.Meta` - The entry's metadata (filename, line number)
- `message`: `str` - Human-readable error description
- `entry`: Directive instance or `None`

Examples from core plugins:
- [beancount/ops/pad.py:21-26]() defines `PadError`
- [beancount/core/interpolate.py:38-43]() defines `BalanceError`
- [beancount/parser/booking.py:20-23]() defines `BookingError`

### Metadata Fields for Generated Entries

Plugins can mark auto-generated postings using special metadata keys defined in [beancount/core/interpolate.py:220-228]():

```python
# Mark posting as automatically inserted
AUTOMATIC_META = '__automatic__'
meta = {AUTOMATIC_META: True}

# Mark posting as absorbing residual/rounding
AUTOMATIC_RESIDUAL = '__residual__'
meta = {AUTOMATIC_META: True, AUTOMATIC_RESIDUAL: True}

# Store inferred tolerances
AUTOMATIC_TOLERANCES = '__tolerances__'
```

These markers affect subsequent processing:
- `__automatic__` postings are skipped when inferring tolerances ([beancount/core/interpolate.py:169]())
- `__residual__` postings are ignored in residual calculations ([beancount/core/interpolate.py:90-91]())

### Common Plugin Patterns

```mermaid
flowchart TD
    subgraph "Plugin Implementation Patterns"
        iter["Iterate entries"] --> check{"Entry type?"}
        check -->|Transaction| process_txn["Process transaction\npostings"]
        check -->|Balance| validate["Validate balance"]
        check -->|Other| pass["Pass through"]
        
        process_txn --> modify["Modify/add postings"]
        validate --> error["Generate error if invalid"]
        
        modify --> accumulate["Add to new_entries"]
        error --> err_list["Add to errors"]
        pass --> accumulate
    end
```

### Accessing Options

Plugins commonly access these options from `options_map`:

| Option | Usage | Reference |
|--------|-------|-----------|
| `booking_method` | Default booking strategy | [beancount/parser/options.py:656-661]() |
| `tolerance_multiplier` | For inferring tolerances | [beancount/parser/options.py:537-542]() |
| `inferred_tolerance_default` | Explicit tolerance overrides | [beancount/parser/options.py:505-511]() |
| `operating_currency` | Main currencies | [beancount/parser/options.py:605]() |
| `account_rounding` | Account for residuals | [beancount/parser/options.py:432-437]() |

### Plugin Error Handling

Exceptions from plugins are caught by the loader and rendered with full stack traces (per [CHANGES:77-79]()). This aids debugging but means plugins should:
1. Catch expected exceptions internally
2. Return errors in the errors list
3. Let unexpected exceptions bubble up for debugging

Sources: [beancount/core/interpolate.py:220-228](), [beancount/ops/pad.py:21-26](), [beancount/core/interpolate.py:38-43](), [beancount/parser/booking.py:20-23](), [beancount/parser/options.py:656-661](), [CHANGES:77-79]()

## Advanced Plugin Topics

### Plugin Processing Mode Evolution

The `plugin_processing_mode` option is under active development to provide preset plugin configurations:

```
option "plugin_processing_mode" "default|raw"
```

Current modes:
- `default`: Runs preset PRE/POST plugins + user plugins
- `raw`: Only user-specified plugins for full control

Future modes (per [TODO:18-22]()):
- `pedantic`: Will include all validation plugins by default to catch more errors
- Additional presets for common use cases

### Interaction with Booking

Plugins in different stages interact with the booking system differently:

```mermaid
flowchart LR
    subgraph "Booking Integration"
        pre["PLUGINS_PRE"] --> unbooked["Unbooked\nEntries"]
        unbooked --> booking["booking.book()"]
        booking --> booked["Booked\nEntries"]
        booked --> user["User Plugins"]
        user --> interpolate["Interpolation"]
        interpolate --> post["PLUGINS_POST"]
    end
    
    booking -.uses.-> methods["booking_methods\nfrom Open directives"]
    interpolate -.uses.-> tolerances["infer_tolerances()"]
```

- PRE plugins: Work with raw, unbooked entries from parser
- User plugins: Receive entries after booking via [beancount/parser/booking.py:26-54]()
- POST plugins: Can rely on complete booking and interpolation

Booking uses `CostSpec` → `Cost` conversion ([beancount/parser/booking.py:195-212]()) and applies methods from [beancount/core/data.py]() like `STRICT`, `FIFO`, `LIFO`, `NONE`.

### Plugin Chaining and State

Plugins execute sequentially without shared state. To pass information between plugins:

1. **Use metadata**: Add custom metadata to entries
2. **Use specialized directive types**: Create custom directive classes
3. **Document dependencies**: Ensure correct plugin ordering

Example from core plugins:
- `implicit_prices` adds metadata to generated Price directives ([CHANGES:155-156]())
- `fill_account` uses `AUTOMATIC_META` marker ([beancount/core/interpolate.py:222]())

Sources: [TODO:18-22](), [beancount/parser/booking.py:26-54](), [beancount/parser/booking.py:195-212](), [beancount/core/interpolate.py:222](), [CHANGES:155-156]()

## Moving Core Functionality to Plugins

Beancount has been gradually refactoring some of its core functionality into plugins for better modularity:

1. Document directives processing
2. Balance checks
3. Open/Close directives
4. Pad directives

This approach allows for more flexibility in how these features are implemented and configured.

Sources: TODO file lines 591-714

## Conclusion

Beancount's plugin system provides a powerful mechanism for extending and customizing the processing of financial data. By understanding how plugins fit into the overall architecture and how they can be configured, users can leverage the built-in plugins or create custom ones to meet their specific accounting needs.

Sources: The overall system architecture diagrams and plugin references throughout the provided context.

---

# Page: Data Import Framework

# Data Import Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGES](CHANGES)
- [Makefile](Makefile)
- [TODO](TODO)
- [beancount/core/amount_test.py](beancount/core/amount_test.py)
- [beancount/ops/summarize_test.py](beancount/ops/summarize_test.py)
- [meson.build](meson.build)
- [meson.options](meson.options)
- [tools/generate_unicode_category_regexps.py](tools/generate_unicode_category_regexps.py)

</details>



This page documents Beancount's data import framework, which provides tools for extracting financial data from external sources (bank statements, CSV files, PDF documents, etc.) and converting them into Beancount transactions. The framework, organized under the `beancount.ingest` package, helps automate the process of getting financial data into your ledger while maintaining a high level of control over the transformation process.

## Purpose and Scope

The Data Import Framework serves as the bridge between external financial data and Beancount's internal representation of transactions. It is designed to be:

1. **Extensible** - Allowing users to write custom importers for their specific financial institutions
2. **Configurable** - Supporting various configuration options to match institution-specific file formats
3. **Testable** - Including regression testing mechanisms to ensure consistent data extraction
4. **Pragmatic** - Providing utilities to identify, extract, and file financial documents

The framework focuses specifically on importing data from external sources. For information about Beancount's internal data structures and transaction model, see [Core Data Model](#2).

## Architecture Overview

The Data Import Framework follows a well-defined workflow that separates concerns of identification, extraction, and filing.

### Data Import Framework Architecture

```mermaid
flowchart TD
    subgraph "External Files"
        pdf["PDF Statements"]
        csv["CSV Files"]
        qfx["QFX/OFX Files"]
        other["Other Formats"]
    end

    subgraph "Import Scripts"
        identify["bean-identify"]
        extract["bean-extract"]
        file["bean-file"]
        ingest["Custom ingest() script"]
    end

    subgraph "Importer Configuration"
        importers["Importer Configuration File"]
        importers -->|defines| config["Configured Importers"]
    end

    subgraph "Import Modules"
        base["ImporterProtocol"]
        csv_imp["CSV Importer"]
        pdf_imp["PDF Importer"]
        ofx_imp["OFX Importer"]
        mixins["Importer Mixins"]
    end

    subgraph "Testing Framework"
        regression["Regression Testing"]
        cache["Conversion Cache"]
    end

    pdf --> identify
    csv --> identify
    qfx --> identify
    other --> identify
    
    identify -->|uses| config
    extract -->|uses| config
    file -->|uses| config
    ingest -->|uses| config

    config --> extract
    extract --> entries["Beancount Entries"]

    base --> csv_imp
    base --> pdf_imp
    base --> ofx_imp
    mixins --> csv_imp
    mixins --> pdf_imp
    mixins --> ofx_imp

    entries --> regression
    entries --> ledger["Beancount Ledger"]
```

Sources: [TODO:745-841]()

### Import Workflow

```mermaid
sequenceDiagram
    participant User
    participant Scripts as "Import Scripts"
    participant Importers as "Configured Importers"
    participant ExternalFiles as "External Files"
    participant Beancount as "Beancount System"
    
    User->>Scripts: Run bean-identify with directory
    Scripts->>ExternalFiles: Scan directory for files
    Scripts->>Importers: For each file, try identify()
    Importers->>ExternalFiles: Read file headers/content
    Importers-->>Scripts: Return matching importers
    Scripts-->>User: Display identified files/importers
    
    User->>Scripts: Run bean-extract on identified files
    Scripts->>Importers: For each file, call extract()
    Importers->>ExternalFiles: Parse file content
    Importers-->>Scripts: Return Beancount entries
    Scripts-->>User: Display extracted entries
    
    User->>Scripts: Run bean-file to file documents
    Scripts->>Importers: For each file, call file_account()/file_name()
    Importers-->>Scripts: Return destination paths
    Scripts->>ExternalFiles: Move/copy files to destinations
    Scripts-->>User: Report filed documents
    
    User->>Beancount: Include extracted entries in ledger
```

Sources: [TODO:745-841](), [CHANGES:699-732]()

## Core Components

### Importer Protocol

At the heart of the import system is the `ImporterProtocol`, which defines the interface that all importers must implement. This protocol specifies methods for identifying files, extracting entries, and determining destination accounts and filenames.

```mermaid
classDiagram
    class ImporterProtocol {
        +identify(file) bool
        +extract(file, existing_entries) list[Entry]
        +file_account(file) str
        +file_name(file) str
        +file_date(file) date
    }
    
    ImporterProtocol <|-- CSVImporter
    ImporterProtocol <|-- OFXImporter
    ImporterProtocol <|-- PDFImporter
    ImporterProtocol <|-- CustomImporter
    
    class CSVImporter {
        +constructor(config)
        -_get_columns()
        -_parse_amount()
    }
    
    class OFXImporter {
        +constructor(account_id, routing_numbers)
        -_parse_ofx()
    }
    
    class PDFImporter {
        +constructor(account_mapping)
        -_convert_pdf_to_text()
        -_extract_from_text()
    }
    
    class IdentifierMixin {
        +identify(file) bool
        -_is_matching_file()
    }
    
    class FilingMixin {
        +file_account(file) str
        +file_name(file) str
        +file_date(file) date
    }
    
    IdentifierMixin <-- CSVImporter
    FilingMixin <-- CSVImporter
    IdentifierMixin <-- PDFImporter
    FilingMixin <-- PDFImporter
```

Sources: [CHANGES:568-580]()

### Key Import Methods

Each importer must implement several key methods to participate in the import workflow:

1. **identify(file)** - Returns True if the importer can handle the given file
2. **extract(file, existing_entries)** - Extracts Beancount entries from the file
3. **file_account(file)** - Returns the account name associated with the file (for filing)
4. **file_name(file)** - Returns the preferred filename for the file (for filing)
5. **file_date(file)** - Returns the statement date for the file (for filing)

Sources: [CHANGES:699-732](), [CHANGES:568-580]()

### Importer Mixins

The framework provides mixins to make it easier to implement importers by providing reusable behavior. Starting in v2.3.1, these include:

| Mixin | Purpose |
|-------|---------|
| **identifier** | Implements the `identify()` method |
| **filing** | Implements `file_account()` and `file_name()` methods |
| **config** | Implements a simple schema with configuration |

These mixins are designed to be more composable than older implementations.

Sources: [CHANGES:568-580]()

### Import Scripts

The framework provides several command-line scripts for working with the import system:

1. **bean-identify** - Identifies which importers can process which files
2. **bean-extract** - Extracts transactions from files using matching importers
3. **bean-file** - Moves/renames files according to their accounts and dates

Additionally, users can create custom import scripts using the `ingest()` function.

Sources: [CHANGES:699-732]()

## Custom Import Scripts

Instead of using the standard command-line tools, users can create their own import scripts using the `ingest()` function. This provides more flexibility, such as:

- Implementing custom duplicate detection
- Adding pre/post-processing steps
- Customizing the workflow

An example custom import script:

```python
#!/usr/bin/env python3

from beancount.ingest import scripts_utils
from beancount.ingest.importers import csv

# Define importers
my_importers = [
    csv.Importer(...)
]

# Run the importer with custom duplicate detection
scripts_utils.ingest(
    my_importers, 
    detect_duplicates_func=my_custom_duplicate_detector
)
```

This script provides the same three subcommands as the standard tools: `identify`, `extract`, and `file`.

Sources: [CHANGES:699-732]()

## CSV Importers

The framework includes a configurable CSV importer that can handle various CSV formats from different financial institutions.

```mermaid
classDiagram
    class CSVImporter {
        +constructor(config)
        +identify(file) bool
        +extract(file, existing_entries) list[Entry]
        +file_account(file) str
        +file_name(file) str
        +file_date(file) date
    }
    
    class CSVConfig {
        +constructor()
        +col_date
        +col_narration
        +col_amount
        +col_balance
        +account
        +currency
        +skip_lines
        +csv_dialect
        +dateutil_kwds
        +encoding
        +invert_sign
    }
    
    CSVImporter --> CSVConfig: uses
```

The CSV importer can be configured to handle various column layouts and formats:

| Configuration Option | Purpose |
|---------------------|---------|
| **col_date** | Column index for transaction date |
| **col_narration** | Column index for description/narration |
| **col_amount** | Column index for transaction amount |
| **col_balance** | Column index for account balance (optional) |
| **account** | Target account for the transactions |
| **currency** | Currency to use for amounts |
| **skip_lines** | Number of header lines to skip |
| **csv_dialect** | CSV dialect settings |
| **dateutil_kwds** | Date parsing parameters |
| **encoding** | File encoding (e.g., 'utf-8', 'latin1') |
| **invert_sign** | Option to invert the sign of amounts |

Sources: [CHANGES:334-341](), [CHANGES:361-364]()

## Duplicate Detection

The import framework includes functionality to detect duplicate entries by comparing imported entries against existing entries in the ledger.

```mermaid
flowchart TD
    subgraph "Duplicate Detection"
        extract["Extracted Entries"] --> hash["Compute Entry Hashes"]
        existing["Existing Entries"] --> hash
        hash --> compare["Compare Hashes"]
        compare --> filter["Filter Duplicates"]
        filter --> result["Filtered Entries"]
    end
```

The framework allows for custom duplicate detection by providing a `detect_duplicates_func` to the `ingest()` function.

Sources: [CHANGES:699-732](), [CHANGES:771-781]()

## Regression Testing

The framework includes support for regression testing importers, which is crucial for ensuring consistent behavior over time.

```mermaid
flowchart TD
    subgraph "Regression Testing"
        test_file["Test File"] --> importer["Importer"]
        importer --> actual["Actual Output"]
        actual --> compare["Compare"]
        expected["Expected Output"] --> compare
        compare --> result["Test Result"]
    end
```

Starting with version 2.3.1, the framework provides `beancount.ingest.regression_pytest`, a pytest-based replacement for the older nose-based regression testing.

Sources: [CHANGES:620-629]()

## Caching

To improve performance when working with files that require slow conversions (like PDFs), the import framework supports on-disk caching of conversion results.

```mermaid
flowchart TD
    subgraph "File Conversion Cache"
        file["Input File"] --> check["Check Cache"]
        check -->|"Cache Hit"| cached["Use Cached Conversion"]
        check -->|"Cache Miss"| convert["Convert File"]
        convert --> update["Update Cache"]
        update --> result["Conversion Result"]
        cached --> result
    end
```

This caching mechanism can be controlled with environment variables:
- `BEANCOUNT_DISABLE_LOAD_CACHE`
- `BEANCOUNT_LOAD_CACHE_FILENAME`

or through command-line options:
- `--no-cache`
- `--cache-filename`

Sources: [CHANGES:269-277]()

## Conclusion

The Data Import Framework provides a flexible and extensible system for importing financial data into Beancount. By implementing the `ImporterProtocol`, users can create custom importers tailored to their specific financial institutions and file formats. The framework's command-line tools and Python API allow for both simple usage and advanced customization.

The design of the framework emphasizes separation of concerns, with distinct phases for identification, extraction, and filing. This architecture enables reliable and consistent transformation of external financial data into Beancount's native format.

---

# Page: Plugin Architecture

# Plugin Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGES](CHANGES)
- [Makefile](Makefile)
- [TODO](TODO)
- [beancount/core/compare.py](beancount/core/compare.py)
- [beancount/core/convert_test.py](beancount/core/convert_test.py)
- [beancount/core/display_context.py](beancount/core/display_context.py)
- [beancount/core/display_context_test.py](beancount/core/display_context_test.py)
- [beancount/core/interpolate.py](beancount/core/interpolate.py)
- [beancount/core/interpolate_test.py](beancount/core/interpolate_test.py)
- [beancount/core/prices_test.py](beancount/core/prices_test.py)
- [beancount/ops/balance.py](beancount/ops/balance.py)
- [beancount/ops/documents.py](beancount/ops/documents.py)
- [beancount/ops/pad.py](beancount/ops/pad.py)
- [beancount/parser/booking.py](beancount/parser/booking.py)
- [beancount/parser/booking_test.py](beancount/parser/booking_test.py)
- [beancount/parser/options.py](beancount/parser/options.py)
- [beancount/parser/options_test.py](beancount/parser/options_test.py)
- [beancount/plugins/check_average_cost.py](beancount/plugins/check_average_cost.py)
- [experiments/docs_rst/old/docs.py](experiments/docs_rst/old/docs.py)

</details>



## Purpose and Scope

This document describes Beancount's plugin architecture, which allows extending and customizing the behavior of the ledger processing pipeline. Plugins are Python functions that transform the list of directives after parsing and can add new entries, modify existing ones, or perform validation checks.

For information about the data import framework (a separate extension system for importing transactions), see [Data Import Framework](#4.1). For details on specific built-in plugins, see [Core Plugins](#4.3).

---

## Overview

Plugins are Python modules containing transformation functions that operate on the list of directives. After the parser reads the input file and produces raw directives, these directives pass through a series of plugin stages that can:

- Generate new directives automatically (e.g., padding transactions, document directives)
- Validate entries and produce errors (e.g., balance checks, commodity validation)
- Transform or filter entries (e.g., automatic metadata insertion, account renaming)
- Compute derived values (e.g., unrealized gains)

The plugin system allows core functionality to be modularized and enables users to extend Beancount without modifying its source code.

**Sources:** [beancount/parser/options.py:276-299](), [TODO:591-597]()

---

## Plugin Function Interface

### Module Structure

A plugin module must define a `__plugins__` attribute listing the names of callable functions to execute:

```python
__plugins__ = ("function_name",)

def function_name(entries, options_map, config_str=None):
    """Process entries and return modified entries and errors.
    
    Args:
      entries: A list of directive instances.
      options_map: A dict of options parsed from the input file.
      config_str: Optional configuration string from plugin declaration.
    Returns:
      A tuple of (new_entries, errors) where:
        - new_entries is a list of directives (possibly modified/extended)
        - errors is a list of error objects
    """
    # Plugin implementation
    return entries, []
```

### Function Signature

Plugin functions accept two or three arguments:

| Argument | Type | Required | Description |
|----------|------|----------|-------------|
| `entries` | `list[Directive]` | Yes | List of all directives to process |
| `options_map` | `dict` | Yes | Parser options including configuration |
| `config_str` | `str` or `None` | No | Optional configuration from plugin declaration |

### Return Value

Plugin functions must return a tuple `(entries, errors)`:

- **entries**: A list of directive objects (may be the same list, modified in-place, or a new list)
- **errors**: A list of error objects (typically `NamedTuple` instances with `source`, `message`, and `entry` fields)

**Sources:** [beancount/ops/balance.py:17-18,48-60](), [beancount/ops/pad.py:18-19,29-48](), [beancount/parser/options.py:276-299]()

---

## Plugin Execution Stages

### Pipeline Architecture

```mermaid
graph TB
    subgraph "Input"
        A["Parsed Directives<br/>(Raw from parser)"]
    end
    
    subgraph "Stage 1: PRE"
        PRE1["beancount.ops.documents<br/>process_documents()"]
        PRE2["Other PRE plugins"]
    end
    
    subgraph "Stage 2: Core Processing"
        B["Booking Algorithm<br/>booking.book()"]
        C["Interpolation<br/>interpolate module"]
    end
    
    subgraph "Stage 3: USER"
        U1["User Plugin 1<br/>(from option 'plugin')"]
        U2["User Plugin 2"]
        U3["User Plugin N"]
    end
    
    subgraph "Stage 4: AUTO"
        AUTO["beancount.plugins.auto<br/>(if mode='default')"]
    end
    
    subgraph "Stage 5: POST"
        POST1["beancount.ops.pad<br/>pad()"]
        POST2["beancount.ops.balance<br/>check()"]
    end
    
    subgraph "Output"
        Z["Final Entries<br/>+ Errors"]
    end
    
    A --> PRE1
    PRE1 --> PRE2
    PRE2 --> B
    B --> C
    C --> U1
    U1 --> U2
    U2 --> U3
    U3 --> AUTO
    AUTO --> POST1
    POST1 --> POST2
    POST2 --> Z
    
    style B fill:#f9f9f9
    style C fill:#f9f9f9
```

**Diagram: Plugin Execution Pipeline**

### Stage Descriptions

| Stage | When | Purpose | Examples |
|-------|------|---------|----------|
| **PRE** | Before booking | Generate directives that booking needs | `beancount.ops.documents` |
| **Booking** | After PRE | Resolve cost specs to lots | `booking.book()` |
| **Interpolation** | After booking | Complete missing amounts | `interpolate` module |
| **USER** | After interpolation | User-specified transformations | Custom plugins via `plugin` option |
| **AUTO** | After USER | Convenience features | `beancount.plugins.auto` |
| **POST** | After AUTO | Operations requiring complete booking | `pad()`, `balance.check()` |

### Stage Ordering Rationale

**PRE Stage**: Plugins in this stage run before the booking algorithm. This is necessary for plugins like `process_documents()` that automatically generate `Document` directives from filesystem scanning. These directives need to exist before booking occurs.

**USER Stage**: User-defined plugins run in the order they are declared in the input file using the `plugin` option. This allows users to control the sequence of transformations precisely.

**POST Stage**: Operations like padding (`pad()`) and balance checking (`balance.check()`) require the inventory to be fully booked and interpolated. These must run after all other transformations.

**Sources:** [beancount/ops/documents.py:1-17](), [beancount/ops/pad.py:1-18](), [beancount/ops/balance.py:1-17](), [TODO:18-22]()

---

## Configuration and Loading

### Declaring Plugins in Input Files

Plugins are declared using the `plugin` option directive in Beancount input files:

```
; Basic plugin declaration
plugin "beancount.plugins.check_commodity"

; Plugin with configuration string
plugin "beancount.plugins.check_average_cost" "0.02"

; Multiple plugins execute in order
plugin "beancount.plugins.check_commodity"
plugin "custom.plugins.my_validator"
```

### Plugin Processing Modes

The `plugin_processing_mode` option controls which preset plugins automatically run:

| Mode | Behavior |
|------|----------|
| `"default"` | Runs preset PRE and POST plugins automatically before/after user plugins |
| `"raw"` | No preset plugins run; user must explicitly load all plugins including core ones |

Example:

```
option "plugin_processing_mode" "raw"

; In raw mode, must explicitly load even core plugins
plugin "beancount.ops.documents"
plugin "beancount.ops.pad"
plugin "beancount.ops.balance"
```

**Sources:** [beancount/parser/options.py:615-630](), [TODO:18-22]()

---

## Plugin Configuration Storage

### Options Map Structure

```mermaid
graph LR
    subgraph "options_map dict"
        P["plugin: list of tuples"]
        M["plugin_processing_mode: str"]
        O["Other options..."]
    end
    
    subgraph "plugin list"
        P1["('module.name', None)"]
        P2["('module.name', 'config')"]
    end
    
    P --> P1
    P --> P2
```

**Diagram: Plugin Configuration in Options Map**

The `plugin` option in `options_map` is a list of tuples in the format:
- `(plugin_name, plugin_config)` where `plugin_name` is a Python module path string
- `plugin_config` is `None` or a configuration string

**Sources:** [beancount/parser/options.py:39-57,276-299]()

---

## Writing Custom Plugins

### Basic Plugin Template

```python
"""My custom plugin module."""

__copyright__ = "Copyright (C) 2024  Your Name"
__license__ = "GNU GPLv2"

from typing import NamedTuple
from beancount.core import data

# Define __plugins__ to export plugin functions
__plugins__ = ("my_plugin_function",)

# Define error type
class MyPluginError(NamedTuple):
    source: data.Meta
    message: str
    entry: data.Directive

def my_plugin_function(entries, options_map, config_str=None):
    """Brief description of what the plugin does.
    
    Args:
      entries: List of directives to process.
      options_map: Parser options dict.
      config_str: Optional configuration string.
    Returns:
      Tuple of (entries, errors).
    """
    errors = []
    new_entries = []
    
    for entry in entries:
        # Process each entry
        if isinstance(entry, data.Transaction):
            # Validation logic
            if some_condition(entry):
                errors.append(MyPluginError(
                    entry.meta,
                    "Error message",
                    entry
                ))
        new_entries.append(entry)
    
    return new_entries, errors
```

### Plugin Function Patterns

#### Validation Plugin

```python
def validate_something(entries, options_map):
    """Check entries for errors without modifying them."""
    errors = []
    for entry in entries:
        # Validation checks
        if not is_valid(entry):
            errors.append(ValidationError(...))
    return entries, errors  # Return original entries
```

#### Generation Plugin

```python
def generate_entries(entries, options_map):
    """Add new auto-generated entries."""
    new_entries = list(entries)  # Copy list
    
    for entry in entries:
        if should_generate(entry):
            new_entry = create_derived_entry(entry)
            new_entries.append(new_entry)
    
    new_entries.sort(key=data.entry_sortkey)  # Keep sorted
    return new_entries, []
```

#### Transformation Plugin

```python
def transform_entries(entries, options_map):
    """Modify existing entries."""
    new_entries = []
    
    for entry in entries:
        if needs_modification(entry):
            entry = modify_entry(entry)
        new_entries.append(entry)
    
    return new_entries, []
```

**Sources:** [beancount/ops/balance.py:48-186](), [beancount/ops/pad.py:29-203](), [beancount/plugins/check_average_cost.py:25-97]()

---

## Error Reporting

### Error Object Structure

Plugin errors should be `NamedTuple` instances with these fields:

```python
class PluginError(NamedTuple):
    source: data.Meta      # Metadata dict with 'filename' and 'lineno'
    message: str           # Human-readable error message
    entry: data.Directive  # The directive that caused the error (or None)
```

### Error Examples from Core Plugins

```mermaid
graph TB
    subgraph "Balance Check Plugin"
        BE["BalanceError<br/>(source, message, entry)"]
        BE1["'Balance failed for...'<br/>with diff_amount"]
        BE2["'Invalid reference to<br/>unknown account'"]
    end
    
    subgraph "Pad Plugin"
        PE["PadError<br/>(source, message, entry)"]
        PE1["'Attempt to pad entry<br/>with cost'"]
        PE2["'Unused Pad entry'"]
    end
    
    subgraph "Document Plugin"
        DE["DocumentError<br/>(source, message, entry)"]
        DE1["'Document root does<br/>not exist'"]
        DE2["'File does not exist'"]
    end
    
    BE --> BE1
    BE --> BE2
    PE --> PE1
    PE --> PE2
    DE --> DE1
    DE --> DE2
```

**Diagram: Error Types from Core Plugins**

**Sources:** [beancount/core/interpolate.py:38-43](), [beancount/ops/balance.py:1-186](), [beancount/ops/pad.py:21-27](), [beancount/ops/documents.py:20-32](), [beancount/core/compare.py:16-22]()

---

## Plugin Use Cases

### Common Plugin Purposes

| Purpose | Plugin Example | Stage | Description |
|---------|---------------|-------|-------------|
| **Validation** | `check_commodity` | USER | Ensure commodities are declared |
| **Auto-generation** | `process_documents` | PRE | Create Document directives from files |
| **Balance Assertions** | `balance.check()` | POST | Verify balance directives |
| **Auto-insertion** | `pad()` | POST | Insert padding transactions |
| **Cost Basis Checks** | `check_average_cost` | USER | Validate average cost basis |
| **Account Management** | `auto_accounts` | AUTO | Auto-open accounts |
| **Metadata Enrichment** | `fix_payees` | USER | Normalize payee strings |

### Real-World Plugin Examples

```mermaid
graph TB
    subgraph "Document Management"
        D1["process_documents<br/>Scan filesystem"]
        D2["verify_document_files_exist<br/>Check file paths"]
    end
    
    subgraph "Balance Management"
        B1["pad<br/>Insert padding txns"]
        B2["balance.check<br/>Verify assertions"]
    end
    
    subgraph "Investment Tracking"
        I1["check_average_cost<br/>Validate cost basis"]
        I2["implicit_prices<br/>Extract price directives"]
    end
    
    subgraph "Account Management"
        A1["check_commodity<br/>Require declarations"]
        A2["auto_accounts<br/>Auto-open accounts"]
    end
```

**Diagram: Plugin Categories and Examples**

**Sources:** [beancount/ops/documents.py:17](), [beancount/ops/balance.py:17](), [beancount/ops/pad.py:18](), [beancount/plugins/check_average_cost.py:25]()

---

## Plugin Loading Mechanism

### Module Import and Function Discovery

```mermaid
graph TB
    A["options_map['plugin']<br/>List of (module, config)"]
    B["Import Python module<br/>importlib"]
    C["Find __plugins__ attribute"]
    D["Get function objects"]
    E["Execute function<br/>(entries, options_map, config)"]
    F["Collect (new_entries, errors)"]
    
    A --> B
    B --> C
    C --> D
    D --> E
    E --> F
    
    style B fill:#f9f9f9
    style E fill:#f9f9f9
```

**Diagram: Plugin Loading and Execution Flow**

### Execution Details

1. **Import**: The loader imports the specified Python module using `importlib`
2. **Discovery**: Accesses the `__plugins__` module attribute to find function names
3. **Invocation**: Calls each function with `(entries, options_map)` or `(entries, options_map, config_str)`
4. **Collection**: Accumulates returned entries and errors
5. **Chaining**: Output entries from one plugin become input to the next

**Sources:** [beancount/parser/options.py:276-299]()

---

## Integration with Core Processing

### Complete Processing Pipeline

```mermaid
graph TB
    subgraph "Parser"
        P["Flex/Bison Parser<br/>beancount/parser/lexer.l<br/>beancount/parser/grammar.y"]
    end
    
    subgraph "Loader"
        L["loader.py<br/>load_file()"]
    end
    
    subgraph "PRE Plugins"
        PRE["process_documents()"]
    end
    
    subgraph "Core Algorithms"
        BOOK["booking.book()<br/>Resolve lots"]
        INTERP["interpolate<br/>Fill missing amounts"]
    end
    
    subgraph "USER/AUTO Plugins"
        USER["User plugins<br/>from 'plugin' option"]
        AUTO["auto plugins"]
    end
    
    subgraph "POST Plugins"
        POST["pad(), balance.check()"]
    end
    
    subgraph "Output"
        OUT["Final entries + errors"]
    end
    
    P --> L
    L --> PRE
    PRE --> BOOK
    BOOK --> INTERP
    INTERP --> USER
    USER --> AUTO
    AUTO --> POST
    POST --> OUT
```

**Diagram: Plugin Integration in Complete Pipeline**

The plugin system integrates seamlessly with core processing:

- **Before booking**: PRE plugins can generate directives that the booking algorithm will process
- **After booking**: POST plugins operate on fully booked and interpolated entries
- **USER stage**: Provides a clean extension point between core algorithms and final validation

**Sources:** [beancount/parser/booking.py:26-54](), [beancount/core/interpolate.py:1-4]()

---

## Configuration Validation

### Plugin Option Validation

The `options_validate_plugin()` function parses plugin declarations:

```python
# Input: "module.name:config_string"
# Output: ("module.name", "config_string")

# Input: "module.name"  
# Output: ("module.name", None)
```

This allows plugins to receive optional configuration:

```
plugin "beancount.plugins.check_average_cost" "0.02"
```

The `"0.02"` string is passed as the `config_str` argument to `validate_average_cost()`.

**Sources:** [beancount/parser/options.py:39-57]()

---

## Testing Plugins

### Unit Testing Pattern

```python
from beancount import loader
from beancount.parser import cmptest

class TestMyPlugin(cmptest.TestCase):
    @loader.load_doc()
    def test_plugin_behavior(self, entries, errors, options_map):
        """
        plugin "my.plugin.module"
        
        2014-01-01 open Assets:Test
        2014-01-02 * "Test transaction"
          Assets:Test  100 USD
          Equity:Opening
        """
        # Assertions on entries and errors
        self.assertFalse(errors)
        self.assertEqual(2, len(entries))
```

The `@loader.load_doc()` decorator processes the docstring as a Beancount file, executing all configured plugins.

**Sources:** [beancount/core/interpolate_test.py:1-7,83-147](), [beancount/parser/booking_test.py:26-46]()

---

## Plugin Development Guidelines

### Best Practices

1. **Immutability**: Treat entries as immutable; create new instances using `entry._replace()` when modifications are needed
2. **Error Reporting**: Always return detailed errors with source metadata for user-friendly error messages
3. **Sorting**: Keep entries sorted by date using `data.entry_sortkey` after adding new entries
4. **Idempotency**: Design plugins to be safely run multiple times if possible
5. **Documentation**: Include clear docstrings explaining the plugin's purpose and configuration options

### Performance Considerations

- Avoid recomputing account balances if not needed; reuse existing structures
- For expensive operations, consider caching results
- Process only relevant entry types to avoid unnecessary iterations

**Sources:** [beancount/ops/documents.py:35-67](), [beancount/ops/pad.py:29-203]()

---

## Future Evolution

### Planned Changes

From the TODO file, future plugin architecture improvements include:

1. **Default Mode**: Making `plugin_processing_mode="pedantic"` the default, requiring explicit plugin loading
2. **Core Feature Migration**: Moving more built-in features (Open/Close, Balance, Pad, Documents) into separate plugins
3. **Dynamic Directives**: Allowing plugins to register custom directive types with the parser
4. **Preset Configurations**: Providing preset plugin combinations (e.g., "PEDANTIC" mode with all validation plugins)

These changes aim to make the core more minimal and give users fine-grained control over which features to enable.

**Sources:** [TODO:18-22,591-737](), [CHANGES:8-26]()

---

# Page: Core Plugins

# Core Plugins

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGES](CHANGES)
- [Makefile](Makefile)
- [TODO](TODO)
- [beancount/core/compare.py](beancount/core/compare.py)
- [beancount/core/convert_test.py](beancount/core/convert_test.py)
- [beancount/core/display_context.py](beancount/core/display_context.py)
- [beancount/core/display_context_test.py](beancount/core/display_context_test.py)
- [beancount/core/interpolate.py](beancount/core/interpolate.py)
- [beancount/core/interpolate_test.py](beancount/core/interpolate_test.py)
- [beancount/core/prices_test.py](beancount/core/prices_test.py)
- [beancount/ops/balance.py](beancount/ops/balance.py)
- [beancount/ops/documents.py](beancount/ops/documents.py)
- [beancount/ops/pad.py](beancount/ops/pad.py)
- [beancount/parser/booking.py](beancount/parser/booking.py)
- [beancount/parser/booking_test.py](beancount/parser/booking_test.py)
- [beancount/parser/options.py](beancount/parser/options.py)
- [beancount/parser/options_test.py](beancount/parser/options_test.py)
- [beancount/plugins/check_average_cost.py](beancount/plugins/check_average_cost.py)
- [experiments/docs_rst/old/docs.py](experiments/docs_rst/old/docs.py)

</details>



This page documents the built-in plugins that ship with Beancount and provide essential accounting functionality. These plugins implement features like balance checking, automatic padding, document management, and various validation rules.

For information about writing custom plugins and understanding the plugin architecture, see [Plugin Architecture](#4.2). For importing data through the import framework, see [Data Import Framework](#4.1).

---

## Purpose and Scope

Core plugins are pre-built transformation functions that operate on the list of parsed directives to perform critical accounting operations. Unlike user-defined plugins, core plugins are either automatically invoked by the loader (when using `default` processing mode) or provide fundamental functionality that most ledgers require (like balance assertions and padding).

This document covers:
- The four-stage plugin execution pipeline
- Individual core plugin functionality and configuration
- How core plugins integrate with the loader
- Common patterns and error handling

---

## Plugin Execution Pipeline

Plugins execute in four distinct stages during the loading process, allowing precise control over when transformations occur relative to the booking algorithm:

```mermaid
graph TB
    subgraph Input["Input Stage"]
        A["Parsed Entries"]
    end
    
    subgraph PRE["PLUGINS_PRE Stage"]
        B["beancount.ops.documents::process_documents"]
    end
    
    subgraph Booking["Booking & Interpolation"]
        C["booking.book()"]
        D["interpolate"]
    end
    
    subgraph USER["USER Stage"]
        E["User-defined plugins<br/>(from 'plugin' option)"]
    end
    
    subgraph AUTO["PLUGINS_AUTO Stage"]
        F["beancount.plugins.auto"]
    end
    
    subgraph POST["PLUGINS_POST Stage"]
        G["beancount.ops.pad::pad"]
        H["beancount.ops.balance::check"]
    end
    
    subgraph Output["Output Stage"]
        I["Final Entries + Errors"]
    end
    
    A --> B
    B --> C
    C --> D
    D --> E
    E --> F
    F --> G
    G --> H
    H --> I
    
    style PRE fill:#f9f9f9
    style USER fill:#f9f9f9
    style AUTO fill:#f9f9f9
    style POST fill:#f9f9f9
```

**Sources:** [beancount/parser/options.py:280-298](), [TODO:18-22]()

### Stage Definitions

| Stage | Timing | Purpose | Typical Plugins |
|-------|--------|---------|-----------------|
| **PLUGINS_PRE** | Before booking | Generate directives before cost resolution | `process_documents` |
| **USER** | After interpolation | User-specified transformations | Custom plugins via `plugin` option |
| **PLUGINS_AUTO** | After user plugins | Convenience auto-features | Auto-plugin suite |
| **PLUGINS_POST** | Final stage | Operations requiring complete booking | `pad`, `check` (balance validation) |

The `plugin_processing_mode` option in [beancount/parser/options.py:615-630]() controls whether core plugins are automatically loaded (`default` mode) or must be explicitly specified (`raw` mode).

**Sources:** [beancount/parser/options.py:615-630](), [TODO:18-22]()

---

## Document Management Plugins

### process_documents

**Module:** `beancount.ops.documents`  
**Function:** `process_documents(entries, options_map)`  
**Stage:** PLUGINS_PRE  
**Declaration:** [beancount/ops/documents.py:17]()

Automatically creates `Document` directives by scanning directory hierarchies for dated files. This plugin searches for files matching the pattern `YYYY-MM-DD.*` within the directories specified by the `documents` option.

```mermaid
graph LR
    A["options_map['documents']"] --> B["process_documents()"]
    C["File System<br/>YYYY-MM-DD.* files"] --> B
    D["Existing entries"] --> B
    E["getters.get_accounts()"] --> B
    B --> F["New Document directives"]
    B --> G["DocumentError list"]
    
    style B fill:#f9f9f9
```

**Sources:** [beancount/ops/documents.py:35-67]()

#### Algorithm

1. Retrieve valid account names from existing entries using `getters.get_accounts()` [beancount/ops/documents.py:55]()
2. For each directory in `options_map["documents"]`:
   - Walk the account hierarchy using `account.walk()` [beancount/ops/documents.py:129]()
   - Match files against pattern `(\d\d\d\d)-(\d\d)-(\d\d).*` [beancount/ops/documents.py:132]()
   - Create `Document` directive with parsed date and full file path [beancount/ops/documents.py:175-183]()
3. Merge new directives with existing entries and sort [beancount/ops/documents.py:64-65]()

#### Configuration

```python
option "documents" "/path/to/documents/archive"
option "documents" "/another/path"
```

Multiple `documents` options can be specified. Paths are resolved relative to the input file location if not absolute [beancount/ops/documents.py:115-117]().

#### Error Conditions

The plugin generates `DocumentError` instances for:
- Non-existent document root directory [beancount/ops/documents.py:121-125]()
- Invalid date in filename [beancount/ops/documents.py:166-173]()
- Documents in non-existent accounts (when `strict=True`) [beancount/ops/documents.py:139-159]()

**Sources:** [beancount/ops/documents.py:35-186]()

---

### verify_document_files_exist

**Module:** `beancount.ops.documents`  
**Function:** `verify_document_files_exist(entries, options_map)`  
**Stage:** Can be explicitly loaded  
**Declaration:** [beancount/ops/documents.py:17]()

Validates that all explicitly declared `Document` directives point to files that exist on the filesystem.

```python
2024-01-15 document Assets:Bank:Checking "statement.pdf"
```

This plugin iterates through all `Document` entries and checks `path.exists(entry.filename)` [beancount/ops/documents.py:83](), generating a `DocumentError` if the file is not found.

**Sources:** [beancount/ops/documents.py:70-89]()

---

## Balance Validation Plugin

### check (Balance Assertions)

**Module:** `beancount.ops.balance`  
**Function:** `check(entries, options_map)`  
**Stage:** PLUGINS_POST  
**Declaration:** [beancount/ops/balance.py:17]()

Processes `Balance` directives to verify that computed account balances match expected values at specific dates. This is a fundamental double-entry bookkeeping control.

```mermaid
graph TB
    subgraph Input["Input"]
        A["Transaction entries"]
        B["Balance directives"]
        C["Open/Close map"]
    end
    
    subgraph Processing["Balance Checking Algorithm"]
        D["Initialize RealAccount tree"]
        E["For each Transaction:<br/>update account inventories"]
        F["For each Balance:<br/>check expected vs actual"]
        G["Calculate tolerance"]
        H["Compare with abs(diff) > tolerance"]
    end
    
    subgraph Output["Output"]
        I["Original/modified entries"]
        J["BalanceError list"]
    end
    
    A --> E
    B --> F
    C --> F
    D --> E
    E --> F
    F --> G
    G --> H
    H --> I
    H --> J
    
    style Processing fill:#f9f9f9
```

**Sources:** [beancount/ops/balance.py:48-185]()

#### Implementation Details

The plugin maintains a partial realization tree (`RealAccount`) [beancount/ops/balance.py:71]() tracking only accounts that have balance assertions or their children. This optimization avoids computing balances for irrelevant accounts.

**Key steps:**

1. **Identify asserted accounts** [beancount/ops/balance.py:75]()
   ```python
   asserted_accounts = {entry.account for entry in entries 
                        if isinstance(entry, Balance)}
   ```

2. **Create account tree** using `realization.get_or_create()` [beancount/ops/balance.py:87]()

3. **Process transactions** by updating account inventories [beancount/ops/balance.py:93-102]()
   ```python
   real_account.balance.add_position(posting)
   ```

4. **Check balances** by computing subtree balance and comparing [beancount/ops/balance.py:146-148]()
   ```python
   subtree_balance = realization.compute_balance(real_account, leaf_only=False)
   balance_amount = subtree_balance.get_currency_units(expected_amount.currency)
   diff_amount = amount.sub(balance_amount, expected_amount)
   ```

#### Tolerance Calculation

Tolerance is computed using `get_balance_tolerance()` [beancount/ops/balance.py:20-45]():

```python
if balance_entry.tolerance is not None:
    tolerance = balance_entry.tolerance  # Explicit override
else:
    expo = balance_entry.amount.number.as_tuple().exponent
    if expo < 0:
        tolerance = ONE.scaleb(expo) * tolerance_multiplier * 2
    else:
        tolerance = ZERO
```

The tolerance multiplier from options is doubled for balance assertions to be more forgiving [beancount/ops/balance.py:40]().

#### Balance Directive Syntax

```python
# Basic balance assertion
2024-01-15 balance Assets:Checking  1000.00 USD

# With explicit tolerance
2024-01-15 balance Assets:Checking  1000.00 USD ~ 0.01 USD
```

**Sources:** [beancount/ops/balance.py:48-185]()

---

## Padding Plugin

### pad (Automatic Padding)

**Module:** `beancount.ops.pad`  
**Function:** `pad(entries, options_map)`  
**Stage:** PLUGINS_POST  
**Declaration:** [beancount/ops/pad.py:18]()

Automatically synthesizes transactions to fulfill balance assertions. When a `Pad` directive is followed by a `Balance` directive that doesn't match the computed balance, this plugin inserts a padding transaction.

```mermaid
graph TB
    subgraph Directives["Input Directives"]
        A["Pad directive"]
        B["Transactions<br/>(changing balance)"]
        C["Balance directive<br/>(assertion)"]
    end
    
    subgraph Algorithm["Padding Algorithm"]
        D["Track active Pad per account"]
        E["Accumulate running balance"]
        F["On Balance: compute diff"]
        G["Check diff > tolerance"]
        H["Generate padding Transaction"]
    end
    
    subgraph Validation["Validation"]
        I["Check no cost positions"]
        J["Update padded_lots set"]
    end
    
    subgraph Output["Output"]
        K["Padded entries list"]
        L["PadError list"]
    end
    
    A --> D
    B --> E
    C --> F
    D --> F
    E --> F
    F --> G
    G -->|Yes| H
    H --> I
    I --> J
    J --> K
    G -->|No| J
    D --> L
    
    style Algorithm fill:#f9f9f9
```

**Sources:** [beancount/ops/pad.py:29-203]()

#### Padding Logic

1. **Group Pad directives** by account [beancount/ops/pad.py:53]()
2. **Process postings by account** using `realization.postings_by_account()` [beancount/ops/pad.py:56]()
3. **Track active pad** and padded currency lots [beancount/ops/pad.py:64-65, 75]()
4. **On Balance directive:**
   - Compute difference: `diff_amount = balance_amount - check_amount` [beancount/ops/pad.py:101]()
   - Check tolerance using `balance.get_balance_tolerance()` [beancount/ops/pad.py:104]()
   - If `abs(diff_amount.number) > tolerance` and not previously padded: [beancount/ops/pad.py:106]()
     - Verify no positions at cost exist [beancount/ops/pad.py:115-131]()
     - Create padding transaction [beancount/ops/pad.py:142-154]()
     - Mark currency as padded [beancount/ops/pad.py:189]()

#### Synthesized Transaction Structure

```python
new_entry = Transaction(
    active_pad.meta.copy(),
    active_pad.date,
    flags.FLAG_PADDING,  # 'P' flag
    None,
    "(Padding inserted for Balance of {} for difference {})".format(...),
    EMPTY_SET, EMPTY_SET, []
)
```

Two postings are created:
- Padded account: receives the difference [beancount/ops/pad.py:157-164]()
- Source account: provides the difference [beancount/ops/pad.py:166-176]()

#### Usage Example

```python
2024-01-01 open Assets:Checking
2024-01-01 open Equity:Opening-Balances

2024-01-01 pad Assets:Checking Equity:Opening-Balances

; Some transactions might be missing here...

2024-01-15 balance Assets:Checking  1000.00 USD
```

If the computed balance is 950.00 USD, a padding transaction for 50.00 USD will be automatically inserted at 2024-01-01.

#### Error Conditions

- **Unused Pad entries**: Pad followed by no balance or perfectly matching balance [beancount/ops/pad.py:201]()
- **Pad on positions at cost**: Cannot pad accounts holding positions with costs [beancount/ops/pad.py:122-131]()

**Sources:** [beancount/ops/pad.py:29-203]()

---

## Validation Plugins

### validate_average_cost

**Module:** `beancount.plugins.check_average_cost`  
**Function:** `validate_average_cost(entries, options_map, config_str)`  
**Stage:** USER (explicit load)  
**Declaration:** [beancount/plugins/check_average_cost.py:25]()

Ensures that reducing postings in accounts with `NONE` booking method stay within a tolerance of the average cost basis. This plugin approximates the behavior that an `AVERAGE` booking method would provide.

```mermaid
graph TB
    subgraph Config["Configuration"]
        A["config_str<br/>(tolerance fraction)"]
        B["DEFAULT_TOLERANCE = 0.01"]
    end
    
    subgraph Processing["Validation Algorithm"]
        C["For each Transaction"]
        D["Check if account.booking == NONE"]
        E["Track balance per<br/>(account, currency, cost_currency)"]
        F["On reducing posting<br/>(units < 0)"]
        G["Calculate average cost<br/>from balance"]
        H["Check if posting.cost.number<br/>within tolerance"]
    end
    
    subgraph Output["Output"]
        I["MatchBasisError if outside tolerance"]
    end
    
    A --> H
    B --> H
    C --> D
    D --> E
    E --> F
    F --> G
    G --> H
    H --> I
    
    style Processing fill:#f9f9f9
```

**Sources:** [beancount/plugins/check_average_cost.py:38-97]()

#### Algorithm

1. Parse tolerance from config string [beancount/plugins/check_average_cost.py:49-57]()
2. Get account open/close map with booking methods [beancount/plugins/check_average_cost.py:62]()
3. For each transaction with postings to NONE-booked accounts:
   - Track balance in key `(account, units.currency, cost.currency)` [beancount/plugins/check_average_cost.py:70-76]()
   - On reducing posting (`units.number < ZERO`):
     - Compute average cost: `balance.average().get_only_position()` [beancount/plugins/check_average_cost.py:78]()
     - Validate cost is within bounds: `min_valid <= posting.cost.number <= max_valid` [beancount/plugins/check_average_cost.py:83]()
   - Add position to balance [beancount/plugins/check_average_cost.py:96]()

#### Configuration

```python
plugin "beancount.plugins.check_average_cost" "0.02"  ; 2% tolerance
```

Default tolerance is 1% (`0.01`) [beancount/plugins/check_average_cost.py:35]().

#### Use Case

This plugin is intended for accounts using the `NONE` booking method where you want to manually ensure approximate average cost behavior until the `AVERAGE` booking method is fully implemented.

**Sources:** [beancount/plugins/check_average_cost.py:1-98]()

---

## Plugin Processing Modes

The `plugin_processing_mode` option controls whether core plugins are automatically loaded:

```mermaid
graph LR
    subgraph Modes["Processing Modes"]
        A["plugin_processing_mode<br/>(option)"]
    end
    
    subgraph Default["default mode"]
        B["Automatic core plugins:<br/>- documents<br/>- pad<br/>- balance"]
        C["+ User plugins"]
    end
    
    subgraph Raw["raw mode"]
        D["NO automatic plugins"]
        E["User must explicitly load<br/>ALL desired plugins"]
    end
    
    A -->|"default"| B
    A -->|"raw"| D
    B --> C
    D --> E
    
    style Default fill:#f9f9f9
    style Raw fill:#f9f9f9
```

**Sources:** [beancount/parser/options.py:615-630]()

### Default Mode

In `default` mode, core plugins are automatically added to the pipeline. This is the standard operating mode for most users.

```python
option "plugin_processing_mode" "default"
```

### Raw Mode

In `raw` mode, no automatic plugins are loaded. Users must explicitly specify all plugins they want:

```python
option "plugin_processing_mode" "raw"

plugin "beancount.ops.documents"
plugin "beancount.ops.pad"
plugin "beancount.ops.balance"
plugin "my_custom_plugin"
```

This provides full control over plugin ordering, which is important when plugins have dependencies on each other.

**Sources:** [beancount/parser/options.py:615-630]()

---

## Plugin Data Flow

Understanding how plugins transform the entry list:

```mermaid
sequenceDiagram
    participant Parser
    participant PrePlugins as PRE Plugins
    participant Booking as Booking/Interpolation
    participant UserPlugins as USER Plugins
    participant AutoPlugins as AUTO Plugins
    participant PostPlugins as POST Plugins
    
    Parser->>PrePlugins: (entries, options_map)
    Note over PrePlugins: process_documents
    PrePlugins->>Booking: (entries + docs, options_map)
    Note over Booking: Cost resolution<br/>Amount interpolation
    Booking->>UserPlugins: (entries, options_map)
    Note over UserPlugins: User-specified plugins
    UserPlugins->>AutoPlugins: (entries, options_map)
    Note over AutoPlugins: Auto-features
    AutoPlugins->>PostPlugins: (entries, options_map)
    Note over PostPlugins: pad, then check
    PostPlugins->>Parser: (final_entries, errors)
```

**Sources:** [TODO:18-22]()

Each plugin receives:
- `entries`: List of directives (sorted by date)
- `options_map`: Configuration dictionary
- Optional `config_str`: Plugin-specific configuration

Each plugin returns:
- `entries`: Modified/augmented list of directives
- `errors`: List of error objects (NamedTuple with `source`, `message`, `entry`)

**Sources:** [beancount/parser/options.py:280-298]()

---

## Common Error Types

Core plugins define specific error types as NamedTuples:

| Error Type | Module | Purpose |
|------------|--------|---------|
| `BalanceError` | `beancount.core.interpolate` | Balance assertion failures |
| `PadError` | `beancount.ops.pad` | Padding-related errors |
| `DocumentError` | `beancount.ops.documents` | Document finding/validation |
| `BookingError` | `beancount.parser.booking` | Booking and lot matching errors |
| `MatchBasisError` | `beancount.plugins.check_average_cost` | Average cost violations |

All error types follow the pattern:
```python
class ErrorName(NamedTuple):
    source: data.Meta      # File location
    message: str           # Error description
    entry: data.Directive  # Related entry (may be None)
```

**Sources:** [beancount/core/interpolate.py:38-43](), [beancount/ops/pad.py:21-26](), [beancount/ops/documents.py:20-32](), [beancount/plugins/check_average_cost.py:28]()

---

## Future Development

The TODO file indicates ongoing work to move more core functionality into plugins:

- **Balance checks** as optional plugin [TODO:692]()
- **Open/Close directives** enforcement as plugin [TODO:696-702]()
- **Document directives** improvements [TODO:599-688]()
- **Default plugin mode** to include all pedantic checks [TODO:18-22]()

The goal is to make the core more modular while maintaining backward compatibility through the `plugin_processing_mode` option.

**Sources:** [TODO:591-738]()

---

# Page: Prices and Valuation

# Prices and Valuation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGES](CHANGES)
- [Makefile](Makefile)
- [TODO](TODO)
- [beancount/core/account.py](beancount/core/account.py)
- [beancount/core/account_types.py](beancount/core/account_types.py)
- [beancount/core/amount.py](beancount/core/amount.py)
- [beancount/core/data.py](beancount/core/data.py)
- [beancount/core/getters.py](beancount/core/getters.py)
- [beancount/core/inventory.py](beancount/core/inventory.py)
- [beancount/core/inventory_test.py](beancount/core/inventory_test.py)
- [beancount/core/number.py](beancount/core/number.py)
- [beancount/core/number_test.py](beancount/core/number_test.py)
- [beancount/core/position.py](beancount/core/position.py)
- [beancount/core/prices.py](beancount/core/prices.py)
- [beancount/core/realization.py](beancount/core/realization.py)
- [beancount/loader.py](beancount/loader.py)
- [beancount/loader_test.py](beancount/loader_test.py)
- [beancount/parser/booking_full.py](beancount/parser/booking_full.py)
- [beancount/parser/booking_full_test.py](beancount/parser/booking_full_test.py)
- [beancount/parser/booking_method.py](beancount/parser/booking_method.py)
- [pyproject.toml](pyproject.toml)

</details>



## Purpose and Scope

This document explains how Beancount maintains historical prices and uses them to value holdings at market rates. The price system allows you to:

- Declare explicit prices between currency pairs using `Price` directives
- Build a database of historical prices from transactions and explicit declarations
- Look up prices at specific dates or find the latest available price
- Convert amounts and positions from one currency to another
- Compute market values of holdings for reporting purposes

For information about how prices interact with the booking process (matching lots to reduce positions), see the booking documentation (page 3.2). For details on the `Inventory` and `Position` classes that represent holdings, see pages 2.2 and 2.4.

---

## Price Directives

The `Price` directive declares the exchange rate between two currencies at a specific date.

### Data Structure

The `Price` directive is defined as a NamedTuple in [beancount/core/data.py:372-394]():

| Field | Type | Description |
|-------|------|-------------|
| `meta` | `Meta` | Dictionary with `filename` and `lineno` metadata |
| `date` | `datetime.date` | Date when this price is effective |
| `currency` | `Currency` (str) | The base currency being priced (e.g., "HOOL") |
| `amount` | `Amount` | The price: number of units and quote currency (e.g., "120.00 USD") |

### Sources of Price Entries

Price entries enter the system through two mechanisms:

1. **Explicit declarations** in the input file:
   ```
   2024-01-15 price HOOL 125.00 USD
   ```

2. **Implicit creation** from transaction postings with price annotations:
   ```
   2024-01-15 * "Buy stock"
     Assets:Investments  10 HOOL @ 125.00 USD
     Assets:Cash
   ```
   This transaction automatically creates an implicit Price entry.

**Diagram: Price Entry Sources**

```mermaid
graph TB
    InputFile["Input File<br/>(*.beancount)"]
    Parser["parser.parse_string()<br/>parser.parse_file()"]
    Transactions["Transaction entries<br/>with @ price annotations"]
    ExplicitPrices["Explicit Price directives"]
    Entries["entries list"]
    
    InputFile --> Parser
    Parser --> Transactions
    Parser --> ExplicitPrices
    Transactions --> Entries
    ExplicitPrices --> Entries
    
    Entries --> PriceMap["build_price_map()"]
    PriceMap --> Database["PriceMap database"]
```

Sources: [beancount/core/data.py:372-394](), [beancount/core/prices.py:60-81]()

---

## Price Database Structure

### The PriceMap Class

The `PriceMap` is a specialized dictionary that stores historical prices, defined in [beancount/core/prices.py:46-58]():

```python
class PriceMap(dict):
    """A price map dictionary with forward_pairs attribute."""
    __slots__ = ("forward_pairs",)
```

**Key characteristics:**

- **Keys**: Tuples of `(base_currency, quote_currency)` pairs
- **Values**: Sorted lists of `(date, Decimal)` tuples representing price history
- **Bidirectionality**: Contains both forward pairs (e.g., USD/EUR) and their automatically computed inverses (EUR/USD)
- **forward_pairs**: Attribute listing which currency pairs are the original forward pairs vs computed inverses

### Building the PriceMap

The `build_price_map()` function in [beancount/core/prices.py:60-143]() constructs the price database:

**Diagram: PriceMap Construction Flow**

```mermaid
graph TD
    Entries["List of Entries<br/>(all directive types)"]
    Filter["Filter Price and<br/>Transaction entries"]
    
    BuildMap["build_price_map()"]
    
    ExtractPrices["Extract explicit<br/>Price directives"]
    ExtractTxnPrices["Extract implicit prices<br/>from Transaction postings"]
    
    GroupByPair["Group by<br/>(base, quote) pair"]
    SortByDate["Sort by date,<br/>keep latest per day"]
    
    ComputeInverse["Compute inverse pairs<br/>1/price for (quote, base)"]
    
    Reconcile["Reconcile forward/inverse:<br/>keep pair with more data points"]
    
    PriceMap["PriceMap<br/>{(base,quote): [(date,price)]}"]
    
    Entries --> BuildMap
    BuildMap --> Filter
    Filter --> ExtractPrices
    Filter --> ExtractTxnPrices
    ExtractPrices --> GroupByPair
    ExtractTxnPrices --> GroupByPair
    GroupByPair --> SortByDate
    SortByDate --> ComputeInverse
    ComputeInverse --> Reconcile
    Reconcile --> PriceMap
```

**Key behaviors** from [beancount/core/prices.py:60-143]():

1. If multiple prices exist for the same currency pair on the same date, only the latest is kept
2. Inverse pairs are automatically computed: if you have USD/CAD prices, CAD/USD is automatically available
3. When both forward and inverse pairs exist in the input, the one with fewer data points is converted to match the other
4. Zero prices are allowed but logged as warnings ([beancount/core/prices.py:106-111]())

Sources: [beancount/core/prices.py:46-143](), [CHANGES:907-909]()

---

## Price Lookup Operations

The `prices` module provides several functions to query the price database:

### Core Lookup Functions

| Function | Description | Returns |
|----------|-------------|---------|
| `get_latest_price(price_map, base_quote)` | Most recent price for a currency pair | `(date, Decimal)` or `None` |
| `get_price(price_map, base_quote, date)` | Price at or before a specific date | `(date, Decimal)` or `None` |
| `get_all_prices(price_map, base_quote)` | Complete price history | List of `(date, Decimal)` tuples |

**Diagram: Price Lookup Process**

```mermaid
graph TB
    Query["Price Query<br/>get_price(price_map, (base, quote), date)"]
    
    CheckMap["Check if<br/>(base, quote)<br/>exists in map"]
    
    NotFound["Return None"]
    Found["Get sorted list<br/>[(date, price), ...]"]
    
    BinarySearch["bisect_key.bisect_right_with_key()<br/>Find rightmost price <= date"]
    
    NoMatch["No price on or before date"]
    Match["Return (price_date, price)"]
    
    Query --> CheckMap
    CheckMap -->|"Not found"| NotFound
    CheckMap -->|"Found"| Found
    Found --> BinarySearch
    BinarySearch -->|"Index 0"| NoMatch
    BinarySearch -->|"Index > 0"| Match
    NoMatch --> NotFound
```

**Implementation details** from [beancount/core/prices.py:166-246]():

- Uses binary search via `bisect_key.bisect_right_with_key()` for efficient date-based lookups
- Returns prices on or before the requested date (not after)
- Supports both forward and inverse lookups automatically
- The `date` parameter can be `None` to get the absolute latest price

**Example usage pattern:**

```python
# Build price map from entries
price_map = prices.build_price_map(entries)

# Get latest price for HOOL in USD
latest = prices.get_latest_price(price_map, ('HOOL', 'USD'))
# Returns: (datetime.date(2024, 1, 15), Decimal('125.00'))

# Get price at specific date
historical = prices.get_price(price_map, ('HOOL', 'USD'), 
                              datetime.date(2024, 1, 10))
# Returns: (datetime.date(2024, 1, 10), Decimal('123.50'))
```

Sources: [beancount/core/prices.py:145-246](), [beancount/utils/bisect_key.py]()

---

## Currency Conversion

### Converting Individual Amounts

The `convert` module (referenced in [beancount/core/inventory.py:50]()) provides conversion functions. The basic conversion formula:

```
target_amount = source_amount * exchange_rate
```

When you have:
- 100 HOOL at 125.00 USD/HOOL
- Result: 12,500 USD

### Price Projection Across Currencies

The `project()` function in [beancount/core/prices.py:388-459]() enables multi-hop currency conversions:

**Diagram: Price Projection Process**

```mermaid
graph LR
    Base["Base Currency<br/>(e.g., HOOL)"]
    Target1["Target Currency 1<br/>(e.g., USD)"]
    Target2["Target Currency 2<br/>(e.g., CAD)"]
    
    DirectPrice["Direct price<br/>HOOL -> USD"]
    ChainPrice["Chain prices<br/>USD -> CAD"]
    
    Result["Projected prices:<br/>HOOL -> USD<br/>HOOL -> CAD"]
    
    Base --> DirectPrice
    DirectPrice --> Target1
    Target1 --> ChainPrice
    ChainPrice --> Target2
    DirectPrice --> Result
    ChainPrice --> Result
```

The `project()` function takes a base currency and projects it to multiple target currencies by chaining available prices. For example, if you have:
- HOOL priced in USD
- USD priced in CAD

You can project HOOL prices into CAD by multiplication: `HOOL_in_CAD = HOOL_in_USD * USD_in_CAD`

**Function signature** from [beancount/core/prices.py:388-396]():

```python
def project(price_map, base, date=None, currencies=None):
    """Project prices from base currency to target currencies.
    
    Args:
      price_map: PriceMap instance
      base: Base currency string
      date: Optional date; if None, uses latest prices
      currencies: Target currencies; if None, projects to all available
    Returns:
      List of (currency, Decimal) price pairs
    """
```

Sources: [beancount/core/prices.py:388-459](), [CHANGES:124-125]()

---

## Market Valuation of Holdings

### Converting Positions to Market Value

Holdings (positions in an inventory) can be valued at market price using the reduction pattern:

**Diagram: Inventory Valuation Flow**

```mermaid
graph TB
    Inventory["Inventory<br/>{(currency, cost): Position}"]
    
    PriceMap["PriceMap<br/>Historical price database"]
    
    GetValue["inventory.reduce(<br/>  convert.get_value,<br/>  price_map,<br/>  date<br/>)"]
    
    IterPositions["Iterate each Position<br/>in inventory"]
    
    Lookup["For each position:<br/>prices.get_price(<br/>  (units.currency, target),<br/>  date<br/>)"]
    
    Convert["Convert:<br/>units × price = value_amount"]
    
    Accumulate["Accumulate to new<br/>Inventory with<br/>converted amounts"]
    
    Result["Valued Inventory<br/>(all in target currency)"]
    
    Inventory --> GetValue
    PriceMap --> GetValue
    GetValue --> IterPositions
    IterPositions --> Lookup
    Lookup --> Convert
    Convert --> Accumulate
    Accumulate --> Result
```

**Implementation in code:**

The `Inventory.reduce()` method in [beancount/core/inventory.py:336-350]() applies a conversion function to each position:

```python
# Example: Value inventory at market prices in USD
price_map = prices.build_price_map(entries)
valued_inventory = inventory.reduce(
    convert.get_value,
    price_map,
    datetime.date(2024, 1, 15)
)
```

The `convert.get_value()` function (referenced from [beancount/core/inventory.py:349]()) performs the actual conversion:

1. Extracts the position's units (e.g., 10 HOOL)
2. Looks up the price in the price map (e.g., 125.00 USD per HOOL)
3. Multiplies: 10 × 125.00 = 1,250.00 USD
4. Returns an `Amount` in the target currency

### Other Conversion Methods

The `inventory.reduce()` method in [beancount/core/inventory.py:336-350]() supports multiple conversion strategies:

| Converter | Purpose | Result |
|-----------|---------|--------|
| `convert.get_cost` | Convert to cost basis | Original acquisition cost |
| `convert.get_units` | Strip costs, keep units only | Aggregate same currency |
| `convert.get_value` | Convert to market value | Current market price |

**Example pattern:**

```python
# Get cost basis (what you paid)
cost_inventory = inventory.reduce(convert.get_cost)

# Get units without costs (aggregate lots)
units_inventory = inventory.reduce(convert.get_units)

# Get market value (current worth)
market_inventory = inventory.reduce(
    convert.get_value, price_map, date
)
```

Sources: [beancount/core/inventory.py:336-350](), [beancount/core/convert.py]()

---

## Computing Unrealized Gains

Unrealized gains represent the difference between the current market value of a holding and its original cost basis.

**Calculation:**
```
Unrealized Gain = Market Value - Cost Basis
```

**Diagram: Unrealized Gains Computation**

```mermaid
graph TB
    Position["Position<br/>10 HOOL {100 USD}<br/>bought at $100/share"]
    
    CostBasis["Cost Basis Calculation<br/>convert.get_cost(position)<br/>= 1,000 USD"]
    
    MarketValue["Market Value Calculation<br/>convert.get_value(position, price_map, date)<br/>Latest price: 125 USD/HOOL<br/>= 1,250 USD"]
    
    Calculate["Unrealized Gain<br/>1,250 USD - 1,000 USD<br/>= 250 USD"]
    
    Position --> CostBasis
    Position --> MarketValue
    CostBasis --> Calculate
    MarketValue --> Calculate
```

**Implementation approach:**

While there's no single function that directly computes unrealized gains, the pattern is:

```python
# For an inventory of positions
for position in inventory:
    # Get the cost basis
    cost_amount = convert.get_cost(position)
    
    # Get the market value
    market_amount = convert.get_value(
        position, price_map, date
    )
    
    # Compute gain
    gain = market_amount.number - cost_amount.number
```

The TODO file mentions at [TODO:227-229]() that unrealized gains are typically computed via a plugin, and suggests providing a `market()` function for valuing holdings.

Sources: [beancount/core/convert.py](), [TODO:227-229](), [beancount/core/inventory.py:336-350]()

---

## Integration with Booking

Prices interact with the booking system in several ways:

### Price vs Cost in Postings

The `Posting` class in [beancount/core/data.py:206-237]() has both `cost` and `price` attributes:

| Attribute | Purpose | When Used |
|-----------|---------|-----------|
| `cost` | Acquisition cost for held-at-cost positions | Buying/selling stocks, currencies |
| `price` | Conversion rate (without cost tracking) | Currency conversions without lots |

**Example transaction showing both:**

```
2024-01-15 * "Buy stock"
  Assets:Investments  10 HOOL {100 USD}  @ 125 USD
  Assets:Cash                            -1,250 USD
```

- `{100 USD}` is the **cost** - creates a lot tracked at $100/share
- `@ 125 USD` is the **price** - market price, creates Price entry
- The price creates an implicit Price directive: `2024-01-15 price HOOL 125.00 USD`

### Price Creation from Transactions

When the parser encounters a posting with a price annotation (`@ price`), it:

1. Parses the posting normally
2. Generates an implicit Price directive
3. Adds metadata marking it as implicit: `{'lineno': -1, 'filename': '<generated>'}`

This happens during the booking process in [beancount/parser/booking_full.py]().

### Price Usage During Booking

The full booking algorithm in [beancount/parser/booking_full.py:108-246]() uses prices indirectly:

1. **Interpolation** may use prices to infer missing amounts
2. **Cost resolution** may reference recent prices to disambiguate lot matching
3. **Balance checking** uses prices to verify multi-currency balances

Sources: [beancount/core/data.py:206-237](), [beancount/parser/booking_full.py:108-246]()

---

## Common Operations and Code Examples

### Building and Querying the Price Database

```python
from beancount import loader
from beancount.core import prices
import datetime

# Load entries
entries, errors, options = loader.load_file('ledger.beancount')

# Build price database
price_map = prices.build_price_map(entries)

# Get latest price
latest = prices.get_latest_price(price_map, ('HOOL', 'USD'))
if latest:
    date, rate = latest
    print(f"Latest HOOL price: {rate} USD on {date}")

# Get price at specific date
historical = prices.get_price(
    price_map, 
    ('HOOL', 'USD'), 
    datetime.date(2024, 1, 1)
)

# Get all prices for a pair
all_prices = prices.get_all_prices(price_map, ('HOOL', 'USD'))
for date, rate in all_prices:
    print(f"{date}: {rate} USD")
```

### Valuing an Inventory at Market Prices

```python
from beancount.core import convert
from beancount.core import inventory
from beancount.core import prices
import datetime

# Build inventory (from transactions or other source)
inv = inventory.Inventory()
# ... populate inventory ...

# Build price map
price_map = prices.build_price_map(entries)

# Convert to market value in USD
target_date = datetime.date.today()
market_value_inv = inv.reduce(
    convert.get_value,
    price_map,
    target_date
)

# Get total value (sum all positions)
total = sum(
    pos.units.number 
    for pos in market_value_inv 
    if pos.units.currency == 'USD'
)
```

### Projecting Prices Across Multiple Currencies

```python
from beancount.core import prices
import datetime

# Build price map
price_map = prices.build_price_map(entries)

# Project HOOL to multiple currencies
target_date = datetime.date(2024, 1, 15)
projections = prices.project(
    price_map,
    'HOOL',
    target_date,
    ['USD', 'CAD', 'EUR']
)

# projections is a list of (currency, rate) tuples
for currency, rate in projections:
    print(f"HOOL is worth {rate} {currency}")
```

### Extracting Recent Price Entries

```python
from beancount.core import prices

# Get most recent price entry for each currency pair
latest_entries = prices.get_last_price_entries(
    entries,
    datetime.date.today()
)

# Print them
for entry in latest_entries:
    print(f"{entry.date}: {entry.currency} = "
          f"{entry.amount.number} {entry.amount.currency}")
```

Sources: [beancount/core/prices.py:1-459](), [beancount/core/inventory.py:336-350](), [beancount/core/convert.py]()

---

## Error Handling and Edge Cases

### Zero Prices

Building a price map with zero prices is explicitly allowed but generates warnings ([beancount/core/prices.py:106-111]()). This was fixed in [CHANGES:907-909]() to prevent failures.

### Missing Prices

When a price is not found for a requested date or currency pair:
- `get_price()` returns `None`
- `get_latest_price()` returns `None`
- Conversion functions should handle `None` gracefully

### Inverse Price Reconciliation

When both forward (A/B) and inverse (B/A) pairs exist:
- The pair with fewer data points is converted to match the other
- This happens automatically in `build_price_map()` [beancount/core/prices.py:116-143]()
- Ensures consistency and avoids conflicting rates

### Multiple Prices on Same Date

If multiple Price directives exist for the same currency pair on the same date:
- Only the **latest** one is kept (by file order/line number)
- Earlier prices are silently discarded during map building

Sources: [beancount/core/prices.py:60-143](), [CHANGES:907-909]()

---

# Page: Realization and Account Trees

# Realization and Account Trees

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [beancount/core/account.py](beancount/core/account.py)
- [beancount/core/account_types.py](beancount/core/account_types.py)
- [beancount/core/amount.py](beancount/core/amount.py)
- [beancount/core/compare.py](beancount/core/compare.py)
- [beancount/core/convert_test.py](beancount/core/convert_test.py)
- [beancount/core/data.py](beancount/core/data.py)
- [beancount/core/display_context.py](beancount/core/display_context.py)
- [beancount/core/display_context_test.py](beancount/core/display_context_test.py)
- [beancount/core/getters.py](beancount/core/getters.py)
- [beancount/core/interpolate.py](beancount/core/interpolate.py)
- [beancount/core/interpolate_test.py](beancount/core/interpolate_test.py)
- [beancount/core/inventory.py](beancount/core/inventory.py)
- [beancount/core/inventory_test.py](beancount/core/inventory_test.py)
- [beancount/core/number.py](beancount/core/number.py)
- [beancount/core/number_test.py](beancount/core/number_test.py)
- [beancount/core/position.py](beancount/core/position.py)
- [beancount/core/prices.py](beancount/core/prices.py)
- [beancount/core/prices_test.py](beancount/core/prices_test.py)
- [beancount/core/realization.py](beancount/core/realization.py)
- [beancount/loader.py](beancount/loader.py)
- [beancount/loader_test.py](beancount/loader_test.py)
- [beancount/ops/balance.py](beancount/ops/balance.py)
- [beancount/ops/documents.py](beancount/ops/documents.py)
- [beancount/ops/pad.py](beancount/ops/pad.py)
- [beancount/parser/booking.py](beancount/parser/booking.py)
- [beancount/parser/booking_full.py](beancount/parser/booking_full.py)
- [beancount/parser/booking_full_test.py](beancount/parser/booking_full_test.py)
- [beancount/parser/booking_method.py](beancount/parser/booking_method.py)
- [beancount/parser/booking_test.py](beancount/parser/booking_test.py)
- [beancount/parser/options.py](beancount/parser/options.py)
- [beancount/parser/options_test.py](beancount/parser/options_test.py)
- [beancount/plugins/check_average_cost.py](beancount/plugins/check_average_cost.py)
- [experiments/docs_rst/old/docs.py](experiments/docs_rst/old/docs.py)
- [pyproject.toml](pyproject.toml)

</details>



## Purpose and Scope

Realization is the process of transforming a flat list of directives (parsed and processed entries) into a hierarchical tree of accounts with computed balances. This tree structure makes it easy to navigate accounts, compute aggregated balances, and generate reports.

**What realization does:**
- Converts flat directive lists into a tree of `RealAccount` nodes
- Aggregates postings by account
- Computes running balances for each account
- Provides a hierarchical view of the account structure

**What it does not do:**
- Parse files (see [Parsing and Loading](#3))
- Book transactions or match lots (see [Booking System](#3.2))
- Generate final reports (see [Web Interface and Reporting](#7))

This module is used after all entries have been parsed, booked, validated, and transformed. The realization tree is the primary data structure consumed by reporting tools.

**Sources:** [beancount/core/realization.py:1-17]()

## Core Data Structures

### RealAccount Class

The `RealAccount` class is the fundamental building block of the realization tree. It extends Python's `dict` type to create a tree-like structure where each node represents an account.

```mermaid
classDiagram
    class RealAccount {
        +str account
        +list txn_postings
        +Inventory balance
        +__init__(account_name)
        +__setitem__(key, value)
        +copy()
    }
    class dict {
        <<Python built-in>>
    }
    RealAccount --|> dict
    RealAccount "1" o-- "*" RealAccount : children
    RealAccount o-- Inventory : balance
    RealAccount o-- "0..*" TxnPosting : txn_postings
```

**Key Attributes:**
- `account` (str): Full name of the account (e.g., "Assets:Bank:Checking")
- `txn_postings` (list): Postings associated with this specific account only (not children)
- `balance` (Inventory): Final balance computed from all postings

**Dict Interface:**
- Keys are account name components (e.g., "Bank", "Checking")
- Values are child `RealAccount` instances
- Enforces consistency between keys and child account names

**Sources:** [beancount/core/realization.py:45-127]()

### TxnPosting Pairing

Realization stores `TxnPosting` objects rather than raw `Posting` objects. This pairs each posting with its parent transaction, providing full context.

```python
# From beancount/core/data.py
class TxnPosting(NamedTuple):
    txn: Transaction      # The parent transaction
    posting: Posting      # The posting instance
```

This pairing allows reports to access transaction-level data (date, payee, narration) while iterating over account postings.

**Sources:** [beancount/core/data.py:272-285](), [beancount/core/realization.py:42]()

## The Realization Process

The `realize()` function transforms a flat list of directives into a hierarchical tree.

```mermaid
graph TB
    Entries["List of Directives<br/>(Transactions, Balance, Open, etc.)"]
    Filter["Filter relevant directives"]
    CreateTree["Create RealAccount tree<br/>realize()"]
    ProcessEntry["Process each entry"]
    AddPosting["Add TxnPosting to<br/>account.txn_postings"]
    UpdateBalance["Update account.balance<br/>with posting"]
    Tree["RealAccount Tree<br/>(hierarchical structure)"]
    
    Entries --> Filter
    Filter --> CreateTree
    CreateTree --> ProcessEntry
    ProcessEntry --> AddPosting
    ProcessEntry --> UpdateBalance
    AddPosting --> Tree
    UpdateBalance --> Tree
    
    style CreateTree fill:#f9f9f9
    style Tree fill:#f9f9f9
```

### Algorithm Overview

**Sources:** [beancount/core/realization.py:211-306]()

**Step 1: Initialize root account**
```python
# Creates empty root RealAccount
real_root = RealAccount("")
```

**Step 2: Process each entry**
- Transaction entries: Add each posting to its account's `txn_postings` list
- Balance/Note/Document entries: Add to the account they reference
- Other entries: Generally ignored in realization

**Step 3: Compute balances**
If `compute_balance=True`, aggregate postings to compute the final balance for each account. The balance is stored in the `balance` attribute as an `Inventory` object.

**Step 4: Add missing accounts**
If `min_accounts` is provided (typically from Open directives), ensure all explicitly opened accounts exist in the tree, even if they have no postings.

### Example Transformation

```mermaid
graph LR
    subgraph "Flat Entry List"
        E1["2024-01-01 Open Assets:Bank"]
        E2["2024-01-02 Open Assets:Bank:Checking"]
        E3["2024-01-03 Transaction<br/>Assets:Bank:Checking: +100 USD<br/>Income:Salary: -100 USD"]
    end
    
    subgraph "RealAccount Tree"
        Root["RealAccount('')"]
        Assets["RealAccount('Assets')"]
        Bank["RealAccount('Assets:Bank')"]
        Checking["RealAccount('Assets:Bank:Checking')<br/>txn_postings: [+100 USD]<br/>balance: 100 USD"]
        Income["RealAccount('Income')"]
        Salary["RealAccount('Income:Salary')<br/>txn_postings: [-100 USD]<br/>balance: -100 USD"]
        
        Root --> Assets
        Root --> Income
        Assets --> Bank
        Bank --> Checking
        Income --> Salary
    end
    
    E1 --> Root
    E2 --> Root
    E3 --> Root
```

**Sources:** [beancount/core/realization.py:211-306]()

## Tree Navigation Functions

The realization module provides several helper functions for navigating and querying the account tree.

### Navigation Function Reference

| Function | Purpose | Returns |
|----------|---------|---------|
| `get(real_account, account_name, default)` | Fetch child account by full name | RealAccount or default |
| `get_or_create(real_account, account_name)` | Get or create child account | RealAccount |
| `contains(real_account, account_name)` | Check if child exists | bool |
| `iter_children(real_account, leaf_only)` | Iterate all descendants | Iterator[RealAccount] |

**Sources:** [beancount/core/realization.py:146-208]()

### get() - Retrieve Child Account

```python
# Fetch a child account by full name
checking = realization.get(real_root, "Assets:Bank:Checking")
```

This function splits the account name by colons and traverses the tree. Returns `default` (typically `None`) if the account doesn't exist.

**Sources:** [beancount/core/realization.py:146-168]()

### get_or_create() - Ensure Account Exists

```python
# Get or create account (creates missing intermediate accounts)
checking = realization.get_or_create(real_root, "Assets:Bank:Checking")
```

Similar to `get()` but creates missing nodes. Useful when building the tree or ensuring accounts exist before adding postings.

**Sources:** [beancount/core/realization.py:171-194]()

### iter_children() - Traverse Tree

```python
# Iterate all accounts depth-first
for real_account in realization.iter_children(real_root):
    print(real_account.account, real_account.balance)

# Iterate only leaf accounts (no children)
for real_account in realization.iter_children(real_root, leaf_only=True):
    print(real_account.account)
```

Provides depth-first traversal. The `leaf_only` parameter filters for accounts with no children.

**Sources:** [beancount/core/realization.py:129-143]()

## Balance Computation and Aggregation

### Per-Account Balances

Each `RealAccount` stores its balance as an `Inventory` object, which is a collection of positions (amount + optional cost).

```mermaid
graph TD
    RA["RealAccount<br/>'Assets:Bank:Checking'"]
    Inv["Inventory (balance)"]
    P1["Position: 1000.00 USD"]
    P2["Position: 50 EUR"]
    
    RA --> Inv
    Inv --> P1
    Inv --> P2
    
    style RA fill:#f9f9f9
    style Inv fill:#f9f9f9
```

**Sources:** [beancount/core/realization.py:45-68](), [beancount/core/inventory.py:1-35]()

### compute_postings_balance()

Computes the balance for a specific list of postings:

```python
def compute_postings_balance(postings, *, date_start=None, date_end=None):
    """Compute balance from a list of Posting/TxnPosting instances.
    
    Args:
        postings: List of Posting or TxnPosting instances
        date_start: Optional start date filter
        date_end: Optional end date filter (exclusive)
    
    Returns:
        Inventory: The computed balance
    """
```

This function:
1. Filters postings by date range (if provided)
2. Sums all posting units into an Inventory
3. Returns the final balance

**Sources:** [beancount/core/realization.py:494-544]()

### compute_balance()

Recursively computes balances for an entire tree:

```python
def compute_balance(real_account, *, leaf_only=False):
    """Recursively compute balances for real_account and children.
    
    Args:
        real_account: Root RealAccount to start from
        leaf_only: If True, only compute for leaf accounts
    
    Returns:
        Inventory: The computed balance for this account
    """
```

The balance includes:
- All postings in the account itself (`txn_postings`)
- All postings in child accounts (recursive)

**Sources:** [beancount/core/realization.py:547-575]()

### find_balances()

Creates a mapping from account names to their balances:

```python
def find_balances(real_root, date=None):
    """Build a dict of account -> Inventory balances.
    
    Args:
        real_root: Root RealAccount
        date: Optional cutoff date
    
    Returns:
        dict[str, Inventory]: Account name to balance mapping
    """
```

This is useful for quickly looking up an account's balance without traversing the tree.

**Sources:** [beancount/core/realization.py:578-609]()

## Filtering and Unrealized Gains

### filter_real_account()

Creates a filtered copy of the tree based on a predicate:

```python
def filter_real_account(real_account, predicate):
    """Filter tree, keeping only accounts matching predicate.
    
    Args:
        real_account: Root RealAccount to filter
        predicate: Function that takes RealAccount, returns bool
    
    Returns:
        RealAccount: Filtered tree (shallow copy)
    """
```

Common use cases:
- Show only accounts with non-zero balances
- Filter to specific account types (Assets, Liabilities, etc.)
- Select accounts matching a pattern

**Sources:** [beancount/core/realization.py:677-702]()

### compute_unrealized_gains()

Computes unrealized gains for positions held at cost:

```mermaid
graph LR
    Position["Position<br/>10 HOOL {100 USD}<br/>Cost basis: 1000 USD"]
    PriceMap["Price Map<br/>HOOL: 120 USD"]
    Compute["compute_unrealized_gains()"]
    Result["Market value: 1200 USD<br/>Book value: 1000 USD<br/>Gain: 200 USD"]
    
    Position --> Compute
    PriceMap --> Compute
    Compute --> Result
```

**Sources:** [beancount/core/realization.py:705-817]()

```python
def compute_unrealized_gains(real_root, price_map, date=None):
    """Compute unrealized gains for all holdings at cost.
    
    Args:
        real_root: Root RealAccount
        price_map: Mapping of (currency, cost_currency) -> list[Price]
        date: Date to compute gains at
    
    Returns:
        RealAccount: New tree with gains postings added
    """
```

Process:
1. Traverse all accounts
2. Find positions held at cost (stocks, commodities)
3. Look up current market price
4. Calculate difference between market value and book value
5. Generate synthetic transactions for unrealized gains

## Integration with Other Systems

### Usage in Balance and Pad Operations

The `balance` and `pad` plugins use realization to compute account balances:

```mermaid
graph TD
    Entries["List of Entries"]
    Realize["realize(entries)<br/>Build RealAccount tree"]
    BalCheck["Balance Plugin<br/>Check balance assertions"]
    PadOp["Pad Plugin<br/>Insert padding transactions"]
    GetBal["get() or find_balances()<br/>Fetch account balance"]
    Compare["Compare to expected balance"]
    
    Entries --> Realize
    Realize --> BalCheck
    Realize --> PadOp
    BalCheck --> GetBal
    PadOp --> GetBal
    GetBal --> Compare
    
    style Realize fill:#f9f9f9
    style GetBal fill:#f9f9f9
```

**Balance checking:** [beancount/ops/balance.py:1-147]()
- Builds realization tree up to balance directive date
- Fetches balance for the specified account
- Compares to expected amount (with tolerance)

**Padding:** [beancount/ops/pad.py:1-189]()
- Builds realization tree between Pad and next Balance directive
- Computes difference needed to reach target balance
- Inserts synthetic transaction to fill the gap

**Sources:** [beancount/ops/balance.py:60-147](), [beancount/ops/pad.py:29-189]()

### Usage in Reporting

Report generation tools use the realization tree extensively:

```python
# Typical reporting workflow
entries, errors, options_map = loader.load_file(filename)
real_root = realization.realize(entries)

# Iterate accounts for balance sheet
for real_account in realization.iter_children(real_root):
    if real_account.balance:
        print(f"{real_account.account}: {real_account.balance}")
```

Benefits of the tree structure:
- **Hierarchical aggregation**: Parent accounts automatically include child balances
- **Efficient filtering**: Navigate to specific account subtrees
- **Balance computation**: Pre-computed balances avoid repeated calculations
- **Transaction context**: TxnPosting provides access to full transaction details

**Sources:** [beancount/core/realization.py:1-17](), [beancount/loader.py:563-636]()

## Common Patterns and Examples

### Building a Realization Tree

```python
from beancount import loader
from beancount.core import realization

# Load and realize entries
entries, errors, options_map = loader.load_file("ledger.beancount")
real_root = realization.realize(entries)

# Access specific account
checking = realization.get(real_root, "Assets:Bank:Checking")
if checking:
    print(f"Balance: {checking.balance}")
    print(f"Posting count: {len(checking.txn_postings)}")
```

**Sources:** [beancount/core/realization.py:211-306]()

### Filtering to Date Range

```python
# Realize only entries up to a date
from datetime import date
import itertools

end_date = date(2024, 12, 31)
filtered_entries = [e for e in entries if e.date <= end_date]
real_root = realization.realize(filtered_entries)
```

**Sources:** [beancount/core/realization.py:211-306]()

### Iterating All Accounts

```python
# Print all accounts with their balances
for real_acc in realization.iter_children(real_root):
    if not real_acc.balance.is_empty():
        print(f"{real_acc.account:60} {real_acc.balance}")
```

**Sources:** [beancount/core/realization.py:129-143]()

### Aggregating by Account Type

```python
from beancount.core import account_types

# Sum all asset balances
assets_total = Inventory()
for real_acc in realization.iter_children(real_root):
    if real_acc.account.startswith("Assets:"):
        assets_total.add_inventory(real_acc.balance)

print(f"Total assets: {assets_total}")
```

**Sources:** [beancount/core/realization.py:129-143](), [beancount/core/inventory.py:484-501]()

### Computing Unrealized Gains

```python
from beancount.core import prices

# Build price map
price_map = prices.build_price_map(entries)

# Compute gains at specific date
gains_root = realization.compute_unrealized_gains(
    real_root, 
    price_map, 
    date=date(2024, 12, 31)
)

# The gains_root tree now includes synthetic gain postings
```

**Sources:** [beancount/core/realization.py:705-817](), [beancount/core/prices.py:1-8]()

## Implementation Notes

### Memory Efficiency

The RealAccount tree shares `Posting` and `Inventory` objects with the original entry list rather than copying them. This makes realization memory-efficient even for large ledgers.

**Sources:** [beancount/core/realization.py:45-68]()

### Immutability Considerations

While `RealAccount` objects are mutable (they're dict subclasses), the entries and postings they reference should be treated as immutable. Modifying postings after realization can lead to inconsistent state.

**Sources:** [beancount/core/realization.py:45-127]()

### Performance Characteristics

- **Tree construction**: O(n) where n is the number of postings
- **get()**: O(d) where d is the account depth (number of colon-separated components)
- **iter_children()**: O(m) where m is the number of accounts in the subtree
- **compute_balance()**: O(m) where m is the number of accounts in the subtree

**Sources:** [beancount/core/realization.py:146-575]()

## Key Functions Reference

| Function | File | Description |
|----------|------|-------------|
| `realize()` | realization.py:211-306 | Main entry point: converts entries to tree |
| `RealAccount.__init__()` | realization.py:57-67 | Creates a new account node |
| `get()` | realization.py:146-168 | Retrieves child account by name |
| `get_or_create()` | realization.py:171-194 | Gets or creates child account |
| `iter_children()` | realization.py:129-143 | Iterates all descendants |
| `compute_postings_balance()` | realization.py:494-544 | Computes balance from postings |
| `compute_balance()` | realization.py:547-575 | Recursively computes tree balances |
| `find_balances()` | realization.py:578-609 | Creates account->balance mapping |
| `filter_real_account()` | realization.py:677-702 | Filters tree by predicate |
| `compute_unrealized_gains()` | realization.py:705-817 | Computes gains on cost positions |

**Sources:** [beancount/core/realization.py:1-817]()

---

# Page: Web Interface and Reporting

# Web Interface and Reporting

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.dir-locals.el](.dir-locals.el)
- [CHANGES](CHANGES)
- [COPYING](COPYING)
- [Makefile](Makefile)
- [README.rst](README.rst)
- [TODO](TODO)
- [index.html](index.html)

</details>



## Purpose and Scope

This document describes Beancount's capabilities for visualizing financial data through web interfaces and generating reports. It covers both historical tools that were part of the Beancount core and current recommended approaches.

Note that as of Beancount 2.3.0 (July 2020), the built-in web interface (`bean-web`) and reporting tool (`bean-report`) have been deprecated in favor of Fava (for web interface) and `bean-query` (for reporting). This document covers both the historical tools and current recommended approaches.

For information about the query system that powers many reports, see [Query System](#5).

## System Overview

Beancount provides multiple ways to visualize and analyze financial data, from command-line reporting tools to interactive web interfaces. These components sit at the end of the data processing pipeline, after parsing, validation, and booking.

```mermaid
flowchart TD
    subgraph "Core Processing"
        input["Beancount Files"] --> parser["Parser"]
        parser --> entries["Entries"]
        entries --> plugins["Apply Plugins"]
        plugins --> validate["Validation"]
        validate --> final["Final Entries"]
    end
    
    subgraph "Visualization & Reporting"
        final --> query["Query System (bean-query)"]
        final --> fava["Fava Web Interface"]
        final --> export["Export Functions"]
        
        query --> customReports["Custom Reports"]
        query --> stdReports["Standard Reports"]
        
        export --> csv["CSV Export"]
        export --> sheets["Google Sheets"]
    end
```

Sources: The diagram is based on the high-level system architecture provided in the input.

## Historical Web Interface (bean-web)

Beancount originally included a built-in web interface (bean-web) that provided basic visualization capabilities for Beancount data. This tool served as a simple way to browse transactions, accounts, and generate reports from a web browser.

```mermaid
flowchart TD
    subgraph "bean-web Architecture"
        beanweb["bean-web Command"] --> server["Web Server"]
        server --> templates["HTML Templates"]
        server --> |"/income"|incomeHandler["Income Statement Handler"]
        server --> |"/balance"|balanceHandler["Balance Sheet Handler"]
        server --> |"/journal"|journalHandler["Journal Handler"]
        server --> |"/holdings"|holdingsHandler["Holdings Handler"]
        server --> |"/source"|sourceHandler["Source File Handler"]
        
        incomeHandler --> render["Render Results"]
        balanceHandler --> render
        journalHandler --> render
        holdingsHandler --> render
        sourceHandler --> render
        
        render --> html["HTML Response"]
    end
```

Sources: The structure is inferred from references to bean-web in the CHANGES file.

### Deprecation Notice

As noted in the CHANGES file, `bean-web` has been removed from Beancount v3:

```
2020-07-05
 - Removed bean-web and bean-bake (for v3). Use Fava instead.
 - Moved beancount.web.scrape to beancount.utils.scrape in preparation of 
   removing beancount.web.
```

Users are now recommended to use Fava, a more feature-rich web interface for Beancount files.

## Historical Reporting System (bean-report)

Prior to version 2.3.0, Beancount included a reporting tool called `bean-report` that could generate various standard reports from command-line.

### Report Types

The historical `bean-report` tool supported various report types:

| Report Type | Description |
|-------------|-------------|
| balance sheet | A snapshot of assets, liabilities, and equity |
| income statement | Summary of income and expenses over a period |
| cash flow | Analysis of cash inflows and outflows |
| holdings | Current investment positions |
| net worth | Total assets minus liabilities over time |
| journal | Transaction ledger view |

### Deprecation Notice

As noted in the CHANGES file, `bean-report` has also been removed:

```
2020-07-05
 - Removed bean-report and all associated codes. Use bean-query instead (or Fava).
```

## Current Approach: Bean-Query

The current recommended approach for generating reports from the command-line is to use `bean-query`, which provides a SQL-like interface to query Beancount data.

```mermaid
flowchart TD
    subgraph "bean-query System"
        beanquery["bean-query Command"] --> parser["SQL Parser"]
        parser --> executor["Query Executor"]
        executor --> |"Tables: entries, postings, etc."|tables["Data Tables"]
        executor --> |"Functions: sum(), account(), etc."|functions["SQL Functions"]
        tables --> results["Query Results"]
        functions --> results
        results --> formatter["Result Formatter"]
        formatter --> output["Formatted Output"]
    end
```

Sources: This is based on the information about the query system from the high-level architecture diagrams.

### Example Queries

Bean-query allows for flexible, customized reports using SQL-like syntax. For example:

1. Income Statement:
```
SELECT account, sum(position) 
WHERE account ~ 'Income:' OR account ~ 'Expenses:' 
GROUP BY account 
ORDER BY account;
```

2. Balance Sheet:
```
SELECT account, sum(position) 
WHERE account ~ 'Assets:' OR account ~ 'Liabilities:' 
GROUP BY account 
ORDER BY account;
```

3. Portfolio Holdings:
```
SELECT account, currency, sum(position) 
WHERE account ~ 'Assets:.*Invest' 
GROUP BY account, currency 
ORDER BY account, currency;
```

### Output Formats

Bean-query can output results in various formats:

- Text (default)
- CSV
- HTML
- XML

## Fava: The Recommended Web Interface

Fava is now the recommended web interface for Beancount. It's a separate project but tightly integrated with Beancount.

```mermaid
flowchart TD
    subgraph "Fava Architecture"
        favaCmd["fava Command"] --> favaServer["Fava Web Server"]
        favaServer --> beancount["Beancount Library"]
        favaServer --> flaskApp["Flask Application"]
        flaskApp --> |"/"|dashboardRoute["Dashboard"]
        flaskApp --> |"/income_statement/"|incomeRoute["Income Statement"]
        flaskApp --> |"/balance_sheet/"|balanceRoute["Balance Sheet"]
        flaskApp --> |"/holdings/"|holdingsRoute["Holdings"]
        flaskApp --> |"/editor/"|editorRoute["File Editor"]
        flaskApp --> |"/query/"|queryRoute["Query Interface"]
        
        dashboardRoute --> renderer["Renderer"]
        incomeRoute --> renderer
        balanceRoute --> renderer
        holdingsRoute --> renderer
        editorRoute --> renderer
        queryRoute --> renderer
        
        renderer --> htmlResp["HTML Response"]
    end
```

Sources: This is based on general knowledge of Fava as the recommended alternative to bean-web.

### Key Features of Fava

Fava offers numerous advantages over the historical bean-web:

| Feature | Description |
|---------|-------------|
| Interactive interface | Dynamic, browser-based UI with charts and visualizations |
| Account trees | Hierarchical view of accounts with expandable/collapsible sections |
| Editor | Built-in editor for Beancount files with syntax highlighting |
| Query interface | Web interface to the bean-query functionality |
| Charts | Visual representations of income, expenses, net worth over time |
| Multiple themes | User-selectable display themes |
| Better rendering | Improved display of complex transactions |
| File management | Handle multiple Beancount files |

### Using Fava

To use Fava, you need to install it separately from Beancount:

1. Install Fava: `pip install fava`
2. Run Fava: `fava your-beancount-file.bean`
3. Open a web browser and navigate to `http://localhost:5000`

## Data Export Capabilities

Beancount provides several ways to export data for use in other tools:

```mermaid
flowchart TD
    subgraph "Data Export System"
        entries["Beancount Entries"] --> exportFunc["Export Functions"]
        
        exportFunc --> csvExport["CSV Export"]
        exportFunc --> spreadsheet["Google Sheets Export"]
        exportFunc --> ledgerExport["Ledger Export"]
        exportFunc --> hledgerExport["hledger Export"]
        
        spreadsheet --> googleAPI["Google Sheets API"]
        googleAPI --> sheetDoc["Google Sheet Document"]
        
        csvExport --> csvFile["CSV File"]
        ledgerExport --> ledgerFile["Ledger File"]
        hledgerExport --> hledgerFile["hledger File"]
    end
```

Sources: Information about export capabilities from TODO file, lines 124-145.

### Export to Google Sheets

Beancount includes functionality to export holdings to Google Sheets, which is particularly useful for:

- Portfolio tracking with intra-day updates
- Creating custom visualizations
- Sharing financial data with others
- Integrating with other financial tools

The export script is located in `beancount.projects.export` as mentioned in the CHANGES file (line 661-664).

### Export to Other Formats

In addition to Google Sheets, Beancount can export data to:

- CSV files
- Excel (XLS) files
- Ledger format
- hledger format

## Generating Custom Reports

Beyond the standard reports, Beancount allows creating custom reports through:

1. The bean-query SQL-like interface
2. Writing Python scripts using the Beancount API
3. Using Fava's query interface

### Python API Example

Users can create custom reports by writing Python scripts that use the Beancount API:

```python
from beancount import loader
from beancount.query import query

# Load the Beancount file
entries, errors, options_map = loader.load_file('example.beancount')

# Execute a query
sql_query = """
SELECT account, sum(position) 
WHERE account ~ 'Expenses:' 
GROUP BY account 
ORDER BY sum_position DESC;
"""
rtypes, rrows = query.run_query(entries, options_map, sql_query)

# Process and display the results
for row in rrows:
    print(row)
```

## Summary

Beancount's reporting and visualization system has evolved from built-in tools (bean-web, bean-report) to a more modular approach using bean-query for reporting and Fava for web visualization. This change has enhanced flexibility and improved the user experience while maintaining the core strengths of Beancount's data model.

The current recommended approach is:
- Use bean-query for command-line reports and data extraction
- Use Fava for web-based visualization and interaction
- Use export functions for integration with external tools like Google Sheets

These tools provide powerful ways to analyze and visualize financial data stored in Beancount, making it easier to gain insights and make financial decisions.

---

# Page: Command-line Tools

# Command-line Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGES](CHANGES)
- [Makefile](Makefile)
- [TODO](TODO)
- [beancount/parser/printer.py](beancount/parser/printer.py)
- [beancount/parser/printer_test.py](beancount/parser/printer_test.py)
- [beancount/parser/version.py](beancount/parser/version.py)
- [beancount/parser/version_test.py](beancount/parser/version_test.py)
- [beancount/scripts/deps.py](beancount/scripts/deps.py)
- [beancount/scripts/example.py](beancount/scripts/example.py)
- [beancount/scripts/example_test.py](beancount/scripts/example_test.py)
- [beancount/utils/misc_utils.py](beancount/utils/misc_utils.py)
- [beancount/utils/misc_utils_test.py](beancount/utils/misc_utils_test.py)

</details>



This document describes the command-line tools available in Beancount for validating, querying, formatting, and debugging ledger files. These utilities provide essential functionality for working with Beancount files from the terminal.

For information about the web interface and reporting, see [Web Interface and Reporting](#6).

## Overview of Command-line Tools

Beancount includes several command-line tools that serve different purposes in the financial management workflow. These tools interact with Beancount's core components to provide functionality ranging from basic validation to advanced querying.

```mermaid
flowchart TD
    subgraph "Input"
        BeanFile[".beancount Files"]
    end

    subgraph "Command-line Tools"
        Check["bean-check\nValidation tool"]
        Format["bean-format\nCode formatter"]
        Query["bean-query\nQuery system"]
        Doctor["bean-doctor\nDebugging tools"]
        Example["bean-example\nExample generator"]
    end

    subgraph "Core System"
        Parser["Parser"]
        Loader["Loader"]
        Validator["Validator"]
        Booking["Booking System"]
    end

    subgraph "Output"
        Error["Error messages"]
        QueryResult["Query results"]
        FormattedFile["Formatted files"]
        DebugInfo["Debug information"]
    end

    BeanFile --> Check
    BeanFile --> Format
    BeanFile --> Query
    BeanFile --> Doctor
    
    Check --> Parser
    Parser --> Loader
    Loader --> Validator
    Validator --> Booking
    
    Check --> Error
    
    Query --> Parser
    Query --> QueryResult
    
    Format --> FormattedFile
    
    Doctor --> Parser
    Doctor --> DebugInfo

    Example --> BeanFile
```

Sources: [beancount/scripts/doctor.py:1-546](), [beancount/scripts/format.py:1-248](), [Makefile:1-193]()

### Command-line Tools Summary

| Tool | Description | Primary Function |
|------|-------------|------------------|
| `bean-check` | Validates Beancount files | Checks for errors and ensures the ledger balances |
| `bean-format` | Formats Beancount files | Aligns posting amounts for readability |
| `bean-query` | SQL-like query language | Extracts and analyzes financial data |
| `bean-doctor` | Diagnostic toolkit | Provides various debugging utilities |
| `bean-example` | Example generator | Creates sample Beancount files |
| `bean-deps` | Dependency checker | Verifies installed dependencies |

Sources: [beancount/scripts/doctor.py:1-546](), [beancount/scripts/format.py:1-248](), [beancount/scripts/deps.py:1-162]()

## Core Command-line Tools

### bean-check

The `bean-check` tool validates Beancount files, checking for syntax errors, account consistency, and ensuring the ledger is properly balanced. It processes a file through the full parsing and validation pipeline.

```mermaid
flowchart LR
    Input[".beancount file"] --> Check["bean-check"]
    Check --> Parser["Parser"]
    Parser --> Loader["Loader"]
    Loader --> Plugins["Process Plugins"]
    Plugins --> Booking["Booking"]
    Booking --> Validation["Validation"]
    Validation --> Results["Entries + Errors"]

    style Input fill:#f5f5f5,stroke:#333,stroke-width:1px
    style Results fill:#f5f5f5,stroke:#333,stroke-width:1px
```

**Key functionalities:**
- Validates syntax correctness
- Ensures account opening/closing consistency
- Verifies transaction balancing
- Runs all enabled plugins
- Reports errors with source context

**Options:**
- `--no-cache`: Disables caching for debugging
- `--cache-filename`: Overrides the cache location

**Example usage:**
```bash
bean-check main.beancount
```

Sources: [Makefile:114-116](), [CHANGES:272-276]()

### bean-format

The `bean-format` tool automatically formats Beancount ledger files to align amounts in postings, making the ledger more readable.

```mermaid
flowchart LR
    Input[".beancount file"] --> Format["bean-format"]
    Format --> ParseRegExp["Parse with RegExp"]
    ParseRegExp --> AlignAmounts["Align Amounts"]
    AlignAmounts --> NormalizeIndent["Normalize Indentation"]
    NormalizeIndent --> Output["Formatted file"]

    style Input fill:#f5f5f5,stroke:#333,stroke-width:1px
    style Output fill:#f5f5f5,stroke:#333,stroke-width:1px
```

**Key functionalities:**
- Aligns amounts in postings to the same column
- Normalizes indentation for account names
- Maintains exact same content (only changes whitespace)

**Options:**
- `--prefix-width`, `-w`: Force fixed prefix width
- `--num-width`, `-W`: Force fixed numbers width
- `--currency-column`, `-c`: Align currencies to specific column
- `--in-place`, `-i`: Edit files in place

**Example usage:**
```bash
bean-format ledger.beancount -o formatted.beancount
bean-format -i ledger.beancount  # Edit in place
```

Sources: [beancount/scripts/format.py:1-248](), [beancount/scripts/format_test.py:1-207]()

### bean-query

The `bean-query` tool provides SQL-like query capabilities for extracting and analyzing financial data from Beancount files.

```mermaid
flowchart LR
    Input[".beancount file"] --> Query["bean-query"]
    Query --> Load["Load Entries"]
    Load --> SQL["SQL Query Engine"]
    SQL --> TabularResults["Tabular Results"]
    TabularResults --> Display["Display Results"]

    style Input fill:#f5f5f5,stroke:#333,stroke-width:1px
    style Display fill:#f5f5f5,stroke:#333,stroke-width:1px
```

**Key functionalities:**
- Interactive SQL-like query interface
- Supports filtering, aggregation, and grouping
- Can query transactions, postings, balances, and more
- Provides functions for currency conversion and calculations

**Example usage:**
```bash
bean-query ledger.beancount "SELECT account, sum(position) WHERE year = 2023 GROUP BY account"
```

The `bean-query` tool replaced the older `bean-report` tool which was removed according to the CHANGES file.

Sources: [CHANGES:202-205](), [beancount/api.py:80-83]()

## Utility Command-line Tools

### bean-doctor

The `bean-doctor` tool provides diagnostic utilities for debugging Beancount files and installations.

```mermaid
flowchart TB
    subgraph "bean-doctor commands"
        Lexer["dump-lexer\nShow lexer output"]
        Parse["parse\nParse in debug mode"]
        Context["context\nTransactions context"]
        Linked["linked\nLinked transactions"]
        Region["region\nTransactions in region"]
        Options["list-options\nAvailable options"]
        MissingOpen["missing-open\nMissing Open directives"]
        DisplayContext["display-context\nPrecision info"]
        Roundtrip["roundtrip\nRoundtrip test"]
        Directories["directories\nValidate directory structure"]
    end

    Input[".beancount file"] --> bean-doctor
    bean-doctor --> Lexer & Parse & Context & Linked & Region & Options & MissingOpen & DisplayContext & Roundtrip & Directories

    style Input fill:#f5f5f5,stroke:#333,stroke-width:1px
```

**Key subcommands:**
- `dump-lexer` (or `lex`): Dumps the lexer output for a syntax file
- `parse`: Runs the parser in debug mode
- `context`: Shows transaction context at a specific location
- `linked`: Lists transactions linked to a specified one
- `region`: Shows transactions within a specified region
- `list-options`: Lists available Beancount options
- `print-options`: Shows options set in a ledger
- `missing-open`: Prints missing Open directives
- `display-context`: Shows number precision information
- `roundtrip`: Tests parsing and reprinting a file
- `directories`: Validates directory hierarchy against accounts

**Example usage:**
```bash
bean-doctor context ledger.beancount 42  # Show context for line 42
bean-doctor dump-lexer ledger.beancount  # Show lexer tokens
bean-doctor linked ledger.beancount "^link-id"  # Show linked transactions
```

Sources: [beancount/scripts/doctor.py:1-546](), [beancount/scripts/doctor_test.py:1-287]()

### bean-example

The `bean-example` tool generates example Beancount files for testing, education, or starter templates.

```mermaid
flowchart LR
    Example["bean-example"] --> Configure["Configure Parameters"]
    Configure --> Generate["Generate Entries"]
    Generate --> RandomAccounts["Random Accounts"]
    Generate --> RandomTransactions["Random Transactions"]
    RandomAccounts & RandomTransactions --> Output["Example .beancount file"]

    style Output fill:#f5f5f5,stroke:#333,stroke-width:1px
```

**Key functionalities:**
- Generates randomized but realistic financial data
- Creates accounts, transactions, and other directives
- Provides a complete working Beancount file

**Options:**
- `--seed`: Set random seed for reproducibility
- `-o`: Output filename

**Example usage:**
```bash
bean-example --seed=0 -o example.beancount
```

Sources: [Makefile:119-122]()

### bean-deps

The `bean-deps` tool checks and reports on the installation dependencies for Beancount.

```mermaid
flowchart LR
    Deps["bean-deps"] --> CheckPython["Check Python Version"]
    Deps --> CheckDecimal["Check Decimal Implementation"]
    Deps --> CheckModules["Check Required Modules"]
    CheckPython & CheckDecimal & CheckModules --> Report["Dependency Report"]

    style Report fill:#f5f5f5,stroke:#333,stroke-width:1px
```

**Key functionalities:**
- Checks Python version compatibility
- Verifies presence of required modules
- Reports version numbers and sufficiency

**Example usage:**
```bash
bean-deps
```

Sample output:
```
Dependencies:
   python3         : 3.9.5 
   cdecimal        : 3.9.5 (built-in) 
   dateutil        : 2.8.2 
```

Sources: [beancount/scripts/deps.py:1-162]()

## Data Management Tools

### Data Import and Export

Beancount provides tools for importing external financial data and exporting processed data for use in other systems.

```mermaid
flowchart TD
    subgraph "Import System"
        ImportConfig["Importer Configuration"] --> BeanImport["bean-import"]
        CSV["CSV Files"] --> BeanImport
        PDF["PDF Statements"] --> BeanImport
        OFX["OFX Downloads"] --> BeanImport
        BeanImport --> IdentifyFiles["Identify Files"]
        IdentifyFiles --> ExtractData["Extract Transactions"]
        ExtractData --> ConvertToBean["Convert to Beancount"]
        ConvertToBean --> ProcessedEntries["Beancount Entries"]
    end

    subgraph "Export System"
        BeanFile[".beancount Files"] --> ExportScript["bean-export"]
        ExportScript --> Commodities["Commodities Table"]
        ExportScript --> Accounts["Accounts Table"]
        ExportScript --> Prices["Prices Table"]
        ExportScript --> Holdings["Holdings Table"]
        Commodities & Accounts & Prices & Holdings --> JoinedTable["Joined Portfolio Data"]
        JoinedTable --> CSVOutput["CSV Output"]
        CSVOutput --> Spreadsheet["Spreadsheet/Other Systems"]
    end

    style BeanFile fill:#f5f5f5,stroke:#333,stroke-width:1px
    style CSV fill:#f5f5f5,stroke:#333,stroke-width:1px
    style PDF fill:#f5f5f5,stroke:#333,stroke-width:1px
    style OFX fill:#f5f5f5,stroke:#333,stroke-width:1px
    style Spreadsheet fill:#f5f5f5,stroke:#333,stroke-width:1px
```

#### bean-import

The `bean-import` tool facilitates importing financial data from external sources into Beancount format.

**Key functionalities:**
- Identifies and categorizes financial documents
- Extracts transaction data from various formats
- Converts external data to Beancount entries
- Checks for duplicates against existing entries
- Supports custom importers for different financial institutions

**Example usage:**
```bash
bean-import ledger.beancount ~/Downloads
```

Sources: [Makefile:125-128](), [CHANGES:218-218]()

#### export.py

The `export.py` script (potentially used as `bean-export`) generates CSV tables of portfolio data which can be uploaded to spreadsheets or other systems.

**Key functionalities:**
- Produces tables of assets and liabilities
- Generates per-account attribute tables
- Creates per-commodity attribute tables
- Joins tables for comprehensive portfolio view
- Outputs to CSV files for further processing

**Options:**
- `--currency`, `-C`: Output currency
- `--ignore-options`: Ignore options symbols before export
- `--output`, `-o`: CSV output file
- Various other options for specialized output files

**Example usage:**
```bash
python3 -m beancount.projects.export ledger.beancount -o portfolio.csv
```

Sources: [beancount/projects/export.py:1-420]()

## Integration and Workflow

The command-line tools in Beancount are designed to work together in a cohesive workflow. Here's a typical sequence of operations:

```mermaid
flowchart LR
    subgraph "Data Entry & Validation"
        Edit["Edit ledger.beancount"] --> Format["bean-format\nFormat file"]
        Format --> Check["bean-check\nValidate file"]
        Check --> Error{Errors?}
        Error -->|Yes| Edit
        Error -->|No| Validated["Validated ledger"]
    end

    subgraph "Analysis & Reporting"
        Validated --> Query["bean-query\nRun queries"]
        Validated --> Export["bean-export\nExport data"]
        Query --> Results["Analysis results"]
        Export --> Spreadsheet["Spreadsheet\nVisualization"]
    end

    subgraph "Troubleshooting"
        Error -->|Yes| Doctor["bean-doctor\nDiagnostics"]
        Doctor --> Edit
    end

    style Edit fill:#f5f5f5,stroke:#333,stroke-width:1px
    style Results fill:#f5f5f5,stroke:#333,stroke-width:1px
    style Spreadsheet fill:#f5f5f5,stroke:#333,stroke-width:1px
```

Sources: [Makefile:113-128]()

### Command-Line Tools Architecture

This diagram illustrates how the command-line tools interact with Beancount's internal architecture:

```mermaid
flowchart TD
    subgraph "Command-line Interfaces"
        Check["bean-check"]
        Format["bean-format"]
        Query["bean-query"]
        Doctor["bean-doctor"]
        Import["bean-import"]
        Export["bean-export"]
    end

    subgraph "Core Components"
        Parser["parser.py\nParsing system"]
        Loader["loader.py\nLoading system"]
        Validator["validation.py"]
        Plugins["plugins/*.py"]
        Booking["booking.py"]
        Printer["printer.py\nOutput formatting"]
    end

    subgraph "Data Structures"
        Entries["data.py\nEntries"]
        Inventory["inventory.py"]
        Position["position.py"]
        Amount["amount.py"]
    end

    BeanFile[".beancount Files"] --> Check & Format & Query & Doctor & Import

    Check --> Loader
    Format --> Parser
    Query --> Loader
    Doctor --> Parser & Loader & Printer
    Import --> Loader
    Export --> Loader

    Loader --> Parser
    Parser --> Entries
    Loader --> Plugins
    Loader --> Booking
    Loader --> Validator

    Entries --> Position
    Position --> Amount
    Position --> Inventory

    Query --> Printer
    Export --> Printer

    style BeanFile fill:#f5f5f5,stroke:#333,stroke-width:1px
```

Sources: [beancount/parser/printer.py:1-590](), [beancount/api.py:1-172]()

## Printer System

Many of the command-line tools rely on Beancount's printer system to format and display entries. The `EntryPrinter` class in `printer.py` serves as a multi-method interface for printing all directive types.

```mermaid
flowchart TD
    subgraph "EntryPrinter System"
        EP["EntryPrinter"]
        EP --> Transaction["Transaction()"]
        EP --> Balance["Balance()"]
        EP --> Open["Open()"]
        EP --> Close["Close()"]
        EP --> Note["Note()"]
        EP --> Document["Document()"]
        EP --> Pad["Pad()"]
        EP --> Price["Price()"]
        EP --> Event["Event()"]
        EP --> Query["Query()"]
        EP --> Custom["Custom()"]
    end

    subgraph "Helper Functions"
        format_entry["format_entry()"]
        print_entry["print_entry()"]
        print_entries["print_entries()"]
        format_error["format_error()"]
        print_errors["print_errors()"]
        render_source["render_source()"]
    end

    Entry["Beancount Entry"] --> format_entry
    format_entry --> EP
    EP --> FormattedString["Formatted String"]
    
    Entry --> print_entry
    print_entry --> format_entry
    print_entry --> Output["Output File"]
    
    Entries["List of Entries"] --> print_entries
    print_entries --> format_entry
    print_entries --> Output
    
    Error["Error Object"] --> format_error
    format_error --> ErrorString["Formatted Error"]
    
    Error --> print_error["print_error()"]
    print_error --> format_error
    print_error --> Output
    
    Errors["List of Errors"] --> print_errors
    print_errors --> format_error
    print_errors --> Output

    style Entry fill:#f5f5f5,stroke:#333,stroke-width:1px
    style Entries fill:#f5f5f5,stroke:#333,stroke-width:1px
    style Error fill:#f5f5f5,stroke:#333,stroke-width:1px
    style Errors fill:#f5f5f5,stroke:#333,stroke-width:1px
    style Output fill:#f5f5f5,stroke:#333,stroke-width:1px
    style FormattedString fill:#f5f5f5,stroke:#333,stroke-width:1px
    style ErrorString fill:#f5f5f5,stroke:#333,stroke-width:1px
```

Sources: [beancount/parser/printer.py:93-590](), [beancount/parser/printer_test.py:1-83]()

## Command-line Options and Environment Variables

Several environment variables affect the behavior of Beancount command-line tools:

| Environment Variable | Affects | Description |
|----------------------|---------|-------------|
| `BEANCOUNT_DISABLE_LOAD_CACHE` | All tools | Disables caching for debugging |
| `BEANCOUNT_LOAD_CACHE_FILENAME` | All tools | Overrides the cache location |

Additionally, most command-line tools provide a `--help` option to display available options and a `--version` option to show the Beancount version.

Sources: [CHANGES:272-276](), [beancount/scripts/doctor.py:90-91]()

## Conclusion

Beancount's command-line tools provide a comprehensive suite of utilities for working with double-entry bookkeeping data. From validation and formatting to querying and diagnostics, these tools form an integrated ecosystem that supports a complete financial management workflow.

The tools follow Unix philosophy principles by focusing on specific tasks and working together through standard interfaces, making them suitable for integration into various scripting and automation scenarios.

---

# Page: Formatting and Printing

# Formatting and Printing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGES](CHANGES)
- [Makefile](Makefile)
- [TODO](TODO)
- [beancount/parser/printer.py](beancount/parser/printer.py)
- [beancount/parser/printer_test.py](beancount/parser/printer_test.py)
- [beancount/parser/version.py](beancount/parser/version.py)
- [beancount/parser/version_test.py](beancount/parser/version_test.py)
- [beancount/scripts/deps.py](beancount/scripts/deps.py)
- [beancount/scripts/example.py](beancount/scripts/example.py)
- [beancount/scripts/example_test.py](beancount/scripts/example_test.py)
- [beancount/utils/misc_utils.py](beancount/utils/misc_utils.py)
- [beancount/utils/misc_utils_test.py](beancount/utils/misc_utils_test.py)

</details>



The Beancount formatting and printing system is responsible for converting internal data structures (like transactions, accounts, balances) back into human-readable text format. This is essential for displaying entries to users, saving modified entries back to files, and creating nicely formatted reports.

This page covers the core printing components that render Beancount objects to text, as well as the formatting utilities that align text for better readability. For information about the command-line interface or reporting tools that use these components, see [Command-line Tools](#7).

## System Overview

Beancount's formatting and printing functionality serves as the output layer of the system, complementing the parser which forms the input layer. While the parser converts text into structured objects, the printing system does the reverse - transforming those objects back into properly formatted text.

```mermaid
flowchart TD
    subgraph "Data Flow in Beancount"
        direction LR
        TextInput["Beancount Text Files"] --> Parser["Parser/Lexer"]
        Parser --> Entries["Entries\n(Internal Objects)"]
        Entries --> Processing["Processing\n(Plugins, Booking)"]
        Processing --> FinalEntries["Final Entries\n(Internal Objects)"]
        FinalEntries --> Printer["Printer\n(EntryPrinter)"]
        Printer --> TextOutput["Formatted Text Output"]
        FinalEntries --> Formatter["Text Formatter\n(bean-format)"]
        TextInput --> Formatter
        Formatter --> AlignedText["Aligned Text Output"]
    end
```

Sources: [beancount/parser/printer.py:1-590](), [beancount/scripts/format.py:1-249]()

## Core Printing Components

The printing system revolves around the `EntryPrinter` class, which provides a multi-method interface for rendering different types of directives. This class uses the visitor pattern to dispatch to the appropriate printing method based on the directive type.

```mermaid
classDiagram
    class EntryPrinter {
        +dcontext: DisplayContext
        +dformat: Formatter
        +render_weight: bool
        +min_width_account: int
        +prefix: str
        +__call__(obj): str
        +write_metadata(meta, oss, prefix)
        +Transaction(entry, oss)
        +Posting(entry, oss)
        +Balance(entry, oss)
        +Note(entry, oss)
        +Document(entry, oss)
        +Pad(entry, oss)
        +Open(entry, oss)
        +Close(entry, oss)
        +Commodity(entry, oss)
        +Price(entry, oss)
        +Event(entry, oss)
        +Query(entry, oss)
        +Custom(entry, oss)
    }
    
    class DisplayContext {
        +build(precision): Formatter
    }
    
    EntryPrinter --> DisplayContext : uses
```

Sources: [beancount/parser/printer.py:93-424]()

### EntryPrinter

The `EntryPrinter` class contains methods for each directive type in Beancount (Transaction, Balance, Note, etc.). When an entry is passed to the printer, it determines the appropriate method to call based on the entry's type and renders it to a string representation.

Key features of `EntryPrinter`:

- Maintains a display context (`dcontext`) that controls number formatting precision
- Supports rendering transaction weights (helpful for debugging)
- Handles metadata formatting
- Aligns account names and amounts for readability

Example usage of the `EntryPrinter`:

```
printer = EntryPrinter(dcontext=my_display_context)
formatted_text = printer(my_transaction)
```

Sources: [beancount/parser/printer.py:93-424]()

### Alignment Functions

A key feature of the printing system is its ability to align amounts and currencies, making the output more readable. The `align_position_strings` function handles this alignment by calculating the appropriate widths and padding strings accordingly.

```mermaid
flowchart TD
    subgraph "Alignment Process"
        direction TB
        Strings["Unaligned\nPosition Strings"] --> FindCurrency["Find First Currency\nCharacter in Each String"]
        FindCurrency --> Calculate["Calculate Maximum\nWidth Before and After\nAlignment Point"]
        Calculate --> Format["Format Strings\nwith Computed Padding"]
        Format --> Aligned["Aligned Position\nStrings"]
    end
```

Sources: [beancount/parser/printer.py:29-92]()

## Utility Functions

The printing module provides several utility functions for common operations:

1. `format_entry(entry, dcontext, render_weights, prefix)` - Formats a single entry into a string
2. `print_entry(entry, dcontext, render_weights, file)` - Prints a single entry to a file
3. `print_entries(entries, dcontext, render_weights, file, prefix)` - Prints multiple entries to a file
4. `render_source(meta)` - Renders source file and line information

These functions make it easy to output entries in various contexts without directly using the `EntryPrinter` class.

Sources: [beancount/parser/printer.py:426-590]()

## The bean-format Tool

Beancount includes a command-line tool called `bean-format` that automatically formats Beancount files by aligning amounts. This is implemented in the `format.py` module.

```mermaid
flowchart TD
    subgraph "bean-format Process"
        direction TB
        Input["Input File"] --> Parse["Parse Lines with\nRegular Expressions"]
        Parse --> Extract["Extract Prefix, Number,\nand Rest from Each Line"]
        Extract --> ComputeWidth["Compute Maximum Widths\nfor Prefix and Number"]
        ComputeWidth --> Format["Format Each Line\nwith Computed Widths"]
        Format --> Output["Formatted Output"]
    end
```

Sources: [beancount/scripts/format.py:18-112]()

### Formatting Algorithm

The formatting algorithm in `align_beancount` works as follows:

1. For each line in the input text:
   - Identify lines that contain an account name followed by a number and currency
   - Extract the prefix (everything before the number), the number itself, and the rest (currency and any comments)
   
2. Normalize whitespace before account names to ensure consistent indentation

3. Calculate the maximum width needed for the prefix and number columns

4. Reformat each line with the calculated widths to ensure alignment

Options for customization include:
- Setting a fixed prefix width
- Setting a fixed number width
- Aligning currencies to a specific column

Sources: [beancount/scripts/format.py:18-112](), [beancount/scripts/format.py:133-159]()

## Display Context and Precision

A crucial aspect of the printing system is handling number precision. Beancount uses the `DisplayContext` class from the `display_context` module to determine how many decimal places to show for each currency.

```mermaid
classDiagram
    class DisplayContext {
        +build(precision): Formatter
    }
    
    class Formatter {
        +format(number, currency): str
    }
    
    class Precision {
        <<enumeration>>
        MOST_COMMON
        MAXIMUM
    }
    
    DisplayContext --> Formatter : creates
    Formatter --> Precision : uses
```

The `EntryPrinter` uses two formatters:
- `dformat` - Uses the most common precision for general formatting
- `dformat_max` - Uses maximum precision for prices and costs where higher precision is beneficial

Sources: [beancount/parser/printer.py:115-117]()

## Handling Special Cases

### Metadata Printing

The printing system includes special handling for metadata attached to entries and postings. The `write_metadata` method in `EntryPrinter` formats metadata key-value pairs, handling different types (strings, decimal numbers, dates, amounts, booleans) appropriately.

### Error Formatting

The printing system also provides functions for formatting errors:
- `format_error(error)` - Formats an error object into a readable string
- `print_error(error, file)` - Prints a single error to a file
- `print_errors(errors, file, prefix)` - Prints multiple errors to a file

Sources: [beancount/parser/printer.py:143-180](), [beancount/parser/printer.py:544-590]()

### Encrypted Files

Beancount supports working with encrypted files through the `encryption.py` module. This allows users to keep sensitive financial data encrypted while still being able to work with it through Beancount.

Key functions include:
- `is_encrypted_file(filename)` - Checks if a file is encrypted
- `read_encrypted_file(filename)` - Decrypts and reads an encrypted file

Sources: [beancount/utils/encryption.py:1-77]()

## Usage Examples

### Formatting a Transaction

When a transaction needs to be displayed, the system uses `EntryPrinter` to format it with proper alignment:

1. The transaction header (date, flag, payee, narration, tags, links) is rendered
2. Metadata for the transaction is rendered if present
3. Each posting is rendered with its account name, amount, and optional price or cost
4. The account names are aligned to a consistent width
5. The amounts are aligned to their currency characters

### Command-line Formatting

The `bean-format` command can be used to format an entire Beancount file:

```
bean-format input.beancount -o formatted.beancount
```

This will read `input.beancount`, align all amounts, and write the formatted output to `formatted.beancount`.

Options include:
- `--prefix-width` or `-w`: Force a fixed prefix width
- `--num-width` or `-W`: Force a fixed number width
- `--currency-column` or `-c`: Align currencies to a specific column
- `--in-place` or `-i`: Edit files in place

Sources: [beancount/scripts/format.py:162-245]()

## Integration with Other Components

The formatting and printing system is used throughout Beancount:

1. When validating entries, errors are formatted using the printing system
2. The web interface uses the printing system to display entries
3. Reports use the printing system to render entries in various formats
4. Command-line tools use the printing system to display results

This makes the printing system a critical part of Beancount's usability, ensuring consistent and readable output across all interfaces.

---

# Page: Validation and Diagnostic Tools

# Diagnostic Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGES](CHANGES)
- [Makefile](Makefile)
- [TODO](TODO)
- [beancount/core/account_test.py](beancount/core/account_test.py)
- [beancount/ops/documents_test.py](beancount/ops/documents_test.py)
- [beancount/ops/pad_test.py](beancount/ops/pad_test.py)
- [beancount/ops/validation_test.py](beancount/ops/validation_test.py)
- [beancount/parser/parser_test.py](beancount/parser/parser_test.py)
- [beancount/scripts/format.py](beancount/scripts/format.py)
- [beancount/scripts/format_test.py](beancount/scripts/format_test.py)
- [beancount/tools/treeify_test.py](beancount/tools/treeify_test.py)
- [beancount/utils/encryption.py](beancount/utils/encryption.py)
- [beancount/utils/encryption_test.py](beancount/utils/encryption_test.py)
- [beancount/utils/file_utils.py](beancount/utils/file_utils.py)
- [beancount/utils/file_utils_test.py](beancount/utils/file_utils_test.py)
- [beancount/utils/test_utils.py](beancount/utils/test_utils.py)
- [beancount/utils/test_utils_test.py](beancount/utils/test_utils_test.py)

</details>



This page documents the diagnostic and debugging tools available in Beancount. These tools help troubleshoot issues with Beancount files, examine the internal state of the system, and verify installations. The primary diagnostic utility is `bean-doctor`, which provides a collection of specialized commands for different debugging scenarios. For information about formatting and printing tools, see [Formatting and Printing](#7.1).

## Overview of Diagnostic Commands

Beancount provides several diagnostic commands to help users identify and resolve issues:

1. `bean-doctor` - A versatile diagnostic tool with multiple subcommands
2. `bean-deps` - A tool to verify Beancount's dependencies

```mermaid
flowchart TD
    subgraph "Diagnostic Commands"
        direction LR
        BeanDoctor["bean-doctor"]
        BeanDeps["bean-deps"]
    end
    
    subgraph "Examination Commands"
        LexerAnalysis["Lexer Analysis\ndump-lexer/lex"]
        ParserAnalysis["Parser Analysis\nparse"]
        ConsistencyCheck["Consistency Check\nroundtrip"]
        DirectoryValidation["Directory Validation\ndirectories"]
        TransactionContext["Transaction Context\ncontext"]
        LinkedTransactions["Linked Transactions\nlinked"]
        RegionAnalysis["Region Analysis\nregion"]
        MissingOpen["Missing Open\nmissing-open"]
        OptionsListing["Options Listing\nlist-options\nprint-options"]
        DisplayContext["Display Context\ndisplay-context"]
    end
    
    BeanDoctor --> LexerAnalysis
    BeanDoctor --> ParserAnalysis
    BeanDoctor --> ConsistencyCheck
    BeanDoctor --> DirectoryValidation
    BeanDoctor --> TransactionContext
    BeanDoctor --> LinkedTransactions
    BeanDoctor --> RegionAnalysis
    BeanDoctor --> MissingOpen
    BeanDoctor --> OptionsListing
    BeanDoctor --> DisplayContext
    
    BeanDeps --> DependencyCheck["Dependency Verification"]
```

Sources: [beancount/scripts/doctor.py:1-546](), [beancount/scripts/deps.py:1-162]()

## The bean-doctor Command

The `bean-doctor` command is the primary diagnostic tool in Beancount, providing several subcommands to examine different aspects of your ledger files.

### Lexer and Parser Analysis

These commands help diagnose syntax and parsing issues:

#### dump-lexer (or lex)

Dumps the lexer's output for a Beancount file, showing how the input text is tokenized.

```
bean-doctor dump-lexer filename.beancount
```

Example output:
```
DATE              2 b'2013-01-01'
OPEN              2 b'open'
ACCOUNT           2 b'Expenses:Restaurant'
EOL               3 b'\n'
...
```

Sources: [beancount/scripts/doctor.py:96-106]()

#### parse

Parses a ledger in debug mode, providing detailed information about the parsing process.

```
bean-doctor parse filename.beancount
```

This is helpful for identifying complex parsing issues by running the parser with debug mode active.

Sources: [beancount/scripts/doctor.py:109-118]()

#### roundtrip

Performs a round-trip test by reading transactions from a file, printing them out, re-reading them, and comparing them. This helps verify parsing and printing consistency.

```
bean-doctor roundtrip filename.beancount
```

If there are inconsistencies, this command will output detailed information about the mismatches.

Sources: [beancount/scripts/doctor.py:120-188]()

### Account and Directory Management

These commands help maintain the structural integrity of your ledger:

#### directories

Validates a directory hierarchy against the ledger's account names, ensuring they match.

```
bean-doctor directories filename.beancount /path/to/directory
```

This is useful for maintaining synchronized file organizational structures with account hierarchies.

Sources: [beancount/scripts/doctor.py:191-210](), [beancount/scripts/directories_test.py:1-77]()

#### missing-open

Identifies and generates Open directives that might be missing in your ledger file.

```
bean-doctor missing-open filename.beancount
```

Example output:
```
2014-03-03 open Expenses:Restaurant
2014-04-04 open Expenses:Alcohol
```

This is particularly helpful during demos or initial setup when you need to quickly generate Open directives.

Sources: [beancount/scripts/doctor.py:506-531]()

### Transaction Analysis

These commands help examine specific transactions and their relationships:

#### context

Provides the context for a specific transaction at a given line number.

```
bean-doctor context filename.beancount 42
```

or with a specific file if the transaction is in an included file:

```
bean-doctor context mainfile.beancount includedfile.beancount:42
```

This command helps you understand the full context of a transaction, including its balances.

Sources: [beancount/scripts/doctor.py:227-247]()

#### linked

Lists all transactions linked to a specified link, tag, or transaction at a location.

```
bean-doctor linked filename.beancount ^linkname  # For links
bean-doctor linked filename.beancount #tagname   # For tags
bean-doctor linked filename.beancount 42         # For line number
```

This command helps you find related transactions that share the same link or tag, or are linked to a specific transaction.

Sources: [beancount/scripts/doctor.py:252-275]()

#### region

Prints out transactions within a specified range of line numbers and computes their balances.

```
bean-doctor region filename.beancount 42:50
```

or with a conversion option:

```
bean-doctor region filename.beancount 42:50 --conversion=value
```

This command is useful for analyzing the impact of a specific set of transactions.

Sources: [beancount/scripts/doctor.py:376-447]()

### Configuration and Display

These commands help inspect configuration settings and display formats:

#### list-options

Lists all available options in Beancount.

```
bean-doctor list-options
```

Sources: [beancount/scripts/doctor.py:212-215]()

#### print-options

Lists the options parsed from a specific ledger file.

```
bean-doctor print-options filename.beancount
```

Example output:
```
account_current_conversions: Equity:Conversions:Current
account_current_earnings: Equity:Earnings:Current
...
```

Sources: [beancount/scripts/doctor.py:218-225]()

#### display-context

Prints the precision inferred from the parsed numbers in the input file, which can help diagnose formatting issues.

```
bean-doctor display-context filename.beancount
```

Sources: [beancount/scripts/doctor.py:534-541]()

## The bean-deps Command

The `bean-deps` command checks Beancount's dependencies and reports their version numbers. This is useful for diagnosing installation issues.

```
bean-deps
```

Example output:
```
Dependencies:
   python3         : 3.9.5 
   cdecimal        : 3.9.5 (built-in) 
   dateutil        : 2.8.1 
```

Sources: [beancount/scripts/deps.py:1-162]()

## Diagnostic Workflow

This diagram illustrates a typical workflow for diagnosing issues with Beancount:

```mermaid
flowchart TD
    Start["Start Debugging"] --> IssueType{"Identify Issue Type"}
    
    IssueType -->|"Syntax Error"| SyntaxCheck["Use dump-lexer and parse"]
    IssueType -->|"Inconsistent Data"| ConsistencyCheck["Use roundtrip"]
    IssueType -->|"Missing Accounts"| AccountCheck["Use missing-open"]
    IssueType -->|"Structure Issues"| DirCheck["Use directories"]
    IssueType -->|"Transaction Investigation"| TxnCheck["Use context, linked, or region"]
    IssueType -->|"Configuration Problem"| ConfigCheck["Use list-options and print-options"]
    IssueType -->|"Number Formatting"| DisplayCheck["Use display-context"]
    IssueType -->|"Installation Problem"| DepsCheck["Use bean-deps"]
    
    SyntaxCheck --> Resolution["Issue Resolution"]
    ConsistencyCheck --> Resolution
    AccountCheck --> Resolution
    DirCheck --> Resolution
    TxnCheck --> Resolution
    ConfigCheck --> Resolution
    DisplayCheck --> Resolution
    DepsCheck --> Resolution
```

Sources: [beancount/scripts/doctor.py:1-546](), [beancount/scripts/deps.py:1-162]()

## Integration with Beancount Architecture

The following diagram shows how the diagnostic tools integrate with Beancount's core architecture:

```mermaid
graph TD
    subgraph "Input Processing"
        Input["Beancount Files"] --> Lexer["lexer.lex_iter()"]
        Lexer --> Parser["parser.parse_file()"]
        Parser --> Loader["loader.load_file()"]
    end
    
    subgraph "Data Model"
        Loader --> Entries["Entries"]
        Loader --> Errors["Errors"]
        Loader --> Options["Options Map"]
    end
    
    subgraph "Diagnostic Tools"
        DumpLexer["bean-doctor dump-lexer"] --> Lexer
        Parse["bean-doctor parse"] --> Parser
        Roundtrip["bean-doctor roundtrip"] --> Loader
        Roundtrip -.-> Parser
        
        Context["bean-doctor context"] --> Entries
        Linked["bean-doctor linked"] --> Entries
        Region["bean-doctor region"] --> Entries
        
        MissingOpen["bean-doctor missing-open"] --> Entries
        Directories["bean-doctor directories"] --> Entries
        
        ListOptions["bean-doctor list-options"] --> Options
        PrintOptions["bean-doctor print-options"] --> Options
        DisplayContext["bean-doctor display-context"] --> Options
    end
```

Sources: [beancount/scripts/doctor.py:1-546](), [beancount/parser/context.py]()

## Common Use Cases

### Debugging Syntax Errors

When encountering syntax errors, follow these steps:

1. Use `bean-doctor dump-lexer` to see how the lexer is tokenizing your input
2. If needed, use `bean-doctor parse` for more detailed parser debugging
3. Check your account structure with `bean-doctor directories`
4. Identify missing Open directives with `bean-doctor missing-open`

### Investigating Transaction Issues

When investigating specific transactions or balances:

1. Use `bean-doctor context` to examine the context of a specific transaction
2. Find related transactions with `bean-doctor linked`
3. Analyze a region of transactions with `bean-doctor region`

### Checking Configuration

To verify configuration settings:

1. List available options with `bean-doctor list-options`
2. Check parsed options with `bean-doctor print-options`
3. Examine number formatting with `bean-doctor display-context`

### Verifying Installation

To check your Beancount installation:

1. Use `bean-deps` to verify that all dependencies are installed correctly

## Summary

Beancount's diagnostic tools provide a comprehensive suite of capabilities for troubleshooting issues, examining the internal state of your ledger, and verifying your installation. By understanding and using these tools effectively, you can quickly identify and resolve problems in your Beancount files.

The `bean-doctor` command offers specialized subcommands for different debugging scenarios, while `bean-deps` helps verify your installation. Together, these tools make it easier to maintain the integrity and consistency of your financial data.

Sources: [beancount/scripts/doctor.py:1-546](), [beancount/scripts/deps.py:1-162](), [beancount/scripts/doctor_test.py:1-287]()

---

# Page: Import Tools

# Import Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGES](CHANGES)
- [Makefile](Makefile)
- [TODO](TODO)
- [beancount/core/amount_test.py](beancount/core/amount_test.py)
- [beancount/ops/summarize_test.py](beancount/ops/summarize_test.py)
- [meson.build](meson.build)
- [meson.options](meson.options)
- [tools/generate_unicode_category_regexps.py](tools/generate_unicode_category_regexps.py)

</details>



This page documents the command-line tools used to import financial data from external sources (bank downloads, brokerage statements, etc.) into Beancount. The tools implement a three-stage pipeline that identifies relevant files, extracts transactions, and organizes downloaded documents.

For information about the import framework architecture and how to write custom importers, see [Data Import Framework](#4.1).

## Purpose and Scope

The import tools provide command-line interfaces to the `beancount.ingest` framework. They allow you to:

- Automatically identify which importer should process each downloaded file
- Extract Beancount transactions from financial documents
- File downloaded documents into an organized directory structure
- Detect duplicate entries to avoid double-importing

These tools operate on a configuration file that specifies a list of importer instances.

---

## Import Pipeline Architecture

The import process follows a three-stage pipeline. Each stage is implemented by a separate command-line tool.

```mermaid
graph LR
    subgraph "Input"
        Downloads["Downloads Directory<br/>(Bank CSVs, PDFs, OFX files)"]
    end
    
    subgraph "Stage 1: Identification"
        BeanIdentify["bean-identify"]
        ImporterConfig["Importer Configuration<br/>(importers.py)"]
    end
    
    subgraph "Stage 2: Extraction"
        BeanExtract["bean-extract"]
        DuplicateCheck["Duplicate Detection"]
        ExistingLedger["Existing Ledger<br/>(myfile.beancount)"]
    end
    
    subgraph "Stage 3: Filing"
        BeanFile["bean-file"]
        FileMemo["FileMemo Cache<br/>(PDF conversions)"]
    end
    
    subgraph "Output"
        NewEntries["New Transaction Entries"]
        OrganizedFiles["Organized File Structure<br/>(by account/date)"]
    end
    
    Downloads --> BeanIdentify
    ImporterConfig --> BeanIdentify
    ImporterConfig --> BeanExtract
    ImporterConfig --> BeanFile
    
    BeanIdentify --> BeanExtract
    BeanExtract --> DuplicateCheck
    ExistingLedger --> DuplicateCheck
    DuplicateCheck --> NewEntries
    
    Downloads --> BeanFile
    BeanFile --> FileMemo
    BeanFile --> OrganizedFiles
```

Sources: [TODO:745-870](), [CHANGES:247-262](), [CHANGES:689-736]()

---

## bean-identify

The `bean-identify` tool matches downloaded files to their appropriate importers by calling the `identify()` method on each importer in the configuration.

### Usage

```bash
bean-identify importers.py ~/Downloads
```

### Behavior

For each file in the specified directory:

1. Calls `identify(file)` on each importer in sequence
2. Reports which importer(s) matched the file
3. Warns if multiple importers match the same file (ambiguous)
4. Reports files that no importer recognized

The tool does not modify any files or generate any transactions—it only reports identification results.

### Typical Output

```
**** ~/Downloads/bank-statement-2024-01.csv
    chase_checking_csv

**** ~/Downloads/brokerage-2024-01.ofx
    schwab_ofx

**** ~/Downloads/receipt-2024-01-15.pdf
    (no importers matched)
```

### Implementation Details

The identification process:
- Reads file metadata (name, mime type, etc.)
- May perform lightweight parsing to check file format
- Should be fast (avoid expensive operations like PDF-to-text conversion)

Sources: [TODO:745-870](), [CHANGES:698-726]()

---

## bean-extract

The `bean-extract` tool extracts Beancount transaction entries from identified files, optionally checking for duplicates against an existing ledger.

### Usage

```bash
# Basic extraction
bean-extract importers.py ~/Downloads

# With duplicate checking
bean-extract -e myfile.beancount importers.py ~/Downloads

# Reverse chronological order
bean-extract --reverse importers.py ~/Downloads
```

### Command-Line Options

| Option | Description |
|--------|-------------|
| `-e, --existing LEDGER` | Check for duplicates against existing ledger file |
| `--reverse` | Output entries in reverse chronological order |
| `--no-cache` | Disable FileMemo cache for PDF conversions |

### Behavior

For each file in the downloads directory:

1. Identifies which importer matches the file
2. Calls `extract(file, existing_entries)` on the importer
3. Performs duplicate detection if `-e` option provided
4. Outputs new transaction entries in Beancount format

### Duplicate Detection

When the `-e` option is provided, the tool:
- Loads all entries from the existing ledger
- Compares each extracted entry against existing entries
- Uses importer-specific or default duplicate detection logic
- Filters out entries identified as duplicates

The duplicate detection algorithm can be customized via the `detect_duplicates_func` parameter in custom importer scripts.

### FileMemo Cache

Expensive operations (especially PDF-to-text conversion) are cached to disk to speed up repeated extractions. The cache location can be controlled via:
- `--no-cache` flag to disable caching
- `BEANCOUNT_EXTRACT_CACHE_DIR` environment variable

### Output Format

The tool outputs valid Beancount directives that can be:
- Reviewed manually before adding to the ledger
- Redirected to a file: `bean-extract ... > new-entries.beancount`
- Piped to other processing tools

Sources: [TODO:745-870](), [CHANGES:247-262](), [CHANGES:689-736](), [CHANGES:773-778]()

---

## bean-file

The `bean-file` tool organizes downloaded files into a structured directory hierarchy based on account names and dates.

### Usage

```bash
bean-file importers.py ~/Downloads -o ~/Documents/Accounting
```

### Command-Line Options

| Option | Description |
|--------|-------------|
| `-o, --output DIR` | Destination directory for organized files |
| `--dry-run` | Show what would be done without moving files |

### Behavior

For each file in the downloads directory:

1. Identifies which importer matches the file
2. Calls `file_account(file)` to determine target account
3. Calls `file_name(file)` or `file_date(file)` to determine filename
4. Computes destination path based on account hierarchy
5. Moves or copies file to destination

### Directory Structure

The tool typically creates a structure like:

```
~/Documents/Accounting/
├── Assets/
│   ├── US/
│   │   └── Checking/
│   │       ├── 2024-01-15.bank-statement.pdf
│   │       └── 2024-02-15.bank-statement.pdf
│   └── Brokerage/
│       └── Schwab/
│           └── 2024-01-31.statement.pdf
└── Liabilities/
    └── CreditCard/
        └── 2024-01-20.statement.pdf
```

### Duplicate Handling

The tool checks if a file with the same name already exists in the destination:
- If contents are identical (by checksum), skips the file
- If contents differ, reports a conflict

Sources: [TODO:745-870](), [CHANGES:698-726](), [CHANGES:844-847]()

---

## Direct Script Invocation

As of version 2.1.2, importer configuration files can be invoked directly as Python scripts, eliminating the need to call `bean-identify`, `bean-extract`, and `bean-file` separately.

### Configuration File Structure

```python
#!/usr/bin/env python3
"""My importers configuration."""

from beancount.ingest import scripts_utils

# Define your importers
importers = [
    chase_checking.Importer(...),
    schwab_brokerage.Importer(...),
    amex_credit.Importer(...),
]

# Optional: custom duplicate detection
def my_duplicate_detector(entries, existing_entries):
    # Custom logic here
    return filtered_entries

# Make script directly executable
if __name__ == '__main__':
    scripts_utils.ingest(importers, detect_duplicates_func=my_duplicate_detector)
```

### Usage

After making the file executable (`chmod +x importers.py`):

```bash
# Identification
./importers.py identify ~/Downloads

# Extraction
./importers.py extract -e myfile.beancount ~/Downloads

# Filing
./importers.py file -o ~/Documents/Accounting ~/Downloads
```

This approach is equivalent to:

```bash
bean-identify importers.py ~/Downloads
bean-extract -e myfile.beancount importers.py ~/Downloads
bean-file -o ~/Documents/Accounting importers.py ~/Downloads
```

### Advantages

- Single entry point for all import operations
- Easier to customize with hooks (e.g., custom duplicate detection)
- Can add custom subcommands or processing steps
- Simpler invocation in scripts and automation

### Custom Hooks

The `ingest()` function accepts a `hooks` parameter for custom processing:

```python
def my_hook(importers_list, files):
    # Custom processing
    return modified_importers_list

scripts_utils.ingest(importers, hooks=[my_hook])
```

Sources: [CHANGES:689-736](), [CHANGES:247-262]()

---

## Importer Configuration File

All import tools require a Python configuration file that defines the list of importer instances.

### Basic Structure

```python
#!/usr/bin/env python3
"""Configuration of importers."""

from beancount.ingest.importers import csv
from beancount.ingest.importers import ofx
# ... other importer modules

# Configuration
CONFIG = [
    csv.Importer(
        account='Assets:US:BankOfAmerica:Checking',
        file_encoding='utf-8',
        # ... other CSV config
    ),
    
    ofx.Importer(
        account='Assets:US:Schwab',
        # ... other OFX config
    ),
]
```

### Location

The configuration file path is passed as the first argument to all import tools:

```bash
bean-identify /path/to/importers.py ~/Downloads
```

### Module Discovery

The tools import the configuration file as a Python module and look for:
- A `CONFIG` list/tuple of importer instances
- Or any iterable named `CONFIG`

Sources: [TODO:745-870]()

---

## Common Workflows

### Daily Import Routine

```bash
# 1. Identify what's new
bean-identify importers.py ~/Downloads

# 2. Extract transactions (with duplicate checking)
bean-extract -e ledger.beancount importers.py ~/Downloads > new.beancount

# 3. Review new transactions
$EDITOR new.beancount

# 4. Append to main ledger
cat new.beancount >> ledger.beancount

# 5. Organize files
bean-file -o ~/Documents importers.py ~/Downloads

# 6. Clean up downloads
rm ~/Downloads/*.{csv,ofx,pdf}
```

### Testing New Importers

```bash
# Test identification only
bean-identify importers.py ~/Downloads

# Extract without duplicate checking to see raw output
bean-extract importers.py ~/Downloads/test-statement.csv

# Dry-run filing to verify paths
bean-file --dry-run -o ~/Documents importers.py ~/Downloads
```

### Automation

```bash
#!/bin/bash
# Automated nightly import script

cd ~/accounting

# Extract and append
bean-extract -e ledger.beancount importers.py ~/Downloads \
    >> auto-imported.beancount

# File documents
bean-file -o ~/Documents/Accounting importers.py ~/Downloads

# Run validation
bean-check ledger.beancount

# Send notification
if [ $? -eq 0 ]; then
    notify-send "Beancount" "Import successful"
else
    notify-send "Beancount" "Import failed - check errors"
fi
```

Sources: [Makefile:125-128](), [TODO:745-870]()

---

## CSV Importer Features

The built-in CSV importer (`beancount.ingest.importers.csv`) provides extensive configuration options:

### Column Mapping

```python
csv.Importer(
    account='Assets:US:Checking',
    
    # Map CSV columns to transaction fields
    Col.DATE: 'Date',
    Col.NARRATION: 'Description',
    Col.AMOUNT: 'Amount',
    Col.BALANCE: 'Balance',
    Col.PAYEE: 'Merchant',
    Col.REFERENCE: 'Transaction ID',
    Col.CATEGORY: 'Type',  # Ignored during extraction
    
    # Additional options
    file_encoding='latin1',  # For non-UTF8 files
    invert_sign=True,        # Flip debit/credit signs
    skip_lines=2,            # Skip header rows
    dateutil_kwds={'dayfirst': True},  # Date parsing
)
```

### Column Types

- `DATE`: Transaction date
- `NARRATION`: Transaction description
- `AMOUNT`: Single amount column (+ or -)
- `AMOUNT_DEBIT`: Separate debit column
- `AMOUNT_CREDIT`: Separate credit column
- `BALANCE`: Running balance (for verification)
- `PAYEE`: Merchant/payee name
- `REFERENCE`: Unique transaction ID (becomes link)
- `CATEGORY`: Bank's category (not extracted)

### Automatic Features

- Replaces newlines in narration with semicolons
- Generates links from reference numbers
- Removes duplicate payee/narration text
- Validates extracted account names

Sources: [CHANGES:334-347](), [CHANGES:349-363]()

---

## Performance Considerations

### FileMemo Cache

The import tools use an on-disk cache (`FileMemo`) to store results of expensive operations:

- **PDF-to-text conversion**: Extracting text from PDFs is slow; results are cached
- **File parsing**: Large file parsing results may be cached
- **Cache location**: Controlled by environment variable or `--cache-filename`

### Cache Management

```bash
# Disable cache (useful for debugging)
bean-extract --no-cache importers.py ~/Downloads

# Clear cache
rm -rf ~/.cache/beancount/import_cache

# Custom cache location
export BEANCOUNT_EXTRACT_CACHE_DIR=/tmp/import-cache
bean-extract importers.py ~/Downloads
```

### Optimization Tips

- Keep `identify()` methods fast—avoid full file parsing
- Use FileMemo for expensive operations in `extract()`
- Process large batches of files in one invocation (duplicate detection runs once)
- Consider parallel processing for many files (custom script)

Sources: [TODO:782-843](), [CHANGES:256-258]()

---

## Troubleshooting

### No Importers Matched

**Problem**: `bean-identify` reports no importers for a file

**Solutions**:
- Check file extension and format
- Verify `identify()` method logic in importer
- Test importer with sample files
- Add debug logging to `identify()` method

### Duplicate Detection Issues

**Problem**: Entries are incorrectly identified as duplicates (or not)

**Solutions**:
- Implement custom `detect_duplicates_func`
- Check date/amount/narration matching logic
- Consider using reference numbers/links for exact matching
- Review existing entries for similar transactions

### File Organization Problems

**Problem**: `bean-file` places files in wrong location

**Solutions**:
- Check `file_account()` return value
- Verify `file_name()` or `file_date()` implementation
- Use `--dry-run` to preview operations
- Ensure account names match directory structure conventions

### Slow Performance

**Problem**: Import takes too long

**Solutions**:
- Enable FileMemo cache
- Optimize `identify()` to avoid expensive operations
- Process files in batches
- Profile importer code to find bottlenecks

Sources: [TODO:782-843](), [CHANGES:543-548]()

---

## Environment Variables

The import tools respect several environment variables:

| Variable | Purpose |
|----------|---------|
| `BEANCOUNT_EXTRACT_CACHE_DIR` | Override default cache directory |
| `BEANCOUNT_DISABLE_LOAD_CACHE` | Disable ledger loading cache |
| `PYTHONPATH` | Add directories for custom importers |

Sources: [TODO:745-870]()

---

## Related Tools

### bean-import (Legacy)

An older wrapper script that attempted to automate the entire import pipeline. The direct script invocation method (using `scripts_utils.ingest()`) is now the recommended approach.

### Third-Party Tools

- **Fava**: Web-based Beancount interface with built-in import support
- **beangulp**: Standalone import framework package (successor to `beancount.ingest`)
- **smart_importer**: Machine learning-based auto-categorization

Sources: [TODO:745-870](), [CHANGES:32-36]()

---

# Page: Utility Tools

# Utility Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGES](CHANGES)
- [Makefile](Makefile)
- [TODO](TODO)
- [beancount/parser/printer.py](beancount/parser/printer.py)
- [beancount/parser/printer_test.py](beancount/parser/printer_test.py)
- [beancount/parser/version.py](beancount/parser/version.py)
- [beancount/parser/version_test.py](beancount/parser/version_test.py)
- [beancount/scripts/deps.py](beancount/scripts/deps.py)
- [beancount/scripts/example.py](beancount/scripts/example.py)
- [beancount/scripts/example_test.py](beancount/scripts/example_test.py)
- [beancount/utils/misc_utils.py](beancount/utils/misc_utils.py)
- [beancount/utils/misc_utils_test.py](beancount/utils/misc_utils_test.py)

</details>



This page documents specialized command-line utilities that provide auxiliary functionality beyond core parsing, validation, and import operations. For formatting tools, see [Formatting and Printing](#8.1). For validation tools, see [Validation and Diagnostic Tools](#8.2). For import tools, see [Import Tools](#8.3).

The utilities covered here include:
- **bean-example**: Generates realistic example ledger files for testing and documentation
- **bean-deps**: Checks system dependencies and versions
- **Version utilities**: Provides version information across tools
- **Printer module**: Core output formatting used by all tools
- **Helper utilities**: Common functions for string manipulation, timing, and collections

## bean-example: Example Ledger Generator

The `bean-example` tool generates complete, realistic example Beancount ledger files for testing, documentation, and learning purposes. It creates synthetic financial data demonstrating various Beancount features including payroll, taxes, investments, and everyday transactions.

### Architecture Overview

```mermaid
graph TB
    CLI["bean-example CLI<br/>Click interface"]
    Generator["Example Generator<br/>example.py"]
    
    Employer["generate_employment_income()"]
    Tax["generate_tax_accounts()"]
    Retirement["generate_retirement_employer_match()"]
    Expenses["generate_periodic_expenses()"]
    
    Parser["parse() helper<br/>parser.parse_string()"]
    Booking["booking.book()<br/>Interpolation"]
    Printer["printer.print_entries()"]
    
    CLI --> Generator
    Generator --> Employer
    Generator --> Tax
    Generator --> Retirement
    Generator --> Expenses
    Employer --> Parser
    Tax --> Parser
    Retirement --> Parser
    Expenses --> Parser
    Parser --> Booking
    Booking --> Printer
    Printer --> Output["Example .beancount file"]
    
    Config["Configuration Constants<br/>ANNUAL_SALARY<br/>EMPLOYERS<br/>RESTAURANT_NAMES<br/>RETIREMENT_LIMITS"] -.-> Generator
```

Sources: [beancount/scripts/example.py:1-100](), [beancount/scripts/example.py:375-650]()

### Entry Point and Configuration

The main CLI accepts options for reproducibility and output control:

| Option | Purpose | Default |
|--------|---------|---------|
| `--seed` | Random seed for reproducible generation | None (random) |
| `-o, --output` | Output file path | stdout |
| `--date-birth` | Character birth date | Auto-calculated |

The generator uses realistic constants to produce believable data:

```
ANNUAL_SALARY = D("120000")
ANNUAL_VACATION_DAYS = D("15")
RENT_DIVISOR = D("50")

EMPLOYERS = [
    ("Hooli", "1 Carloston Rd, Mountain Beer, CA"),
    ("BayBook", "1501 Billow Rd, Benlo Park, CA"),
    ...
]
```

Sources: [beancount/scripts/example.py:45-158]()

### Transaction Generator Functions

The example generator employs specialized functions for different transaction categories:

```mermaid
graph LR
    DateRange["Date Range<br/>date_begin to date_end"]
    
    Employment["generate_employment_income()<br/>Bi-weekly payroll<br/>Taxes, 401k, vacation"]
    
    TaxAccounts["generate_tax_accounts()<br/>Annual tax filing<br/>Federal, State payments"]
    
    RetirementMatch["generate_retirement_employer_match()<br/>Employer 401k matching"]
    
    Expenses["generate_periodic_expenses()<br/>Rent, utilities, groceries"]
    
    DateRange --> Employment
    DateRange --> TaxAccounts
    DateRange --> RetirementMatch
    DateRange --> Expenses
    
    Transactions["Merged Transaction List"]
    
    Employment --> Transactions
    TaxAccounts --> Transactions
    RetirementMatch --> Transactions
    Expenses --> Transactions
```

Sources: [beancount/scripts/example.py:375-650]()

| Generator Function | Purpose | Key Features |
|-------------------|---------|--------------|
| `generate_employment_income()` | Creates payroll transactions | Bi-weekly pay, taxes (Medicare, Federal, State, City, SocSec), 401k contributions, vacation accrual |
| `generate_tax_accounts()` | Annual tax accounting | Opens yearly tax accounts, generates filing transactions, payment splits |
| `generate_retirement_employer_match()` | Employer matching | Tracks employer 401k contributions based on employee deferrals |

Sources: [beancount/scripts/example.py:375-509](), [beancount/scripts/example.py:527-588](), [beancount/scripts/example.py:590-650]()

### Date Generation Utilities

Helper functions generate realistic temporal patterns:

```mermaid
graph TB
    DateUtils["Date Utilities"]
    
    Iter["date_iter()<br/>Consecutive dates"]
    Random["date_random_seq()<br/>Random intervals"]
    Delay["delay_dates()<br/>Apply random delays"]
    Quarters["iter_quarters()<br/>Fiscal quarters"]
    Merge["iter_dates_with_balance()<br/>Dates + balances"]
    
    DateUtils --> Iter
    DateUtils --> Random
    DateUtils --> Delay
    DateUtils --> Quarters
    DateUtils --> Merge
```

Sources: [beancount/scripts/example.py:194-331]()

### Parse and Validation Helper

The `parse()` helper ensures generated transactions are valid:

```python
def parse(input_string):
    """Parse some input string and assert no errors.
    
    This parse function does not just create the object, it also triggers local
    interpolation to fill in the missing amounts.
    """
    entries, errors, options_map = parser.parse_string(
        textwrap.dedent(input_string))
    if errors:
        printer.print_errors(errors, file=sys.stderr)
        raise ValueError("Parsed text has errors")
    
    # Interpolation.
    entries, unused_balance_errors = booking.book(entries, options_map)
    
    return data.sorted(entries)
```

This function:
1. Parses input text into directives
2. Reports any parsing errors
3. Performs booking/interpolation to fill missing amounts
4. Returns sorted, validated entries

Sources: [beancount/scripts/example.py:172-192]()

### Testing

The example generator has comprehensive tests verifying:

```mermaid
graph LR
    Test["TestScriptExample"]
    
    Generate["test_generate()<br/>Run generator"]
    ParseOutput["loader.load_string()<br/>Parse generated output"]
    Validate["validation.HARDCORE_VALIDATIONS<br/>Run all validations"]
    Assert["assertFalse(errors)<br/>Verify no errors"]
    
    Test --> Generate
    Generate --> ParseOutput
    ParseOutput --> Validate
    Validate --> Assert
```

Sources: [beancount/scripts/example_test.py:12-33]()

## Dependency Checking: bean-deps

The `deps.py` module provides dependency verification functionality, checking that required packages are installed with compatible versions.

### Dependency Check Architecture

```mermaid
graph TB
    Main["check_dependencies()"]
    
    Python["check_python()<br/>Verify Python 3.7+<br/>sys.version_info"]
    
    DateUtil["check_import('dateutil')<br/>Verify python-dateutil"]
    
    Results["List of tuples<br/>(package, version, sufficient)"]
    
    Main --> Python
    Main --> DateUtil
    Python --> Results
    DateUtil --> Results
    
    List["list_dependencies(file)<br/>Format and print results"]
    
    Results --> List
```

Sources: [beancount/scripts/deps.py:30-128]()

### Check Functions

Each check function returns a tuple: `(package_name, version_string, is_sufficient)`

| Function | Purpose | Returns |
|----------|---------|---------|
| `check_python()` | Verifies Python 3.7+ installed | `("python3", "3.x.x", True/False)` |
| `check_import(package_name)` | Checks if package importable | `(package_name, version, True/False)` |
| `parse_version(version_str)` | Parses version string to list | `[major, minor, patch]` |

Sources: [beancount/scripts/deps.py:46-128]()

### Import Verification

The `check_import()` function handles module checking:

```python
def check_import(package_name, min_version=None, module_name=None):
    """Check that a particular module name is installed.
    
    Args:
      package_name: Name of the package to check
      min_version: If not None, minimum required version
      module_name: Module name if differs from package name
    Returns:
      A triple of (package-name, version-number, sufficient)
    """
    try:
        __import__(module_name or package_name)
        module = sys.modules[module_name or package_name]
        # Check version if min_version specified
        ...
    except ImportError:
        return (package_name, None, False)
```

Sources: [beancount/scripts/deps.py:84-117]()

## Version Information System

The version system provides consistent version strings across all Beancount tools by combining Python package version with version control metadata baked into the parser.

### Version String Composition

```mermaid
graph LR
    BeancountVer["beancount.__version__<br/>Semantic version"]
    
    ParserChangeset["_parser.__vc_changeset__<br/>Git/Hg commit hash"]
    
    ParserTimestamp["_parser.__vc_timestamp__<br/>Unix epoch timestamp"]
    
    Compute["compute_version_string()<br/>Format components"]
    
    VERSION["VERSION constant<br/>'Beancount X.Y.Z (git:hash; date)'"]
    
    BeancountVer --> Compute
    ParserChangeset --> Compute
    ParserTimestamp --> Compute
    Compute --> VERSION
```

Sources: [beancount/parser/version.py:13-49]()

### Version String Format

The `compute_version_string()` function produces human-readable version information:

```python
def compute_version_string(version, changeset, timestamp):
    """Compute a version string from components.
    
    Returns:
      Examples:
        "Beancount 2.1.0"
        "Beancount 2.1.0 (git:e291c91b; 2018-05-12)"
        "Beancount 3.0.0 (hg:e291c91b37e1; 2024-06-16)"
    """
```

Components:
- **Version**: Semantic version (X.Y.Z) from `beancount.__version__`
- **Changeset**: Shortened commit hash (12 chars git, 15 chars hg)
- **Timestamp**: Date from Unix epoch, formatted as YYYY-MM-DD

Sources: [beancount/parser/version.py:13-42]()

## Printer Module: Core Output Formatting

The `printer.py` module provides consistent directive serialization used by all Beancount tools. It ensures printed entries can be parsed back without information loss.

### EntryPrinter Class

```mermaid
graph TB
    EntryPrinter["EntryPrinter<br/>Configurable printer"]
    
    DContext["DisplayContext<br/>dcontext<br/>Number formatting rules"]
    
    Config["Configuration<br/>render_weight<br/>min_width_account<br/>prefix<br/>write_source"]
    
    Methods["Directive Methods<br/>Transaction()<br/>Balance()<br/>Open()<br/>Close()<br/>Price()<br/>etc."]
    
    Helpers["Helper Methods<br/>write_metadata()<br/>write_entry_source()<br/>render_posting_strings()"]
    
    Alignment["align_position_strings()<br/>Align currency columns"]
    
    EntryPrinter --> DContext
    EntryPrinter --> Config
    EntryPrinter --> Methods
    Methods --> Helpers
    Methods --> Alignment
```

Sources: [beancount/parser/printer.py:93-425]()

### EntryPrinter Configuration

The printer constructor accepts several configuration parameters:

| Parameter | Type | Purpose | Default |
|-----------|------|---------|---------|
| `dcontext` | DisplayContext | Controls number precision/formatting | DEFAULT_DISPLAY_CONTEXT |
| `render_weight` | bool | Show posting weights (debugging) | False |
| `min_width_account` | int | Minimum account column width | None |
| `prefix` | str | Indentation prefix | "  " |
| `stringify_invalid_types` | bool | Force invalid metadata to string | False |
| `write_source` | bool | Include source file/line comments | False |

Sources: [beancount/parser/printer.py:106-123]()

### Key Printer Functions

The module provides both instance and standalone functions:

```mermaid
graph TB
    FormatEntry["format_entry(entry)<br/>Format single directive"]
    PrintEntry["print_entry(entry, file)<br/>Print single directive"]
    PrintEntries["print_entries(entries, file)<br/>Print list with spacing"]
    
    FormatError["format_error(error)<br/>Format error object"]
    PrintError["print_error(error, file)<br/>Print single error"]
    PrintErrors["print_errors(errors, file)<br/>Print list of errors"]
    
    RenderSource["render_source(meta)<br/>Format filename:lineno"]
    
    EntryPrinterInst["EntryPrinter()<br/>Internal printer instance"]
    
    FormatEntry --> EntryPrinterInst
    PrintEntry --> FormatEntry
    PrintEntries --> EntryPrinterInst
    
    FormatError --> RenderSource
    PrintError --> FormatError
    PrintErrors --> FormatError
```

Sources: [beancount/parser/printer.py:440-598]()

### Position String Alignment

The `align_position_strings()` function aligns amount columns for visual clarity:

```
Input strings:
  "45 HOOL {504.30 USD}"
  "4 HOOL {504.30 USD, 2014-11-11}"
  "9.95 USD"
  "-22473.32 CAD @ 1.10 USD"

Output aligned at first currency character (^):
          45 HOOL {504.30 USD}
           4 HOOL {504.30 USD, 2014-11-11}
        9.95 USD
   -22473.32 CAD @ 1.10 USD
             ^
```

Algorithm:
1. Find first uppercase letter (currency code) in each string
2. Calculate maximum width before and after alignment point
3. Format strings with appropriate padding

Sources: [beancount/parser/printer.py:29-91]()

### Metadata Serialization

The `write_metadata()` method handles metadata fields:

```python
META_IGNORE = {"filename", "lineno"}

def write_metadata(self, meta, oss, prefix=None):
    """Write metadata excluding filename and line number.
    
    Handles types:
      - str: Escape and quote
      - Decimal, date, Amount, Enum: str() conversion
      - bool: "TRUE" or "FALSE"
      - None: Empty string
      - dict, Inventory: Ignored
    """
```

Sources: [beancount/parser/printer.py:141-181]()

### Source Location Formatting

When `write_source=True`, the printer adds commented source locations:

```
; source: /path/to/file.beancount:42:
2024-01-15 * "Example Transaction"
  Assets:Checking  100.00 USD
  Expenses:Food   -100.00 USD
```

This format is recognized by Emacs, VSCode, and other editors for navigation.

Sources: [beancount/parser/printer.py:182-200](), [beancount/parser/printer_test.py:144-200]()

## Helper Utilities

### String Utilities

The `escape_string()` function prepares strings for safe printing:

```python
def escape_string(string):
    """Escape quotes and backslashes in payee and narration.
    
    Returns:
      The input string with:
        \ → \\
        " → \"
    """
    return string.replace("\\", r"\\").replace('"', r"\"")
```

This ensures printed strings can be parsed back correctly.

Sources: [beancount/utils/misc_utils.py:98-107]()

### Performance Timing

The `log_time()` context manager measures operation duration:

```python
@contextlib.contextmanager
def log_time(operation_name, log_timings, indent=0):
    """A context manager that times the block and logs it.
    
    Args:
      operation_name: Label for the operation
      log_timings: Function to write log messages (or None for no-op)
      indent: Indentation level for nested operations
    Yields:
      Start time of operation
    """
```

Usage:
```python
with log_time('parse_file', logging.info):
    entries, errors, options = parser.parse_file(filename)
# Logs: "Operation: 'parse_file'    Time:   1234 ms"
```

Sources: [beancount/utils/misc_utils.py:14-37]()

### Collection Utilities

The `misc_utils` module provides collection manipulation functions:

```mermaid
graph TB
    Collections["Collection Utilities"]
    
    GroupBy["groupby(keyfun, elements)<br/>Group by key function"]
    FilterType["filter_type(elist, types)<br/>Filter by type"]
    SkipIter["skipiter(iterable, num_skip)<br/>Skip N elements"]
    Uniquify["uniquify(iterable, keyfunc)<br/>Remove duplicates, preserve order"]
    SortedUniquify["sorted_uniquify(iterable, keyfunc)<br/>Sort and remove duplicates"]
    IsSorted["is_sorted(iterable, key, cmp)<br/>Check if sorted"]
    
    Collections --> GroupBy
    Collections --> FilterType
    Collections --> SkipIter
    Collections --> Uniquify
    Collections --> SortedUniquify
    Collections --> IsSorted
```

Sources: [beancount/utils/misc_utils.py:39-258]()

| Function | Purpose | Example |
|----------|---------|---------|
| `groupby()` | Group elements by key | `groupby(lambda x: x[0], data)` returns `{key: [elements]}` |
| `filter_type()` | Yield only instances of types | `filter_type(entries, Transaction)` yields transactions |
| `skipiter()` | Skip elements periodically | `skipiter(range(10), 3)` yields `[0, 3, 6, 9]` |
| `uniquify()` | Remove duplicates by key | Preserves original order, keeps first or last |
| `sorted_uniquify()` | Sort and deduplicate | Returns sorted unique elements |

Sources: [beancount/utils/misc_utils.py:39-239]()

### Terminal Size Functions

Functions for terminal width/height detection:

```python
def get_screen_width():
    """Return terminal width in characters. Returns 0 if unavailable."""

def get_screen_height():
    """Return terminal height in characters. Returns 0 if unavailable."""
```

Uses the `curses` module if available, falls back to 0 if not (e.g., Windows or no terminal).

Sources: [beancount/utils/misc_utils.py:109-162]()

## Testing Infrastructure

### Round-trip Testing Pattern

The printer module includes comprehensive round-trip tests:

```mermaid
graph LR
    Original["Original Entries"]
    
    Print1["print_entries()<br/>To string"]
    Parse1["loader.load_string()<br/>Parse back"]
    
    Print2["print_entries()<br/>To string again"]
    Parse2["loader.load_string()<br/>Parse back again"]
    
    Compare["Compare<br/>entries1 == entries3<br/>string1 == string2"]
    
    Original --> Print1
    Print1 --> Parse1
    Parse1 --> Print2
    Print2 --> Parse2
    Parse2 --> Compare
```

This verifies:
1. Entries can be printed and parsed back
2. Reparsed entries are identical to originals
3. Printed text is stable (doesn't change on reprint)

Sources: [beancount/parser/printer_test.py:58-81]()

### ClickTestCase Pattern

The `test_utils.ClickTestCase` provides CLI testing utilities:

```python
class TestScriptExample(test_utils.ClickTestCase):
    def test_generate(self):
        rv = self.run_with_args(example.main)
        self.assertTrue(rv.stdout)
        
        loaded_entries, errors, _ = loader.load_string(
            rv.stdout, extra_validations=validation.HARDCORE_VALIDATIONS
        )
        self.assertFalse(errors)
```

This pattern:
- Invokes CLI commands with arguments
- Captures stdout/stderr
- Validates output is parseable Beancount
- Runs hardcore validations

Sources: [beancount/scripts/example_test.py:12-33]()

## Tool Integration Pattern

All utility tools follow a consistent architectural pattern:

```mermaid
graph TB
    CLI["Command-line Interface<br/>Click decorators<br/>Argument parsing"]
    
    Input["Input Loading<br/>loader.load_file()<br/>or load_string()"]
    
    Processing["Tool-specific Processing<br/>Generate/Query/Compare/Validate"]
    
    Formatting["Output Formatting<br/>printer.format_entry()<br/>printer.print_entries()"]
    
    Output["Standard Output<br/>stdout or file"]
    
    ErrorPath["Error Handling Path"]
    
    CLI --> Input
    Input --> Processing
    Processing --> Formatting
    Formatting --> Output
    
    Input -.errors.-> ErrorPath
    Processing -.errors.-> ErrorPath
    
    ErrorFormatting["printer.format_error()<br/>printer.print_errors()"]
    
    ErrorPath --> ErrorFormatting
    ErrorFormatting --> Stderr["stderr"]
```

Common elements:
1. **CLI layer**: Click-based argument parsing
2. **Loading**: Use loader module for consistent parsing
3. **Processing**: Tool-specific logic on entries
4. **Formatting**: Use printer module for consistent output
5. **Error handling**: Use printer for error formatting

Sources: [beancount/scripts/example.py:1-100](), [beancount/parser/printer.py:440-598]()

## Related Tools (External Packages)

Several tools mentioned in older documentation have been moved to separate PyPI packages:

| Tool | Package | Purpose |
|------|---------|---------|
| bean-price | `beanprice` | Fetch commodity prices from external sources |
| bean-query | `beanquery` | SQL query interface to Beancount data |
| beangulp | `beangulp` | Import framework (successor to beancount.ingest) |
| beangrow | `beangrow` | Investment returns analysis |

These maintain the same CLI interface patterns but are versioned independently.

Sources: [CHANGES:32-39](), [TODO:1]()

## Summary

The utility tools provide essential auxiliary functionality through a consistent architecture:

- **bean-example** generates realistic test ledgers using configurable generators and realistic constants
- **bean-deps** verifies system dependencies and package versions
- **Version utilities** provide consistent version strings combining semantic version with VCS metadata
- **Printer module** ensures all tools produce consistent, re-parseable output with configurable formatting
- **Helper utilities** provide common operations including string escaping, performance timing, and collection manipulation

All tools follow the pattern: CLI → Load → Process → Format (via printer) → Output, ensuring consistency and maintainability across the entire tool suite.

Sources: [beancount/scripts/example.py:1-1200](), [beancount/scripts/deps.py:1-132](), [beancount/parser/printer.py:1-598](), [beancount/parser/version.py:1-49](), [beancount/utils/misc_utils.py:1-307]()

---

# Page: Configuration and Options

# Configuration and Options

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGES](CHANGES)
- [Makefile](Makefile)
- [TODO](TODO)
- [beancount/core/compare.py](beancount/core/compare.py)
- [beancount/core/convert_test.py](beancount/core/convert_test.py)
- [beancount/core/display_context.py](beancount/core/display_context.py)
- [beancount/core/display_context_test.py](beancount/core/display_context_test.py)
- [beancount/core/interpolate.py](beancount/core/interpolate.py)
- [beancount/core/interpolate_test.py](beancount/core/interpolate_test.py)
- [beancount/core/prices_test.py](beancount/core/prices_test.py)
- [beancount/ops/balance.py](beancount/ops/balance.py)
- [beancount/ops/documents.py](beancount/ops/documents.py)
- [beancount/ops/pad.py](beancount/ops/pad.py)
- [beancount/parser/booking.py](beancount/parser/booking.py)
- [beancount/parser/booking_test.py](beancount/parser/booking_test.py)
- [beancount/parser/options.py](beancount/parser/options.py)
- [beancount/parser/options_test.py](beancount/parser/options_test.py)
- [beancount/plugins/check_average_cost.py](beancount/plugins/check_average_cost.py)
- [experiments/docs_rst/old/docs.py](experiments/docs_rst/old/docs.py)

</details>



## Purpose and Scope

This document describes Beancount's configuration system, which controls how the parser interprets input files, how tolerances are calculated for balance checks, how numbers are displayed, and how plugins are loaded and executed. Options are set using the `option` directive in Beancount input files and are processed into an `options_map` dictionary that is passed throughout the system.

For information about the display formatting system that uses these options, see [Display Context and Number Formatting](#2.3). For information about the plugin system controlled by options, see [Plugin Architecture](#4.2). For details on booking methods configured via options, see [Booking System](#3.2).

## Option System Architecture

### Core Data Structures

Beancount's option system is built around two primary data structures defined in [beancount/parser/options.py:151-179]():

```mermaid
classDiagram
    class OptDesc {
        +str name
        +Any default_value
        +Any example_value
        +Callable converter
        +str deprecated
        +str alias
    }
    
    class OptGroup {
        +str description
        +list~OptDesc~ options
    }
    
    class OptionsMap {
        <<dict>>
        +filename
        +include
        +plugin
        +booking_method
        +tolerance_multiplier
        +...
    }
    
    OptGroup --> OptDesc : contains
    OptDesc --> OptionsMap : populates
```

**Sources:** [beancount/parser/options.py:151-216]()

The `OptDesc` namedtuple defines a single option with its validation function (`converter`), default value, and optional deprecation message. The `Opt()` function at [beancount/parser/options.py:193-215]() provides a convenient constructor with sensible defaults.

### Validation Functions

Each option can specify a `converter` function that validates and transforms the input string. Common validators include:

| Validator Function | Purpose | Example |
|-------------------|---------|---------|
| `options_validate_boolean` | Parse true/false values | "TRUE" → True |
| `options_validate_tolerance` | Parse Decimal tolerance | "0.005" → D("0.005") |
| `options_validate_tolerance_map` | Parse currency:tolerance pairs | "USD:0.01" → ("USD", D("0.01")) |
| `options_validate_booking_method` | Validate booking method enum | "STRICT" → Booking.STRICT |
| `options_validate_root_account` | Validate root account names | "Assets" → "Assets" |
| `options_validate_leaf_account` | Validate leaf account names | "Opening-Balances" → "Opening-Balances" |
| `options_validate_plugin` | Parse plugin with config | "module:config" → ("module", "config") |
| `options_validate_processing_mode` | Validate processing mode | "raw" → "raw" |

**Sources:** [beancount/parser/options.py:24-149]()

### Option Processing Flow

```mermaid
flowchart TD
    Input["Input File\n(example.beancount)"]
    Parser["Parser\nLexer & Grammar"]
    OptionDirectives["Option Directives\noption 'name' 'value'"]
    Validator["Validator Function\n(converter)"]
    OptionsMap["options_map\n(dict)"]
    Loader["Loader"]
    Systems["Parser\nBooking\nPlugins\nDisplay"]
    
    Input --> Parser
    Parser --> OptionDirectives
    OptionDirectives --> Validator
    Validator -->|"Validated Value"| OptionsMap
    OptionsMap --> Loader
    Loader --> Systems
    
    DefaultValues["DEFAULT_OPTIONS\n(options.py)"] -.->|"Initialize"| OptionsMap
```

**Sources:** [beancount/parser/options.py:1-699](), [beancount/parser/parser.py]()

## Option Categories

### 1. Output Options (Read-Only State)

These options are produced by the parser and loader, not set by users:

```mermaid
graph LR
    subgraph "Output Options"
        Filename["filename\n(str)"]
        Include["include\n(list of files)"]
        InputHash["input_hash\n(cache key)"]
        DContext["dcontext\n(DisplayContext)"]
        Commodities["commodities\n(set)"]
        Plugins["plugin\n(list of tuples)"]
    end
    
    Parser["Parser"] --> Filename
    Parser --> Include
    Loader["Loader"] --> InputHash
    Parser --> DContext
    Parser --> Commodities
    Parser --> Plugins
```

**Sources:** [beancount/parser/options.py:224-300]()

| Option | Type | Description |
|--------|------|-------------|
| `filename` | str | Top-level input file path |
| `include` | list | All included file paths (absolute) |
| `input_hash` | str | Cache key for file contents |
| `dcontext` | DisplayContext | Number formatting context |
| `commodities` | set | All currencies seen in file |
| `plugin` | list | Loaded plugins as (module, config) tuples |

### 2. Account Type Configuration

Beancount allows customization of the five account type root names:

```mermaid
graph TD
    subgraph "Default Account Types"
        Assets["name_assets\n'Assets'"]
        Liabilities["name_liabilities\n'Liabilities'"]
        Equity["name_equity\n'Equity'"]
        Income["name_income\n'Income'"]
        Expenses["name_expenses\n'Expenses'"]
    end
    
    subgraph "Custom Example"
        Actif["name_assets\n'Actif'"]
        Passif["name_liabilities\n'Passif'"]
        Capital["name_equity\n'Capital'"]
        Revenu["name_income\n'Revenu'"]
        Depenses["name_expenses\n'Dépenses'"]
    end
    
    Parser["Parser\n(validates account names)"] --> Assets
    Parser --> Actif
```

**Sources:** [beancount/parser/options.py:304-331]()

These options must be set **before** any account names appear in the file, as the parser validates account names against these root types as it encounters them.

#### Special Equity Account Leaves

Six additional options configure the leaf names of special equity accounts used by reporting:

| Option | Default | Purpose |
|--------|---------|---------|
| `account_previous_balances` | "Opening-Balances" | Opening balances for new periods |
| `account_previous_earnings` | "Earnings:Previous" | Previous period income/expenses |
| `account_previous_conversions` | "Conversions:Previous" | Conversion fixes before opening |
| `account_current_earnings` | "Earnings:Current" | Current period net income |
| `account_current_conversions` | "Conversions:Current" | Conversion fixes during period |
| `account_unrealized_gains` | "Earnings:Unrealized" | Unrealized gains from pricing |

**Sources:** [beancount/parser/options.py:333-423]()

### 3. Tolerance and Precision Options

These options control how Beancount handles numerical precision and balance checking tolerances:

```mermaid
flowchart LR
    subgraph "Tolerance Configuration"
        DisplayPrec["display_precision\n{currency: example}"]
        InferredDef["inferred_tolerance_default\n{currency: tolerance}"]
        TolMult["tolerance_multiplier\n(Decimal, default 0.5)"]
        InferCost["infer_tolerance_from_cost\n(bool, default False)"]
    end
    
    subgraph "Usage"
        BalanceCheck["Balance\nDirective Check"]
        Interpolation["Transaction\nInterpolation"]
        Display["Number\nFormatting"]
    end
    
    DisplayPrec --> Display
    InferredDef --> BalanceCheck
    InferredDef --> Interpolation
    TolMult --> BalanceCheck
    TolMult --> Interpolation
    InferCost --> Interpolation
```

**Sources:** [beancount/parser/options.py:449-578](), [beancount/core/interpolate.py:97-218]()

#### Display Precision

The `display_precision` option fixes the number of fractional digits for a currency:

```
option "display_precision" "USD:0.01"
option "display_precision" "BTC:0.00000001"
```

When set, this overrides the automatic precision inference. The value format is `<currency>:<example>` where the example shows the desired precision.

#### Tolerance Configuration

Tolerances determine how much deviation is allowed when checking if transactions balance and when verifying `balance` directives:

```
option "inferred_tolerance_default" "USD:0.005"
option "inferred_tolerance_default" "*:0.5"
option "tolerance_multiplier" "0.5"
option "infer_tolerance_from_cost" "TRUE"
```

The tolerance calculation in [beancount/core/interpolate.py:97-218]() works as follows:

1. For each currency in a transaction, examine the smallest fractional digit (exponent)
2. Multiply by `tolerance_multiplier` (default 0.5)
3. Use `inferred_tolerance_default` as a fallback for currencies without data
4. If `infer_tolerance_from_cost` is true, include cost/price contributions

**Sources:** [beancount/core/interpolate.py:30-36](), [beancount/core/interpolate.py:97-218](), [beancount/ops/balance.py:20-45]()

### 4. Display and Formatting Options

```mermaid
graph TD
    subgraph "Display Options"
        Title["title\n'Beancount'"]
        OpCurr["operating_currency\n(list)"]
        Commas["render_commas\n(bool)"]
        ConvCurr["conversion_currency\n'NOTHING'"]
    end
    
    subgraph "Effects"
        WebTitle["Web Interface\nTitle"]
        Reports["Reports\nDedicated Columns"]
        NumFormat["Number\nFormatting"]
        Conversions["Zero-Rate\nConversions"]
    end
    
    Title --> WebTitle
    OpCurr --> Reports
    Commas --> NumFormat
    ConvCurr --> Conversions
```

**Sources:** [beancount/parser/options.py:304-613]()

| Option | Default | Description |
|--------|---------|-------------|
| `title` | "Beancount" | Ledger title for reports |
| `operating_currency` | [] | Main currencies (list, repeatable) |
| `render_commas` | False | Render thousands separators |
| `conversion_currency` | "NOTHING" | Currency for zero-rate conversions |

The `render_commas` option affects the `DisplayContext.set_commas()` behavior at [beancount/core/display_context.py:266-268]().

### 5. Plugin Processing Options

```mermaid
flowchart TD
    Mode["plugin_processing_mode\n'default' or 'raw'"]
    Plugins["plugin directives\n(list of tuples)"]
    
    Decision{Mode?}
    
    DefaultPlugins["Default Plugins\n- documents\n- pad\n- balance"]
    UserPlugins["User Plugins\n(from option directives)"]
    RawMode["User Plugins Only"]
    
    Mode --> Decision
    Decision -->|"default"| DefaultPlugins
    Decision -->|"raw"| RawMode
    
    DefaultPlugins --> UserPlugins
    UserPlugins --> Execute["Plugin Execution"]
    RawMode --> Execute
    
    Plugins --> UserPlugins
```

**Sources:** [beancount/parser/options.py:614-631](), [TODO:18-23]()

The `plugin_processing_mode` option controls which plugins are automatically loaded:

- **`"default"`** (current): Automatically loads core plugins (documents, pad, balance) before user plugins
- **`"raw"`**: Only loads plugins explicitly specified by user via `option "plugin"` directives

From [TODO:18-23](), there is a plan to make "pedantic" the default mode in V3, which would include all core validation plugins by default.

The `plugin` option specifies plugins to load:

```
option "plugin" "beancount.plugins.check_commodity"
option "plugin" "my.custom.plugin:config-string"
```

The format is `module_name` or `module_name:config_string`. The validation function at [beancount/parser/options.py:39-57]() parses this into a tuple `(plugin_name, plugin_config)`.

### 6. Document and Path Options

```mermaid
graph LR
    subgraph "Document Options"
        Docs["documents\n(list of directories)"]
        Insert["insert_pythonpath\n(bool)"]
        LongStr["long_string_maxlines\n(int, default 64)"]
    end
    
    subgraph "Processing"
        DocPlugin["documents plugin"]
        PathMod["sys.path modification"]
        Parser["Parser warning"]
    end
    
    Docs --> DocPlugin
    Insert --> PathMod
    LongStr --> Parser
```

**Sources:** [beancount/parser/options.py:579-639]()

| Option | Default | Description |
|--------|---------|-------------|
| `documents` | [] | Directories to search for document files |
| `insert_pythonpath` | (implicit) | Prepend input file directory to sys.path |
| `long_string_maxlines` | 64 | Warning threshold for multi-line strings |

The `documents` option is used by the documents plugin at [beancount/ops/documents.py:35-67]() to automatically create `Document` directives from files matching the pattern `YYYY-MM-DD.*` in the specified directories.

### 7. Booking Method Configuration

```mermaid
flowchart TD
    GlobalOpt["booking_method\n(option directive)"]
    OpenBooking["booking field\n(Open directive)"]
    
    Default["Default Method\ndata.Booking.STRICT"]
    
    Methods["Booking Methods\n- STRICT\n- FIFO\n- LIFO\n- HIFO\n- NONE"]
    
    BookingLogic["booking_full.book()"]
    
    GlobalOpt --> Default
    OpenBooking --> Methods
    Default --> Methods
    Methods --> BookingLogic
```

**Sources:** [beancount/parser/options.py:640-662](), [beancount/parser/booking.py:26-54]()

The `booking_method` option sets the global default for how ambiguous lot reductions are resolved:

```
option "booking_method" "STRICT"
option "booking_method" "FIFO"
```

Valid values are enum members from `data.Booking`:

- **STRICT**: Error if reduction is ambiguous
- **FIFO**: First-in, first-out
- **LIFO**: Last-in, first-out  
- **HIFO**: Highest-in, first-out
- **NONE**: Allow any reduction (can create mixed inventories)

Individual accounts can override this with the `booking` field on `Open` directives. The booking process at [beancount/parser/booking.py:40-44]() builds a map of account-specific booking methods.

### 8. Rounding Account Configuration

```mermaid
graph TD
    RoundOpt["account_rounding\n(None by default)"]
    
    Decision{Set?}
    
    NoRound["No automatic\nrounding postings"]
    AutoRound["Automatic rounding\npostings inserted"]
    
    Residual["Residual\nCalculation"]
    Insert["get_residual_postings()"]
    
    RoundOpt --> Decision
    Decision -->|"None"| NoRound
    Decision -->|"Account Name"| AutoRound
    
    AutoRound --> Residual
    Residual --> Insert
```

**Sources:** [beancount/parser/options.py:424-438](), [beancount/core/interpolate.py:231-246]()

The `account_rounding` option enables automatic insertion of postings to absorb residuals from rounding errors:

```
option "account_rounding" "Equity:Rounding"
```

When set, the `get_residual_postings()` function at [beancount/core/interpolate.py:231-246]() creates postings with metadata `AUTOMATIC_RESIDUAL = True` to balance out any remaining amounts after tolerance checks.

## Options Processing Lifecycle

```mermaid
sequenceDiagram
    participant File as Input File
    participant Parser as Parser
    participant Options as Options Module
    participant Loader as Loader
    participant Systems as Systems
    
    File->>Parser: Read directives
    Parser->>Options: Parse option directive
    Options->>Options: Validate with converter()
    Options->>Parser: Return validated value
    Parser->>Parser: Build options_map
    Parser->>Loader: Return entries + options_map
    Loader->>Loader: Process includes
    Loader->>Loader: Run plugins
    Loader->>Systems: Distribute options_map
    
    Note over Systems: Parser, Booking,<br/>Interpolation, Display,<br/>Reports, etc.
```

**Sources:** [beancount/parser/parser.py](), [beancount/loader.py]()

### Default Options

All options start with default values defined in `OPTIONS_DEFAULTS` at the bottom of [beancount/parser/options.py]():

```python
OPTIONS_DEFAULTS = {
    option.name: option.default_value
    for group in (OUTPUT_OPTION_GROUPS + PUBLIC_OPTION_GROUPS)
    for option in group.options
}
```

### Option Precedence

1. **Default values** from `OPTIONS_DEFAULTS`
2. **Option directives** in input files (processed in order)
3. **Include files** can set options (processed recursively)
4. **Account-specific overrides** (e.g., `booking` field on Open directives)

### Deprecated and Aliased Options

The system supports option deprecation and aliasing via the `deprecated` and `alias` fields:

```python
Opt("inferred_tolerance_multiplier", 
    D("0.5"), "0.5", converter=D,
    deprecated="Renamed to 'tolerance_multiplier'.",
    alias="tolerance_multiplier")
```

**Sources:** [beancount/parser/options.py:544-560]()

## Options Usage Across Systems

### In the Parser

The parser uses options immediately during parsing:

| Option | Usage |
|--------|-------|
| `name_assets`, `name_liabilities`, etc. | Validate account names at parse time |
| `long_string_maxlines` | Warn about excessively long strings |
| `render_commas` | Initialize DisplayContext |

### In the Loader

The loader uses options for caching and plugin processing:

| Option | Usage |
|--------|-------|
| `input_hash` | Cache key generation |
| `plugin_processing_mode` | Determine plugin execution order |
| `plugin` | Load and execute plugins |

### In Booking and Interpolation

[beancount/parser/booking.py:40-44]() and [beancount/core/interpolate.py:97-218]():

| Option | Usage |
|--------|-------|
| `booking_method` | Default lot matching strategy |
| `inferred_tolerance_default` | Fallback tolerance values |
| `tolerance_multiplier` | Scale inferred tolerances |
| `infer_tolerance_from_cost` | Include cost in tolerance calculation |
| `account_rounding` | Auto-insert rounding postings |

### In Display and Reporting

[beancount/core/display_context.py]():

| Option | Usage |
|--------|-------|
| `dcontext` | Number formatting context |
| `display_precision` | Fixed precision per currency |
| `render_commas` | Thousands separator flag |
| `operating_currency` | Dedicated report columns |

## Implementation Details

### Options Map Structure

The `options_map` is a regular Python dictionary with string keys:

```python
options_map: Dict[str, Any] = {
    'filename': '/path/to/file.beancount',
    'title': 'My Ledger',
    'booking_method': Booking.STRICT,
    'tolerance_multiplier': Decimal('0.5'),
    'render_commas': False,
    'plugin': [
        ('beancount.plugins.auto', None),
        ('my.plugin', 'config-string')
    ],
    # ... etc
}
```

### Tolerance Calculation Example

From [beancount/core/interpolate.py:97-218](), tolerance calculation:

```python
# Transaction with posting: 100.00 USD
# - Smallest digit is 0.01
# - tolerance_multiplier = 0.5
# - Inferred tolerance = 0.01 * 0.5 = 0.005 USD

# With infer_tolerance_from_cost=True and cost:
# Posting: 10 HOOL {50.123 USD}
# - Unit tolerance: 1 * 0.5 = 0.5 HOOL
# - Cost tolerance: 0.001 * 50.123 * 0.5 = 0.0250615 USD
# - Added to currency tolerance
```

### Display Precision Handling

The `display_precision` option creates `_FixedPrecisionContext` instances at [beancount/core/display_context.py:227-250]() instead of the default `_CurrencyContext` that learns precision from numbers.

**Sources:** [beancount/core/display_context.py:295-296](), [beancount/core/display_context_test.py:59-124]()

## Testing and Validation

Test files demonstrate option behavior:

- [beancount/parser/options_test.py](): Tests for option validation and custom account names
- [beancount/core/display_context_test.py:59-124](): Tests for `set_fixed_precision()`
- [beancount/core/interpolate_test.py:287-380](): Tests for tolerance inference

Example test showing tolerance validation:

```python
@parser.parse_doc()
def test_tolerances__dubious_precision(self, entries, errors, options_map):
    """
    2014-02-25 *
      Assets:Account1       5.0000 USD
      Assets:Account2       5.000 USD
      Assets:Account3       5.00 USD
      Assets:Account4      -5.0 USD
    """
    tolerances = interpolate.infer_tolerances(
        entries[-1].postings, options_map)
    # Most common precision is 1 digit (three postings)
    # Multiplier is 0.5, so tolerance = 0.1 * 0.5 = 0.05
    self.assertEqual({"USD": D("0.05")}, tolerances)
```

**Sources:** [beancount/core/interpolate_test.py:299-316]()

## Common Configuration Patterns

### Minimal Configuration

```
option "title" "Personal Ledger"
option "operating_currency" "USD"
```

### Multi-Currency with Fixed Precision

```
option "operating_currency" "USD"
option "operating_currency" "EUR"
option "display_precision" "USD:0.01"
option "display_precision" "EUR:0.01"
option "display_precision" "BTC:0.00000001"
option "inferred_tolerance_default" "USD:0.01"
option "inferred_tolerance_default" "EUR:0.01"
```

### Custom Account Names (Non-English)

```
option "name_assets" "Actif"
option "name_liabilities" "Passif"
option "name_equity" "Capital"
option "name_income" "Revenu"
option "name_expenses" "Dépenses"

; Must come AFTER setting account type names
2024-01-01 open Actif:Banque:Checking
```

### Strict Booking with Rounding

```
option "booking_method" "STRICT"
option "account_rounding" "Equity:Rounding"
option "inferred_tolerance_default" "*:0.005"
```

### Raw Plugin Mode

```
option "plugin_processing_mode" "raw"
option "plugin" "beancount.ops.documents"
option "plugin" "beancount.ops.pad"  
option "plugin" "beancount.ops.balance"
option "plugin" "my.custom.plugin:config"
```

## Future Evolution

From [TODO:18-23](), plans for V3 include:

1. Make `plugin_processing_mode` default to "PEDANTIC" which includes all core validation plugins
2. Convert more core features (documents, balance, pad) into optional plugins
3. Potentially add presets beyond "default" and "raw" (e.g., "PEDANTIC", "AUTO")

**Sources:** [TODO:18-23](), [CHANGES:10-42]()

---

# Page: Examples and Use Cases

# Examples and Use Cases

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.nginx.conf](.nginx.conf)
- [examples/README](examples/README)
- [examples/example.beancount](examples/example.beancount)
- [examples/simple/basic.beancount](examples/simple/basic.beancount)
- [examples/simple/starter.beancount](examples/simple/starter.beancount)
- [examples/vesting/vesting.beancount](examples/vesting/vesting.beancount)

</details>



## Purpose and Scope

This page provides a comprehensive overview of the example Beancount ledger files included in the repository, demonstrating common accounting patterns and real-world use cases. These examples serve as templates for new users and reference implementations for specific accounting scenarios.

For introductory tutorials on Beancount syntax and basic concepts, see [Getting Started](#1.2). For detailed documentation on directive types and their structure, see [Directives and Transactions](#2.4).

---

## Example Files Overview

The Beancount repository includes several example files organized in the `examples/` directory. Each file demonstrates different aspects of double-entry bookkeeping and accounting scenarios.

```mermaid
graph TD
    ExamplesDir["examples/"]
    
    ExamplesDir --> README["README<br/>Documentation"]
    ExamplesDir --> Example["example.beancount<br/>Auto-generated full example"]
    ExamplesDir --> SimpleDir["simple/<br/>Simple examples"]
    ExamplesDir --> TutorialDir["tutorial/<br/>Tutorial outputs"]
    ExamplesDir --> VestingDir["vesting/<br/>RSU tracking"]
    
    SimpleDir --> Starter["starter.beancount<br/>Template for new users"]
    SimpleDir --> Basic["basic.beancount<br/>Basic patterns"]
    
    VestingDir --> VestingFile["vesting.beancount<br/>RSU vesting example"]
```

**Sources:** [examples/README:1-19]()

| File | Purpose | Complexity | Use Case |
|------|---------|------------|----------|
| `simple/starter.beancount` | Initial template for new users | Minimal | Starting your own ledger |
| `simple/basic.beancount` | Common transaction patterns | Basic | Learning by example |
| `example.beancount` | Comprehensive auto-generated example | Full | Reference implementation |
| `vesting/vesting.beancount` | RSU vesting tracking | Specialized | Stock compensation |

**Sources:** [examples/README:1-19](), [examples/simple/starter.beancount:1-372](), [examples/simple/basic.beancount:1-644](), [examples/example.beancount:1-30](), [examples/vesting/vesting.beancount:1-124]()

---

## Starter Template Structure

The `starter.beancount` file provides a well-organized template for beginning your own ledger. It demonstrates the recommended file organization and initial setup patterns.

### File Organization Pattern

```mermaid
graph TB
    Root["starter.beancount"]
    
    Root --> Options["Options Section<br/>title, operating_currency"]
    Root --> General["General Accounts<br/>Equity:Opening-Balances"]
    Root --> Events["Events Section<br/>address, employer, location"]
    Root --> USA["USA Accounts"]
    Root --> Expenses["Expenses Categories"]
    Root --> Daybook["Cash Daybook"]
    
    USA --> BofA["BofA Bank"]
    USA --> Amex["American Express"]
    USA --> Fidelity["Fidelity Investments"]
    USA --> ETrade["E*Trade"]
    USA --> RealEstate["Brick Lane Home"]
    
    BofA --> Checking["Checking<br/>pad + balance"]
    BofA --> Savings["Savings<br/>pad + balance"]
    BofA --> Mortgage["Mortgage<br/>pad + balance"]
```

**Sources:** [examples/simple/starter.beancount:52-372]()

### Initial Account Setup Pattern

The starter template demonstrates the three-step pattern for initializing existing accounts:

1. **Open** the account with a constraint (optional)
2. **Pad** from `Equity:Opening-Balances` at the opening date
3. **Balance** assertion at a known statement date

```
2004-08-01 open Assets:US:BofABank:Checking     USD
2004-08-01 pad  Assets:US:BofABank:Checking  Equity:Opening-Balances
2013-12-22 balance  Assets:US:BofABank:Checking   973.03 USD
```

This pattern is repeated for each account type in [examples/simple/starter.beancount:107-148]().

**Sources:** [examples/simple/starter.beancount:94-148]()

---

## Basic Accounting Patterns

The `basic.beancount` file demonstrates fundamental transaction patterns used in day-to-day accounting.

### Banking Transaction Patterns

```mermaid
graph LR
    subgraph "Checking Account Transactions"
        SalaryDeposit["Salary Deposit<br/>Assets:Checking +<br/>Income:Salary -"]
        ATMWithdraw["ATM Withdrawal<br/>Assets:Checking -<br/>Assets:Cash +<br/>Expenses:Fees +"]
        BankFee["Bank Fees<br/>Assets:Checking -<br/>Expenses:Financial:Fees +"]
        Transfer["Internal Transfer<br/>Assets:Checking -<br/>Assets:Savings +"]
    end
    
    subgraph "Credit Card Transactions"
        Purchase["Purchase<br/>Liabilities:CreditCard -<br/>Expenses:* +"]
        Payment["Payment<br/>Assets:Checking -<br/>Liabilities:CreditCard +"]
    end
```

**Sources:** [examples/simple/basic.beancount:172-187](), [examples/simple/basic.beancount:191-208](), [examples/simple/basic.beancount:341-344]()

### Investment Transaction Patterns

The basic example demonstrates several investment accounting patterns:

| Pattern | Example | Key Features |
|---------|---------|--------------|
| Stock Purchase | Buy AAPL with cost basis | Uses `{cost}` notation, includes commissions |
| Stock Sale | Sell AAPL with gain/loss | Uses `{cost} @ price` notation |
| Dividend | Cash dividend from position | Simple income booking |
| Transfer to Brokerage | Move cash for investment | Internal transfer pattern |

**Example stock purchase:**
```
2008-01-08 * "Buy some Apple Computer"
  Assets:UTrade:Account:AAPL                     30 AAPL {185.40 USD}
  Assets:UTrade:Account
  Expenses:Financial:Commissions                        9.95 USD
```

**Sources:** [examples/simple/basic.beancount:403-407](), [examples/simple/basic.beancount:414-418]()

### Cash Management Pattern

A practical pattern for managing cash where individual transactions aren't tracked:

```mermaid
graph LR
    ATM["ATM Withdrawal<br/>Known amount"] --> Wallet["Assets:Cash"]
    Wallet --> Distribute["Periodic Distribution<br/>~80% Restaurant<br/>~20% Other"]
    Distribute --> Expenses["Expense Categories"]
    Wallet --> Balance["Balance Assertion<br/>Count wallet"]
```

This pattern is demonstrated in [examples/simple/basic.beancount:525-554]() where cash is periodically distributed to estimated expense categories.

**Sources:** [examples/simple/basic.beancount:506-554]()

---

## Auto-Generated Full Example

The `example.beancount` file is generated using the `bean-doctor example` command and provides a comprehensive demonstration of a realistic personal finance ledger spanning multiple years.

### File Structure and Scale

```mermaid
graph TB
    Example["example.beancount<br/>2013-2015, 3456 lines"]
    
    Example --> Options["Options<br/>title, operating_currency"]
    Example --> Commodities["Commodities<br/>USD, VMMXX, VACHR,<br/>VBMPX, ITOT, VHT,<br/>GLD, VEA, RGAGX"]
    Example --> Equity["Equity Accounts<br/>Opening-Balances,<br/>AccountsPayable"]
    Example --> Banking["Banking Section<br/>BofA Checking"]
    Example --> CreditCards["Credit Cards<br/>Chase Slate"]
    Example --> Employment["Employment Income<br/>Hooli salary + benefits"]
    Example --> Investments["Investment Accounts<br/>Vanguard, ETrade"]
    
    Banking --> MonthlyExpenses["Monthly Expenses<br/>Rent, utilities, fees"]
    Banking --> Transfers["Savings Transfers<br/>To investment accounts"]
    
    CreditCards --> Restaurants["Restaurant expenses"]
    CreditCards --> Groceries["Grocery expenses"]
    
    Employment --> Salary["Salary deposits"]
    Employment --> Vacation["Vacation accrual"]
    Employment --> RetirementMatch["401k matching"]
```

**Sources:** [examples/example.beancount:1-70]()

### Account Hierarchy Demonstrated

The example file demonstrates a well-structured account hierarchy:

**Assets:**
- `Assets:US:BofA:Checking` - Primary checking account
- `Assets:US:ETrade:Cash` - Brokerage cash account
- `Assets:US:Vanguard401k:*` - Retirement accounts by fund

**Liabilities:**
- `Liabilities:US:Chase:Slate` - Credit card
- `Liabilities:AccountsPayable` - General payables

**Income:**
- `Income:US:Hooli:Salary` - Employment income
- `Income:US:Hooli:GroupTermLife` - Benefits
- `Income:US:Hooli:Vacation` - PTO accrual

**Expenses:**
- `Expenses:Home:Rent` - Housing
- `Expenses:Home:Electricity` - Utilities
- `Expenses:Food:Restaurant` - Dining
- `Expenses:Financial:Fees` - Bank fees

**Sources:** [examples/example.beancount:71-913]()

### Monthly Recurring Transaction Pattern

The example demonstrates consistent monthly patterns:

```
2013-01-04 * "BANK FEES" "Monthly bank fee"
  Assets:US:BofA:Checking                           -4.00 USD
  Expenses:Financial:Fees                            4.00 USD

2013-01-06 * "RiverBank Properties" "Paying the rent"
  Assets:US:BofA:Checking                        -2400.00 USD
  Expenses:Home:Rent                              2400.00 USD
```

This pattern repeats monthly throughout [examples/example.beancount:84-911]().

**Sources:** [examples/example.beancount:84-194]()

---

## RSU Vesting Use Case

The `vesting.beancount` file demonstrates how to track Restricted Stock Unit (RSU) compensation, a common form of equity compensation in technology companies. This is the most specialized example file.

### RSU Tracking System Architecture

```mermaid
graph TB
    subgraph "Award Tracking"
        AwardCommodity["HOOL.UNVEST Commodity<br/>Represents unvested shares"]
        AwardGrant["Income:US:Hooli:Awards<br/>Initial RSU grant"]
        UnvestedAccount["Assets:US:Hooli:Unvested:*<br/>Per-award tracking accounts"]
    end
    
    subgraph "Vesting Event"
        VestingTrigger["Vesting Date Reached"]
        TaxWithholding["Tax Withholding<br/>Federal, State, SocSec,<br/>Medicare, City, SDI"]
        VestingIncome["Income:US:Hooli:RSU<br/>Taxable income"]
        RefundAccount["Assets:US:Hooli:RSURefund<br/>Rounding accumulation"]
    end
    
    subgraph "Share Conversion"
        ConversionTx["Conversion Transaction"]
        BrokerageAccount["Assets:US:Schwab:HOOL<br/>Actual shares"]
        VestedExpense["Expenses:Hooli:Vested<br/>Track vesting events"]
    end
    
    AwardGrant --> UnvestedAccount
    UnvestedAccount --> VestingTrigger
    VestingTrigger --> TaxWithholding
    VestingTrigger --> VestingIncome
    TaxWithholding --> RefundAccount
    VestingTrigger --> ConversionTx
    ConversionTx --> BrokerageAccount
    ConversionTx --> VestedExpense
    RefundAccount --> BrokerageAccount
```

**Sources:** [examples/vesting/vesting.beancount:1-124]()

### RSU Grant Pattern

When RSUs are granted, they're recorded as unvested shares:

```
2014-04-02 * "Award S0012345"
  Income:US:Hooli:Awards                -1680 HOOL.UNVEST
  Assets:US:Hooli:Unvested:S0012345      1680 HOOL.UNVEST

2014-04-02 open Assets:US:Hooli:Unvested:S0012345
```

Key aspects:
- Uses custom commodity `HOOL.UNVEST` (defined at [examples/vesting/vesting.beancount:7-8]())
- Separate sub-account per award (e.g., `S0012345`)
- Income is negative (credit account)
- Each award gets its own tracking account

**Sources:** [examples/vesting/vesting.beancount:15-27]()

### Vesting Event Pattern

When shares vest, two transactions occur:

**1. Tax withholding transaction:**
```
2015-05-27 * "Vesting Event - S0012345 - HOOL" #award-S0012345 ^392f97dd62d0
  doc: "2015-02-13.hooli.38745783.pdf"
  Income:US:Hooli:RSU                    -4597.95 USD
  Assets:US:Hooli:RSURefund               2458.97 USD
  Expenses:Taxes:TY2015:US:Medicare         66.68 USD
  Expenses:Taxes:TY2015:US:Federal        1149.48 USD
  Expenses:Taxes:TY2015:US:CityNYC         195.42 USD
  Expenses:Taxes:TY2015:US:SDI               0.00 USD
  Expenses:Taxes:TY2015:US:StateNY         442.32 USD
  Expenses:Taxes:TY2015:US:SocSec          285.08 USD
```

**2. Share conversion transaction:**
```
2015-05-25 * "Conversion into shares" ^392f97dd62d0
  Assets:US:Schwab:HOOL                        18 HOOL {131.3700 USD}
  Assets:US:Hooli:RSURefund
  Assets:US:Hooli:Unvested:S0012345           -35 HOOL.UNVEST
  Expenses:Hooli:Vested                        35 HOOL.UNVEST
```

Key aspects:
- Links transactions with `^392f97dd62d0` link
- Tags with `#award-S0012345` for filtering
- Tracks all tax components separately
- Uses refund account for shares sold to cover taxes
- Converts unvested commodity to actual shares

**Sources:** [examples/vesting/vesting.beancount:55-88]()

### RSU Refund Settlement Pattern

The `Assets:US:Hooli:RSURefund` account accumulates fractional share values when shares are sold to cover taxes. This gets settled when the employer issues the payment:

```
2015-06-13 * "HOOLI INC       PAYROLL" ^392f97dd62d0
  doc: "2015-02-13.hooli.38745783.pdf"
  Assets:US:Hooli:RSURefund                -94.31 USD
  Assets:US:Hooli:RSURefund                 -2.88 USD
  Assets:US:BofA:Checking                   97.19 USD

2015-06-14 balance Assets:US:Hooli:RSURefund  0 USD
```

The balance assertion ensures all proceeds are accounted for.

**Sources:** [examples/vesting/vesting.beancount:90-96]()

### Unvested Share Valuation

To track the value of unvested shares on your balance sheet, use price directives:

```
2015-06-02 price HOOL.UNVEST               132.4300 USD.UNVEST
```

Note the special price commodity `USD.UNVEST` to distinguish unvested share valuation from actual share prices.

**Sources:** [examples/vesting/vesting.beancount:109]()

---

## Common Accounting Patterns

### Pad and Balance Pattern

The most fundamental pattern for initializing accounts:

```mermaid
graph LR
    OpenDate["Account Opening Date<br/>Known or estimated"] --> PadDirective["pad Directive<br/>From Equity:Opening-Balances"]
    PadDirective --> BalanceAssertion["balance Directive<br/>At statement date"]
    BalanceAssertion --> OngoingTx["Ongoing Transactions"]
```

**Usage in code:**
```
2004-08-01 open   Assets:US:BofABank:Savings  USD
2004-08-01 pad    Assets:US:BofABank:Savings  Equity:Opening-Balances
2013-12-22 balance  Assets:US:BofABank:Savings  2402.81 USD
```

This pattern appears throughout all example files and is the recommended way to start tracking existing accounts without entering full historical transactions.

**Sources:** [examples/simple/starter.beancount:109-148](), [examples/simple/basic.beancount:150-155]()

### Event Tracking Pattern

Events track metadata changes over time:

```
2008-07-01 event "address" "12345 Brick Lane, New York City, NY 10011, USD"
2011-02-15 event "employer" "Boogle Tech Inc."
2013-12-22 event "location" "New York City, USA"
```

Common event types:
- `address` - Current residence
- `employer` - Current employer
- `location` - Current location (useful for expense categorization)

**Sources:** [examples/simple/starter.beancount:71-87]()

### Tag-Based Filtering Pattern

Use `pushtag`/`poptag` to mark transaction groups:

```
pushtag #ski-trip

2008-01-27 * "SUNONO" "fill'er up"
  Expenses:Car:Gas            40 USD
  Assets:Cash

2008-01-27 * "SKII" "Lift tickets"
  Expenses:Sports        120 USD
  Assets:Cash

poptag #ski-trip
```

All transactions between `pushtag` and `poptag` inherit the tag, allowing you to query expenses for specific trips or projects.

**Sources:** [examples/simple/basic.beancount:587-609]()

### Accounts Receivable Pattern

Track money owed to you:

```
2008-03-26 * "Bought an iPhone to Gilbert (had to use ATM)"
  Assets:AccountsReceivable                      431.92 USD
  Expenses:Financial:Fees                          3.00 USD
  Assets:Cash                           -434.92 USD

2008-04-02 * "Gilbert paid back for iPhone"
  Assets:Cash                            440.00 CAD
  Assets:AccountsReceivable                     -431.92 USD
  Assets:Cash
```

The A/R account tracks outstanding amounts. Note the currency exchange in the payback.

**Sources:** [examples/simple/basic.beancount:245-256]()

### Investment Account with Cost Basis

Pattern for tracking investment positions with tax implications:

```
; Open specific accounts per commodity
2011-03-15 open   Assets:US:ETrade:Investment:HOOL  HOOL
2011-03-15 open   Assets:US:ETrade:Investment:Cash  USD

; Purchase with cost basis
2013-02-03 * "Bought some stock"
  Assets:US:ETrade:Investment:HOOL         8 HOOL {701.20 USD}
  Expenses:Financial:Commissions         7.95 USD
  Assets:US:ETrade:Investment:Cash

; Balance assertions
2013-12-22 balance  Assets:US:ETrade:Investment:HOOL  12 HOOL
2013-12-22 price  HOOL   1101.02 USD
```

The `{cost}` notation preserves the book value for capital gains calculations. Separate accounts per commodity improve clarity.

**Sources:** [examples/simple/starter.beancount:196-243]()

### Mortgage Payment Pattern

Splitting payments between principal and interest:

```
2008-01-12 * "MORTGAGE PAYMENT"
  Assets:BestBank:Savings                                             -464.46 USD
  Liabilities:BestBank:Mortgage:Loan                                           171.01 USD
  Expenses:Home:Monthly:Loan-Interest
```

The payment reduces both the asset (savings) and liability (mortgage). The difference is booked to interest expense through interpolation.

**Sources:** [examples/simple/basic.beancount:303-332]()

---

## Example File Generation

The comprehensive `example.beancount` file is generated using the `bean-doctor` command:

```bash
bean-doctor example
```

This command generates a realistic multi-year ledger with:
- Multiple account types (checking, savings, credit cards, investments)
- Regular recurring transactions (salary, rent, utilities)
- Various expense categories
- Investment transactions with multiple commodities
- Balance assertions throughout

The generation logic can be found in the `beancount.scripts.doctor` module.

**Sources:** [examples/README:7-8]()

---

## Using Examples as Templates

### For New Users

1. **Start with `starter.beancount`**: Copy and modify for your account structure
2. **Reference `basic.beancount`**: See transaction patterns for common scenarios  
3. **Study `example.beancount`**: Understand a complete multi-year ledger

### For Specific Use Cases

| Use Case | Reference File | Key Sections |
|----------|---------------|--------------|
| Initial setup | `starter.beancount` | Lines 52-148 |
| Banking transactions | `basic.beancount` | Lines 141-299 |
| Investment tracking | `basic.beancount` | Lines 371-441 |
| Credit card management | `basic.beancount` | Lines 335-368 |
| RSU compensation | `vesting.beancount` | Entire file |
| Cash management | `basic.beancount` | Lines 506-644 |
| Multi-currency | `basic.beancount` | Lines 245-256 |

### Customization Steps

1. **Copy the template**:
   ```bash
   cp examples/simple/starter.beancount myfinances.beancount
   ```

2. **Update options**: Set your title and operating currencies at the top
3. **Modify account names**: Change institution names and account structure
4. **Set opening dates**: Use your actual account opening dates
5. **Update pad dates**: Set to just before your first known statement
6. **Add balance assertions**: Use your most recent statement balances
7. **Delete unused accounts**: Remove commented expense accounts you don't need

**Sources:** [examples/simple/starter.beancount:1-372](), [examples/README:1-19]()

---

# Page: Developer Guide

# Developer Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/install.yaml](.github/workflows/install.yaml)
- [.github/workflows/linting.yaml](.github/workflows/linting.yaml)
- [.github/workflows/tests.yaml](.github/workflows/tests.yaml)
- [.github/workflows/wheels.yaml](.github/workflows/wheels.yaml)
- [beancount/core/account_test.py](beancount/core/account_test.py)
- [beancount/ops/documents_test.py](beancount/ops/documents_test.py)
- [beancount/ops/pad_test.py](beancount/ops/pad_test.py)
- [beancount/ops/validation_test.py](beancount/ops/validation_test.py)
- [beancount/parser/parser_test.py](beancount/parser/parser_test.py)
- [beancount/scripts/format.py](beancount/scripts/format.py)
- [beancount/scripts/format_test.py](beancount/scripts/format_test.py)
- [beancount/tools/treeify_test.py](beancount/tools/treeify_test.py)
- [beancount/utils/encryption.py](beancount/utils/encryption.py)
- [beancount/utils/encryption_test.py](beancount/utils/encryption_test.py)
- [beancount/utils/file_utils.py](beancount/utils/file_utils.py)
- [beancount/utils/file_utils_test.py](beancount/utils/file_utils_test.py)
- [beancount/utils/test_utils.py](beancount/utils/test_utils.py)
- [beancount/utils/test_utils_test.py](beancount/utils/test_utils_test.py)
- [experiments/docs/framedocs.py](experiments/docs/framedocs.py)

</details>



## Purpose and Scope

This document provides essential information for developers who want to contribute to Beancount or build it from source. It covers development environment setup, testing practices, code quality standards, and the CI/CD infrastructure. For detailed information about specific testing utilities and fixtures, see [Testing Infrastructure](#11.1). For comprehensive build system and CI/CD configuration details, see [Build System and CI/CD](#11.2). For information about future development plans and contribution opportunities, see [Future Development and Roadmap](#11.3).

---

## Development Environment Setup

### Python Version Requirements

Beancount supports Python 3.9 through 3.14. The CI system tests against all these versions to ensure compatibility.

| Python Version | Status |
|---------------|--------|
| 3.9 | Minimum supported version |
| 3.10 - 3.13 | Fully supported |
| 3.14 | Supported (including prereleases) |

### Required Build Dependencies

Building Beancount from source requires:

1. **Python build tools**: `meson-python`, `ninja`, `pytest`
2. **Parser generation tools**: Bison and Flex
3. **C compiler**: Platform-dependent (MSVC on Windows, GCC/Clang on Unix)

Platform-specific setup is handled automatically by the CI workflows but requires manual configuration for local development:

**Windows**: Install MSYS2 and add `C:\msys64\usr\bin` to PATH. Install Bison and Flex via `pacman --noconfirm -S bison flex`.

**macOS**: Install Bison via Homebrew (`brew install bison`) and add `/opt/homebrew/opt/bison/bin` to PATH.

**Linux**: Bison and Flex must be compiled from source on older distributions. Modern distributions typically have suitable versions in their package managers.

### Building from Source

```bash
# Install build dependencies
python -m pip install meson-python ninja pytest

# Build in editable mode with tests enabled
python -m pip install -v --no-build-isolation \
  -Cbuild-dir=build \
  -Csetup-args=-Dtests=enabled \
  -e .

# Run Python tests
pytest beancount

# Run native C tests
meson test -C build/
```

**Sources**: [.github/workflows/tests.yaml:45-49](), [.github/workflows/install.yaml:16-21]()

---

## Testing Framework

### Test Organization

Beancount uses pytest as its primary test runner. Test files follow the naming convention `*_test.py` and are distributed throughout the codebase alongside the modules they test.

```mermaid
graph TB
    subgraph "Test Execution"
        pytest["pytest<br/>Test Runner"]
        testutils["test_utils.py<br/>Testing Utilities"]
        mesontest["meson test<br/>Native Tests"]
    end
    
    subgraph "Test Types"
        unittests["Unit Tests<br/>*_test.py files"]
        doctests["Docstring Tests<br/>@parse_doc decorator"]
        nativetests["C Extension Tests<br/>Native test suite"]
    end
    
    subgraph "Test Utilities"
        tempdir["tempdir()<br/>Temporary directories"]
        docfile["@docfile<br/>File-based tests"]
        capture["capture()<br/>Output capture"]
        assertlines["assertLines()<br/>Custom assertions"]
    end
    
    pytest --> unittests
    pytest --> doctests
    testutils --> tempdir
    testutils --> docfile
    testutils --> capture
    testutils --> assertlines
    unittests --> testutils
    doctests --> testutils
    mesontest --> nativetests
```

**Test Execution Flow**

**Sources**: [beancount/utils/test_utils.py:1-437](), [.github/workflows/tests.yaml:45-49]()

### Key Testing Utilities

The `test_utils.py` module provides essential testing infrastructure:

| Utility | Purpose | Usage Example |
|---------|---------|---------------|
| `tempdir()` | Create temporary directories | Context manager for temporary file operations |
| `@docfile` | Write docstring to temp file | Decorator for file-based tests |
| `capture()` | Capture stdout/stderr | Context manager for output testing |
| `TestCase.assertLines()` | Compare text ignoring whitespace | Custom assertion for formatted output |
| `create_temporary_files()` | Setup test file hierarchies | Initialize complex test directory structures |
| `find_repository_root()` | Locate project root | Helper for path resolution in tests |

**Sources**: [beancount/utils/test_utils.py:84-223]()

### Running Tests Locally

```bash
# Run all Python tests
pytest beancount

# Run specific test file
pytest beancount/parser/parser_test.py

# Run tests with verbose output
pytest -v beancount

# Run C extension tests
meson test -C build/
```

For comprehensive testing infrastructure details, including custom test fixtures and assertion helpers, see [Testing Infrastructure](#11.1).

**Sources**: [.github/workflows/tests.yaml:47-49]()

---

## Code Quality Standards

### Linting with ruff

Beancount uses `ruff` for fast Python linting. The linting configuration enforces code style consistency across the codebase.

```bash
# Install ruff
pip install ruff

# Run linter
make lint
```

### Type Checking with mypy

Static type checking is performed using `mypy` to catch type errors before runtime:

```bash
# Install mypy and type stubs
uv pip install -r ./pyproject.toml --extra types --system

# Run type checker
uv run --with mypy --with types-python-dateutil --with types-regex mypy .
```

```mermaid
graph LR
    subgraph "Code Quality Pipeline"
        code["Source Code<br/>*.py files"]
        ruff["ruff<br/>Linting"]
        mypy["mypy<br/>Type Checking"]
        ci["GitHub Actions<br/>linting.yaml"]
    end
    
    code --> ruff
    code --> mypy
    ruff --> ci
    mypy --> ci
    
    subgraph "Quality Checks"
        style["Code Style"]
        types["Type Safety"]
        imports["Import Order"]
    end
    
    ruff -.enforces.-> style
    ruff -.enforces.-> imports
    mypy -.enforces.-> types
```

**Code Quality Enforcement**

**Sources**: [.github/workflows/linting.yaml:1-32]()

### Code Style Guidelines

- **Formatting**: The `bean-format` tool automatically aligns Beancount ledger files but is not used for Python code formatting
- **Line length**: Follow PEP 8 guidelines as enforced by ruff
- **Imports**: Standard library, third-party, and local imports should be organized properly
- **Type hints**: New code should include type annotations where appropriate

**Sources**: [beancount/scripts/format.py:1-249]()

---

## CI/CD Infrastructure

### GitHub Actions Workflows

Beancount uses four main GitHub Actions workflows to ensure code quality and automate releases:

```mermaid
graph TB
    subgraph "Trigger Events"
        push["git push"]
        pr["Pull Request"]
        tag["Tag Push<br/>X.Y.Z"]
        manual["workflow_dispatch"]
    end
    
    subgraph "Workflows"
        tests["tests.yaml<br/>Multi-platform Testing"]
        lint["linting.yaml<br/>Code Quality"]
        wheels["wheels.yaml<br/>Build Wheels"]
        install["install.yaml<br/>Installation Tests"]
    end
    
    subgraph "Test Matrix"
        os["3 OS<br/>Ubuntu/Windows/macOS"]
        python["6 Python versions<br/>3.9-3.14"]
        matrix["18 combinations"]
    end
    
    subgraph "Outputs"
        testresults["Test Results"]
        artifacts["Build Artifacts<br/>*.whl, *.tar.gz"]
        pypi["PyPI<br/>Published Package"]
    end
    
    push --> tests
    push --> lint
    pr --> tests
    pr --> lint
    tag --> wheels
    manual --> wheels
    
    tests --> os
    tests --> python
    os --> matrix
    python --> matrix
    matrix --> testresults
    
    lint --> testresults
    wheels --> artifacts
    artifacts --> pypi
    install --> testresults
```

**CI/CD Pipeline Architecture**

**Sources**: [.github/workflows/tests.yaml:1-50](), [.github/workflows/wheels.yaml:1-110](), [.github/workflows/linting.yaml:1-32](), [.github/workflows/install.yaml:1-38]()

### Testing Workflow (`tests.yaml`)

The main testing workflow runs on every push and pull request, testing across:

- **Operating Systems**: Ubuntu, Windows, macOS
- **Python Versions**: 3.9, 3.10, 3.11, 3.12, 3.13, 3.14
- **Total Combinations**: 18 platform/version combinations

Platform-specific setup steps ensure Bison and Flex are available:

| Platform | Setup Method | Key Steps |
|----------|--------------|-----------|
| Ubuntu | Native packages | Pre-installed in GitHub runners |
| Windows | MSYS2 + pacman | Add `C:\msys64\usr\bin` to PATH, install via pacman |
| macOS | Homebrew | Install Bison, add `/opt/homebrew/opt/bison/bin` to PATH |

**Sources**: [.github/workflows/tests.yaml:8-50]()

### Wheel Building Workflow (`wheels.yaml`)

The wheel building workflow uses `cibuildwheel` to create platform-specific binary distributions:

- **Trigger**: Tag pushes matching `X.Y.Z` pattern
- **Architectures**: x86_64, aarch64 (Linux), x86_64, arm64 (macOS), AMD64, x86, ARM64 (Windows)
- **Workflow Steps**:
  1. Build wheels for each platform/architecture combination
  2. Build source distribution (sdist)
  3. Upload artifacts
  4. Publish to PyPI (on tag push only)

**Sources**: [.github/workflows/wheels.yaml:14-109]()

### Linting Workflow (`linting.yaml`)

Runs on every push and pull request to enforce code quality:

- **ruff**: Fast Python linter for style and import checks
- **mypy**: Static type checker with comprehensive type stub support

**Sources**: [.github/workflows/linting.yaml:8-31]()

### Installation Testing Workflow (`install.yaml`)

Validates that Beancount can be installed correctly:

- **From source**: Direct `pip install .`
- **From sdist**: Build sdist then install from tarball
- **Verification**: Test that command-line tools (`bean-check`, `bean-doctor`, `bean-example`, `bean-format`) are available

**Sources**: [.github/workflows/install.yaml:8-37]()

For detailed CI/CD configuration and wheel building specifics, see [Build System and CI/CD](#11.2).

---

## Build System Architecture

Beancount uses Meson as its build system, which coordinates:

1. **C Extension Compilation**: The parser is implemented in C using Flex/Bison
2. **Python Package Building**: Standard Python package structure with editable installs
3. **Test Execution**: Both Python (pytest) and native (Meson test) test suites

```mermaid
graph TB
    subgraph "Source Files"
        lexer["lexer.l<br/>Flex Lexer"]
        grammar["grammar.y<br/>Bison Grammar"]
        csource["*.c<br/>C Implementation"]
        pysource["*.py<br/>Python Source"]
    end
    
    subgraph "Build Tools"
        flex["Flex"]
        bison["Bison"]
        meson["Meson"]
        ninja["Ninja"]
        compiler["C Compiler<br/>MSVC/GCC/Clang"]
    end
    
    subgraph "Build Outputs"
        lexerc["lex.yy.c"]
        parserc["grammar.tab.c"]
        extension["_parser.so/.pyd<br/>C Extension"]
        package["beancount<br/>Python Package"]
    end
    
    lexer --> flex
    grammar --> bison
    flex --> lexerc
    bison --> parserc
    lexerc --> compiler
    parserc --> compiler
    csource --> compiler
    
    meson --> ninja
    ninja --> compiler
    compiler --> extension
    
    pysource --> package
    extension --> package
```

**Build System Data Flow**

**Sources**: [.github/workflows/tests.yaml:45-46](), [.github/workflows/wheels.yaml:59-73]()

### Key Build Commands

```bash
# Configure and build
python -m pip install -v --no-build-isolation \
  -Cbuild-dir=build \
  -Csetup-args=-Dtests=enabled \
  -e .

# Run tests through Meson
meson test -C build/
```

For comprehensive build system documentation, including Meson configuration and platform-specific setup, see [Build System and CI/CD](#11.2).

**Sources**: [.github/workflows/tests.yaml:46]()

---

## Contributing Guidelines

### Contribution Process

1. **Fork and Clone**: Fork the repository and create a feature branch
2. **Develop**: Write code following the style guidelines
3. **Test**: Ensure all tests pass locally using pytest
4. **Lint**: Run ruff and mypy to check code quality
5. **Submit PR**: Create a pull request with a clear description

### Test Requirements

All new features and bug fixes should include tests:

- **Unit tests**: For individual functions and classes
- **Integration tests**: For interactions between components
- **Documentation tests**: Using `@parse_doc` decorator for Beancount syntax examples

Example test using `test_utils`:

```python
from beancount.utils import test_utils
from beancount.parser import parser

class TestMyFeature(test_utils.TestCase):
    @test_utils.docfile
    def test_new_feature(self, filename):
        """
        2024-01-01 open Assets:Test
        """
        entries, errors, _ = parser.parse_file(filename)
        self.assertFalse(errors)
        self.assertEqual(1, len(entries))
```

**Sources**: [beancount/utils/test_utils.py:192-223](), [beancount/parser/parser_test.py:42-71]()

### Documentation Requirements

- **Docstrings**: All public functions and classes must have docstrings
- **Type hints**: New code should include type annotations
- **Comments**: Complex logic should be explained with inline comments

### Pull Request Guidelines

- **Clear description**: Explain what the change does and why
- **Issue reference**: Link to relevant GitHub issues
- **Test evidence**: Describe what tests were added or modified
- **Breaking changes**: Clearly document any API changes

For information about ongoing development priorities and contribution opportunities, see [Future Development and Roadmap](#11.3).

---

## Development Workflow Diagram

```mermaid
graph TB
    subgraph "Local Development"
        clone["Clone Repository"]
        branch["Create Branch"]
        develop["Write Code"]
        localtest["Run Tests Locally<br/>pytest beancount"]
        locallint["Run Linters<br/>ruff, mypy"]
    end
    
    subgraph "Pull Request"
        commit["Commit Changes"]
        push["Push to Fork"]
        pr["Create PR"]
    end
    
    subgraph "CI Validation"
        citests["tests.yaml<br/>18 platform/version combos"]
        cilint["linting.yaml<br/>ruff + mypy"]
        ciinstall["install.yaml<br/>Installation tests"]
    end
    
    subgraph "Review and Merge"
        review["Code Review"]
        merge["Merge to Main"]
        release["Tag Release<br/>X.Y.Z"]
    end
    
    subgraph "Release"
        buildwheels["wheels.yaml<br/>Build Distributions"]
        publishpypi["Publish to PyPI"]
    end
    
    clone --> branch
    branch --> develop
    develop --> localtest
    localtest --> locallint
    locallint --> commit
    commit --> push
    push --> pr
    
    pr --> citests
    pr --> cilint
    pr --> ciinstall
    
    citests --> review
    cilint --> review
    ciinstall --> review
    
    review --> merge
    merge --> release
    release --> buildwheels
    buildwheels --> publishpypi
```

**Complete Development and Release Workflow**

**Sources**: [.github/workflows/tests.yaml:1-50](), [.github/workflows/wheels.yaml:1-110](), [.github/workflows/linting.yaml:1-32]()

---

## Key Testing Patterns

### File-Based Tests with `@docfile`

The `@docfile` decorator writes the test function's docstring to a temporary file, useful for testing file parsing:

```python
@test_utils.docfile
def test_parse_ledger(self, filename):
    """
    2024-01-01 open Assets:Cash
    
    2024-01-15 * "Test transaction"
      Assets:Cash    100.00 USD
      Income:Test   -100.00 USD
    """
    entries, errors, _ = parser.parse_file(filename)
    # assertions here
```

**Sources**: [beancount/utils/test_utils.py:192-223](), [beancount/scripts/format_test.py:12-56]()

### Temporary Directory Management

The `tempdir()` context manager automatically creates and cleans up temporary directories:

```python
with test_utils.tempdir() as tmpdir:
    test_file = path.join(tmpdir, "test.beancount")
    # Use tmpdir for test operations
    # Automatically deleted on exit
```

**Sources**: [beancount/utils/test_utils.py:98-115]()

### Output Capture

The `capture()` utility captures stdout/stderr for testing command-line tools:

```python
with test_utils.capture() as output:
    print("Test output")
self.assertEqual("Test output\n", output.getvalue())
```

**Sources**: [beancount/utils/test_utils.py:144-158]()

### Complex File Hierarchies

The `create_temporary_files()` function sets up entire directory structures from a dictionary:

```python
test_utils.create_temporary_files(
    tmpdir,
    {
        "main.beancount": """
            include "sub/included.beancount"
            2024-01-01 open Assets:Cash
        """,
        "sub/included.beancount": """
            2024-01-01 open Income:Test
        """
    }
)
```

**Sources**: [beancount/utils/test_utils.py:117-141](), [beancount/utils/test_utils_test.py:25-62]()

For comprehensive documentation of all testing utilities and best practices, see [Testing Infrastructure](#11.1).

---

## Related Documentation

- **[Testing Infrastructure](#11.1)**: Detailed documentation of test_utils.py, pytest configuration, test fixtures, and testing best practices
- **[Build System and CI/CD](#11.2)**: In-depth coverage of Meson build configuration, Bison/Flex integration, GitHub Actions workflows, and wheel building
- **[Future Development and Roadmap](#11.3)**: Planned features, migration plans, C++ rewrite considerations, and areas where contributions are needed

---

# Page: Testing Infrastructure

# Testing Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [beancount/core/account_test.py](beancount/core/account_test.py)
- [beancount/ops/documents_test.py](beancount/ops/documents_test.py)
- [beancount/ops/pad_test.py](beancount/ops/pad_test.py)
- [beancount/ops/validation_test.py](beancount/ops/validation_test.py)
- [beancount/parser/parser_test.py](beancount/parser/parser_test.py)
- [beancount/parser/printer.py](beancount/parser/printer.py)
- [beancount/parser/printer_test.py](beancount/parser/printer_test.py)
- [beancount/parser/version.py](beancount/parser/version.py)
- [beancount/parser/version_test.py](beancount/parser/version_test.py)
- [beancount/scripts/deps.py](beancount/scripts/deps.py)
- [beancount/scripts/example.py](beancount/scripts/example.py)
- [beancount/scripts/example_test.py](beancount/scripts/example_test.py)
- [beancount/scripts/format.py](beancount/scripts/format.py)
- [beancount/scripts/format_test.py](beancount/scripts/format_test.py)
- [beancount/tools/treeify_test.py](beancount/tools/treeify_test.py)
- [beancount/utils/encryption.py](beancount/utils/encryption.py)
- [beancount/utils/encryption_test.py](beancount/utils/encryption_test.py)
- [beancount/utils/file_utils.py](beancount/utils/file_utils.py)
- [beancount/utils/file_utils_test.py](beancount/utils/file_utils_test.py)
- [beancount/utils/misc_utils.py](beancount/utils/misc_utils.py)
- [beancount/utils/misc_utils_test.py](beancount/utils/misc_utils_test.py)
- [beancount/utils/test_utils.py](beancount/utils/test_utils.py)
- [beancount/utils/test_utils_test.py](beancount/utils/test_utils_test.py)

</details>



This document describes the testing infrastructure used in Beancount, including the test utilities, patterns, and continuous integration setup. The testing framework enables thorough validation of Beancount's functionality across different operating systems and Python versions.

## Overview of Testing Framework

Beancount's testing infrastructure is built on Python's unittest framework with additional custom utilities to facilitate testing of financial data processing. Tests are organized alongside the code they test, following the standard pattern of `module.py` paired with `module_test.py`.

```mermaid
flowchart TD
    subgraph "Testing Framework Architecture"
        unittest["Python unittest Framework"]
        testutils["Beancount Test Utilities"]
        pytest["pytest Runner"]
        gha["GitHub Actions CI"]
        
        unittest --> testutils
        testutils --> pytest
        pytest --> gha
    end
```

Sources: [beancount/utils/test_utils.py:25-435](), [.github/workflows/tests.yaml:1-49]()

## Test Organization

Tests are distributed throughout the codebase, with each module having a corresponding test file. This organization promotes maintainability and ensures test coverage across all components.

```mermaid
flowchart LR
    subgraph "Test Organization"
        direction TB
        module["Module (e.g., parser.py)"]
        test["Test File (e.g., parser_test.py)"]
        module --- test
    end
```

Sources: [beancount/parser/parser_test.py:1-376](), [beancount/core/account_test.py:1-180]()

## Core Test Utilities

Beancount provides extensive test utilities in `test_utils.py` to support various testing needs. These utilities include temporary file management, output capturing, and specialized assertion methods.

### Temporary File and Directory Management

These utilities help manage temporary files and directories during tests, ensuring proper cleanup after each test.

```mermaid
classDiagram
    class tempdir {
        <<contextmanager>>
        +Creates temporary directory
        +Cleans up after test
    }
    
    class temp_file {
        <<contextmanager>>
        +Creates temporary file
        +Cleans up after test
    }
    
    class TmpFilesTestBase {
        +TEST_DOCUMENTS: list
        +setUp()
        +tearDown()
        +create_file_hierarchy()
    }
    
    class TestTempdirMixin {
        +setUp()
        +tearDown()
    }
    
    unittest.TestCase <|-- TmpFilesTestBase
    unittest.TestCase <|-- TestTempdirMixin
```

Sources: [beancount/utils/test_utils.py:84-307]()

### Capture and Assertion Utilities

These utilities help test output and assertions, particularly useful for testing command-line tools and expected output.

```mermaid
classDiagram
    class capture {
        <<contextmanager>>
        +Captures stdout/stderr
        +Returns StringIO object
    }
    
    class patch {
        <<contextmanager>>
        +Patches object attributes
        +Restores after test
    }
    
    class TestCase {
        +assertLines()
        +assertOutput()
    }
    
    class ClickTestCase {
        +run_with_args()
    }
    
    unittest.TestCase <|-- TestCase
    TestCase <|-- ClickTestCase
```

Sources: [beancount/utils/test_utils.py:144-352](), [beancount/utils/test_utils_test.py:96-132]()

## Specialized Testing Patterns

### Document-Based Testing

Beancount uses document-based testing extensively, where test data is embedded in docstrings. The `docfile` decorator extracts this data and provides it to test methods.

```mermaid
sequenceDiagram
    participant Test
    participant docfile as "docfile Decorator"
    participant TestFunction as "Test Function"
    participant TempFile as "Temporary File"
    
    Test->>docfile: Call decorated function
    docfile->>docfile: Extract docstring
    docfile->>TempFile: Write content to file
    docfile->>TestFunction: Call with file path
    TestFunction->>Test: Return result
    docfile->>TempFile: Clean up file
```

Sources: [beancount/utils/test_utils.py:192-234](), [beancount/utils/test_utils_test.py:71-84]()

### Loader-Based Testing

A common pattern in Beancount tests is using the loader to parse test input:

```mermaid
sequenceDiagram
    participant Test
    participant LoaderDecorator as "load_doc Decorator"
    participant Parser
    participant TestFunction
    
    Test->>LoaderDecorator: Call decorated function
    LoaderDecorator->>Parser: Parse docstring content
    Parser->>LoaderDecorator: Return entries, errors, options
    LoaderDecorator->>TestFunction: Call with parsed data
    TestFunction->>Test: Return result
```

Sources: [beancount/loader_test.py:156-213](), [beancount/parser/parser_test.py:42-70]()

## GitHub Actions CI Integration

Beancount uses GitHub Actions for continuous integration, testing across multiple operating systems and Python versions.

### CI Workflow

```mermaid
flowchart TD
    push["Push or Pull Request"]
    setup["Setup Python Environment"]
    installDeps["Install Dependencies"]
    runTests["Run Tests"]
    checkResults["Check Results"]
    
    push --> setup
    setup --> installDeps
    installDeps --> runTests
    runTests --> checkResults
    
    subgraph "Matrix"
        direction LR
        os["OS: Ubuntu, Windows, macOS"]
        python["Python: 3.9-3.13"]
    end
    
    Matrix --> setup
```

The test workflow runs tests on multiple platforms (Ubuntu, Windows, macOS) with different Python versions (3.9, 3.10, 3.11, 3.12, 3.13).

Sources: [.github/workflows/tests.yaml:1-49]()

### Platform-Specific Setup

Platform-specific setup steps ensure that required tools like bison and flex are installed before running tests:

| Platform | Setup Steps |
|----------|-------------|
| Windows  | Install bison and flex via pacman, setup msdevshell |
| macOS    | Install bison via brew, add to PATH |
| Ubuntu   | (Uses pre-installed tools) |

Sources: [.github/workflows/tests.yaml:30-42]()

## Writing Tests for Beancount

### Common Test Base Classes

The test utilities provide several base classes for different testing needs:

```mermaid
classDiagram
    class unittest.TestCase {
        +Standard unittest methods
    }
    
    class TestCase {
        +assertLines()
        +assertOutput()
    }
    
    class TestTempdirMixin {
        +setUp() with tempdir
        +tearDown() with cleanup
    }
    
    class TmpFilesTestBase {
        +setUp() with file hierarchy
        +tearDown() with cleanup
    }
    
    unittest.TestCase <|-- TestCase
    unittest.TestCase <|-- TmpFilesTestBase
    unittest.TestCase <|-- TestTempdirMixin
```

Sources: [beancount/utils/test_utils.py:251-307](), [beancount/utils/test_utils.py:309-352]()

### Testing Patterns and Helpers

Beancount includes several helper functions for common testing patterns:

| Helper | Purpose |
|--------|---------|
| `nottest` | Mark a function not to be discovered as a test |
| `skipIfRaises` | Skip test if an exception is raised |
| `find_repository_root` | Find the root of the repository |
| `subprocess_env` | Get environment for running subprocesses |
| `record` | Record function calls and return values |

Sources: [beancount/utils/test_utils.py:27-435]()

### Example: Testing Document Processing

When testing document processing in Beancount, the `TmpFilesTestBase` provides a convenient way to set up test documents:

```mermaid
sequenceDiagram
    participant Test
    participant TmpFilesTestBase
    participant DocumentFinder
    
    Test->>TmpFilesTestBase: setUp()
    TmpFilesTestBase->>Test: tempdir, root with test files
    Test->>DocumentFinder: find_documents(root, ...)
    DocumentFinder->>Test: entries, errors
    Test->>Test: Assert expected results
```

Sources: [beancount/ops/documents_test.py:21-183]()

## Integration with Other Tools

Besides unittest, Beancount's testing infrastructure also integrates with:

1. **pytest** - Used for running tests in CI
2. **ruff** - For linting (separate workflow)
3. **mypy** - For type checking (separate workflow)

```mermaid
flowchart LR
    subgraph "Quality Assurance Tools"
        unittest["unittest (Test Framework)"]
        pytest["pytest (Test Runner)"]
        ruff["ruff (Linter)"]
        mypy["mypy (Type Checker)"]
    end
    
    unittest --- pytest
    pytest --- GitHub["GitHub Actions CI"]
    ruff --- GitHub
    mypy --- GitHub
```

Sources: [.github/workflows/tests.yaml:45-47](), [.github/workflows/linting.yaml:1-32]()

## Conclusion

Beancount's testing infrastructure provides a robust framework for ensuring code quality and correctness. The combination of Python's unittest framework, custom test utilities, and comprehensive CI workflows enables thorough testing across multiple platforms and Python versions.

When contributing to Beancount, you should:

1. Write tests for new functionality
2. Use appropriate test base classes and utilities
3. Follow existing patterns for docstring-based tests
4. Ensure tests pass across all supported platforms and Python versions

---

# Page: Build System and CI/CD

# Build System and CI/CD

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/install.yaml](.github/workflows/install.yaml)
- [.github/workflows/linting.yaml](.github/workflows/linting.yaml)
- [.github/workflows/tests.yaml](.github/workflows/tests.yaml)
- [.github/workflows/wheels.yaml](.github/workflows/wheels.yaml)
- [beancount/core/amount_test.py](beancount/core/amount_test.py)
- [beancount/ops/summarize_test.py](beancount/ops/summarize_test.py)
- [experiments/docs/framedocs.py](experiments/docs/framedocs.py)
- [meson.build](meson.build)
- [meson.options](meson.options)
- [tools/generate_unicode_category_regexps.py](tools/generate_unicode_category_regexps.py)

</details>



This document describes Beancount's build infrastructure and continuous integration/deployment pipeline. The build system uses Meson to compile the C-based parser extension and install Python sources. The CI/CD pipeline runs on GitHub Actions, performing multi-platform testing, linting, wheel building, and automated PyPI publishing.

For information about the testing utilities and test fixtures, see [Testing Infrastructure](#11.1). For details on the parser implementation itself, see [Lexer and Grammar](#3.1).

---

## Build System Architecture

Beancount uses the **Meson build system** with Ninja as the backend. The build process involves generating C source files from Flex/Bison grammar definitions, compiling a Python C extension module, and installing Python source files.

### Meson Build Configuration

The primary build configuration is defined in `meson.build`, which orchestrates:

1. **Parser source generation** from `lexer.l` and `grammar.y`
2. **C extension compilation** into `_parser` module
3. **Python source installation** across the package hierarchy
4. **Optional native test compilation** when tests are enabled

**Build Configuration Flow**

```mermaid
graph TB
    subgraph "Build Inputs"
        LexerL["lexer.l<br/>(Flex grammar)"]
        GrammarY["grammar.y<br/>(Bison grammar)"]
        CSource["C sources<br/>decimal.c, parser.c, tokens.c"]
        PySource["Python sources<br/>*.py files"]
    end
    
    subgraph "Generator Phase"
        Flex["flex generator<br/>find_program('flex')"]
        Bison["bison generator<br/>find_program('bison')"]
        HashSrc["hashsrc.py<br/>PARSER_SOURCE_HASH"]
        
        LexerL --> Flex
        GrammarY --> Bison
        Flex --> LexerC["lexer.c + lexer.h"]
        Bison --> GrammarC["grammar.c + grammar.h"]
    end
    
    subgraph "Compilation Phase"
        ExtMod["py.extension_module('_parser')"]
        LexerC --> ExtMod
        GrammarC --> ExtMod
        CSource --> ExtMod
        ExtMod --> ParserSO["_parser.so<br/>(C extension)"]
    end
    
    subgraph "Installation Phase"
        InstallSrc["py.install_sources()"]
        PySource --> InstallSrc
        ParserSO --> InstallSrc
        InstallSrc --> SitePackages["site-packages/beancount/"]
    end
    
    HashSrc --> ExtMod
    
    style ExtMod fill:#f9f9f9
    style Flex fill:#f0f0f0
    style Bison fill:#f0f0f0
```

Sources: [meson.build:1-278]()

### Parser Generation

The build system uses **generator objects** to invoke Flex and Bison on grammar files:

| Tool | Version Required | Input File | Output Files | Purpose |
|------|-----------------|------------|--------------|---------|
| Bison | ≥ 3.8.0 | `grammar.y` | `grammar.c`, `grammar.h` | Parser generation from grammar rules |
| Flex | ≥ 2.6.4 | `lexer.l` | `lexer.c`, `lexer.h` | Lexical scanner generation |

The Flex generator is configured at [meson.build:215-219]():
```
flex_gen = generator(
    flex,
    output: ['@BASENAME@.c', '@BASENAME@.h'],
    arguments: ['--outfile=@OUTPUT0@', '--header-file=@OUTPUT1@', '@INPUT@']
)
```

The Bison generator is configured at [meson.build:226-230]():
```
bison_gen = generator(
    bison,
    output: ['@BASENAME@.c', '@BASENAME@.h'],
    arguments: ['--report=itemset', '--verbose', '-Wall', '-Werror', '-o', '@OUTPUT0@', '@INPUT@']
)
```

Both generators use `preserve_path_from: meson.current_source_dir()` to maintain the `beancount/parser/` directory structure in build outputs.

Sources: [meson.build:3-4](), [meson.build:215-235]()

### C Extension Module Compilation

The `_parser` extension module is built from multiple sources:

```mermaid
graph LR
    subgraph "Static C Sources"
        Decimal["decimal.c<br/>(Decimal operations)"]
        Parser["parser.c<br/>(Parser interface)"]
        Tokens["tokens.c<br/>(Token handling)"]
    end
    
    subgraph "Generated Sources"
        LexerC["lexer.c<br/>(from Flex)"]
        GrammarC["grammar.c<br/>(from Bison)"]
    end
    
    subgraph "Compilation Arguments"
        HashDef["-DPARSER_SOURCE_HASH"]
        VersionDef["-DBEANCOUNT_VERSION"]
        WindowsDef["-DYY_NO_UNISTD_H<br/>(Windows only)"]
    end
    
    Decimal --> ExtModule["py.extension_module('_parser')"]
    Parser --> ExtModule
    Tokens --> ExtModule
    LexerC --> ExtModule
    GrammarC --> ExtModule
    
    HashDef --> ExtModule
    VersionDef --> ExtModule
    WindowsDef --> ExtModule
    
    ExtModule --> Output["_parser.cpython-*.so<br/>(installed to beancount/parser/)"]
    
    style ExtModule fill:#f9f9f9
```

The parser source hash is computed dynamically at build time by executing `hashsrc.py` [meson.build:198-203]():

```
parser_source_hash = run_command(
    [py, '-c', 'from hashsrc import hash_parser_source_files; print(hash_parser_source_files())'],
    env: {'PYTHONPATH': '@0@/beancount/parser/'.format(meson.current_source_dir())},
    capture: true,
    check: true,
).stdout().strip()
```

This hash value is embedded as a preprocessor macro: `-DPARSER_SOURCE_HASH=@0@`.

Sources: [meson.build:198-213](), [meson.build:237-246]()

### Source Installation

The build installs Python sources in three categories:

1. **Main package sources** - Core modules [meson.build:8-99]()
2. **Parser artifacts** - Grammar files needed for `hashsrc.py` at runtime [meson.build:102-114]()
3. **Test files** - Test modules when installed [meson.build:117-196]()

All use `py.install_sources()` with `preserve_path: true` to maintain the directory structure.

Sources: [meson.build:8-196]()

### Optional Native Testing

When configured with `-Dtests=enabled`, Meson builds and runs native C tests:

The `tokens-test` executable is built from C sources and linked against Python's embedded library [meson.build:265-277]():

```
tokens_test = executable(
    'tokens-test',
    'beancount/parser/decimal.c',
    'beancount/parser/tokens.c',
    'beancount/parser/tokens_test.c',
    dependencies: [libm, py.dependency(embed: true)],
    install: false,
)
test('tokens', tokens_test)
```

Sources: [meson.build:265-277](), [meson.options:1-2]()

---

## CI/CD Pipeline

Beancount's CI/CD infrastructure runs on **GitHub Actions** with four primary workflows:

| Workflow | Trigger | Purpose | File |
|----------|---------|---------|------|
| `tests` | Push, PR, manual | Multi-platform testing | `.github/workflows/tests.yaml` |
| `linting` | Push, PR, manual | Code quality checks | `.github/workflows/linting.yaml` |
| `wheels` | Tag push, manual, PR (config only) | Wheel building & PyPI publishing | `.github/workflows/wheels.yaml` |
| `install` | Push, PR, manual | Installation validation | `.github/workflows/install.yaml` |

### CI/CD Pipeline Overview

```mermaid
graph TB
    subgraph "Trigger Events"
        Push["git push"]
        PR["Pull Request"]
        Tag["Tag Push<br/>(vX.Y.Z)"]
        Manual["workflow_dispatch"]
    end
    
    subgraph "Test Workflow"
        TestMatrix["Matrix: 3 OS × 6 Python versions<br/>(18 combinations)"]
        Setup["Setup: Bison/Flex installation"]
        Install["pip install with meson-python"]
        Pytest["pytest beancount"]
        MesonTest["meson test -C build/"]
    end
    
    subgraph "Lint Workflow"
        Ruff["ruff linter"]
        Mypy["mypy type checking"]
    end
    
    subgraph "Wheel Workflow"
        WheelMatrix["Matrix: 7 platform/arch combos"]
        Cibuildwheel["cibuildwheel"]
        SDist["Source distribution"]
        UploadArtifact["Upload artifacts"]
        PyPIUpload["PyPI upload<br/>(tags only)"]
    end
    
    subgraph "Install Workflow"
        InstallSource["Install from source"]
        InstallSDist["Install from sdist"]
        ValidateCLI["Validate CLI tools"]
    end
    
    Push --> TestMatrix
    PR --> TestMatrix
    Manual --> TestMatrix
    
    Push --> Ruff
    PR --> Ruff
    Push --> Mypy
    PR --> Mypy
    
    Tag --> WheelMatrix
    Manual --> WheelMatrix
    
    Push --> InstallSource
    PR --> InstallSource
    
    TestMatrix --> Setup
    Setup --> Install
    Install --> Pytest
    Install --> MesonTest
    
    WheelMatrix --> Cibuildwheel
    WheelMatrix --> SDist
    Cibuildwheel --> UploadArtifact
    SDist --> UploadArtifact
    UploadArtifact --> PyPIUpload
    
    InstallSource --> ValidateCLI
    InstallSDist --> ValidateCLI
    
    style PyPIUpload fill:#f9f9f9
    style TestMatrix fill:#f0f0f0
    style WheelMatrix fill:#f0f0f0
```

Sources: [.github/workflows/tests.yaml:1-50](), [.github/workflows/linting.yaml:1-32](), [.github/workflows/wheels.yaml:1-110](), [.github/workflows/install.yaml:1-38]()

### Testing Workflow

The `tests` workflow validates Beancount across **18 platform/Python combinations**:

**Test Matrix Configuration**

```mermaid
graph LR
    subgraph "Operating Systems"
        Ubuntu["ubuntu-latest"]
        Windows["windows-latest"]
        MacOS["macos-latest"]
    end
    
    subgraph "Python Versions"
        Py39["3.9"]
        Py310["3.10"]
        Py311["3.11"]
        Py312["3.12"]
        Py313["3.13"]
        Py314["3.14<br/>(prerelease)"]
    end
    
    Ubuntu --> Matrix["18 test jobs<br/>(fail-fast: false)"]
    Windows --> Matrix
    MacOS --> Matrix
    
    Py39 --> Matrix
    Py310 --> Matrix
    Py311 --> Matrix
    Py312 --> Matrix
    Py313 --> Matrix
    Py314 --> Matrix
    
    Matrix --> Pytest["pytest + meson test"]
    
    style Matrix fill:#f9f9f9
```

The workflow performs platform-specific setup before testing:

**Windows Setup** [.github/workflows/tests.yaml:31-38]():
- Adds MSYS2 to PATH: `C:\msys64\usr\bin`
- Installs Bison/Flex via pacman: `pacman --noconfirm -S bison flex`
- Activates MSVC environment using `bus1/cabuild/action/msdevshell@v1`

**macOS Setup** [.github/workflows/tests.yaml:40-43]():
- Installs Bison via Homebrew: `brew install bison`
- Adds Homebrew Bison to PATH: `/opt/homebrew/opt/bison/bin`

**All Platforms** [.github/workflows/tests.yaml:45-49]():
1. Install build tools: `pip install meson-python ninja pytest`
2. Build and install in editable mode with tests: `pip install -v --no-build-isolation -Cbuild-dir=build -Csetup-args=-Dtests=enabled -e .`
3. Run pytest: `pytest beancount`
4. Run native tests: `meson test -C build/`

Sources: [.github/workflows/tests.yaml:1-50]()

### Linting Workflow

The `linting` workflow runs two jobs on Python 3.13:

**Ruff Linter** [.github/workflows/linting.yaml:8-17]():
- Installs `ruff` package
- Executes `make lint` (presumably runs ruff check)

**Mypy Type Checker** [.github/workflows/linting.yaml:19-31]():
- Uses `uv` for dependency management
- Installs dependencies with `--extra types` from `pyproject.toml`
- Runs mypy with additional type stubs: `uv run --with mypy --with types-python-dateutil --with types-regex mypy .`

Sources: [.github/workflows/linting.yaml:1-32]()

### Wheel Building and Publishing

The `wheels` workflow builds binary wheels for **7 platform/architecture combinations** and publishes to PyPI on tagged releases:

**Wheel Build Matrix**

| OS | Architecture | Runner |
|----|--------------|--------|
| Linux | x86_64 | `ubuntu-latest` |
| Linux | aarch64 | `ubuntu-24.04-arm` |
| macOS | x86_64 | `macos-15-intel` |
| macOS | arm64 | `macos-15` |
| Windows | AMD64 | `windows-latest` |
| Windows | x86 | `windows-latest` |
| Windows | ARM64 | `windows-latest` |

**Platform-Specific Wheel Building**

```mermaid
graph TB
    subgraph "Linux (manylinux)"
        LinuxBefore["CIBW_BEFORE_ALL_LINUX"]
        BisonSource["Download & compile<br/>bison-3.8.2 from source"]
        FlexSource["Download & compile<br/>flex-2.6.4 from source"]
        LinuxBefore --> BisonSource
        LinuxBefore --> FlexSource
    end
    
    subgraph "macOS"
        MacDef["CIBW_ENVIRONMENT_MACOS<br/>PATH with Homebrew bison"]
        MacBefore["CIBW_BEFORE_ALL_MACOS"]
        BrewBison["brew install bison"]
        MacBefore --> BrewBison
    end
    
    subgraph "Windows"
        WinEnv["CIBW_ENVIRONMENT_WINDOWS<br/>PATH with MSYS2"]
        WinBefore["CIBW_BEFORE_ALL_WINDOWS"]
        PacmanInstall["pacman --noconfirm -S bison flex"]
        WinBefore --> PacmanInstall
    end
    
    subgraph "cibuildwheel"
        Config["CIBW_SKIP: *-musllinux*<br/>CIBW_ARCHS: from matrix"]
        Build["Build wheels"]
        
        BisonSource --> Config
        FlexSource --> Config
        BrewBison --> Config
        PacmanInstall --> Config
        
        Config --> Build
        Build --> Wheelhouse["wheelhouse/*.whl"]
    end
    
    Wheelhouse --> Artifacts["Upload artifacts"]
    
    style Build fill:#f9f9f9
```

The workflow uses `cibuildwheel ~= 3.3.0` to build wheels across Python versions (configured by cibuildwheel defaults). Key configurations [.github/workflows/wheels.yaml:56-73]():

- **Linux**: Compiles Bison 3.8.2 and Flex 2.6.4 from source (required for manylinux)
- **macOS**: Sets `PATH` to include Homebrew's Bison location
- **Windows**: Adds MSYS2 to PATH and installs Bison/Flex via pacman
- **All**: Skips musllinux wheels (`CIBW_SKIP: '*-musllinux*'`)

**PyPI Publishing** [.github/workflows/wheels.yaml:92-109]():

The upload job runs only when:
1. Event is a push (not PR)
2. Ref starts with `refs/tags/` (matches pattern `[0-9]+.[0-9]+.[0-9]+`)

Process:
1. Downloads all artifacts (wheels and sdist)
2. Uploads to PyPI using `twine` with `PYPI_TOKEN` secret
3. Uses `--skip-existing` flag to handle re-runs

Sources: [.github/workflows/wheels.yaml:1-110]()

### Installation Validation

The `install` workflow validates installation on Python 3.9 (oldest supported version):

**Installation Methods Tested**

1. **Direct Source Installation** [.github/workflows/install.yaml:8-21]():
   - `pip install .`
   - Validates CLI tools: `bean-check`, `bean-doctor`, `bean-example`, `bean-format`

2. **Source Distribution Installation** [.github/workflows/install.yaml:22-37]():
   - Builds sdist: `python -m build --sdist`
   - Installs from tarball: `pip install dist/beancount-*.tar.gz`
   - Validates same CLI tools

This ensures the package installs correctly without pre-built wheels and that all entry points are properly configured.

Sources: [.github/workflows/install.yaml:1-38]()

---

## Platform-Specific Dependency Setup

Different platforms require different approaches to obtaining Bison and Flex:

**Dependency Installation by Platform**

```mermaid
graph TB
    subgraph "Linux / Ubuntu"
        UbuntuCI["GitHub Actions"]
        UbuntuLocal["Local development"]
        UbuntuCI --> CompileSource["Compile from source<br/>(CI only)"]
        UbuntuLocal --> AptGet["apt-get install bison flex"]
    end
    
    subgraph "macOS"
        MacCI["GitHub Actions / Local"]
        MacCI --> Homebrew["brew install bison"]
        Homebrew --> ModifyPath["Add to PATH:<br/>/opt/homebrew/opt/bison/bin<br/>or /usr/local/opt/bison/bin"]
    end
    
    subgraph "Windows"
        WinCI["GitHub Actions / Local"]
        WinCI --> MSYS2["Install MSYS2"]
        MSYS2 --> Pacman["pacman -S bison flex"]
        Pacman --> AddPath["Add to PATH:<br/>C:\msys64\usr\bin"]
        AddPath --> MSVC["Activate MSVC toolchain<br/>(bus1/cabuild)"]
    end
    
    subgraph "Version Requirements"
        Bison["Bison >= 3.8.0"]
        Flex["Flex >= 2.6.4"]
    end
    
    CompileSource --> Bison
    AptGet --> Bison
    Homebrew --> Bison
    Pacman --> Bison
    
    CompileSource --> Flex
    AptGet --> Flex
    Homebrew --> Flex
    Pacman --> Flex
    
    style MSVC fill:#f9f9f9
    style CompileSource fill:#f0f0f0
```

### Linux

**CI Environment**: Compiles Bison and Flex from source for manylinux compatibility [.github/workflows/wheels.yaml:59-65]():

```bash
curl -sSfO https://ftp.gnu.org/gnu/bison/bison-3.8.2.tar.xz
tar xJf bison-3.8.2.tar.xz
cd bison-3.8.2 && ./configure && make && make install

curl -sSfLO https://github.com/westes/flex/releases/download/v2.6.4/flex-2.6.4.tar.gz
tar xzf flex-2.6.4.tar.gz
cd flex-2.6.4 && ./configure CFLAGS="-D_GNU_SOURCE" && make && make install
```

**Local Development**: Use distribution package manager (e.g., `apt-get install bison flex`)

### macOS

Both CI and local development use Homebrew [.github/workflows/tests.yaml:40-43]():

```bash
brew install bison
export PATH="/opt/homebrew/opt/bison/bin:$PATH"  # Apple Silicon
# or
export PATH="/usr/local/opt/bison/bin:$PATH"     # Intel
```

The custom PATH is necessary because macOS ships an outdated Bison version.

### Windows

Requires MSYS2 for POSIX tools [.github/workflows/tests.yaml:31-38]():

```bash
# Add MSYS2 to PATH
export PATH="$PATH;C:/msys64/usr/bin"

# Install via pacman
pacman --noconfirm -S bison flex

# Activate MSVC Developer Command Prompt (for C compilation)
# Uses bus1/cabuild/action/msdevshell@v1 in CI
```

The build also requires a C compiler (MSVC) and Python development headers, activated via the MSVC environment.

**Windows-Specific Build Flag**: [meson.build:211-213]()

```
if host_machine.system() == 'windows'
    add_project_arguments('-DYY_NO_UNISTD_H', language: 'c')
endif
```

This disables `unistd.h` inclusion in generated Flex code, which doesn't exist on Windows.

Sources: [.github/workflows/wheels.yaml:59-73](), [.github/workflows/tests.yaml:31-43](), [meson.build:211-213]()

---

## Development Workflow

### Building Locally

**Standard Installation** (editable mode):
```bash
pip install meson-python ninja pytest
pip install -e .
```

**With Native Tests Enabled**:
```bash
pip install -v --no-build-isolation -Cbuild-dir=build -Csetup-args=-Dtests=enabled -e .
meson test -C build/
```

**In-place Build** (for development without installation):
```bash
meson setup build
ninja -C build build_ext
```

This custom target [meson.build:251-263]() copies the compiled `_parser` extension into the source tree at `beancount/parser/`, allowing import without installation.

### Build Configuration Options

Meson build options are defined in `meson.options`:

- `tests` (feature): Enable native C test compilation (default: `disabled`)

Set at configure time: `meson setup build -Dtests=enabled`

Or via pip: `pip install -Csetup-args=-Dtests=enabled .`

Sources: [meson.options:1-2](), [meson.build:251-263]()

### Running Tests

**Python Tests**:
```bash
pytest beancount
```

**Native Tests** (if built with `-Dtests=enabled`):
```bash
meson test -C build/
```

**Full Test Suite** (as in CI):
```bash
pip install -v --no-build-isolation -Cbuild-dir=build -Csetup-args=-Dtests=enabled -e .
pytest beancount
meson test -C build/
```

### Linting and Type Checking

**Ruff Linting**:
```bash
pip install ruff
ruff check .
```

**Mypy Type Checking**:
```bash
pip install mypy types-python-dateutil types-regex
mypy .
```

Or using `uv` (as in CI):
```bash
uv run --with mypy --with types-python-dateutil --with types-regex mypy .
```

Sources: [.github/workflows/linting.yaml:8-31]()

---

## Summary of Key Build Artifacts

| Artifact | Build Stage | Location | Purpose |
|----------|-------------|----------|---------|
| `lexer.c`, `lexer.h` | Generation | `build/beancount/parser/` | Flex-generated scanner |
| `grammar.c`, `grammar.h` | Generation | `build/beancount/parser/` | Bison-generated parser |
| `_parser.cpython-*.so` | Compilation | `beancount/parser/` (installed) | Python C extension module |
| `tokens-test` | Compilation (optional) | `build/` | Native test executable |
| `*.whl` | Packaging | `wheelhouse/` | Binary distribution wheels |
| `beancount-*.tar.gz` | Packaging | `dist/` | Source distribution |

Sources: [meson.build:215-246](), [.github/workflows/wheels.yaml:75-90]()

---

# Page: Future Development and Roadmap

# Future Development and Roadmap

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.dir-locals.el](.dir-locals.el)
- [CHANGES](CHANGES)
- [COPYING](COPYING)
- [Makefile](Makefile)
- [README.rst](README.rst)
- [TODO](TODO)
- [index.html](index.html)

</details>



## Purpose and Scope

This document outlines the planned development trajectory for Beancount, including architectural changes, feature additions, and ongoing improvements. It covers the version strategy, core system enhancements, performance optimization efforts, and areas where community contributions are welcome.

For information about the current build system and testing infrastructure, see [Build System and CI/CD](#11.2). For details on the project's historical evolution up to V3, see [Version 3 and Project Evolution](#1.3).

---

## Version Strategy and Branch Structure

Beancount maintains multiple branches to separate stable releases from experimental work:

```mermaid
graph TB
    v2["v2 Branch<br/>Frozen/Maintenance Only"]
    v3["v3 Branch<br/>Current Stable Release"]
    master["master Branch<br/>Tracks v3"]
    cpp["cpp Branch<br/>C++ Experiments"]
    
    v2 -->|"Evolution"| v3
    v3 -->|"Synchronized"| master
    cpp -.->|"Proto Schema Ideas"| v3
    cpp -.->|"Parser Experiments"| v3
    
    subgraph "Sub-Projects"
        beangulp["beangulp<br/>Import framework"]
        beanquery["beanquery<br/>SQL queries"]
        beanprice["beanprice<br/>Price fetching"]
        beangrow["beangrow<br/>Returns analysis"]
    end
    
    v3 --> beangulp
    v3 --> beanquery
    v3 --> beanprice
    v3 --> beangrow
```

**Version 3** (released June 2024) represents a cleaned-up architecture with most tools moved to independent PyPI packages. The `master` branch tracks `v3` for ongoing development.

**Version 2** is frozen and in maintenance-only mode. No new features will be added.

**cpp Branch** contains experimental C++ rewrites of performance-critical components. While a full C++ rewrite may not be completed, valuable artifacts like the proto schema and reFlex-based scanner may be salvaged for future work.

**Sub-projects** have been extracted to independent repositories with their own release cycles, normalizing versioning across the ecosystem.

Sources: [CHANGES:8-41](), [README.rst:59-79](), [TODO:3-23]()

---

## V3 Core Development Goals

The V3 architecture focuses on simplification and modularity:

```mermaid
graph LR
    subgraph "V3 Architecture Goals"
        A["Cleaner Core API<br/>beancount.core.*"]
        B["Plugin Migration<br/>Document, Balance, Pad"]
        C["Booking Algorithm<br/>FULL as Default"]
        D["Proto Schema<br/>Language-agnostic Data"]
    end
    
    subgraph "Implementation Status"
        A --> A1["Fewer Dependencies<br/>Core simplified"]
        B --> B1["Features → Plugins<br/>In Progress"]
        C --> C1["booking_full.py<br/>Default method"]
        D --> D1["From cpp Branch<br/>Future integration"]
    end
```

### Core API Simplification

The V3 goals include reducing dependencies in core modules and providing a cleaner API surface:

- **Distinguish strings from currencies** in data types to enable proper metadata processing ([TODO:11-13]())
- **Review pointer ownership** in the parser to prevent memory leaks ([TODO:15-16]())
- **Set `plugin_processing_mode`** to PEDANTIC by default, including all core plugins ([TODO:18-22]())

### Booking Algorithm Refinement

The FULL booking algorithm ([beancount/parser/booking_full.py]()) is planned to become the default method, requiring refinement:

- Refactor `compute_cost_number()` and `convert_costspec_to_cost()` ([TODO:41]())
- Handle edge cases in lot matching more robustly
- Improve error messages for booking failures

### Proto Schema Integration

The cpp branch developed a proto schema that explicitly distinguishes pre- and post-interpolation data structures. This may be integrated to provide language-agnostic data interchange ([TODO:8-9]()).

Sources: [TODO:3-22](), [TODO:38-56](), [CHANGES:10-29]()

---

## C++ Rewrite and Performance Considerations

```mermaid
graph TB
    subgraph "Current Python Architecture"
        PY_PARSER["C Extension Parser<br/>lexer.l + grammar.y<br/>Bison/Flex"]
        PY_CORE["Python Core<br/>data.py, inventory.py<br/>booking.py"]
    end
    
    subgraph "Experimental C++ Components"
        CPP_SCANNER["reFlex-based Scanner<br/>Modern C++ lexer"]
        CPP_PARSER["C++ Parser<br/>Performance optimized"]
        CPP_PROTO["Proto Schema<br/>Ledger.proto"]
    end
    
    subgraph "Future Consideration"
        RUST["Rust Implementation<br/>Memory safety<br/>+ Performance"]
    end
    
    PY_PARSER -.->|"Potential replacement"| CPP_SCANNER
    PY_PARSER -.->|"Potential replacement"| CPP_PARSER
    CPP_PROTO -.->|"Data interchange"| PY_CORE
    CPP_SCANNER -.->|"Alternative"| RUST
    CPP_PARSER -.->|"Alternative"| RUST
```

The cpp branch contains experimental C++ implementations aimed at improving performance while maintaining compatibility:

### Current C-based Parser

The existing parser uses Flex/Bison and is compiled as a C extension ([beancount/parser/lexer.l](), [beancount/parser/grammar.y]()). It provides excellent performance but is difficult to extend.

### C++ Experimental Work

- **reFlex Scanner**: A modern C++ lexer replacing Flex ([TODO:6-7]())
- **C++ Parser**: Performance-optimized parsing components
- **Proto Schema**: Formal data structure definitions for language-agnostic interchange

### Rust Consideration

While C++ work continues on the cpp branch, Rust is being considered as an alternative for memory safety and modern tooling ([TODO:6-7](), [CHANGES:16-21]()). No concrete implementation exists yet.

### Performance Targets

Key areas for optimization:
- Parser speed for large files (100,000+ transactions)
- Inventory aggregation operations
- Balance computation in deep account hierarchies

Sources: [TODO:3-23](), [CHANGES:16-21](), [beancount/parser/lexer.l](), [beancount/parser/grammar.y]()

---

## Plugin Architecture Evolution

### Migration of Core Features to Plugins

A major V3 goal is moving built-in functionality to plugins for better modularity:

```mermaid
graph TD
    subgraph "Currently in Core"
        DOC_CORE["Document Directives<br/>beancount.loader"]
        BAL_CORE["Balance Checks<br/>beancount.ops.balance"]
        PAD_CORE["Pad Processing<br/>beancount.ops.pad"]
    end
    
    subgraph "Target: Plugin System"
        DOC_PLUGIN["documents plugin<br/>beancount.plugins.documents"]
        BAL_PLUGIN["balance plugin<br/>beancount.plugins.balance"]
        PAD_PLUGIN["pad plugin<br/>beancount.plugins.pad"]
    end
    
    DOC_CORE -.->|"Migrate"| DOC_PLUGIN
    BAL_CORE -.->|"Migrate"| BAL_PLUGIN
    PAD_CORE -.->|"Migrate"| PAD_PLUGIN
    
    subgraph "Plugin Processing Stages"
        PRE["PLUGINS_PRE"]
        USER["User Plugins"]
        AUTO["PLUGINS_AUTO"]
        POST["PLUGINS_POST"]
    end
    
    DOC_PLUGIN --> PRE
    BAL_PLUGIN --> POST
    PAD_PLUGIN --> POST
```

### Document Directives

Document directives should become a plugin ([TODO:599-668]()):

- Move document file discovery from core to `beancount.plugins.documents`
- Implement `doc:` metadata conversion to Document directives
- Support automatic linking via checksums or filenames
- Allow explicit Document directives to coexist with auto-discovered files

### Balance and Pad Directives

Balance checks and padding could be plugins ([TODO:690-717]()):

- Relocate balance validation to a plugin
- Make narrations configurable via options
- Enable/disable via plugin system rather than core processing

### Dynamic Directive Registration

Future plugin capabilities ([TODO:719-743]()):

- Allow plugins to register new directive types with the parser
- Parse unknown directives as generic "Unknown" entries
- Let plugins transform Unknown directives to specific types
- Generate warnings for unhandled Unknown directives

Sources: [TODO:591-743](), [beancount/plugins/](), [beancount/ops/pad.py](), [beancount/ops/balance.py]()

---

## Core Feature Improvements

### Display Precision and Formatting

The `DisplayContext` system requires completion ([TODO:484-589]()):

```mermaid
graph TB
    subgraph "Display Context Issues"
        A["Formatter Objects<br/>beancount.core.display_context"]
        B["Core Data Structures<br/>Amount, Position, Inventory"]
        C["Reports Code<br/>beancount.reports.*"]
        D["Web Interface<br/>beancount.web.*"]
        E["Query Renderer<br/>beancount.query"]
    end
    
    A -->|"Needs multi-precision support"| B
    A -->|"Inconsistent usage"| C
    A -->|"Inconsistent usage"| D
    A -->|"Replace DecimalRenderer"| E
    
    F["DisplayContext Improvements"]
    F --> G["MAXIMUM+MOST_COMMON mode"]
    F --> H["Formatter caching"]
    F --> I["Reserved digits"]
    F --> J["Tolerance syntax support"]
```

**Planned improvements:**

- Extend `Formatter` objects to handle units, cost, and price simultaneously ([TODO:503-510]())
- Review all reports code for consistent `DisplayContext` usage ([TODO:517-525]())
- Implement `MAXIMUM+MOST_COMMON` rendering mode for imports ([TODO:527-534]())
- Add tolerance syntax to printer for round-trip capability ([TODO:536-537]())
- Implement formatter caching for performance ([TODO:553-554]())

### Inventory Operations

New operations requested for `beancount.core.inventory.Inventory`:

- `discard_by_currency()` method ([TODO:33]())
- Easier currency conversion helpers ([TODO:34]())
- `split()` method for unconstrained segregation ([TODO:122-123]())

### Settlement Dates and Dated Postings

Support for split transactions across different dates ([TODO:76-123]()):

```mermaid
graph LR
    subgraph "Dated Postings Syntax"
        A["2013-04-01 * Transaction"]
        A --> B["2013-01-01 Grocery 10 USD"]
        A --> C["2013-02-01 Grocery 10 USD"]
        A --> D["2013-03-01 Grocery 10 USD"]
        A --> E["Cash (auto-balanced)"]
    end
    
    subgraph "Generated Transactions"
        F["2013-01-01 txn<br/>aux-date: 2013-04-01"]
        G["2013-02-01 txn<br/>aux-date: 2013-04-01"]
        H["2013-03-01 txn<br/>aux-date: 2013-04-01"]
    end
    
    B --> F
    C --> G
    D --> H
```

This would enable:
- Amortized transactions (single entry, multiple posting dates)
- Settlement date handling (trade date vs. settlement date)
- Clearing account workflows

Sources: [TODO:484-589](), [TODO:33-34](), [TODO:76-123](), [beancount/core/display_context.py](), [beancount/core/inventory.py]()

---

## Import/Ingest Framework Enhancements

The `beancount.ingest` framework (now extracted to `beangulp`) has several planned improvements:

### CSV Importer Improvements

```mermaid
graph TB
    subgraph "CSV Importer Architecture"
        SNIFFER["CSV Sniffer<br/>Auto-detect columns"]
        PARSER["Table Parser<br/>Separate from CSV format"]
        IMPORTER["CSV Importer<br/>beancount.ingest.importers.csv"]
    end
    
    SNIFFER --> TYPES["Column Types:<br/>Date, Description,<br/>Credit, Debit,<br/>Change, Balance"]
    TYPES --> PARSER
    PARSER --> IMPORTER
    
    IMPORTER --> VALIDATE["Cross-check<br/>Balance validation"]
```

**Planned features:**

- Separate table importing concerns from CSV format handling ([TODO:758-760]())
- Smart column detection that infers field mappings ([TODO:764-780]())
- Support for XLSX and other table formats
- Balance cross-checking during import

### Caching and Performance

- Implement on-disk caching for expensive conversions (PDF to text) ([TODO:787-843]())
- Add timing logs for each importer ([TODO:789]())
- Debug and fix Mac-specific slowness issues ([TODO:783-785]())

### Auto-insertion and Regression Testing

- Automatic insertion of transactions into the main file based on similarity ([TODO:797-803]())
- Improved regression testing with external data sources ([TODO:805-813]())
- Better formatting of importer output using "minimum most-common" precision ([TODO:825-828]())

### Duplicate Detection

Support for custom duplicate detection functions ([TODO:248-257](), [CHANGES:701-736]()):

```python
# Custom duplicate detection example
def my_duplicate_detector(entries, new_entries):
    """User-defined heuristic for matching transactions."""
    # Custom logic here
    pass

# In importer configuration
from beancount.ingest.scripts_utils import ingest
ingest(my_importers, detect_duplicates_func=my_duplicate_detector)
```

Sources: [TODO:745-869](), [CHANGES:248-257](), [CHANGES:701-736](), [beancount/ingest/]()

---

## Documentation and Tooling Improvements

### Missing Documentation

Several high-priority documentation tasks remain ([TODO:148-289]()):

**Core Concepts:**
- Introduction to Double-Entry Bookkeeping ([TODO:156-162]())
- How Inventories Work (matching amounts against existing contents) ([TODO:219]())
- Average Cost Inventory Booking with examples ([TODO:252-289]())

**Cookbook Documents:**
- Taxes cookbook (nearly complete) ([TODO:164-166]())
- Health Care tracking cookbook ([TODO:168-173]())
- Property sale example with complete return calculation ([TODO:175-186]())

**Technical Documentation:**
- Conversion guides to/from Ledger and HLedger ([TODO:216-217]())
- Beancount data as a joined table concept ([TODO:200-204]())
- Settlement dates and clearing accounts ([TODO:86-92]())

### Auto-generated Documentation

Planned registry systems ([TODO:295-300]()):

- Registry of all metadata fields with documentation
- Registry of experimental flags
- Auto-generated list via `bean-doctor`

### Presentation and Videos

Educational content ideas ([TODO:303-329]()):

- Video presentations of double-entry method
- Interactive visualizations using impress.js
- Script-based walkthroughs of real use cases

Sources: [TODO:148-329](), [TODO:290-301]()

---

## Additional Planned Features

### Returns Calculation

The returns calculation system needs revision ([TODO:59-74]()):

- Per-account data structures with combination logic
- Trailing and rolling window support
- Pre-tax and post-tax return calculations
- Debugging output for price validation
- Graph rendering of actual asset values

### Exporting Data

Improvements to data export ([TODO:124-146]()):

- XLS output format support
- Google Spreadsheet integration for holdings
- Posting table export as single list with transaction IDs
- ETF component exposure analysis (individual stock exposure across ETFs)

### Query Engine

SQL shell enhancements:

- Polymorphic `POSSIGN()` function for per-account sign correction ([CHANGES:886-887]())
- `NEG()` function for Amount, Position, Inventory ([CHANGES:889-891]())
- `QUARTER()` function ([CHANGES:898-899]())
- Better handling of operators with mixed types ([CHANGES:892-894]())

### Reminders System

Payment reminders ([TODO:24-28]()):

- File reminder directives
- `bean-check` warnings within specified timeframes (e.g., 30 days)

Sources: [TODO:59-74](), [TODO:124-146](), [TODO:24-28](), [CHANGES:886-899]()

---

## How to Contribute

### Priority Areas

High-impact contribution areas:

1. **Plugin migration**: Help move core features to plugins (Document, Balance, Pad)
2. **DisplayContext completion**: Review and fix inconsistent usage across codebase
3. **Documentation**: Write missing cookbook entries and technical guides
4. **CSV importer**: Implement smart column detection
5. **Test coverage**: Find and fix untested code paths

### Development Setup

See [Build System and CI/CD](#11.2) for build instructions. Key commands:

```bash
# Build with Meson
meson setup --reconfigure -Dtests=enabled build/
ninja -C build/

# Run tests
python -m pytest beancount

# Check dependencies
make dep-constraints

# Run linter
make ruff
```

### Finding Work

Use the Makefile targets to identify areas needing work:

- `make missing-tests`: Find modules without test coverage ([Makefile:135-136]())
- `make fixmes`: List all FIXME and TODO comments ([Makefile:138-139]())
- `make multi-imports`: Find non-standard import statements ([Makefile:144-145]())

### Contribution Guidelines

While no formal contributor agreement exists, the project follows standard practices:

- All contributions are GPL v2 only ([COPYING]())
- Submit pull requests via GitHub
- Include tests for new features
- Update documentation as needed

Sources: [TODO:591-743](), [Makefile:104-166](), [COPYING]()

---

## Branch and Version Timeline

```mermaid
timeline
    title Beancount Development Timeline
    2007-2013 : Version 1
              : Ledger-compatible syntax
              : Initial implementation
    2013-2020 : Version 2
              : Complete rewrite
              : New grammar and constraints
              : Stable and mature
    2020-2024 : V2 Maintenance
              : Frozen for new features
              : Bug fixes only
              : C++ experiments on cpp branch
    2024-Present : Version 3
                 : Cleaned-up architecture
                 : Sub-projects extracted
                 : Current stable release
    Future : V3 Evolution
           : Plugin migrations
           : Performance improvements
           : Possible Rust port
```

The project maintains a conservative approach to stability while actively developing new features on the v3/master branches.

Sources: [README.rst:59-79](), [CHANGES:8-41](), [index.html:69-84]()