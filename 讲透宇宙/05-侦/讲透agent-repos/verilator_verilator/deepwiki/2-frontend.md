<!-- source: DeepWiki mcp.deepwiki.com · repo verilator/verilator · page 2 Frontend · fetched 2026-11-19 -->

# Frontend

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Changes](Changes)
- [include/verilated_funcs.h](include/verilated_funcs.h)
- [include/verilated_types.h](include/verilated_types.h)
- [src/V3Ast.cpp](src/V3Ast.cpp)
- [src/V3Ast.h](src/V3Ast.h)
- [src/V3AstNodeDType.h](src/V3AstNodeDType.h)
- [src/V3AstNodeExpr.h](src/V3AstNodeExpr.h)
- [src/V3AstNodeOther.h](src/V3AstNodeOther.h)
- [src/V3AstNodes.cpp](src/V3AstNodes.cpp)
- [src/V3Const.cpp](src/V3Const.cpp)
- [src/V3EmitCFunc.cpp](src/V3EmitCFunc.cpp)
- [src/V3EmitCFunc.h](src/V3EmitCFunc.h)
- [src/V3File.cpp](src/V3File.cpp)
- [src/V3File.h](src/V3File.h)
- [src/V3LinkDot.cpp](src/V3LinkDot.cpp)
- [src/V3LinkParse.cpp](src/V3LinkParse.cpp)
- [src/V3Number.cpp](src/V3Number.cpp)
- [src/V3Number.h](src/V3Number.h)
- [src/V3Param.cpp](src/V3Param.cpp)
- [src/V3ParseImp.cpp](src/V3ParseImp.cpp)
- [src/V3ParseImp.h](src/V3ParseImp.h)
- [src/V3PreLex.h](src/V3PreLex.h)
- [src/V3PreLex.l](src/V3PreLex.l)
- [src/V3PreProc.cpp](src/V3PreProc.cpp)
- [src/V3PreProc.h](src/V3PreProc.h)
- [src/V3String.cpp](src/V3String.cpp)
- [src/V3String.h](src/V3String.h)
- [src/V3SymTable.h](src/V3SymTable.h)
- [src/V3Task.cpp](src/V3Task.cpp)
- [src/V3Width.cpp](src/V3Width.cpp)
- [src/flexfix](src/flexfix)
- [src/verilog.l](src/verilog.l)
- [src/verilog.y](src/verilog.y)
- [test_regress/t/t_pipe_filter.out](test_regress/t/t_pipe_filter.out)
- [test_regress/t/t_preproc.out](test_regress/t/t_preproc.out)
- [test_regress/t/t_preproc.v](test_regress/t/t_preproc.v)
- [test_regress/t/t_preproc_comments.out](test_regress/t/t_preproc_comments.out)
- [test_regress/t/t_preproc_def09.out](test_regress/t/t_preproc_def09.out)
- [test_regress/t/t_preproc_defines.out](test_regress/t/t_preproc_defines.out)

</details>



The Frontend processes raw Verilog and SystemVerilog source files and constructs an Abstract Syntax Tree (AST) representation used by the rest of the compiler. It consists of preprocessing, lexical analysis, parsing, and initial AST building stages.

