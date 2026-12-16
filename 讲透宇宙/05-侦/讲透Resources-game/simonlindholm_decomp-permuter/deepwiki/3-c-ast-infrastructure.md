<!-- source: DeepWiki mcp.deepwiki.com · repo simonlindholm/decomp-permuter · page 3 C AST Infrastructure · fetched 2026-11-16 -->

# C AST Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [perm_pycparser/README](perm_pycparser/README)
- [perm_pycparser/c_parser.py](perm_pycparser/c_parser.py)
- [src/ast_types.py](src/ast_types.py)
- [src/ast_util.py](src/ast_util.py)
- [src/error.py](src/error.py)
- [src/preprocess.py](src/preprocess.py)

</details>



The decomp-permuter relies on a robust C Abstract Syntax Tree (AST) infrastructure to perform semantic transformations on source code. Unlike simple text-based search-and-replace, this layer allows the permuter to understand C types, control flow, and expression hierarchies, enabling sophisticated randomization passes that preserve program logic while varying implementation details.

### Infrastructure Architecture

The following diagram illustrates how the C AST infrastructure bridges the gap between raw source code strings and the internal logic used by the Randomizer.

**From Source to Semantic AST**
```mermaid
graph TD
    subgraph "Natural Language & String Space"
        RAW_C["Raw C Source (base.c)"]
        MACRO_C["Expanded PERM Macros"]
    end

    subgraph "Code Entity Space (src/ast_util.py)"
        PARSER["CParser (perm_pycparser)"]
        FILE_AST["ca.FileAST"]
        UTIL_PARSE["parse_c()"]
        UTIL_TOC["to_c()"]
    end

    subgraph "Semantic Layer (src/ast_types.py)"
        TMAP["TypeMap"]
        RES_TYPE["resolve_typedefs()"]
        EXPR_TYPE["expr_type()"]
    end

    RAW_C -->|PERM expansion| MACRO_C
    MACRO_C --> UTIL_PARSE
    UTIL_PARSE -->|uses| PARSER
    PARSER -->|produces| FILE_AST
    FILE_AST -->|analyzed by| TMAP
    TMAP -->|informs| RES_TYPE
    RES_TYPE -->|used by| EXPR_TYPE
    FILE_AST --> UTIL_TOC
    UTIL_TOC -->|Generates| FINAL_C["Mutated C Source"]

    style RAW_C stroke-dasharray: 5 5
    style FINAL_C stroke-dasharray: 5 5
```
**Sources:** [src/ast_util.py:126-132](), [src/ast_util.py:37-40](), [src/ast_types.py:21-27](), [src/ast_types.py:102-104]()

---

## 3.1 perm_pycparser: Vendored C Parser

The permuter uses a specialized fork of `pycparser` located in `perm_pycparser/`. This version is patched to support various non-standard C syntax extensions commonly found in older or embedded compilers (e.g., GCC attributes, `asm` blocks, and specific keyword extensions).

Key components include:
*   **`c_ast`**: Defines the node classes (e.g., `ca.FuncDef`, `ca.BinaryOp`) that make up the tree.
*   **`CParser`**: The core logic for converting C text into an AST [perm_pycparser/c_parser.py:18-136]().
*   **`c_generator`**: Converts AST nodes back into C source code.

For details, see [perm_pycparser: Vendored C Parser](#3.1).

**Sources:** [perm_pycparser/README:1-5](), [perm_pycparser/c_parser.py:126-136]()

---

## 3.2 ast_util: AST Manipulation Utilities

The `ast_util` module provides the high-level API for interacting with the AST. It handles the practicalities of extracting specific functions from a file, normalizing the tree for comparison, and converting nodes back to strings.

Core utilities include:
*   **`parse_c`**: Parses source code and handles errors by providing context-aware line numbers [src/ast_util.py:126-154]().
*   **`extract_fn`**: Isolates a target function definition from a full `ca.FileAST` [src/ast_util.py:106-123]().
*   **`to_c`**: A wrapper around `PatchedCGenerator` that ensures generated code remains readable and handles special pragmas [src/ast_util.py:37-40]().
*   **`process_pragmas`**: A post-processing step that handles custom permuter directives and MWCC-specific syntax like fixed-address variables [src/ast_util.py:42-86]().

For details, see [ast_util: AST Manipulation Utilities](#3.2).

**Sources:** [src/ast_util.py:126-154](), [src/ast_util.py:106-123](), [src/ast_util.py:89-103]()

---

## 3.3 ast_types: C Type System

To perform type-safe transformations, the permuter maintains a semantic understanding of the C type system. The `ast_types` module provides tools to resolve typedefs, determine the result type of expressions, and compare types for compatibility.

Key features include:
*   **`TypeMap`**: A container that stores typedefs, variable types, and struct definitions found in the AST [src/ast_types.py:21-27]().
*   **`expr_type`**: Recursively determines the `ca.Type` of any given expression node [src/ast_types.py:102-183]().
*   **`resolve_typedefs`**: Unwraps typedef aliases to find the underlying base type [src/ast_types.py:43-51]().
*   **`pointer_decay`**: Implements standard C rules for decaying arrays and functions into pointers during analysis [src/ast_types.py:54-65]().

The `Randomizer` uses these utilities to ensure that, for example, an integer variable is only swapped with another integer-compatible expression.

For details, see [ast_types: C Type System](#3.3).

**Sources:** [src/ast_types.py:21-27](), [src/ast_types.py:43-51](), [src/ast_types.py:102-104]()

---

