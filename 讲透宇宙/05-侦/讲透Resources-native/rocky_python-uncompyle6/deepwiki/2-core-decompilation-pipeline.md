<!-- source: DeepWiki mcp.deepwiki.com · repo rocky/python-uncompyle6 · page 2 Core Decompilation Pipeline · fetched 2026-11-16 -->

# Core Decompilation Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Makefile](Makefile)
- [pytest/test_disasm.py](pytest/test_disasm.py)
- [test/Makefile](test/Makefile)
- [test/test_pyenvlib.py](test/test_pyenvlib.py)
- [test/test_pythonlib.py](test/test_pythonlib.py)
- [uncompyle6/__init__.py](uncompyle6/__init__.py)
- [uncompyle6/bin/pydisassemble.py](uncompyle6/bin/pydisassemble.py)
- [uncompyle6/bin/uncompile.py](uncompyle6/bin/uncompile.py)
- [uncompyle6/main.py](uncompyle6/main.py)
- [uncompyle6/parser.py](uncompyle6/parser.py)
- [uncompyle6/parsers/parse2.py](uncompyle6/parsers/parse2.py)
- [uncompyle6/parsers/parse25.py](uncompyle6/parsers/parse25.py)
- [uncompyle6/parsers/parse26.py](uncompyle6/parsers/parse26.py)
- [uncompyle6/parsers/parse27.py](uncompyle6/parsers/parse27.py)
- [uncompyle6/parsers/parse3.py](uncompyle6/parsers/parse3.py)
- [uncompyle6/parsers/parse30.py](uncompyle6/parsers/parse30.py)
- [uncompyle6/parsers/parse35.py](uncompyle6/parsers/parse35.py)
- [uncompyle6/parsers/parse36.py](uncompyle6/parsers/parse36.py)
- [uncompyle6/parsers/reducecheck/tryexcept.py](uncompyle6/parsers/reducecheck/tryexcept.py)
- [uncompyle6/semantics/consts.py](uncompyle6/semantics/consts.py)
- [uncompyle6/semantics/fragments.py](uncompyle6/semantics/fragments.py)
- [uncompyle6/semantics/linemap.py](uncompyle6/semantics/linemap.py)
- [uncompyle6/semantics/pysource.py](uncompyle6/semantics/pysource.py)
- [uncompyle6/verify.py](uncompyle6/verify.py)

</details>



