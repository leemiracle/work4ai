<!-- source: DeepWiki mcp.deepwiki.com · repo scala/scala3 · page 6 Metaprogramming · fetched 2026-11-17 -->

# Metaprogramming

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [compiler/src/scala/quoted/runtime/impl/QuoteMatcher.scala](compiler/src/scala/quoted/runtime/impl/QuoteMatcher.scala)
- [compiler/src/scala/quoted/runtime/impl/QuotesImpl.scala](compiler/src/scala/quoted/runtime/impl/QuotesImpl.scala)
- [compiler/src/scala/quoted/runtime/impl/printers/Extractors.scala](compiler/src/scala/quoted/runtime/impl/printers/Extractors.scala)
- [compiler/src/scala/quoted/runtime/impl/printers/SourceCode.scala](compiler/src/scala/quoted/runtime/impl/printers/SourceCode.scala)
- [library/src/scala/caps/package.scala](library/src/scala/caps/package.scala)
- [library/src/scala/collection/immutable/LazyListIterable.scala](library/src/scala/collection/immutable/LazyListIterable.scala)
- [library/src/scala/compiletime/package.scala](library/src/scala/compiletime/package.scala)
- [library/src/scala/compiletime/testing/Error.scala](library/src/scala/compiletime/testing/Error.scala)
- [library/src/scala/compiletime/testing/package.scala](library/src/scala/compiletime/testing/package.scala)
- [library/src/scala/quoted/Expr.scala](library/src/scala/quoted/Expr.scala)
- [library/src/scala/quoted/ExprMap.scala](library/src/scala/quoted/ExprMap.scala)
- [library/src/scala/quoted/Exprs.scala](library/src/scala/quoted/Exprs.scala)
- [library/src/scala/quoted/FromExpr.scala](library/src/scala/quoted/FromExpr.scala)
- [library/src/scala/quoted/Quotes.scala](library/src/scala/quoted/Quotes.scala)
- [library/src/scala/quoted/ToExpr.scala](library/src/scala/quoted/ToExpr.scala)
- [library/src/scala/quoted/Type.scala](library/src/scala/quoted/Type.scala)
- [library/src/scala/quoted/Varargs.scala](library/src/scala/quoted/Varargs.scala)
- [library/src/scala/quoted/runtime/QuoteMatching.scala](library/src/scala/quoted/runtime/QuoteMatching.scala)
- [library/src/scala/quoted/runtime/QuoteUnpickler.scala](library/src/scala/quoted/runtime/QuoteUnpickler.scala)
- [project/MiMaFilters.scala](project/MiMaFilters.scala)
- [project/TastyMiMaFilters.scala](project/TastyMiMaFilters.scala)
- [tests/pos-macros/i17606/Macros_1.scala](tests/pos-macros/i17606/Macros_1.scala)
- [tests/pos-macros/i17606/Test_2.scala](tests/pos-macros/i17606/Test_2.scala)
- [tests/pos-macros/i23589/Macro_1.scala](tests/pos-macros/i23589/Macro_1.scala)
- [tests/pos-macros/i23589/Main_2.scala](tests/pos-macros/i23589/Main_2.scala)
- [tests/run-macros/term-show.check](tests/run-macros/term-show.check)
- [tests/run-macros/term-show/Macro_1.scala](tests/run-macros/term-show/Macro_1.scala)
- [tests/run-macros/term-show/Test_2.scala](tests/run-macros/term-show/Test_2.scala)
- [tests/run-staging/i5161.check](tests/run-staging/i5161.check)
- [tests/run-tasty-inspector/stdlibExperimentalDefinitions.scala](tests/run-tasty-inspector/stdlibExperimentalDefinitions.scala)
- [tests/run/i22649/Macro_1.scala](tests/run/i22649/Macro_1.scala)
- [tests/run/i22649/Test_2.scala](tests/run/i22649/Test_2.scala)

</details>



Scala 3's metaprogramming system enables compile-time code generation and manipulation through a principled API based on quotations, splices, and reflection. The system replaces Scala 2's macro system with a typed approach that integrates with TASTy (Typed Abstract Syntax Trees).

## System Components

The metaprogramming infrastructure consists of:

1. **Quotes API** (`scala.quoted.Quotes`) - User-facing API for working with quoted expressions and types
2. **Splicer** (`dotty.tools.dotc.transform.Splicer`) - Executes macro splices during compilation
3. **TASTy Pickler/Unpickler** - Serializes and deserializes typed ASTs for separate compilation
4. **Staging** (`dotty.tools.dotc.transform.Staging`) - Enforces level consistency across compilation stages
5. **QuoteMatcher** - Pattern matching on quoted expressions

