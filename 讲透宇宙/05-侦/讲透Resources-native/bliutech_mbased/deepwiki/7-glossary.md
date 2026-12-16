<!-- source: DeepWiki mcp.deepwiki.com · repo bliutech/mbased · page 7 Glossary · fetched 2026-11-16 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/overview.png](.github/overview.png)
- [README.md](README.md)
- [parser/ast.py](parser/ast.py)
- [solver/__init__.py](solver/__init__.py)
- [tests/test_coding.py](tests/test_coding.py)
- [utils/coding.py](utils/coding.py)

</details>



This page provides full technical definitions and code pointers for core terminology used throughout the MBASED codebase, bridging natural language concepts to their precise classes, functions, and module implementations.

## Core Codebase Terms & Definitions

### MBA (Mixed Boolean-Arithmetic)
Mixed Boolean-Arithmetic refers to expressions or obfuscation techniques that combine bitwise boolean operations (such as AND, OR, XOR, NOT) with integer arithmetic operations (such as addition and multiplication). MBASED focuses on simplifying these expressions [README.md:1-10]().

Sources: `README.md:1-10`()

### BNIL (Binary Ninja Intermediate Language)
The multi-level intermediate language stack provided by Binary Ninja, upon which MBASED operates to analyze machine code [README.md:9-10]().

Sources: `README.md:9-10`()

### MLIL (Medium-Level Intermediate Language)
A high-level representation within BNIL that features explicit control flow constructs and conditional statements. MBASED scans MLIL conditions (such as `MLIL_IF`) to extract obfuscated expressions [README.md:9-10](), `[utils/coding.py:102-140]()`.

Sources: `README.md:9-10`(), `utils/coding.py:102-140`()

### AST (Abstract Syntax Tree)
The hierarchical tree structure representing parsed boolean expressions. The AST root and interfaces are defined in `[parser/ast.py:12-52]()`, with concrete node implementations including `[parser/ast.py:56-90]()`, `[parser/ast.py:94-200]`, and `[parser/ast.py:205-259]()`.

Sources: `[parser/ast.py:12-52]()`, `[parser/ast.py:56-90]()`, `[parser/ast.py:94-200]()`, `[parser/ast.py:205-259]()`

### ExprPrime
An AST node interface and family of subclasses (`OrExpr`, `AndExpr`, `XorExpr`) used specifically to eliminate left-recursion in binary expression rules during parsing [parser/ast.py:31-36](), `[parser/ast.py:94-200]()`.

Sources: `[parser/ast.py:31-36]`, `[parser/ast.py:94-200]()`

### Pass
A modular transformation unit that takes an AST instance, simplifies or mutates it, and returns a modified AST. All passes conform to the `run_pass(ast: Expr) -> Expr` signature and are dynamically loaded by the `Solver` [README.md:8-10](), `[solver/__init__.py:15-30]()`.

Sources: `README.md:8-10`(), `[solver/__init__.py:15-30]()`

### Visitor Variants
A set of traversal patterns (`Visitor`, `ParamVisitor`, `RetVisitor`, `RetParamVisitor`) implementing the Visitor pattern via `accept`, `acceptParam`, `acceptRet`, and `acceptParamRet` dispatch methods on AST nodes [parser/ast.py:5-6](), `[parser/ast.py:78-89]()`.

Sources: `[parser/ast.py:5-6]()`, `[parser/ast.py:78-89]()`

### Encoder Dictionary
The mapping structure generated during expression preprocessing (`DictionaryEncoder` and `NameGenerator`) that converts complex MLIL condition strings into standardized single-uppercase-letter variables (`A`, `B`, `C`) for parsing and simplification, and supports reverse translation via `DictionaryDecoder` `[utils/coding.py:7-202]()`, `[tests/test_coding.py:22-35]()`.

Sources: `[utils/coding.py:7-202]()`, `[tests/test_coding.py:22-35]()`

### SMT (Satisfiability Modulo Theories)
Automated theorem proving technology utilized by the Z3 simplification pass to verify and simplify boolean logic constraints `[README.md:4-16]()`.

Sources: `[README.md:4-16]()`

### LL(1)
A top-down parsing strategy (Left-to-right, leftmost derivation, 1-token lookahead) utilized by the recursive descent parser in `[parser/parse.py]()` to parse tokenized boolean expressions without ambiguity [README.md:9-10]().

Sources: `README.md:9-10`(), `[parser/parse.py:]()`

---

## Term-to-Code Entity Mapping Diagrams

The following diagrams illustrate how abstract domain terms connect directly to classes and functions in the codebase.

### Diagram: AST Node and Visitor Architecture

```mermaid
graph TD
    Node["Node (Interface)"] --> Expr["Expr (Interface)"]
    Node --> Term["Term (Interface)"]
    Expr --> ExprPrime["ExprPrime (Interface)"]
    Expr --> TermExpr["TermExpr"]
    ExprPrime --> OrExpr["OrExpr"]
    ExprPrime --> AndExpr["AndExpr"]
    ExprPrime --> XorExpr["XorExpr"]
    Term --> Var["Var"]
    Term --> ParenTerm["ParenTerm"]
    Term --> NotTerm["NotTerm"]
    
    TermExpr -.->|"accept(v: Visitor)"| Visitor["Visitor"]
    OrExpr -.->|"acceptRet(v: RetVisitor)"| RetVisitor["RetVisitor"]
```
Sources: `[parser/ast.py:12-52]()`, `[parser/ast.py:56-90]()`, `[parser/ast.py:94-200]()`, `[parser/ast.py:205-259]()`

### Diagram: Pipeline Component Mapping

```mermaid
graph LR
    MLIL["MLIL_IF Condition"] -->|DictionaryEncoder| Encoder["DictionaryEncoder & NameGenerator"]
    Encoder -->|Encoded String| Lexer["Lexer (parser/lex.py)"]
    Lexer -->|Tokens| Parser["Parser (parser/parse.py)"]
    Parser -->|AST| Solver["Solver (solver/__init__.py)"]
    Solver -->|Pass Pipeline| Passes["SymPy/Z3 Passes (solver/passes/)"]
    Passes -->|Simplified AST| Decoder["DictionaryDecoder"]
    Decoder -->|Decoded Output| Console["Binary Ninja Log"]
```
Sources: `README.md:9-10()`, `[utils/coding.py:81-202]()`, `[solver/__init__.py:15-30]()`