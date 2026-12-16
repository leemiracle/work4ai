<!-- source: DeepWiki mcp.deepwiki.com · repo pydantic/monty · extra page Parser · fetched 2026-11-25 -->

# Parser

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/monty/src/bytecode/builder.rs](crates/monty/src/bytecode/builder.rs)
- [crates/monty/src/bytecode/compiler.rs](crates/monty/src/bytecode/compiler.rs)
- [crates/monty/src/bytecode/op.rs](crates/monty/src/bytecode/op.rs)
- [crates/monty/src/dump_format.rs](crates/monty/src/dump_format.rs)
- [crates/monty/src/exception_private.rs](crates/monty/src/exception_private.rs)
- [crates/monty/src/expressions.rs](crates/monty/src/expressions.rs)
- [crates/monty/src/intern.rs](crates/monty/src/intern.rs)
- [crates/monty/src/object_bridge.rs](crates/monty/src/object_bridge.rs)
- [crates/monty/src/parse.rs](crates/monty/src/parse.rs)
- [crates/monty/src/prepare.rs](crates/monty/src/prepare.rs)
- [crates/monty/src/types/mod.rs](crates/monty/src/types/mod.rs)
- [crates/monty/src/types/type.rs](crates/monty/src/types/type.rs)
- [crates/monty/tests/parse_errors.rs](crates/monty/tests/parse_errors.rs)
- [pyproject.toml](pyproject.toml)

</details>



## Purpose and Scope

The **Parser** transforms Python source code into Monty's intermediate Abstract Syntax Tree (AST) representation. This page documents the parsing phase, which is the first step in Monty's compilation pipeline (`crates/monty/src/parse.rs`). For the subsequent name resolution phase, see [Name Resolution and Preparation](3.2.2). For bytecode generation, see [Bytecode Compiler](3.2.3).

The parser does not execute code or resolve variable names to namespace indices—it only performs syntactic analysis and builds an unprepared AST with interned string references and depth-limit validation.

Sources: [crates/monty/src/parse.rs:1-40]()

## Overview

The parser is implemented in `crates/monty/src/parse.rs` and serves as a bridge between Ruff's Python parser and Monty's compilation pipeline. It performs four primary functions:

1. **Syntax Analysis**: Uses `ruff_python_parser::parse_module` to generate a validated AST [crates/monty/src/parse.rs:13-15]().
2. **Depth Limiting**: Enforces `MAX_NESTING_DEPTH` to prevent stack overflows during recursive AST traversal [crates/monty/src/parse.rs:34-47]().
3. **AST Transformation**: Converts Ruff's AST nodes to Monty's intermediate `ParseNode` and `RawFunctionDef` representation [crates/monty/src/parse.rs:141-156]().
4. **String Interning**: Deduplicates strings, bytes, and long integers via `CompileInterns` and `StringId` for efficient storage [crates/monty/src/intern.rs:1-5](), [crates/monty/src/parse.rs:26-26]().

Sources: [crates/monty/src/intern.rs:1-5](), [crates/monty/src/parse.rs:1-177]()

## Parser Architecture

Title: "Parser Architecture and Data Flow"

```mermaid
graph TB
    subgraph "Input Space"
        CODE["CodeString: \"Python source\""]
        FILENAME["FileName: \"test.py\""]
    end
    
    subgraph "Parser State"
        INTERNER["CompileInterns<br/>intern(str) -> StringId"]
        DEPTH["MAX_NESTING_DEPTH<br/>(200 Release / 30 Debug)"]
    end
    
    subgraph "Ruff Integration"
        RUFF["ruff_python_parser::parse_module"]
        RUFFAST["RuffAST: ast::Stmt"]
    end
    
    subgraph "AST Transformation"
        PARSESTMT["ParseNode: Node<RawFunctionDef>"]
        RAWFUNC["RawFunctionDef: ParsedSignature"]
    end
    
    subgraph "Output Space"
        RESULT["ParseResult: Vec<ParseNode>"]
    end
    
    CODE --> RUFF
    RUFF --> RUFFAST
    RUFFAST --> DEPTH
    RUFFAST --> INTERNER
    
    INTERNER --> PARSESTMT
    DEPTH --> PARSESTMT
    
    PARSESTMT --> RAWFUNC
    PARSESTMT --> RESULT
    INTERNER --> RESULT
```

**Diagram: Parser Architecture and Data Flow**

The parser maintains an interner during the process to ensure that every identifier or literal string encountered is stored exactly once [crates/monty/src/parse.rs:26-26](). The resulting `ParseNode` structures are essentially `Node<RawFunctionDef>`, where function bodies are kept as raw lists of statements until the preparation phase [crates/monty/src/parse.rs:141-156]().

Sources: [crates/monty/src/parse.rs:13-177](), [crates/monty/src/expressions.rs:50-61]()

## Ruff Integration and Depth Limiting

