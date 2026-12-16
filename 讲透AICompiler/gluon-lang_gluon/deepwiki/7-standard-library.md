<!-- source: DeepWiki mcp.deepwiki.com · repo gluon-lang/gluon · page 7 Standard Library · fetched 2026-11-17 -->

# Standard Library

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/lisp/lisp.glu](examples/lisp/lisp.glu)
- [examples/lisp/parser.glu](examples/lisp/parser.glu)
- [repl/src/repl.glu](repl/src/repl.glu)
- [std/parser.glu](std/parser.glu)
- [std/prelude.glu](std/prelude.glu)
- [tests/pass/lisp.glu](tests/pass/lisp.glu)
- [tests/pass/parser.glu](tests/pass/parser.glu)

</details>



The Gluon Standard Library provides the core functionality necessary for writing Gluon programs. It includes essential types, typeclasses, functions, and utilities that form the foundation of the language. The standard library supports Gluon's focus on being an embeddable, statically-typed, functionally-oriented programming language.

For information about the prelude specifically, see [Prelude](#7.1).

## Overview

The standard library is structured into modules addressing different aspects of functionality needed for typical programming tasks. The central component is the prelude, which automatically imports core functionality into every Gluon program.

### Standard Library Structure

```mermaid
graph TB
    Prelude["Prelude (prelude.glu)"] --> CoreTypes["Core Types"]
    Prelude --> Typeclasses["Typeclasses"]
    Prelude --> CoreFunctions["Core Functions"]
    Prelude --> Operators["Operators"]
    
    CoreTypes --> Option["Option"]
    CoreTypes --> Bool["Bool"]
    CoreTypes --> Array["Array"]
    CoreTypes --> IO["IO"]
    
    Typeclasses --> Functor["Functor"]
    Typeclasses --> Applicative["Applicative"]
    Typeclasses --> Alternative["Alternative"]
    Typeclasses --> Monad["Monad"]
    Typeclasses --> Semigroup["Semigroup"]
    Typeclasses --> Monoid["Monoid"]
    Typeclasses --> Group["Group"]
    Typeclasses --> Eq["Eq"]
    Typeclasses --> Ord["Ord"]
    Typeclasses --> Show["Show"]
    Typeclasses --> Num["Num"]
    Typeclasses --> Category["Category"]
    
    Utilities["Utility Libraries"] --> Parser["Parser Combinators"]
    Utilities --> EffectSystem["Effect System"]
    
    EffectSystem --> IOEffect["IO Effect"]
    EffectSystem --> StateEffect["State Effect"]
    EffectSystem --> ErrorEffect["Error Effect"]
    EffectSystem --> ReaderEffect["Reader Effect"]
```

Sources: [std/prelude.glu:1-82](), [repl/src/repl.glu:1-25]()

## Prelude

The prelude (`std/prelude.glu`) is implicitly imported into every Gluon file, unless explicitly disabled with the `//@NO-IMPLICIT-PRELUDE` comment. It brings essential functionality into scope without requiring explicit imports.

### Prelude Components

The prelude imports and re-exports:

| Category | Components |
|----------|------------|
| **Types** | `IO`, `Ordering`, `Option`, `Bool`, `Array` |
| **Typeclasses** | `Semigroup`, `Monoid`, `Group`, `Eq`, `Ord`, `Category`, `Functor`, `Applicative`, `Alternative`, `Monad`, `Num`, `Show` |
| **Functions** | `append`, `empty`, `id`, `compose`, `negate`, `show`, `not`, `error`, `flat_map` |
| **Operators** | `(<>)`, `(==)`, `(/=)`, `(<)`, `(<=)`, `(>=)`, `(>)`, `(+)`, `(-)`, `(*)`, `(/)`, `(++)`, `(<\|)` |

Sources: [std/prelude.glu:4-82]()

## Core Typeclasses

Gluon follows a typeclass-based approach similar to Haskell. The standard library provides implementations of common typeclasses.

### Typeclass Hierarchy

```mermaid
graph TD
    Functor --> Applicative
    Applicative --> Monad
    Applicative --> Alternative
    
    Semigroup --> Monoid
    Monoid --> Group
    
    Eq --> Ord
    
    Category["Category (id, compose)"]
    Num["Num (+, -, *, /)"]
    Show["Show (show)"]
    Foldable["Foldable"]
```

Sources: [std/prelude.glu:4-20]()

## Parser Combinator Library

The parser combinator library (`std/parser.glu`) is a significant component of the standard library. It provides a composable way to create parsers for various syntax structures.

### Key Types

```
type OffsetString = { start : Int, end : Int, buffer : String }
type Position = Int
type Error = { position : Position, message : String }
type ParseResult a = Result Error { value : a, buffer : OffsetString }
type Parser a = OffsetString -> ParseResult a
```

### Parser Components and Flow

```mermaid
flowchart TB
    Input["Input String"] --> Parser["Parser a"]
    Parser --> ParseResult["ParseResult a"]
    ParseResult --> Success["Success: {value: a, buffer: OffsetString}"]
    ParseResult --> Failure["Failure: {position: Int, message: String}"]
    
    subgraph Combinators["Parser Combinators"]
        Any["any: Parser Char"]
        Satisfy["satisfy: (Char -> Bool) -> Parser Char"]
        Token["token: Char -> Parser Char"]
        Many["many: Parser a -> Parser (List a)"]
        Many1["many1: Parser a -> Parser (List a)"]
        Between["between: Parser a -> Parser b -> Parser c -> Parser c"]
        SepBy["sep_by: Parser a -> Parser b -> Parser (List a)"]
    end
    
    subgraph Instances["Typeclass Instances"]
        FunctorParser["Functor Parser"]
        ApplicativeParser["Applicative Parser"]
        AlternativeParser["Alternative Parser"]
        MonadParser["Monad Parser"]
    end
```

The parser library provides a rich set of combinators for building complex parsers:

| Combinator | Purpose |
|------------|---------|
| `any` | Parses any character |
| `satisfy` | Creates a parser that succeeds if a predicate is true |
| `token` | Parses a specific character |
| `many` | Parses zero or more occurrences |
| `many1` | Parses one or more occurrences |
| `between` | Parses something between two delimiters |
| `sep_by` | Parses elements separated by a delimiter |
| `recognize` | Returns the parsed string rather than the parsed value |
| `spaces` | Skips whitespace |
| `(<?>)` | Provides custom error messages |

Sources: [std/parser.glu:1-312]()

### Parser Usage Example

The parser library is used to implement parsers for various syntax structures, including a Lisp parser in the examples:

```
// Creating a simple parser for a Lisp atom
let atom : Parser Expr =
    let symbol = one_of "!#$%&|*+-/:<=>?@^_~"
    let alpha = satisfy char.is_alphabetic
    let alpha_num = satisfy char.is_alphanumeric
    map (\x -> Atom x) (recognize ((alpha <|> symbol) *> skip_many (alpha_num <|> symbol)))
```

Sources: [examples/lisp/parser.glu:35-39](), [tests/pass/lisp.glu:11-34](), [tests/pass/parser.glu:6-12]()

## Effect System

The effect system provides a way to handle side effects in a pure functional manner. It's built around the `Eff` type and various effect handlers.

### Core Effect Components

```mermaid
graph TD
    Eff["Eff effects a"] --> EffectTypes["Effect Types"]
    Eff --> Handlers["Effect Handlers"]
    
    EffectTypes --> IO["IO"]
    EffectTypes --> State["State s"]
    EffectTypes --> Reader["Reader r"]
    EffectTypes --> Error["Error e"]
    EffectTypes --> Lift["Lift m"]
    EffectTypes --> Reference["Reference"]
    
    Handlers --> RunPure["run_pure"]
    Handlers --> RunState["run_state/eval_state"]
    Handlers --> RunError["run_error"]
    Handlers --> RunReader["run_reader"]
    Handlers --> RunLift["run_lift"]
```

The REPL provides a good example of using the effect system:

```
type ReplEffect r a = [| reader : Reader Repl, state : State Settings, lift : Lift IO | r |] a
```

This represents a computation that can:
- Read from a `Repl` environment
- Modify `Settings` state
- Perform IO operations

Sources: [repl/src/repl.glu:26-27](), [repl/src/repl.glu:232-263]()

## Standard Library Usage

To use modules from the standard library beyond what's in the prelude, you import them using the `import!` syntax:

```
let { Parser, parse } = import! std.parser
let list @ { List, ? } = import! std.list
let string = import! std.string
```

This pattern is seen throughout the REPL and example code.

Sources: [repl/src/repl.glu:1-24](), [examples/lisp/lisp.glu:1-16]()

## Practical Example: Lisp Interpreter

The Lisp interpreter example demonstrates how to use various standard library components to build a non-trivial application:

```mermaid
flowchart TB
    Input["Lisp Source"] --> Parser["Parser (std.parser)"]
    Parser --> AST["Lisp AST (Expr)"]
    AST --> Eval["Evaluator (Effect System)"]
    Eval --> Result["Evaluation Result"]
    
    subgraph StandardLibraryComponents["Standard Library Components Used"]
        ParserLib["Parser Library"]
        EffectLib["Effect System"]
        StringLib["String Functions"]
        ListLib["List Functions"]
        TypeclassLib["Typeclasses"]
    end
```

The example makes extensive use of:
- Parser combinators to parse Lisp syntax
- Effect system to handle state and errors
- Common typeclasses like `Functor`, `Applicative`, and `Monad`
- Data structures like `List` and `Map`

Sources: [examples/lisp/lisp.glu:1-221](), [tests/pass/lisp.glu:1-66]()

## Summary

The Gluon Standard Library provides a comprehensive set of tools for functional programming:

1. **Core Types and Typeclasses** - Fundamental abstractions like `Functor`, `Monad`, etc.
2. **Parser Combinator Library** - Flexible parsing capabilities
3. **Effect System** - Clean handling of side effects
4. **Utility Functions** - Common operations on strings, arrays, lists, etc.

These components are designed to work together cohesively, enabling expressive and type-safe programming in Gluon.

Sources: [std/prelude.glu:1-82](), [std/parser.glu:1-312](), [repl/src/repl.glu:1-264]()

---

