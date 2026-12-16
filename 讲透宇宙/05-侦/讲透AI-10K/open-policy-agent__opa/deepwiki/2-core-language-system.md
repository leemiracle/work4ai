<!-- source: DeepWiki mcp.deepwiki.com · repo open-policy-agent/opa · page 2 Core Language System · fetched 2026-11-19 -->

# Core Language System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ast/check.go](ast/check.go)
- [ast/compare.go](ast/compare.go)
- [ast/compile.go](ast/compile.go)
- [ast/compile_test.go](ast/compile_test.go)
- [ast/parser.go](ast/parser.go)
- [ast/parser_ext.go](ast/parser_ext.go)
- [ast/parser_test.go](ast/parser_test.go)
- [ast/policy.go](ast/policy.go)
- [ast/policy_test.go](ast/policy_test.go)
- [ast/term.go](ast/term.go)
- [ast/transform.go](ast/transform.go)
- [ast/visit.go](ast/visit.go)
- [v1/ast/annotations.go](v1/ast/annotations.go)
- [v1/ast/capabilities_test.go](v1/ast/capabilities_test.go)
- [v1/ast/compile.go](v1/ast/compile.go)
- [v1/ast/compile_stage_test.go](v1/ast/compile_stage_test.go)
- [v1/ast/compile_test.go](v1/ast/compile_test.go)
- [v1/ast/conflicts.go](v1/ast/conflicts.go)
- [v1/ast/parser.go](v1/ast/parser.go)
- [v1/ast/parser_bench_test.go](v1/ast/parser_bench_test.go)
- [v1/ast/parser_test.go](v1/ast/parser_test.go)
- [v1/ast/policy.go](v1/ast/policy.go)
- [v1/ast/policy_bench_test.go](v1/ast/policy_bench_test.go)
- [v1/ast/schema_test.go](v1/ast/schema_test.go)
- [v1/ast/slices.go](v1/ast/slices.go)
- [v1/ast/unify.go](v1/ast/unify.go)
- [v1/ast/varset.go](v1/ast/varset.go)
- [v1/ast/visit.go](v1/ast/visit.go)

</details>



This document provides an overview of OPA's Rego language implementation stack: the AST data model, parser, compiler, code formatter, built-in function registry, and capabilities framework. All of these components live primarily in the `ast/`, `v1/ast/`, and `v1/format/` packages.

