# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Cargo.toml](Cargo.toml)
- [README.md](README.md)
- [core/src/lib.rs](core/src/lib.rs)
- [crates/pyminusone/test.py](crates/pyminusone/test.py)
- [justfile](justfile)

</details>



MinusOne (`-1`) is a tree-sitter based script deobfuscation engine written in Rust [README.md:1-47]. It parses scripts using language grammars, constructs an internal tree representation, and iteratively applies collections of deobfuscation rules to infer node values, simplify expressions, and strip obfuscation layers [README.md:45-48]. MinusOne natively targets both PowerShell and JavaScript.

## Repository Layout and Architecture

The workspace is organized into a core library (`core/`) and several consumer crates (`crates/`) managed via a Cargo workspace [Cargo.toml:1-6, README.md:36-44].

```mermaid
graph TD
    subgraph NaturalLanguageSpace["Natural Language Space"]
        Root["MinusOne Engine"] --> CoreLib["Core Deobfuscation Engine"]
        CoreLib --> PSModule["PowerShell Subsystem"]
        CoreLib --> JSModule["JavaScript Subsystem"]
        Root --> Bindings["Language Bindings & CLI"]
    end

    subgraph CodeEntitySpace["Code Entity Space"]
        RootCoord["Workspace Cargo.toml"] --> CoreDir["core/ (core/src/lib.rs)"]
        CoreDir --> PSDir["core/src/ps/ (core/src/ps/mod.rs)"]
        CoreDir --> JSDir["core/src/js/ (core/src/js/mod.rs)"]
        RootCoord --> CratesDir["crates/"]
        CratesDir --> CLI["minusone-cli (crates/minusone-cli)"]
        CratesDir --> Py["pyminusone (crates/pyminusone)"]
        CratesDir --> JS["minusonejs (crates/minusonejs)"]
    end

    Root -.-> RootCoord
    CoreLib -.-> CoreDir
    PSModule -.-> PSDir
    JSModule -.-> JSDir
    Bindings -.-> CratesDir
```
Sources: [Cargo.toml:1-6](), [README.md:36-44](), [core/src/lib.rs:1-26]()

## Key Concepts

MinusOne relies on a few fundamental abstractions to analyze and manipulate syntax trees:

- **Tree and Storage**: Scripts are parsed into syntax trees where nodes can hold inferred types, values, or metadata using storage strategies [`core/src/lib.rs:26`]().
- **Rules and RuleSets**: A rule inspects or mutates nodes during tree traversal. Rules implement the `RuleMut` trait, exposing `enter()` and `leave()` hooks [README.md:66-87].
- **Engines and Backends**: Engines coordinate the application of rule pipelines across language backends (e.g., PowerShell and JavaScript) [`core/src/lib.rs:18`]().
- **Scopes and Variables**: Local and non-local variable tracking handles propagation through control flow structures [`core/src/lib.rs:23`]().

```mermaid
graph TD
    subgraph NaturalLanguageSpace["Natural Language Space"]
        Script["Input Script"] --> Parser["Tree-Sitter Parser"]
        Parser --> SyntaxTree["Syntax Tree"]
        SyntaxTree --> RuleEngine["Rule Execution Engine"]
        RuleEngine --> MutatedTree["Deobfuscated Tree"]
        MutatedTree --> Printer["Linter & Printer"]
        Printer --> Output["Clean Script Output"]
    end

    subgraph CodeEntitySpace["Code Entity Space"]
        SyntaxTree -.-> TreeMod["core/src/tree.rs"]
        RuleEngine -.-> EngineMod["core/src/engine.rs"]
        RuleEngine -.-> RuleTrait["core/src/rule.rs (RuleMut)"]
        Printer -.-> PrinterMod["core/src/printer.rs"]
    end
```
Sources: [README.md:64-88](), [core/src/lib.rs:18-26]()

## Child Pages

For detailed technical descriptions of each subsystem, refer to the following child pages:

- [Getting Started & Development Environment](#1.1) — Building, justfile recipes, devenv/nix setup, cargo workspace layout, and CI workflows.
- [Deobfuscation Concepts & Sample Corpus](#1.2) — Explains inferred-type deobfuscation, rule passes, JSFuck, the `samples/` corpus, and YARA rules.

Sources: [Cargo.toml:1-18](), [README.md:1-50](), [justfile:1-6]()

---

# Page: Getting Started & Development Environment

# Getting Started & Development Environment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.envrc](.envrc)
- [.github/workflows/cargo_test.yml](.github/workflows/cargo_test.yml)
- [.github/workflows/js_build.yml](.github/workflows/js_build.yml)
- [.github/workflows/js_publish.yml](.github/workflows/js_publish.yml)
- [.github/workflows/py_build.yml](.github/workflows/py_build.yml)
- [.github/workflows/py_publish.yml](.github/workflows/py_publish.yml)
- [.github/workflows/rs_publish.yml](.github/workflows/rs_publish.yml)
- [Cargo.toml](Cargo.toml)
- [crates/pyminusone/README.md](crates/pyminusone/README.md)
- [crates/pyminusone/justfile](crates/pyminusone/justfile)
- [devenv.lock](devenv.lock)
- [devenv.nix](devenv.nix)
- [devenv.yaml](devenv.yaml)

</details>



## Purpose and Scope
This page documents the repository structure, dependency management, build configuration, development environment setup via Nix and `devenv`, and continuous integration pipelines for the `minusone` codebase. It serves as the primary technical reference for setting up a fully functional development and testing workspace.

Sources: `Cargo.toml`, `devenv.nix`, `crates/pyminusone/justfile`

---

## Cargo Workspace Layout
The `minusone` project is structured as a Cargo workspace managed at the repository root [Cargo.toml:1-6](). Workspace members include the core tree-sitter deobfuscation engine located in `core/` and various consumer bindings and front-end crates located under `crates/*` [Cargo.toml:2-4]().

### Workspace Configuration Summary
* **Resolver**: Cargo workspace resolver version `3` is explicitly configured [Cargo.toml:6]().
* **Shared Dependencies**: Common library versions such as `log` (`0.4.29`) and `base64` (`0.22.1`) are centralized under `[workspace.dependencies]` [Cargo.toml:8-10]().
* **Package Metadata**: Shared metadata defines package version `0.5.0`, authors (`Airbus CERT <cert@airbus.com>`), repository URL, license (`MIT`), and README [Cargo.toml:12-18]().
* **Profiles**: A custom release profile `[profile.minusonejs-release]` inherits from `release` with link-time optimization (`lto`) disabled and panic set to `abort` for WASM/JS targets [Cargo.toml:20-23]().

```mermaid
graph TD
    Root["Cargo.toml"] -->|Defines Workspace Members| Core["core/"]
    Root -->|Defines Workspace Members| Crates["crates/*"]
    Root -->|Centralizes Dependencies| Deps["[workspace.dependencies] log, base64"]
    Root -->|Defines Profile| Profile["[profile.minusonejs-release]"]
    Crates --> Py["crates/pyminusone"]
```
Sources: `Cargo.toml`

---

## Development Environment with Nix and Devenv
The repository provides a reproducible development environment via Nix and `devenv`, eliminating manual toolchain installation friction [devenv.nix:1-52](). 

### Toolchain and Package Specifications
* **System Packages**: Installs `maturin`, `wget`, `nil`, `nixd`, `alejandra`, `just`, `cargo-component`, and `gnumake` via `devenv.nix` [devenv.nix:3-13]().
* **Python Language Integration**: Configures Python targeting `crates/pyminusone` with virtual environment support and `uv` package synchronization enabled [devenv.nix:15-24]().
* **JavaScript Language Integration**: Enables Node.js and `npm` runtimes [devenv.nix:25-28]().
* **Rust Toolchain**: Pins the `nightly` channel and enables essential components including `cargo`, `rust-src`, `rustc`, `rustfmt`, `rust-analyzer`, `clippy`, and `miri` [devenv.nix:29-39]().
* **Cross-Compilation Targets**: Registers compilation targets for `wasm32-wasip1`, `wasm32-wasip2`, and `x86_64-unknown-linux-gnu` [devenv.nix:40-44]().
* **Direnv Integration**: Automatic shell loading is supported via `.envrc` which evaluates the `devenv` configuration [.envrc:1-10]().

```mermaid
graph TD
    Env["devenv.nix"] -->|Packages| Pkgs["maturin, just, cargo-component"]
    Env -->|Language: Python| Py["crates/pyminusone with uv"]
    Env -->|Language: JavaScript| JS["npm integration"]
    Env -->|Language: Rust Nightly| Rust["cargo, clippy, miri, wasm targets"]
    Direnv[".envrc"] -->|Triggers| Shell["devenv shell"]
```
Sources: `devenv.nix`, `.envrc`

---

## Build Recipes and Package Management
Building and testing individual crates is orchestrated using `just` task runner recipes and language-specific tools like `maturin` and `uv` [crates/pyminusone/justfile:1-10]().

### Python Binding Recipes (`pyminusone`)
The `crates/pyminusone` subsystem uses `maturin` for packaging and `uv` for test execution [crates/pyminusone/justfile:3-10]().

| Recipe Name | Command | Description | Sources |
| :--- | :--- | :--- | :--- |
| `build` | `maturin build` | Compiles the Python extension module using `maturin`. | [crates/pyminusone/justfile:3-4]() |
| `test` | `uv run test.py` | Executes the test suite inside the `uv` virtual environment. | [crates/pyminusone/justfile:6-7]() |
| `publish` | `uv publish` | Builds the package and publishes wheels from `target/wheels/*`. | [crates/pyminusone/justfile:9-10]() |

Sources: `crates/pyminusone/justfile`, `crates/pyminusone/README.md`

---

## Continuous Integration Workflows
GitHub Actions workflows automate testing, validation, and publishing across Rust, Python, and JavaScript targets inside the `devenv` container environment.

### Workflow Inventory
* **Cargo Unit Tests**: Triggers on push and workflow dispatch, running `devenv test` [.github/workflows/cargo_test.yml:1-21]().
* **Build Validation**: Dedicated workflows for `minusonejs` and `pyminusone` build verification execute `just js build` and `just py build` [.github/workflows/js_build.yml:1-22](), [.github/workflows/py_build.yml:1-22]().
* **Publishing Pipelines**: Manual workflow dispatches handle publishing to crates.io (`cargo publish`), npm (`just js publish`), and PyPI (`just py publish`) via OIDC trusted publishing [,.github/workflows/rs_publish.yml:1-29](), [.github/workflows/js_publish.yml:1-23](), [.github/workflows/py_publish.yml:1-22]().

```mermaid
graph TD
    CI1[".github/workflows/cargo_test.yml"] -->|Runs| T1["devenv test"]
    CI2[".github/workflows/py_build.yml"] -->|Runs| T2["just py build"]
    CI3[".github/workflows/js_build.yml"] -->|Runs| T3["just js build"]
    Pub1[".github/workflows/py_publish.yml"] -->|Executes| P1["just py publish"]
    Pub2[".github/workflows/js_publish.yml"] -->|Executes| P2["just js publish"]
    Pub3[".github/workflows/rs_publish.yml"] -->|Executes| P3["cargo publish"]
```
Sources: `.github/workflows/cargo_test.yml`, `.github/workflows/py_build.yml`, `.github/workflows/js_build.yml`, `.github/workflows/py_publish.yml`, `.github/workflows/js_publish.yml`, `.github/workflows/rs_publish.yml`

---

# Page: Deobfuscation Concepts & Sample Corpus

# Deobfuscation Concepts & Sample Corpus

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [core/src/js/encode_decode.rs](core/src/js/encode_decode.rs)
- [core/src/js/jsfuck.rs](core/src/js/jsfuck.rs)
- [core/src/js/printer.rs](core/src/js/printer.rs)
- [core/src/js/regex.rs](core/src/js/regex.rs)
- [core/src/js/tests/mod.rs](core/src/js/tests/mod.rs)
- [core/src/js/tests/printer_tests.rs](core/src/js/tests/printer_tests.rs)
- [core/src/printer.rs](core/src/printer.rs)
- [javascript.yara](javascript.yara)
- [samples/jsfuck_easy.obf.js](samples/jsfuck_easy.obf.js)
- [samples/jsfuck_easy.src.js](samples/jsfuck_easy.src.js)
- [samples/jsfuck_level9.obf.js](samples/jsfuck_level9.obf.js)
- [samples/jsfuck_level9.src.js](samples/jsfuck_level9.src.js)
- [samples/jsfuck_octal.obf.js](samples/jsfuck_octal.obf.js)
- [samples/jsfuck_octal.src.js](samples/jsfuck_octal.src.js)

</details>



## Purpose and Scope

This section details the core architectural concepts behind minusone's deobfuscation methodology: inferred-type deobfuscation, AST rule passes via the `RuleMut` trait, specialized handlers for obfuscation frameworks such as JSFuck, and the validation ecosystem comprising the `samples/` corpus and `javascript.yara` signatures.

---

## 1. Inferred-Type Deobfuscation Engine

Minusone operates on the principle of symbolic evaluation over an abstract syntax tree (AST) backed by tree-sitter. Rather than executing untrusted code in an emulated runtime environment, the engine infers and propagates primitive types, values, and structures (`JavaScript` enum variants such as `Raw`, `Regex`, `Array`, and `Null`) directly across nodes. 

When nodes are evaluated, reduction passes replace complex expressions (such as string concatenations, math builtins, or dynamic constructor calls) with their evaluated equivalents. This enables static resolution of heavily obfuscated variable lookups and string reconstruction without sandbox overhead.

Sources: [core/src/js/regex.rs:1-120](), [core/src/js/encode_decode.rs:1-89]()

```mermaid
graph TD
    A["SourceCode"] --> B["build_javascript_tree"]
    B --> C["ASTStorage"]
    C --> D["RuleMutApply"]
    D --> E["InferredTypeReduction"]
    E --> F["LinterOutput"]

    sub-graph NaturalLanguageSpace
        N1["JSFuck / Obfuscated Expression"]
        N2["Evaluated Primitive / Clean Code"]
    end

    N1 -.-> A
    F -.-> N2

    Sources: [core/src/js/regex.rs:1-120](), [core/src/js/encode_decode.rs:1-89]()
```

---

## 2. Rule Passes and the `RuleMut` Trait

Deobfuscation passes are implemented as structs implementing the `RuleMut` trait (`core/src/rule.rs`), which provides tree-traversal hooks. Each rule defines `enter` and `leave` methods that inspect or mutate `NodeMut` instances during tree traversal.

- `enter`: Called before visiting child nodes, useful for scope tracking and variable declaration ingestion.
- `leave`: Called after visiting child nodes, primary site for collapsing expressions (e.g., reducing `call_expression` or `regex` literal nodes).

Rules can be composed into tuples (e.g., `(ParseString::default(), ParseRegex::default(), RegexExec::default())`) to form sequential transformation pipelines.

Sources: [core/src/js/regex.rs:122-169](), [core/src/js/encode_decode.rs:32-89]()

```mermaid
graph TD
    NodeVisit["AST Node Traversal"] --> EnterHook["RuleMut::enter"]
    EnterHook --> VisitChildren["Visit Child Nodes"]
    VisitChildren --> LeaveHook["RuleMut::leave"]
    LeaveHook --> MatchKind{"Node Kind Matches?"}
    MatchKind -- Yes --> ReduceNode["node.reduce(Value)"]
    MatchKind -- No --> PassThrough["Preserve Node"]

    sub-graph CodeEntitySpace
        CE1["RuleMut::Language"]
        CE2["NodeMut<'a, Self::Language>"]
        CE3["ControlFlow"]
    end

    Sources: [core/src/js/regex.rs:122-169](), [core/src/js/encode_decode.rs:32-89]()
```

---

## 3. Handling JSFuck and Universal Builders

Extremely esoteric obfuscation frameworks like JSFuck rely entirely on type coercions of empty arrays, booleans, and numbers (`[]`, `![]`, `+[]`) to synthesize arbitrary strings and function constructors. Minusone handles these via specialized reduction passes, most notably `JsFuckLevelNine` (`core/src/js/jsfuck.rs`).

When JSFuck exhausts primitive coercions, it falls back to universal builders—typically invoking the `Function` constructor with a body that returns a string literal [core/src/js/jsfuck.rs:11-30]():
```text
[]["flat"]["constructor"]("return 'A'")()   // => "A"
Function("return '😀'")()              // => "😀"
```

The `JsFuckLevelNine` rule detects this precise AST shape, extracts the return string, decodes complex escape sequences (`\uXXXX`, `\u{…}`, `\xXX`, surrogate pairs, octal escapes) via `decode_js_string_literal` [core/src/js/jsfuck.rs:83-186](), and reduces the entire expression to the resolved string literal without executing the code.

Sources: [core/src/js/jsfuck.rs:1-203]()

---

## 4. Sample Corpus (`samples/`) & YARA Signatures (`javascript.yara`)

### Sample Corpus
The root `samples/` directory acts as an end-to-end regression and test corpus containing obfuscated source files and expected outputs. Examples include:
- `samples/jsfuck_easy.src.js` / `samples/jsfuck_easy.obf.js` [samples/jsfuck_easy.src.js:1-1]()
- `samples/jsfuck_level9.src.js` / `samples/jsfuck_level9.obf.js` [samples/jsfuck_level9.src.js:1]()

These files validate that complex JSFuck chains and encoding wrappers collapse correctly under the rule pipeline.

### YARA Signatures (`javascript.yara`)
Minusone incorporates YARA rules (`javascript.yara`) to classify input scripts and detect specific obfuscation techniques prior to or during parsing. Key detection rules include:
- `js_eval`: Detects plain and encoded `eval()` or `setTimeout()` string invocations [javascript.yara:1-10]().
- `js_function_constructor`: Flags `new Function(...)` instantiations [javascript.yara:12-18]().
- `js_constructor_chain`: Identifies dynamic `.constructor(...)` reflection lookups [javascript.yara:20-28]().
- `js_jsfuck`: Recognizes dense symbol clusters (`[]+!`) characteristic of JSFuck scripts [javascript.yara:228-234]().

Sources: [.gitignore:33-34](), [javascript.yara:1-238]()

---

# Page: Core Engine Architecture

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

# Page: Tree, Nodes and Storage

# Tree, Nodes and Storage

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [core/src/lib.rs](core/src/lib.rs)
- [core/src/tree.rs](core/src/tree.rs)
- [crates/minusonejs/src/lib.rs](crates/minusonejs/src/lib.rs)
- [crates/minusonejs/tests/www/index.html](crates/minusonejs/tests/www/index.html)
- [crates/minusonejs/wit/ditto.wit](crates/minusonejs/wit/ditto.wit)
- [crates/pyminusone/src/lib.rs](crates/pyminusone/src/lib.rs)

</details>



## Purpose and Scope

This section covers the foundational AST data structures, node wrappers, and auxiliary storage mechanisms used across the language-agnostic core of `minusone`. Specifically, it examines the `Storage` trait, its concrete implementations (`HashMapStorage` and `EmptyStorage`), node-value association, transaction semantics, and tree traversal utilities provided by tree-sitter bindings.

Sources: [core/src/tree.rs:1-226]()

---

## Storage Architecture and Implementations

The core deobfuscation engine relies on a decoupled storage pattern to attach semantic data (such as inferred types, values, or symbols) to individual nodes of a underlying `tree_sitter::Tree`. This is mediated by the `Storage` trait.

### The `Storage` Trait

The `Storage` trait defines the interface for retrieving, updating, and managing transactional changes for node metadata indexed by node identifiers (`usize`) [core/src/tree.rs:12-46](). Key methods include:
- `get(&self, node: usize) -> Option<&Self::Component>`: Retrieves associated data non-mutably [core/src/tree.rs:19-20]().
- `set(&mut self, node: usize, data: Self::Component)`: Associates data with a specific node [core/src/tree.rs:24]().
- `start_transaction(&mut self)` and `apply_transaction(&mut self)`: Manage atomic updates to node storage [core/src/tree.rs:38-42]().

```mermaid
graph TD
    A["Storage Trait"] --> B["HashMapStorage&lt;T&gt;"]
    A --> C["EmptyStorage"]
    B --> D["map: HashMap&lt;usize, T&gt;"]
    B --> E["pending: HashMap&lt;usize, PendingAction&lt;T&gt;&gt;"]
    C --> F["Returns None / No-op"]
```
Sources: [core/src/tree.rs:12-79]()

### `EmptyStorage` vs `HashMapStorage<T>`

- **`EmptyStorage`**: A zero-overhead implementation used when node metadata tracking is disabled or unnecessary. All `get` operations return `None` and mutations are no-ops [core/src/tree.rs:48-79]().
- **`HashMapStorage<T>`**: A dynamic storage backend that maps tree-sitter node IDs to component type `T` [core/src/tree.rs:83-88](). It incorporates a `pending` map to stage changes during transactions [core/src/tree.rs:85]().

```mermaid
graph TD
    sub5["Natural Language Space to Code Entity Space"]
    NL1["Node Data Association"] --> CE1["Storage::set(node_id, data) [core/src/tree.rs:24]()"]
    NL2["Transactional Rollback/Commit"] --> CE2["HashMapStorage::start_transaction [core/src/tree.rs:213]()"]
    NL3["Delayed Application"] --> CE3["PendingAction::Add / PendingAction::Remove [core/src/tree.rs:90-93]()"]
```
Sources: [core/src/tree.rs:48-93](), [core/src/tree.rs:213-222]()

---

## Transactional Semantics and Pending Actions

To support speculative rule evaluations and conditional AST rewrites, `HashMapStorage` implements a transactional layer. When a transaction is active (`is_ongoing_transaction == true`), modifications do not immediately overwrite the active map; instead, they are captured as `PendingAction` variants [core/src/tree.rs:160-164]().

```mermaid
graph TD
    T1["Storage::set or Storage::remove"] --> T2{"is_ongoing_transaction?"}
    T2 -- "Yes" --> T3["Record PendingAction in pending map [core/src/tree.rs:163,203]()"]
    T2 -- "No" --> T4["Update primary map directly [core/src/tree.rs:165,205]()"]
    T3 --> T5["apply_transaction() or abort_transaction()"]
```
Sources: [core/src/tree.rs:160-222]()

---

## Traversal and Node Views

AST traversal in `minusone` utilizes `tree_sitter_traversal2` to navigate nodes in pre-order, post-order, or custom traversal sequences [core/src/tree.rs:8](). Rules inspect nodes using tree-sitter's `TreeNode` combined with the engine's storage layers to query parent-child relationships and evaluate expressions.

Sources: [core/src/tree.rs:7-9]()

---

# Page: Rules, RuleSets and Strategies

# Rules, RuleSets and Strategies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [core/src/init.rs](core/src/init.rs)
- [core/src/ps/strategy.rs](core/src/ps/strategy.rs)
- [core/src/ps/utils/bytes.rs](core/src/ps/utils/bytes.rs)
- [core/src/rule.rs](core/src/rule.rs)

</details>



## Purpose and Scope
This page details the core abstraction layer for node mutation and tree navigation in `minusone`. It covers the `RuleMut` trait and its associated AST traversal hooks (`enter` and `leave`), the composition and filtering mechanisms provided by `RuleSet`, step-by-step tracing logic, traversal `Strategy` implementations (such as `PowershellStrategy`), and component initialization via the `Init` trait macro.

Sources: `core/src/rule.rs`, `core/src/init.rs`, `core/src/ps/strategy.rs`

---

## The `RuleMut` Trait and AST Hooks
Modifications to the Abstract Syntax Tree (AST) are driven by implementations of the `RuleMut` trait. Unlike read-only analysis visitors (`Rule`), `RuleMut` provides mutable access to nodes during top-down (`enter`) and bottom-up (`leave`) traversal phases.

```rust
pub trait RuleMut<'a> {
    type Language;
    fn enter(
        &mut self,
        node: &mut NodeMut<'a, Self::Language>,
        flow: ControlFlow,
    ) -> MinusOneResult<()>;
    fn leave(
        &mut self,
        node: &mut NodeMut<'a, Self::Language>,
        flow: ControlFlow,
    ) -> MinusOneResult<()>;
}
```

Read-only analysis rules are defined separately via the `Rule` trait:

```rust
pub trait Rule<'a> {
    type Language;
    fn enter(&mut self, node: &Node<'a, Self::Language>) -> MinusOneResult<bool>;
    fn leave(&mut self, node: &Node<'a, Self::Language>) -> MinusOneResult<()>;
}
```

Sources: `core/src/rule.rs:1-27`

### Rule Hook Execution Flow
The following diagram maps the conceptual phase of rule execution to the concrete functions defined in `core/src/rule.rs`.

```mermaid
graph TD
    subcode ["Code Entity Space"]
    direction TB
    A["Node Traversal Start"] --> B["RuleMut::enter(node, flow)"]
    B --> C["Recursive Child Visits"]
    C --> D["RuleMut::leave(node, flow)"]
    D --> E["AST Mutation Finalized"]
    
    classDef default font-family:monospace;
```

Sources: `core/src/rule.rs:5-17`

---

## Rule Composition and `RuleSet` Filtering
A collection of rules is encapsulated within the `RuleSet` struct, which preserves rule names and manages rule selection through `RuleSetBuilderType`.

```rust
pub struct RuleSet<'a, T> {
    rules: Vec<(&'a str, Box<dyn RuleMut<'a, Language = T>>)>,
}

pub enum RuleSetBuilderType<'a> {
    WithRules(Vec<&'a str>),
    WithoutRules(Vec<&'a str>),
}
```

The constructor `RuleSet::new` normalizes rule names to lowercase, logs warnings for unrecognized rules, and filters the active set based on `RuleSetBuilderType`:

```rust
impl<'a, T> RuleSet<'a, T> {
    pub fn new(
        full_ruleset: Vec<(&'a str, Box<dyn RuleMut<'a, Language = T>>)>,
        ctx: RuleSetBuilderType,
    ) -> Self { ... }
}
```

When a `RuleSet` acts as a compound rule itself, it delegates `enter` and `leave` calls across all contained rules sequentially:

```rust
impl<'a, T> RuleMut<'a> for RuleSet<'a, T> {
    type Language = T;

    fn enter(
        &mut self,
        node: &mut NodeMut<'a, Self::Language>,
        flow: ControlFlow,
    ) -> MinusOneResult<()> {
        self.rules
            .iter_mut()
            .try_for_each(|(_, r)| r.enter(node, flow))
    }
...
```

Sources: `core/src/rule.rs:29-101`

---

## Tracing, Stepping, and Change Detection
To support interactive debugging and step-by-step trace generation, `RuleSet` implements `leave_traced_step` and `leave_traced`. These methods snapshot node states before and after rule evaluation to detect mutations.

```rust
pub enum LeaveStepOutcome<'a> {
    Changed {
        rule_name: &'a str,
        before: String,
        after: String,
        resume_at: usize,
    },
    Finished,
}
```

The `leave_traced_step` function evaluates individual rules from `start_at`, checks whether tree data or child structure has changed, and returns a `LeaveStepOutcome::Changed` summary containing rendered text representations for trace logs.

```mermaid
graph TD
    subcode ["Code Entity Space"]
    direction TB
    A["RuleSet::leave_traced_step"] --> B["Snapshot before state"]
    B --> C["Call rule.leave(node, flow)"]
    C --> D["Snapshot after state"]
    D --> E{"State Changed?"}
    E -->|Yes| F["Rollback and Render Before/After Strings"]
    F --> G["Return LeaveStepOutcome::Changed"]
    E -->|No| H["Advance rule index or Return LeaveStepOutcome::Finished"]
    
    classDef default font-family:monospace;
```

Sources: `core/src/rule.rs:103-190`

---

## Tree Traversal Strategies and Control Flow
Strategies determine whether AST traversal should continue into child nodes or short-circuit. In the PowerShell subsystem, `PowershellStrategy` implements the `Strategy<Powershell>` trait.

```rust
#[derive(Default)]
pub struct PowershellStrategy;

impl Strategy<Powershell> for PowershellStrategy {
    fn control(&self, node: Node<Powershell>) -> MinusOneResult<ControlFlow> { ... }
}
```

The strategy evaluates node kinds (e.g., `statement_block`, `if_statement`, `for_statement`, `elseif_clause`, `else_clause`) and returns either `ControlFlow::Break` or `ControlFlow::Continue` (qualified by `BranchFlow::Predictable` or `BranchFlow::Unpredictable`). For instance, dead code blocks or unexecuted loop iterations trigger a `Break`, while predictable `if ($true)` branches traverse deterministically.

Sources: `core/src/ps/strategy.rs:10-138`

---

## Subsystem Initialization (`Init`)
The core engine provides an initialization helper via the `Init` trait and the `impl_init!` macro. This macro automatically implements tuple initialization for up to 26+ generic parameters conforming to the `Default` trait.

```rust
pub trait Init {
    fn init() -> Self;
}

macro_rules! impl_init {
    ( $($ty:ident),* ) => {
        impl<$($ty),*> Init for ( $( $ty , )* )
            where $( $ty : Default),*
            {
                fn init() -> Self {(
                    $(
                        $ty::default(),
                    )*
                )}
            }
    };
}
```

Sources: `core/src/init.rs:1-17`

---

# Page: Engines and Backends

# Engines and Backends

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [core/src/engine.rs](core/src/engine.rs)
- [core/src/js/backend.rs](core/src/js/backend.rs)
- [core/src/ps/backend.rs](core/src/ps/backend.rs)

</details>



## Purpose and Scope
This page details the core engine and backend abstractions in `minusone`, defined in `[core/src/engine.rs]()`. The engine-backend separation decouples language-agnostic orchestration (tree management, rule loops, debugging, and linting control flows) from language-specific semantics (tree construction, concrete rule sets, strategy execution, and transformation pipelines). We examine the `DeobfuscateEngine`, `CleanEngine`, and their corresponding backend traits, alongside how language backends such as JavaScript and PowerShell plug into this architecture.

---

## 1. Engine and Backend Abstractions

The core architecture separates the high-level orchestration interface (`DeobfuscateEngine` and `CleanEngine`) from the concrete execution logic implemented by language-specific backends (`DeobfuscationBackend` and `CleanBackend`).

### DeobfuscationBackend and DeobfuscateEngine
The `DeobfuscationBackend` trait specifies the mandatory interface a language subsystem must implement to support parsing, deobfuscating, custom rule-set filtering, and linting [[core/src/engine.rs:9-35]()]:

```rust
pub trait DeobfuscationBackend {
    type Language;

    fn remove_extra(src: &str, keep_dead_code: bool) -> MinusOneResult<String>;
    fn build_deob_tree<'a>(
        src: &'a str,
    ) -> MinusOneResult<Tree<'a, HashMapStorage<Self::Language>>>;
    fn deobfuscate_tree(root: &mut Tree<HashMapStorage<Self::Language>>) -> MinusOneResult<()>;
    // ... custom ruleset and lint methods
}
```

`DeobfuscateEngine` wraps the parsed syntax tree (`Tree<'a, HashMapStorage<B::Language>>`) and proxies engine operations to the backend `B` [[core/src/engine.rs:37-122]()]:

```rust
pub struct DeobfuscateEngine<'a, B: DeobfuscationBackend> {
    root: Tree<'a, HashMapStorage<B::Language>>,
    backend: PhantomData<B>,
}
```

Key methods exposed by `DeobfuscateEngine` include `DeobfuscateEngine::from_source()`, `DeobfuscateEngine::deobfuscate()`, `DeobfuscateEngine::lint()`, and rule-filtering variants like `DeobfuscateEngine::deobfuscate_with_custom_ruleset()` [[core/src/engine.rs:47-111]()].

### CleanBackend and CleanEngine
For lightweight code cleaning and dead-code removal without full AST semantic deobfuscation, `minusone` uses `CleanBackend` and `CleanEngine` [[core/src/engine.rs:124-145]()]:

```rust
pub trait CleanBackend {
    fn build_clean_tree<'a>(src: &'a str) -> MinusOneResult<Tree<'a, EmptyStorage>>;
    fn clean_tree(root: &Tree<EmptyStorage>, keep_dead_code: bool) -> MinusOneResult<String>;
}
```

`CleanEngine` operates over an `EmptyStorage` tree, avoiding the memory overhead of `HashMapStorage` when only structural cleaning or unused variable purging is required [[core/src/engine.rs:129-145]()].

```
+-------------------------------------------------------------+
|               Natural Language Space                        |
|   "Deobfuscation Engine & Language Plugins Architecture"    |
+-------------------------------------------------------------+
                              |
                              v
+-------------------------------------------------------------+
|                  Code Entity Space                          |
|                                                             |
|  +-----------------------+       +-----------------------+  |
|  | DeobfuscateEngine     |------>| DeobfuscationBackend  |  |
|  | [core/src/engine.rs]  |       | [core/src/engine.rs]  |  |
|  +-----------------------+       +-----------------------+  |
|              |                               |              |
|              v                               v              |
|  +-----------------------+       +-----------------------+  |
|  | CleanEngine           |------>| CleanBackend          |  |
|  | [core/src/engine.rs]  |       | [core/src/engine.rs]  |  |
|  +-----------------------+       +-----------------------+  |
+-------------------------------------------------------------+
```

Sources: `[core/src/engine.rs]()`

---

## 2. JavaScript Backend Integration

The JavaScript subsystem implements backend capabilities via `JavaScriptBackend` [[core/src/js/backend.rs:13]()]. It integrates pre-processing transforms, AST reduction passes, and post-processing linting operations.

### Pipelines and Transformations
`JavaScriptBackend` provides traced and untraced pipelines. The pre-processing phase (`remove_extra_impl`) performs sequential normalization passes before rule reduction [[core/src/js/backend.rs:65-165]()]:
1. Comment removal via `remove_javascript_extra` [[core/src/js/backend.rs:71]()].
2. Inlining anonymous IIFEs via `InlineIife` [[core/src/js/backend.rs:77-80]()].
3. Expanding augmented assignments via `ExpandAugmentedAssignment` [[core/src/js/backend.rs:86-89]()].
4. Reducing sequence expressions via `ReduceSequenceExpression` [[core/src/js/backend.rs:95-98]()].
5. Sanitizing variable names via `SanitizeVarNames` [[core/src/js/backend.rs:112-115]()].
6. Iterative dead code elimination via `UnusedVar` and `RemoveUnused` [[core/src/js/backend.rs:138-152]()].
7. Normalizing bracket notations to member expressions via `BracketToMember` [[core/src/js/backend.rs:158-161]()].

Post-processing linting (`lint_traced` / `lint_impl`) applies code formatting, printer modes [[core/src/printer.rs](), and final dead-code cleanup [[core/src/js/backend.rs:33-44]()].

```
+-------------------------------------------------------------+
|              Natural Language Space                         |
|      "JavaScript Backend Transformation Pipeline"           |
+-------------------------------------------------------------+
                              |
                              v
+-------------------------------------------------------------+
|                  Code Entity Space                          |
|                                                             |
|  [src: &str]                                                |
|       |                                                     |
|       v                                                     |
|  remove_javascript_extra [core/src/js/backend.rs]           |
|       |                                                     |
|       v                                                     |
|  InlineIife / ExpandAugmentedAssignment                     |
|       |                                                     |
|       v                                                     |
|  Tree<HashMapStorage<JavaScript>>                           |
|       |                                                     |
|       v                                                     |
|  JavaScriptBackend::deobfuscate_tree                        |
|       |                                                     |
|       v                                                     |
|  lint_impl / CleanEngine                                    |
+-------------------------------------------------------------+
```

Sources: `[core/src/js/backend.rs]()`, `[core/src/engine.rs]()`

---

## 3. PowerShell Backend Integration

The PowerShell subsystem implements backend capabilities through `PowershellBackend` [[core/src/ps/backend.rs:11]()], bridging engine orchestrations with `ps::Powershell` rules and strategy execution.

### Implementation of DeobfuscationBackend and CleanBackend
`PowershellBackend` implements `DeobfuscationBackend` by utilizing `PowershellDefaultRuleSet`, custom ruleset builders, and `PowershellStrategy` [[core/src/ps/backend.rs:59-117]()]:

```rust
impl DeobfuscationBackend for PowershellBackend {
    type Language = ps::Powershell;

    fn remove_extra(src: &str, _keep_dead_code: bool) -> MinusOneResult<String> {
        remove_powershell_extra(src)
    }

    fn build_deob_tree<'a>(
        src: &'a str,
    ) -> MinusOneResult<Tree<'a, HashMapStorage<Self::Language>>> {
        build_powershell_tree_for_storage(src)
    }

    fn deobfuscate_tree(root: &mut Tree<HashMapStorage<Self::Language>>) -> MinusOneResult<()> {
        root.apply_mut_with_strategy(
            &mut ps::PowershellDefaultRuleSet::init(),
            ps::strategy::PowershellStrategy,
        )?;
        Ok(())
    }
    // ...
}
```

For cleaning operations, `CleanBackend` for `PowershellBackend` parses code into an `EmptyStorage` tree and purges unused variables if `keep_dead_code` is false [[core/src/ps/backend.rs:119-136]()]:

```rust
impl CleanBackend for PowershellBackend {
    fn build_clean_tree<'a>(src: &'a str) -> MinusOneResult<Tree<'a, EmptyStorage>> {
        build_powershell_tree_for_storage(src)
    }

    fn clean_tree(root: &Tree<EmptyStorage>, keep_dead_code: bool) -> MinusOneResult<String> {
        if !keep_dead_code {
            let mut rule = ps::var::UnusedVar::default();
            root.apply(&mut rule)?;
            let mut clean_view = RemoveUnusedVar::new(rule);
            root.apply(&mut clean_view)?;

            clean_view.clear()
        } else {
            Ok(root.root()?.text()?.to_string())
        }
    }
}
```

Additionally, `DeobfuscateEngine<'a, PowershellBackend>` provides `deobfuscate_traced()` for step recording via `ps::trace::TracingRuleSet` [[core/src/ps/backend.rs:138-155]()].

Sources: `[core/src/ps/backend.rs]()`, `[core/src/engine.rs]()`

---

# Page: Scope Management

# Scope Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [core/src/js/loop.rs](core/src/js/loop.rs)
- [core/src/js/strategy.rs](core/src/js/strategy.rs)
- [core/src/js/var.rs](core/src/js/var.rs)
- [core/src/scope.rs](core/src/scope.rs)

</details>



## Purpose and Scope

Scope management in the `minusone` engine is responsible for tracking variable declarations, bindings, inferred types, and transaction states across hierarchical program blocks. The scope subsystem enables static variable resolution, forward propagation of inferred values [core/src/js/var.rs:16-17], scope nesting (functions, blocks, loops), and transactional rollback semantics when encountering unpredictable control flow branches [core/src/js/strategy.rs:31-92].

This page details the core scope structures (`ScopeManager`, `Scope<T>`, `Variable<T>`) located in `core/src/scope.rs`, their integration with language-specific rules such as JavaScript's `Var` [core/src/js/var.rs:48-50], transaction isolation, local versus non-local variable merging, and forget semantics.

---

## Core Scope Architecture

The scope architecture is organized around three primary data structures defined in `core/src/scope.rs`:

1. `Variable<T>`: Represents an individual variable binding, tracking its inferred value, usage status, and locality.
2. `Scope<T>`: Represents a single scope frame containing a mapping of variable names to `Variable<T>` instances, split into active variables (`vars`) and transactional staging (`pending`).
3. `ScopeManager<T>`: Manages a stack of `Scope<T>` instances, coordinating scope entry, exit, transaction flushes, and cross-scope updates.

### `Variable<T>` and `Scope<T>` Implementation

A variable binding holds an optional inferred type `T` (such as a resolved JavaScript or PowerShell value), a boolean flag indicating if the variable has been used, and a locality marker [core/src/scope.rs:4-8]:

```rust
pub struct Variable<T: Clone> {
    inferred_type: Option<T>,
    used: bool,
    local: bool,
}
```[core/src/scope.rs:4-8]

A `Scope<T>` maintains two hash maps [core/src/scope.rs:20-24]:
- `vars`: The committed state of variables in the current scope.
- `pending`: Temporary modifications made during an ongoing transaction (e.g., inside an unpredictable control flow branch).

```mermaid
graph TD
    sub:ScopeManager["ScopeManager<T>"] --> stack:Scope["Vec<Scope<T>>"]
    stack:Scope --> scope:Instance["Scope<T>"]
    scope:Instance --> varsMap["vars: HashMap<String, Variable<T>>"]
    scope:Instance --> pendingMap["pending: HashMap<String, Variable<T>>"]
    varsMap --> varInst1["Variable<T> (inferred_type, used, local)"]
    pendingMap --> varInst2["Variable<T> (inferred_type, used, local)"]

    style scope:Instance fill:none
    style varsMap fill:none
    style pendingMap fill:none
```
*Figure 1: Scope hierarchy mapping from `ScopeManager` to `Variable` entities.*

Sources: `core/src/scope.rs:1-121`

---

## Transactions and Branching

When the AST traversal encounters control flow structures whose branch outcomes cannot be statically guaranteed (e.g., dynamic `if` conditions or loops evaluated under `Unpredictable` branch flow [core/src/js/strategy.rs:31-63]), variable assignments must not permanently corrupt the outer scope state if the branch is speculative.

### Transaction Mechanics

- **Ongoing Transactions**: When a node is processed under an ongoing transaction (`node.is_ongoing_transaction()`), `Scope::assign` and `Scope::forget` target the `pending` map instead of `vars` [core/src/scope.rs:47-77].
- **Transaction Flushing**: `ScopeManager::flush_transaction` clears all entries in the `pending` map of the current scope, discarding speculative assignments [core/src/scope.rs:173-178].
- **Transaction Commits**: Upon successfully leaving a scope or transaction boundary where changes are validated, `pending` state can be merged back into parent scopes depending on variable locality rules [core/src/scope.rs:143-164].

Sources: `core/src/scope.rs:47-90`, `core/src/js/var.rs:181-186`

---

## Local vs. Non-local Variables

To handle lexical scoping rules correctly across nested functions and blocks, `Scope<T>` distinguishes between variables declared locally within the current scope and variables inherited from outer scopes.

### Locality Propagation

1. **Child Scope Creation**: When entering a nested scope via `Scope::from(parent_scope)`, all existing variables from the parent are cloned into the child scope, but their `local` flag is explicitly set to `false` [core/src/scope.rs:36-45]:
   ```rust
   pub fn from(scope: &Scope<T>) -> Self {
       let mut s = Scope {
           vars: scope.vars.clone(),
           pending: scope.pending.clone(),
       };
       for (_, var) in s.vars.iter_mut().chain(s.pending.iter_mut()) {
           var.local = false;
       }
       s
   }
   ```[core/src/scope.rs:36-45]
2. **Scope Exit Merging**: When leaving a scope via `ScopeManager::leave()`, variables are evaluated. Only variables marked as non-local (`!value.local`) propagate their updated inferred types back into the parent scope [core/src/scope.rs:140-164]. Variables declared locally (`local == true`) remain trapped within the exiting scope and are discarded.

Sources: `core/src/scope.rs:36-45`, `core/src/scope.rs:140-165`

---

## Forget Semantics

Deobfuscation engines must invalidate cached variable types whenever a variable is reassigned in an unpredictable manner, passed by reference to unknown functions, or modified where its exact type cannot be proven. This is known as **forget semantics**.

### Implementation of Forget Operations

- **Single Variable Invalidation**: `Scope::forget` sets a variable's `inferred_type` to `None` rather than removing the key entirely, preserving scope tracking while dropping stale values [core/src/scope.rs:67-77]:
  ```rust
  pub fn forget(&mut self, var_name: &str, ongoing_transaction: bool) {
      let hashmap_to_update = if ongoing_transaction {
          &mut self.pending
      } else {
          &mut self.vars
      };

      if let Some(var_value) = hashmap_to_update.get_mut(var_name) {
          var_value.inferred_type = None;
      }
  }
  ```[core/src/scope.rs:67-77]
- **Global Invalidation**: `ScopeManager::forget_everywhere` iterates across all active scope frames on the stack, invalidating the specified variable across all nesting levels [core/src/scope.rs:196-200].

```mermaid
graph TD
    nodeAssignment["Assignment to Variable"] --> checkPredictable{"Predictable Branch?"}
    checkPredictable -- "Yes" --> assignValue["Scope::assign (Update inferred_type)"]
    checkPredictable -- "No / Unpredictable" --> forgetVar["Scope::forget (inferred_type = None)"]
    forgetVar --> markPending["Update pending map if ongoing transaction"]

    style checkPredictable fill:none
    style assignValue fill:none
    style forgetVar fill:none
```
*Figure 2: Decision flow for variable assignment versus forget semantics.*

Sources: `core/src/scope.rs:67-77`, `core/src/scope.rs:196-200`

---

## JavaScript Variable Propagation (`Var` Rule)

The JavaScript deobfuscation engine implements variable tracking via the `Var` rule struct (`core/src/js/var.rs`), which wraps a `ScopeManager<JavaScript>` [core/src/js/var.rs:48-50].

### Integration with `RuleMut`

During AST traversal, `Var` intercepts syntax nodes via the `RuleMut::enter` hook [core/src/js/var.rs:166-173]:
- **Program Scope**: Resets the scope manager, injects global JavaScript objects via `inject_js_globals`, and seeds entry parameters [core/src/js/var.rs:176-187].
- **Function and Block Scopes**: Manages calls to `scope_manager.enter()`, `scope_manager.leave()`, and `scope_manager.leave_function()` depending on whether the scope is block-scoped or function-scoped.
- **Write Target Detection**: Detects assignment expressions, augmented assignments, and update expressions (`Var::is_assignment_write_target`), invoking `forget` or `assign` accordingly [core/src/js/var.rs:71-116].

```mermaid
graph TD
    enterNode["RuleMut::enter (NodeMut)"] --> matchKind{Node Kind}
    matchKind -- "program" --> resetScope["ScopeManager::reset & inject_js_globals"]
    matchKind -- "function_declaration" --> enterScope["ScopeManager::enter"]
    matchKind -- "assignment_expression" --> checkWrite["Identify Write Target & Update Scope"]
    matchKind -- "other" --> continueTraversal["Continue Tree Traversal"]

    style matchKind fill:none
    style resetScope fill:none
    style enterScope fill:none
    style checkWrite fill:none
```
*Figure 3: Control flow of the `Var` rule during AST node entry.*

Sources: `core/src/js/var.rs:48-189`, `core/src/scope.rs:123-201`

---

# Page: Printing, Steps, Tracing and Debugging

# Printing, Steps, Tracing and Debugging

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [core/src/debug.rs](core/src/debug.rs)
- [core/src/error.rs](core/src/error.rs)
- [core/src/js/printer.rs](core/src/js/printer.rs)
- [core/src/js/step.rs](core/src/js/step.rs)
- [core/src/js/tests/mod.rs](core/src/js/tests/mod.rs)
- [core/src/js/tests/printer_tests.rs](core/src/js/tests/printer_tests.rs)
- [core/src/js/trace.rs](core/src/js/trace.rs)
- [core/src/printer.rs](core/src/printer.rs)
- [core/src/ps/step.rs](core/src/ps/step.rs)
- [core/src/ps/trace.rs](core/src/ps/trace.rs)
- [core/src/step.rs](core/src/step.rs)
- [core/src/trace.rs](core/src/trace.rs)
- [crates/minusone-cli/assets/steps_template.html](crates/minusone-cli/assets/steps_template.html)
- [crates/minusone-cli/src/trace_view.rs](crates/minusone-cli/src/trace_view.rs)
- [javascript.yara](javascript.yara)

</details>



## Purpose and Scope
This section details the printing, step recording, trace visualization, debugging, and error-handling architecture within the `minusone` engine. It explains how abstract syntax trees (ASTs) are rendered back into formatted code (`PrinterMode`, `Printer`, `JavaScriptPrinter`), how execution step-by-step histories are captured (`Step`, `Walker`, `TracingRuleSet`), how traces are serialized and rendered into interactive HTML viewers (`trace_view.rs`), and how errors and debugging utilities manage engine states (`core/src/error.rs`, `core/src/debug.rs`).

---

## 1. Printer Subsystem and `PrinterMode`

The printing subsystem converts mutated syntax trees back into valid, readable target-language code. The core abstraction is defined in `core/src/printer.rs`, which exposes the `Printer` trait and the `PrinterMode` enumeration [core/src/printer.rs:4-24]().

### `PrinterMode` Variants
* `PrinterMode::Pretty`: Formats code with indentation, structured line breaks, and canonical spacing.
* `PrinterMode::Compact`: Minifies the code into a single line or tight layout, injecting mandatory semicolons where necessary.
* `PrinterMode::Unchanged`: Returns the original source text or an unformatted reconstruction from the AST view.

### Language-Specific Printers
Language backends implement the `Printer` trait. For JavaScript, `JavaScriptPrinter` (`core/src/js/printer.rs`) manages source text reconstruction [core/src/js/printer.rs:6-16](). It handles indentation levels, trailing space trimming, and semicolon insertion rules via helper functions such as `should_add_semicolon` and `compact_source` [core/src/js/printer.rs:25-167]().

```mermaid
graph TD
    subcode["Printer Subsystem Code Space"]
    Tree["Tree<'_, S>"] -->|passed to| PrinterTrait["Printer::print"]
    PrinterTrait --> ModeSelect{"PrinterMode"}
    ModeSelect -->|Pretty| JSPrinter["JavaScriptPrinter::with_indent"]
    ModeSelect -->|Compact| CompactSrc["JavaScriptPrinter::compact_source"]
    ModeSelect -->|Unchanged| OriginalSrc["Unchanged Source Fallback"]
    JSPrinter --> OutputStr["String Output"]
    CompactSrc --> OutputStr
    OriginalSrc --> OutputStr

    classDef default fill:#fff,stroke:#333,stroke-width:1px;
    class Tree,PrinterTrait,ModeSelect,JSPrinter,CompactSrc,OriginalSrc,OutputStr default;
```

**Sources:**
- `core/src/printer.rs:4-24`
- `core/src/js/printer.rs:6-16`, `core/src/js/printer.rs:25-167`

---

## 2. Step Recording, Stepper, and `Walker` Architecture

To enable deobfuscation analysis and step-by-step interactive debugging, `minusone` records modifications as a vector of `Step` structures (`core/src/trace.rs`) [core/src/trace.rs:3-14]().

### The `Step` Structure
Each `Step` captures:
* `phase`: The execution phase (e.g., `"start"`, `"main"`).
* `rule`: The identifier of the rule that triggered the change.
* `kind`: The tree-sitter node kind (`&'static str`).
* `start` / `end`: Absolute byte offsets in the source text.
* `source`: The full source code snapshot at this step.
* `old` / `new`: The text difference details (`has_node_diff`).

### The `Walker` Traversal Engine
AST traversal and transformation steps are coordinated by `Walker` (`core/src/step.rs`) [core/src/step.rs:11-28](). `Walker::step` drives tree traversal in pre-order, tracking control flow branches, entering nodes via `enter` callbacks, and leaving nodes via `leave_step` callbacks returning `LeaveOutcome` (`core/src/step.rs:30-85`) [core/src/step.rs:6-9]().

```mermaid
graph TD
    subcode["Step and Walker Control Space"]
    WalkerNew["Walker::new(TreeNode)"] --> StepLoop["Walker::step(...)"]
    StepLoop --> CheckStack{"Stack Top Reached?"}
    CheckStack -->|Yes| LeaveStep["leave_step callback"]
    LeaveStep --> Outcome{"LeaveOutcome"}
    Outcome -->|Changed| ReturnRes["Return Some(result)"]
    Outcome -->|Finished| PopStack["Pop Stack & Continue"]
    CheckStack -->|No| TraverseNext["Advance node index & enter"]
    TraverseNext --> EnterCallback["enter callback"]

    classDef default fill:#fff,stroke:#333,stroke-width:1px;
    class WalkerNew,StepLoop,CheckStack,LeaveStep,Outcome,ReturnRes,PopStack,TraverseNext,EnterCallback default;
```

### Tracing Rule Sets
Language-specific tracing decorators such as `TracingRuleSet` (`core/src/js/trace.rs` and `core/src/ps/trace.rs`) wrap core rule sets [core/src/js/trace.rs:9-23](). They intercept `leave` calls to invoke `push_main_step` or `push_text_step`, capturing diffs whenever a rule modifies a node [core/src/js/trace.rs:36-70]().

**Sources:**
- `core/src/trace.rs:3-14`, `core/src/trace.rs:16-67`
- `core/src/step.rs:6-9`, `core/src/step.rs:11-28`, `core/src/step.rs:30-85`
- `core/src/js/trace.rs:9-23`, `core/src/js/trace.rs:36-70`
- `core/src/ps/trace.rs:9-23`

---

## 3. Trace Views, JSON Serialization, and HTML Trace Viewer

The CLI front-end leverages `crates/minusone-cli/src/trace_view.rs` to serialize step traces into interactive HTML or JSON formats [crates/minusone-cli/src/trace_view.rs:180-189]().

### Keyframe Optimization and JSON Generation
`steps_to_json` serializes steps into an efficient JSON payload [crates/minusone-cli/src/trace_view.rs:110-176](). To avoid massive file sizes and slow client-side re-evaluations:
* Full-text source snapshots (`keyframe`) are injected every `KEYFRAME_INTERVAL` (25) steps [crates/minusone-cli/src/trace_view.rs:6]().
* Intermediate steps use delta string spans (`dstart`, `dend`, `old`, `new`) computed via `diff_span` [crates/minusone-cli/src/trace_view.rs:24-55]().

### HTML Trace Template
`render_html` embeds the base64-encoded JSON steps into `steps_template.html` [crates/minusone-cli/src/trace_view.rs:180-185](). The HTML template includes a client-side JavaScript player with slider controls, diff highlighters (`diffbar`), and dark/light mode CSS styling [crates/minusone-cli/assets/steps_template.html:7-187]().

**Sources:**
- `crates/minusone-cli/src/trace_view.rs:6`, `crates/minusone-cli/src/trace_view.rs:24-55`, `crates/minusone-cli/src/trace_view.rs:110-176`, `crates/minusone-cli/src/trace_view.rs:180-189`
- `crates/minusone-cli/assets/steps_template.html:7-187`

---

## 4. Debugging and Error Modules

Error propagation throughout the engine is standardized using `MinusOneResult` and error enums located in `core/src/error.rs`. Debugging assertions, logging macros, and internal diagnostics are managed via `core/src/debug.rs`.

* `MinusOneResult<T>`: Standard `Result<T, MinusOneError>` type alias used across rule application, rewriting, and parsing phases [core/src/js/trace.rs:1]().
* Debug modules provide conditional logging and AST dump facilities to inspect malformed node states or recursive loop expansions.

**Sources:**
- `core/src/error.rs`
- `core/src/debug.rs`
- `core/src/js/trace.rs:1`

---

# Page: JavaScript Deobfuscation Subsystem

# JavaScript Deobfuscation Subsystem

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [core/src/js/backend.rs](core/src/js/backend.rs)
- [core/src/js/mod.rs](core/src/js/mod.rs)

</details>



The JavaScript Deobfuscation Subsystem (`core/src/js`) provides a comprehensive environment for parsing, type-inferring, reducing, and reconstructing obfuscated JavaScript payloads [core/src/js/mod.rs:1-34](). It bridges abstract syntax trees (ASTs) generated via tree-sitter with concrete execution semantics, allowing the engine to resolve complex expressions, decode strings, unroll loops, and evaluate arbitrary primitive operations statically.

For details, see the child pages:
- [JavaScript Value Model and Rule Set](#3.1)
- [JavaScript Backend Pipelines](#3.2)
- [Primitive Evaluation Rules](#3.3)
- [Composite Data Structures](#3.4)
- [Control Flow, Variables and Functions](#3.5)
- [Encoding, Buffers and Regex Support](#3.6)
- [JavaScript Linter, Printer and Utilities](#3.7)

---

## Subsystem Architecture and Pipeline Flow

The JavaScript pipeline coordinates pre-processing transforms, iterative rule application through the core engine, and post-processing linting/formatting. 

```mermaid
graph TD
    subgraph "Frontend Entry"
        Src["RawJSString"]
    end
    
    subgraph "Preprocessing Pipeline"
        Rem["JavaScriptBackend::remove_extra_traced"]
        RemExtra["remove_javascript_extra"]
        Inline["InlineIife"]
        Aug["ExpandAugmentedAssignment"]
        Seq["ReduceSequenceExpression"]
        San["SanitizeVarNames"]
    end
    
    subgraph "Reduction Engine"
        TreeB["build_javascript_tree_for_storage"]
        RuleSet["JavaScriptDefaultRuleSet"]
        Strategy["JavaScriptStrategy"]
    end
    
    subgraph "Post-Processing Pipeline"
        Lint["JavaScriptBackend::lint_traced"]
        Clean["RemoveUnused / linter.rs"]
        Print["printer.rs (PrinterMode)"]
    end

    Src --> Rem
    Rem --> RemExtra --> Inline --> Aug --> Seq --> San --> TreeB
    TreeB --> RuleSet --> Strategy --> Lint
    Lint --> Clean --> Print
```
**Diagram 1:** *Bridge from Natural Language Deobfuscation concepts to Code Entities (`JavaScriptBackend`, `remove_javascript_extra`, `InlineIife`, `JavaScriptDefaultRuleSet`).*

Sources: [core/src/js/backend.rs:1-165](), [core/src/js/mod.rs:204-228]()

---

## 3.1 JavaScript Value Model and Rule Set

The subsystem defines a rich dynamic type representation via the `JavaScript` enum and primitive `Value` container [core/src/js/mod.rs:67-111](). This models numbers, strings, booleans, bigints, arrays, objects, regexes, first-class functions, buffers, bytes, iterators, and loop results. Equality semantics are implemented through custom equality functions `js_eq` [core/src/js/mod.rs:113-192]().

Rule sets are assembled using the macro `impl_javascript_ruleset!`, combining primitive reducers, arithmetic evaluators, control flow handlers, and pattern matchers into a unified `JavaScriptDefaultRuleSet` [core/src/js/mod.rs:204-228]().

For details, see [JavaScript Value Model and Rule Set](#3.1).

```mermaid
graph TD
    subgraph "Value Hierarchy"
        JS["JavaScript Enum"]
        Raw["Raw(Value)"]
        Arr["Array(Vec<JavaScript>)"]
        Obj["Object { map: IndexMap, to_string_override }"]
        Val["Value::Num / Str / Bool / BigInt"]
    end
    
    JS --> Raw --> Val
    JS --> Arr
    JS --> Obj
```
**Diagram 2:** *JavaScript Type Hierarchy (`JavaScript`, `Value`, `IndexMap`).*

Sources: [core/src/js/mod.rs:67-111]()

---

## 3.2 JavaScript Backend Pipelines

The `JavaScriptBackend` orchestrates pre-processing transformations, reduction passes, and post-processing steps [core/src/js/backend.rs:1-60](). The pipeline sequence removes comments, flattens IIFEs, expands augmented assignments, sanitizes variable names, and executes dead-code elimination [core/src/js/backend.rs:65-191](). Traced variants and steppers record intermediate states for UI visualization.

For details, see [JavaScript Backend Pipelines](#3.2).

Sources: [core/src/js/backend.rs:1-191]()

---

## 3.3 Primitive Evaluation Rules

Primitive values and basic operations are reduced via specialized modules handling arithmetic, strings, math builtins, booleans, comparisons, and special types (`undefined`, `NaN`, `null`).

For details, see [Primitive Evaluation Rules](#3.3).

### 3.3.1 Numbers and Arithmetic
Integer and floating-point reductions handle decimal, hex, octal, and binary formats, along with `parseInt`, `BigInt`, and `parseFloat` coercions [core/src/js/integer.rs](). Operators include unary signs, additions, multiplications, divisions, bitwise shifts, and bitwise logic adhering to `to_int32` semantics.

Sources: [core/src/js/mod.rs:230-240](), [core/src/js/integer.rs]()

### 3.3.2 Strings and Templates
String evaluations handle literal concatenation, escaping/unescaping, template strings, `fromCharCode`, and JSFuck constructor patterns [core/src/js/string.rs]().

Sources: [core/src/js/mod.rs:233](), [core/src/js/string.rs]()

### 3.3.3 Math Builtins
Mathematical functions are dispatched through a centralized handler table supporting precision helpers like `sumPrecise` and `two_sum` algorithms [core/src/js/math.rs]().

Sources: [core/src/js/math.rs]()

### 3.3.4 Booleans, Comparisons and Special Values
Conditionals, strict/loose comparators, `typeof` operators, and special values are managed through dedicated rule modules [core/src/js/bool.rs](), [core/src/js/comparator.rs](), [core/src/js/r#typeof.rs](), [core/src/js/specials.rs](), and ternary folding [core/src/js/ternary.rs]().

Sources: [core/src/js/bool.rs](), [core/src/js/comparator.rs](), [core/src/js/ternary.rs]()

---

## 3.4 Composite Data Structures

Composite data structures represent complex JavaScript entities such as vectors, dictionaries, iterators, and ambient global objects.

For details, see [Composite Data Structures](#3.4).

### 3.4.1 Arrays
Arrays support literal parsing, built-in methods (such as `concat`, `slice`, `map`, `filter`), flattening, and complex JSFuck array coercion patterns [core/src/js/array.rs]().

Sources: [core/src/js/array.rs]()

### 3.4.2 Objects, Objectify and Iterators
Field resolution and object synthesis (`objectify.rs`) convert dynamic member lookups into static properties [core/src/js/objects/object.rs](). Iterators and global object definitions track runtime state across scopes [core/src/js/iterator.rs](), [core/src/js/globals.rs]().

Sources: [core/src/js/objects/object.rs](), [core/src/js/iterator.rs](), [core/src/js/globals.rs]()

---

## 3.5 Control Flow, Variables and Functions

Control flow deobfuscation manages variable propagation, loop unrolling, branch predictability, and function invocation resolution.

For details, see [Control Flow, Variables and Functions](#3.5).

### 3.5.1 Variable Propagation and Loop Simulation
Variable tracking handles scope entry and exit, forwarding values across statements [core/src/js/var.rs](). Loops (`for`, `while`) and array iterator pipelines (`map`, `filter`) are simulated to eliminate dead code and resolve loop invariants [core/src/js/r#loop.rs](), along with `switch` statement reductions [core/src/js/r#switch.rs]().

Sources: [core/src/js/var.rs](), [core/src/js/r#loop.rs](), [core/src/js/r#switch.rs]()

### 3.5.2 Function Calls, eval and Sub-programs
Function resolutions are tiered based on function shapes (`FunctionShape`) and invocation contexts [core/src/js/functions/fncall.rs](), [core/src/js/functions/function.rs](). Depth guards prevent runaway recursion, and sub-program pipelines execute isolated evaluation contexts (`subprogram.rs`) [core/src/js/subprogram.rs]().

Sources: [core/src/js/subprogram.rs](), [core/src/js/functions/fncall.rs]()

---

## 3.6 Encoding, Buffers and Regex Support

Deobfuscation often encounters encoded payloads, Base64 strings, and regex obfuscation.

For details, see [Encoding, Buffers and Regex Support](#3.6).

The subsystem includes encoders/decoders for `atob` and `btoa` [core/src/js/b64.rs](), generic encode/decode builtins [core/src/js/encode_decode.rs](), Node.js `Buffer` emulation [core/src/js/node/buffer.rs](), type converters [core/src/js/converter.rs](), regular expression parsing [core/src/js/regex.rs](), and specialized JSFuck decoding helper utilities [core/src/js/jsfuck.rs]().

Sources: [core/src/js/b64.rs](), [core/src/js/jsfuck.rs](), [core/src/js/regex.rs]()

---

## 3.7 JavaScript Linter, Printer and Utilities

Finalized source code reconstruction relies on formatters, linters, and step-tracing utilities.

For details, see [JavaScript Linter, Printer and Utilities](#3.7).

The linter (`linter.rs`) reconstructs clean AST outputs [core/src/js/linter.rs](), the printer (`printer.rs`) handles formatting modes [core/src/js/printer.rs](), and utility modules support trace integration and step recording (`step.rs`, `trace.rs`) [core/src/js/step.rs](), [core/src/js/trace.rs]().

Sources: [core/src/js/linter.rs](), [core/src/js/printer.rs](), [core/src/js/trace.rs]()

---

# Page: JavaScript Value Model and Rule Set

# JavaScript Value Model and Rule Set

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [core/src/js/functions/mod.rs](core/src/js/functions/mod.rs)
- [core/src/js/mod.rs](core/src/js/mod.rs)
- [core/src/js/objects/mod.rs](core/src/js/objects/mod.rs)

</details>



The purpose of this page is to document the core JavaScript value model (`JavaScript` enum, `Value`, `IteratorKind`), structural comparison (`js_eq`), rule set composition macro (`impl_javascript_ruleset!`), and tree-building/storage integrations within `core/src/js/mod.rs`.

---

## 1. The JavaScript Value Model (`JavaScript` and `Value`)

The deobfuscation engine relies on an internal typed representation of JavaScript values to track evaluated expressions across tree-sitter nodes. Primitives are encapsulated by the `Value` enum, covering floating-point numbers (`Num`), standard strings (`Str`), booleans (`Bool`), and arbitrary-precision big integers (`BigInt`) [core/src/js/mod.rs:67-73]().

Complex structures, objects, arrays, and execution state constructs are represented by the encompassing `JavaScript` enum [core/src/js/mod.rs:81-111](). Iteration states across arrays or object entries are governed by `IteratorKind` (`Values` or `Entries`) [core/src/js/mod.rs:75-79]().

```mermaid
graph TD
    title["JavaScript Value Hierarchy Representation"]
    JS["JavaScript Enum"] --> Raw["Raw(Value)"]
    JS --> Array["Array(Vec<JavaScript>)"]
    JS --> Object["Object { map, to_string_override }"]
    JS --> Function["Function { source, return_value }"]
    JS --> Regex["Regex { pattern, flags }"]
    JS --> Specials["Undefined / NaN / Null"]
    JS --> Buffers["Bytes(Vec<u8>) / Buffer(Vec<u8>)"]
    JS --> Iterator["Iterator { values, index, kind }"]
    JS --> ForLoop["ForLoopResult"]

    Raw --> Num["Num(f64)"]
    Raw --> Str["Str(String)"]
    Raw --> Bool["Bool(bool)"]
    Raw --> BigInt["BigInt(num_bigint::BigInt)"]

    Iterator --> IteratorKind["IteratorKind: Values | Entries"]
```
*Sources: [core/src/js/mod.rs:67-111]()*

---

## 2. Structural Equality and `js_eq`

Because JavaScript values include containers, nested maps, and regex state, standard Rust equality is augmented by the `js_eq` comparison function [core/src/js/mod.rs:113-186](). It implements custom semantics matching JavaScript dynamic typing and structural identity rules:
- `NaN` values never equal anything, including themselves [core/src/js/mod.rs:119]().
- Arrays require identical lengths and recursive element equality via `js_eq` [core/src/js/mod.rs:125-127]().
- Objects (`IndexMap`) verify key presence, recursive value equality, and override flags [core/src/js/mod.rs:150-165]().
- Iterators and functions verify internal index, source, and state synchronization [core/src/js/mod.rs:141-149, 167-183]().

An implementation of `PartialEq<JavaScript>` for `&JavaScript` delegates directly to `js_eq` [core/src/js/mod.rs:188-192]().

```mermaid
graph TD
    title["js_eq Structural Comparison Flow"]
    Start["js_eq(a, b)"] --> CheckNaN{"Contains NaN?"}
    CheckNaN -->|Yes| ReturnFalse["Return false"]
    CheckNaN -->|No| MatchVariant["Match variants (a, b)"]
    MatchVariant -->|Raw Values| CompareScalars["Compare numeric, string, bool, bigint"]
    MatchVariant -->|Array| ZipArrays["Zip elements and recursively call js_eq"]
    MatchVariant -->|Object| CompareMap["Verify map length and key-value js_eq match"]
    MatchVariant -->|Other Variants| CompareState["Compare specific fields (regex, bytes, iterators)"]
```
*Sources: [core/src/js/mod.rs:113-192]()*

---

## 3. Rule Set Composition (`impl_javascript_ruleset!`)

The engine manages rule execution order and registration using the `impl_javascript_ruleset!` macro [core/src/js/mod.rs:204-228](). This macro constructs the `JavaScriptDefaultRuleSet` type alias as a tuple of rule structs and implements `JavaScriptRuleSet` to build boxed rule vectors [core/src/js/mod.rs:204-228]().

```mermaid
graph TD
    title["RuleSet Compilation Pipeline"]
    Macro["impl_javascript_ruleset! macro"] --> DefaultRuleSet["JavaScriptDefaultRuleSet Type Tuple"]
    Macro --> RuleSetImpl["JavaScriptRuleSet::new()"]
    RuleSetImpl --> BoxedRules["Vec<(Identifier, Box<dyn RuleMut>)>"]
    BoxedRules --> Engine["RuleSet Engine Execution"]
```
*Sources: [core/src/js/mod.rs:204-228]()*

The default rule set sequence initializes rule handlers ranging from literal parsers (`ParseInt`, `ParseBool`, `ParseString`, `ParseRegex`, `ParseFunction`, `ParseArray`, `ParseSpecials`, `ParseObject`) to arithmetic, string manipulation, and control-flow passes [core/src/js/mod.rs:230-240]().

*Sources: [core/src/js/mod.rs:194-240](), [core/src/functions/mod.rs:1-3](), [core/src/objects/mod.rs:1-3]*

---

# Page: JavaScript Backend Pipelines

# JavaScript Backend Pipelines

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [core/src/js/backend.rs](core/src/js/backend.rs)
- [core/src/js/linter.rs](core/src/js/linter.rs)
- [core/src/js/post_process.rs](core/src/js/post_process.rs)
- [core/src/js/switch.rs](core/src/js/switch.rs)
- [core/src/js/tests/linter_tests.rs](core/src/js/tests/linter_tests.rs)
- [core/src/js/tests/post_process_tests.rs](core/src/js/tests/post_process_tests.rs)
- [core/src/js/typeof.rs](core/src/js/typeof.rs)

</details>



This page covers the JavaScript backend pipelines implemented in `core/src/js/backend.rs`, `core/src/js/post_process.rs`, and `core/src/js/linter.rs`. The backend orchestrates pre-processing transforms that normalize obfuscated source code into a canonical structure suitable for evaluation rules, post-processing cleanup passes, traced execution variants, and step-by-step interactive debugging.

Sources: `core/src/js/backend.rs:1-60`(), `core/src/js/post_process.rs:1-15`(), `core/src/js/linter.rs:1-10`()

---

## 1. Pre-Processing Pipeline (`remove_extra`)

Before core reduction rules run, the source code passes through `remove_extra_impl` in `core/src/js/backend.rs`. This pipeline normalizes idiosyncratic or obfuscated patterns into standard JavaScript constructs.

The pipeline executes a sequential set of AST and text transforms:
1. **Comment Removal**: Strips single-line (`//`) and multi-line (`/* */`) comments using `RemoveComment` (`core/src/js/linter.rs:37-69`()).
2. **IIFE Inlining**: Locates and inlines simple anonymous Immediately Invoked Function Expressions via `InlineIife` (`core/src/js/backend.rs:75-80`()).
3. **Augmented Assignment Expansion**: Rewrites augmented assignments (e.g., `x += 1`) into explicit binary assignments (`x = x + 1`) via `ExpandAugmentedAssignment` (`core/src/js/backend.rs:84-90`()).
4. **Sequence Expression Reduction**: Reduces safe comma-separated sequence expressions to their final evaluation value via `ReduceSequenceExpression` (`core/src/js/backend.rs:93-99`()).
5. **Variable Name Sanitization**: Cleans and normalizes variable identifier names via `SanitizeVarNames` (`core/src/js/backend.rs:110-116`()).
6. **Dead Code Elimination Loop**: Iteratively detects and removes unused variables and declarations using `UnusedVar` and `RemoveUnused` until a fixpoint is reached, unless `keep_dead_code` is enabled (`core/src/js/backend.rs:119-153`()).
7. **Bracket-to-Member Conversion**: Simplifies bracket property access strings (e.g., `obj['prop']`) to standard member expressions (`obj.prop`) via `BracketToMember` (`core/src/js/backend.rs:156-162`()).

Sources: `core/src/js/backend.rs:65-165`(), `core/src/js/linter.rs:37-69`()

---

## 2. Post-Processing and Linting Pipeline (`clean` / `lint`)

Once reduction rules complete, the resulting abstract syntax tree (AST) undergoes post-processing cleanup and source code reconstruction via the `Linter` printer implementation (`core/src/js/linter.rs:75-203`()).

### Key Post-Processing Components
* **`UnusedVar`**: Tracks which JavaScript identifiers are read versus only written to (`core/src/js/post_process.rs:8-40`()). It inspects parent node contexts such as `variable_declarator`, `assignment_expression`, and `update_expression` via `is_write_target` (`core/src/js/post_process.rs:42-72`()).
* **`ForToWhile`**: Rewrites canonical `for` loops with empty initialization or increment expressions into equivalent `while` loop representations (`core/src/js/post_process.rs:91-190`()).
* **`simplify_switch_statement_text`**: Evaluates predictable literal-based `switch` statements and reduces them down to the selected branch's clause body (`core/src/js/switch.rs:73-134`()).
* **`Linter`**: Implements the `Printer` trait (`core/src/js/linter.rs:192-203`()) to walk the reduced tree, preserving original source whitespace and formatting outside modified nodes while emitting evaluated node data (`core/src/js/linter.rs:75-190`()).

Sources: `core/src/js/linter.rs:75-203`(), `core/src/js/post_process.rs:8-190`(), `core/src/js/switch.rs:73-134`()

---

## 3. Traced Variants and Stepper Integration

`JavaScriptBackend` exposes traced execution variants and a step-by-step generator (`core/src/js/backend.rs:13-60`()):

* **`remove_extra_traced`**: Executes `remove_extra_impl` while recording every named pre-processing transform that modifies the source text into a vector of `Step` structures (`core/src/js/backend.rs:18-28`()).
* **`lint_traced`**: Runs the post-processing and linting pass while recording each named cleanup step (`core/src/js/backend.rs:33-44`()).
* **`stepper`**: Initializes a `JsStepper` wrapped inside the engine-agnostic `Stepper` enum, allowing downstream clients to consume transformation steps iteratively (`core/src/js/backend.rs:49-59`()).

Sources: `core/src/js/backend.rs:13-60`()

---

## 4. Pipeline Architecture Diagrams

### Pipeline Data Flow Diagram
The following diagram illustrates how raw JavaScript source is transformed through pre-processing, core reduction, and post-processing linting.

```mermaid
graph TD
    A["RawSource"] --> B["RemoveComment"]
    B --> C["InlineIife"]
    C --> D["ExpandAugmentedAssignment"]
    D --> E["ReduceSequenceExpression"]
    E --> F["SanitizeVarNames"]
    F --> G["UnusedVar / RemoveUnused"]
    G --> H["BracketToMember"]
    H --> I["CoreReductionEngine"]
    I --> J["Linter / CleanImpl"]
    J --> K["CleanedSource"]

    subgraph PreProcessing ["Pre-Processing (remove_extra_impl)"]
        B
        C
        D
        E
        F
        G
        H
    end

    subgraph PostProcessing ["Post-Processing (clean_impl / Linter)"]
        J
    end
```
Sources: `core/src/js/backend.rs:65-191`(), `core/src/js/linter.rs:75-203`()

### Code-Space Bridge Diagram
This diagram links high-level pipeline operations to their underlying Rust struct and function entities in the codebase.

```mermaid
graph TD
    subgraph NaturalSpace ["Pipeline Concepts"]
        N1["Pre-Processing Pipeline"]
        N2["Unused Variable Elimination"]
        N3["Source Reconstruction & Linting"]
        N4["Step-by-Step Debugging"]
    end

    subgraph CodeSpace ["Code Entities"]
        C1["JavaScriptBackend::remove_extra_traced()"]
        C2["UnusedVar & RemoveUnused"]
        C3["Linter::print()"]
        C4["JavaScriptBackend::stepper()"]
    end

    N1 --> C1
    N2 --> C2
    N3 --> C3
    N4 --> C4
```
Sources: `core/src/js/backend.rs:18-59`(), `core/src/js/linter.rs:192-203`(), `core/src/js/post_process.rs:10-40`()

---

# Page: Primitive Evaluation Rules

# Primitive Evaluation Rules

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [core/src/js/integer.rs](core/src/js/integer.rs)
- [core/src/js/string.rs](core/src/js/string.rs)

</details>



The Primitive Evaluation Rules subsystem is responsible for parsing, constant folding, and reducing atomic JavaScript expressions—such as numeric literals, string tokens, boolean values, special constants (`undefined`, `null`, `NaN`, `Infinity`), and `Math` builtins—into concrete internal `JavaScript` value representations. 

As a parent page, this document provides a high-level overview of the primitive evaluation layers. For granular details on implementation specifics, bitwise operations, escaping routines, and comparison logic, refer to the child sections linked below.

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Numeric Literals & BigInt"]
        B["String Literals & Templates"]
        C["Math Builtins & Dispatcher"]
        D["Booleans, Comparators & Specials"]
    end

    subgraph "Code Entity Space"
        E["core/src/js/integer.rs:ParseInt"]
        F["core/src/js/string.rs:ParseString"]
        G["core/src/js/math.rs:MathBuiltins"]
        H["core/src/js/bool.rs"]
    end

    A --> E
    B --> F
    C --> G
    D --> H
```
Sources: `core/src/js/integer.rs:1-30`, `core/src/js/string.rs:1-30`

---

## 3.3.1 Numbers and Arithmetic Overview

Numeric reduction rules parse raw tree tokens into `Raw(Num(_))` or `Raw(BigInt(_))` instances. The engine supports decimal, hexadecimal, octal, and binary integer and floating-point notations, as well as JavaScript `BigInt` constructor calls. Arithmetic binary operations (`AddInt`, `MultDivMod`, `PowInt`, `ShiftInt`, and `BitwiseInt`) enforce strict `to_int32` semantics where applicable.

For deep technical details, implementations of `ParseInt`, `NumberBuiltins`, and arithmetic reduction visitors, see [Numbers and Arithmetic](#3.3.1).

Sources: `core/src/js/integer.rs:1-131`

---

## 3.3.2 Strings and Templates Overview

String literal reduction handles unescaping of control characters, hexadecimal/unicode escape sequences (`\u{...}`, `\x...`), template strings, string concatenation (`Concat`), and explicit `String()` constructor and `new String()` object instantiations. This module also implements helpers targeting complex obfuscation patterns such as JSFuck string constructor chains and `fromCharCode` calls.

For deep technical details on escaping algorithms and string transformations, see [Strings and Templates](#3.3.2).

Sources: `core/src/js/string.rs:1-110`

---

## 3.3.3 Math Builtins Overview

The math subsystem dispatches global `Math` object method calls through a dedicated handler table (`MathBuiltins`). It provides precise numerical evaluations, including custom high-precision summation routines like `sumPrecise` and the `two_sum` algorithm to mitigate floating-point rounding inaccuracies during deobfuscation.

For deep technical details on the method dispatcher and precision algorithms, see [Math Builtins](#3.3.3).

Sources: `core/src/js/string.rs:1-15`

---

## 3.3.4 Booleans, Comparisons and Special Values Overview

Boolean expressions, conditional branches, and comparison operators are evaluated via dedicated modules (`bool.rs`, `comparator.rs`). This layer manages `typeof` operator resolution, special value parsing (`ParseSpecials`, `AddSubSpecials`), forward type propagation, and ternary conditional expression folding.

For deep technical details on comparison logic and special value handling, see [Booleans, Comparisons and Special Values](#3.3.4).

Sources: `core/src/js/integer.rs:61-66`

---

```mermaid
graph LR
    Node["TreeNode"] --> Enter["RuleMut::enter"]
    Enter --> Leave["RuleMut::leave"]
    Leave --> Check{"Match Syntax Kind"}
    Check -->|Number| ParseInt["ParseInt::from_string"]
    Check -->|String| ParseString["unescaped_js_string"]
    Check -->|Math| MathBuiltins["MathBuiltins Dispatcher"]
    ParseInt --> Reduce["Node::reduce(Value)"]
    ParseString --> Reduce
    MathBuiltins --> Reduce
```
Sources: `core/src/js/integer.rs:32-131`, `core/src/js/string.rs:20-110`

---

# Page: Numbers and Arithmetic

# Numbers and Arithmetic

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [core/src/js/integer.rs](core/src/js/integer.rs)

</details>



## Purpose and Scope

This page documents the technical implementation of numeric literal parsing, primitive reduction, arithmetic operations, bitwise manipulation, and 32-bit integer conversion semantics within the JavaScript deobfuscation subsystem. Specifically, it covers the rules and helper functions defined in `core/src/js/integer.rs`, including `ParseInt`, `NumberBuiltins`, `PosNeg`, `AddInt`, `MultDivMod`, `PowInt`, `ShiftInt`, `BitwiseInt`, and `to_int32` semantics.

Sources: `[core/src/js/integer.rs:1-180]()`

---

## Parsing Numeric Literals and Built-ins (`ParseInt`)

The `ParseInt` struct is a mutable rule (`RuleMut`) responsible for visiting tree nodes and reducing numeric literals, `BigInt` expressions, global numeric functions (`parseInt`, `parseFloat`, `Number`), and special numeric identifiers like `Infinity` into concrete `Value` representations (`Raw(Num(_))` or `Raw(BigInt(_))`).

```mermaid
graph TD
    InputNode["NodeMut (number, identifier, call_expression)"] -->|enter/leave hook| ParseIntRule["ParseInt::leave"]
    ParseIntRule --> CheckKind{"View Kind"}
    CheckKind -->|number| HandleNumber["ParseInt::from_string"]
    CheckKind -->|identifier| HandleIdent["Infinity Identifier Check"]
    CheckKind -->|call_expression| HandleCall{"Function Call Name"}
    HandleCall -->|BigInt| BigIntParse["ParseInt::bigint_from_str"]
    HandleCall -->|parseInt/Number| JSParseInt["ParseInt::js_parse_int"]
    HandleCall -->|parseFloat| JSParseFloat["ParseInt::js_parse_float"]
    HandleNumber --> Reducer["node.reduce(Value)"]
    HandleIdent --> Reducer
    BigIntParse --> Reducer
    JSParseInt --> Reducer
    JSParseFloat --> Reducer
```

Sources: `[core/src/js/integer.rs:29-131]()`

### Token Processing and Radix Handling

When parsing numeric string tokens, `ParseInt::from_string` processes various JavaScript literal formats:
- **Hexadecimal (`0x`, `0X`)**: Parsed via `u64::from_str_radix` with radix 16.
- **Octal (`0o`, `0O`, or legacy leading `0`)**: Parsed with radix 8.
- **Binary (`0b`, `0B`)**: Parsed with radix 2.
- **BigInt (`n` suffix)**: Strips the trailing `n` and constructs a `BigInt` value.
- **Underscore Separators (`_`)**: Cleaned from numeric literals unless leading/trailing.
- **Negative Literals**: Handled by detecting a leading minus sign and negating the resulting numeric or BigInt value accordingly.

Sources: `[core/src/js/integer.rs:133-180]()`

---

## Code Entity Mapping for Integer Parsing

To bridge the conceptual operations of numeric evaluation with the codebase entities, the following diagram maps the functional layers in `core/src/js/integer.rs`:

```mermaid
graph TD
    subcode["core/src/js/integer.rs"]
        RuleStruct["ParseInt struct"]
        TraitImpl["impl RuleMut for ParseInt"]
        ParserFn["ParseInt::from_string"]
        BigIntFn["ParseInt::bigint_from_str"]
        ParseIntFn["ParseInt::js_parse_int"]
        ParseFloatFn["ParseInt::js_parse_float"]
    end
    RuleStruct --> TraitImpl
    TraitImpl -->|calls| ParserFn
    TraitImpl -->|calls| BigIntFn
    TraitImpl -->|calls| ParseIntFn
    TraitImpl -->|calls| ParseFloatFn
```

Sources: `[core/src/js/integer.rs:29-180]()`

---

## Arithmetic, Shift, and Bitwise Operations Rules

Beyond literal parsing, the engine evaluates arithmetic and bitwise binary/unary expressions through specialized reduction rules:

- **`PosNeg`**: Handles unary plus (`+`) and negation (`-`) operators on numeric nodes and expressions.
- **`AddInt`**: Evaluates binary addition and subtraction operations (`+`, `-`) when operands are resolved to numeric primitives, respecting floating-point and integer arithmetic rules.
- **`MultDivMod`**: Handles multiplication (`*`), division (`/`), and remainder/modulo (`%`) operations, accounting for division by zero and NaN results.
- **`PowInt`**: Computes exponentiation (`**`) expressions between numeric operands.
- **`ShiftInt`**: Evaluates bitwise shift operations including left shift (`<<`), sign-propagating right shift (`>>`), and zero-fill right shift (`>>>`).
- **`BitwiseInt`**: Manages bitwise AND (`&`), OR (`|`), and XOR (`^`) operations.
- **`NumberBuiltins`**: Dispatches built-in number methods (such as `Number.isInteger`, `Number.isNaN`, `toFixed`, etc.) to their evaluated primitive equivalents.

Sources: `[core/src/js/integer.rs:1-180]()`

---

## Integer Conversions and `to_int32` Semantics

JavaScript bitwise operators and specific numeric functions require operands to be converted to a 32-bit signed integer (`ToInteger32` abstract operation). The engine mirrors these semantics during shift and bitwise evaluations:
1. **Truncation**: Non-integer numbers are truncated towards zero.
2. **Modulo Arithmetic**: The resulting value is modulo $2^{32}$.
3. **Signed Representation**: If the resulting value is greater than or equal to $2^{31}$, it is converted to its negative signed 32-bit integer equivalent by subtracting $2^{32}$.

Sources: `[core/src/js/integer.rs:1-180]()`

---

# Page: Strings and Templates

# Strings and Templates

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [core/src/js/string.rs](core/src/js/string.rs)
- [core/src/js/tests/string_tests.rs](core/src/js/tests/string_tests.rs)
- [core/src/ps/loops.rs](core/src/ps/loops.rs)

</details>



### Purpose and Scope
This page details the JavaScript string parsing, unescaping, concatenation, template string evaluation, and built-in method resolution subsystem within the `minusone` deobfuscation engine. Located in `[core/src/js/string.rs]()`, this subsystem is responsible for transforming raw tree-sitter string nodes, constructor calls (`String(...)` and `new String(...)`), template literals, and obfuscated string operations (such as those found in JSFuck payloads) into normalized, readable string primitives.

---

## 1. String Literal Parsing and Unescaping

The `ParseString` rule intercepts tree nodes during tree traversal (`[core/src/js/string.rs:17-110]()`) to evaluate literal strings, explicit `String()` calls, and `new String()` object instantiations. 

When a node of kind `"string"` is encountered in the `leave` phase, `ParseString` extracts the raw text and passes it to `unescaped_js_string` (`[core/src/js/string.rs:112-177]()`). This function processes escape sequences including standard control characters (`\n`, `\t`, `\r`), hex escapes (`\xHH`), and Unicode escape sequences (`\uHHHH` or `\u{H}`).

```mermaid
graph TD
    A["ParseStringRule"] --> B["NodeViewKindCheck"]
    B -->|"string"| C["unescaped_js_string"]
    B -->|"call_expression"| D["StringConstructorEvaluation"]
    B -->|"new_expression"| E["StringObjectInstantiation"]
    C --> F["NodeReduceRawStr"]
    D --> F
    E --> G["NodeReduceObject"]

    sub:CodeEntities ["Code Entities"]
    sub:CodeEntities --- A
    sub:CodeEntities --- C
    sub:CodeEntities --- F
```
*Figure 1: Natural Language Space to Code Entity Space mapping for `ParseString` and `unescaped_js_string`.*

**Sources:** `[core/src/js/string.rs:1-177]()`

---

## 2. Unescaping Logic and Character Processing

The unescaping engine strips surrounding quotes and iterates through character streams to resolve escaped codepoints. 

| Escape Sequence | Target Handling | Implementation Reference |
| :--- | :--- | :--- |
| `\n`, `\t`, `\r` | Control characters (`\n`, `\t`, `\r`) | `[core/src/js/string.rs:123-125]()` |
| `\b`, `\v`, `\f` | Backspace, vertical tab, form feed | `[core/src/js/string.rs:126-128]()` |
| `\xHH` | 8-bit hex conversion via `u8::from_str_radix` | `[core/src/js/string.rs:163-177]()` |
| `\uHHHH` / `\u{H}` | Unicode scalar value conversion via `u32::from_str_radix` | `[core/src/js/string.rs:132-162]()` |

```mermaid
graph TD
    Input["RawStringLiteral"] --> Check["CharIteratorNext"]
    Check -->|"\\u"| UnicodeParse["ParseHexCodePoint"]
    Check -->|"\\x"| HexParse["ParseByteCodePoint"]
    Check -->|"StandardEscape"| MapChar["MapToControlChar"]
    UnicodeParse --> Push["PushCharToResult"]
    HexParse --> Push
    MapChar --> Push

    sub:CodeEntities ["Code Entities"]
    sub:CodeEntities --- Input
    sub:CodeEntities --- UnicodeParse
    sub:CodeEntities --- HexParse
    sub:CodeEntities --- Push
```
*Figure 2: Sequence processing pipeline inside `unescaped_js_string`.*

**Sources:** `[core/src/js/string.rs:112-177]()`

---

## 3. String Built-ins, Concat, and JSFuck Patterns

In addition to literal parsing, the string subsystem integrates with broader reduction rules like `Concat`, `StringBuiltins`, `FromCharCode`, and `TemplateString` (exercised in test suites such as `[core/src/js/tests/string_tests.rs:21-48]()`). 

- **Concatenation (`Concat`)**: Simplifies binary addition operations involving string operands into single unified string literals (`[core/src/js/tests/string_tests.rs:75-80]()`).
- **Character Access & Substrings**: Normalizes bracket notation or `.charAt()` / `.at()` method lookups against static strings (`[core/src/js/tests/string_tests.rs:83-105]()`).
- **`String.fromCharCode`**: Evaluates numeric character code arguments into concatenated string literals, a core mechanism for deobfuscating character-code-encoded JSFuck strings (`[core/src/js/tests/string_tests.rs:124-135]()`).
- **Template Strings**: Parses template literal nodes and interpolates evaluated expressions.

**Sources:** `[core/src/js/string.rs:1-177]`, `[core/src/js/tests/string_tests.rs:1-182]()`

---

# Page: Math Builtins

# Math Builtins

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [core/Cargo.toml](core/Cargo.toml)
- [core/src/js/math.rs](core/src/js/math.rs)
- [core/src/js/tests/maths_tests.rs](core/src/js/tests/maths_tests.rs)

</details>



## Purpose and Scope

The `MathBuiltins` module (`core/src/js/math.rs`) serves as the core static evaluation engine for built-in JavaScript `Math` object method calls within the `minusone` deobfuscation subsystem. It intercepts tree-sitter `call_expression` nodes, identifies invocations on the global `Math` namespace, looks up the requested method in a centralized handler table, computes the resulting value using Rust's mathematical primitives (including precise summation algorithms), and reduces the abstract syntax tree (AST) node directly into a resolved numerical constant.

Sources: `core/src/js/math.rs:1-155`

---

## 1. Architecture and Dispatcher Pattern

The math evaluation mechanism relies on the `MathBuiltins` rule struct implementing the `RuleMut` trait for the `JavaScript` language. When traversing the AST during the `leave` traversal phase, it detects calls targeting the `Math` object.

### The Handler Table (`MATH_BUILTINS`)

Rather than maintaining complex conditional branching, `minusone` uses a declarative handler table (`MATH_BUILTINS`) mapping string method identifiers to strongly-typed function pointers (`MathBuiltinHandler`).

```rust
type MathBuiltinHandler = fn(&[JavaScript]) -> Option<JavaScript>;
```

Sources: `core/src/js/math.rs:52-91`

The following diagram maps the conceptual math builtins dispatcher to its concrete code entities in the codebase:

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Math Method Call"]
        B["Argument Evaluation"]
        C["Precision Summation"]
    end

    subgraph "Code Entity Space"
        D["core/src/js/math.rs: MathBuiltins::leave"] --> E["core/src/js/math.rs: dispatch_math_builtin"]
        E --> F["core/src/js/math.rs: MATH_BUILTINS"]
        F --> G["core/src/js/math.rs: math_builtin_sum_precise"]
    end

    A --> D
    B --> E
    C --> G

    style D fill:#none,stroke:#333,stroke-width:2px
    style F fill:#none,stroke:#333,stroke-width:2px
```
Sources: `core/src/js/math.rs:52-162`

---

## 2. AST Traversal and Evaluation Flow

The `MathBuiltins` struct implements `RuleMut<'a>` to inspect and mutate tree nodes during AST deobfuscation passes.

```mermaid
graph TD
    Start["Node Leave Phase"] --> CheckKind["Check if node is call_expression"]
    CheckKind -->|Yes| ExtractCallee["Extract callee object & method name"]
    CheckKind -->|No| Skip["Return Ok(())"]
    ExtractCallee --> CheckNamespace["Verify object is identifier 'Math'"]
    CheckNamespace -->|Yes| ExtractArgs["Extract positional arguments"]
    CheckNamespace -->|No| Skip
    ExtractArgs --> Dispatch["dispatch_math_builtin(method, args)"]
    Dispatch --> CheckNaN["Normalize NaN results"]
    CheckNaN --> Reduce["node.reduce(result)"]
    Reduce --> End["Return Ok(())"]

    style Start fill:#none,stroke:#333,stroke-width:2px
    style Dispatch fill:#none,stroke:#333,stroke-width:2px
    style Reduce fill:#none,stroke:#333,stroke-width:2px
```
Sources: `core/src/js/math.rs:107-154`

### Key AST Extraction Steps in `leave`

1. **Kind Validation**: Confirms the current node's grammar kind is `"call_expression"`.
2. **Callee Resolution**: Retrieves the function callee and extracts its object qualifier and method name via `method_name(&callee)`.
3. **Namespace Check**: Ensures the object identifier matches `"Math"`.
4. **Argument Collection**: Gathers positional arguments and extracts their inner `JavaScript` values. If any argument lacks a concrete resolved value, evaluation is deferred.
5. **Dispatch & Reduction**: Calls `dispatch_math_builtin` and invokes `node.reduce(result)` with the computed value.

Sources: `core/src/js/math.rs:107-154`

---

## 3. Supported Builtins and Handlers

The `MATH_BUILTINS` static slice registers over 35 standard ECMAScript Math methods. These handlers fall into several functional categories:

* **Absolute & Sign Functions**: `abs`, `sign` (`math_builtin_abs`, etc.)
* **Trigonometric & Inverse Trigonometric**: `acos`, `acosh`, `asin`, `asinh`, `atan`, `atan2`, `atanh`, `cos`, `cosh`, `sin`, `sinh`, `tan`, `tanh`
* **Exponents & Logarithms**: `exp`, `expm1`, `log`, `log10`, `log1p`, `log2`, `pow`
* **Roots & Powers**: `cbrt`, `sqrt`, `hypot`
* **Rounding & Floating Point Conversions**: `ceil`, `floor`, `round`, `trunc`, `fround`, `f16round` (using the `half` crate for `f16` arithmetic)
* **Min/Max & Bitwise Utilities**: `max`, `min`, `clz32`, `imul`
* **Random Numbers**: `random` (mapped directly to `rand::random::<f64>()`)
* **Precise Arithmetic**: `sumPrecise`

Sources: `core/src/js/math.rs:53-91`, `core/src/js/math.rs:165-235`

---

## 4. Precise Summation (`sumPrecise` and `two_sum`)

For operations requiring high-precision floating-point addition (such as `Math.sumPrecise`), `minusone` implements error-free transformation techniques like `two_sum` to mitigate rounding errors inherent in standard IEEE 754 floating-ations.

```mermaid
graph TD
    A["Math.sumPrecise([x1, x2, ...])"] --> B["math_builtin_sum_precise"]
    B --> C["Iterate over argument array"]
    C --> D["Apply two_sum / Kahan-style accumulation"]
    D --> E["Produce accurate f64 sum"]
    E --> F["Return Raw(Num(sum))"]

    style A fill:#none,stroke:#333,stroke-width:2px
    style D fill:#none,stroke:#333,stroke-width:2px
    style F fill:#none,stroke:#333,stroke-width:2px
```
Sources: `core/src/js/math.rs:87`, `core/src/js/math.rs:157-162`

---

## 5. Testing and Verification

Math builtins are verified against standard ECMAScript behavior via dedicated test suites in `core/src/js/tests/maths_tests.rs`. These tests validate edge cases including empty arguments, `NaN` propagation, negative zero handling, and trigonometric boundaries.

Sources: `core/src/js/tests/maths_tests.rs:1-177`

---

# Page: Booleans, Comparisons and Special Values

# Booleans, Comparisons and Special Values

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [core/src/js/b64.rs](core/src/js/b64.rs)
- [core/src/js/bool.rs](core/src/js/bool.rs)
- [core/src/js/comparator.rs](core/src/js/comparator.rs)
- [core/src/js/forward.rs](core/src/js/forward.rs)
- [core/src/js/specials.rs](core/src/js/specials.rs)
- [core/src/js/ternary.rs](core/src/js/ternary.rs)

</details>



## Purpose and Scope

This section documents the sub-rules and engines responsible for handling boolean logic, equality comparisons, special JavaScript values (`undefined`, `NaN`, `null`), expression forwarding, and ternary conditional resolution within the `minusone` JavaScript deobfuscation engine. These rules are implemented across `bool.rs`, `comparator.rs`, `specials.rs`, `forward.rs`, and `ternary.rs` under `core/src/js/`.

Sources: [core/src/js/bool.rs:1-15](), [core/src/js/comparator.rs:1-20](), [core/src/js/specials.rs:1-15](), [core/src/js/forward.rs:1-10](), [core/src/js/ternary.rs:1-10]()

---

## Boolean Evaluation (`bool.rs`)

The boolean subsystem provides rule implementations that parse boolean literals, compute logical unary/binary expressions, and handle arithmetic conversions involving boolean types.

* **`ParseBool`**: Identifies tree nodes matching `"true"` or `"false"` and reduces them to `Raw(Bool(bool))` [core/src/js/bool.rs:13-41]().
* **`NotBool`**: Evaluates unary `!` expressions when the operand contains a known JavaScript data value, negating its boolean representation [core/src/js/bool.rs:43-95]().
* **`BoolAlgebra`**: Computes logical short-circuiting operations for `&&` and `||` binary expressions [core/src/js/bool.rs:97-155]().
* **`AddBool`**: Handles mixed arithmetic operations (`+`) involving booleans, numbers, and arrays, coercing booleans to integers (`true` = 1, `false` = 0) [core/src/js/bool.rs:157-215]().

```mermaid
graph TD
    subcode["Tree Node Evaluation Space"]
    Node[""binary_expression / unary_expression""] --> ParseBool[""core/src/js/bool.rs: ParseBool""]
    Node --> NotBool[""core/src/js/bool.rs: NotBool""]
    Node --> BoolAlgebra[""core/src/js/bool.rs: BoolAlgebra""]
    Node --> AddBool[""core/src/js/bool.rs: AddBool""]
    ParseBool --> RedBool[""JavaScript::Raw(Value::Bool)""]
    NotBool --> RedBool
    BoolAlgebra --> RedBool
    AddBool --> RedNum[""JavaScript::Raw(Value::Num)""]
```

Sources: [core/src/js/bool.rs:1-240]()

---

## Comparison and Equality (`comparator.rs`)

Comparison rules resolve strict and loose equality operators, enforcing JavaScript type coercion rules when required.

* **`StrictEq`**: Evaluates `===` and `!==` binary expressions without type coercion. Distinct types immediately yield `false` for `===` [core/src/js/comparator.rs:13-76]().
* **`LooseEq`**: Evaluates `==` and `!=` binary expressions by delegating to the `loose_eq` helper function [core/src/js/comparator.rs:78-148]().
* **`loose_eq`**: Implements JavaScript Abstract Equality Comparison rules [core/src/js/comparator.rs:150-203]():
  * Same-type comparisons return direct equality.
  * `Null` and `Undefined` compare equal to each other.
  * `NaN` compared to anything returns `false`.
  * Booleans are coerced to numbers (`true` -> `1.0`, `false` -> `0.0`).
  * Arrays are flattened to strings via `flatten_array` before comparison.

| Left Operand Type | Right Operand Type | Coercion / Resolution Rule |
| :--- | :--- | :--- |
| `Raw(Bool(_))` | `other` | Coerced to `Raw(Num(_))` (1.0 or 0.0) and retried [core/src/js/comparator.rs:167-174]() |
| `Raw(Str(_))` | `Raw(Num(_))` | String parsed via `js_str_to_num` and compared numerically [core/src/js/comparator.rs:177-178]() |
| `Array(_)` | `other` | Array flattened via `flatten_array` into a string and retried [core/src/js/comparator.rs:189-196]() |
| `NaN` | `any` | Returns `Some(false)` [core/src/js/comparator.rs:164-164]() |
| `Undefined` | `Null` | Returns `Some(true)` [core/src/js/comparator.rs:159-161]() |

Sources: [core/src/js/comparator.rs:1-440]()

---

## Special Values and Coercions (`specials.rs`)

Special JavaScript primitives such as `undefined`, `NaN`, and `null` are parsed and manipulated through specialized rules.

* **`ParseSpecials`**: Recognizes `undefined`, `NaN`, and `null` keywords or identifiers with no bound data, reducing them to their respective `JavaScript` storage variants [core/src/js/specials.rs:11-65]().
* **`AddSubSpecials`**: Evaluates binary `+` expressions where operands include empty or populated arrays combined with `Undefined` or `NaN` (frequently observed in JSFuck deobfuscation patterns) [core/src/js/specials.rs:67-188]().

```mermaid
graph TD
    subcode["Special Value Pipeline"]
    AST[""Tree AST Node""] --> ParseSpecials[""core/src/js/specials.rs: ParseSpecials""]
    ParseSpecials --> Variants[""Undefined, NaN, Null Variants""]
    Variants --> AddSubSpecials[""core/src/js/specials.rs: AddSubSpecials""]
    AddSubSpecials --> Flatten[""flatten_array / Raw(Str)""]
```

Sources: [core/src/js/specials.rs:1-233]()

---

## Forward Propagation (`forward.rs`)

The `Forward` rule propagates inferred types through transparent wrapper structures such as parentheses and sequence expressions.

* **Parenthesized Expressions**: Extracts inner data from `parenthesized_expression` nodes when present and promotes it to the parent node [core/src/js/forward.rs:39-43]().
* **Sequence Expressions**: Evaluates comma-separated expressions (`sequence_expression`), verifying that leading expressions satisfy `Forward::is_safe_to_discard` (e.g., literals, `Undefined`, `Null`, `NaN`), and forwards the final expression's data [core/src/js/forward.rs:44-55]().

Sources: [core/src/js/forward.rs:1-64]()

---

## Ternary Conditional Expressions (`ternary.rs`)

Conditional ternary expressions are reduced when the test condition can be statically evaluated.

* **`Ternary`**: Inspects `ternary_expression` nodes containing a condition, `?`, consequence, `:`, and alternative [core/src/js/ternary.rs:26-89]().
* Evaluates `condition.as_bool()` to select either the consequence or alternative branch, reducing the AST node to the resolved branch's data [core/src/js/ternary.rs:70-83]().

Sources: [core/src/js/ternary.rs:1-90]()

---

# Page: Composite Data Structures

# Composite Data Structures

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [core/src/js/array.rs](core/src/js/array.rs)
- [core/src/js/globals.rs](core/src/js/globals.rs)
- [core/src/js/iterator.rs](core/src/js/iterator.rs)
- [core/src/js/objects/object.rs](core/src/js/objects/object.rs)

</details>



The purpose of this section is to provide a high-level overview of how `minusone` evaluates, parses, and manages composite data structures—specifically arrays, objects, iterators, and global namespaces—within the JavaScript deobfuscation subsystem. Composite structures are mapped directly to corresponding variants in the `JavaScript` value enumeration, enabling static reduction, method resolution, and scope injection during deobfuscation passes.

Sources: [core/src/js/array.rs:1-12], [core/src/js/objects/object.rs:1-15], [core/src/js/globals.rs:1-5], [core/src/js/iterator.rs:1-10]()

---

## 3.4.1 Arrays

Arrays in `minusone` are parsed from syntax tree nodes via `ParseArray`, which handles both array literals (`[...]`) and constructor invocations such as `Array(...)` or `new Array(...)` [core/src/js/array.rs:14-126](). Once parsed into the internal `Array(_)` value format, array instances support a broad registry of standard JavaScript built-in methods (such as `at`, `concat`, `flat`, `join`, `slice`, and `values`) dispatched via `ARRAY_BUILTINS` [core/src/js/array.rs:157-181](). Complex transformations, flattening behaviors, and JSFuck array coercions are handled by specialized helper routines.

For deep technical details, implementation specifics, and edge cases, see [Arrays](#3.4.1).

Sources: [core/src/js/array.rs:14-126], [core/src/js/array.rs:157-181]()

---

## 3.4.2 Objects, Objectify and Iterators

Objects and iterators manage key-value mappings and sequential data access. Object literals are parsed by `ParseObject` into `Object(_)` types featuring `IndexMap` storage [core/src/js/objects/object.rs:15-94](), while `ObjectField` provides field resolution and redefinition tracking across scopes [core/src/js/objects/object.rs:120-122](). Dynamic object synthesis is managed by `objectify.rs`. 

Additionally, iteration over composite elements is driven by `IteratorBuiltins` in `iterator.rs` [core/src/js/iterator.rs:15-78](), and built-in global objects (such as `Math`, `Number`, `String`, and `RegExp`) are populated into evaluation scopes using `inject_js_globals` [core/src/js/globals.rs:72-76]().

For deep technical details, see [Objects, Objectify and Iterators](#3.4.2).

Sources: [core/src/js/objects/object.rs:15-94], [core/src/js/objects/object.rs:120-122], [core/src/js/iterator.rs:15-78], [core/src/js/globals.rs:72-76]()

---

## Architecture and Mapping Diagrams

### Composite Data Structure Subsystems (Code Entity Mapping)
The following diagram maps the logical responsibilities of composite data structures to their concrete code entities within `core/src/js`.

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Array Literals & Constructors"] --> B["ParseArray"]
        C["Object Literals & Field Access"] --> D["ParseObject & ObjectField"]
        E["Iterators & .next() Calls"] --> F["IteratorBuiltins"]
        G["Global Built-in Namespaces"] --> H["inject_js_globals"]
    end

    subgraph "Code Entity Space"
        B --> I["core/src/js/array.rs"]
        D --> J["core/src/js/objects/object.rs"]
        F --> K["core/src/js/iterator.rs"]
        H --> L["core/src/js/globals.rs"]
    end
```
Sources: [core/src/js/array.rs:14-126], [core/src/js/objects/object.rs:15-94], [core/src/js/iterator.rs:15-78], [core/src/js/globals.rs:72-76]()

### Evaluation and Dispatch Flow
This diagram illustrates how syntax tree nodes are intercepted by rule processors and routed to specific composite handlers.

```mermaid
graph TD
    Node[NodeMut] -->|Tree Traversal| RuleCheck{Rule Match?}
    RuleCheck -->|array / call_expression| ParseArray["ParseArray::leave()"]
    RuleCheck -->|object node| ParseObject["ParseObject::leave()"]
    RuleCheck -->|member expression| ObjectField["ObjectField Member Access"]
    RuleCheck -->|iterator next| IteratorBuiltins["IteratorBuiltins::leave()"]
    
    ParseArray --> ArrayReduce["Reduce to Array(_)"]
    ParseObject --> ObjectReduce["Reduce to Object(_)"]
    ObjectField --> ScopeQuery["ScopeManager Query"]
    IteratorBuiltins --> IteratorDispatch["dispatch_iterator_builtin()"]
```
Sources: [core/src/js/array.rs:64-126], [core/src/js/objects/object.rs:43-94], [core/src/js/objects/object.rs:130-158], [core/src/js/iterator.rs:18-78]()

---

# Page: Arrays

# Arrays

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [core/src/js/array.rs](core/src/js/array.rs)
- [core/src/js/tests/array_tests.rs](core/src/js/tests/array_tests.rs)

</details>



## Purpose and Scope

This section covers the composite data structure implementation for arrays within the JavaScript deobfuscation engine at `core/src/js/array.rs`. The subsystem is responsible for parsing array literals and constructor calls, executing array arithmetic and JSFuck coercions (`CombineArrays`, `ArrayPlusMinus`), performing indexed element lookups (`GetArrayElement`), and dispatching standard array prototype builtins (`ArrayBuiltins`). 

Sources: `core/src/js/array.rs:1-181`, `core/src/js/tests/array_tests.rs:1-77`

---

## Array Parsing and Representation (`ParseArray`)

The `ParseArray` rule inspects tree nodes matching `array`, `call_expression`, and `new_expression` constructs. When encountering an array literal or an explicit `Array(...)` invocation, it evaluates the elements and converts the syntax tree node into a structured `JavaScript::Array(Vec<JavaScript>)` value.

```mermaid
graph TD
    NodeMatch["NodeMatch: array / call_expression"] --> ParseRule["ParseArray::leave"]
    ParseRule --> CheckKind{"view.kind()"}
    CheckKind -->|array| ParseLiteral["Parse elements, insert Undefined for gaps"]
    CheckKind -->|call_expression| ParseCall["parse_array_call() for 'Array'"]
    ParseLiteral --> ReduceNode["node.reduce(JavaScript::Array(js))"]
    ParseCall --> ReduceNode
```
Sources: `core/src/js/array.rs:14-126`

For array literals, the parser iterates through child tokens. Comma separators without an intermediate value trigger the insertion of `JavaScript::Undefined` to correctly preserve sparse array semantics. For `new Array(...)` or `Array(...)` calls, argument expressions are extracted and converted into the internal vector representation.

Sources: `core/src/js/array.rs:14-62`, `core/src/js/tests/array_tests.rs:85-94`

---

## Array Arithmetic, Combination, and Coercion

Binary and unary operations involving arrays are handled by rule integrations such as `CombineArrays` and `ArrayPlusMinus`. These components implement JavaScript type coercions where arrays are converted to primitive strings or numbers during arithmetic operations.

```mermaid
graph TD
    Expr["Binary/Unary Expression Node"] --> CombineRule["CombineArrays / ArrayPlusMinus"]
    CombineRule --> Flatten["flatten_array(arr, sep)"]
    Flatten --> StrCoerce["JavaScript::Raw(Str(...))"]
    CombineRule --> NumCoerce["Numeric coercion (+ / -)"]
    NumCoerce --> ParseResult["JavaScript::Num(...)"]
```
Sources: `core/src/js/tests/array_tests.rs:50-72`

- `CombineArrays` handles additions involving arrays (e.g., `[0, 1, 7] + [3, [7, '2', [88]]]`), flattening nested structures into comma-separated strings or concatenated lists.
- `ArrayPlusMinus` evaluates unary plus or minus operators on arrays (e.g., `+[['455']]` or `[8] - 1`), converting them through intermediate string representations to numeric values or `NaN`.

Sources: `core/src/js/tests/array_tests.rs:50-72`

---

## Element Access and Lookup (`GetArrayElement`)

Element retrieval from arrays is managed by `GetArrayElement`, which resolves subscript and bracket expressions targeting array literals or variables holding arrays. This rule handles multi-dimensional lookups (e.g., `([1, [2, '3'], 4][1])[0]`) and sparse indexing where accessing out-of-bounds or empty slots yields `undefined`.

Sources: `core/src/js/tests/array_tests.rs:58-94`

---

## Array Builtins Dispatcher (`ArrayBuiltins`)

Method calls on arrays are resolved via `ARRAY_BUILTINS`, a centralized dispatch table mapping standard prototype method names to Rust handler functions (`ArrayBuiltinHandler`).

```mermaid
graph TD
    MethodCall["Method Call Node: member_expression"] --> ExtractMethod["property_name() & property_object()"]
    ExtractMethod --> Lookup{"is_array_builtin(method)"}
    Lookup -->|Yes| Dispatch["ARRAY_BUILTINS dispatch table"]
    Lookup -->|No| Fallback["Ignore / Unchanged"]
    Dispatch --> Handlers["array_builtin_at / concat / slice / toString / etc."]
    Handlers --> Reducer["node.reduce(...)"]
```
Sources: `core/src/js/array.rs:128-211`

Supported built-in methods include:
- Access and Mutation: `at`, `slice`, `concat`, `fill`, `copyWithin`, `flat`
- Searching and Verification: `includes`, `indexOf`, `lastIndexOf`
- Iteration and Conversion: `entries`, `values`, `toString`, `toReversed`, `toSorted`

Mutating methods such as `pop`, `push`, `shift`, `unshift`, `reverse`, and `sort` are recognized in the definition table but left unimplemented or restricted to avoid side-effect assumptions on variable bindings.

Sources: `core/src/js/array.rs:128-181`, `core/src/js/tests/array_tests.rs:102-205`

---

## JSFuck Array Coercions

The combination of `ParseArray`, `GetArrayElement`, and string/special evaluation rules enables the deobfuscation of JSFuck constructs. Expressions like `[][[]]+[]` construct empty arrays, perform implicit string conversion via array lookup on undefined indices, and extract individual characters (e.g., resulting in `'n'` for `([][[]]+[])[1]`).

Sources: `core/src/js/tests/array_tests.rs:75-77`

---

# Page: Objects, Objectify and Iterators

# Objects, Objectify and Iterators

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [core/src/js/globals.rs](core/src/js/globals.rs)
- [core/src/js/iterator.rs](core/src/js/iterator.rs)
- [core/src/js/objects/object.rs](core/src/js/objects/object.rs)
- [core/src/js/objects/objectify.rs](core/src/js/objects/objectify.rs)
- [core/src/js/tests/object_tests.rs](core/src/js/tests/object_tests.rs)

</details>



## Purpose and Scope

This page documents the composite data structures and built-in wrappers within the JavaScript deobfuscation engine (`core/src/js`). Specifically, it covers object literal parsing and field resolution (`object.rs`), dynamic object synthesis and property/method injection (`objectify.rs`), JavaScript iterators and iterator method dispatch (`iterator.rs`), and the injection of standard global objects (`globals.rs`).

Sources: [core/src/js/objects/object.rs:1-122](), [core/src/js/objects/objectify.rs:1-180](), [core/src/js/iterator.rs:1-129](), [core/src/js/globals.rs:1-76]()

---

## Object Parsing and Field Resolution (`object.rs`)

The `ParseObject` struct implements the `RuleMut` trait to transform tree-sitter `object` nodes into internal `JavaScript::Object` variants containing an `IndexMap<String, JavaScript>` [core/src/js/objects/object.rs:15-94]().

```mermaid
graph TD
    A["NodeMut"] --> B["ParseObject.leave"]
    B --> C["NodeKind: object"]
    C --> D["IterateChildPairs"]
    D --> E["key_from_node"]
    E --> F["InsertIntoIndexMap"]
    F --> G["node.reduce(JavaScript::Object)"]

    style A fill:none,stroke:#000,stroke-width:1px
    style G fill:none,stroke:#000,stroke-width:1px
```
Sources: [core/src/js/objects/object.rs:15-94]()

During the `leave` hook, `ParseObject` traverses child nodes of kind `pair`, extracts keys via `key_from_node` (supporting strings, numbers, booleans, and identifiers), and resolves values either from node data or function extraction helpers [core/src/js/objects/object.rs:54-93]().

`ObjectField` acts as a field manager for objects, enabling the engine to resolve member expressions (`member_expression`, `subscript_expression`) and track object state modifications across scopes using a `ScopeManager<JavaScript>` [core/src/js/objects/object.rs:120-158]().

Sources: [core/src/js/objects/object.rs:15-158]()

---

## Objectification and Type Coercion (`objectify.rs`)

JavaScript allows property and method access on primitives (e.g., strings, numbers, arrays) via implicit boxing. The engine handles this through `as_object`, which converts any `JavaScript` value into a synthesized `JavaScript::Object` with native properties and built-in methods [core/src/js/objects/objectify.rs:104-180]().

```mermaid
graph TD
    A["as_object(value: &JavaScript)"] --> B{"Value Type"}
    B -->|Object| C["Return Cloned Map & Inject Object Constructor"]
    B -->|Primitive / Array / Function| D["Initialize IndexMap with constructor_name"]
    D -->|String| E["string_builtins(s)"]
    D -->|Array| F["array_builtins(arr)"]
    D -->|Function| G["Extract function name"]
    E & F & G --> H["Build JavaScript::Object"]

    style A fill:none,stroke:#000,stroke-width:1px
    style H fill:none,stroke:#000,stroke-width:1px
```
Sources: [core/src/js/objects/objectify.rs:22-180]()

The `constructor_name` function determines the runtime type string for unboxed values (e.g., `NaN` and `Num` map to `"Number"`, `Bytes` and `Str` map to `"String"`, `Array` maps to `"Array"`) [core/src/js/objects/objectify.rs:22-43](). `string_builtins` populates string object prototypes with standard methods like `valueOf`, length, and HTML-wrapper functions (`big`, `bold`, `fontcolor`, etc.) [core/src/js/objects/objectify.rs:45-90]().

Sources: [core/src/js/objects/objectify.rs:22-180]()

---

## Iterators (`iterator.rs`)

The iterator subsystem evaluates iterator built-in methods on `JavaScript::Iterator` instances [core/src/js/iterator.rs:15-78](). The `IteratorBuiltins` rule targets `call_expression` nodes where the callee is a method on an iterator [core/src/js/iterator.rs:34-48]().

```mermaid
graph TD
    A["IteratorBuiltins.leave"] --> B["IdentifyCallExpression"]
    B --> C["ExtractMethodAndObject"]
    C --> D{"Is Iterator?"}
    D -->|Yes| E["dispatch_iterator_builtin"]
    E --> F["iterator_builtin_next"]
    F --> G["Return Object value/done pair"]
    G --> H["node.reduce(result)"]

    style A fill:none,stroke:#000,stroke-width:1px
    style H fill:none,stroke:#000,stroke-width:1px
```
Sources: [core/src/js/iterator.rs:18-78]()

The primary handler `iterator_builtin_next` processes `.next()` calls on `IteratorKind::Values` or `IteratorKind::Entries`, returning an object containing `value` and `done` properties [core/src/js/iterator.rs:91-129]().

Sources: [core/src/js/iterator.rs:11-129]()

---

## Global Objects (`globals.rs`)

The globals module initializes standard JavaScript constructor and utility objects (`Number`, `Math`, `String`, `RegExp`) with their built-in static properties and constants (e.g., `Number.MAX_VALUE`, `Math.PI`, `Number.EPSILON`) [core/src/js/globals.rs:9-70]().

```mermaid
graph TD
    A["inject_js_globals"] --> B["js_global_objects"]
    B --> C["number_obj"]
    B --> D["math_obj"]
    B --> E["string_obj"]
    B --> F["regexp_obj"]
    C & D & E & F --> G["scope.assign(name, value, ongoing_transaction)"]

    style A fill:none,stroke:#000,stroke-width:1px
    style G fill:none,stroke:#000,stroke-width:1px
```
Sources: [core/src/js/globals.rs:9-76]()

`inject_js_globals` inserts these global bindings into the current variable scope during engine initialization or scope entry transactions [core/src/js/globals.rs:72-76]().

Sources: [core/src/js/globals.rs:9-76]()

---

# Page: Control Flow, Variables and Functions

# Control Flow, Variables and Functions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [core/src/js/functions/fncall.rs](core/src/js/functions/fncall.rs)
- [core/src/js/loop.rs](core/src/js/loop.rs)
- [core/src/js/strategy.rs](core/src/js/strategy.rs)
- [core/src/js/subprogram.rs](core/src/js/subprogram.rs)
- [core/src/js/tests/fncall_tests.rs](core/src/js/tests/fncall_tests.rs)
- [core/src/js/var.rs](core/src/js/var.rs)
- [core/src/scope.rs](core/src/scope.rs)

</details>



This page provides a high-level overview of how `minusone` tracks variable lifecycles, simulates control flow constructs (such as loops and conditional branches), and resolves function calls during JavaScript deobfuscation. 

For detailed technical explanations, implementation specifics, and edge cases, please refer to the child pages:
- [Variable Propagation and Loop Simulation](#3.5.1)
- [Function Calls, eval and Sub-programs](#3.5.2)

---

## 1. Variable Propagation and Scoping

Variable tracking and state propagation are handled by the `Var` rule in conjunction with `ScopeManager`. The engine models JavaScript variable scoping rules (`var`, `let`, `const`) [core/src/js/var.rs:16-25]() and tracks assignments across block and function boundaries [core/src/scope.rs:123-172]().

When traversing the syntax tree, `Var` intercepts scope entry and exit points. Depending on branch predictability determined by `JavaScriptStrategy` [core/src/js/strategy.rs:13-93](), assignments inside conditional blocks are either propagated forward (when branches are `Predictable`) or treated as volatile and forgotten (when branches are `Unpredictable`).

```mermaid
graph TD
    A["Node Traversal"] --> B["JavaScriptStrategy.control"]
    B --> C{{"BranchFlow"}}
    C -->|Predictable| D["ScopeManager.enter/assign"]
    C -->|Unpredictable| E["Scope.forget / Transaction"]
    D --> F["Var Propagation"]
    E --> F

    sub: "Code Entities"
    style A fill:none,stroke:#000
    style B fill:none,stroke:#000
    style D fill:none,stroke:#000
    style E fill:none,stroke:#000
    style F fill:none,stroke:#000
```

For detailed information on scoping rules, transaction management, and branch handling, see [Variable Propagation and Loop Simulation](#3.5.1).

Sources: `core/src/js/var.rs:1-50`, `core/src/scope.rs:123-202`, `core/src/js/strategy.rs:1-93`

---

## 2. Loop Simulation and Composite Control Flow

To deobfuscate scripts that rely heavily on iteration or array transformations (common in JSFuck and compressed payloads), `minusone` simulates loops and higher-order functions statically. 

The `ArrayMapFilter` rule evaluates deterministic `Array.prototype.map` and `Array.prototype.filter` calls on array literals by executing callback functions inside isolated sub-programs [core/src/js/loop.rs:49-75](). Similarly, bounded `for` loops and switches are unrolled or simulated when loop invariants and boundary conditions can be fully determined.

```mermaid
graph TD
    A["ArrayMapFilter"] --> B["Array Literal Input"]
    A --> C["Callback Parsing"]
    C --> D["build_and_reduce Sub-program"]
    D --> E["Evaluated Array Result"]

    sub: "Code Entities"
    style A fill:none,stroke:#000
    style B fill:none,stroke:#000
    style C fill:none,stroke:#000
    style D fill:none,stroke:#000
    style E fill:none,stroke:#000
```

For details on loop invariants, array map/filter simulation limits, and switch statement handling, see [Variable Propagation and Loop Simulation](#3.5.1).

Sources: `core/src/js/loop.rs:49-198`, `core/src/js/subprogram.rs:54-100`

---

## 3. Function Resolution and Sub-programs

Function call resolution is managed by the `FnCall` rule [core/src/js/functions/fncall.rs:39-50](). It inspects function declarations, tracks `FunctionShape` signatures (parameters and body sources), and resolves function invocations where return values are constant or deterministically dependent on arguments [core/src/js/tests/fncall_tests.rs:37-100].

When evaluating complex or nested function calls, `minusone` spawns isolated sub-programs using `build_and_reduce` [core/src/js/subprogram.rs:91-99](). Context is shared across sub-program boundaries via thread-local `SEED` channels [core/src/js/subprogram.rs:101-134], while depth guards (`MAX_FNCALL_DEPTH`, `MAX_MAP_FILTER_DEPTH`, `MAX_FOR_DEPTH`) prevent infinite recursion [core/src/js/subprogram.rs:54-65].

```mermaid
graph TD
    A["FnCall.enter"] --> B["Check FunctionShape"]
    B --> C["with_seed / inject_seed"]
    C --> D["build_and_reduce Sub-program"]
    D --> E["capture_seed_result"]
    E --> F["Node Reduction"]

    sub: "Code Entities"
    style A fill:none,stroke:#000
    style B fill:none,stroke:#000
    style C fill:none,stroke:#000
    style D fill:none,stroke:#000
    style E fill:none,stroke:#000
    style F fill:none,stroke:#000
```

For details on resolution tiers, `FunctionShape`, the `SEED` channel, and depth safety guards, see [Function Calls, eval and Sub-programs](#3.5.2).

Sources: `core/src/js/functions/fncall.rs:39-184`, `core/src/js/subprogram.rs:1-150`

---

# Page: Variable Propagation and Loop Simulation

# Variable Propagation and Loop Simulation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [core/src/js/loop.rs](core/src/js/loop.rs)
- [core/src/js/strategy.rs](core/src/js/strategy.rs)
- [core/src/js/tests/loop_tests.rs](core/src/js/tests/loop_tests.rs)
- [core/src/js/tests/var_tests.rs](core/src/js/tests/var_tests.rs)
- [core/src/js/var.rs](core/src/js/var.rs)
- [core/src/scope.rs](core/src/scope.rs)

</details>



## Purpose and Scope

This page details section 3.5.1 of the `minusone` engine, covering variable state tracking, scope lifecycle management, branch predictability analysis, and the simulation of loops and higher-order array methods (`Array.prototype.map` and `Array.prototype.filter`). The subsystem bridges syntactic tree nodes with evaluated semantic values, allowing the engine to unroll obfuscated loops and resolve variable lookups across control flow boundaries.

Sources: [core/src/js/var.rs:16-50](), [core/src/scope.rs:3-125](), [core/src/js/strategy.rs:10-14](), [core/src/js/loop.rs:49-75]()

---

## 1. Variable Management and the `Var` Rule (`Var`)

The `Var` struct acts as the primary variable manager for JavaScript deobfuscation [core/src/js/var.rs:48-50](). It implements the `RuleMut` trait [core/src/js/var.rs:166-173]() to intercept node traversals and track static variable assignments, supporting standard JavaScript scoping rules (`var`, `let`, `const`) [core/src/js/var.rs:16-25]().

During AST traversal, `Var::enter` handles node-specific initialization:
- **`program` nodes**: Resets the `ScopeManager`, injects global JavaScript objects via `inject_js_globals`, clears loop simulation results, and seeds external variables [core/src/js/var.rs:176-187]().
- **Variable Declarations & Assignments**: Identifies write targets through `is_assignment_write_target` [core/src/js/var.rs:71-86]() and updates scope bindings accordingly. When assignments occur in unpredictable branches, variables are forgotten or marked unresolvable to prevent incorrect data flow propagation [core/src/js/var.rs:88-116]().

```mermaid
graph TD
    Start["Var::enter"] --> CheckKind{"node.kind()"}
    CheckKind -->|program| ResetScope["ScopeManager::reset & inject_js_globals"]
    CheckKind -->|variable_declarator| BindVar["ScopeManager::current_mut().assign()"]
    CheckKind -->|assignment_expression| TrackWrite["forget_assigned_var & update scope"]
    CheckKind -->|identifier| PropagateVal["Retrieve value from scope"]

    Sources: [core/src/js/var.rs:48-187]()
```

Sources: [core/src/js/var.rs:16-187]()

---

## 2. Scope Entry/Exit and Transaction Semantics

Scope handling is governed by `ScopeManager<T>`, `Scope<T>`, and `Variable<T>` located in `core/src/scope.rs`. 

- **`Variable<T>`**: Encapsulates an `inferred_type` (e.g., `JavaScript` value), a usage flag (`used`), and a locality flag (`local`) [core/src/scope.rs:3-18]().
- **`Scope<T>`**: Maintains two collections of variables: `vars` (committed variables) and `pending` (variables modified during an ongoing transaction or speculative branch) [core/src/scope.rs:20-33]().
- **Transactions & Branching**: When a speculative or transactional block is active (`ongoing_transaction`), writes target `pending` instead of `vars` [core/src/scope.rs:47-65](). 
- **Scope Exit (`leave` vs `leave_function`)**:
  - `ScopeManager::leave()` pops the current scope and merges non-local `pending` and `vars` updates back into the parent scope [core/src/scope.rs:136-165]().
  - `ScopeManager::leave_function()` pops the scope entirely without merging any inner bindings back into the parent, enforcing function boundary isolation [core/src/scope.rs:167-171]().

```mermaid
graph TD
    SM["ScopeManager"] -->|enter()| PushScope["Push cloned Scope with local=false"]
    SM -->|leave()| PopScope["Pop Scope and merge non-local pending/vars"]
    SM -->|leave_function()| DropScope["Pop Scope without merging bindings"]
    
    SubScope["Scope<T>"] --> Vars["vars: HashMap<String, Variable<T>>"]
    SubScope --> Pending["pending: HashMap<String, Variable<T>>"]

    Sources: [core/src/scope.rs:20-171]()
```

Sources: [core/src/scope.rs:3-171](), [core/src/js/var.rs:48-50]()

---

## 3. Predictable vs Unpredictable Branches

The engine uses `JavaScriptStrategy` implementing the `Strategy<JavaScript>` trait to control AST traversal based on branch predictability [core/src/js/strategy.rs:10-14]().

- **Predictable Branches**: If a conditional statement (such as an `if` statement) has a statically evaluated boolean condition (e.g., `true` or `false`), the strategy returns `Continue(Predictable)` for the taken branch and prunes the untaken branch using `Break` [core/src/js/strategy.rs:31-57]().
- **Unpredictable Branches**: If the condition cannot be statically resolved, both branches are traversed with `Continue(Unpredictable)`, causing variable propagation to treat assignments within these branches as potentially mutating or volatile [core/src/js/strategy.rs:37-43]().
- **Function Bodies**: Function declarations and arrow function bodies are treated as `Predictable` child blocks [core/src/js/strategy.rs:65-70]().

```mermaid
graph TD
    Strat["JavaScriptStrategy::control"] --> CheckNode{"Node Kind & Parent"}
    CheckNode -->|if_statement condition == true| Pred["Continue(Predictable)"]
    CheckNode -->|if_statement condition == false| Unpred["Break / Skip Branch"]
    CheckNode -->|unknown condition| UnpredictableFlow["Continue(Unpredictable)"]
    CheckNode -->|function body| FuncPred["Continue(Predictable)"]

    Sources: [core/src/js/strategy.rs:13-92]()
```

Sources: [core/src/js/strategy.rs:10-92]()

---

## 4. Loop and Higher-Order Function Simulation (`ArrayMapFilter`)

To deobfuscate compressed or obfuscated array transformations, `ArrayMapFilter` simulates `Array.prototype.map` and `Array.prototype.filter` calls on array literals [core/src/js/loop.rs:49-75]().

### Callback Resolution and Evaluation
`ArrayMapFilter` inspects the callback argument of `.map()` or `.filter()` calls:
1. Extracts callback parameters and body source (arrow functions or regular function expressions) [core/src/js/loop.rs:86-149]().
2. Collects free variable bindings referenced inside the closure from outer scopes [core/src/js/loop.rs:151-174]().
3. Dynamically builds a sub-program executing the closure for each element of the source array using `build_javascript_tree` [core/src/js/loop.rs:177-198]().
4. Native conversions (`Number`, `String`) are handled directly without sub-program execution [core/src/js/loop.rs:31-47]().

```mermaid
graph TD
    MapCall["ArrayMapFilter::evaluate"] --> ParseCb["Extract Callback Parameters & Body"]
    ParseCb --> CollectFree["Collect Free Variable Bindings"]
    CollectFree --> EvalLoop["Iterate over Array Elements"]
    EvalLoop --> SubProg["Build and Reduce Sub-Program per Element"]
    SubProg --> ResultArray["Produce Deobfuscated Array Literal"]

    Sources: [core/src/js/loop.rs:73-198]()
```

Sources: [core/src/js/loop.rs:1-198](), [core/src/js/tests/loop_tests.rs:15-221]()

---

# Page: Function Calls, eval and Sub-programs

# Function Calls, eval and Sub-programs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [core/src/js/functions/fncall.rs](core/src/js/functions/fncall.rs)
- [core/src/js/functions/function.rs](core/src/js/functions/function.rs)
- [core/src/js/subprogram.rs](core/src/js/subprogram.rs)
- [core/src/js/tests/fncall_tests.rs](core/src/js/tests/fncall_tests.rs)
- [core/src/js/tests/function_tests.rs](core/src/js/tests/function_tests.rs)
- [samples/jsfuck_payload.obf.js](samples/jsfuck_payload.obf.js)
- [samples/jsfuck_payload.src.js](samples/jsfuck_payload.src.js)

</details>



This page documents section 3.5.2 of the `minusone` JavaScript deobfuscation subsystem: function call resolution tiers, function representation via `FunctionShape`, scoping and environment seeding via the `SEED` channel, depth guards to prevent infinite recursion, and the `build_and_reduce` sub-program execution pipeline.

---

## 1. Overview and Scope

Function call resolution in `minusone` aims to statically evaluate user-defined functions, object-bound methods, and self-redefining functions (such as IIFE-based string decoding arrays common in obfuscated scripts). 

The engine uses a combination of AST pattern matching, single-return value analysis, parameter substitution, and a nested sub-program sandbox (`build_and_reduce`) controlled by thread-local depth guards (`DepthCounter`) and state injection (`SEED`).

Sources:
- `core/src/js/functions/fncall.rs` [core/src/js/functions/fncall.rs:1-50]()
- `core/src/js/subprogram.rs` [core/src/js/subprogram.rs:1-90]()

---

## 2. FnCall Resolution Tiers and Data Structures

The `FnCall` rule struct [core/src/js/functions/fncall.rs:39-49]() tracks declared functions, variable values, object fields, and function shapes.

```
+---------------------------------------------------------------+
|                      FnCall Struct                            |
+---------------------------------------------------------------+
| functions: HashMap<String, JavaScript>                        |
| vars: HashMap<String, JavaScript>                             |
| object_fields: HashMap<(String, String), JavaScript>          |
| var_shapes: HashMap<String, FunctionShape>                    |
| object_field_shapes: HashMap<(String, String), FunctionShape> |
| shapes_by_source: HashMap<String, FunctionShape>              |
| fn_decls: Vec<(String, String)>                               |
+---------------------------------------------------------------+
```

### FunctionShape Representation
Functions that cannot be reduced immediately to a constant literal due to parameter dependencies or complex bodies are stored as a `FunctionShape`:

```rust
#[derive(Clone)]
struct FunctionShape {
    params: Vec<String>,
    body_inner: String,
}
```
* `params`: Ordered list of parameter identifier names [core/src/js/functions/fncall.rs:53]().
* `body_inner`: Raw string source of the function body [core/src/js/functions/fncall.rs:54]().

Sources:
- `core/src/js/functions/fncall.rs` [core/src/js/functions/fncall.rs:39-56]()

---

## 3. Sub-Program Pipeline: `build_and_reduce`

When a function call needs to be evaluated with specific arguments or when an `eval`-like construct is encountered, `minusone` spins up an isolated AST sub-tree using `build_and_reduce` [core/src/js/subprogram.rs:91-99]():

```rust
pub fn build_and_reduce(src: &str) -> Option<Tree<'_, HashMapStorage<JavaScript>>> {
    let mut tree = build_javascript_tree(src).ok()?;
    tree.apply_mut_with_strategy(
        &mut JavaScriptRuleSet::new(RuleSetBuilderType::WithoutRules(vec![])),
        JavaScriptStrategy,
    )
    .ok()?;
    Some(tree)
}
```

### Sub-Program Pipeline Data Flow
```
+----------------------------------+
| Raw Source String / Expression   |
+----------------------------------+
                 |
                 v  build_javascript_tree(src)
+----------------------------------+
| Unreduced AST Tree               |
+----------------------------------+
                 |
                 v  apply_mut_with_strategy(JavaScriptRuleSet, JavaScriptStrategy)
+----------------------------------+
| Reduced Sub-Tree (HashMapStorage)|
+----------------------------------+
```

Sources:
- `core/src/js/subprogram.rs` [core/src/js/subprogram.rs:91-99]()

---

## 4. The SEED Channel

To evaluate functions or sub-programs that rely on outer-scope variables or closure bindings, `minusone` implements a thread-local variable injection channel known as `SEED` [core/src/js/subprogram.rs:101-149]().

```rust
thread_local! {
    static SEED: RefCell<Option<HashMap<String, JavaScript>>> = const { RefCell::new(None) };
    static RESULT: RefCell<Option<HashMap<String, JavaScript>>> = const { RefCell::new(None) };
}
```

* `with_seed`: Sets up the thread-local `SEED` map before running an evaluation closure [core/src/js/subprogram.rs:107-114]().
* `inject_seed`: Called by `Var` when entering a `program` node to populate local scope variables from the seed [core/src/js/subprogram.rs:126-134]().
* `capture_seed_result`: Extracts modified or defined variables back out of the scope when leaving the program node [core/src/js/subprogram.rs:136-149]().

Sources:
- `core/src/js/subprogram.rs` [core/src/js/subprogram.rs:101-149]()

---

## 5. Depth Guards

To prevent runaway recursion or exponential blowup during nested function call resolution, array filtering, or loop simulations, `minusone` uses thread-local `DepthCounter` instances paired with RAII `DepthGuard` objects [core/src/js/subprogram.rs:9-52]().

### Active Depth Constants and Counters

| Name | Constant | Max Depth | Source File & Line Range |
| :--- | :--- | :--- | :--- |
| `FnCall` | `MAX_FNCALL_DEPTH` | `2` | [core/src/js/subprogram.rs:55-68]() |
| `ArrayMapFilter` | `MAX_MAP_FILTER_DEPTH` | `4` | [core/src/js/subprogram.rs:57-73]() |
| `ForLoop` | `MAX_FOR_DEPTH` | `3` | [core/src/js/subprogram.rs:59-76]() |

When `enter_fncall()` is invoked, it checks the current recursion depth against `MAX_FNCALL_DEPTH`. If the cap is reached, `None` is returned and recursive resolution is aborted safely [core/src/js/subprogram.rs:20-33, 79-81]().

Sources:
- `core/src/js/subprogram.rs` [core/src/js/subprogram.rs:9-90]()

---

## 6. Code-to-Entity Mapping

```
+---------------------------------------------------------------------------------+
|                       Natural Language / Architecture                           |
+---------------------------------------------------------------------------------+
          |                                               |
          v                                               v
+-----------------------------+               +-------------------------------+
| FnCall Resolution Tiers     |               | Sub-Program Sandbox           |
+-----------------------------+               +-------------------------------+
| - FnCall struct             |               | - build_and_reduce            |
| - FunctionShape             |               | - SEED / capture_seed_result  |
| - find_single_return_value  |               | - DepthCounter / DepthGuard   |
+-----------------------------+               +-------------------------------+
          |                                               |
          v                                               v
+---------------------------------------------------------------------------------+
|                                Code Entities                                    |
+---------------------------------------------------------------------------------+
| - core/src/js/functions/fncall.rs:39 (pub struct FnCall)                        |
| - core/src/js/functions/fncall.rs:51 (struct FunctionShape)                     |
| - core/src/js/functions/fncall.rs:82 (fn find_single_return_value)              |
| - core/src/js/subprogram.rs:91 (fn build_and_reduce)                            |
| - core/src/js/subprogram.rs:107 (fn with_seed)                                  |
| - core/src/js/subprogram.rs:9 (pub struct DepthCounter)                         |
| - core/src/js/subprogram.rs:44 (pub struct DepthGuard)                          |
+---------------------------------------------------------------------------------+
```

Sources:
- `core/src/js/functions/fncall.rs` [core/src/js/functions/fncall.rs:39-89]()
- `core/src/js/subprogram.rs` [core/src/js/subprogram.rs:9-114]()

---

# Page: Encoding, Buffers and Regex Support

# Encoding, Buffers and Regex Support

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [core/src/js/b64.rs](core/src/js/b64.rs)
- [core/src/js/converter.rs](core/src/js/converter.rs)
- [core/src/js/encode_decode.rs](core/src/js/encode_decode.rs)
- [core/src/js/forward.rs](core/src/js/forward.rs)
- [core/src/js/jsfuck.rs](core/src/js/jsfuck.rs)
- [core/src/js/node/buffer.rs](core/src/js/node/buffer.rs)
- [core/src/js/node/mod.rs](core/src/js/node/mod.rs)
- [core/src/js/regex.rs](core/src/js/regex.rs)
- [core/src/js/specials.rs](core/src/js/specials.rs)
- [core/src/js/tests/b64_tests.rs](core/src/js/tests/b64_tests.rs)
- [core/src/js/tests/integer_tests.rs](core/src/js/tests/integer_tests.rs)
- [samples/jsfuck_level9.obf.js](samples/jsfuck_level9.obf.js)
- [samples/jsfuck_level9.src.js](samples/jsfuck_level9.src.js)

</details>



## Purpose and Scope

This section covers the specialized deobfuscation subsystems responsible for handling JavaScript encodings, cryptographic primitives, URL/string transformations, Node.js `Buffer` allocations, regular expression parsing and execution, and JSFuck universal builder resolution. These mechanisms allow `minusone` to evaluate obfuscated expressions that rely on base64 packing, custom URI encodings, binary byte buffers, and complex string-coercion patterns.

Sources: `core/src/js/b64.rs`, `core/src/js/encode_decode.rs`, `core/src/js/node/buffer.rs`, `core/src/js/converter.rs`, `core/src/js/regex.rs`, `core/src/js/jsfuck.rs`

---

## 1. Base64 Encoding and Decoding (`atob` / `btoa`)

The base64 subsystem is implemented by the `B64` rule struct, which intercepts `call_expression` nodes invoking `atob` or `btoa` [core/src/js/b64.rs:31-114](). 

When `atob` is called with a string literal argument, `B64` uses the `base64` crate configured with standard alphabets, indifferent padding modes, and trailing bit allowance to decode the payload [core/src/js/b64.rs:56-71](). Conversely, `btoa` encodes raw string arguments into base64 [core/src/js/b64.rs:88-108](). 

Additionally, `js_bytes_to_string` handles raw byte serialization into JavaScript-compatible escaped strings (`\xXX`, `\uXXXX`) [core/src/js/b64.rs:116-144]().

```mermaid
graph TD
    Node["call_expression Node"] --> Check{"Identifier is atob or btoa?"}
    Check -- "atob" --> Decode["GeneralPurpose engine.decode()"]
    Check -- "btoa" --> Encode["GeneralPurpose engine.encode()"]
    Decode --> Red[".reduce(Raw(Str(...)))"]
    Encode --> Red
```
*Figure 1: Base64 Transformation Flow*

Sources: `core/src/js/b64.rs`

---

## 2. Static Encode and Decode Builtins

The `EncodeDecodeBuiltins` rule provides a centralized dispatcher for static web encoding/decoding builtins [core/src/js/encode_decode.rs:30-89](). It maps standard JavaScript built-in functions via the `ENCODE_BUILTINS` table [core/src/js/encode_decode.rs:20-27]():
- `escape` / `unescape` [core/src/js/encode_decode.rs:101-166]()
- `encodeURI` / `decodeURI` [core/src/js/encode_decode.rs:175-212]()
- `encodeURIComponent` / `decodeURIComponent` [core/src/js/encode_decode.rs:179-212]()

The rule checks call expressions against known method names or builder-returned identifiers, extracts positional arguments [core/src/js/encode_decode.rs:66-74](), dispatches to the corresponding handler function, and reduces the node if successful [core/src/js/encode_decode.rs:76-87]().

Sources: `core/src/js/encode_decode.rs`

---

## 3. Node.js Buffer Emulation

Node.js `Buffer` operations are supported through a set of rules located in `core/src/js/node/buffer.rs`:

- `BufferFrom`: Intercepts `Buffer.from(...)` calls, parsing byte arrays or encoded string literals (hex, base64, utf8) into an internal `Buffer(Vec<u8>)` variant [core/src/js/node/buffer.rs:30-106]().
- `BufferAlloc`: Intercepts `Buffer.alloc(size, fill, encoding)` calls to synthesize zero-filled or custom-filled byte buffers [core/src/js/node/buffer.rs:133-199]().

```mermaid
graph TD
    subgraph NaturalLanguageSpace
        NL["Node.js Buffer API Call in Obfuscated Script"]
    end
    subgraph CodeEntitySpace
        NL --> BF[BufferFrom]
        NL --> BA[BufferAlloc]
        BF --> Red[node.reduce(Buffer(bytes))]
        BA --> Red
    end
```
*Figure 2: Buffer Rule Dispatch Architecture*

Sources: `core/src/js/node/buffer.rs`

---

## 4. Type Conversions and String Formatting (`converter.rs`)

The `converter.rs` module implements Rust's `Display` trait for the `JavaScript` enum and `Value` struct, defining how internal AST representations are formatted back into valid JavaScript source code [core/src/js/converter.rs:11-94]().

Key methods on `JavaScript` include:
- `as_js_num(&self) -> JavaScript`: Emulates JavaScript unary `+` numeric coercion rules across types (strings, booleans, arrays, buffers, bigints) [core/src/js/converter.rs:96-170]().
- `as_bool(&self) -> bool`: Emulates JavaScript truthiness checks (`!!`) [core/src/js/converter.rs:172-]().

Sources: `core/src/js/converter.rs`

---

## 5. Regular Expression Engine (`regex.rs`)

The regex subsystem parses regular expression literals and `RegExp` constructor invocations into the internal `Regex { pattern, flags }` representation [core/src/js/regex.rs:30-169](). 

- `ParseRegex`: Scans `/pattern/flags` literals, validates and normalizes flags (`d`, `g`, `i`, `m`, `s`, `u`, `v`, `y`), and handles constructor calls like `RegExp(pattern, flags)` [core/src/js/regex.rs:33-120]().
- `RegexExec`: Compiles normalized JavaScript regex patterns using the Rust `regex` crate to evaluate `.test()` and `.exec()` calls statically when inputs are known [core/src/js/regex.rs:188-]().

Sources: `core/src/js/regex.rs`

---

## 6. JSFuck Universal Builders and Helpers (`jsfuck.rs`)

JSFuck deobfuscation is aided by `JsFuckLevelNine`, which resolves "level 9" universal builders [core/src/js/jsfuck.rs:11-46](). When obfuscators fall back to executing `Function("return '...'")()` to synthesize arbitrary strings without restricted characters, `JsFuckLevelNine` intercepts the call expression, extracts the body, and decodes JS string literals containing escape sequences (`\uXXXX`, `\u{...}`, `\xXX`, surrogate pairs) [core/src/js/jsfuck.rs:48-186]().

Sources: `core/src/js/jsfuck.rs`

---

# Page: JavaScript Linter, Printer and Utilities

# JavaScript Linter, Printer and Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [core/src/js/linter.rs](core/src/js/linter.rs)
- [core/src/js/printer.rs](core/src/js/printer.rs)
- [core/src/js/tests/linter_tests.rs](core/src/js/tests/linter_tests.rs)
- [core/src/js/tests/mod.rs](core/src/js/tests/mod.rs)
- [core/src/js/tests/printer_tests.rs](core/src/js/tests/printer_tests.rs)
- [core/src/js/utils.rs](core/src/js/utils.rs)
- [core/src/printer.rs](core/src/printer.rs)
- [javascript.yara](javascript.yara)

</details>



This page details the JavaScript linter, printer subsystems, and associated utility functions defined in `core/src/js/linter.rs`, `core/src/js/printer.rs`, and `core/src/js/utils.rs`. These components handle comment removal, source code reconstruction via AST patching, pretty/compact formatting modes, semicolon injection heuristics, and various AST/value helpers used during deobfuscation passes.

---

## 1. JavaScript Linter and Source Reconstruction (`linter.rs`)

The `Linter` struct in `core/src/js/linter.rs` implements both the `Rule` trait and the `Printer` trait [core/src/js/linter.rs:75-190](). It functions by traversing the Abstract Syntax Tree (AST) and reconstructing the source text: it copies unmodified source segments verbatim while substituting evaluated node data (`JavaScript` values) where simplifications occurred.

### Key Components

*   `RemoveCode`: Internal state tracker that manages source slicing, skipping, and absolute byte indexes (`start_abs`, `end_abs`) to excise unwanted nodes like comments [core/src/js/linter.rs:8-33]().
*   `RemoveComment`: Implements `Rule` to strip single-line (`//`) and multi-line (`/* */`) comments using `RemoveCode` [core/src/js/linter.rs:37-69]().
*   `Linter`: Tracks traversal depth, base offsets, and source text to rebuild valid JavaScript [core/src/js/linter.rs:75-83](). It preserves control-flow parentheses (e.g., in `if`, `while`, `for`, `switch`) and keeps function identifiers and expressions stable [core/src/js/linter.rs:121-158]().

```mermaid
graph TD
    Root["Tree<JavaScript>"] -->|tree.apply| LinterRule["Linter::enter / leave"]
    LinterRule --> CheckData["Node Data Present?"]
    CheckData -->|Yes| FormatData["Append Data String to output"]
    CheckData -->|No| CopyRaw["Copy Source Until Node Start"]
    CopyRaw --> Recurse["Traverse Children"]
    
    sub: "Sources: core/src/js/linter.rs"
```
*Sources: [core/src/js/linter.rs:75-203]()*

---

## 2. JavaScript Printer and Formatting Modes (`printer.rs`)

The `JavaScriptPrinter` struct in `core/src/js/printer.rs` [core/src/js/printer.rs:6-16] operates alongside core formatting traits defined in `core/src/printer.rs` [core/src/printer.rs:11-24](). It supports three distinct formatting modes via `PrinterMode`:

*   `PrinterMode::Unchanged`: Returns the original source text unmodified [core/src/js/tests/printer_tests.rs:8-16]().
*   `PrinterMode::Compact`: Compacts source code onto minimal lines, stripping extra spaces and automatically inserting missing semicolons [core/src/js/tests/printer_tests.rs:19-36]().
*   `PrinterMode::Pretty`: Formats output with indentation (default 4 spaces or custom via `JavaScriptPrinter::with_indent`) while maintaining object destructuring patterns and empty blocks [core/src/js/printer.rs:19-23](), [core/src/js/tests/printer_tests.rs:39-100]().

### Semicolon Insertion Heuristics

`JavaScriptPrinter` includes rule-based checks (`should_add_semicolon`) to determine when an automatic semicolon insertion (ASI) equivalent is required during compacting or pretty printing [core/src/js/printer.rs:112-151](). It avoids injecting semicolons on control flow lines (`if`, `for`, `while`), object literals, destructuring assignments (e.g., `const {execSync: F} = require('x')`), and lines ending in binary/assignment operators [core/src/js/printer.rs:126-150]().

```mermaid
graph TD
    Printer["JavaScriptPrinter::print"] --> ModeSel{PrinterMode}
    ModeSel -->|Unchanged| RetOrig["Return Original Source"]
    ModeSel -->|Compact| CompactSrc["compact_source & add semicolons"]
    ModeSel -->|Pretty| PrettySrc["Apply Indentation & Block Formatting"]
    
    sub: "Sources: core/src/js/printer.rs, core/src/printer.rs"
```
*Sources: [core/src/js/printer.rs:6-167](), [core/src/printer.rs:4-9]()*

---

## 3. JavaScript Utilities (`utils.rs`)

`core/src/js/utils.rs` contains helper functions that assist rule evaluation, identifier resolution, and type conversions [core/src/js/utils.rs:1-206]().

### Key Utility Functions

*   `builder_returned_identifier`: Detects complex builder or function-constructor patterns (e.g., `Function('return x')()`) and extracts the returned identifier name [core/src/js/utils.rs:8-52]().
*   `method_name`: Resolves property names from `member_expression` nodes or dynamic string-inferred `subscript_expression` nodes [core/src/js/utils.rs:54-69]().
*   `get_positional_arguments`: Filters out punctuation (`(`, `)`, `,`) from an argument list node, returning a vector of positional argument nodes [core/src/js/utils.rs:71-81]().
*   `to_js_uint32`: Implements JavaScript `ToUint32` type conversion semantics for floating-point numbers [core/src/js/utils.rs:83-93]().
*   `is_write_target`: Determines if a given node is the target of a write operation (e.g., left-hand side of assignments, parameter lists, catch clauses, update expressions) [core/src/js/utils.rs:95-157]().
*   `as_known_string` & `js_to_string_value`: Converts `JavaScript` values to string representations, handling array flattening and object `toString` overrides [core/src/js/utils.rs:170-206]().
*   `native_function`: Generates a mock native function representation (`[native code]`) [core/src/js/utils.rs:185-190]().

```mermaid
graph TD
    NodeEval["AST Node Analysis"] --> IsWrite["is_write_target"]
    NodeEval --> MethodName["method_name"]
    NodeEval --> BuilderId["builder_returned_identifier"]
    NodeEval --> Args["get_positional_arguments"]
    
    ValueEval["JavaScript Value"] --> ToUInt["to_js_uint32"]
    ValueEval --> ToString["js_to_string_value / as_known_string"]
    ValueEval --> NatFn["native_function"]
    
    sub: "Sources: core/src/js/utils.rs"
```
*Sources: [core/src/js/utils.rs:1-206]()*

---

## 4. Trace, Stepper and Tree Integration

Both `Linter` and `JavaScriptPrinter` implement the `Printer` trait [core/src/js/linter.rs:192-203](), [core/src/printer.rs:11-24](), enabling them to be invoked interchangeably via high-level tree execution methods such as `code()` and `print()` [core/src/printer.rs:18-24](). During deobfuscation pipelines, the tree applies rules iteratively, recording execution steps (via `Stepper`) before a final printer or linter pass reconstructs the cleaned source code.

*Sources: [core/src/js/linter.rs:192-203](), [core/src/printer.rs:11-44]()*

---

# Page: PowerShell Deobfuscation Subsystem

# PowerShell Deobfuscation Subsystem

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [core/src/ps/backend.rs](core/src/ps/backend.rs)
- [core/src/ps/mod.rs](core/src/ps/mod.rs)

</details>



The PowerShell deobfuscation subsystem (`core/src/ps`) provides an inferred-type deobfuscation engine for PowerShell scripts using `tree-sitter-powershell` [core/src/ps/mod.rs:26]. It parses scripts into ASTs, applies specialized rule passes to resolve variables, strings, integers, crypto objects, and cmdlets, and reconstructs clean, readable PowerShell code.

Sources: [core/src/ps/mod.rs:1-26]()

---

## Architecture Overview & Subsystem Components

The PowerShell subsystem integrates with the language-agnostic core engine via `PowershellBackend`, implementing parsing, AST reduction, linting, and trace recording [core/src/ps/backend.rs:11-136].

```mermaid
graph TD
    subcode["Code Entity Space"]
    SRC["Raw PowerShell Source"] -->|build_powershell_tree_for_storage| PARSE["Tree<HashMapStorage<Powershell>>"]
    PARSE -->|apply_mut_with_strategy| RULES["PowershellDefaultRuleSet"]
    RULES -->|PowershellStrategy| RED["Reduced AST"]
    RED -->|Linter & CleanEngine| OUT["Cleaned PowerShell Code"]

    classDef default stroke:#333,fill:none;
```
Sources: [core/src/ps/backend.rs:66-78]()

---

## 4.1. PowerShell Value Model and Backend

The core state of the PowerShell interpreter is modeled by the `Powershell` enum, which tracks raw values (`Value::Num`, `Value::Str`, `Value::Bool`), loops, arrays, hash maps, types, byte streams, and crypto states [core/src/ps/mod.rs:59-131]. The `PowershellBackend` struct bridges this language representation to the generic `DeobfuscationBackend` and `CleanBackend` traits [core/src/ps/backend.rs:11-136].

For details, see [PowerShell Value Model and Backend](#4.1).

Sources: [core/src/ps/mod.rs:59-131](), [core/src/ps/backend.rs:11-136]()

---

## 4.2. PowerShell Expression Rules

Expression evaluation rules handle atomic and compound operations including string concatenation, integer arithmetic, type casting, comparisons, array parsing, range operators (`..`), and index access (`AccessString`) [core/src/ps/mod.rs:166-191]. These rules iteratively evaluate nodes and propagate inferred values across the AST.

For details, see [PowerShell Expression Rules](#4.2).

Sources: [core/src/ps/mod.rs:166-191]()

---

## 4.3. PowerShell Control Flow and Variables

Variable propagation and control flow simulation are handled by dedicated rule modules. This includes static variable resolution (`StaticVar`), `foreach` loops via `PSItem` iteration (`PSItemInferrator`), switch statements, and array expressions [core/src/ps/mod.rs:178-184].

For details, see [PowerShell Control Flow and Variables](#4.3).

Sources: [core/src/ps/mod.rs:178-184]()

---

## 4.4. Cmdlets, Crypto, Compression and Encoding

PowerShell scripts frequently obfuscate payloads using Base64 encoding, compression streams, and cryptographic primitives. The subsystem includes modules for resolving standard and wildcarded cmdlets (`WildcardCmdlet`), AES encryption states (`AesType`, `AesTransformFinalBlock`), stream readers, and .NET text encodings [core/src/ps/mod.rs:165-198].

For details, see [Cmdlets, Crypto, Compression and Encoding](#4.4).

Sources: [core/src/ps/mod.rs:165-198]()

---

## 4.5. PowerShell Linter and Printer

Once reduction passes complete, the `Linter` view reconstructs source text from the reduced AST [core/src/ps/backend.rs:102-112]. Unused variable removal is handled by `CleanEngine` and `RemoveUnusedVar` [core/src/ps/backend.rs:124-135], and execution steps can be tracked via `PsStepper` for debugging or visualization [core/src/ps/backend.rs:46-56].

For details, see [PowerShell Linter and Printer](#4.5).

Sources: [core/src/ps/backend.rs:46-56](), [core/src/ps/backend.rs:102-135]()

---

## Pipeline Execution Flow

```mermaid
graph TD
    PSB["PowershellBackend"] -->|remove_extra| PRE["Remove Comments & Extra"]
    PRE -->|build_deob_tree| TREE["Tree Storage"]
    TREE -->|deobfuscate_tree| RED["PowershellDefaultRuleSet Rules"]
    RED -->|lint_tree| LINT["Linter & Dead Code Removal"]
    LINT -->|Output| FINAL["Deobfuscated Script"]

    classDef default stroke:#333,fill:none;
```
Sources: [core/src/ps/backend.rs:59-117]()

---

# Page: PowerShell Value Model and Backend

# PowerShell Value Model and Backend

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [core/src/ps/backend.rs](core/src/ps/backend.rs)
- [core/src/ps/mod.rs](core/src/ps/mod.rs)
- [core/src/ps/static.rs](core/src/ps/static.rs)
- [core/src/ps/strategy.rs](core/src/ps/strategy.rs)

</details>



## Purpose and Scope

This page documents the PowerShell deobfuscation subsystem's value model, backend pipelines, execution strategies, and static analysis components located in `core/src/ps/`. It covers the core data representations (`Value`, `Powershell`, `LoopStatus`), rule-set composition macros (`impl_powershell_ruleset!`), the deobfuscation and cleaning pipelines (`PowershellBackend`), tree traversal control (`PowershellStrategy`), and static pattern detection (`static.rs`).

Sources: `core/src/ps/mod.rs:1-58`(), `core/src/ps/backend.rs:1-12`()

---

## PowerShell Value Model and Rule Sets (`ps/mod.rs`)

The PowerShell subsystem represents evaluated expressions using structured enums. At the base level, primitive values are captured by `Value`, while complex or inferred language states are wrapped in the `Powershell` enum.

### Enums and Data Structures

* `Value`: Represents primitive scalar values consisting of signed 64-bit integers (`Num`), strings (`Str`), and booleans (`Bool`) [core/src/ps/mod.rs:59-64](). It provides normalization and integer parsing helpers (`to_i64`) [core/src/ps/mod.rs:66-106]().
* `LoopStatus`: Tracks simulated loop states (`Inifite`, `Dead`, `OneTurn`, `Unknown`) to govern control flow during deobfuscation [core/src/ps/mod.rs:108-114]().
* `Powershell`: The primary language-specific data node attached to tree nodes [core/src/ps/mod.rs:116-131](). Variants include `Raw(Value)`, `Loop(LoopStatus)`, `Array(Vec<Value>)`, `PSItem(Vec<Value>)`, `DeadCode`, `Null`, `HashMap`, `HashEntry`, `Type`, `Bytes`, `Crypto(AesState)`, `Stream`, and `Unknown`.

| Variant | Description |
| :--- | :--- |
| `Powershell::Raw(Value)` | Wrapped primitive scalar (`Num`, `Str`, `Bool`). |
| `Powershell::Array(Vec<Value>)` | Evaluated homogeneous or heterogeneous array literal. |
| `Powershell::HashMap(...)` | Parsed PowerShell hashtable mapping `Value` to `Value`. |
| `Powershell::Crypto(AesState)` | Tracks AES cryptographic configuration or transformation state [core/src/ps/mod.rs:128](). |
| `Powershell::Bytes(Vec<u8>)` | Raw byte buffers resulting from decoding or file reading operations. |

Sources: `core/src/ps/mod.rs:59-132`()

### Rule Set Composition

Rule sets are instantiated using the `impl_powershell_ruleset!` macro, which compiles a tuple of rule structs into `PowershellDefaultRuleSet` and manages rule registration [core/src/ps/mod.rs:133-161]().

```rust
impl_powershell_ruleset!(
    Forward,
    WildcardCmdlet,
    ParseInt,
    AddInt,
    MultInt,
    ParseString,
    ConcatString,
    Cast,
    ParseArrayLiteral,
    ParseRange,
    AccessString,
    JoinComparison,
    JoinStringMethod,
    JoinOperator,
    PSItemInferrator,
    ForEach,
    StringBuiltins,
    ComputeArrayExpr,
    NewObjectArray,
    StringReplaceOp,
    StaticVar,
    CastNull,
    ParseHash,
    FormatString,
    ParseBool,
    Comparison,
    Not,
    ParseType,
    DecodeBase64,
    AesType,
    AesTransformFinalBlock,
    StreamType,
    StreamReadToEnd,
    EncodingType,
    EncodingGetString
);
```

Sources: `core/src/ps/mod.rs:133-198`()

---

## Backend Pipelines and Tracing (`ps/backend.rs`)

The `PowershellBackend` struct bridges the deobfuscation engine traits (`DeobfuscationBackend` and `CleanBackend`) with PowerShell-specific parsing and tree transformation passes [core/src/ps/backend.rs:11-136]().

### Pipeline Methods

* `PowershellBackend::remove_extra_traced`: Strips comments and extra spacing, recording a pre-processing step [core/src/ps/backend.rs:14-22]().
* `PowershellBackend::lint_traced`: Applies formatting and unreferenced variable removal via `CleanEngine` [core/src/ps/backend.rs:24-41]().
* `PowershellBackend::stepper`: Instantiates a `PsStepper` to yield individual transformation steps [core/src/ps/backend.rs:46-56]().

```
+-------------------------------------------------------------+
|                 PowershellBackend Methods                   |
+-------------------------------------------------------------+
| remove_extra(src) -> String                                 |
| build_deob_tree(src) -> Tree<HashMapStorage<Powershell>>    |
| deobfuscate_tree(root) -> applies PowershellDefaultRuleSet  |
| lint_tree(root, tab, keep_dead, mode) -> String             |
+-------------------------------------------------------------+
```

Sources: `core/src/ps/backend.rs:11-117`()

### Deobfuscation and Clean Engine Integration

`DeobfuscateEngine` and `CleanEngine` implement specialized constructors (`from_powershell`) and tracing variants for PowerShell [core/src/ps/backend.rs:138-161](). `deobfuscate_traced` executes a `TracingRuleSet` wrapped around the default ruleset using `PowershellStrategy` [core/src/ps/backend.rs:143-154]().

Sources: `core/src/ps/backend.rs:1-161`()

---

## Strategy and Control Flow (`ps/strategy.rs`)

`PowershellStrategy` implements the `Strategy<Powershell>` trait, determining whether branches and statement blocks are evaluated, skipped, or treated as predictable versus unpredictable [core/src/ps/strategy.rs:10-138]().

### Control Flow Rules

* **Dead Code**: If a node contains `Powershell::DeadCode`, evaluation halts immediately via `ControlFlow::Break` [core/src/ps/strategy.rs:15-17]().
* **Conditionals (`if`, `elseif`, `else`)**: Evaluates boolean conditions. If a condition resolves to `Raw(Bool(true))`, the branch is marked `Predictable`; if `false`, the branch is bypassed (`Break`) [core/src/ps/strategy.rs:29-92]().
* **Loops (`for`, `while`)**: Inspects `LoopStatus`. `LoopStatus::Dead` triggers a `Break`, while `LoopStatus::OneTurn` permits predictable execution [core/src/ps/strategy.rs:23-27]().
* **Unpredictable Nodes**: Non-boolean conditions or complex constructs (like `try_statement` or `switch_statement`) default to `Unpredictable`, triggering logging warnings [core/src/ps/strategy.rs:118-135]().

Sources: `core/src/ps/strategy.rs:10-138`()

---

## Static Analysis and Detection (`ps/static.rs`)

`static.rs` provides static detection infrastructure (`PowershellDetect`, `Static`, `StaticArray`, `StaticFormat`) to identify compile-time constants and expressions without full evaluation [core/src/ps/static.rs:1-183]().

* `PowershellDetect`: Enum distinguishing between `Static(bool)` and `StaticCast(String)` [core/src/ps/static.rs:6-10]().
* `Static`: A `RuleMut` visitor that recursively checks node kinds (such as `decimal_integer_literal`, `unary_expression`, `additive_expression`, and `cast_expression`) to propagate static evaluation flags [core/src/ps/static.rs:30-114]().
* `StaticArray` / `StaticFormat`: Specialized detectors that collect structural text offsets (`Pattern`) for static array literals and format expressions [core/src/ps/static.rs:116-183]().

Sources: `core/src/ps/static.rs:1-184`()

---

## Architectural Interaction

### Diagram 1: Deobfuscation Pipeline and Backend Interaction

```mermaid
graph TD
    A["Raw PowerShell Source"] --> B["PowershellBackend::remove_extra"]
    B --> C["PowershellBackend::build_deob_tree"]
    C --> D["Tree<HashMapStorage<Powershell>>"]
    D --> E["DeobfuscateEngine::deobfuscate_traced"]
    E --> F["PowershellDefaultRuleSet"]
    F --> G["PowershellStrategy"]
    G --> H["PowershellBackend::lint_tree"]
    H --> I["CleanEngine::clean"]
    I --> J["Deobfuscated Output String"]

    subgraph "Code Entity Space"
      B
      C
      E
      F
      G
      H
      I
    end

    subgraph "Natural Language Space"
      A
      D
      J
    end
```

Sources: `core/src/ps/backend.rs:11-136`(), `core/src/ps/strategy.rs:10-138`()

### Diagram 2: Value Model and Strategy Flow

```mermaid
graph TD
    K["Tree Node"] --> L["Powershell Enum"]
    L --> M["Powershell::Raw(Value)"]
    L --> N["Powershell::Array(Vec<Value>)"]
    L --> O["Powershell::Loop(LoopStatus)"]
    L --> P["Powershell::Crypto(AesState)"]
    
    Q["PowershellStrategy::control"] --> R{"Node Kind?"}
    R -->|statement_block| S["Check parent if/for"]
    R -->|if_statement| T["Evaluate condition Value"]
    S --> U["Predictable or Unpredictable ControlFlow"]
    T --> U

    subgraph "Code Entity Space"
      L
      M
      N
      O
      P
      Q
      R
      S
      T
      U
    end

    subgraph "Natural Language Space"
      K
    end
```

Sources: `core/src/ps/mod.rs:59-132`(), `core/src/ps/strategy.rs:10-138`()

---

# Page: PowerShell Expression Rules

# PowerShell Expression Rules

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [core/src/ps/access.rs](core/src/ps/access.rs)
- [core/src/ps/bool.rs](core/src/ps/bool.rs)
- [core/src/ps/cast.rs](core/src/ps/cast.rs)
- [core/src/ps/comparison.rs](core/src/ps/comparison.rs)
- [core/src/ps/forward.rs](core/src/ps/forward.rs)
- [core/src/ps/hash.rs](core/src/ps/hash.rs)
- [core/src/ps/integer.rs](core/src/ps/integer.rs)
- [core/src/ps/join.rs](core/src/ps/join.rs)
- [core/src/ps/method.rs](core/src/ps/method.rs)
- [core/src/ps/string.rs](core/src/ps/string.rs)
- [core/src/ps/typing.rs](core/src/ps/typing.rs)
- [core/src/ps/utils/conversion.rs](core/src/ps/utils/conversion.rs)
- [core/src/ps/utils/mod.rs](core/src/ps/utils/mod.rs)
- [core/src/ps/utils/string.rs](core/src/ps/utils/string.rs)

</details>



## Purpose and Scope
This page details the implementation of PowerShell expression evaluation rules within the `minusone` deobfuscation engine (`core/src/ps/`) [core/src/ps/string.rs:1-182](). These rules handle compile-time constant folding, parsing, casting, comparison, indexing, string joining, and type propagation for PowerShell scripts parsed via tree-sitter.

---

## 1. String and Text Processing Rules
String evaluation is driven primarily by `ParseString`, `ConcatString`, and the centralized `STRING_BUILTINS` dispatcher [core/src/ps/string.rs:13-182](). 

- **`ParseString`**: Handles `verbatim_string_characters` (stripping single/double quotes and replacing escaped doubled quotes `''`) and `expandable_string_literal` nodes (evaluating embedded variables, `$`, and sub-expressions while unescaping literal segments) [core/src/ps/string.rs:34-95]().
- **`ConcatString`**: Matches `additive_expression` and `additive_argument_expression` nodes containing the `+` operator between two string operands, combining them into a single string literal [core/src/ps/string.rs:120-150]().
- **`STRING_BUILTINS`**: A dispatcher mapping lowercase .NET string method names (`tolower`, `toupper`, `replace`, `substring`, etc.) to Rust-native string transformations [core/src/ps/string.rs:172-182]().

```mermaid
graph TD
  A["Tree-Sitter Node"] --> B["ParseString"]
  B -->|"verbatim_string_characters"| C["Raw(Str)"]
  B -->|"expandable_string_literal"| D["Interpolate & Unescape"]
  D --> C
  C --> E["ConcatString"]
  E -->|"additive_expression (+)"| F["Merged Raw(Str)"]
  
  subCode["Code Entities: core/src/ps/string.rs"]
  style subCode fill:none,stroke:none
```
*Figure 1: Natural Language Space to Code Entity Space mapping for string parsing rules.*

Sources: `core/src/ps/string.rs:13-182` [core/src/ps/string.rs:13-182]()

---

## 2. Integer and Numeric Evaluation
Integer literals and arithmetic operators are parsed and evaluated via rules in `core/src/ps/integer.rs`:

- **`ParseInt`**: Translates `hexadecimal_integer_literal` (radix 16) and `decimal_integer_literal` tokens into engine-level numeric representations, while handling unary `+` and `-` operators via `expression_with_unary_operator` [core/src/ps/integer.rs:28-80]().
- **`AddInt` & `MultInt`**: Fold binary arithmetic operations (`+`, `-`, `*`, `/`) on numeric data using checked arithmetic (`checked_add`, `checked_sub`, `checked_mul`) to guard against overflows [core/src/ps/integer.rs:103-148,171-198]().

Sources: `core/src/ps/integer.rs:28-198` [core/src/ps/integer.rs:28-198]()

---

## 3. Boolean Algebra and Comparisons
Boolean evaluation and relational comparisons are divided between `core/src/ps/bool.rs` and `core/src/ps/comparison.rs`:

- **`ParseBool`**: Detects `$true` and `$false` variable nodes and maps them to `Raw(Bool(...))` [core/src/ps/bool.rs:33-69]().
- **`BoolAlgebra`**: Evaluates logical operators (`-and`, `-or`) on evaluated boolean nodes within `logical_expression` nodes [core/src/ps/bool.rs:96-147]().
- **`Comparison` & `infer_comparison`**: Intercepts `comparison_expression` nodes [core/src/ps/bool.rs:177-211]() and delegates to `infer_comparison(&left_node, &operator, &right_node)` [core/src/ps/comparison.rs:6-144](). It handles:
  - Strict type comparisons for Strings, Integers, and Booleans (`-eq`, `-ne`, `-ge`, `-gt`, `-le`, `-lt`) [core/src/ps/comparison.rs:11-75]().
  - Mixed-type coercions (e.g., String-to-Bool, Bool-to-String, and String-to-Number comparisons) [core/src/ps/comparison.rs:77-140]().

```mermaid
graph TD
  Node["comparison_expression"] --> CompRule["Comparison (core/src/ps/bool.rs)"]
  CompRule --> Infer["infer_comparison (core/src/ps/comparison.rs)"]
  Infer -->|"-eq / -ne / -lt / ..."| MatchType{"Operand Types?"}
  MatchType -->|Both Str| StrCmp["String Comparison"]
  MatchType -->|Both Num| NumCmp["Integer Comparison"]
  MatchType -->|Mixed| MixCmp["Type Coercion Match"]
  StrCmp --> Res["Raw(Bool)"]
  NumCmp --> Res
  MixCmp --> Res

  subCode["Code Entities: core/src/ps/comparison.rs"]
  style subCode fill:none,stroke:none
```
*Figure 2: Comparison evaluation data flow across rule and helper functions.*

Sources: `core/src/ps/bool.rs:33-211` [core/src/ps/bool.rs:33-211](), `core/src/ps/comparison.rs:6-144` [core/src/ps/comparison.rs:6-144]()

---

## 4. Type Casting and Conversion
The `Cast` rule located in `core/src/ps/cast.rs` implements static evaluation of PowerShell explicit cast expressions (`cast_expression`) [core/src/ps/cast.rs:11-148]().

- **Supported Targets**: Casts scalar values and array items (`PSItem`) to target types `int`, `byte`, and `char` [core/src/ps/cast.rs:58-148]().
- **Validation**: Performs bounds checking (e.g., ensuring `byte` values fall within `0..=255` and `char` codepoints are valid) [core/src/ps/cast.rs:71-84,110-113](). Truncation warnings are emitted via the `log` crate when values exceed normal boundaries [core/src/ps/cast.rs:81-84]().

Sources: `core/src/ps/cast.rs:11-148` [core/src/ps/cast.rs:11-148]()

---

## 5. Indexing and Member Access
Access rules resolve element extraction and array/string sizing:

- **`AccessString` & `AccessArray`**: Inspect `element_access` nodes to retrieve single elements or slices (using array index lists) from strings and arrays, supporting negative indexing (e.g., `s.chars().nth(uz_index)`) [core/src/ps/access.rs:12-183]().
- **`AccessHashMap`**: Evaluates case-insensitive key lookups on hashtables using bracket or dot notation [core/src/ps/access.rs:185-202]().
- **`Length`**: Computes `.length` properties on strings, arrays, and byte collections during `member_access` evaluation [core/src/ps/method.rs:34-96]().

Sources: `core/src/ps/access.rs:1-292` [core/src/ps/access.rs:1-291](), `core/src/ps/method.rs:34-96` [core/src/ps/method.rs:34-96]()

---

## 6. Join Operations
String joining rules are implemented in `core/src/ps/join.rs`:

- **`JoinComparison`**: Evaluates `-join` operators appearing in binary comparison contexts [core/src/ps/join.rs:41-80]().
- **`JoinStringMethod`**: Resolves static .NET invocation expressions such as `[string]::join('', (...))` [core/src/ps/join.rs:116-185]().

Sources: `core/src/ps/join.rs:41-185` [core/src/ps/join.rs:41-185]()

---

# Page: PowerShell Control Flow and Variables

# PowerShell Control Flow and Variables

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [core/src/js/tests/string_tests.rs](core/src/js/tests/string_tests.rs)
- [core/src/ps/array.rs](core/src/ps/array.rs)
- [core/src/ps/crypto.rs](core/src/ps/crypto.rs)
- [core/src/ps/foreach.rs](core/src/ps/foreach.rs)
- [core/src/ps/loops.rs](core/src/ps/loops.rs)
- [core/src/ps/switch.rs](core/src/ps/switch.rs)
- [core/src/ps/var.rs](core/src/ps/var.rs)

</details>



## Purpose and Scope
This section covers the PowerShell control flow and variable subsystem within `core/src/ps/`. It details variable scope tracking and propagation (`var.rs`), loop simulation and condition analysis (`loops.rs`), pipeline iterator expansion (`foreach.rs`), switch statement clause reduction (`switch.rs`), and array literal or range evaluation (`array.rs`).

---

## 1. Variable Propagation and Management (`var.rs`)

The `Var` rule struct maintains variable scopes across the Abstract Syntax Tree (AST) using a `ScopeManager<Powershell>` [core/src/ps/var.rs:42-44](). During traversal, it tracks static variable assignments and propagates known values into expressions where applicable.

```rust
pub struct Var {
    scope_manager: ScopeManager<Powershell>,
}
```
[core/src/ps/var.rs:42-44]()

When initialized via `Var::default()`, the scope manager is reset, and standard PowerShell automatic variables (such as `$null`, `$PID`, `$PSVersionTable`, `args`, etc.) are pre-populated with `Unknown` states [core/src/ps/var.rs:47-102, 193-200]().

Variable name extraction is performed using regular expressions that handle both simple syntax (e.g., `$foo`) and braced syntax (e.g., `${foo}`), filtering out providers that are not variable providers [core/src/ps/var.rs:133-160](). The `forget_assigned_var` method purges modified variables from the current scope when assignments or increments occur inside transactions [core/src/ps/var.rs:103-131]().

### Diagram: Variable Propagation Flow

```mermaid
graph TD
    A["TreeTraversal"] --> B["Var::enter"]
    B --> C["ScopeManager::current_mut"]
    C --> D["Var::extract"]
    D --> E{IsVariableAssignment}
    E -->|Yes| F["scope.assign or scope.forget"]
    E -->|No| G["Forward / Propagate Value"]
    
    sub: "Code Entities"
    style A fill:none
    style C fill:none
```
Sources: `core/src/ps/var.rs`

---

## 2. Loop Simulation and Flow Control (`loops.rs`)

Loop analysis is split into condition-checking and control-flow management rules:

* `ForStatementCondition`: Intercepts `while_statement` and `for_statement` nodes, starts transactions, and evaluates loop conditions at initialization to detect dead loops where conditions resolve to `Bool(false)` [core/src/ps/loops.rs:29-111]().
* `ForStatementFlowControl`: Tracks loop iterators and statement counts, marking subsequent nodes after control flow statements like `break` or `continue` as `Powershell::DeadCode` [core/src/ps/loops.rs:142-208]().

Sources: `core/src/ps/loops.rs`

---

## 3. Iterators and Pipe Processing (`foreach.rs`)

PowerShell scripts frequently process pipelines using `foreach-object`, `foreach`, or `%` command aliases. The subsystem implements two main rules to deobfuscate pipeline iteration:

1. `PSItemInferrator`: Intercepts usages of the magic iteration variable `$_` inside script blocks. It inspects parent nodes to verify if they reside within a `foreach` command, retrieves the preceding expression in the pipeline via `find_previous_expr`, and populates the node data with a `PSItem` array containing the resolved input values [core/src/ps/foreach.rs:8-128]().
2. `ForEach`: Evaluates the `foreach` command directly by iterating over the inferred array values of the previous pipeline element and executing script block transformations [core/src/ps/foreach.rs:130-202]().

### Diagram: Pipeline Iterator Resolution (`PSItemInferrator` to Code Entities)

```mermaid
graph TD
    VarNode["variable $_"] --> ParentMatch["get_parent_of_types script_block_expression"]
    ParentMatch --> CmdMatch["get_parent_of_types command"]
    CmdMatch --> IsForeach["is_foreach_command"]
    IsForeach -->|True| PrevExpr["find_previous_expr"]
    PrevExpr --> SetPSItem["PSItemInferrator::leave (node.set(PSItem))"]

    sub: "Code Entities"
    style VarNode fill:none
    style IsForeach fill:none
    style PrevExpr fill:none
    style SetPSItem fill:none
```
Sources: `core/src/ps/foreach.rs`

---

## 4. Switch Statement Reduction (`switch.rs`)

The `Switch` rule evaluates PowerShell `switch` statements by maintaining a stack of `SwitchCtx` contexts [core/src/ps/switch.rs:7-43]().

```rust
struct SwitchCtx {
    condition: Option<Powershell>,
    predictable: bool,
    matching: Option<Powershell>,
    default: Option<Powershell>,
}
```
[core/src/ps/switch.rs:38-43]()

During AST traversal:
* `switch_condition` pushes a new `SwitchCtx` with the evaluated pipeline condition [core/src/ps/switch.rs:82-93]().
* `switch_clause` compares clause conditions against the switch condition [core/src/ps/switch.rs:95-166]().
* `switch_statement` resolves predictable switch blocks to their matching statement body or marks unreached branches as `Powershell::DeadCode` [core/src/ps/switch.rs:64-80]().

Sources: `core/src/ps/switch.rs`

---

## 5. Array Construction and Ranges (`array.rs`)

Array structures and range operators are evaluated via three primary rules:

* `ParseArrayLiteral`: Converts comma-separated `array_literal_expression` AST nodes into core `Array(Vec<Value>)` representations [core/src/ps/array.rs:9-77]().
* `ParseRange`: Evaluates range expressions (e.g., `0..2`) by extracting start and end numeric bounds and generating an explicit array of `Value::Num` elements [core/src/ps/array.rs:80-154]().
* `ComputeArrayExpr`: Handles `@(...)` array subexpressions by iterating over internal statement lists [core/src/ps/array.rs:156-219]().

Sources: `core/src/ps/array.rs`

---

# Page: Cmdlets, Crypto, Compression and Encoding

# Cmdlets, Crypto, Compression and Encoding

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [core/src/init.rs](core/src/init.rs)
- [core/src/ps/cmdlets.rs](core/src/ps/cmdlets.rs)
- [core/src/ps/cmdlets/unix.txt](core/src/ps/cmdlets/unix.txt)
- [core/src/ps/cmdlets/win.txt](core/src/ps/cmdlets/win.txt)
- [core/src/ps/compression.rs](core/src/ps/compression.rs)
- [core/src/ps/crypto.rs](core/src/ps/crypto.rs)
- [core/src/ps/encoding.rs](core/src/ps/encoding.rs)
- [core/src/ps/linter.rs](core/src/ps/linter.rs)
- [core/src/ps/tests/cmdlets_tests.rs](core/src/ps/tests/cmdlets_tests.rs)
- [core/src/ps/tests/mod.rs](core/src/ps/tests/mod.rs)
- [core/src/ps/utils/bytes.rs](core/src/ps/utils/bytes.rs)
- [core/src/ps/var.rs](core/src/ps/var.rs)
- [core/src/rule.rs](core/src/rule.rs)

</details>



## Purpose and Scope

This section covers the specialized PowerShell data transformation, environment simulation, and resolution subsystems implemented within `core/src/ps/`. These modules handle the deobfuscation of heavily obfuscated PowerShell scripts that leverage compressed payloads, encrypted strings (via AES), custom text encodings, and wildcard-mangled cmdlet names. 

The primary components detailed here are:
- **`cmdlets.rs`**: Built-in Windows and Unix cmdlet tables, wildcard cmdlet resolution, and normalization [core/src/ps/cmdlets.rs:1-104]().
- **`crypto.rs`**: AES encryption and decryption bindings supporting CBC, ECB, and CFB8 modes with PKCS7 or null padding [core/src/ps/crypto.rs:1-183]().
- **`compression.rs`**: Stream and compression handling for Gzip, Deflate, and Zlib streams using `flate2` [core/src/ps/compression.rs:1-194]().
- **`encoding.rs`**: Text encoding resolution (`[System.Text.Encoding]`) across static properties, constructors, and code pages [core/src/ps/encoding.rs:1-166]().
- **`utils/bytes.rs`**: Low-level byte extraction arrays, hex serialization, and buffer conversion utilities [core/src/ps/utils/bytes.rs:1-36]().

Sources: `[core/src/ps/cmdlets.rs](), [core/src/ps/crypto.rs](), [core/src/ps/compression.rs](), [core/src/ps/encoding.rs](), [core/src/ps/utils/bytes.rs]()`

---

## Cmdlet Resolution and Wildcard Matching (`cmdlets.rs`)

PowerShell obfuscators frequently mangle cmdlet names using backticks (`Write-`Host` -> `Write-Host`) or globbing wildcards (`g*t-ch*ditem` -> `Get-ChildItem`). The `cmdlets` module resolves these obfuscated tokens back to their canonical forms.

### Data Structures and Initialization
- **`WIN_CMDLETS` and `UNIX_CMDLETS`**: Embedded text lists containing default cmdlets, aliases, and functions exported by PowerShell on Windows and Unix environments [core/src/ps/cmdlets.rs:13-14]().
- **`CMDLET_NAMES`**: A lazy-initialized global `OnceLock<HashMap<String, String>>` that maps lowercase cmdlet names to their original capitalization [core/src/ps/cmdlets.rs:17-38]().
- **`parse_cmdlet_names`**: Parses lines prefixed with `Alias`, `Cmdlet`, or `Function` from the text dumps [core/src/ps/cmdlets.rs:19-29]().

### Wildcard and Backtick Resolution
- **`resolve_wildcard_cmdlet`**: Takes a wildcard pattern (e.g., `G*t-Ch*dItem`), translates it into a regular expression (`^g.*t-ch.*ditem$`), and queries `CMDLET_NAMES`. If exactly one match is found, it returns the canonical cmdlet name; otherwise, it warns on ambiguity or returns `None` [core/src/ps/cmdlets.rs:40-63]().
- **`WildcardCmdlet`**: A `RuleMut` pass that inspects `command_name` nodes during the `leave` AST traversal phase, unescapes backticks via `unescape_backtick`, and replaces ambiguous or wildcarded command names with resolved canonical equivalents [core/src/ps/cmdlets.rs:75-104]().

```mermaid
graph TD
    A["ObfuscatedCommandToken"] --> B["WildcardCmdlet::leave"]
    B --> C["unescape_backtick"]
    C --> D["resolve_wildcard_cmdlet"]
    D --> E{"RegexMatch"}
    E -->|SingleMatch| F["NodeSetCanonicalName"]
    E -->|AmbiguousOrNone| G["PreserveOriginalToken"]

    subsch base
        H["WIN_CMDLETS / UNIX_CMDLETS"] --> I["CMDLET_NAMES OnceLock"]
        I --> D
    end
```
*Sources: [core/src/ps/cmdlets.rs:1-104]()*, *[core/src/ps/tests/cmdlets_tests.rs:1-72]()*

---

## Cryptographic Transforms (`crypto.rs`)

The `crypto.rs` module simulates .NET cryptography classes (such as `AesManaged` and `AesCryptoServiceProvider`) to automatically decrypt embedded payloads during deobfuscation.

### Key Types and Modes
- **`AesMode`**: Supports `Cbc`, `Ecb`, and `Cfb8` modes of operation [core/src/ps/crypto.rs:14-19]().
- **`AesPadding`**: Supports `Pkcs7` and `None` padding schemes [core/src/ps/crypto.rs:21-25]().
- **`AesState`**: Tracks the active configuration during pipeline execution, including `key`, `iv`, `mode`, `padding`, and `is_decrypt` flags [core/src/ps/crypto.rs:27-34]().

### Implementation Functions
- **`aes_transform`**: Dispatches decryption or encryption operations based on the active `AesState`. It inspects the key length (16 bytes for AES-128, 24 bytes for AES-192, 32 bytes for AES-256) and invokes the appropriate backend from the `aes`, `cbc`, `ecb`, or `cfb8` crates [core/src/ps/crypto.rs:36-183]().

```mermaid
graph TD
    A["AesState"] --> B["aes_transform"]
    B --> C{"AesMode"}
    C -->|Cbc| D{"IsDecrypt"}
    C -->|Ecb| E{"IsDecrypt"}
    C -->|Cfb8| F{"IsDecrypt"}
    
    D -->|True| G["aes_cbc_decrypt_padded"]
    D -->|False| H["aes_cbc_encrypt_padded"]
    
    E -->|True| I["aes_ecb_decrypt_padded"]
    E -->|False| J["aes_ecb_encrypt_padded"]
    
    F -->|True| K["aes_cfb8_decrypt"]
    F -->|False| L["aes_cfb8_encrypt"]
    
    G --> M["Aes128 / Aes192 / Aes256"]
    H --> M
    I --> M
    J --> M
    K --> M
    L --> M
```
*Sources: [core/src/ps/crypto.rs:1-183]()*, *[core/src/ps/tests/crypto_tests.rs:1-1]()*

---

## Stream Compression and Decompression (`compression.rs`)

PowerShell malware frequently packs malicious scripts inside compressed streams (Gzip, Deflate, or Zlib) wrapped in `MemoryStream` and `StreamReader` objects.

### Safety Limits and Enums
- **`MAX_DECOMPRESSED_SIZE`**: Enforces a strict 100 MB ceiling on decompressed outputs to prevent memory exhaustion attacks via crafted archives [core/src/ps/compression.rs:14]().
- **`CompressionKind`**: Internal enum distinguishing `Gzip`, `Deflate`, and `ZLib` compression algorithms [core/src/ps/compression.rs:17-22]().

### Decompression and Stream Rules
- **`decompress`**: Wraps the underlying data in `flate2::read::GzDecoder`, `DeflateDecoder`, or `ZlibDecoder`, applying the `MAX_DECOMPRESSED_SIZE` take combinator before reading to end [core/src/ps/compression.rs:49-64]().
- **`StreamType`**: A `RuleMut` pass that recognizes `.NET` stream constructor chains such as `New-Object IO.MemoryStream` combined with `GzipStream` and `.ReadToEnd()`, eagerly decompressing payloads and replacing the AST node with resolved `Powershell::Stream` or plain text data [core/src/ps/compression.rs:116-194]().

```mermaid
graph TD
    A["MemoryStreamNode"] --> B["GzipStreamDecompressNode"]
    B --> C["StreamReadToEndNode"]
    C --> D["StreamType::leave"]
    D --> E["decompress"]
    E --> F{"Flate2Decoder"}
    F -->|Gzip| G["GzDecoder"]
    F -->|Deflate| H["DeflateDecoder"]
    F -->|ZLib| I["ZlibDecoder"]
    G --> J["DecompressedBytes"]
    H --> J
    I --> J
    J --> K["Powershell::Stream"]
```
*Sources: [core/src/ps/compression.rs:1-194]()*, *[core/src/ps/tests/compression_tests.rs:1-1]()*

---

## Encoding Resolution and Conversions (`encoding.rs`)

The `encoding.rs` module handles `[System.Text.Encoding]` expressions used to convert raw bytes to strings and vice versa.

### Key Functions and Structures
- **`EncodingType`**: Resolves concrete encodings from three main PowerShell patterns [core/src/ps/encoding.rs:51-61]():
  1. Static properties: `[System.Text.Encoding]::UTF8` [core/src/ps/encoding.rs:54]().
  2. Method calls: `[System.Text.Encoding]::GetEncoding('utf-8')` or code page numbers like `65001` [core/src/ps/encoding.rs:55]().
  3. Parameterless constructors: `[System.Text.UTF8Encoding]::new()` or `New-Object System.Text.UTF8Encoding` [core/src/ps/encoding.rs:56]().
- **Internal Tagging**: Resolves expressions to internal type tags like `text.encoding.utf8`, `text.encoding.ascii`, or `text.encoding.unicode`, which are subsequently consumed by string conversion rules [core/src/ps/encoding.rs:58-98]().

```mermaid
graph TD
    A["EncodingExpression"] --> B["EncodingType::leave"]
    B --> C{"AccessPattern"}
    C -->|StaticProperty| D["static_property_tag"]
    C -->|GetEncodingMethod| E["encoding_name_tag / encoding_codepage_tag"]
    C -->|ConstructorOrNewObject| F["constructor_tag"]
    D --> G["Powershell::Type(text.encoding.*)"]
    E --> G
    F --> G
```
*Sources: [core/src/ps/encoding.rs:1-166]()*, *[core/src/ps/tests/encoding_tests.rs:1-1]()*

---

## Byte Manipulation and Conversion (`utils/bytes.rs`)

Low-level byte utilities provide helpers for converting between AST array values, raw byte vectors, and hexadecimal string representations [core/src/ps/utils/bytes.rs:1-36]().

### Key Functions
- **`bytes_from_array`**: Iterates over a slice of `crate::ps::Value`, extracting numeric byte values in the `0..=255` range [core/src/ps/utils/bytes.rs:5-13]().
- **`bytes_from_data`**: Extracts `Vec<u8>` from various PowerShell data variants (`Array`, `Bytes`, or `Stream`) [core/src/ps/utils/bytes.rs:15-22]().
- **`to_hex` / `from_hex`**: Converts raw byte slices to hexadecimal strings and parses hexadecimal strings back into byte vectors [core/src/ps/utils/bytes.rs:24-36]().

```mermaid
graph TD
    A["PowershellDataVariant"] --> B["bytes_from_data"]
    B -->|Array| C["bytes_from_array"]
    B -->|Bytes| D["DirectBytesCopy"]
    B -->|Stream| E["DirectStreamBytesCopy"]
    C --> F["Vec<u8>"]
    D --> F
    E --> F
    F --> G["to_hex / from_hex"]
```
*Sources: [core/src/ps/utils/bytes.rs:1-36]()*

---

# Page: PowerShell Linter and Printer

# PowerShell Linter and Printer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [core/src/ps/cmdlets.rs](core/src/ps/cmdlets.rs)
- [core/src/ps/linter.rs](core/src/ps/linter.rs)
- [core/src/ps/tests/cmdlets_tests.rs](core/src/ps/tests/cmdlets_tests.rs)
- [core/src/ps/tests/linter_tests.rs](core/src/ps/tests/linter_tests.rs)
- [core/src/ps/tests/mod.rs](core/src/ps/tests/mod.rs)
- [core/src/ps/tests/printer_tests.rs](core/src/ps/tests/printer_tests.rs)

</details>



## Purpose and Scope

The PowerShell Linter and Printer subsystem—implemented primarily in `core/src/ps/linter.rs` [core/src/ps/linter.rs:30-39]() and `core/src/ps/cmdlets.rs` [core/src/ps/cmdlets.rs:75-76]()—is responsible for reconstructing a clean, canonical PowerShell source string from an abstract syntax tree (AST) that has undergone deobfuscation passes. It normalizes formatting, token structure, cmdlet naming conventions, string escaping, and whitespace layout, supporting both compact (single-line semicolon-separated) and pretty-printed formatting modes.

---

## Linter Implementation and Reconstruction Rules

The `Linter` struct manages indentation tracking, newline generation, comment inclusion flags, and formatting layout state [core/src/ps/linter.rs:30-39](). It implements the `Rule<'a>` trait for the `Powershell` language [core/src/ps/linter.rs:41-42](), traversing the syntax tree via `enter` and `leave` hooks to emit formatted tokens.

### Token and Node Normalization

During tree traversal, the linter intercepts specific AST node kinds to rewrite or suppress them:
- **Useless Tokens & Backticks**: Utility functions like `remove_useless_token` strip out unnecessary backtick escape characters (` ` `) where they serve no syntactic purpose [core/src/ps/linter.rs:13-15]().
- **Case Normalization**: Cmdlet names are parsed and normalized into standard PascalCase Verb-Noun forms using `uppercase_first` and regex pattern matching against known command lists [core/src/ps/linter.rs:17-24](), [core/src/ps/linter.rs:94-106]().
- **Invocation Operators**: Command invocation operators (`&`) are normalized with consistent surrounding spacing [core/src/ps/linter.rs:60-64]().
- **Dead Code Pruning**: Nodes marked as `Powershell::DeadCode` are short-circuited and ignored during output generation [core/src/ps/linter.rs:45-47]().

```mermaid
graph TD
    subcode["Code Entity Space"]
    Node["Node<'a, Powershell>"] --> Linter["Linter::enter"]
    Linter --> CheckKind{"node.kind()"}
    CheckKind -->|"command_name"| CmdNorm["Cmdlet Normalization & Case Fix"]
    CheckKind -->|"script_block"| BlockNorm["Indentation & Tab Management"]
    CheckKind -->|"DeadCode"| Skip["Suppress Output"]
    CmdNorm --> Write["Linter::write()"]
    BlockNorm --> Write
    
    style Node fill:#fff,stroke:#333,stroke-width:2px
    style Linter fill:#fff,stroke:#333,stroke-width:2px
```
*Diagram 1: Natural Language to Code Entity Space mapping for `Linter` rule traversal.*

Sources: `[core/src/ps/linter.rs:13-129]()`

---

## Cmdlet Resolution and Wildcards

In conjunction with the linter, `core/src/ps/cmdlets.rs` provides wildcard cmdlet resolution [core/src/ps/cmdlets.rs:40-63]() and backtick unescaping [core/src/ps/utils/string.rs](). The `WildcardCmdlet` struct implements `RuleMut<'a>` [core/src/ps/linter.rs](), identifying obfuscated or wildcard-abbreviated command names (e.g., `g*t-ch*ditem`) and replacing them with fully resolved canonical cmdlet names from built-in Windows (`win.txt`) and Unix (`unix.txt`) cmdlet inventories [core/src/ps/cmdlets.rs:13-17](), [core/src/ps/cmdlets.rs:90-101]().

```mermaid
graph TD
    subcode["Code Entity Space"]
    Wildcard["WildcardCmdlet::leave"] --> View["node.view()"]
    View --> CheckCmd["is 'command_name'?"]
    CheckCmd --> Unescape["unescape_backtick()"]
    Unescape --> Resolve["resolve_wildcard_cmdlet()"]
    Resolve --> SetNode["node.set(Raw(Str(resolved)))"]
    SetNode --> Linters["Linter Output Generation"]
    
    style Wildcard fill:#fff,stroke:#333,stroke-width:2px
    style Resolve fill:#fff,stroke:#333,stroke-width:2px
```
*Diagram 2: Cmdlet resolution pipeline leading into linter reconstruction.*

Sources: `[core/src/ps/cmdlets.rs:40-104]()`

---

## Printer Modes and Layout Tests

The printer uses the `Printer` trait infrastructure alongside `PrinterMode` configurations (such as `Compact` and `Pretty`) to control how statement blocks, control flow chains, and parameters are serialized [core/src/ps/linter.rs:2](), [core/src/ps/tests/printer_tests.rs:3-67]().

### Key Printer Behaviors Tested in Suite

1. **Compact Mode Statement Joining**: In `PrinterMode::Compact`, sequential statements are joined using semicolons rather than newlines, while preserving block integrity for structures like `if-elseif-else` and `try-catch-finally` chains [core/src/ps/tests/printer_tests.rs:8-40]().
2. **Parameter List Preservation**: Function parameter lists remain comma-separated rather than being broken up by semicolons or invalid line breaks [core/src/ps/tests/printer_tests.rs:43-54]().
3. **Pretty Mode Indentation**: In `PrinterMode::Pretty`, nested scopes (such as `while` loops inside functions) are indented recursively using configured tab characters [core/src/ps/tests/printer_tests.rs:57-66]().
4. **String and Escape Round-tripping**: Tests verify that special escape sequences (newlines, dollars, backticks, and control characters) are correctly handled and preserved in string literals during output generation [core/src/ps/tests/linter_tests.rs:18-37]().

Sources: `[core/src/ps/tests/printer_tests.rs:1-67]`, `[core/src/ps/tests/linter_tests.rs:1-37]()`

---

# Page: Front-ends and Bindings

# Front-ends and Bindings

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/README.md](crates/README.md)
- [crates/minusone-cli/Cargo.toml](crates/minusone-cli/Cargo.toml)
- [crates/minusone-cli/src/cli.rs](crates/minusone-cli/src/cli.rs)
- [crates/minusone-cli/src/main.rs](crates/minusone-cli/src/main.rs)

</details>



This page provides an overview of the consumer crates and bindings that expose the `minusone` core deobfuscation engine to external environments, including the command-line interface, browser/WASM environments, and Python workflows [crates/README.md:1-6](). 

The ecosystem provides three primary front-end packages located under the `crates/` directory:
- `minusone-cli`: A robust command-line utility for parsing files or base64 inputs, selecting languages, managing rules, and generating step traces [crates/README.md:1-4]().
- `minusonejs`: WebAssembly (WASM) bindings exposing core functions for browser integration and npm packaging [crates/README.md:1-5]().
- `pyminusone`: PyO3-based Python bindings allowing Python scripts to invoke deobfuscation pipelines [crates/README.md:1-6]().

```mermaid
graph TD
    sub-graph-frontends["Front-ends and Bindings Layer"]
        CLI["minusone-cli\ncrates/minusone-cli/src/main.rs"]
        WASM["minusonejs\ncrates/README.md"]
        PY["pyminusone\ncrates/README.md"]
    end

    Core["minusone Core Engine\ncore/"]

    CLI --> Core
    WASM --> Core
    PY --> Core

    style CLI fill:none,stroke:#000,stroke-width:1px
    style WASM fill:none,stroke:#000,stroke-width:1px
    style PY fill:none,stroke:#000,stroke-width:1px
    style Core fill:none,stroke:#000,stroke-width:1px
```
*Sources: [crates/README.md:1-6](), [crates/minusone-cli/src/main.rs:1-24]*

---

## 5.1. minusone-cli

The `minusone-cli` crate provides the primary command-line interface for the deobfuscator [crates/README.md:1-4](). Built using `clap`, it handles argument parsing, language detection (`Language::Powershell`, `Language::Javascript`), file reading, and flexible base64 input decoding with UTF-8 or UTF-16LE transformations [crates/minusone-cli/src/cli.rs:6-10](), [crates/minusone-cli/src/main.rs:27-151]().

For details on CLI arguments, language selection, base64/UTF-16 handling, custom rule application, and stepping output configurations, see [minusone-cli](#5.1).

*Sources: [crates/minusone-cli/src/cli.rs:1-122](), [crates/minusone-cli/src/main.rs:27-151]*

---

## 5.2. Step Tracing and HTML Trace Viewer

When execution stepping is requested via the CLI (`--step`), `minusone` records transformation metrics and intermediate states [crates/minusone-cli/src/cli.rs:106-120](). The `trace_view.rs` module and embedded HTML templates process these step structures into interactive visual representations [crates/minusone-cli/src/main.rs:6]().

For details on step tracing mechanisms, `steps_template.html`, and JSON/HTML export formats, see [Step Tracing and HTML Trace Viewer](#5.2).

*Sources: [crates/minusone-cli/src/main.rs:6](), [crates/minusone-cli/src/cli.rs:106-120]*

---

## 5.3. WASM / npm Bindings (minusonejs)

The `minusonejs` crate builds WebAssembly and JavaScript bindings that allow the deobfuscation engine to execute inside browsers or Node.js runtimes [crates/README.md:1-5](). It defines a WIT interface and packaging harness for npm distribution.

For details on the `minusonejs` library layout, WIT interfaces, and browser test harnesses, see [WASM / npm Bindings (minusonejs)](#5.3).

*Sources: [crates/README.md:1-5]*

---

## 5.4. Python Bindings (pyminusone)

The `pyminusone` crate implements Python bindings using PyO3, enabling direct calls from Python applications [crates/README.md:1-6](). It is built via `maturin` and `just`, utilizing a strict `uv` lockfile and automated CI workflows.

For details on PyO3 integration, build pipelines, usage examples, and CI configurations, see [Python Bindings (pyminusone)](#5.4).

*Sources: [crates/README.md:1-6]*

---

# Page: minusone-cli

# minusone-cli

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/minusone-cli/Cargo.toml](crates/minusone-cli/Cargo.toml)
- [crates/minusone-cli/README.md](crates/minusone-cli/README.md)
- [crates/minusone-cli/src/cli.rs](crates/minusone-cli/src/cli.rs)
- [crates/minusone-cli/src/main.rs](crates/minusone-cli/src/main.rs)
- [crates/minusone-cli/src/utils.rs](crates/minusone-cli/src/utils.rs)

</details>



## Purpose and Scope
`minusone-cli` is the command-line interface crate for the `minusone` deobfuscation engine [crates/minusone-cli/Cargo.toml:1-18](). It is built upon `clap` for command-line parsing [crates/minusone-cli/src/cli.rs:1-2]() and integrates with the language-agnostic core and language-specific backends (`minusone::js::backend::JavaScriptBackend` and `minusone::ps::backend::PowershellBackend`) [crates/minusone-cli/src/main.rs:1-17](). This page details argument parsing, language selection, base64 decoding with UTF-8/UTF-16LE handling, custom rule selection, step tracing export, and helper routines in `utils.rs`.

---

## CLI Arguments and Configuration (`cli.rs`)
The command-line interface configuration is defined in `crates/minusone-cli/src/cli.rs` using the `clap` parser derive macro [crates/minusone-cli/src/cli.rs:24-33](). The primary `Cli` struct governs input sources, debugging verbosity, target language selection, output formatting, rule sets, and step recording [crates/minusone-cli/src/cli.rs:33-121]().

Key configuration options include:
- `--path` (`path`): Specifies a file path to read script source code from [crates/minusone-cli/src/cli.rs:42-44]().
- `--input` (`input`): Accepts a raw base64-encoded string representing the obfuscated script [crates/minusone-cli/src/cli.rs:46-48]().
- `--lang` (`lang`): Selects the target language via the `Language` enum (`Powershell` or `Javascript`) [crates/minusone-cli/src/cli.rs:6-10](), [crates/minusone-cli/src/cli.rs:66-68]().
- `--printer` (`printer`): Configures output reconstruction formatting via the `PrinterMode` enum (`Pretty`, `Compact`, `Unchanged`) [crates/minusone-cli/src/cli.rs:12-17](), [crates/minusone-cli/src/cli.rs:70-72]().
- `--rules` (`rules`) and `--skip-rules` (`skip_rules`): Comma-separated rule lists to explicitly run or omit during deobfuscation [crates/minusone-cli/src/cli.rs:78-84]().
- `--utf` (`utf`): Toggles base64 decoding string encoding between UTF-8 and UTF-16LE [crates/minusone-cli/src/cli.rs:98-100]().
- `--step` (`step`), `--step-format` (`step_format`), `--step-output` (`step_output`), and `--step-all` (`step_all`): Control the recording and exporting of intermediate reduction steps [crates/minusone-cli/src/cli.rs:106-121]().

Sources: [crates/minusone-cli/src/cli.rs:1-121]()

---

## Language Selection and Input Handling
When executed, `main()` parses CLI parameters via `Cli::parse()` [crates/minusone-cli/src/main.rs:27-28](). If help is requested, it configures a `clap_help::Printer` with custom styles and usage examples [crates/minusone-cli/src/main.rs:29-58](). 

If a language is omitted when executing deobfuscation, the application logs an error and exits with code `1` [crates/minusone-cli/src/main.rs:74-84](). Rule listing requests (`--list`) query the available rules for the selected language via `get_available_rules` [crates/minusone-cli/src/main.rs:86-94](), [crates/minusone-cli/src/utils.rs:167-174]().

Input source acquisition distinguishes between raw file paths and base64 payloads [crates/minusone-cli/src/main.rs:113-151](). Base64 strings are decoded using a flexible engine `FLEXIBLE_B64` configured with `DecodePaddingMode::Indifferent` [crates/minusone-cli/src/main.rs:22-25](), [crates/minusone-cli/src/main.rs:129-130]().

Character encoding selection depends on the target language:
- For JavaScript, default base64 decoding expects UTF-8 unless `--utf` is provided.
- For PowerShell, default base64 decoding expects UTF-16LE unless `--utf` toggles it to UTF-8 [crates/minusone-cli/src/main.rs:119-122]().

```mermaid
graph TD
  Start["main()"] --> Parse["Cli::parse()"]
  Parse --> CheckLang{"cli.lang present?"}
  CheckLang -->|No| ExitErr["error! & process::exit(1)"]
  CheckLang -->|Yes| CheckInput{"cli.path vs cli.input"}
  CheckInput -->|Path provided| ReadFile["fs::read_to_string(&path)"]
  CheckInput -->|Base64 input provided| Base64Decode["FLEXIBLE_B64.decode()"]
  Base64Decode --> CheckEncoding{"Language & cli.utf"}
  CheckEncoding -->|Powershell / UTF-16| Utf16["String::from_utf16le()"]
  CheckEncoding -->|Javascript / UTF-8| Utf8["String::from_utf8()"]
  ReadFile --> SourceReady["Source String Ready"]
  Utf16 --> SourceReady
  Utf8 --> SourceReady
```
Sources: [crates/minusone-cli/src/main.rs:27-151](), [crates/minusone-cli/src/utils.rs:167-174]()

---

## Rule Selection and Execution Pipeline (`utils.rs`)
Once the source string is loaded, custom rules or skipped rules are parsed into lowercase collections [crates/minusone-cli/src/main.rs:153-160](). The execution flow delegates to helper functions in `utils.rs` depending on whether tracing (`--step`) is active [crates/minusone-cli/src/main.rs:163-192]().

The core execution functions defined in [crates/minusone-cli/src/utils.rs]() include:
- `run_deobf<B: DeobfuscationBackend>`: Runs standard deobfuscation without stepping traces. It invokes `DeobfuscateEngine::<B>::remove_extra` [crates/minusone-cli/src/utils.rs:47](), instantiates the engine from source [crates/minusone-cli/src/utils.rs:49](), applies custom rule sets, skip rule sets, or full runs [crates/minusone-cli/src/utils.rs:51-58](), and prints the final linted output [crates/minusone-cli/src/utils.rs:72-75]().
- `run_deobf_js_traced`: Executes JavaScript deobfuscation with step recording enabled [crates/minusone-cli/src/utils.rs:79-121](). It records removal passes, engine reduction iterations via `engine.deobfuscate_traced` [crates/minusone-cli/src/utils.rs:94](), and post-processing lint steps [crates/minusone-cli/src/utils.rs:108-113]().
- `run_deobf_ps_traced`: Executes PowerShell deobfuscation with step recording enabled [crates/minusone-cli/src/utils.rs:123-165](), mirroring the JavaScript trace pipeline using `PowershellBackend` [crates/minusone-cli/src/utils.rs:134-157]().

```mermaid
graph TD
  ExecDispatcher["main() match lang & step"] -->|Standard JS/PS| RunDeobf["run_deobf<B>()"]
  ExecDispatcher -->|Traced JS| RunJsTraced["run_deobf_js_traced()"]
  ExecDispatcher -->|Traced PS| RunPsTraced["run_deobf_ps_traced()"]
  
  RunDeobf --> EngineInit["DeobfuscateEngine::from_source()"]
  EngineInit --> ApplyRules{"Rule Selection"}
  ApplyRules -->|Custom Rules| CustomRun["deobfuscate_with_custom_ruleset()"]
  ApplyRules -->|Skip Rules| SkipRun["deobfuscate_without_custom_ruleset()"]
  ApplyRules -->|Default| FullRun["deobfuscate()"]
  
  RunJsTraced --> JsBackend["JavaScriptBackend::remove_extra_traced()"]
  JsBackend --> JsEngine["DeobfuscateEngine::deobfuscate_traced()"]
  JsEngine --> JsLint["JavaScriptBackend::lint_traced()"]
  JsLint --> WriteSteps["write_steps_output()"]
```
Sources: [crates/minusone-cli/src/main.rs:163-192](), [crates/minusone-cli/src/utils.rs:37-165]()

---

## Stepping Output and Tracing Helpers
When step tracing is enabled via `--step`, reduction steps collected during execution are serialized and exported to disk [crates/minusone-cli/src/utils.rs:20-35](). 

The helper function `write_steps_output` handles serialization:
- Depending on the `StepFormat` (`Html` or `Json`), it defaults output paths to `steps.html` or `steps.json` if `--step-output` is omitted [crates/minusone-cli/src/utils.rs:21-25]().
- HTML exports are rendered using `trace_view::render_html(source, steps)` [crates/minusone-cli/src/utils.rs:22]().
- JSON exports are rendered using `trace_view::render_json(source, steps)` [crates/minusone-cli/src/utils.rs:23]().
- File writing errors are caught and logged via `log::error!` [crates/minusone-cli/src/utils.rs:33]().

Sources: [crates/minusone-cli/src/utils.rs:20-35](), [crates/minusone-cli/src/cli.rs:123-127]()

---

# Page: Step Tracing and HTML Trace Viewer

# Step Tracing and HTML Trace Viewer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [core/src/js/step.rs](core/src/js/step.rs)
- [core/src/js/trace.rs](core/src/js/trace.rs)
- [core/src/ps/step.rs](core/src/ps/step.rs)
- [core/src/ps/trace.rs](core/src/ps/trace.rs)
- [core/src/step.rs](core/src/step.rs)
- [core/src/trace.rs](core/src/trace.rs)
- [crates/minusone-cli/assets/steps_template.html](crates/minusone-cli/assets/steps_template.html)
- [crates/minusone-cli/src/trace_view.rs](crates/minusone-cli/src/trace_view.rs)

</details>



This page covers the step-by-step deobfuscation tracing engine, data structures, and visualization formats in `minusone` (-1). It documents how changes are captured during tree traversal via `core/src/trace.rs` [core/src/trace.rs:1-97](), language-specific rule wrappers in `core/src/js/trace.rs` [core/src/js/trace.rs:1-71]() and `core/src/ps/trace.rs` [core/src/ps/trace.rs:1-71](), stepper iterators in `core/src/js/step.rs` [core/src/js/step.rs:1-167]() and `core/src/ps/step.rs` [core/src/ps/step.rs:1-167](), and how traces are serialized and rendered into standalone interactive HTML documents via `crates/minusone-cli/src/trace_view.rs` [crates/minusone-cli/src/trace_view.rs:1-189]() and `crates/minusone-cli/assets/steps_template.html` [crates/minusone-cli/assets/steps_template.html:1-246]().

---

## 1. The Core `Step` Data Model and Recording

The tracing infrastructure records every modification made to the script AST or its rendered source code as a sequence of `Step` items. Each `Step` captures the phase of deobfuscation, the rule name that triggered the change, the AST node kind, source byte ranges, and textual diffs (`old` vs `new`) [core/src/trace.rs:3-14]().

```rust
pub struct Step {
    pub phase: &'static str,
    pub rule: String,
    pub kind: &'static str,
    pub start: usize,
    pub end: usize,
    pub source: String,
    pub old: String,
    pub new: String,
    pub has_node_diff: bool,
}
```
*(Defined in [core/src/trace.rs:3-14]())*

Two core helper functions append steps to the trace buffer based on the nature of the transformation:
- `push_text_step`: Records full-text snapshots for pre-processing and post-processing passes (such as string escaping or dead code cleaning) [core/src/trace.rs:16-38]().
- `push_main_step`: Records fine-grained AST modifications during the main rule evaluation loop, identifying the exact node span and diff text [core/src/trace.rs:41-67]().

Fine-grained stepping relies on the `Walker` iterator in [core/src/step.rs:11-85](), which walks the tree-sitter node structure using pre-order traversal while managing enter/leave hooks and control flow states [core/src/step.rs:30-84]().

```mermaid
graph TD
    A["Tree Traversal Walker\ncore/src/step.rs:Walker"] -->| "Enter Node" | B["Control & Enter Hooks\ncore/src/step.rs:step"]
    B -->| "Leave Node & Check Changes" | C["LeaveStepOutcome / LeaveOutcome\ncore/src/step.rs:6-9"]
    C -->| "Transformation Applied" | D["Record Step\ncore/src/trace.rs:Step"]
    D --> E["Push Main Step\ncore/src/trace.rs:push_main_step"]
```
*Diagram 1: Natural language to code entity mapping for step generation.*  
Sources: [core/src/step.rs:11-85](), [core/src/trace.rs:3-67]()

---

## 2. Language-Specific Tracing and Steppers

Both JavaScript and PowerShell implement tracing variants of their rule sets and stepper iterators.

### Tracing Rule Sets
`TracingRuleSet` wraps the language-specific rule sets (`JavaScriptRuleSet` in [core/src/js/trace.rs:9-13]() and `PowershellRuleSet` in [core/src/ps/trace.rs:9-13]()). During the `leave` pass, they invoke `leave_traced` which linters the full AST via `Linter` and pushes a `Step` when modifications occur [core/src/js/trace.rs:36-70](), [core/src/ps/trace.rs:36-70]().

### Steppers
`JsStepper` ([core/src/js/step.rs:44-51]()) and `PsStepper` ([core/src/ps/step.rs:45-51]()) implement step-by-step execution. They utilize `self_cell` to self-reference the parsed syntax tree, storage, and `Walker` engine within a single safe structure [core/src/js/step.rs:27-34](), [core/src/ps/step.rs:28-35](). 

They iterate through three logical phases:
1. **Pre-processing (`pre`)**: Extra removal and initial transforms.
2. **Main Engine (`main`)**: Iterative rule applications on AST nodes via `Walker::step` [core/src/js/step.rs:103-144](), [core/src/ps/step.rs:103-144]().
3. **Post-processing (`post`)**: Final linter formatting passes [core/src/js/step.rs:160-167](), [core/src/ps/step.rs:160-167]().

Sources: [core/src/js/trace.rs:1-71](), [core/src/ps/trace.rs:1-71](), [core/src/js/step.rs:1-167](), [core/src/ps/step.rs:1-167]()

---

## 3. JSON Serialization, Keyframes, and Diff Optimization

The CLI module `crates/minusone-cli/src/trace_view.rs` converts a list of `Step` objects into an optimized JSON payload [crates/minusone-cli/src/trace_view.rs:110-176](). To handle large traces efficiently without duplicating entire source texts at every step, the serializer incorporates:

- **Keyframes**: Every `KEYFRAME_INTERVAL` (set to `25`) steps—or whenever the execution phase changes—the full source text snapshot is embedded in the JSON object (`"source": "..."`) [crates/minusone-cli/src/trace_view.rs:5-6, 125-127, 166-168]().
- **Delta Spans**: For intermediate steps, only diff coordinates (`dstart`, `dend`, `old`, `new`) are recorded, computed via prefix/suffix diff matching (`diff_span`, `locate_node_diff`) [crates/minusone-cli/src/trace_view.rs:24-86, 149-162]().

```rust
// Keyframe interval constant
const KEYFRAME_INTERVAL: usize = 25;
```
*(Defined in [crates/minusone-cli/src/trace_view.rs:5-6]())*

```mermaid
graph TD
    A["Raw Steps Slice\ncore/src/trace.rs:Step"] -->| "steps_to_json()" | B["crates/minusone-cli/src/trace_view.rs"]
    B -->| "Every 25 steps / Phase Change" | C["Embed Full Keyframe\nsource property"]
    B -->| "Intermediate Steps" | D["Compute Diff Span\ndstart, dend, old, new"]
    C --> E["Base64 Encode JSON\nSTANDARD.encode()"]
    D --> E
    E --> F["Inject into HTML Template\nassets/steps_template.html"]
```
*Diagram 2: Natural language to code entity mapping for trace serialization.*  
Sources: [crates/minusone-cli/src/trace_view.rs:1-189](), [crates/minusone-cli/assets/steps_template.html:1-185]()

Sources: [crates/minusone-cli/src/trace_view.rs:1-189]()

---

## 4. HTML Trace Viewer & Client-Side Reconstruction

The HTML trace viewer template `crates/minusone-cli/assets/steps_template.html` provides a self-contained, interactive single-page application [crates/minusone-cli/assets/steps_template.html:1-246](). It embeds the base64-encoded JSON trace string via the `__STEPS_B64__` placeholder [crates/minusone-cli/src/trace_view.rs:180-185]().

### Key Frontend Components
- **Base64 Decoding & Parsing**: Decodes the embedded trace payload into JavaScript objects on load (`b64ToUtf8`, `JSON.parse`) [crates/minusone-cli/assets/steps_template.html:189-196]().
- **Incremental Text Reconstruction (`reconstruct`)**: Reconstructs the source text at any step index $i$ by using the nearest preceding keyframe `source` or applying string slices (`prev.slice(...) + step.new + prev.slice(...)`) memoized in `resolvedCache` [crates/minusone-cli/assets/steps_template.html:202-216]().
- **Interactive Controls**: Features a timeline slider (`#slider`), step navigation buttons (`#prev`, `#next`), a filter toggle for unchanged steps (`#showNoop`), and a live diff bar showing exact additions and deletions [crates/minusone-cli/assets/steps_template.html:162-184, 243-246]().
- **AST Node Highlighting**: Automatically highlights the transformed byte ranges in the code viewer (`<mark>`) [crates/minusone-cli/assets/steps_template.html:143-149]().

Sources: [crates/minusone-cli/assets/steps_template.html:1-246](), [crates/minusone-cli/src/trace_view.rs:180-185]()

---

# Page: WASM / npm Bindings (minusonejs)

# WASM / npm Bindings (minusonejs)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [core/src/tree.rs](core/src/tree.rs)
- [crates/minusonejs/Cargo.toml](crates/minusonejs/Cargo.toml)
- [crates/minusonejs/README.md](crates/minusonejs/README.md)
- [crates/minusonejs/justfile](crates/minusonejs/justfile)
- [crates/minusonejs/package.json](crates/minusonejs/package.json)
- [crates/minusonejs/src/lib.rs](crates/minusonejs/src/lib.rs)
- [crates/minusonejs/tests/www/index.html](crates/minusonejs/tests/www/index.html)
- [crates/minusonejs/tests/www/justfile](crates/minusonejs/tests/www/justfile)
- [crates/minusonejs/wit/ditto.wit](crates/minusonejs/wit/ditto.wit)
- [crates/pyminusone/Cargo.toml](crates/pyminusone/Cargo.toml)
- [crates/pyminusone/src/lib.rs](crates/pyminusone/src/lib.rs)

</details>



The `minusonejs` crate provides WebAssembly (WASM) and npm package bindings for the `minusone` deobfuscation engine. It bridges the core Rust library (`core/`) to JavaScript and TypeScript environments (such as web browsers and Node.js) using the WebAssembly Component Model and `wit-bindgen`.

---

### 1. WIT Interface Definition (`ditto.wit`)

The interface between the WebAssembly guest module and the JavaScript host is defined using the WebAssembly Interface Type (WIT) language. The definition resides in `crates/minusonejs/wit/ditto.wit`.

The WIT file defines the `airbus-cert:minusone` package containing a `trace` interface and a `minusone` world. The `trace` interface exposes a `trace-step` record containing execution metadata (`phase`, `rule`, `kind`, `start`, `end`, `source`, `old`, `new`), a `stepper` resource with a `next()` method, and a `new-stepper` constructor function. The `minusone` world exports functions for language discovery (`get-languages`) and various deobfuscation modes (`deobfuscate`, `deobfuscate-with`, `deobfuscate-without`), along with the `trace` interface.

```mermaid
graph TD
    subgraph "WIT Interface (ditto.wit)"
        W["world minusone"] --> E1["get-languages()"]
        W --> E2["deobfuscate()"]
        W --> E3["deobfuscate-with()"]
        W --> E4["deobfuscate-without()"]
        W --> I["interface trace"]
        I --> R1["record trace-step"]
        I --> Res["resource stepper { next() }"]
        I --> Fn["new-stepper()"]
    end
    
    Sources: [crates/minusonejs/wit/ditto.wit:1-28]()
```

Sources: [crates/minusonejs/wit/ditto.wit:1-28]()

---

### 2. Rust Implementation (`lib.rs`)

The core logic of the WASM bindings is implemented in `crates/minusonejs/src/lib.rs`. It imports core components from `minusone` and implements the generated `Guest` traits.

#### Error Handling and Conversion
`MinusonejsError` unifies internal engine errors (`minusone::error::Error`) and host/JavaScript-specific string errors into a single type implementing `Display` [crates/minusonejs/src/lib.rs:11-27]().

#### Deobfuscation Pipeline Execution
Deobfuscation is driven by `run_deobf<B: DeobfuscationBackend>` [crates/minusonejs/src/lib.rs:43-71](). It performs:
1. Removal of extra formatting tokens via `DeobfuscateEngine::<B>::remove_extra(source, false)` [crates/minusonejs/src/lib.rs:51-52]().
2. Engine instantiation from the cleaned source via `DeobfuscateEngine::<B>::from_source(&cleaned)` [crates/minusonejs/src/lib.rs:53-54]().
3. Rule application: either custom rules via `deobfuscate_with_custom_ruleset` [crates/minusonejs/src/lib.rs:56-59](), skipped rules via `deobfuscate_without_custom_ruleset` [crates/minusonejs/src/lib.rs:60-63](), or default deobfuscation via `deobfuscate` [crates/minusonejs/src/lib.rs:65-67]().
4. Final reconstruction/linting via `engine.lint(false)` [crates/minusonejs/src/lib.rs:70]().

#### Stepper Resource Wrapper
To support step-by-step interactive debugging in JavaScript, `StepperResource` wraps `CoreStepper` inside a `RefCell` and implements the generated `exports::airbus_cert::minusone::trace::GuestStepper` trait [crates/minusonejs/src/lib.rs:158-174]().

```mermaid
graph TD
    JS["JavaScript Host Caller"] -->|"deobfuscate(source, language)"| G["Minusone::deobfuscate"]
    G -->|"match language"| RD["run_deobf<B>"]
    RD --> S["DeobfuscateEngine::<B>::remove_extra"]
    S --> FS["DeobfuscateEngine::<B>::from_source"]
    FS --> DO["engine.deobfuscate()"]
    DO --> L["engine.lint(false)"]
    L -->|"Result<String, MinusonejsError>"| JS
    
    JS -->|"trace.new_stepper(source, lang, all)"| NS["Minusone::new_stepper"]
    NS --> RS["StepperResource"]
    RS --> CS["CoreStepper"]

    Sources: [crates/minusonejs/src/lib.rs:43-200]()
```

Sources: [crates/minusonejs/src/lib.rs:1-200]()

---

### 3. Build and Packaging Pipeline

The build infrastructure uses cargo components and the `@bytecodealliance/jco` toolchain to compile Rust code into a WASI preview2 WebAssembly component and transpile it into an ES module.

#### Justfile Recipes
The `justfile` orchestrates fetching the WASI SDK (v27), building the release component targeting `wasm32-wasip2`, and transpiling the output [crates/minusonejs/justfile:1-54]().

| Recipe | Description | Sources |
| :--- | :--- | :--- |
| `build` | Downloads WASI SDK if missing, builds WASI component, and transpiles to target package directory. | [crates/minusonejs/justfile:16-16]() |
| `build_wasip2` | Runs `cargo component build --release --target=wasm32-wasip2`. | [crates/minusonejs/justfile:36-38]() |
| `transpile` | Invokes `jco transpile` on the generated `.wasm` binary to output ESM bindings and copy `package.json`. | [crates/minusonejs/justfile:39-47]() |
| `serve` | Prepares browser build and serves test assets. | [crates/minusonejs/justfile:23-25]() |

Sources: [crates/minusonejs/justfile:1-54](), [crates/minusonejs/package.json:1-20]()

---

### 4. Browser Test Harness

The browser test harness (`crates/minusonejs/tests/www/index.html`) demonstrates integration of the transpiled ES module (`minusonejs.js`) in a browser environment [crates/minusonejs/tests/www/index.html:1-96]().

It tests:
- Language detection via `getLanguages()` [crates/minusonejs/tests/www/index.html:10]().
- Full deobfuscation via `deobfuscate()` [crates/minusonejs/tests/www/index.html:11]().
- Restricted rule application via `deobfuscateWithout()` [crates/minusonejs/tests/www/index.html:12]().
- Live step-by-step execution using `trace.newStepper()` in an asynchronous rendering loop [crates/minusonejs/tests/www/index.html:43-67]().

Sources: [crates/minusonejs/tests/www/index.html:1-96]()

---

# Page: Python Bindings (pyminusone)

# Python Bindings (pyminusone)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [crates/pyminusone/.github/workflows/CI.yml](crates/pyminusone/.github/workflows/CI.yml)
- [crates/pyminusone/README.md](crates/pyminusone/README.md)
- [crates/pyminusone/justfile](crates/pyminusone/justfile)
- [crates/pyminusone/test.py](crates/pyminusone/test.py)
- [crates/pyminusone/uv.lock](crates/pyminusone/uv.lock)
- [devenv.nix](devenv.nix)
- [justfile](justfile)

</details>



The `pyminusone` package provides Python bindings for the `minusone` deobfuscation engine, exposing core language deobfuscation capabilities (`javascript` and `powershell`) to the Python ecosystem, notably for integration into Jupyter notebooks and interactive analysis pipelines [README.md:22-25] [crates/pyminusone/README.md:1-3]. 

---

## Architecture and Data Flow

The Python bindings bridge high-level Python code to the Rust-based `minusone` core via PyO3, translating string inputs and rule configurations into calls to the core deobfuscation engines.

```mermaid
graph TD
    PythonUser["PythonScript / Jupyter"] --> PyMinusOne["pyminusone Module"]
    PyMinusOne --> PyO3Bridge["PyO3 Rust Bindings"]
    PyO3Bridge --> CoreEngine["minusone Core Engine"]
    CoreEngine --> JSBackend["JavaScript Subsystem"]
    CoreEngine --> PSBackend["Powershell Subsystem"]
```

Sources: [README.md:22-25](), [crates/pyminusone/README.md:1-3]()

---

## Build System, Development Environment, and Maturin

The `pyminusone` crate is configured as a PyO3 project built using `maturin`. Development orchestration is handled via `just` recipes located in the crate-level and workspace-level configuration files [crates/pyminusone/justfile:1-11] [justfile:1-6].

Environment provisioning is defined in `devenv.nix`, which integrates Python, `uv` virtual environments, and the `maturin` toolchain [devenv.nix:15-24]. The build and test tasks are invoked via `just`:
* Building the Python wheel: `just py build` [README.md:28-34]
* Running test suites: `just py test` [crates/pyminusone/justfile:6-8]

```mermaid
graph TD
    JustfileRoot["justfile"] --> JustfilePy["crates/pyminusone/justfile"]
    JustfilePy --> MaturinBuild["maturin build"]
    MaturinBuild --> WheelTarget["target/wheels/*"]
    WheelTarget --> UvPublish["uv publish"]
    JustfilePy --> UvTest["uv run test.py"]
```

Sources: [devenv.nix:15-24](), [crates/pyminusone/justfile:1-10](), [justfile:1-6]()

---

## Python API Usage and Test Assertions

The package exposes several functions to handle script deobfuscation, language selection, selective rule inclusions/exclusions, and HTML trace rendering [crates/pyminusone/README.md:40-55] [crates/pyminusone/test.py:1-20].

Core functions accessible via the module include:
* `pyminusone.deobfuscate(language, code)`: Deobfuscates code using default rules [crates/pyminusone/test.py:6-10].
* `pyminusone.deobfuscate_with(language, code, rules)`: Deobfuscates code enforcing a specific list of rules [crates/pyminusone/test.py:7-11].
* `pyminusone.deobfuscate_without(language, code, rules)`: Deobfuscates code omitting specified rules [crates/pyminusone/test.py:8-12].
* `pyminusone.deobfuscate_powershell_html(code)`: Renders deobfuscated PowerShell output as formatted HTML [crates/pyminusone/README.md:48-55].

Sources: [crates/pyminusone/README.md:40-54](), [crates/pyminusone/test.py:1-20]()

---

## Dependency Management and CI/CD Pipelines

Dependency resolution and locking for the Python environment are managed via `uv` through `uv.lock` [crates/pyminusone/uv.lock:1-7]. 

Automated cross-platform building, testing, and releasing are managed via GitHub Actions workflow definitions generated via `maturin generate-ci github` [crates/pyminusone/.github/workflows/CI.yml:1-121]. The workflow matrix spans:
* **Linux**: Targets `x86_64`, `x86`, `aarch64`, `armv7`, `s390x`, `ppc64le` [crates/pyminusone/.github/workflows/CI.yml:22-26].
* **Windows**: Targets `x64`, `x86` [crates/pyminusone/.github/workflows/CI.yml:45-49].
* **macOS**: Targets `x86_64`, `aarch64` [crates/pyminusone/.github/workflows/CI.yml:68-72].
* **Release Job**: Automatically publishes generated wheels to PyPI upon git tag creation [crates/pyminusone/.github/workflows/CI.yml:105-121].

Sources: [crates/pyminusone/uv.lock:1-7](), [crates/pyminusone/.github/workflows/CI.yml:1-120]()

---

# Page: Testing and Release Infrastructure

# Testing and Release Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/cargo_test.yml](.github/workflows/cargo_test.yml)
- [.github/workflows/js_build.yml](.github/workflows/js_build.yml)
- [.github/workflows/py_build.yml](.github/workflows/py_build.yml)

</details>



## Purpose and Scope

The testing and release infrastructure of `minusone` ensures correctness, stability, and automated distribution across its core language engines and consumer packages. The test architecture is divided into language-specific suites for JavaScript (`core/src/js/tests`) and PowerShell (`core/src/ps/tests`), verifying individual rule modules, helper macros, and complex end-to-end scenarios such as JSFuck deobfuscation. 

Release and integration workflows are automated using GitHub Actions and managed through containerized environments (`devenv` and Nix), compiling the core Rust engine, building WebAssembly (`minusonejs`), and packaging Python bindings (`pyminusone`).

Sources: [.github/workflows/cargo_test.yml:1-21](), [.github/workflows/js_build.yml:1-22](), [.github/workflows/py_build.yml:1-22]()

```mermaid
graph TD
    A["GitHubActions"] -->|TriggeredByPush| B["cargo_test.yml"]
    A -->|TriggeredByPush| C["js_build.yml"]
    A -->|TriggeredByPush| D["py_build.yml"]
    B -->|RunsDevenvTest| E["RustCoreTests"]
    C -->|RunsJustJsBuild| F["MinusonejsWasm"]
    D -->|RunsJustPyBuild| G["PyminusonePackage"]

    classDef default fill:none,stroke:#000,stroke-width:1px;
```
*Diagram 1: Overview of Testing and CI Workflows*

Sources: [.github/workflows/cargo_test.yml:1-21](), [.github/workflows/js_build.yml:1-22](), [.github/workflows/py_build.yml:1-22]()

---

## 6.1. JavaScript Test Suite

The JavaScript test suite validates the correctness of primitive evaluation, composite structures, control flow simulation, and expression reduction rules. Located under `core/src/js/tests`, it utilizes custom helper macros and file-based test cases for individual rule modules as well as complex end-to-end deobfuscation samples including JSFuck payloads.

For details, see [JavaScript Test Suite](#6.1).

Sources: [.github/workflows/cargo_test.yml:1-21]()

---

## 6.2. PowerShell Test Suite

The PowerShell test suite ensures that language-specific rules for strings, casts, comparisons, cmdlets, encoding, and control flow constructs correctly simplify obfuscated scripts. Located under `core/src/ps/tests`, it maps test coverage directly to individual rule modules within the PowerShell deobfuscation subsystem.

For details, see [PowerShell Test Suite](#6.2).

Sources: [.github/workflows/cargo_test.yml:1-21]()

---

## 6.3. CI/CD and Publishing

Continuous integration and publishing are driven by GitHub Actions workflows that execute cargo unit tests within a reproducible Nix/devenv environment, test WASM and Python package builds, and coordinate crate, npm, and PyPI distributions. 

- Cargo tests are executed via `devenv test` in [.github/workflows/cargo_test.yml:1-21]().
- JavaScript bindings (`minusonejs`) are built and tested using `just js build` inside [.github/workflows/js_build.yml:1-22]().
- Python bindings (`pyminusone`) are validated via `just py build` inside [.github/workflows/py_build.yml:1-22]().

For details, see [CI/CD and Publishing](#6.3).

Sources: [.github/workflows/cargo_test.yml:1-21](), [.github/workflows/js_build.yml:1-22](), [.github/workflows/py_build.yml:1-22]()

```mermaid
graph TD
    subgraph "Code Entity Space"
        W1["cargo_test.yml"]
        W2["js_build.yml"]
        W3["py_build.yml"]
    end
    
    subgraph "Infrastructure Layer"
        Nix["DevenvNixEnvironment"]
        Just["JustfileRecipes"]
    end

    W1 -->|Invokes| Nix
    W2 -->|Invokes| Nix
    W3 -->|Invokes| Nix
    Nix -->|Executes| Just
    Just -->|Builds| RustCore["CargoTestSuit"]
    Just -->|Builds| WasmPkg["minusonejs"]
    Just -->|Builds| PyPkg["pyminusone"]

    classDef default fill:none,stroke:#000,stroke-width:1px;
```
*Diagram 2: CI/CD Pipeline Code Entities and Environment Mapping*

Sources: [.github/workflows/cargo_test.yml:1-21](), [.github/workflows/js_build.yml:1-22](), [.github/workflows/py_build.yml:1-22]()

---

# Page: JavaScript Test Suite

# JavaScript Test Suite

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [core/src/js/tests/comparator_tests.rs](core/src/js/tests/comparator_tests.rs)
- [core/src/js/tests/jsfuck_tests.rs](core/src/js/tests/jsfuck_tests.rs)
- [core/src/js/tests/objectify_tests.rs](core/src/js/tests/objectify_tests.rs)

</details>



## Purpose and Scope

The JavaScript test suite, located under `core/src/js/tests/`, verifies the correctness of individual deobfuscation rules, operator semantics, built-in method resolutions, and end-to-end deobfuscation pipelines [core/src/js/tests/jsfuck_tests.rs:1-177](). It ensures that heavily obfuscated code constructs—ranging from basic arithmetic and strict/loose equality checks to complex JSFuck encodings and object property resolution—are correctly reduced to clean, readable JavaScript code.

---

## Test Infrastructure and Helper Patterns

Each test file in the JavaScript subsystem implements local test helper functions (typically named `deobfuscate` or `deobfuscate_comparator`) that encapsulate the tree construction, rule application, and output linting phases [core/src/js/tests/jsfuck_tests.rs:26-80](), [core/src/js/tests/objectify_tests.rs:9-22](), [core/src/js/tests/comparator_tests.rs:10-25](). 

These helpers follow a standardized data flow:
1. Parse the raw input string into a syntax tree using `build_javascript_tree` or `build_javascript_tree_for_storage` [core/src/js/tests/jsfuck_tests.rs:27-32]().
2. Apply mandatory pre-processing transformations (such as `BracketToMember`) if needed [core/src/js/tests/jsfuck_tests.rs:28-30]().
3. Apply a tuple of rule mutations (`apply_mut`) representing the active deobfuscation pass [core/src/js/tests/jsfuck_tests.rs:33-75]().
4. Run the `Linter` pass to reconstruct the source text from the reduced tree [core/src/js/tests/linter.rs:1](), [core/src/js/tests/jsfuck_tests.rs:77-80]().

```mermaid
graph TD
    "InputString"["Input Obfuscated String"] --> "StorageParse"["build_javascript_tree_for_storage"]
    "StorageParse" --> "PreProcess"["BracketToMember apply"]
    "PreProcess" --> "FullParse"["build_javascript_tree"]
    "FullParse" --> "RuleTuple"["apply_mut Rule Tuple"]
    "RuleTuple" --> "LinterPass"["Linter apply"]
    "LinterPass" --> "OutputString"["Deobfuscated Output String"]
```
*Sources: [core/src/js/tests/jsfuck_tests.rs:26-80](), [core/src/js/tests/objectify_tests.rs:9-22](), [core/src/js/tests/comparator_tests.rs:10-25]()*

---

## Per-Rule and Subsystem Tests

Isolated test modules target specific subsystems to guarantee fine-grained rule correctness:

- **Comparators (`comparator_tests.rs`)**: Verifies strict equality (`StrictEq`), loose equality (`LooseEq`), inequality, and ordinal comparisons (`CmpOrd`) across matching and cross-type operands (e.g., strings vs. numbers, booleans vs. numbers) [core/src/js/tests/comparator_tests.rs:27-97]().
- **Objects and String Builtins (`objectify_tests.rs`)**: Tests property resolution (`ObjectField`), object synthesis (`ParseObject`), and string manipulation methods/tags (such as `.length`, `.big()`, `.blink()`, `.bold()`, and `.fontcolor()`) [core/src/js/tests/objectify_tests.rs:24-52]().

```mermaid
graph TD
    subgraph "TestSubsystems"
        A["comparator_tests.rs"] --> B["StrictEq & LooseEq & CmpOrd"]
        C["objectify_tests.rs"] --> D["ParseObject & ObjectField & StringBuiltins"]
    end
```
*Sources: [core/src/js/tests/comparator_tests.rs:1-97](), [core/src/js/tests/objectify_tests.rs:1-53]()*

---

## JSFuck End-to-End Tests (`jsfuck_tests.rs`)

The `jsfuck_tests.rs` file provides comprehensive end-to-end integration tests for extreme obfuscation techniques such as JSFuck, where code is constructed using only six characters: `[`, `]`, `(`, `)`, `+`, and `!`.

### Key Test Categories

1. **Lower Alphabet Derivation (`test_lower_alphabet`)**: Validates that expressions like `(false+[])[1]` or `([]['entries']()+'')[2]` successfully resolve to exact single-character string literals (e.g., `'a'`, `'b'`, `'c'`) [core/src/js/tests/jsfuck_tests.rs:83-110]().
2. **JSFuck Level Nine (`test_jsfuck_level_nine`)**: Tests dynamic code evaluation patterns using `Function(...)` constructors, hex escapes (`\x41\x42`), and unicode escapes (`\u0041`, `\u20ac`) [core/src/js/tests/jsfuck_tests.rs:113-147]().
3. **Octal and Special Escapes**: Verifies runtime string assembly via octal escapes (`\164`) and empty regular expression source coercions (`RegExp()`) [core/src/js/tests/jsfuck_tests.rs:150-172]().
4. **Boolean and Specials Evaluation**: Asserts reductions for `![]` (`false`), `!![]` (`true`), and `[][[]]` (`undefined`) [core/src/js/tests/jsfuck_tests.rs:174-177]().

```mermaid
graph TD
    subgraph "CodeEntitySpace"
        JSFuckFile["jsfuck_tests.rs"] --> Deobf["deobfuscate"]
        Deobf --> TreeBuilder["build_javascript_tree"]
        Deobf --> RuleList["JsFuckLevelNine, ParseInt, ParseString, StringBuiltins, FnCall"]
        Deobf --> Printer["Linter"]
    end
```
*Sources: [core/src/js/tests/jsfuck_tests.rs:1-177]()*

---

# Page: PowerShell Test Suite

# PowerShell Test Suite

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [core/src/ps/cmdlets.rs](core/src/ps/cmdlets.rs)
- [core/src/ps/linter.rs](core/src/ps/linter.rs)
- [core/src/ps/tests/cmdlets_tests.rs](core/src/ps/tests/cmdlets_tests.rs)
- [core/src/ps/tests/comparison_tests.rs](core/src/ps/tests/comparison_tests.rs)
- [core/src/ps/tests/compression_tests.rs](core/src/ps/tests/compression_tests.rs)
- [core/src/ps/tests/join_tests.rs](core/src/ps/tests/join_tests.rs)
- [core/src/ps/tests/mod.rs](core/src/ps/tests/mod.rs)
- [core/src/ps/tests/var_tests.rs](core/src/ps/tests/var_tests.rs)

</details>



## Purpose and Scope

The `core/src/ps/tests` directory contains the integration and unit test suite for the PowerShell deobfuscation subsystem (`core/src/ps/`) [core/src/ps/tests/mod.rs:1-19](). This test suite validates individual language rule modules (such as expression parsing, control flow, cmdlet resolution, compression, and variable tracking) by feeding obfuscated PowerShell snippets through the tree-sitter parser, applying rule pipelines, executing linters, and asserting exact deobfuscated string outputs [core/src/ps/tests/cmdlets_tests.rs:9-20](), [core/src/ps/tests/comparison_tests.rs:10-24](), [core/src/ps/tests/var_tests.rs:17-39]().

Sources:
- `core/src/ps/tests/mod.rs:1-20`
- `core/src/ps/tests/cmdlets_tests.rs:9-20`
- `core/src/ps/tests/comparison_tests.rs:10-24`
- `core/src/ps/tests/var_tests.rs:17-39`

---

## Test Suite Organization

The test suite is structured into dedicated submodule files mirroring the production rule modules under `core/src/ps/` [core/src/ps/tests/mod.rs:1-19](). Each test file declares a test module (`#[cfg(test)] mod ...`) that implements a local helper function to parse, transform, and lint PowerShell text [core/src/ps/tests/cmdlets_tests.rs:1-20](), [core/src/ps/tests/comparison_tests.rs:1-24](), [core/src/ps/tests/join_tests.rs:1-32]().

| Test File | Target Subsystem / Rule Module | Key Files Tested |
| :--- | :--- | :--- |
| `core/src/ps/tests/access_tests.rs` [core/src/ps/tests/mod.rs:1]() | Member and hash/array access | `core/src/ps/access.rs` |
| `core/src/ps/tests/array_tests.rs` [core/src/ps/tests/mod.rs:2]() | Array literals and expressions | `core/src/ps/array.rs` |
| `core/src/ps/tests/bool_tests.rs` [core/src/ps/tests/mod.rs:3]() | Boolean parsing and logic | `core/src/ps/bool.rs` |
| `core/src/ps/tests/cast_tests.rs` [core/src/ps/tests/mod.rs:4]() | Type casting | `core/src/ps/typing.rs` |
| `core/src/ps/tests/cmdlets_tests.rs` [core/src/ps/tests/mod.rs:5]() | Cmdlet resolution & wildcards | `core/src/ps/cmdlets.rs` [core/src/ps/cmdlets.rs:75-104]() |
| `core/src/ps/tests/comparison_tests.rs` [core/src/ps/tests/mod.rs:6]() | Comparison operators | `core/src/ps/bool.rs` |
| `core/src/ps/tests/compression_tests.rs` [core/src/ps/tests/mod.rs:7]() | Stream decompression / GZip / Deflate | `core/src/ps/compression.rs` [core/src/ps/tests/compression_tests.rs:4-11]() |
| `core/src/ps/tests/crypto_tests.rs` [core/src/ps/tests/mod.rs:8]() | Cryptographic utilities | `core/src/ps/crypto.rs` |
| `core/src/ps/tests/encoding_tests.rs` [core/src/ps/tests/mod.rs:9]() | Base64 and byte encodings | `core/src/ps/encoding.rs` |
| `core/src/ps/tests/foreach_tests.rs` [core/src/ps/tests/mod.rs:10]() | Foreach loops | `core/src/ps/foreach.rs` |
| `core/src/ps/tests/integer_tests.rs` [core/src/ps/tests/mod.rs:11]() | Integer arithmetic | `core/src/ps/integer.rs` |
| `core/src/ps/tests/join_tests.rs` [core/src/ps/tests/mod.rs:12]() | String and array joining | `core/src/ps/join.rs` [core/src/ps/tests/join_tests.rs:8-11]() |
| `core/src/ps/tests/linter_tests.rs` [core/src/ps/tests/mod.rs:13]() | Output reconstruction & formatting | `core/src/ps/linter.rs` [core/src/ps/linter.rs:30-39]() |
| `core/src/ps/tests/loops_tests.rs` [core/src/ps/tests/mod.rs:14]() | While/for loop unwinding | `core/src/ps/loops.rs` |
| `core/src/ps/tests/method_tests.rs` [core/src/ps/tests/mod.rs:15]() | Method invocations | `core/src/ps/method.rs` |
| `core/src/ps/tests/printer_tests.rs` [core/src/ps/tests/mod.rs:16]() | Printer modes | `core/src/printer.rs` |
| `core/src/ps/tests/string_tests.rs` [core/src/ps/tests/mod.rs:17]() | String unescaping & templates | `core/src/ps/string.rs` |
| `core/src/ps/tests/switch_tests.rs` [core/src/ps/tests/mod.rs:18]() | Switch statement evaluation | `core/src/ps/switch.rs` |
| `core/src/ps/tests/var_tests.rs` [core/src/ps/tests/mod.rs:19]() | Variable propagation & scopes | `core/src/ps/var.rs` [core/src/ps/tests/var_tests.rs:15-15]() |

Sources:
- `core/src/ps/tests/mod.rs:1-20`
- `core/src/ps/cmdlets.rs:75-104`
- `core/src/ps/linter.rs:30-39`
- `core/src/ps/tests/compression_tests.rs:4-11`
- `core/src/ps/tests/join_tests.rs:8-11`
- `core/src/ps/tests/var_tests.rs:15-15`

---

## Testing Pipeline Architecture

To bridge Natural Language Space with Code Entity Space, the diagram below illustrates how test inputs flow through tree construction, rule application strategies, and linting reconstructions.

```mermaid
graph TD
    Input[""ObfuscatedPowerShellInputString""] --> Build[""build_powershell_tree(input)""]
    Build --> Tree[""Tree<Powershell>""]
    Tree --> Apply[""tree.apply_mut_with_strategy(&mut rules, PowershellStrategy)""]
    Apply --> Rules[""Rule Modules (Forward, WildcardCmdlet, ParseInt, Var)""]
    Rules --> Lint[""tree.apply(&mut Linter::default())""]
    Lint --> Output[""linter.output (NormalizedString)""]

    subCode[""Code Entity Mapping""]
    Build -.->|"Calls"| fnBuild[""crate::ps::build_powershell_tree""]
    Rules -.->|"Executes"| traitRule[""crate::rule::RuleMut""]
    Lint -.->|"Evaluates"| structLinter[""crate::ps::linter::Linter""]
```
Sources:
- `core/src/ps/tests/cmdlets_tests.rs:9-20`
- `core/src/ps/tests/var_tests.rs:17-39`
- `core/src/ps/linter.rs:30-47`

---

## Module Test Breakdown and Coverage

### 1. Cmdlets and Wildcards (`cmdlets_tests.rs`)
The cmdlet testing module validates embedded Windows and Unix cmdlet dictionaries, wildcard expansion logic, and backtick escape normalization [core/src/ps/tests/cmdlets_tests.rs:22-71]().
* **Cmdlet Parsing**: Validates `parse_cmdlet_names` skipping malformed lines and extracting valid aliases and functions [core/src/ps/tests/cmdlets_tests.rs:23-29]().
* **Wildcard Resolution**: Tests `resolve_wildcard_cmdlet` for unambiguous matches (e.g., resolving `G*t-Ch*dItem` to `Get-ChildItem`), ambiguous matches returning `None`, and no-wildcard inputs [core/src/ps/tests/cmdlets_tests.rs:32-47]().
* **Backtick In-Name Normalization**: Asserts that `WildcardCmdlet` and `Linter` correctly strip backticks within command names such as `Write-`Host` or `Wr`ite`-`H`o`st` [core/src/ps/tests/cmdlets_tests.rs:58-66]().

Sources:
- `core/src/ps/tests/cmdlets_tests.rs:22-71`
- `core/src/ps/cmdlets.rs:19-63`

### 2. Comparisons (`comparison_tests.rs`)
The comparison test suite ensures correct type coercion and relational operator evaluation across strings, integers, and booleans [core/src/ps/tests/comparison_tests.rs:27-180]().
* **Homogeneous Comparisons**: Verifies string, integer, and boolean operators (`-eq`, `-ne`, `-gt`, `-ge`, `-lt`, `-le`) evaluate to exact `$true` or `$false` AST nodes [core/src/ps/tests/comparison_tests.rs:27-112]().
* **Mixed Comparisons**: Tests strict cross-type behaviors, such as string-to-number comparisons (`'5' -eq 5`), lexicographic vs numeric conversions (`'9' -gt 10`), and empty string evaluations [core/src/ps/tests/comparison_tests.rs:116-180]().

Sources:
- `core/src/ps/tests/comparison_tests.rs:27-180`

### 3. String and Array Joins (`join_tests.rs`)
Tests string concatenation, array joining, and method invocation mappings [core/src/ps/tests/join_tests.rs:34-84]().
* **Join Operators**: Tests `-join` with array literals, string arrays, index slices (`("foobar")[0,1,2] -join ''`), and numeric arrays [core/src/ps/tests/join_tests.rs:35-52]() & [core/src/ps/tests/join_tests.rs:71-83]().
* **Static String Methods**: Validates `[string]::join` evaluations with and without separators [core/src/ps/tests/join_tests.rs:55-68]().

Sources:
- `core/src/ps/tests/join_tests.rs:34-84`

### 4. Compression and Encoding (`compression_tests.rs`)
Validates archive decompression wrappers and Base64 stream pipelines [core/src/ps/tests/compression_tests.rs:32-62]().
* **Stream Decoders**: Tests GZip, Deflate, and ZLib stream decompressions using base64-encoded memory streams combined with `StreamReadToEnd` [core/src/ps/tests/compression_tests.rs:33-48]().
* **Mode Guarding**: Asserts that explicit `CompressionMode::Compress` blocks are not erroneously decompressed [core/src/ps/tests/compression_tests.rs:59-62]().

Sources:
- `core/src/ps/tests/compression_tests.rs:32-62`

### 5. Variable Tracking and Scope (`var_tests.rs`)
Tests scope tracking, static replacements, conditional branch propagation, and assignment operators [core/src/ps/tests/var_tests.rs:41-352]().
* **Static Replacements**: Replaces known constant variables with literal values prior to execution [core/src/ps/tests/var_tests.rs:42-47]().
* **Conditional Control Flow**: Simulates predictable branches (`if($true)` vs `if($false)`), preserving tracking in predictable paths and forgetting variables in unpredictable/unknown branches [core/src/ps/tests/var_tests.rs:71-122]().
* **Assignment Operators**: Validates compound assignments (`+=`, `-=`) across integer and string combinations [core/src/ps/tests/var_tests.rs:173-216]().

Sources:
- `core/src/ps/tests/var_tests.rs:41-216`

---

## Test Suite Code Entity Mapping

The diagram below maps test suites to their corresponding rule module implementation files within `core/src/ps/`.

```mermaid
graph LR
    subGraphTest[""Test Files (core/src/ps/tests/)""]
    cmdTest[""cmdlets_tests.rs""] --> cmdImpl[""cmdlets.rs (WildcardCmdlet)""]
    compTest[""comparison_tests.rs""] --> boolImpl[""bool.rs (Comparison)""]
    joinTest[""join_tests.rs""] --> joinImpl[""join.rs (JoinOperator)""]
    compressTest[""compression_tests.rs""] --> compressImpl[""compression.rs (StreamReadToEnd)""]
    varTest[""var_tests.rs""] --> varImpl[""var.rs (Var, StaticVar)""]

    subGraphTest -.-> subImpl[""Production Rules (core/src/ps/)""]
```
Sources:
- `core/src/ps/tests/mod.rs:1-20`
- `core/src/ps/cmdlets.rs:75-104`
- `core/src/ps/tests/compression_tests.rs:4-11`
- `core/src/ps/tests/join_tests.rs:8-11`
- `core/src/ps/tests/var_tests.rs:15-15`

---

# Page: CI/CD and Publishing

# CI/CD and Publishing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/cargo_test.yml](.github/workflows/cargo_test.yml)
- [.github/workflows/js_build.yml](.github/workflows/js_build.yml)
- [.github/workflows/js_publish.yml](.github/workflows/js_publish.yml)
- [.github/workflows/py_build.yml](.github/workflows/py_build.yml)
- [.github/workflows/py_publish.yml](.github/workflows/py_publish.yml)
- [.github/workflows/rs_publish.yml](.github/workflows/rs_publish.yml)
- [LICENSE](LICENSE)

</details>



This section details the continuous integration (CI), continuous deployment (CD), and publishing infrastructure for `minusone`. It covers the GitHub Actions workflows responsible for executing cargo unit tests, validating JavaScript (`minusonejs`) and Python (`pyminusone`) builds, managing manual publishing pipelines to `crates.io`, `npm`, and `PyPI`, and project licensing.

---

## 1. Continuous Integration Workflows

The CI pipeline relies on GitHub Actions integrated with Nix and `devenv` to ensure fully reproducible build and test environments across all target runtimes. 

- **Cargo Unit Tests**: Defined in [.github/workflows/cargo_test.yml:1-21](), this workflow triggers on every push and workflow dispatch, executing `devenv test` inside an isolated Linux runner [.github/workflows/cargo_test.yml:8-21]().
- **JavaScript Build Verification**: Defined in [.github/workflows/js_build.yml:1-22](), this workflow validates the compilation and test harness for the `minusonejs` package using the `just js build` recipe [.github/workflows/js_build.yml:20-22]().
- **Python Build Verification**: Defined in [.github/workflows/py_build.yml:1-22](), this workflow validates the `pyminusone` PyO3 package builds using `just py build` [.github/workflows/py_build.yml:20-22]().

All CI workflows provision the Nix environment using `cachix/install-nix-action` and `cachix/cachix-action` to cache build dependencies [.github/workflows/cargo_test.yml:12-16]().

```mermaid
graph TD
    subgraph GitHubActions ["GitHub Actions Workflows"]
        CT[.github/workflows/cargo_test.yml] -->|executes| DENV1[devenv test]
        JSB[.github/workflows/js_build.yml] -->|executes| DENV2[just js build]
        PYB[.github/workflows/py_build.yml] -->|executes| DENV3[just py build]
    end

    subgraph NixLayer ["Nix and Devenv Setup"]
        DENV1 --> CACHIX[cachix/install-nix-action]
        DENV2 --> CACHIX
        DENV3 --> CACHIX
        CACHIX --> CACHIXACT[cachix/cachix-action]
    end
```

**Sources:**
- [.github/workflows/cargo_test.yml:1-21]()
- [.github/workflows/js_build.yml:1-22]()
- [.github/workflows/py_build.yml:1-22]()

---

## 2. Publishing and Release Pipelines

Publishing workflows are manually triggered via GitHub Actions `workflow_dispatch` events and utilize OIDC (OpenID Connect) tokens for secure, tokenless authentication with package registries.

- **Rust Crate Publishing**: Defined in [.github/workflows/rs_publish.yml:1-28](), this workflow authenticates via `rust-lang/crates-io-auth-action@v1` and runs `cargo publish` within the `devenv` shell [.github/workflows/rs_publish.yml:20-26]().
- **npm Package Publishing**: Defined in [.github/workflows/js_publish.yml:1-23](), this workflow requests OIDC write permissions (`id-token: write`) and executes `just js publish` [.github/workflows/js_publish.yml:5-23]().
- **PyPI Package Publishing**: Defined in [.github/workflows/py_publish.yml:1-22](), this workflow requests OIDC write permissions and executes `just py publish` [.github/workflows/py_publish.yml:5-22]().

```mermaid
graph TD
    subgraph PublishWorkflows ["Publishing Workflows"]
        RSP[.github/workflows/rs_publish.yml] -->|cargo publish| CRATES[crates.io]
        JSP[.github/workflows/js_publish.yml] -->|just js publish| NPM[npm Registry]
        PYP[.github/workflows/py_publish.yml] -->|just py publish| PYPI[PyPI]
    end

    subgraph Authentication ["OIDC & Auth Handlers"]
        RSP -->|rust-lang/crates-io-auth-action| AUTH1[Crates.io Token]
        JSP -->|id-token: write| AUTH2[NPM OIDC Trust]
        PYP -->|id-token: write| AUTH3[PyPI Trusted Publisher]
    end
```

**Sources:**
- [.github/workflows/rs_publish.yml:1-28]()
- [.github/workflows/js_publish.yml:1-23]()
- [.github/workflows/py_publish.yml:1-22]()

---

## 3. Licensing

The `minusone` project is licensed under the **MIT License**, managed by Sylvain Peyrefitte (2023) [LICENSE:1-4](). The license grants permission for free use, modification, distribution, and sublicensing under the condition that the copyright notice and permission notice are included in all copies or substantial portions of the software [LICENSE:5-21]().

**Sources:**
- [LICENSE:1-21]()

---

# Page: Glossary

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