Title: "Metaprogramming System Architecture"
```mermaid
graph TB
    subgraph "User API - scala.quoted"
        Quotes["Quotes trait"]
        Expr["Expr[T]"]
        Type["Type[T]"]
        Quotes --> Expr
        Quotes --> Type
    end
    
    subgraph "Compiler Implementation"
        QuotesImpl["QuotesImpl"]
        Splicer["Splicer"]
        Staging["Staging phase"]
        Pickler["Pickler phase"]
        QuoteMatcher["QuoteMatcher"]
    end
    
    subgraph "TASTy Infrastructure"
        TastyPickler["TastyPickler"]
        TreePickler["TreePickler"]
        TastyUnpickler["TastyUnpickler"]
        TreeUnpickler["TreeUnpickler"]
    end
    
    Quotes -.implemented by.-> QuotesImpl
    QuotesImpl --> Splicer
    Splicer --> Staging
    Pickler --> TastyPickler
    TastyPickler --> TreePickler
    TastyUnpickler --> TreeUnpickler
```
Sources: [library/src/scala/quoted/Quotes.scala:8-44](), [compiler/src/scala/quoted/runtime/impl/QuotesImpl.scala:32-45](), [compiler/src/dotty/tools/dotc/quoted/MacroExpansion.scala:10-11](), [compiler/src/dotty/tools/dotc/quoted/PickledQuotes.scala:10-11]()

## Core Abstractions

### Expr[T] and Type[T]

`Expr[T]` represents a quoted expression of type `T`, while `Type[T]` represents a type at the meta-level. Both are abstract classes with implementations provided by `QuotesImpl`.

Title: "Expression and Type Representation"
```mermaid
graph LR
    ExprAbstract["Expr[T]<br/>(abstract)"]
    TypeAbstract["Type[T]<br/>(abstract)"]
    ExprImpl["ExprImpl<br/>(runtime.impl)"]
    TypeImpl["TypeImpl<br/>(runtime.impl)"]
    Tree["tpd.Tree<br/>(compiler AST)"]
    TypeTree["TypeTree<br/>(compiler AST)"]
    
    ExprAbstract -.implemented by.-> ExprImpl
    TypeAbstract -.implemented by.-> TypeImpl
    ExprImpl --> Tree
    TypeImpl --> TypeTree
```
Sources: [library/src/scala/quoted/Expr.scala:5-9](), [library/src/scala/quoted/Type.scala:7-11](), [compiler/src/scala/quoted/runtime/impl/QuotesImpl.scala:454-456]()

### Quotes Context

The `Quotes` trait provides the context for metaprogramming operations. It is implicitly available in macro implementations and provides:

- Extension methods on `Expr[T]` (`show`, `matches`, `valueOrAbort`, `isExprOf`, `asExprOf`) [library/src/scala/quoted/Quotes.scala:45-117]()
- Access to the reflection API via the `reflect` module [library/src/scala/quoted/Quotes.scala:134-134]()
- Conversion between `Expr[T]` and reflection `Term` [compiler/src/scala/quoted/runtime/impl/QuotesImpl.scala:91-92]()

