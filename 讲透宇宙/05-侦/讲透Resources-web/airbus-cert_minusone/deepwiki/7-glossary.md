<!-- source: DeepWiki mcp.deepwiki.com · repo airbus-cert/minusone · page 7 Glossary · fetched 2026-11-16 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [core/src/init.rs](core/src/init.rs)
- [core/src/js/functions/fncall.rs](core/src/js/functions/fncall.rs)
- [core/src/js/loop.rs](core/src/js/loop.rs)
- [core/src/js/mod.rs](core/src/js/mod.rs)
- [core/src/js/strategy.rs](core/src/js/strategy.rs)
- [core/src/js/subprogram.rs](core/src/js/subprogram.rs)
- [core/src/js/tests/fncall_tests.rs](core/src/js/tests/fncall_tests.rs)
- [core/src/js/var.rs](core/src/js/var.rs)
- [core/src/ps/mod.rs](core/src/ps/mod.rs)
- [core/src/ps/utils/bytes.rs](core/src/ps/utils/bytes.rs)
- [core/src/rule.rs](core/src/rule.rs)
- [core/src/scope.rs](core/src/scope.rs)

</details>



## Purpose and Scope

This page provides exact definitions and technical explanations for codebase-specific terms, architectural abstractions, data structures, and evaluation primitives used across the `minusone` deobfuscation engine. Each term references its primary implementation file and supporting modules.

---

## 1. Core Engine and Trait Terms

### `RuleMut` and `Rule`
Traits defining tree transformation passes. `RuleMut` (`[core/src/rule.rs:5-17]()`) provides `enter` and `leave` mutation hooks that allow rule implementations to inspect, rewrite, or reduce nodes (`NodeMut`) during bottom-up or top-down tree traversals. In contrast, `Rule` (`[core/src/rule.rs:23-27]`) is a read-only trait used for analysis, linting, or statistics reporting without modifying tree structures.

```mermaid
graph TD
    A["TreeTraversal"] -->| "enter" | B["RuleMut::enter"]
    B --> C["TreeNodes"]
    C -->| "leave" | D["RuleMut::leave"]
    D --> E["NodeMutationOrReduce"]

    style A fill:none,stroke:#000,stroke-width:1px
    style B fill:none,stroke:#000,stroke-width:1px
    style C fill:none,stroke:#000,stroke-width:1px
    style D fill:none,stroke:#000,stroke-width:1px
    style E fill:none,stroke:#000,stroke-width:1px
```
*Figure 1: RuleMut lifecycle hooks during tree traversal.*

Sources: `[core/src/rule.rs:5-27]()`

### `Tree` and `Storage`
The foundational data structure wrapping tree-sitter parse trees alongside semantic node data. `Storage` generic traits control how node values and states are stored in memory. `HashMapStorage` (`[core/src/js/subprogram.rs:4]()`, `[core/src/ps/mod.rs:23]()`) maps node IDs to inferred type data, while `EmptyStorage` represents stateless passes.

Sources: `[core/src/tree.rs:1-100]`, `[core/src/js/subprogram.rs:4-98]()`

### `reduce`
A mutation method invoked on `NodeMut` instances that replaces a syntax node's underlying concrete syntax tree subtree with an inferred concrete value (such as a evaluated literal `JavaScript::Raw` or `Powershell::Raw`), effectively collapsing complex obfuscated expressions into simple values.

Sources: `[core/src/js/functions/fncall.rs:67-77]()`, `[core/src/rule.rs:1-17]()`

---

## 2. Type Inference and State Management

### Inferred Type
The semantic evaluation result attached to AST nodes during deobfuscation passes. For JavaScript, this is represented by the `JavaScript` enum (`[core/src/js/mod.rs:82-111]()`), which models `Raw(Value)`, `Array`, `Object`, `Function`, `Bytes`, and `Buffer`. For PowerShell, it is represented by the `Powershell` enum (`[core/src/ps/mod.rs:117-131]()`), modeling `Raw(Value)`, `Array`, `HashMap`, `Crypto`, `Stream`, and `DeadCode`.

```mermaid
graph TD
    subgraph "NaturalLanguage"
      A["JavaScript Inferred Value"]
      B["PowerShell Inferred State"]
    end
    subgraph "CodeEntitySpace"
      C["JavaScript enum core/src/js/mod.rs:82"]
      D["Powershell enum core/src/ps/mod.rs:117"]
    end
    A --> C
    B --> D

    style A fill:none,stroke:#000,stroke-width:1px
    style B fill:none,stroke:#000,stroke-width:1px
    style C fill:none,stroke:#000,stroke-width:1px
    style D fill:none,stroke:#000,stroke-width:1px
```
*Figure 2: Mapping inferred type concepts to Rust enums.*

