<!-- source: DeepWiki mcp.deepwiki.com · repo jac3km4/redscript · page 5 Language Processing · fetched 2026-11-16 -->

# Language Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/syntax/ast/src/visitor.rs](crates/syntax/ast/src/visitor.rs)
- [crates/syntax/formatter/src/lib.rs](crates/syntax/formatter/src/lib.rs)
- [crates/syntax/formatter/tests/data/commented.reds](crates/syntax/formatter/tests/data/commented.reds)
- [crates/syntax/formatter/tests/data/control-flow.reds](crates/syntax/formatter/tests/data/control-flow.reds)
- [crates/syntax/formatter/tests/snapshots/formatted__formatted_files@commented.reds.snap](crates/syntax/formatter/tests/snapshots/formatted__formatted_files@commented.reds.snap)
- [crates/syntax/formatter/tests/snapshots/formatted__formatted_files@control-flow.reds.snap](crates/syntax/formatter/tests/snapshots/formatted__formatted_files@control-flow.reds.snap)
- [crates/syntax/formatter/tests/snapshots/formatted__formatted_files@operators.reds.snap](crates/syntax/formatter/tests/snapshots/formatted__formatted_files@operators.reds.snap)
- [crates/syntax/parser/src/parser.rs](crates/syntax/parser/src/parser.rs)
- [crates/syntax/parser/src/parser/expr.rs](crates/syntax/parser/src/parser/expr.rs)
- [crates/syntax/parser/src/parser/item.rs](crates/syntax/parser/src/parser/item.rs)
- [crates/syntax/parser/src/parser/stmt.rs](crates/syntax/parser/src/parser/stmt.rs)

</details>



This document covers the language processing components of the REDscript toolchain that handle parsing source code into Abstract Syntax Trees (AST), formatting code back to source text, and traversing AST structures for analysis. These components form the foundation for compilation, decompilation, and code analysis operations.

