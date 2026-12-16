<!-- source: DeepWiki mcp.deepwiki.com · repo gleam-lang/gleam · page 3 Code Generation · fetched 2026-11-17 -->

# Code Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [compiler-core/src/codegen.rs](compiler-core/src/codegen.rs)
- [compiler-core/src/erlang.rs](compiler-core/src/erlang.rs)
- [compiler-core/src/erlang/pattern.rs](compiler-core/src/erlang/pattern.rs)
- [compiler-core/src/erlang/snapshots/gleam_core__erlang__tests__integration_test3.snap](compiler-core/src/erlang/snapshots/gleam_core__erlang__tests__integration_test3.snap)
- [compiler-core/src/erlang/tests.rs](compiler-core/src/erlang/tests.rs)
- [compiler-core/src/erlang/tests/inlining.rs](compiler-core/src/erlang/tests/inlining.rs)
- [compiler-core/src/inline.rs](compiler-core/src/inline.rs)
- [compiler-core/src/javascript.rs](compiler-core/src/javascript.rs)
- [compiler-core/src/javascript/expression.rs](compiler-core/src/javascript/expression.rs)
- [compiler-core/src/javascript/tests.rs](compiler-core/src/javascript/tests.rs)
- [compiler-core/src/javascript/tests/inlining.rs](compiler-core/src/javascript/tests/inlining.rs)
- [compiler-core/src/javascript/tests/snapshots/gleam_core__javascript__tests__inlining__do_not_inline_parameters_that_have_side_effects.snap](compiler-core/src/javascript/tests/snapshots/gleam_core__javascript__tests__inlining__do_not_inline_parameters_that_have_side_effects.snap)
- [compiler-core/src/javascript/tests/snapshots/gleam_core__javascript__tests__inlining__do_not_inline_parameters_used_more_than_once.snap](compiler-core/src/javascript/tests/snapshots/gleam_core__javascript__tests__inlining__do_not_inline_parameters_used_more_than_once.snap)
- [compiler-core/src/javascript/tests/snapshots/gleam_core__javascript__tests__inlining__inline_function_which_calls_other_function.snap](compiler-core/src/javascript/tests/snapshots/gleam_core__javascript__tests__inlining__inline_function_which_calls_other_function.snap)
- [compiler-core/src/javascript/tests/snapshots/gleam_core__javascript__tests__inlining__inline_function_with_use.snap](compiler-core/src/javascript/tests/snapshots/gleam_core__javascript__tests__inlining__inline_function_with_use.snap)
- [compiler-core/src/javascript/tests/snapshots/gleam_core__javascript__tests__inlining__inline_function_with_use_and_anonymous.snap](compiler-core/src/javascript/tests/snapshots/gleam_core__javascript__tests__inlining__inline_function_with_use_and_anonymous.snap)
- [compiler-core/src/javascript/tests/snapshots/gleam_core__javascript__tests__inlining__inline_higher_order_function.snap](compiler-core/src/javascript/tests/snapshots/gleam_core__javascript__tests__inlining__inline_higher_order_function.snap)
- [compiler-core/src/javascript/tests/snapshots/gleam_core__javascript__tests__inlining__inline_higher_order_function_anonymous.snap](compiler-core/src/javascript/tests/snapshots/gleam_core__javascript__tests__inlining__inline_higher_order_function_anonymous.snap)
- [compiler-core/src/javascript/tests/snapshots/gleam_core__javascript__tests__inlining__inline_higher_order_function_with_capture.snap](compiler-core/src/javascript/tests/snapshots/gleam_core__javascript__tests__inlining__inline_higher_order_function_with_capture.snap)
- [compiler-core/src/javascript/typescript.rs](compiler-core/src/javascript/typescript.rs)

</details>



## Purpose and Scope

