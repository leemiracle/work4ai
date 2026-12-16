<!-- source: DeepWiki mcp.deepwiki.com · repo HaxeFoundation/haxe · page 6 Parser · fetched 2026-11-17 -->

# Parser

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/compiler/displayOutput.ml](src/compiler/displayOutput.ml)
- [src/compiler/displayProcessing.ml](src/compiler/displayProcessing.ml)
- [src/context/display/diagnostics.ml](src/context/display/diagnostics.ml)
- [src/context/display/diagnosticsPrinter.ml](src/context/display/diagnosticsPrinter.ml)
- [src/context/display/displayEmitter.ml](src/context/display/displayEmitter.ml)
- [src/context/display/displayException.ml](src/context/display/displayException.ml)
- [src/context/display/displayFields.ml](src/context/display/displayFields.ml)
- [src/context/display/displayJson.ml](src/context/display/displayJson.ml)
- [src/context/display/displayToplevel.ml](src/context/display/displayToplevel.ml)
- [src/core/ast.ml](src/core/ast.ml)
- [src/core/display/completionItem.ml](src/core/display/completionItem.ml)
- [src/core/displayTypes.ml](src/core/displayTypes.ml)
- [src/core/json/genjson.ml](src/core/json/genjson.ml)
- [src/core/type.ml](src/core/type.ml)
- [src/syntax/lexer.ml](src/syntax/lexer.ml)
- [src/syntax/parser.ml](src/syntax/parser.ml)
- [src/syntax/parserEntry.ml](src/syntax/parserEntry.ml)
- [src/syntax/reification.ml](src/syntax/reification.ml)
- [src/typing/typeloadParse.ml](src/typing/typeloadParse.ml)
- [src/typing/typerDisplay.ml](src/typing/typerDisplay.ml)
- [std/haxe/macro/Expr.hx](std/haxe/macro/Expr.hx)
- [std/haxe/macro/ExprTools.hx](std/haxe/macro/ExprTools.hx)
- [std/haxe/macro/Printer.hx](std/haxe/macro/Printer.hx)
- [tests/unit/src/unit/TestMacro.hx](tests/unit/src/unit/TestMacro.hx)
- [tests/unit/src/unit/issues/Issue8859.hx](tests/unit/src/unit/issues/Issue8859.hx)

</details>



The Parser is a core component of the Haxe compiler responsible for transforming Haxe source code into an Abstract Syntax Tree (AST). It sits at the beginning of the compilation pipeline, processing source code before it's passed to the typing system. This document explains the architecture and operation of the Parser system.

