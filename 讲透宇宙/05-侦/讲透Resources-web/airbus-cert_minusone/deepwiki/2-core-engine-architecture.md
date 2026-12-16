<!-- source: DeepWiki mcp.deepwiki.com · repo airbus-cert/minusone · page 2 Core Engine Architecture · fetched 2026-11-16 -->

# Core Engine Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [core/src/engine.rs](core/src/engine.rs)
- [core/src/init.rs](core/src/init.rs)
- [core/src/ps/utils/bytes.rs](core/src/ps/utils/bytes.rs)
- [core/src/rule.rs](core/src/rule.rs)
- [core/src/tree.rs](core/src/tree.rs)
- [crates/minusonejs/src/lib.rs](crates/minusonejs/src/lib.rs)
- [crates/minusonejs/tests/www/index.html](crates/minusonejs/tests/www/index.html)
- [crates/minusonejs/wit/ditto.wit](crates/minusonejs/wit/ditto.wit)
- [crates/pyminusone/src/lib.rs](crates/pyminusone/src/lib.rs)

</details>



## Purpose and Scope
This page provides a high-level overview of the language-agnostic core architecture of `minusone` (`-1`). The core engine coordinates abstract syntax tree (AST) representations, storage backends, rule composition, execution strategies, language backends, scopes, and tracing facilities. 

For detailed technical explanations, see the respective child pages:
- [Tree, Nodes and Storage](#2.1)
- [Rules, RuleSets and Strategies](#2.2)
- [Engines and Backends](#2.3)
- [Scope Management](#2.4)
- [Printing, Steps, Tracing and Debugging](#2.5)

---

```mermaid
graph TD
    sub5["User Code / Bindings"] -->|calls| sub1["DeobfuscateEngine"]
    sub1 -->|wraps| sub2["DeobfuscationBackend"]
    sub2 -->|parses and owns| sub3["Tree<HashMapStorage<Language>>"]
    sub3 -->|executes| sub4["RuleSet"]
    sub4 -->|mutates via| sub6["HashMapStorage"]

    classDef default fill:#fff,stroke:#333,stroke-width:2px;
```
*Figure 1: Core Engine and Backend Interaction Blueprint*

Sources: `core/src/engine.rs:9-122`, `core/src/tree.rs:12-88`, `core/src/rule.rs:29-72`

---

## 2.1. Tree, Nodes and Storage
The AST core builds upon `tree-sitter` bindings, wrapping them inside a language-agnostic `Tree` structure that supports custom node annotations and transactional updates via the `Storage` trait. 

- `Storage`: Defines persistence and transactional isolation for node components [core/src/tree.rs:12-46]().
- `EmptyStorage`: A stateless storage backend used for basic cleanup passes where no node metadata or type inference is required [core/src/tree.rs:48-79]().
- `HashMapStorage<T>`: A dynamic map-backed storage engine associating `tree-sitter` node IDs with inferred values and components (`T`), supporting pending additions, removals, and nested transaction boundaries [core/src/tree.rs:83-222]().

For deep dives into tree traversal, views (`Node` and `NodeMut`), and reduce/set semantics, see [Tree, Nodes and Storage](#2.1).

Sources: `core/src/tree.rs:12-222`

---

## 2.2. Rules, RuleSets and Strategies
Deobfuscation transformations are expressed as modular rules implementing the `RuleMut` or `Rule` traits, which provide `enter` and `leave` visitation hooks over AST nodes under a given `ControlFlow` context [core/src/rule.rs:5-27].

- `RuleSet`: Aggregates a vector of named rules (`&'a str, Box<dyn RuleMut>`) and handles rule filtering (custom rule sets or skipping rules) [core/src/rule.rs:29-72]().
- Registration (`init.rs`): Utilizes initialization traits and macro expansions (`impl_init!`) to bootstrap composite rule contexts [core/src/init.rs:1-74]().

For details on rule composition macros, visitor patterns, and strategy control flow, see [Rules, RuleSets and Strategies](#2.2).

Sources: `core/src/rule.rs:5-101`, `core/src/init.rs:1-74`

---

## 2.3. Engines and Backends
The execution engine is split into two primary orchestrators: `DeobfuscateEngine` (for type-inferring deobfuscation) and `CleanEngine` (for structural formatting) [core/src/engine.rs:37-145]().

```mermaid
graph TD
    sub1["DeobfuscateEngine"] -->|implements| sub2["DeobfuscationBackend"]
    sub2 -->|provides| sub3["remove_extra"]
    sub2 -->|provides| sub4["build_deob_tree"]
    sub2 -->|provides| sub5["deobfuscate_tree"]
    sub2 -->|provides| sub6["lint_tree"]

    classDef default fill:#fff,stroke:#333,stroke-width:2px;
```
*Figure 2: Engine to Backend Trait Architecture*

Sources: `core/src/engine.rs:9-35`, `core/src/engine.rs:37-122`

- `DeobfuscationBackend`: Trait implemented by language sub-systems (such as JavaScript and PowerShell) to supply parsing, dead-code removal, and tree transformation pipelines [core/src/engine.rs:9-35]().
- `CleanBackend`: Lighter trait for syntax-only cleaning without type inference [core/src/engine.rs:124-127]().

For specifics on how languages plug into these backends, see [Engines and Backends](#2.3).

Sources: `core/src/engine.rs:1-145`

---

## 2.4. Scope Management
Variable lifecycles, lexical scoping, and shadowing are managed independently of the raw syntax tree by the scope subsystem. It handles transactions, distinction between local and non-local variables, and cleanup actions via forget semantics.

For complete documentation on scope frames, transaction rollbacks, and symbol tables, see [Scope Management](#2.4).

Sources: `core/src/tree.rs:213-222`

---

## 2.5. Printing, Steps, Tracing and Debugging
To inspect deobfuscation progression, the core provides tracing infrastructure that records transformation steps (`Step`/`Stepper`), printer formatting configurations (`PrinterMode`), and debugging views.

For details on linters, HTML/JSON trace views, and stepper iteration, see [Printing, Steps, Tracing and Debugging](#2.5).

Sources: `core/src/rule.rs:103-203`, `core/src/engine.rs:54-93`

---