Sources: `[core/src/js/mod.rs:68-111]`, `[core/src/ps/mod.rs:60-131]()`

### `ScopeManager` and `Scope`
The state machine responsible for tracking variable declarations, block scopes, function scopes, and assignments across variable propagation rules (`Var`). `ScopeManager` (`[core/src/scope.rs:123-201]()`) maintains a stack of `Scope` (`[core/src/scope.rs:20-45]()`) instances, supporting transaction checkpoints (`pending` maps) for handling conditional or unpredictable control flow branches.

Sources: `[core/src/scope.rs:1-201]()`, `[core/src/js/var.rs:48-69]()`

### `FunctionShape`
A lightweight metadata structure (`[core/src/js/functions/fncall.rs:51-55]()`) storing parameter lists (`params: Vec<String>`) and body source strings (`body_inner: String`) of declared functions. It enables `FnCall` resolution engines to parse and execute function bodies with concrete arguments inside isolated sub-programs.

Sources: `[core/src/js/functions/fncall.rs:44-55]()`

---

## 3. Sub-Program Execution and Context

### `SEED`, `with_seed`, and `inject_seed`
Thread-local context channels (`[core/src/js/subprogram.rs:101-134]()`) used to pass external variable bindings into newly parsed sub-programs. When evaluating sub-expressions or simulating function calls, `with_seed` binds variable maps, and `inject_seed` populates the `Var` rule's scope upon entering the `program` node.

Sources: `[core/src/js/subprogram.rs:101-134]()`, `[core/src/js/var.rs:182-186]()`

### Bail Node and Strategy
Control flow decisions governed by `Strategy` implementations (`[core/src/js/strategy.rs:13-93]()`). A strategy inspects AST nodes and returns `ControlFlow::Break` (bailing out / skipping traversal) or `ControlFlow::Continue(BranchFlow)` depending on whether conditional branch outcomes are predictable (e.g., `if (true)`) or unpredictable (e.g., `if (unknownVar)`).

Sources: `[core/src/js/strategy.rs:1-93]`, `[core/src/tree.rs:1-50]()`

### Loop Invariant and Simulation
Iterative execution mechanisms (`ArrayMapFilter`, `ForLoop`) that evaluate deterministic loops and array transformations (`.map()`, `.filter()`). They simulate loop unrolling or callback evaluation up to strict depth caps (`MAX_FOR_DEPTH = 3`, `MAX_MAP_FILTER_DEPTH = 4`, `[core/src/js/subprogram.rs:56-64]()`).

Sources: `[core/src/js/loop.rs:49-74]`, `[core/src/js/subprogram.rs:54-65]()`

---

## 4. Deobfuscation Techniques & Domain Features

### `JSFuck`
An esoteric deobfuscation subsystem (`[core/src/js/jsfuck.rs]`) dedicated to decoding obfuscated scripts written entirely using six characters (`[`, `]`, `(`, `)`, `+`, `!`). Specialized reduction rules parse and simplify JSFuck array coercion and constructor patterns into clean literals.

Sources: `[core/src/js/mod.rs:13]`, `[core/src/js/jsfuck.rs:1-50]`

### Stepper and Traced Execution
Interactive debugging and recording facilities (`[core/src/rule.rs:114-190]()`) that step through individual rule applications (`leave_traced_step`), recording `Step` objects containing before-and-after AST textual renderings and rule names for HTML trace viewers.

Sources: `[core/src/rule.rs:114-203]`, `[core/src/js/step.rs:1-50]()`

### Backend and Linter
The orchestration layer connecting language engines to output formatting. `DeobfuscationBackend` and `CleanBackend` coordinate multi-pass pipelines (e.g., `remove_extra`, `clean`, `lint`), while `Linter` passes (`[core/src/js/linter.rs]`) reconstruct clean source code from the reduced AST.

Sources: `[core/src/engine.rs:1-80]`, `[core/src/js/linter.rs:1-60]()`

### Dead Code Pass
A optimization pass that marks unreachable branches, empty wrappers, or unused expressions as `Powershell::DeadCode` (`[core/src/ps/mod.rs:122]()`) or removes them entirely during AST post-processing.

Sources: `[core/src/ps/mod.rs:117-123]`, `[core/src/ps/backend.rs:1-50]()`