For child pages covering specific subsystems in detail, see:
- [Preprocessor System](#2.1) — Covers `V3PreProc`, `V3PreLex`, and macro/file handling.
- [Parser and Lexer](#2.2) — Covers `verilog.l`, `verilog.y`, and `V3ParseGrammar`.
- [AST Structure](#2.3) — Covers `AstNode`, visitor patterns, and `astgen`.
- [Number Representation](#2.4) — Covers `V3Number` and 4-state logic.
- [Error Handling System](#2.5) — Covers `V3Error` and `FileLine`.

## Overview

The Frontend transforms textual source code into `AstNode` structures through sequential compilation phases [src/V3Parse.h:1-50]():

1.  **Preprocessing**: `V3PreProc` expands macros, processes `include` directives, and handles conditional compilation. For details, see [Preprocessor System](#2.1).
2.  **Lexical Analysis**: Flex-generated code from `src/verilog.l` tokenizes the preprocessed text [src/verilog.l:34-36](). For details, see [Parser and Lexer](#2.2).
3.  **Parsing**: Bison-generated code from `src/verilog.y` parses tokens into AST nodes via `V3ParseGrammar`. For details, see [Parser and Lexer](#2.2).

The final output of the Frontend is an `AstNetlist` root node containing `AstNodeModule` instances representing the design hierarchy [src/V3Ast.h:1-50]().

### Frontend Data Flow

Title: "Frontend System Data Flow and Code Entities"
```mermaid
graph TB
    SRC["Source Files (.v/.sv)"]
    VLTFILE["Control Files (.vlt)"]
    
    subgraph "V3Parse System"
        PREPROC["V3PreProc::preprocess()"]
        PRELEX["V3PreLex::lex()"]
        
        FLEXLEX["yylex() (src/verilog.l)"]
        BISONPARSE["yyparse() (src/verilog.y)"]
        
        PARSEIMP["V3ParseImp (src/V3ParseImp.h)"]
        GRAMMAR["V3ParseGrammar (src/V3ParseGrammar.h)"]
    end
    
    subgraph "AST Entities"
        ASTNET["AstNetlist (src/V3Ast.h)"]
        ASTMOD["AstNodeModule (src/V3Ast.h)"]
    end
    
    SRC --> PREPROC
    VLTFILE --> PREPROC
    PREPROC --> PRELEX
    PRELEX --> FLEXLEX
    FLEXLEX --> BISONPARSE
    BISONPARSE --> PARSEIMP
    PARSEIMP --> GRAMMAR
    GRAMMAR --> ASTNET
    ASTNET --> ASTMOD
```

Sources: [src/V3Parse.h:1-50](), [src/V3ParseImp.h:1-100](), [src/verilog.l:34-36]()

## Preprocessing

The preprocessing stage manages source text transformation prior to tokenization. It evaluates preprocessor directives such as `` `define ``, `` `ifdef ``, `` `include ``, and handles file inclusion and dependency tracking. 

For detailed information on `V3PreProc`, `V3PreLex`, and `V3PreShell`, see [Preprocessor System](#2.1).

Sources: [src/V3PreProc.cpp:1-500](), [src/V3PreLex.l:1-100]()

## Lexical Analysis

Lexical analysis uses a Flex specification (`src/verilog.l`) to break the preprocessed stream into tokens recognized by the parser [src/verilog.l:1-100]() [src/verilog.l:34-36](). The lexer interacts with `V3ParseImp` to manage file locations and token values.

For detailed documentation on token recognition and lexer states, see [Parser and Lexer](#2.2).

Sources: [src/verilog.l:1-1000](), [src/V3ParseImp.h:50-150]()

## Parsing and AST Construction

The Bison parser (`src/verilog.y`) defines the SystemVerilog grammar and constructs the AST [src/verilog.y:1-100]() [src/verilog.y:164-170](). Grammar rule actions invoke helper methods on `V3ParseGrammar` to instantiate nodes like `AstVar`, `AstAssign`, and `AstAlways`.

For detailed coverage of grammar rules and AST builders, see [Parser and Lexer](#2.2).

Sources: [src/verilog.y:1-7000](), [src/V3ParseGrammar.h:1-200]()

## AST Structure

`AstNode` serves as the abstract base class for all nodes in the Verilator AST [src/V3Ast.h:125-138](). Nodes are organized into categories including expressions (`AstNodeExpr`), statements (`AstNodeStmt`), and data types (`AstNodeDType`). Code generation for node classes is automated via `astgen` [src/V3AstNodes.cpp:28-30]().

### AST Node Hierarchy Classification

Title: "AstNode Class Hierarchy and Code Entities"
```mermaid
graph TB
    ASTNODE["AstNode (src/V3Ast.h)"]
    
    EXPR["AstNodeExpr (src/V3AstNodeExpr.h)"]
    STMT["AstNodeStmt (src/V3Ast.h)"]
    DTYPE["AstNodeDType (src/V3Ast.h)"]
    MODULE["AstNodeModule (src/V3Ast.h)"]
    
    ADD["AstAdd (src/V3Ast.h)"]
    CONST["AstConst (src/V3Ast.h)"]
    VARREF["AstVarRef (src/V3Ast.h)"]
    
    ASSIGN["AstAssign (src/V3Ast.h)"]
    IF["AstIf (src/V3Ast.h)"]
    ALWAYS["AstAlways (src/V3Ast.h)"]
    
    ASTNODE --> EXPR
    ASTNODE --> STMT
    ASTNODE --> DTYPE
    ASTNODE --> MODULE
    
    EXPR --> ADD
    EXPR --> CONST
    EXPR --> VARREF
    
    STMT --> ASSIGN
    STMT --> IF
    STMT --> ALWAYS
```

For detailed documentation on node relationships, visitors, user fields, and broken-link checks, see [AST Structure](#2.3).

Sources: [src/V3Ast.h:1-150](), [src/V3AstNodeExpr.h:1-100](), [src/V3AstNodes.cpp:1-50]()

## Number Representation

Numeric literals and constants are handled by `V3Number`, which supports 4-state logic (0, 1, X, Z), arbitrary bit widths, strings, and real numbers [src/V3Number.h:1-50](). It interacts closely with constant folding passes (`V3Const`) [src/V3Const.cpp:1-50]().

For detailed mechanics of width storage and arithmetic operations, see [Number Representation](#2.4).

Sources: [src/V3Number.h:1-100](), [src/V3Const.cpp:1-60]()

## Error Handling System

The error handling infrastructure uses `V3Error` and `FileLine` to report syntax errors, warnings, and source locations [src/V3FileLine.h:1-50](). Every `AstNode` retains a `FileLine` reference [src/V3Ast.h:125-130]() to ensure accurate reporting through subsequent compilation stages.

For detailed information on warning suppression, error codes, and message formatting, see [Error Handling System](#2.5).

Sources: [src/V3Error.h:1-50](), [src/V3FileLine.h:1-50]()

## Initial Symbol Table Construction

The parser establishes preliminary variable and module declarations. When declarations are processed, helper macros invoke `V3ParseGrammar::createVariable()` to build `AstVar` nodes [src/verilog.y:115-117]() within module scopes. Full symbol resolution across file boundaries occurs later in linking passes such as `V3LinkDot` [src/V3LinkDot.cpp:16-29]().

Sources: [src/verilog.y:90-130](), [src/V3LinkDot.cpp:16-29](), [src/V3LinkParse.cpp:1-50]()

---