For information about the compiler frontend and backend that consume these language processing components, see [Compiler Components](#4). For details about the CLI tools that expose formatting functionality, see [CLI Tools](#3).

## Overview

The language processing system consists of three main subsystems that work together to handle REDscript source code:

```mermaid
graph TB
    subgraph "Language Processing Pipeline"
        SourceCode["REDscript Source Code"]
        Lexer["chumsky-based Lexer"]
        Parser["Recursive Descent Parser"]
        AST["Abstract Syntax Tree"]
        Formatter["Code Formatter"]
        Visitor["AST Visitor"]
        FormattedCode["Formatted Source Code"]
    end
    
    subgraph "Parser Components"
        ExprParser["expr::expr_with_span_rec"]
        StmtParser["stmt::stmt_rec"] 
        ItemParser["item::item_rec"]
        ModuleParser["parser::module"]
    end
    
    subgraph "Formatter Components"
        FormatSettings["FormatSettings"]
        FormatCtx["FormatCtx"]
        Formattable["Formattable trait"]
        DisplayProxy["DisplayProxy"]
    end
    
    subgraph "Visitor Components"
        AstVisitor["AstVisitor trait"]
        AstNode["AstNode enum"]
        NodeId["NodeId"]
    end
    
    SourceCode --> Lexer
    Lexer --> Parser
    Parser --> AST
    AST --> Formatter
    AST --> Visitor
    Formatter --> FormattedCode
    
    Parser -.-> ExprParser
    Parser -.-> StmtParser
    Parser -.-> ItemParser
    Parser -.-> ModuleParser
    
    Formatter -.-> FormatSettings
    Formatter -.-> FormatCtx
    Formatter -.-> Formattable
    Formatter -.-> DisplayProxy
    
    Visitor -.-> AstVisitor
    Visitor -.-> AstNode
    Visitor -.-> NodeId
```

Sources: [crates/syntax/parser/src/parser.rs:1-350](), [crates/syntax/formatter/src/lib.rs:1-2000](), [crates/syntax/ast/src/visitor.rs:1-422]()

## Parsing and AST Construction

The parser transforms REDscript source code into a typed Abstract Syntax Tree using a recursive descent approach built on the chumsky parser combinator library.

### Parser Architecture

```mermaid
graph TB
    subgraph "Parser Module Structure"
        ParserMod["parser.rs"]
        ExprMod["parser/expr.rs"]
        StmtMod["parser/stmt.rs"]
        ItemMod["parser/item.rs"]
    end
    
    subgraph "Recursive Parser Components"
        AllParsers["all_parsers()"]
        BlockStmtExpr["block_stmt_expr_parsers()"]
        ExprWithSpan["expr_with_span_rec()"]
        StmtRec["stmt_rec()"]
        ItemRec["item_rec()"]
        ItemDeclRec["item_decl_rec()"]
    end
    
    subgraph "Parse Targets"
        SourceModule["SourceModule"]
        SourceItem["SourceItem"]
        SourceStmt["SourceStmt"]
        SourceExpr["SourceExpr"]
        SourceType["SourceType"]
    end
    
    ParserMod --> AllParsers
    ExprMod --> ExprWithSpan
    StmtMod --> StmtRec
    ItemMod --> ItemRec
    ItemMod --> ItemDeclRec
    
    AllParsers --> BlockStmtExpr
    BlockStmtExpr --> ExprWithSpan
    BlockStmtExpr --> StmtRec
    
    ExprWithSpan --> SourceExpr
    StmtRec --> SourceStmt
    ItemRec --> SourceItem
    ItemDeclRec --> SourceModule
```

The parser uses mutual recursion to handle the interdependent nature of language constructs. The `all_parsers()` function coordinates the creation of recursive parsers that can reference each other.

Sources: [crates/syntax/parser/src/parser.rs:71-101]()

### Expression Parsing

Expression parsing handles the most complex aspects of the language grammar, including operator precedence, associativity, and complex chaining operations.

```mermaid
graph TB
    subgraph "Expression Parser Components"
        AtomExpr["Atomic Expressions"]
        MemberAccess["Member Access Chain"]
        UnaryOps["Unary Operations"]
        BinaryOps["Binary Operations"]
        TernaryOp["Ternary Conditional"]
        Assignment["Assignment"]
    end
    
    subgraph "Atomic Expression Types"
        Literals["Literals (Int, Float, String, etc)"]
        Identifiers["Identifiers"]
        ArrayLit["Array Literals"]
        InterpStr["Interpolated Strings"]
        NewExpr["new Expressions"]
        Lambda["Lambda Functions"]
        Parens["Parenthesized Expressions"]
    end
    
    subgraph "Chain Operations"
        MemberOp["Member Access (.field)"]
        IndexOp["Array Access ([index])"]
        CallOp["Function Calls ()"]
        TypeArgs["Type Arguments <T>"]
    end
    
    AtomExpr --> MemberAccess
    MemberAccess --> UnaryOps
    UnaryOps --> BinaryOps
    BinaryOps --> TernaryOp
    TernaryOp --> Assignment
    
    AtomExpr -.-> Literals
    AtomExpr -.-> Identifiers
    AtomExpr -.-> ArrayLit
    AtomExpr -.-> InterpStr
    AtomExpr -.-> NewExpr
    AtomExpr -.-> Lambda
    AtomExpr -.-> Parens
    
    MemberAccess -.-> MemberOp
    MemberAccess -.-> IndexOp
    MemberAccess -.-> CallOp
    MemberAccess -.-> TypeArgs
```

The expression parser uses precedence climbing to correctly handle operator precedence and associativity. The `climb_prec()` function implements this algorithm.

Sources: [crates/syntax/parser/src/parser/expr.rs:280-310](), [crates/syntax/parser/src/parser/expr.rs:13-278]()

### Statement and Item Parsing

Statement and item parsing handle the structural elements of REDscript programs, from control flow statements to class and function declarations.

| Parse Target | Key Constructs | Parser Function |
|--------------|----------------|-----------------|
| Statements | `let`, `if`, `while`, `for`, `switch`, `return`, `break`, `continue` | `stmt_rec()` |
| Items | `class`, `struct`, `func`, `enum`, `import` | `item_rec()` |
| Item Declarations | Annotations, visibility, qualifiers | `item_decl_rec()` |

Sources: [crates/syntax/parser/src/parser/stmt.rs:12-211](), [crates/syntax/parser/src/parser/item.rs:18-526]()

## Code Formatting

The formatter converts AST nodes back into well-formatted REDscript source code with configurable style settings and intelligent layout decisions.

### Formatter Architecture

```mermaid
graph TB
    subgraph "Formatter Entry Point"
        FormatDocument["format_document()"]
        LexWithComments["lex_with_lf_and_comments()"]
        ParseModule["parse(parser::module())"]
        PrefixCollector["PrefixCollector"]
    end
    
    subgraph "Formatting Context"
        FormatCtx["FormatCtx"]
        FormatSettings["FormatSettings"]
        Prefixes["Comment Prefixes"]
        Depth["Indentation Depth"]
        ParentOp["Parent Operation Context"]
    end
    
    subgraph "Formattable Implementations"
        ModuleFormat["Module::format()"]
        ItemFormat["Item::format()"]
        StmtFormat["Stmt::format()"]
        ExprFormat["Expr::format()"]
        TypeFormat["Type::format()"]
    end
    
    subgraph "Layout Helpers"
        SepBy["SepBy separator"]
        SepByMultiline["SepByMultiline"]
        ChainFormat["format_chain()"]
        Indent["Indent helper"]
    end
    
    FormatDocument --> LexWithComments
    FormatDocument --> ParseModule
    FormatDocument --> PrefixCollector
    
    FormatCtx --> FormatSettings
    FormatCtx --> Prefixes
    FormatCtx --> Depth
    FormatCtx --> ParentOp
    
    ModuleFormat --> ItemFormat
    ItemFormat --> StmtFormat
    StmtFormat --> ExprFormat
    ExprFormat --> TypeFormat
    
    ExprFormat --> SepBy
    ExprFormat --> SepByMultiline
    ExprFormat --> ChainFormat
    FormatCtx --> Indent
```

Sources: [crates/syntax/formatter/src/lib.rs:43-81](), [crates/syntax/formatter/src/lib.rs:83-168]()

### Formatting Configuration

The `FormatSettings` struct provides configurable formatting options:

| Setting | Default | Purpose |
|---------|---------|---------|
| `indent` | 2 | Spaces per indentation level |
| `max_width` | 80 | Maximum line width before wrapping |
| `max_chain_fields` | 4 | Max field accesses before line break |
| `max_chain_calls` | 2 | Max method calls before line break |
| `max_chain_operators` | 4 | Max operators before line break |
| `max_chain_total` | 4 | Max total chain elements before line break |
| `trunc_sig_digits` | None | Optional float precision truncation |

Sources: [crates/syntax/formatter/src/lib.rs:14-41]()

### Expression Chain Formatting

The formatter includes sophisticated logic for formatting expression chains, determining when to break lines for readability:

```mermaid
graph TB
    subgraph "Chain Analysis"
        ChainDetection["Detect Chain Type"]
        ChainFields["Count Field Accesses"]
        ChainCalls["Count Method Calls"] 
        ChainOps["Count Operators"]
        WidthCalc["Calculate Total Width"]
    end
    
    subgraph "Chain Types"
        MemberChain["Member Access Chain"]
        CallChain["Method Call Chain"]
        BinOpChain["Binary Operator Chain"]
        MixedChain["Mixed Chain"]
    end
    
    subgraph "Formatting Decision"
        LineBreak["Should Break Lines?"]
        InlineFormat["Inline Format"]
        MultilineFormat["Multiline Format"]
    end
    
    ChainDetection --> ChainFields
    ChainDetection --> ChainCalls
    ChainDetection --> ChainOps
    ChainDetection --> WidthCalc
    
    ChainDetection -.-> MemberChain
    ChainDetection -.-> CallChain
    ChainDetection -.-> BinOpChain
    ChainDetection -.-> MixedChain
    
    ChainFields --> LineBreak
    ChainCalls --> LineBreak
    ChainOps --> LineBreak
    WidthCalc --> LineBreak
    
    LineBreak --> InlineFormat
    LineBreak --> MultilineFormat
```

Sources: [crates/syntax/formatter/src/lib.rs:1008-1100]()

## AST Visitor Pattern

The visitor pattern provides a systematic way to traverse and analyze AST structures without modifying the AST types themselves.

### Visitor Trait Structure

```mermaid
graph TB
    subgraph "AstVisitor Trait"
        VisitModule["visit_module()"]
        VisitItemDecl["visit_item_decl()"]
        VisitStmt["visit_stmt()"]
        VisitExpr["visit_expr()"]
        VisitPattern["visit_pattern()"]
    end
    
    subgraph "Item Visitors"
        VisitImport["visit_import()"]
        VisitClass["visit_class()"]
        VisitStruct["visit_struct()"]
        VisitFunction["visit_function()"]
        VisitField["visit_field()"]
        VisitEnum["visit_enum()"]
    end
    
    subgraph "Statement Visitors"
        VisitLet["visit_let()"]
        VisitIf["visit_if()"]
        VisitWhile["visit_while()"]
        VisitSwitch["visit_switch()"]
        VisitForIn["visit_for_in()"]
        VisitReturn["visit_return()"]
    end
    
    subgraph "Expression Visitors"
        VisitIdent["visit_ident()"]
        VisitConstant["visit_constant()"]
        VisitBinOp["visit_bin_op()"]
        VisitCall["visit_call()"]
        VisitMember["visit_member()"]
        VisitAssign["visit_assign()"]
    end
    
    VisitModule --> VisitItemDecl
    VisitItemDecl --> VisitImport
    VisitItemDecl --> VisitClass
    VisitItemDecl --> VisitStruct
    VisitItemDecl --> VisitFunction
    VisitItemDecl --> VisitField
    VisitItemDecl --> VisitEnum
    
    VisitStmt --> VisitLet
    VisitStmt --> VisitIf
    VisitStmt --> VisitWhile
    VisitStmt --> VisitSwitch
    VisitStmt --> VisitForIn
    VisitStmt --> VisitReturn
    
    VisitExpr --> VisitIdent
    VisitExpr --> VisitConstant
    VisitExpr --> VisitBinOp
    VisitExpr --> VisitCall
    VisitExpr --> VisitMember
    VisitExpr --> VisitAssign
```

The `AstVisitor` trait provides default implementations that recursively visit child nodes, allowing implementations to override only the specific node types they need to handle.

Sources: [crates/syntax/ast/src/visitor.rs:10-366]()

### Node Identification System

The visitor system includes a `NodeId` mechanism for uniquely identifying AST nodes, enabling tracking and caching during traversal:

| Component | Purpose |
|-----------|---------|
| `AstNode` | Enum wrapper for different node types |
| `NodeId` | Unique identifier based on memory address |
| `visit_node()` | Pre-visit hook for all nodes |
| `post_visit_node()` | Post-visit hook for all nodes |

Sources: [crates/syntax/ast/src/visitor.rs:368-421]()

---