This document explains the main processing pipeline of `uncompyle6` - how it transforms Python bytecode (`.pyc`/`.pyo` files) back into equivalent Python source code. For information about specialized decompilation features, see [Special Decompilation Features](#3).

## Overview

The `uncompyle6` decompilation pipeline consists of four main stages that work in sequence to convert Python bytecode to human-readable source code:

1.  **Bytecode Scanner** - Tokenizes Python bytecode instructions.
2.  **Parser** - Creates an Abstract Syntax Tree (AST) from tokens using version-specific grammar rules.
3.  **Tree Transformer** - Optimizes and simplifies the AST to reconstruct high-level constructs.
4.  **Source Walker** - Traverses the AST to generate Python source code via a template engine.

### System Architecture Flow

The following diagram bridges the natural language stages to the specific code entities responsible for the transformation.

```mermaid
graph TD
    subgraph "Input Space"
        CO["code object (co)"]
    end

    subgraph "Code Entity Space"
        SCANNER["Scanner (scanners/scanner*.py)"]
        PARSER["PythonParser (parser.py)"]
        TRANS["TreeTransform (semantics/transform.py)"]
        WALKER["SourceWalker (semantics/pysource.py)"]
    end

    subgraph "Data Structures"
        TOKENS["Token Stream (scanners/tok.py)"]
        AST["SyntaxTree (parsers/treenode.py)"]
    end

    CO -->|"ingest()"| SCANNER
    SCANNER --> TOKENS
    TOKENS -->|"parse()"| PARSER
    PARSER --> AST
    AST -->|"transform()"| TRANS
    TRANS -->|"template_engine()"| WALKER
    WALKER --> SOURCE["Python Source"]

    style SCANNER stroke-dasharray: 5 5
    style PARSER stroke-dasharray: 5 5
```
Sources: [uncompyle6/semantics/pysource.py:19-27](), [uncompyle6/parser.py:19-27](), [uncompyle6/main.py:75-93]()

## Bytecode Scanner

The scanner reads Python bytecode and transforms it into a sequence of `Token` objects. These tokens represent the bytecode instructions in a structured format. Each token includes the instruction type (e.g., `LOAD_CONST`), its offset, and parameters like constant values or jump targets [uncompyle6/scanners/tok.py:21-22]().

The scanner is version-specific; `get_scanner()` returns the appropriate subclass (e.g., `Scanner38`) based on the bytecode version [uncompyle6/semantics/pysource.py:142-142]().

For details, see [Bytecode Scanner System](#2.1).

Sources: [uncompyle6/scanner.py](), [uncompyle6/semantics/pysource.py:230-234]()

## Parser

The parser converts the token stream into a `SyntaxTree` (AST) using a grammar specific to the Python version. It uses the SPARK parsing framework (Earley algorithm) to map low-level instructions to high-level syntax elements like loops and conditionals [uncompyle6/parsers/parse3.py:19-27]().

The parser dynamically customizes grammar rules based on the specific instructions found in the stream, such as adding rules for `MAKE_FUNCTION` with specific argument counts [uncompyle6/parser.py:122-135]().

### Parser Class Hierarchy

```mermaid
classDiagram
    class GenericASTBuilder {
        <<spark_parser>>
    }
    class PythonParser {
        +nt_list
        +add_unique_rule()
    }
    class Python2Parser {
        +p_print2()
        +p_grammar()
    }
    class Python3Parser {
        +p_comprehension3()
        +p_grammar()
    }
    GenericASTBuilder <|-- PythonParser
    PythonParser <|-- Python2Parser
    PythonParser <|-- Python3Parser
    Python2Parser <|-- Python27Parser
    Python3Parser <|-- Python38Parser
```
Sources: [uncompyle6/parser.py:47-49](), [uncompyle6/parsers/parse2.py:37-41](), [uncompyle6/parsers/parse3.py:50-54]()

For details, see [Parser and Grammar Rules](#2.2).

## Tree Transformer

After parsing, the `SyntaxTree` is transformed to simplify complex constructs and reconstruct features like `assert` statements or `elif` blocks that are not directly represented in bytecode patterns [uncompyle6/semantics/pysource.py:289-291]().

The `TreeTransform` class performs pattern-matching on the AST to normalize structures before they reach the source generation phase.

For details, see [Tree Transformation](#2.3).

Sources: [uncompyle6/semantics/pysource.py:144-144]()

## Source Code Generation

The `SourceWalker` (and its variant `FragmentsWalker`) traverses the optimized `SyntaxTree` and produces Python source code using a template-driven engine [uncompyle6/semantics/pysource.py:19-27]().

It relies on two primary mapping tables:
- **`TABLE_DIRECT`**: Maps a non-terminal or instruction directly to a format string [uncompyle6/semantics/consts.py:194-197]().
- **`TABLE_R`**: Maps complex nodes using recursive rules [uncompyle6/semantics/consts.py:180-183]().

### Template Engine Directives
The `template_engine()` method interprets format specifiers such as:
- `%c`: Recursively evaluate a child node [uncompyle6/semantics/pysource.py:82-87]().
- `%p`: Evaluate with a specific operator precedence [uncompyle6/semantics/pysource.py:88-92]().
- `%|`, `%+`, `%-`: Manage indentation levels [uncompyle6/semantics/pysource.py:111-115]().

```python
# Example from TABLE_R
TABLE_R = {
    "STORE_ATTR": ("%c.%[1]{pattr}", 0),
    "DELETE_ATTR": ("%|del %c.%[-1]{pattr}\n", 0),
}
```
Sources: [uncompyle6/semantics/consts.py:180-183](), [uncompyle6/semantics/pysource.py:720-725]()

For details, see [Source Code Generation](#2.4).

## Data Flow Summary

The high-level execution starts in `uncompyle6/main.py` via the `decompile()` function, which orchestrates the components based on the `bytecode_version` [uncompyle6/main.py:75-103]().

| Stage | Code Entry Point | Output |
| :--- | :--- | :--- |
| **Scanning** | `Scanner.ingest()` | `list[Token]` |
| **Parsing** | `PythonParser.parse()` | `SyntaxTree` |
| **Transform** | `TreeTransform.transform()` | `SyntaxTree` (Optimized) |
| **Generation** | `SourceWalker.traverse()` | `str` (Python Source) |

Sources: [uncompyle6/main.py:167-181](), [uncompyle6/semantics/pysource.py:209-333]()

---

