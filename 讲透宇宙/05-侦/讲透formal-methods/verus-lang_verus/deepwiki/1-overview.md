<!-- source: DeepWiki mcp.deepwiki.com · repo verus-lang/verus · page 1 Overview · fetched 2026-11-19 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.git-blame-ignore-revs](.git-blame-ignore-revs)
- [.github/pull_request_template.md](.github/pull_request_template.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [INSTALL.md](INSTALL.md)
- [README.md](README.md)
- [source/.envrc](source/.envrc)
- [source/docs/guide/src/modes.md](source/docs/guide/src/modes.md)
- [source/docs/guide/src/overview.md](source/docs/guide/src/overview.md)
- [source/docs/guide/src/proof_functions.md](source/docs/guide/src/proof_functions.md)
- [source/docs/guide/src/spec_functions.md](source/docs/guide/src/spec_functions.md)
- [source/docs/guide/src/spec_vs_proof.md](source/docs/guide/src/spec_vs_proof.md)
- [source/docs/guide/src/specs.md](source/docs/guide/src/specs.md)
- [source/rust_verify/src/config.rs](source/rust_verify/src/config.rs)
- [source/rust_verify/src/driver.rs](source/rust_verify/src/driver.rs)
- [source/rust_verify/src/main.rs](source/rust_verify/src/main.rs)
- [source/rust_verify/src/util.rs](source/rust_verify/src/util.rs)
- [source/rust_verify/src/verifier.rs](source/rust_verify/src/verifier.rs)
- [source/rust_verify_test/Cargo.toml](source/rust_verify_test/Cargo.toml)
- [source/vstd_build/Cargo.toml](source/vstd_build/Cargo.toml)
- [source/vstd_build/src/main.rs](source/vstd_build/src/main.rs)
- [tools/activate](tools/activate)
- [tools/activate.fish](tools/activate.fish)
- [tools/shell.nix](tools/shell.nix)
- [tools/vargo/src/main.rs](tools/vargo/src/main.rs)

</details>



## Purpose and Scope

This page provides a high-level introduction to Verus, its architecture, and the organization of its codebase. Verus is a verification tool for Rust that enables developers to write formal specifications and statically prove that their code satisfies those specifications [README.md:5-8](). Rather than relying on runtime checks, Verus uses automated theorem provers (SMT solvers) to verify correctness for all possible executions [README.md:9-13]().

This overview covers the major components of the Verus system, the end-to-end verification pipeline, and the structure of the codebase. For detailed information about specific subsystems, see:
- Verification pipeline internals: [Verification Pipeline](#2)
- Macro system details: [Macro System and Syntax](#3)
- Core verification algorithms: [Core Verification Systems](#4)
- Language features: [Language Features](#5)
- Standard library: [Standard Library (vstd)](#6)
- Build system: [Build System and Development Tools](#7)

Sources: [README.md:1-13]()

## What is Verus?

Verus allows Rust developers to verify the correctness of their code by:

1. **Writing specifications** describing what the code should do (preconditions, postconditions, invariants)
2. **Annotating code** with proof obligations and ghost code that aids verification
3. **Automatically proving** that the executable code satisfies all specifications using SMT solvers [README.md:5-13]()

Key characteristics:
- Supports a subset of Rust and allows developers to go beyond the standard Rust type system (e.g., manipulating raw pointers) [README.md:10-13]()
- Uses a **three-mode system**: `spec` (specifications), `proof` (ghost proofs), and `exec` (executable code) [source/rust_verify/src/driver.rs:70-75]()
- Produces verified executables where ghost code is erased during compilation [README.md:7-8](), [source/rust_verify/src/driver.rs:95-101]()
- Provides a standard library (`vstd`) with verified data structures and abstractions [README.md:40]()

Sources: [README.md:5-13](), [source/rust_verify/src/driver.rs:70-101]()

## Overall System Architecture

The following diagram shows the complete Verus system architecture, from user code to verified executables:

```mermaid
graph TB
    subgraph "UserLayer"
        UserCode["RustSourceCode<br/>with verus! blocks"]
        VSTDLib["vstdLibrary<br/>Verified standard library"]
    end
    
    subgraph "BuildTools"
        CargoVerus["cargo-verus CLI"]
        Vargo["vargo<br/>Build wrapper"]
        VerusExec["rust_verify<br/>Main executable"]
    end
    
    subgraph "MacroProcessing"
        BuiltinMacros["builtin_macros crate<br/>verus! macro expansion"]
        StateMacros["state_machines_macros<br/>Concurrency protocol DSL"]
    end
    
    subgraph "RustCompilerIntegration"
        RustcFrontend["rustc frontend<br/>Parsing, HIR, THIR generation"]
    end
    
    subgraph "VerificationCore"
        RustVerify["rust_verify crate<br/>Verifier::new in verifier.rs"]
        VIR["vir crate<br/>Verus IR AST + SST"]
        AIR["air crate<br/>Abstract IR for SMT"]
    end
    
    subgraph "External"
        Z3["Z3 Solver"]
        CVC5["CVC5 Solver"]
    end
    
    subgraph "Outputs"
        VerifyResult["Verification Result<br/>Valid or Counterexample"]
        Binary["Compiled Binary<br/>Ghost code erased"]
    end
    
    UserCode --> CargoVerus
    CargoVerus --> Vargo
    Vargo --> VerusExec
    
    VerusExec --> BuiltinMacros
    VerusExec --> StateMacros
    VSTDLib --> BuiltinMacros
    
    BuiltinMacros --> RustcFrontend
    StateMacros --> RustcFrontend
    
    RustcFrontend --> RustVerify
    
    RustVerify --> VIR
    VIR --> AIR
    AIR --> Z3
    AIR --> CVC5
    
    Z3 --> VerifyResult
    CVC5 --> VerifyResult
    VerifyResult --> Binary
```

**Diagram: Overall System Architecture**

Sources: [source/rust_verify/src/verifier.rs:1-184](), [source/rust_verify/src/main.rs:27-148](), [tools/vargo/src/main.rs:1-140]()

## Key Components

### Crate Organization

The Verus codebase is organized as a Cargo workspace with multiple crates:

| Crate | Location | Purpose |
|-------|----------|---------|
| `rust_verify` | [source/rust_verify/src/main.rs:1-179]() | Main verifier orchestrator, coordinates translation and verification |
| `vir` | [source/vir]() | Verus Intermediate Representation (VIR) with AST and SST |
| `air` | [source/air]() | Abstract Intermediate Representation for SMT encoding |
| `vstd` | [source/vstd_build/src/main.rs:1-172]() | Verified standard library with data structures and abstractions |
| `builtin` | [source/builtin]() | Core Verus constructs and types |
| `builtin_macros` | [source/builtin_macros]() | Procedural macros for `verus!` syntax |
| `state_machines_macros` | [source/state_machines_macros]() | DSL for concurrency protocols |
| `cargo-verus` | [source/cargo-verus]() | Cargo integration tool |

Sources: [source/rust_verify/src/main.rs:1-179](), [source/vstd_build/src/main.rs:1-172]()

### Build and Development Tools

```mermaid
graph LR
    subgraph "DeveloperWorkflow"
        Dev["Developer"]
        SourceDir["source/ directory"]
    end
    
    subgraph "BuildTools"
        Vargo["tools/vargo/main.rs<br/>vargo build wrapper"]
        RustToolchain["rust-toolchain.toml<br/>Specifies Rust version"]
        VstdBuild["source/vstd_build/main.rs<br/>vstd build process"]
    end
    
    subgraph "BuildOutputs"
        VerusBin["rust_verify executable"]
        VSTDArtifacts["vstd.vir + libvstd.rlib"]
    end
    
    Dev --> SourceDir
    SourceDir --> Vargo
    Vargo --> RustToolchain
    Vargo --> VstdBuild
    VstdBuild --> VerusBin
    VstdBuild --> VSTDArtifacts
```

**Diagram: Build Tool Chain**

The `vargo` wrapper (implemented in [tools/vargo/src/main.rs:1-140]()) is the primary build tool. It:
- Sets up environment variables and build configurations [tools/vargo/src/main.rs:101-117]()
- Builds the verifier and supporting libraries
- Invokes `vstd_build` ([source/vstd_build/src/main.rs:1-172]()) to verify and compile `vstd`

Sources: [tools/vargo/src/main.rs:1-140](), [source/vstd_build/src/main.rs:1-172]()

## Verification Pipeline

The verification pipeline transforms Rust source code through multiple intermediate representations before generating SMT queries:

```mermaid
graph TD
    subgraph "Input"
        Rust["Rust source with<br/>verus! macros"]
    end
    
    subgraph "Rust Compiler Frontend"
        HIR["HIR/THIR<br/>Typed Rust IR"]
    end
    
    subgraph "rust_verify: Rust to VIR"
        RustVerifyMain["rust_verify::driver::run<br/>Interleaves GHOST and EXEC runs"]
    end
    
    subgraph "Verification Core"
        VIRAST["VIR AST<br/>Expression-oriented IR"]
        SST["VIR SST<br/>Statement-oriented IR"]
        AIRCommands["AIR commands<br/>SMT-LIB generation"]
    end
    
    subgraph "External Solver"
        SMT["Z3 or CVC5<br/>SMT solver"]
    end
    
    subgraph "Result"
        Result["Reporter::report<br/>Verification result"]
    end
    
    Rust --> HIR
    HIR --> RustVerifyMain
    RustVerifyMain --> VIRAST
    VIRAST --> SST
    SST --> AIRCommands
    AIRCommands --> SMT
    SMT --> Result
```

**Diagram: Verification Pipeline Stages**

The pipeline consists of:
1. **Rust Compilation**: Standard `rustc` frontend via [source/rust_verify/src/driver.rs:18-33]() produces HIR/THIR.
2. **Interleaved GHOST and EXEC Runs**: Verus runs `rustc` to handle macro expansion, type checking, mode checking, and lifetime/borrow checking [source/rust_verify/src/driver.rs:85-111]().
3. **VIR & SST Translation**: Expressions and statements are lowered to VIR AST and SST.
4. **AIR & SMT Solving**: Lowered to AIR commands and dispatched to Z3/CVC5, with results reported via `Reporter` [source/rust_verify/src/verifier.rs:81-171]().

Sources: [source/rust_verify/src/driver.rs:1-162](), [source/rust_verify/src/verifier.rs:56-171]()

## Three-Mode System

Verus distinguishes between three modes of code:

```mermaid
graph TB
    subgraph "CodeModes"
        Spec["spec mode<br/>Specifications only<br/>Never executed"]
        Proof["proof mode<br/>Ghost proofs<br/>Erased during compilation"]
        Exec["exec mode<br/>Executable code<br/>Compiled to binary"]
    end
    
    subgraph "ModeChecking"
        Driver["rust_verify::driver<br/>Mode checking and erasure"]
    end
    
    Spec --> Driver
    Proof --> Driver
    Exec --> Driver
```

**Diagram: Three-Mode System**

| Mode | Purpose | Key Characteristics |
|------|---------|---------------------|
| `spec` | Specifications and properties | Mathematical functions, no side effects, never executed |
| `proof` | Proofs and lemmas | Ghost code, helps verification, erased at compile time |
| `exec` | Executable code | Real computation, compiled to binary, must be verified |

Sources: [source/rust_verify/src/driver.rs:70-116]()

## Core Verification Concepts

### Specifications
Verus uses `requires` (preconditions), `ensures` (postconditions), loop invariants, and `assert` statements to specify correctness. These are checked by translating them into VIR and dispatching them to SMT solvers.

### The Verifier
The main orchestrator in [source/rust_verify/src/verifier.rs:1-184]() coordinates parsing, configuration ([source/rust_verify/src/config.rs:1-176]()), reporting ([source/rust_verify/src/verifier.rs:62-171]()), and bucket-based execution.

Sources: [source/rust_verify/src/verifier.rs:1-184](), [source/rust_verify/src/config.rs:1-176]()

## Standard Library (vstd)

The `vstd` crate provides verified data structures and utilities (such as sequences, sets, maps, vectors, PCells, and atomics) which are verified during the build process via [source/vstd_build/src/main.rs:1-172]().

Sources: [source/vstd_build/src/main.rs:1-172]()

## Build Process and Development Workflow

Building Verus and its standard library is managed via `vargo` [tools/vargo/src/main.rs:1-140]() and `vstd_build` [source/vstd_build/src/main.rs:1-172](). Developers must follow code formatting guidelines checked by `vargo fmt` [CONTRIBUTING.md:47-67]().

Sources: [tools/vargo/src/main.rs:1-140](), [source/vstd_build/src/main.rs:1-172](), [CONTRIBUTING.md:47-67]()

## File Organization

Key directories and files in the repository structure:
- [source/rust_verify/src/verifier.rs](): Main verifier orchestration
- [source/rust_verify/src/driver.rs](): Compiler callbacks and driver loop
- [source/rust_verify/src/config.rs](): Argument parsing and configuration options
- [tools/vargo/src/main.rs](): Primary build wrapper tool (`vargo`)
- [source/vstd_build/src/main.rs](): `vstd` build script and verification runner

Sources: [source/rust_verify/src/verifier.rs:1-184](), [source/rust_verify/src/driver.rs:1-162](), [source/rust_verify/src/config.rs:1-176](), [tools/vargo/src/main.rs:1-140](), [source/vstd_build/src/main.rs:1-172]()

## Entry Points for Learning More

- Installation: [INSTALL.md:1-88]()
- Contributing and Testing: [CONTRIBUTING.md:1-141]()
- Verifier Entry Point: [source/rust_verify/src/main.rs:1-179]()

Sources: [INSTALL.md:1-88](), [CONTRIBUTING.md:1-141](), [source/rust_verify/src/main.rs:1-179]()

---