This document describes the code generation phase of the Gleam compiler, which transforms a `TypedModule` into executable Erlang or JavaScript code. Code generation occurs after parsing ([Compilation Pipeline](#2.1)), type inference ([Type Inference System](#2.3)), and pattern compilation ([Pattern Matching and Exhaustiveness](#2.4)).

## Architecture Overview

The Gleam compiler supports two primary code generation targets: Erlang and JavaScript. Both backends share a common typed AST representation defined in `compiler-core/src/ast.rs` but generate target-specific code with distinct strategies and runtime semantics. A significant shared optimization is the **Function Inlining** pass, which occurs before target-specific generation to remove higher-order function overhead and enable tail-call optimization [compiler-core/src/inline.rs:4-28]().

### Code Generation Flow

```mermaid
flowchart TB
    TypedAST["TypedModule<br/>(ast.rs:2010)"]
    
    subgraph "Optimization Pass"
        Inline["inline::module()<br/>(inline.rs:148)"]
    end
    
    subgraph "Target Selection"
        TargetCheck["Target::Erlang or<br/>Target::JavaScript<br/>(build.rs:12)"]
    end
    
    subgraph "Erlang Backend"
        ErlGen["erlang::module()<br/>(erlang.rs:215)"]
        ErlGenerator["Generator struct<br/>(erlang.rs:106)"]
        ErlPatterns["PatternGenerator<br/>(erlang/pattern.rs:14)"]
        ErlOutput[".erl Source<br/>.hrl Headers<br/>.app Files"]
    end
    
    subgraph "JavaScript Backend"
        JSGen["Generator::compile()<br/>(javascript.rs:205)"]
        JSExpr["expression::Generator<br/>(javascript/expression.rs)"]
        JSDecision["decision::case()<br/>(javascript/decision.rs)"]
        JSOutput[".mjs ES Modules<br/>.d.mts Type Defs"]
    end
    
    TypedAST --> Inline
    Inline --> TargetCheck
    TargetCheck -->|Erlang| ErlGen
    TargetCheck -->|JavaScript| JSGen
    
    ErlGen --> ErlGenerator
    ErlGenerator --> ErlPatterns
    ErlPatterns --> ErlOutput
    
    JSGen --> JSExpr
    JSGen --> JSDecision
    JSExpr --> JSOutput
    JSDecision --> JSOutput
```

**Sources:** [compiler-core/src/inline.rs:148-165](), [compiler-core/src/erlang.rs:106-118](), [compiler-core/src/javascript.rs:205-210](), [compiler-core/src/erlang/pattern.rs:14-36]()

### Target-Specific Compilation Contexts

| Aspect | Erlang Backend | JavaScript Backend |
|--------|----------------|-------------------|
| Entry Point | `module()` function [erlang.rs:215]() | `Generator::compile()` method [javascript.rs:205]() |
| Output Format | `.erl` source, `.hrl` records, `.app` applications | `.mjs` ES modules, `.d.mts` TypeScript declarations |
| Pattern Matching | Native Erlang patterns | Compiled decision trees [javascript/decision.rs]() |
| Tail Call Optimization | Native BEAM support | `while(true)` loop generation [javascript/expression.rs:149]() |
| Type Annotations | `-spec` directives | `.d.mts` TypeScript files [javascript.rs:45]() |

**Sources:** [compiler-core/src/erlang.rs:215-220](), [compiler-core/src/javascript.rs:205-220](), [compiler-core/src/javascript/expression.rs:149-150]()

## Erlang Backend

The Erlang code generator produces idiomatic Erlang code that leverages BEAM VM features like native pattern matching and proper tail calls. It uses the `Generator` struct to maintain module-level state, such as whether `echo` has been used [erlang.rs:117](). For details, see [Erlang Backend](#3.1).

### Variable Name Management

Erlang does not allow shadowing, so the `FunctionGenerator` tracks `variable_names` and `taken_names` [erlang.rs:155-191](). It maps Gleam source spans to unique Erlang identifiers (e.g., `A`, `A@1`) to maintain semantic equivalence [erlang.rs:143-150]().

**Sources:** [compiler-core/src/erlang.rs:123-191]()

## JavaScript Backend

The JavaScript backend generates ES modules, handling Gleam's expression-oriented nature within JavaScript's statement-oriented framework. For details, see [JavaScript Backend](#3.2).

### Position and Ordering

The `Position` enum [javascript/expression.rs:19-37]() determines if an expression is in a `Tail` position (requiring `return`), a `Statement` position (discarded), or an `Expression` position. The `Ordering` enum [javascript/expression.rs:85-88]() determines if blocks can be "lifted" into the statement level or must remain in Immediately Invoked Function Expressions (IIFEs) to preserve left-to-right evaluation order [javascript/expression.rs:58-83]().

```mermaid
flowchart LR
    subgraph "expression.rs Entities"
        Pos["Position Enum<br/>(line 19)"]
        Ord["Ordering Enum<br/>(line 85)"]
        Scope["Scope struct<br/>(line 145)"]
    end
    
    Pos -->|Expression| Ord
    Scope -->|Tracks| UserVars["user_variables<br/>(im::HashMap)"]
```

**Sources:** [compiler-core/src/javascript/expression.rs:19-88](), [compiler-core/src/javascript/expression.rs:145-160]()

## JavaScript Runtime (Prelude)

Gleam provides a runtime for JavaScript via `prelude.mjs`, which is included as a template [javascript.rs:39](). It provides the necessary runtime semantics for BitArrays and type helpers. For details, see [JavaScript Runtime (Prelude)](#3.3).

**Sources:** [compiler-core/src/javascript.rs:39-40]()

## TypeScript Declarations

Gleam generates `.d.mts` files to enable type-safe interop. The `TypeScriptGenerator` [javascript/typescript.rs:187]() translates Gleam's `Type` variants (e.g., `Type::Var`, `Type::Named`) into TypeScript types, handling generic usage counts to determine if a type should be `any` or a named generic [javascript/typescript.rs:88-124](). For details, see [TypeScript Declarations](#3.4).

**Sources:** [compiler-core/src/javascript/typescript.rs:187-203](), [compiler-core/src/javascript/typescript.rs:88-124]()

## Function Inlining

Function inlining is a critical optimization pass implemented in `compiler-core/src/inline.rs`. It replaces function calls with the function body, which is especially useful for `use` sugar and higher-order functions like `result.map` [inline.rs:18-54](). The `Inliner` struct uses an AST folder to traverse the module and apply replacements [inline.rs:152-167]().

**Sources:** [compiler-core/src/inline.rs:4-113](), [compiler-core/src/inline.rs:148-165]()

---