For information about the AST representation itself, see [AST](#6.2).

## Parser System Architecture

The Parser system consists of several interconnected components that work together to transform Haxe source code into an AST. The entry point for this process is typically managed by `ParserEntry.parse` which coordinates the lexer and the grammar rules.

Title: Parser System Interaction
```mermaid
graph TD
    subgraph "Parser System"
        LEX["Lexer.lexer_ctx"]
        PAR["Parser (parser.ml)"]
        CTX["parser_ctx"]
        CONF["parser_config"]
        ENTRY["ParserEntry.parse"]
        AST["Ast.expr"]
        ERR["Parser.error_msg"]
        PREPROC["ParserEntry.condition_handler"]
    end
    
    SRC["Haxe Source Code"] --> LEX
    LEX -->|"token stream"| PAR
    CTX --> PAR
    CONF --> CTX
    PAR --> AST
    PAR --> ERR
    ENTRY --> PAR
    PREPROC -->|"conditional blocks"| PAR
    AST --> OUT["AST for Type System"]
```

Sources: [src/syntax/parser.ml:84-154](), [src/syntax/parserEntry.ml:212-216]()

### Key Components

1.  **Lexer**: Converts source code into tokens such as keywords, identifiers, literals, and operators. [src/syntax/lexer.ml:126-137]()
2.  **Parser**: Processes tokens according to grammar rules to build the AST. [src/syntax/parser.ml:1-20]()
3.  **Parser Context**: Maintains state during parsing, including the `lexer_ctx`, syntax errors, and documentation via the `parser_ctx` record. [src/syntax/parser.ml:84-95]()
4.  **Parser Config**: Configuration settings for the parser, such as `defines` and `display_mode`. [src/syntax/parser.ml:75-82]()
5.  **Parser Entry Points**: Entry points for parsing files or expressions via `ParserEntry`. [src/syntax/parserEntry.ml:212-217]()
6.  **AST Builder**: Functions and types defined in `Ast` to create the tree structure. [src/core/ast.ml:209-240]()
7.  **Error Handling**: Detection and reporting of syntax errors using the `error_msg` type. [src/syntax/parser.ml:30-40]()
8.  **Preprocessor**: Handles conditional compilation directives via the `condition_handler`. [src/syntax/parserEntry.ml:122-190]()

## Lexical Analysis

The lexer is the first step in the parsing process. It scans the source code character by character and converts it into tokens. The parser consumes these tokens through a stream interface.

Title: Lexical Pipeline
```mermaid
flowchart LR
    subgraph "Lexical Analysis (lexer.ml)"
        direction LR
        CODE["Source Code"] --> SCAN["Sedlexing.lexbuf"]
        SCAN --> MATCH["Lexer.keywords"]
        MATCH --> TOK["Ast.token stream"]
    end
    
    TOK --> PARSE["Parser (parser.ml)"]
```

Sources: [src/syntax/lexer.ml:126-137](), [src/syntax/parser.ml:178-184]()

### Token Types

Tokens include keywords, identifiers, and various operators defined in the core `Ast` module. [src/core/ast.ml:116-142]()

## Parser Context and Configuration

The `parser_ctx` maintains the mutable state of the parsing session, including cached tokens for lookahead and accumulated syntax errors. [src/syntax/parser.ml:84-95]()

```ocaml
type parser_ctx = {
    lexer_ctx : Lexer.lexer_ctx;
    mutable syntax_errors : (error_msg * pos) list;
    mutable last_doc : (string * int) option;
    in_macro : bool;
    code : Sedlexing.lexbuf;
    mutable had_resume : bool;
    mutable delayed_syntax_completion : syntax_completion_on option;
    cache : (token * pos) DynArray.t;
    config : parser_config;
}
```

The `parser_config` controls behavior like display mode for IDEs and preprocessor defines. [src/syntax/parser.ml:75-82]()

Sources: [src/syntax/parser.ml:75-95]()

## Recursive Descent Parsing

The parser processes Haxe grammar using recursive descent. Operator precedence is handled explicitly in the logic to ensure correct tree nesting. The grammar is defined in `Grammar.parse_file` and associated sub-parsers. [src/syntax/parser.ml:291-315]()

For a detailed look at the language rules, see [Grammar](#6.1).

## Error Handling

When the parser encounters a syntax error, it uses the `error_msg` type to categorize the failure. In IDE display modes, the parser attempts to recover from errors to continue providing services. [src/syntax/parser.ml:30-40]()

```ocaml
type error_msg =
    | Unexpected of token
    | Duplicate_default
    | Missing_semicolon
    | Preprocessor_error of preprocessor_error
    | Unimplemented
    | Missing_type
    | Expected of string list
    | StreamError of string
    | Custom of string
```

Sources: [src/syntax/parser.ml:97-114]()

## Preprocessor Support

The Haxe parser manages conditional compilation through the `condition_handler` class. It evaluates expressions like `#if (debug && !macro)` during the initial pass using `ParserEntry.eval`. [src/syntax/parserEntry.ml:122-190]()

```ocaml
class condition_handler = object(self)
    val mutable conditional_expressions = []
    val mutable conditional_stack = []
    val mutable depths = []

    method cond_if (e : expr) = ...
    method cond_else (p : pos) = ...
    method cond_elseif (e : expr) (p : pos) = ...
    method cond_end (p : pos) = ...
end
```

Sources: [src/syntax/parserEntry.ml:122-180](), [src/syntax/parserEntry.ml:70-106]()

## Display Mode

Display mode is a specialized state used for IDE services. It triggers specific completion logic defined by `syntax_completion`, which allows the compiler to identify what kind of identifier is expected at a specific position (e.g., a type relation like `extends` or a type declaration). [src/syntax/parser.ml:57-63]()

```ocaml
type syntax_completion =
    | SCComment
    | SCClassRelation
    | SCInterfaceRelation
    | SCTypeDecl of type_decl_completion_mode
    | SCAfterTypeFlag of decl_flag list
```

Sources: [src/syntax/parser.ml:57-63](), [src/compiler/displayOutput.ml:12-38]()

## AST Construction

The final output of the parser is an Abstract Syntax Tree. The `Ast.expr` type is the primary building block, representing everything from constants to complex function declarations. [src/core/ast.ml:240]()

Title: AST Structure
```mermaid
classDiagram
    class Expr {
        expr_def: expr_def
        pos: pos
    }
    
    class expr_def {
        EConst(constant)
        EArray(expr, expr)
        EBinop(binop, expr, expr)
        EField(expr, string, efield_kind)
        EFunction(function_kind, func)
    }
    
    Expr --> expr_def
```

Sources: [src/core/ast.ml:209-240](), [std/haxe/macro/Expr.hx:269-279]()

For details on the tree structure and utility tools, see [AST](#6.2).

## Reification

The compiler supports "reification" in macros, which allows turning Haxe code into AST nodes programmatically using the `$e{}` syntax. This is handled by `reification.ml`, which bridges the gap between raw code strings and the internal AST representation. [src/syntax/reification.ml:22-45]()

Sources: [src/syntax/reification.ml:22-140]()

## Testing and Printing

The `haxe.macro.Printer` class provides a way to convert an AST back into a human-readable string. This is used for debugging, code generation in macros, and displaying types in IDEs. [std/haxe/macro/Printer.hx:37-44]()

```haxe
public function printExpr(e:Expr)
    return switch (e.expr) {
        case EConst(c): printConstant(c);
        case EBinop(op, e1, e2): '${printExpr(e1)} ${printBinop(op)} ${printExpr(e2)}';
        // ...
    }
```

Sources: [std/haxe/macro/Printer.hx:37-304](), [std/haxe/macro/ExprTools.hx:44-45]()

---