For details, see [Quotes and Splices API](#6.1).
Sources: [library/src/scala/quoted/Quotes.scala:37-101]()

## Compilation Flow

Metaprogramming constructs are processed through multiple compiler phases:

| Phase | Component | Purpose |
|-------|-----------|---------|
| Inlining | `Inlining` | Expands inline methods and transparent inline methods |
| Staging | `Staging` | Checks staging level consistency, heals types across levels |
| Pickler | `Pickler` | Serializes typed ASTs to TASTy format |
| PostTyper | `Splicer.splice` | Evaluates macro splices by interpreting quoted code |

Title: "Macro Expansion Flow Through Compiler Phases"
```mermaid
graph TB
    Source["Source Code<br/>with macros"]
    Parser["Parser"]
    Typer["Typer"]
    Inlining["Inlining phase"]
    Splicer["Splicer.splice"]
    Staging["Staging phase"]
    Pickler["Pickler phase"]
    Backend["Backend"]
    
    Source --> Parser
    Parser --> Typer
    Typer --> Inlining
    Inlining --> Splicer
    Splicer --> Staging
    Staging --> Pickler
    Pickler --> Backend
    
    Splicer -.creates.-> QuotesImpl["QuotesImpl"]
    Splicer -.uses.-> Interpreter["Interpreter"]
    Staging -.uses.-> CrossStageSafety["CrossStageSafety"]
```
Sources: [compiler/src/dotty/tools/dotc/quoted/MacroExpansion.scala:10-11](), [compiler/src/dotty/tools/dotc/quoted/PickledQuotes.scala:10-11]()

## Reflection API Overview

The `quotes.reflect` module provides access to the compiler's typed AST representation. Key modules include:

| Module | Purpose | Key Types |
|--------|---------|-----------|
| `Tree` | AST node operations | `Tree`, `Term`, `Definition`, `TypeTree` |
| `TypeRepr` | Type representation | `TypeRef`, `TermRef`, `AppliedType`, `MethodType` |
| `Symbol` | Symbol operations | `Symbol.newClass`, `Symbol.newMethod`, `Symbol.requiredClass` |
| `Printer` | AST printing | `TreeCode`, `TreeStructure`, `TypeReprCode` |
| `report` | Error reporting | `report.error`, `report.warning`, `report.throwError` |

The reflection API is documented in detail in [Quotes and Splices API](#6.1).

Title: "Reflection API Structure in QuotesImpl"
```mermaid
graph TB
    Quotes["Quotes trait"]
    reflectModule["quotes.reflect"]
    
    TreeModule["Tree module"]
    TypeReprModule["TypeRepr module"]
    SymbolModule["Symbol module"]
    PrinterModule["Printer module"]
    
    TreeMethods["TreeMethods<br/>(extension methods)"]
    TypeReprMethods["TypeReprMethods<br/>(extension methods)"]
    SymbolMethods["SymbolMethods<br/>(extension methods)"]
    
    Quotes --> reflectModule
    reflectModule --> TreeModule
    reflectModule --> TypeReprModule
    reflectModule --> SymbolModule
    reflectModule --> PrinterModule
    
    TreeModule --> TreeMethods
    TypeReprModule --> TypeReprMethods
    SymbolModule --> SymbolMethods
```
Sources: [library/src/scala/quoted/Quotes.scala:119-250](), [compiler/src/scala/quoted/runtime/impl/QuotesImpl.scala:86-137]()

## QuotesImpl Implementation

`QuotesImpl` is the runtime implementation of the `Quotes` trait that bridges user-facing APIs to compiler internals.

Title: "QuotesImpl Key Responsibilities"
```mermaid
graph TB
    QuotesImpl["QuotesImpl"]
    
    ExprConversion["Expr ↔ Term conversion<br/>(asTerm, asExpr)"]
    TreeOperations["Tree operations<br/>(show, matches, changeOwner)"]
    TypeOperations["Type operations<br/>(TypeRepr.of, =:=, <:<)"]
    SymbolOps["Symbol operations<br/>(newClass, newMethod, requiredClass)"]
    PatternMatch["Pattern matching<br/>(QuoteMatcher.treeMatch)"]
    
    QuotesImpl --> ExprConversion
    QuotesImpl --> TreeOperations
    QuotesImpl --> TypeOperations
    QuotesImpl --> SymbolOps
    QuotesImpl --> PatternMatch
```
The implementation maintains the current compilation context and provides access to compiler internals while maintaining a safe, typed interface.
Sources: [compiler/src/scala/quoted/runtime/impl/QuotesImpl.scala:45-95](), [compiler/src/scala/quoted/runtime/impl/QuotesImpl.scala:420-499]()

## Macro Expansion

Macro expansion happens through the `Splicer` class, which interprets spliced expressions to produce code. The process involves:

1.  **Splice detection** - Identify `${ ... }` expressions in quotes
2.  **Interpretation** - Execute the macro code using the `Interpreter`
3.  **Tree conversion** - Convert resulting `Expr[T]` back to compiler AST
4.  **Validation** - Check for escaped variables and type safety

For details, see [Macro Expansion](#6.2).
Sources: [compiler/src/dotty/tools/dotc/quoted/MacroExpansion.scala:10-11]()

## TASTy Integration

The metaprogramming system relies on TASTy (Typed Abstract Syntax Trees) for portable representation of typed code. Key components:

| Component | Purpose | Key Methods |
|-----------|---------|-------------|
| `TastyPickler` | Serializes AST to binary | `newSection`, `assembleParts` |
| `TreePickler` | Pickles tree nodes | `pickle`, `pickleTree` |
| `TastyUnpickler` | Deserializes TASTy | `unpickle` |
| `TreeUnpickler` | Unpickles tree nodes | `readTree`, `readTpt` |

TASTy enables separate compilation and allows macros to consume definitions from already-compiled dependencies. For details, see [TASTy Format](#6.3).
Sources: [compiler/src/dotty/tools/dotc/quoted/PickledQuotes.scala:10-11]()

## Pattern Matching on Quotes

The `QuoteMatcher` class implements pattern matching on quoted expressions. It supports:

-   **Term holes** - Extract subexpressions matching a pattern
-   **Type holes** - Extract types from patterns
-   **Higher-order holes** - Extract functions with specific parameter patterns

The matcher validates that the scrutinee matches the pattern structure and returns bindings for holes. For details, see [Quote Pattern Matching](#6.4).

Title: "QuoteMatcher Pattern Matching Process"
```mermaid
graph TB
    Pattern["Quote Pattern<br/>'{val x: Int = $expr; ???}'"]
    Scrutinee["Scrutinee<br/>'{ val y: Int = 42; ... }'"]
    
    QuoteMatcher["QuoteMatcher.treeMatch"]
    InstrumentTypeHoles["instrumentTypeHoles<br/>(extract type patterns)"]
    TreeMatch["Tree matching<br/>(=?= operator)"]
    TypeApprox["Type approximation<br/>(for GADT inference)"]
    Result["Option[Tuple]<br/>(bindings for holes)"]
    
    Pattern --> QuoteMatcher
    Scrutinee --> QuoteMatcher
    QuoteMatcher --> InstrumentTypeHoles
    InstrumentTypeHoles --> TreeMatch
    TreeMatch --> TypeApprox
    TypeApprox --> Result
```
Sources: [compiler/src/scala/quoted/runtime/impl/QuoteMatcher.scala:110-139]()

## Staging and Level Checking

The `Staging` phase enforces cross-stage safety by tracking nesting levels of quotes and splices. Each level represents a stage in multi-stage programming:

-   **Level 0**: Runtime code
-   **Level 1**: Quoted code `'{ ... }`
-   **Level -1**: Spliced code `${ ... }`

The `CrossStageSafety` checker ensures references don't escape their defining level. The `HealType` mechanism adjusts type references when they cross levels. For details, see [Staging and Level Checking](#6.5).
Sources: [compiler/src/dotty/tools/dotc/quoted/StagingLevel.scala:10-11]()

## Expression Operations

The `Expr` class provides several operations to manipulate expressions:

| Operation | Description |
|-----------|-------------|
| `show` | Displays a source-like representation of the expression |
| `matches` | Compares expression structure with another expression |
| `valueOrAbort` | Extracts the value from a constant expression |
| `betaReduce` | Optimizes by reducing function applications |

Sources: [library/src/scala/quoted/Expr.scala:12-53](), [library/src/scala/quoted/Quotes.scala:45-89]()

## Collection Operations

Special support is provided for collections in metaprogramming:

| Function | Description |
|----------|-------------|
| `Expr.ofSeq` | Creates an expression representing a sequence from a sequence of expressions |
| `Expr.ofList` | Creates an expression representing a list from a sequence of expressions |
| `Expr.ofTupleFromSeq` | Creates an expression representing a tuple from a sequence of expressions |
| `Varargs.apply` | Creates a sequence expression for use as varargs |
| `Varargs.unapply` | Extracts individual expressions from a sequence expression |

Sources: [library/src/scala/quoted/Expr.scala:87-251](), [library/src/scala/quoted/Varargs.scala:8-57]()

## Printers and Debugging

Several printers are provided to visualize code expressions:

1.  **SourceCode**: Prints a source-like representation [compiler/src/scala/quoted/runtime/impl/printers/SourceCode.scala:8-22]()
2.  **Extractors**: Shows the structure using extractors [compiler/src/scala/quoted/runtime/impl/printers/Extractors.scala:7-20]()

Title: "Expression Printing Flow"
```mermaid
flowchart TD
    A["Expr[T]"] --> B["quotes.reflect.asTerm"]
    B --> C["Term Representation"]
    C --> D["SourceCode.showTree"]
    C --> E["Extractors.showTree"]
    D --> F["Source-like String"]
    E --> G["Structure String"]
    
    style A fill:white,stroke:black
    style B fill:white,stroke:black
    style C fill:white,stroke:black
    style D fill:white,stroke:black
    style E fill:white,stroke:black
    style F fill:white,stroke:black
    style G fill:white,stroke:black
```
Sources: [compiler/src/scala/quoted/runtime/impl/printers/SourceCode.scala:8-22](), [compiler/src/scala/quoted/runtime/impl/printers/Extractors.scala:7-20]()

## Experimental Features

Some metaprogramming features are still marked as experimental:

1.  `ClassDef.apply` and `ClassDef.module` for creating class definitions
2.  `Symbol` creation methods like `newClass` and `newModule`
3.  Special language features like erased parameters in metaprogramming contexts

These experimental features are tracked in the compiler to ensure backward compatibility.
Sources: [tests/run-tasty-inspector/stdlibExperimentalDefinitions.scala:67-79](), [project/MiMaFilters.scala:19-28]()

---

