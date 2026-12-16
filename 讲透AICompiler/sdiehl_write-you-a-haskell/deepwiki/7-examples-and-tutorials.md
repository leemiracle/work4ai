<!-- source: DeepWiki mcp.deepwiki.com · repo sdiehl/write-you-a-haskell · page 7 Examples and Tutorials · fetched 2026-11-17 -->

# Examples and Tutorials

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [chapter1/.gitkeep](chapter1/.gitkeep)
- [chapter2/.gitkeep](chapter2/.gitkeep)
- [chapter3/calc/Eval.hs](chapter3/calc/Eval.hs)
- [chapter3/calc/Main.hs](chapter3/calc/Main.hs)
- [chapter3/calc/Parser.hs](chapter3/calc/Parser.hs)
- [chapter3/calc/Pretty.hs](chapter3/calc/Pretty.hs)
- [chapter3/calc/README.md](chapter3/calc/README.md)
- [chapter3/calc/Syntax.hs](chapter3/calc/Syntax.hs)
- [chapter7/poly/test.ml](chapter7/poly/test.ml)

</details>



This document covers the practical implementations that demonstrate the core concepts taught throughout the Write You a Haskell tutorial. These examples serve as working implementations that illustrate progressively more sophisticated compiler construction techniques, from simple expression evaluation to full type inference systems.

