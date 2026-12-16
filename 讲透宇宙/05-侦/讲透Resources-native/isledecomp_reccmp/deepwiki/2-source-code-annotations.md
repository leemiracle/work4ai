<!-- source: DeepWiki mcp.deepwiki.com · repo isledecomp/reccmp · page 2 Source Code Annotations · fetched 2026-11-16 -->

# Source Code Annotations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/annotations.md](docs/annotations.md)
- [docs/recommendations.md](docs/recommendations.md)
- [reccmp/compare/lines.py](reccmp/compare/lines.py)
- [reccmp/ghidra/importer/statistics.py](reccmp/ghidra/importer/statistics.py)
- [reccmp/parser/parser.py](reccmp/parser/parser.py)
- [reccmp/parser/tokenizer.py](reccmp/parser/tokenizer.py)
- [tests/test_tokenizer_ppc.py](tests/test_tokenizer_ppc.py)

</details>



The annotation system serves as the bridge between C++ source code and original binary addresses. By placing specific comment markers in the source code, developers instruct `reccmp` on which code entities (functions, variables, vtables, and strings) correspond to specific memory offsets in the original executable [docs/annotations.md:3-17](). These annotations enable the comparison engine to perform assembly diffing and accuracy scoring.

## Overview

Annotations follow a standardized comment format: `// <TYPE>: <TARGET> <ADDRESS> [OPTIONS]`. The `TARGET` corresponds to a build target module defined in the project configuration (e.g., `LEGO1`), and the `ADDRESS` specifies the hexadecimal offset within that binary [docs/annotations.md:5-17](). 

The annotation processing architecture transforms raw source text into structured code entities through tokenization and state machine parsing [reccmp/parser/tokenizer.py:1-12](), [reccmp/parser/parser.py:43-55]().

### Annotation Workflow and Code Entities

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        SourceFile[".cpp/.h Files"]
        Marker["// FUNCTION: LEGO1 0x100b12c0"]
    end

    subgraph "CodeEntitySpace"
        Tokenizer["tokenize_code_file()"]
        Parser["DecompParser"]
        FuncNode["ParserFunction"]
        VarNode["ParserVariable"]
        VtblNode["ParserVtable"]
    end

    SourceFile --> Marker
    Marker --> Tokenizer
    Tokenizer --> Parser
    Parser --> FuncNode
    Parser --> VarNode
    Parser --> VtblNode
```
Sources: [docs/annotations.md:3-17](), [reccmp/parser/tokenizer.py:1-12](), [reccmp/parser/parser.py:43-55]()

---

## Annotation Types and Syntax

`reccmp` defines multiple marker categories to accommodate different C++ language constructs. While primary implementations use direct function annotations, complex structures like templates, library functions, or compiler-generated code utilize dedicated comment patterns [docs/annotations.md:21-65]().

- **Primary Markers**: `FUNCTION`, `STUB`, `GLOBAL`, and `VTABLE` designate standard implementations, missing stubs, global variables, and class virtual tables respectively [docs/annotations.md:93-168]().
- **Advanced Markers**: `TEMPLATE`, `SYNTHETIC`, `LIBRARY`, and `STRING` handle templates, destructors/compiler-generated helpers, third-party library functions, and explicit string bookkeeping [docs/annotations.md:109-183]().

For a comprehensive reference on marker syntax, options such as `FOLDED` or `SYMBOL`, and formatting rules, see [Annotation Syntax and Types](#2.1).

Sources: [docs/annotations.md:21-212](), [docs/recommendations.md:5-46]()

---

## Parser and Linter Internals

The parsing pipeline is driven by `DecompParser`, which utilizes a `ReaderState` enum to track parsing phases (such as `SEARCH`, `IN_FUNC`, `IN_VTABLE`, and `IN_GLOBAL`) and process code blocks [reccmp/parser/parser.py:43-55](). Preprocessing and tokenization are handled prior to state analysis via functions like `tokenize_code_file()` and `resolve_preprocessor()` [reccmp/parser/tokenizer.py:1-12]().

### Parsing and Tokenization Pipeline

```mermaid
graph LR
    subgraph "NaturalLanguageSpace"
        Text["Source Text"]
    end

    subgraph "CodeEntitySpace"
        Tokenizer["tokenize_code_file()"]
        Tokens["CodeToken List"]
        Parser["DecompParser.state"]
        Symbols["ParserSymbol Collection"]

        Text --> Tokenizer
        Tokenizer --> Tokens
        Tokens --> Parser
        Parser --> Symbols
    end
```
Sources: [reccmp/parser/tokenizer.py:1-12](), [reccmp/parser/parser.py:89-132]()

For detailed documentation on the tokenizer state machine, `DecompLinter` validation rules, and symbol aggregation, see [Parser and Linter Internals](#2.2).

Sources: [reccmp/parser/parser.py:43-132](), [reccmp/parser/tokenizer.py:1-60](), [tests/test_tokenizer_ppc.py:1-40]()

---

