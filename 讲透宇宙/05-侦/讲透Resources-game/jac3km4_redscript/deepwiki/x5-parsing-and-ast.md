<!-- source: DeepWiki mcp.deepwiki.com · repo jac3km4/redscript · extra page Parsing and AST · fetched 2026-11-16 -->

# Parsing and AST

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/compiler/backend/tests/snapshots/bytecode__bytecode@string-interp.reds.snap](crates/compiler/backend/tests/snapshots/bytecode__bytecode@string-interp.reds.snap)
- [crates/compiler/frontend/src/stages/resolution/derive_new.rs](crates/compiler/frontend/src/stages/resolution/derive_new.rs)
- [crates/compiler/frontend/src/symbols.rs](crates/compiler/frontend/src/symbols.rs)
- [crates/compiler/frontend/tests/data/inference.reds](crates/compiler/frontend/tests/data/inference.reds)
- [crates/compiler/frontend/tests/data/interpolation-error.reds](crates/compiler/frontend/tests/data/interpolation-error.reds)
- [crates/compiler/frontend/tests/snapshots/errors__compilation_errors@inference.reds.snap](crates/compiler/frontend/tests/snapshots/errors__compilation_errors@inference.reds.snap)
- [crates/compiler/frontend/tests/snapshots/errors__compilation_errors@interpolation-error.reds.snap](crates/compiler/frontend/tests/snapshots/errors__compilation_errors@interpolation-error.reds.snap)
- [crates/io/src/index.rs](crates/io/src/index.rs)
- [crates/syntax/ast/src/ast.rs](crates/syntax/ast/src/ast.rs)
- [crates/syntax/ast/src/span.rs](crates/syntax/ast/src/span.rs)
- [crates/syntax/ast/src/visitor.rs](crates/syntax/ast/src/visitor.rs)
- [crates/syntax/parser/src/lib.rs](crates/syntax/parser/src/lib.rs)
- [crates/syntax/parser/src/parser.rs](crates/syntax/parser/src/parser.rs)
- [crates/syntax/parser/src/parser/expr.rs](crates/syntax/parser/src/parser/expr.rs)
- [crates/syntax/parser/src/parser/item.rs](crates/syntax/parser/src/parser/item.rs)
- [crates/syntax/parser/src/parser/stmt.rs](crates/syntax/parser/src/parser/stmt.rs)

</details>



This document covers the lexical analysis, parsing, and Abstract Syntax Tree (AST) construction components of the REDscript compiler frontend. This includes tokenization of source code, recursive descent parsing using parser combinators, and the resulting AST data structures used by subsequent compilation phases.