The examples progress from basic arithmetic evaluation to polymorphic type systems, providing hands-on experience with parser combinators, evaluation strategies, and type checking algorithms. For the complete ProtoHaskell compiler implementation, see [Compiler Pipeline Overview](#4.1). For the theoretical foundations underlying these examples, see [Theoretical Foundations](#3).

## Calculator Language Implementation

The Calculator language (`chapter3/calc/`) demonstrates fundamental compiler construction concepts through a simple arithmetic expression evaluator. This implementation showcases the basic compiler pipeline: lexing, parsing, evaluation, and pretty printing.

### Architecture Overview

The Calculator implementation follows a clean modular architecture with distinct phases:

```mermaid
graph TD
    A["Input String"] --> B["parseExpr"]
    B --> C["Expr AST"]
    C --> D["eval"]
    D --> E["Maybe Expr"]
    E --> F["ppexpr"]
    F --> G["Output String"]
    
    H["Parser.hs"] --> B
    I["Syntax.hs"] --> C
    J["Eval.hs"] --> D
    K["Pretty.hs"] --> F
    L["Main.hs"] --> M["REPL Loop"]
    M --> A
    G --> M
```

**Calculator Language Pipeline**

Sources: [chapter3/calc/Parser.hs:1-101](), [chapter3/calc/Eval.hs:1-40](), [chapter3/calc/Pretty.hs:1-31](), [chapter3/calc/Main.hs:1-27]()

### Abstract Syntax Tree Definition

The `Syntax` module defines a simple expression language with boolean and arithmetic operations:

```mermaid
graph TD
    A["Expr"] --> B["Tr | Fl"]
    A --> C["Zero"]
    A --> D["IsZero Expr"]
    A --> E["Succ Expr"]
    A --> F["Pred Expr"]
    A --> G["If Expr Expr Expr"]
    
    B --> H["Boolean Values"]
    C --> I["Natural Number Base"]
    D --> J["Zero Test"]
    E --> K["Successor Function"]
    F --> L["Predecessor Function"]
    G --> M["Conditional Expression"]
```

**Calculator AST Structure**

The AST supports untyped arithmetic expressions with Church-style natural numbers and boolean values. Pattern matching on constructors enables both parsing and evaluation.

Sources: [chapter3/calc/Syntax.hs:3-11]()

### Parser Implementation

The parser uses Parsec with operator precedence parsing through `Text.Parsec.Expr`. The `langDef` configuration establishes lexical conventions:

| Component | Implementation | Purpose |
|-----------|---------------|---------|
| `langDef` | `Tok.LanguageDef` | Lexical token definitions |
| `table` | `Ex.OperatorTable` | Operator precedence rules |
| `expr` | `Ex.buildExpressionParser` | Expression parser with precedence |
| `factor` | Base parser combinators | Atomic expression parsing |

The parser handles prefix operators (`succ`, `pred`, `iszero`) and control flow (`if-then-else`) through dedicated combinators:

```mermaid
graph LR
    A["parseExpr"] --> B["contents expr"]
    B --> C["Ex.buildExpressionParser table factor"]
    C --> D["factor"]
    D --> E["true | false | zero | ifthen | parens expr"]
    
    F["table"] --> G["prefixOp succ Succ"]
    F --> H["prefixOp pred Pred"] 
    F --> I["prefixOp iszero IsZero"]
```

**Parser Component Relationships**

Sources: [chapter3/calc/Parser.hs:16-29](), [chapter3/calc/Parser.hs:51-58](), [chapter3/calc/Parser.hs:78-87]()

### Evaluation Strategy

The evaluator implements call-by-value evaluation with explicit value checking. The `eval'` function performs single-step reduction, while `nf` computes normal forms:

| Function | Type | Purpose |
|----------|------|---------|
| `isNum` | `Expr -> Bool` | Check if expression is numeric value |
| `isVal` | `Expr -> Bool` | Check if expression is fully evaluated |
| `eval'` | `Expr -> Maybe Expr` | Single-step evaluation |
| `nf` | `Expr -> Expr` | Compute normal form |
| `eval` | `Expr -> Maybe Expr` | Full evaluation with stuck term detection |

The evaluation rules handle arithmetic operations and conditional expressions with proper error handling for "stuck" terms that cannot be reduced further.

Sources: [chapter3/calc/Eval.hs:8-17](), [chapter3/calc/Eval.hs:19-31](), [chapter3/calc/Eval.hs:33-39]()

## Poly Language Demonstrations

The Poly language examples (`chapter7/poly/test.ml`) demonstrate advanced functional programming constructs that require sophisticated type inference. These examples showcase the capabilities of a Hindley-Milner type system with let-polymorphism.

### Language Feature Categories

The test suite covers multiple categories of functional programming constructs:

```mermaid
graph TD
    A["Poly Language Features"] --> B["Boolean Logic"]
    A --> C["Combinators"]
    A --> D["Church Numerals"]
    A --> E["Recursion"]
    A --> F["Polymorphism"]
    
    B --> G["T, F combinators<br/>Boolean operations"]
    C --> H["SKI combinators<br/>B, C, W combinators"]
    D --> I["Church encoding<br/>Arithmetic operations"]
    E --> J["fix combinator<br/>Recursive definitions"]
    F --> K["Let polymorphism<br/>Generic functions"]
```

**Poly Language Construct Categories**

Sources: [chapter7/poly/test.ml:1-114]()

### Combinator Library Implementation

The examples include comprehensive combinator implementations that demonstrate higher-order function composition:

| Category | Examples | Type System Challenge |
|----------|----------|----------------------|
| Basic Combinators | `I`, `K`, `S` | Simple polymorphic types |
| Boolean Logic | `T`, `F`, `not`, `and`, `or` | Church boolean encoding |
| Arithmetic | `zero`, `succ`, `plus`, `mult` | Church numeral operations |
| List Operations | `nil`, `cons`, `head`, `tail` | Polymorphic data structures |
| Control Flow | `fix`, `until`, recursive definitions | Fixed-point types |

The combinator definitions exercise the type inferencer's ability to generalize types and handle complex constraint solving scenarios.

### Polymorphic Type Inference Examples

The test cases specifically target let-polymorphism scenarios that require sophisticated type generalization:

```mermaid
graph TD
    A["poly = I (I I) (I 3)"] --> B["Identity applied to<br/>Identity and Integer"]
    C["self = (\\x -> x) (\\x -> x)"] --> D["Self-application<br/>of Identity"]
    E["innerlet = \\x -> (let y = \\z -> z in y)"] --> F["Nested let binding<br/>with polymorphism"]
    
    B --> G["Tests generalization<br/>of I :: a -> a"]
    D --> H["Tests self-application<br/>type checking"]
    F --> I["Tests scope-sensitive<br/>type generalization"]
```

**Polymorphism Test Cases**

These examples verify that the type inferencer correctly handles:
- Instantiation of polymorphic types at multiple types
- Self-application of polymorphic functions  
- Scope-sensitive generalization in nested let expressions

Sources: [chapter7/poly/test.ml:96-101]()

## Learning Progression Through Examples

The examples follow a carefully designed progression that builds understanding of compiler construction concepts:

```mermaid
graph TD
    A["Calculator Language"] --> B["Basic Parser Combinators"]
    A --> C["Simple Evaluation"]
    A --> D["AST Design"]
    
    B --> E["Poly Language"]
    C --> F["Type Inference"]
    D --> G["Advanced AST"]
    
    E --> H["ProtoHaskell"]
    F --> I["Full Compiler Pipeline"]
    G --> J["Production Features"]
    
    K["Parsing Theory"] --> B
    L["Lambda Calculus"] --> E
    M["Type Systems"] --> F
    N["Evaluation Strategies"] --> C
```

**Example Learning Dependencies**

Each example builds upon concepts established in previous implementations while introducing new compiler construction techniques.

## Integration with Main Compiler

The examples serve as stepping stones toward the full ProtoHaskell implementation by demonstrating isolated aspects of the complete system:

| Example Component | ProtoHaskell Equivalent | Shared Concepts |
|-------------------|-------------------------|-----------------|
| `Parser.hs` (calc) | `Frontend.Parser` | Parsec combinators, operator precedence |
| `Eval.hs` (calc) | `CoreEval` | Pattern matching evaluation |
| `Syntax.hs` (calc) | `Frontend.Expr`, `Core.Expr` | AST design patterns |
| `test.ml` (poly) | Type checker test suite | Polymorphic type examples |

The examples provide focused implementations that can be studied independently before tackling the complexity of the full compiler system.

Sources: [chapter3/calc/Parser.hs:1-101](), [chapter7/poly/test.ml:1-114]()

---