For how compiled policies are *evaluated* at runtime, see [Policy Evaluation](#3). For the CLI commands that invoke these components (`opa fmt`, `opa check`, `opa build`), see [Command Line Interface](#5).

---

## Package Organization

The codebase maintains two parallel copies of the core language packages:

| Package | Root Path | Default `RegoVersion` | Role |
|---|---|---|---|
| `ast` | `ast/` | `RegoV0` | Compatibility shim — re-exports `v1/ast` types with v0 defaults |
| `v1/ast` | `v1/ast/` | `RegoV1` | Canonical implementation of all AST types and logic |
| `v1/format` | `v1/format/` | N/A | Rego source code formatter |

Files in `ast/` (e.g., `ast/parser.go`, `ast/compile.go`, `ast/term.go`) declare their types entirely as aliases pointing into `v1/ast`. The only substantive difference is that the outer package overrides `DefaultRegoVersion` to `RegoV0` for backward compatibility.

**Diagram: Shim Package Forwarding**

```mermaid
graph LR
    subgraph "ast/ (compat shim)"
        AP["ast/parser.go\nDefaultRegoVersion=RegoV0"]
        AC["ast/compile.go"]
        AT["ast/term.go"]
        APo["ast/policy.go"]
        AV["ast/visit.go"]
    end
    subgraph "v1/ast/ (implementation)"
        VP["v1/ast/parser.go\nDefaultRegoVersion=RegoV1"]
        VC["v1/ast/compile.go"]
        VT["v1/ast/term.go"]
        VPo["v1/ast/policy.go"]
        VV["v1/ast/visit.go"]
    end
    AP -->|"type Parser = v1.Parser"| VP
    AC -->|"type Compiler = v1.Compiler"| VC
    AT -->|"type Term = v1.Term"| VT
    APo -->|"type Module = v1.Module"| VPo
    AV -->|"type GenericVisitor = v1.GenericVisitor"| VV
```

Sources: [ast/parser.go:37-45](), [ast/compile.go:15-66](), [ast/term.go:22-105](), [ast/policy.go:104-155](), [ast/visit.go:9-127]()

---

## Rego Version Model

The `RegoVersion` type (defined in `v1/ast/parser.go`) controls which syntax features are recognized by the parser and which checks are enforced by the compiler.

| Constant | Integer | Description |
|---|---|---|
| `RegoUndefined` | 0 | Sentinel — fall back to the package's `DefaultRegoVersion` |
| `RegoV0` | 1 | Original Rego syntax. `if`/`contains` optional; fewer strict checks |
| `RegoV0CompatV1` | 2 | Module must comply with both v0 and v1 syntax; requires `import rego.v1` or `import future.keywords` |
| `RegoV1` | 3 | OPA 1.0 syntax. `if`/`contains` required; future keywords built-in |

The outer `ast` package sets `DefaultRegoVersion = RegoV0` [ast/parser.go:16]() while `v1/ast` sets `DefaultRegoVersion = RegoV1` [v1/ast/parser.go:45]().

`NewParser()` in the outer package explicitly applies the v0 default [ast/parser.go:43-45]():

```go
func NewParser() *Parser {
	return v1.NewParser().WithRegoVersion(DefaultRegoVersion)
}
```

Similarly, `NewCompiler()` in the outer package calls `WithDefaultRegoVersion(DefaultRegoVersion)` [ast/compile.go:63-66]().

Sources: [ast/parser.go:13-45](), [v1/ast/parser.go:42-59](), [ast/compile.go:63-66](), [ast/compile_test.go:12-74]()

---

## Subsystem Overview and Data Flow

**Diagram: Source to Compiled Module Pipeline**

```mermaid
flowchart TD
    src["Source Text (.rego file)"]
    parser["Parser\nv1/ast/parser.go\nNewParser().Parse()"]
    module["Module AST\nv1/ast/policy.go\nModule struct"]
    compiler["Compiler\nv1/ast/compile.go\nNewCompiler().Compile()"]
    compiled["Compiled Module\n(rule index, module tree, dep graph)"]
    formatter["Formatter\nv1/format/format.go\nSourceWithOpts() / AstWithOpts()"]
    formatted["Formatted Source Bytes"]

    src --> parser
    parser --> module
    module --> compiler
    compiler --> compiled
    module --> formatter
    formatter --> formatted
```

Sources: [v1/ast/parser.go:143-208](), [ast/compile.go:63-96](), [ast/parser_ext.go:189-198]()

---

## AST Data Model

The fundamental building block is the `Term` struct, which pairs a `Value` with an optional source `Location`. The `Value` interface is implemented by every Rego value type.

**Diagram: AST Value Type Hierarchy**

```mermaid
classDiagram
    class Term {
        +Value Value
        +Location *Location
    }
    class Value {
        <<interface>>
    }
    class Null
    class Boolean
    class Number
    class String
    class Var
    class Ref
    class Array
    class Set
    class Object
    class ArrayComprehension
    class ObjectComprehension
    class SetComprehension
    class Call

    Term --> Value
    Value <|-- Null
    Value <|-- Boolean
    Value <|-- Number
    Value <|-- String
    Value <|-- Var
    Value <|-- Ref
    Value <|-- Array
    Value <|-- Set
    Value <|-- Object
    Value <|-- ArrayComprehension
    Value <|-- ObjectComprehension
    Value <|-- SetComprehension
    Value <|-- Call
```

Sources: [ast/term.go:15-30](), [ast/term.go:99-105](), [v1/ast/parser.go:65-74]()

### Module and Rule Structure

A `Module` is the top-level AST node produced by parsing a `.rego` file. It contains a `Package`, optional `Import` declarations, and a list of `Rule` nodes.

**Diagram: Module AST Structure**

```mermaid
classDiagram
    class Module {
        +Package *Package
        +Imports []*Import
        +Rules []*Rule
        +Comments []*Comment
    }
    class Package {
        +Path Ref
    }
    class Import {
        +Path *Term
        +Alias Var
    }
    class Rule {
        +Head *Head
        +Body Body
        +Else *Rule
    }
    class Head {
        +Name Var
        +Args Args
        +Key *Term
        +Value *Term
    }
    class Body
    class Expr {
        +Terms any
        +Negated bool
        +Index int
    }

    Module --> Package
    Module --> "*" Import
    Module --> "*" Rule
    Rule --> Head
    Rule --> Body
    Rule --> "0..1" Rule : Else
    Body --> "*" Expr
```

Sources: [ast/policy.go:104-155](), [v1/ast/compile.go:36-163]()

### Document Root Variables

The policy language treats everything as a document. The root documents are global `*Term` variables:

| Variable | Value | Usage |
|---|---|---|
| `DefaultRootDocument` | `data` | Root of the storage layer |
| `InputRootDocument` | `input` | Root of query input |
| `SchemaRootDocument` | `schema` | Root for external schemas |
| `FutureRootDocument` | `future` | Gateway for `import future.keywords` |
| `RegoRootDocument` | `rego` | Gateway for `import rego.v1` |

Sources: [ast/policy.go:12-35](), [ast/policy.go:44-59]()

### Visitor Patterns

The `ast/visit.go` package provides several traversal utilities:

| Function / Type | Purpose |
|---|---|
| `GenericVisitor` | Walk any AST node with a closure; return `true` to stop descent |
| `NewGenericVisitor(f)` | Constructor for `GenericVisitor` |
| `WalkVars(x, f)` | Visit every `Var` under `x` |
| `WalkRefs(x, f)` | Visit every `Ref` under `x` |
| `WalkTerms(x, f)` | Visit every `*Term` under `x` |
| `WalkExprs(x, f)` | Visit every `*Expr` under `x` |
| `WalkRules(x, f)` | Visit every `*Rule` under `x` |
| `WalkBodies(x, f)` | Visit every `Body` under `x` |

Sources: [ast/visit.go:27-102](), [ast/visit.go:119-127]()

---

## Parser

The `Parser` (implemented in `v1/ast/parser.go`) converts Rego source text into a slice of `Statement` nodes. The primary entry point is `Parser.Parse()`, which returns `([]Statement, []*Comment, Errors)`.

`ParserOptions` controls parser behavior:

| Field | Type | Purpose |
|---|---|---|
| `RegoVersion` | `RegoVersion` | Syntax version to parse |
| `Capabilities` | `*Capabilities` | Controls available built-ins and future keywords |
| `ProcessAnnotation` | `bool` | Parse `# METADATA` comment blocks into `Annotations` |
| `SkipRules` | `bool` | Skip rule parsing (used when parsing query bodies) |

Convenience entry points in `ast/parser_ext.go` wrap `Parser` for common use cases:

| Function | Returns |
|---|---|
| `ParseModule(filename, input)` | `*Module, error` |
| `ParseModuleWithOpts(filename, input, opts)` | `*Module, error` |
| `ParseBody(input)` | `Body, error` |
| `ParseExpr(input)` | `*Expr, error` |
| `ParseTerm(input)` | `*Term, error` |
| `ParseRef(input)` | `Ref, error` |
| `ParseRule(input)` | `*Rule, error` |

Sources: [v1/ast/parser.go:143-208](), [ast/parser_ext.go:14-110](), [ast/parser_ext.go:182-210]()

For full parser documentation, see [Parser System](#2.3).

---

## Compiler

The `Compiler` processes a map of `*Module` values through a series of named stages. `NewCompiler()` returns a fresh compiler configured with default versioning.

`CompilerEvalMode` allows toggling stages:

| Constant | Effect |
|---|---|
| `EvalModeTopdown` | Default. Builds rule and comprehension indices for topdown evaluation |
| `EvalModeIR` | Skips index-building stages; used for intermediate representation compilation |

The compiler also builds several data structures:

| Type | Description |
|---|---|
| `ModuleTreeNode` | Tree keyed by package path over all loaded modules |
| `TreeNode` | Rule tree keyed by rule path |
| `Graph` | Directed dependency graph between rules |
| `TypeEnv` | Holds type information inferred by the compiler |

Sources: [ast/compile.go:15-34](), [ast/compile.go:63-66](), [ast/compile.go:84-120](), [v1/ast/compile.go:36-163]()

For full compiler documentation, see [Compilation Process](#2.4).

---

## Code Formatting

The formatter operates on either source bytes or an existing AST node.

**Entry points:**

| Function | Input | Description |
|---|---|---|
| `Source(filename, src)` | `[]byte` | Parse and format; returns canonical bytes |
| `Ast(x)` | AST node | Format any AST node to bytes |

`ParserOptions` can be passed to formatting routines to ensure the correct `RegoVersion` is used during the initial parse.

Sources: [ast/parser.go:40-45](), [ast/policy_test.go:9-61]()

For full formatter documentation, see [Code Formatting](#2.5).

---

## Type System and Static Analysis

The compiler performs static analysis to ensure policy safety and correctness.

| Type | Description |
|---|---|
| `UnificationErrDetail` | Describes type mismatch during unification (e.g., `x = [1,2]`) |
| `RefErrInvalidDetail` | Describes invalid references (e.g., missing object key) |
| `RefErrUnsupportedDetail`| Describes references on types that don't support it (e.g., scalars) |

The `TypeEnv` is populated during compilation to track inferred types of variables and expressions.

Sources: [ast/check.go:11-23](), [v1/ast/compile.go:119-121]()

For full type system documentation, see [Type System and Static Analysis](#2.6).

---

## Capabilities

The capabilities framework controls which built-in functions and language features are available. The `Capabilities` struct is used by both the parser and compiler to validate the policy against a target OPA version.

Sources: [v1/ast/parser.go:181-190](), [v1/ast/compile.go:126-128]()

For full capabilities documentation, see [Capabilities System](#2.7).

---

