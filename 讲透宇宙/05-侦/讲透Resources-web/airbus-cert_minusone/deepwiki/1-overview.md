<!-- source: DeepWiki mcp.deepwiki.com · repo airbus-cert/minusone · page 1 Overview · fetched 2026-11-16 -->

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

