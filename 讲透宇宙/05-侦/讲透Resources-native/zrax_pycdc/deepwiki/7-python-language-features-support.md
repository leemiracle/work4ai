<!-- source: DeepWiki mcp.deepwiki.com · repo zrax/pycdc · page 7 Python Language Features Support · fetched 2026-11-16 -->

# Python Language Features Support

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ASTNode.cpp](ASTNode.cpp)
- [ASTNode.h](ASTNode.h)
- [ASTree.cpp](ASTree.cpp)
- [scripts/token_dump](scripts/token_dump)
- [tests/compiled/async_for.3.7.pyc](tests/compiled/async_for.3.7.pyc)
- [tests/compiled/binary_slice.3.12.pyc](tests/compiled/binary_slice.3.12.pyc)
- [tests/compiled/f-string.3.7.pyc](tests/compiled/f-string.3.7.pyc)
- [tests/compiled/load_classderef.3.4.pyc](tests/compiled/load_classderef.3.4.pyc)
- [tests/compiled/op_precedence.2.7.pyc](tests/compiled/op_precedence.2.7.pyc)
- [tests/compiled/op_precedence.3.10.pyc](tests/compiled/op_precedence.3.10.pyc)
- [tests/compiled/op_precedence.3.5.pyc](tests/compiled/op_precedence.3.5.pyc)
- [tests/compiled/store_slice.3.12.pyc](tests/compiled/store_slice.3.12.pyc)
- [tests/compiled/test_exception_match_py311.3.11.pyc](tests/compiled/test_exception_match_py311.3.11.pyc)
- [tests/compiled/unicode_future.2.6.pyc](tests/compiled/unicode_future.2.6.pyc)
- [tests/compiled/unicode_future.2.7.pyc](tests/compiled/unicode_future.2.7.pyc)
- [tests/compiled/variable_annotations.3.8.pyc](tests/compiled/variable_annotations.3.8.pyc)
- [tests/compiled/yield_from.3.5.pyc](tests/compiled/yield_from.3.5.pyc)
- [tests/compiled/yield_from.3.7.pyc](tests/compiled/yield_from.3.7.pyc)
- [tests/compiled/yield_from.3.9.pyc](tests/compiled/yield_from.3.9.pyc)
- [tests/input/async_for.py](tests/input/async_for.py)
- [tests/input/binary_slice.py](tests/input/binary_slice.py)
- [tests/input/f-string.py](tests/input/f-string.py)
- [tests/input/load_classderef.py](tests/input/load_classderef.py)
- [tests/input/loop_try_except.py](tests/input/loop_try_except.py)
- [tests/input/op_precedence.py](tests/input/op_precedence.py)
- [tests/input/store_slice.py](tests/input/store_slice.py)
- [tests/input/test_exception_match_py311.py](tests/input/test_exception_match_py311.py)
- [tests/input/variable_annotations.py](tests/input/variable_annotations.py)
- [tests/tokenized/async_for.txt](tests/tokenized/async_for.txt)
- [tests/tokenized/binary_slice.txt](tests/tokenized/binary_slice.txt)
- [tests/tokenized/f-string.txt](tests/tokenized/f-string.txt)
- [tests/tokenized/load_classderef.txt](tests/tokenized/load_classderef.txt)
- [tests/tokenized/loop_try_except.txt](tests/tokenized/loop_try_except.txt)
- [tests/tokenized/op_precedence.txt](tests/tokenized/op_precedence.txt)
- [tests/tokenized/store_slice.txt](tests/tokenized/store_slice.txt)
- [tests/tokenized/test_exception_match_py311.txt](tests/tokenized/test_exception_match_py311.txt)
- [tests/tokenized/variable_annotations.txt](tests/tokenized/variable_annotations.txt)
- [tests/xfail/loop_try_except.3.7.pyc](tests/xfail/loop_try_except.3.7.pyc)

</details>



## Purpose and Scope