Monty delegates low-level syntax parsing to [Ruff's Python parser](https://github.com/astral-sh/ruff), a production-grade Rust implementation [crates/monty/src/parse.rs:13-15]().

### Depth Limiting
To protect against stack overflows from deeply nested structures (e.g., `((((x,),),),)`), Monty enforces `MAX_NESTING_DEPTH`:
* **Release builds**: 200 (matching CPython's limit for nested parentheses) [crates/monty/src/parse.rs:41-42]().
* **Debug builds**: 30 (conservative limit due to larger stack frames) [crates/monty/src/parse.rs:46-47]().

Exceeding these limits during AST construction results in a `SyntaxError` [crates/monty/src/bytecode/compiler.rs:98-105](). This prevents malicious or accidental source code from exhausting the Rust call stack before runtime resource limits take effect [crates/monty/src/bytecode/compiler.rs:119-128]().

Sources: [crates/monty/src/parse.rs:34-47](), [crates/monty/src/bytecode/compiler.rs:98-128]()

## String Interning

The parser interns all string-like data to reduce memory usage and enable fast equality comparisons via integer IDs. The interner modules handle unique strings, bytes, and long integers [crates/monty/src/intern.rs:1-5]().

| Type | ID Type | Logic |
| :--- | :--- | :--- |
| **Strings** | `StringId` | Uses `u32` to store indices. Offsets distinguish ASCII, Static, and Dynamic strings [crates/monty/src/intern.rs:45-88](). |
| **Bytes** | `BytesId` | Stores unique byte sequences [crates/monty/src/intern.rs:3-5](). |
| **Large Ints** | `LongIntId` | Stores `BigInt` values that exceed standard integer ranges [crates/monty/src/intern.rs:3-5](). |

Interning happens during the conversion from Ruff AST to Monty AST:
* Identifiers (`Identifier`) use interned `StringId` [crates/monty/src/expressions.rs:71-78]().
* Module imports use `StringId` for module names [crates/monty/src/expressions.rs:123-127]().
* Function parameter names are interned [crates/monty/src/parse.rs:77-80]().

Sources: [crates/monty/src/intern.rs:1-88](), [crates/monty/src/expressions.rs:71-135](), [crates/monty/src/parse.rs:77-80]()

## Parse Result Structure

Title: "AST Entity Relationships"

```mermaid
graph TD
    subgraph "ParseResult Entity"
        PR["ParseResult"]
        PR_NODES["nodes: Vec<ParseNode>"]
        PR_INT["interner: CompileInterns"]
    end

    subgraph "RawFunctionDef Entity"
        RFD["RawFunctionDef"]
        RFD_NAME["name: Identifier"]
        RFD_SIG["signature: ParsedSignature"]
        RFD_BODY["body: Vec<ParseNode>"]
    end

    PR --> PR_NODES
    PR --> PR_INT
    PR_NODES --> RFD
    RFD --> RFD_NAME
    RFD --> RFD_SIG
    RFD --> RFD_BODY
    RFD_BODY -. "recursive" .-> RFD
```

**Diagram: AST Entity Relationships**

The parse result contains a vector of `ParseNode`, which is a type alias for `Node<RawFunctionDef>` [crates/monty/src/parse.rs:141-156](). This structure is "unprepared" because names have not yet been resolved to specific namespace slots; they are still just `Identifier` objects containing a `StringId` and a `NameScope::Local` default [crates/monty/src/expressions.rs:71-94]().

Sources: [crates/monty/src/parse.rs:141-156](), [crates/monty/src/expressions.rs:71-94]()

## Function Definitions and Signatures

Function definitions are parsed into `RawFunctionDef` structs [crates/monty/src/parse.rs:141-156](). The `ParsedSignature` captures the parameter structure:

* **Positional-only**: `pos_args` (parameters before `/`) [crates/monty/src/parse.rs:91-94]().
* **Positional-or-keyword**: `args` [crates/monty/src/parse.rs:95-96]().
* **Variadic**: `var_args` (`*args`) and `var_kwargs` (`**kwargs`) [crates/monty/src/parse.rs:97-101]().
* **Keyword-only**: `kwargs` (parameters after `*`) [crates/monty/src/parse.rs:98-100]().

Default values are stored as `Option<ExprLoc>`, which are evaluated at definition time during the preparation phase [crates/monty/src/parse.rs:77-83]().

Sources: [crates/monty/src/parse.rs:77-133]()

## Supported and Unsupported Syntax

Monty supports a significant subset of Python but rejects several constructs at parse time to maintain sandbox integrity or simplify the implementation.

### Future Imports
Monty handles `from __future__ import ...` as compiler directives. Supported features (like `annotations`, `print_function`) are validated via `SUPPORTED_FUTURES` [crates/monty/src/parse.rs:52-67](). However, `barry_as_FLUFL` is explicitly rejected via `UNSUPPORTED_FUTURES` [crates/monty/src/parse.rs:69-74]().

### Rejected Constructs
The parser/compiler will raise `NotImplementedError` or `SyntaxError` for:
* **Yield Expressions**: Generators are not implemented [crates/monty/tests/parse_errors.rs:14-18]().
* **Class Inheritance**: Only simple classes without base classes are allowed [crates/monty/tests/parse_errors.rs:67-74]().
* **Walrus Operator in Classes**: `x = (y := 5)` inside a class body is rejected [crates/monty/tests/parse_errors.rs:77-87]().
* **Method Decorators**: `@staticmethod` and `@classmethod` are currently unavailable [crates/monty/tests/parse_errors.rs:100-108]().

Sources: [crates/monty/src/parse.rs:52-74](), [crates/monty/tests/parse_errors.rs:14-108]()

## Code Location Tracking

Every node in the AST is associated with a `CodeRange`, which is derived from Ruff's `TextRange` [crates/monty/src/parse.rs:13-17](). This range is used to generate accurate tracebacks and error messages during both compilation and runtime [crates/monty/src/bytecode/compiler.rs:98-105]().

Sources: [crates/monty/src/parse.rs:13-17](), [crates/monty/src/bytecode/compiler.rs:98-105]()

---