For symbol resolution and type checking that operate on these ASTs, see [Symbol Management](#4.2.2). For the transformation of ASTs to intermediate representation, see [Lowering to IR](#4.2.4).

## Architecture Overview

The parsing system follows a traditional lexer-parser architecture using the `chumsky` parser combinator library. The process transforms REDscript source code through multiple stages into a structured AST representation.

**Parsing Pipeline Architecture**

```mermaid
flowchart TD
    Source["Source Code (.reds)"] --> Lexer["chumsky Lexer"]
    Lexer --> Tokens["Token Stream"]
    Tokens --> Parser["Recursive Descent Parser"]
    Parser --> AST["Abstract Syntax Tree"]
    
    subgraph "Parser Components"
        Parser --> ExprParser["expr_with_span_rec()"]
        Parser --> StmtParser["stmt_rec()"] 
        Parser --> ItemParser["item_rec()"]
        Parser --> ItemDeclParser["item_decl_rec()"]
    end
    
    subgraph "AST Node Types"
        AST --> Module["Module<'src, K>"]
        AST --> ItemDecl["ItemDecl<'src, K>"]
        AST --> Expr["Expr<'src, K>"]
        AST --> Stmt["Stmt<'src, K>"]
        AST --> Type["Type<'src, K>"]
    end
    
    Lexer --> LexErrors["Lexical Errors"]
    Parser --> ParseErrors["Parse Errors"]
    LexErrors --> ErrorReporting["Error Reporting System"]
    ParseErrors --> ErrorReporting
```

Sources: [crates/syntax/parser/src/lib.rs:75-114](), [crates/syntax/parser/src/parser.rs:71-101]()

## Lexical Analysis

The lexer transforms source text into a stream of tokens using the `chumsky` parsing library. It handles REDscript's token types including keywords, identifiers, literals, and operators.

### Token Types and Processing

The lexer produces `Token<'src>` values that represent different lexical elements:

| Token Category | Examples | Purpose |
|----------------|----------|---------|
| Keywords | `func`, `class`, `if`, `while` | Language constructs |
| Identifiers | `myVariable`, `ClassName` | Names and references |
| Literals | `42`, `"string"`, `true` | Constant values |
| Operators | `+`, `==`, `->`, `=` | Operations and syntax |
| Delimiters | `{`, `}`, `(`, `)`, `;` | Structure markers |

The main lexing entry points handle different use cases:

```
lex(src: &str, file: FileId) -> ParseResult<Vec<Spanned<Token>>>
lex_with_lf_and_comments(src: &str, file: FileId) -> ParseResult<Vec<Spanned<Token>>>
```

Sources: [crates/syntax/parser/src/lib.rs:75-114]()

## Parser Structure

The parser uses recursive descent with parser combinators to construct AST nodes. The system is organized around mutually recursive parsers for different language constructs.

### Parser Organization

**Core Parser Structure**

```mermaid
flowchart TD
    subgraph "Parser Entry Points"
        ParseModule["parse_module()"]
        ParseItemDecl["parse_item_decl()"]
        ParseStmt["parse_stmt()"]
        ParseExpr["parse_expr()"]
    end
    
    subgraph "Recursive Parsers"
        ItemDeclRec["item_decl_rec()"]
        ItemRec["item_rec()"]
        StmtRec["stmt_rec()"]
        ExprRec["expr_with_span_rec()"]
        BlockRec["block_rec()"]
    end
    
    subgraph "Specialized Parsers"
        FunctionParser["function()"]
        ClassParser["aggregate()"]
        EnumParser["enum_()"]
        ImportParser["import()"]
    end
    
    ParseModule --> ItemDeclRec
    ItemDeclRec --> ItemRec
    ItemRec --> FunctionParser
    ItemRec --> ClassParser
    ItemRec --> EnumParser
    ItemRec --> ImportParser
    
    StmtRec --> ExprRec
    ExprRec --> BlockRec
    BlockRec --> StmtRec
    
    FunctionParser --> BlockRec
    FunctionParser --> ExprRec
```

The parser system uses `Recursive::declare()` to handle mutual recursion between statements, expressions, and blocks. Key parsing functions include:

- `all_parsers()` - Creates the complete parser system
- `block_stmt_expr_parsers()` - Sets up recursive parsers for blocks, statements, and expressions
- Individual parsers for language constructs like `function()`, `aggregate()`, `enum_()`

Sources: [crates/syntax/parser/src/parser.rs:71-101](), [crates/syntax/parser/src/parser/item.rs:18-55]()

### Expression Parsing

Expression parsing handles operator precedence through precedence climbing. The `expr_with_span_impl()` function implements a sophisticated expression parser supporting:

- Unary operators (`-`, `!`, `~`)
- Binary operators with precedence (`+`, `*`, `==`, `&&`, etc.)
- Member access and method calls
- Array indexing and type casting
- Ternary conditional expressions
- Lambda expressions

The precedence climbing algorithm in `climb_prec()` ensures correct operator precedence and associativity.

Sources: [crates/syntax/parser/src/parser/expr.rs:28-278](), [crates/syntax/parser/src/parser/expr.rs:280-310]()

## AST Construction

The AST uses a generic design parameterized by `AstKind` to support both span-less (`Identity`) and span-aware (`WithSpan`) variants. This enables efficient processing while preserving source location information when needed.

### AST Node Hierarchy

**Primary AST Node Types**

```mermaid
classDiagram
    class Module {
        +path: Option~Path~
        +items: Box~ItemDecl~
        +find_at(pos) QueryResult
    }
    
    class ItemDecl {
        +annotations: Vec~Annotation~
        +visibility: Option~Visibility~
        +qualifiers: ItemQualifiers
        +doc: Box~str~
        +item: Item
    }
    
    class Item {
        <<enumeration>>
        Import(Import)
        Class(Aggregate)
        Struct(Aggregate)
        Function(Function)
        Let(Field)
        Enum(Enum)
    }
    
    class Expr {
        <<enumeration>>
        Ident(str)
        Constant(Constant)
        BinOp
        Call
        Member
        Lambda
        +find_at(pos) QueryResult
    }
    
    class Stmt {
        <<enumeration>>
        Let
        Switch
        If
        While
        Return
        Expr(Expr)
    }
    
    Module --> ItemDecl
    ItemDecl --> Item
    Item --> Function
    Item --> Aggregate
    Function --> Stmt
    Stmt --> Expr
```

### Generic AST Design

The AST uses the `AstKind` trait to support different processing modes:

- `Identity`: Basic AST nodes without source spans
- `WithSpan`: Nodes paired with `Span` information for error reporting and IDE features

Key type aliases define the parameterized AST:
- `SourceModule<'src>` = `Module<'src, WithSpan>`
- `SourceExpr<'src>` = `(Expr<'src, WithSpan>, Span)`
- `ExprT<'src, K>` = `<K as AstKind>::Inner<Expr<'src, K>>`

The `unwrapped()` methods convert from `WithSpan` to `Identity` variants for efficient processing.

Sources: [crates/syntax/ast/src/ast.rs:17-43](), [crates/syntax/ast/src/ast.rs:154-164]()

### Span Information and Source Tracking

The `Span` type tracks source locations with file information:

```rust
struct Span {
    start: u32,
    end: u32, 
    file: FileId,
}
```

Spans enable precise error reporting and IDE features like go-to-definition. The `find_at()` methods provide position-based AST queries for language server functionality.

Sources: [crates/syntax/ast/src/span.rs:3-38]()

## Error Handling

The parsing system includes comprehensive error handling with recovery strategies to continue parsing after errors and provide useful diagnostics.

### Error Types and Recovery

The parser produces two main error types:

- `Error::Lex(String, Span)` - Lexical analysis errors
- `Error::Parse(String, Span)` - Parse errors with source location

Error recovery uses `chumsky`'s recovery strategies:
- `nested_delimiters()` for balanced delimiter recovery
- `via_parser()` for alternative parsing strategies
- Custom validation for semantic constraints

The `ErrorDisplay` type formats errors with source context including line numbers and highlighting.

Sources: [crates/syntax/parser/src/lib.rs:141-229]()

### Visitor Pattern for AST Traversal

The AST supports traversal through the `AstVisitor` trait, enabling various analysis passes:

```rust
trait AstVisitor<'src, K: AstKind> {
    fn visit_expr(&mut self, expr: &ExprT<'src, K>) -> Result<(), Self::Error>;
    fn visit_stmt(&mut self, stmt: &StmtT<'src, K>) -> Result<(), Self::Error>;
    fn visit_item_decl(&mut self, item: &ItemDeclT<'src, K>) -> Result<(), Self::Error>;
    // ... other visit methods
}
```

The visitor provides hooks for all AST node types and supports both pre-visit and post-visit processing through `visit_node()` and `post_visit_node()` methods.

Sources: [crates/syntax/ast/src/visitor.rs:10-366]()

---