This document details the Python language features supported by the pycdc decompiler. It provides information about which Python syntax constructs and language elements can be successfully reconstructed from bytecode into an Abstract Syntax Tree (AST) and subsequently back to source code. For details on how specific features are implemented, see the child pages:
* [Control Flow and Exception Handling](#7.1)
* [Functions, Classes, and Modern Python Features](#7.2)

## Overview of Feature Support

The pycdc decompiler supports a wide range of Python language features across versions 1.x through 3.13. The system relies on a mapping between bytecode instructions and `ASTNode` types defined in `ASTNode.h`.

### AST System Mapping
The following diagram bridges the "Natural Language" Python features to the internal "Code Entity" `ASTNode` types used to represent them.

**Diagram: Python Feature to AST Node Mapping**
```mermaid
graph TD
    subgraph "Python Syntax Space"
        IfElse["if / else / ternary"]
        Loops["for / while / async for"]
        Ops["+ / - / * / @ / <<"]
        Slices["obj[1:3] / obj[:]"]
        Strings["f-strings / literals"]
    end

    subgraph "Code Entity Space (ASTNode.h)"
        ASTTernary["ASTTernary"]
        ASTBlock["ASTBlock (BLK_IF, BLK_ELSE)"]
        ASTIterBlock["ASTIterBlock"]
        ASTBinary["ASTBinary"]
        ASTSlice["ASTSlice"]
        ASTJoinedStr["ASTJoinedStr"]
        ASTFormattedValue["ASTFormattedValue"]
    end

    IfElse --> ASTTernary
    IfElse --> ASTBlock
    Loops --> ASTIterBlock
    Ops --> ASTBinary
    Slices --> ASTSlice
    Strings --> ASTJoinedStr
    Strings --> ASTFormattedValue

    style ASTTernary stroke-dasharray: 5 5
```
Sources: [ASTNode.h:12-25](), [ASTree.cpp:53-74]()

## Core Language Features

### Expressions and Operators
Pycdc supports a full suite of unary, binary, and comparison operators. These are handled by `ASTUnary`, `ASTBinary`, and `ASTCompare` respectively.

| Feature | Code Entity | Implementation Detail |
|---------|-------------|-----------------------|
| **Unary Ops** | `ASTUnary` | Handles `+`, `-`, `~`, `not`. [ASTNode.cpp:19-25]() |
| **Binary Ops** | `ASTBinary` | Handles arithmetic, bitwise, and matrix multiplication (`@`). [ASTNode.cpp:29-39]() |
| **Inplace Ops** | `ASTBinary` | Supports `+=`, `-=`, `*=`, etc. via `is_inplace()`. [ASTNode.h:151]() |
| **Comparisons** | `ASTCompare` | Reconstructs `<`, `<=`, `==`, `!=`, `in`, `is`. [ASTNode.cpp:167-174]() |

### Slicing and Subscripting
The decompiler distinguishes between simple indexing and complex slicing.
* **Subscripts**: Handled via `NODE_SUBSCR`. [ASTNode.h:16]()
* **Slices**: `ASTSlice` supports various slice formats (`obj[:]`, `obj[1:]`, `obj[:2]`, `obj[1:2]`). [ASTNode.h:181-189]()
* **Store Slicing**: Supported via `ASTStore` where the destination is an `ASTSlice`. [tests/input/store_slice.py:3-6]()

Sources: [ASTNode.h:109-189](), [ASTNode.cpp:19-174]()

## Advanced and Modern Features

### F-Strings (Python 3.6+)
F-strings are reconstructed using a combination of `ASTJoinedStr` and `ASTFormattedValue`. The decompiler handles complex interpolations, including lambda expressions and format specifiers.

**Diagram: F-String AST Structure**
```mermaid
graph TD
    subgraph "ASTNode Hierarchy"
        JS["ASTJoinedStr (NODE_JOINEDSTR)"]
        FV["ASTFormattedValue (NODE_FORMATTEDVALUE)"]
        CONST["ASTObject (Literal String)"]
    end

    JS -->|"contains list of"| JS_List["ASTNodeList"]
    JS_List --> FV
    JS_List --> CONST
    FV -->|"expression"| EXPR["ASTNode (e.g., ASTBinary)"]
    FV -->|"format_spec"| FS["ASTNode (Optional)"]
```
Sources: [ASTNode.h:18-21](), [ASTree.cpp:10-16](), [tests/input/f-string.py:21-31]()

### Async/Await and Generators
Pycdc supports the evolution of Python's asynchronous model:
* **Generators**: Reconstructs `yield` and `yield from` using `ASTReturn` with specific `RetType` enums. [ASTNode.h:206-221]()
* **Async Control Flow**: Supports `async def`, `await` (`NODE_AWAITABLE`), and `async for` (`BLK_AS_FOR`). [ASTNode.h:18](), [ASTNode.cpp:205]()

Sources: [ASTNode.h:206-221](), [tests/input/async_for.py:1-38]()

### Exception Handling (Python 3.11+)
The decompiler has been updated to support the "zero-cost" exception handling introduced in Python 3.11, which uses an exception table instead of explicit `SETUP_FINALLY` opcodes.
* **Exception Tables**: Parsed in `BuildFromCode` using `code->exceptionTableEntries()`. [ASTree.cpp:99-101]()
* **Block Reconstruction**: Logic in `BuildFromCode` uses these entries to inject `ASTContainerBlock` and `ASTBlock::BLK_TRY` at the correct offsets. [ASTree.cpp:117-141]()

For more details, see [Control Flow and Exception Handling](#7.1).

## Limitations and Known Issues

1.  **Nested F-Strings**: Currently not supported. [ASTree.cpp:15]()
2.  **F-String Backslashes**: Expressions within f-strings containing backslashes are not supported due to Python language restrictions often not being mirrored in bytecode. [ASTree.cpp:14]()
3.  **Complex Control Flow**: Certain combinations of `try/except` inside loops (especially with `continue`) are marked as known failures (`xfail`). [tests/xfail/loop_try_except.3.7.pyc]()

Sources: [ASTree.cpp:10-15](), [tests/xfail/loop_try_except.3.7.pyc]()

---

