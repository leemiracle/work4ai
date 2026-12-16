<!-- source: DeepWiki mcp.deepwiki.com · repo beancount/beancount · page 3 Parsing and Loading · fetched 2026-11-12 -->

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

