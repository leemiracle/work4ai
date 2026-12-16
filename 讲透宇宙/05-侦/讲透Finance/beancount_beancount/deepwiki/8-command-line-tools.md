<!-- source: DeepWiki mcp.deepwiki.com · repo beancount/beancount · page 8 Command-line Tools · fetched 2026-11-12 -->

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

