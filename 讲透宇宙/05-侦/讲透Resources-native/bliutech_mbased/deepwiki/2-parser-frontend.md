<!-- source: DeepWiki mcp.deepwiki.com · repo bliutech/mbased · page 2 Parser Frontend · fetched 2026-11-16 -->

# Parser Frontend

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [parser/ast.py](parser/ast.py)
- [parser/lex.py](parser/lex.py)
- [parser/parse.py](parser/parse.py)

</details>



## Purpose and Scope
The `parser/` package implements the frontend pipeline for processing boolean expressions within MBASED. It transforms raw string representations of boolean formulas into structured Abstract Syntax Trees (ASTs) via tokenization, LL(1) recursive descent parsing, and provides visitor interfaces for subsequent optimization passes.

As a parent page, this section provides a high-level architectural overview. For detailed technical specifications, refer to the following child pages:
- Lexer: [Lexer](#2.1) (`[parser/lex.py:1-37]()`)
- Grammar and Parser: [Grammar and Recursive Descent Parser](#2.2) (`[parser/parse.py:1-171]()`)
- AST Node Hierarchy: [AST Node Hierarchy](#2.3) (`[parser/ast.py:1-259]()`)
- Visitor Pattern: [Visitor Pattern](#2.4) (`[parser/visitor.py:1-100]()`)

Sources: `[parser/lex.py:1-37](), [parser/parse.py:1-171](), [parser/ast.py:1-259](), [parser/visitor.py:1-100]()`

---

## Architecture Overview
The parsing pipeline ingests string-based expressions and yields typed AST nodes that can be traversed and manipulated by downstream solver passes.

Diagram: Parser Pipeline and Code Entities
```mermaid
graph TD
    subgraph NaturalLanguageSpace["Natural Language / String Space"]
        RawExpr["Raw Boolean String Expression"]
    end

    subgraph CodeEntitySpace["Code Entity Space"]
        LexerComp["Lexer in parser/lex.py"] --> TokenStream["Token Stream with <EOF>"]
        TokenStream --> ParserComp["Parser in parser/parse.py"]
        ParserComp --> ASTComp["AST Node Classes in parser/ast.py"]
        ASTComp --> VisitorComp["Visitor Interfaces in parser/visitor.py"]
    end

    RawExpr --> LexerComp
```
Sources: `[parser/lex.py:1-37](), [parser/parse.py:1-171](), [parser/ast.py:1-259](), [parser/visitor.py:1-100]()`

---

## Lexical Analysis
Lexical analysis is performed by the `Lexer` class located in `[parser/lex.py:5-38]`. It scans input expression strings against regular expression definitions for terminals, whitespace, and end-of-file markers, raising exceptions on unexpected characters.

For detailed rules and tokenization logic, see [Lexer](#2.1).

Sources: `[parser/lex.py:5-37]()`

---

## Grammar and Recursive Descent Parser
The `Parser` class in `[parser/parse.py:24-172]` implements an LL(1) recursive descent parser. Left-recursion is eliminated through `ExprPrime` structures, handling operator precedence across `expr`, `expr_prime`, `term`, and `var` grammar rules.

For detailed grammar rules and error handling routines, see [Grammar and Recursive Descent Parser](#2.2).

Sources: `[parser/parse.py:24-171]()`

---

## Abstract Syntax Tree (AST) Hierarchy
The AST module in `[parser/ast.py:1-259]` establishes base interfaces (`Node`, `Expr`, `ExprPrime`, `Term`, `Var`) and concrete node implementations (`TermExpr`, `OrExpr`, `AndExpr`, `XorExpr`, `ParenTerm`, `NotTerm`, `VarVar`, `TrueConst`, `FalseConst`). Each node implements `__str__` formatting and visitor dispatch hooks.

For detailed class definitions and attributes, see [AST Node Hierarchy](#2.3).

Sources: `[parser/ast.py:1-259]()`

---

## Visitor Pattern Dispatch
AST traversal is decoupled from node implementations using visitor interfaces defined in `[parser/visitor.py:1-100]`. Four dispatch patterns (`Visitor`, `ParamVisitor`, `RetVisitor`, `RetParamVisitor`) correspond to `accept`, `acceptParam`, `acceptRet`, and `acceptParamRet` methods on AST nodes.

Diagram: Visitor Dispatch and Code Mapping
```mermaid
graph TD
    subgraph CodeSpace["Visitor Code Mapping"]
        ASTNodes["AST Nodes in parser/ast.py"] --> AcceptFuncs["accept / acceptParam / acceptRet / acceptParamRet"]
        AcceptFuncs --> VisitorInterfaces["Visitor, ParamVisitor, RetVisitor, RetParamVisitor in parser/visitor.py"]
        VisitorInterfaces --> ConcretePasses["Solver Passes & Translators"]
    end
```
Sources: `[parser/visitor.py:1-100](), [parser/ast.py:1-259]()`

For detailed interface definitions, see [Visitor Pattern](#2.4).

Sources: `[parser/visitor.py:1-100]()`

---

