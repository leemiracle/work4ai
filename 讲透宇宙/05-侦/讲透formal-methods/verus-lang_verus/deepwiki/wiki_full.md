# Page: Overview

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

# Page: Verification Pipeline

# Verification Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [source/rust_verify/src/rust_to_vir_expr.rs](source/rust_verify/src/rust_to_vir_expr.rs)
- [source/vir/src/ast.rs](source/vir/src/ast.rs)
- [source/vir/src/ast_simplify.rs](source/vir/src/ast_simplify.rs)
- [source/vir/src/ast_to_sst.rs](source/vir/src/ast_to_sst.rs)
- [source/vir/src/ast_util.rs](source/vir/src/ast_util.rs)
- [source/vir/src/ast_visitor.rs](source/vir/src/ast_visitor.rs)
- [source/vir/src/context.rs](source/vir/src/context.rs)
- [source/vir/src/modes.rs](source/vir/src/modes.rs)
- [source/vir/src/poly.rs](source/vir/src/poly.rs)
- [source/vir/src/recursion.rs](source/vir/src/recursion.rs)
- [source/vir/src/sst.rs](source/vir/src/sst.rs)
- [source/vir/src/sst_to_air.rs](source/vir/src/sst_to_air.rs)
- [source/vir/src/sst_vars.rs](source/vir/src/sst_vars.rs)
- [source/vir/src/sst_visitor.rs](source/vir/src/sst_visitor.rs)
- [source/vir/src/well_formed.rs](source/vir/src/well_formed.rs)

</details>



## Purpose and Scope

This document describes Verus's complete verification pipeline, which transforms Rust source code with verification annotations into SMT solver queries. The pipeline processes user code through multiple intermediate representations (IRs), performing transformations, validations, and encodings at each stage.

As this is a parent page, this document provides a high-level architectural overview. For deep technical details, refer to the child pages:
- For Rust HIR/THIR to VIR translation, see [Rust to VIR Translation](#2.1) (including [Expression Translation](#2.1.1) and [Function and Type Translation](#2.1.2)).
- For VIR validation, mode checking, and AST simplification, see [VIR Processing and Validation](#2.2).
- For conversion from VIR to statement-oriented SST, see [SST Generation](#2.3).
- For lowering SST to AIR and encoding types/datatypes, see [AIR Generation and Encoding](#2.4).
- For SMT-LIB generation, solver integration, and error reporting, see [SMT Encoding and Solver Integration](#2.5).

Sources: [source/rust_verify/src/rust_to_vir_expr.rs:1-54](), [source/vir/src/ast.rs:1-7]()

---

## Pipeline Overview

The verification pipeline consists of six major stages that progressively lower user code into a form suitable for automated theorem proving:

```mermaid
graph TB
    RustSource["Rust Source Code<br/>(with verus! annotations)"]
    HIR["Rust HIR/THIR<br/>(Typed High-level IR)"]
    VIRAST["VIR-AST<br/>(Expression-oriented)"]
    VIRSST["VIR-SST<br/>(Statement-oriented)"]
    AIR["AIR<br/>(Abstract Intermediate Rep)"]
    SMT["SMT-LIB<br/>(Solver input)"]
    
    RustSource --> |"Macro expansion<br/>rustc parsing"| HIR
    HIR --> |"rust_to_vir_*"| VIRAST
    VIRAST --> |"Simplify & validate<br/>ast_simplify, well_formed"| VIRAST
    VIRAST --> |"ast_to_sst<br/>Extract statements"| VIRSST
    VIRSST --> |"sst_to_air<br/>Encode semantics"| AIR
    AIR --> |"SMT printer<br/>smt_verify"| SMT
    
    SMT --> Z3["Z3/CVC5 Solver"]
    Z3 --> Result["Valid / Invalid<br/>+ Counterexamples"]
    
    style RustSource fill:#f9f9f9
    style VIRAST fill:#f9f9f9
    style VIRSST fill:#f9f9f9
    style AIR fill:#f9f9f9
    style SMT fill:#f9f9f9
```

Sources: [source/rust_verify/src/rust_to_vir_expr.rs:1-54](), [source/vir/src/ast.rs:1-7](), [source/vir/src/sst_to_air.rs:1-49]()

---

## 2.1. Rust to VIR Translation

The `rust_verify` crate translates Rust's HIR/THIR into VIR-AST (Verus Intermediate Representation). This stage bridges standard Rust AST constructs into Verus's verification-oriented AST.

For detailed coverage of expression lowering, place/value semantics (`ExprOrPlace`), pattern matching, function translations, ADT lowering, and global/const handling, see [Rust to VIR Translation](#2.1).

Sources: [source/rust_verify/src/rust_to_vir_expr.rs:112-154]()

---

## 2.2. VIR Processing and Validation

After translation, VIR-AST undergoes mode checking, well-formedness validation, pruning, and AST simplification. These passes ensure that the ghost/proof/exec mode discipline is respected and that complex language features are reduced to canonical forms.

For detailed documentation on the VIR AST structure, mode checking rules, well-formedness checks, printing, and simplification passes, see [VIR Processing and Validation](#2.2).

Sources: [source/vir/src/modes.rs:21-40](), [source/vir/src/well_formed.rs:90-119](), [source/vir/src/ast_simplify.rs:1-36]()

---

## 2.3. SST Generation

VIR-AST is expression-oriented, whereas verification conditions and SMT encodings require sequential statement structures. The SST (Static Single Assignment / Statement-oriented) representation introduces explicit sequencing, early exits, loop headers, and variable tracking via the Sequencer pattern.

For an in-depth explanation of conversion from VIR AST to SST, statement extraction, headers, early exits, and variable tracking, see [SST Generation](#2.3).

Sources: [source/vir/src/ast_to_sst.rs:41-136]()

---

## 2.4. AIR Generation and Encoding

SST is lowered to AIR (Abstract Intermediate Representation). AIR provides a solver-agnostic logical layer where functions, datatypes, types, and the SMT prelude are encoded.

For comprehensive details on lowering from SST to AIR, function and datatype encoding, type handling, and the SMT prelude, see [AIR Generation and Encoding](#2.4).

Sources: [source/vir/src/sst_to_air.rs:46-111]()

---

## 2.5. SMT Encoding and Solver Integration

The final translation stage converts AIR commands into SMT-LIB syntax, interacts with external SMT solvers (Z3 or CVC5), parses models upon verification failure, and routes diagnostics back to the user.

For complete details on the AIR crate, SMT-LIB generation, solver integration, model parsing, nonlinear backends, and error reporting, see [SMT Encoding and Solver Integration](#2.5).

Sources: [source/vir/src/context.rs:55-82]()

---

## Summary

The Verus verification pipeline transforms user code through progressive intermediate representations, from Rust HIR/THIR down to VIR, SST, AIR, and finally SMT queries. Each stage separates concerns between compiler frontend data structures, verification ASTs, and automated theorem prover inputs.

Sources: [source/rust_verify/src/rust_to_vir_expr.rs:1-54](), [source/vir/src/ast.rs:1-7](), [source/vir/src/sst_to_air.rs:1-49]()

---

# Page: Rust to VIR Translation

# Rust to VIR Translation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [source/builtin/src/lib.rs](source/builtin/src/lib.rs)
- [source/rust_verify/src/attributes.rs](source/rust_verify/src/attributes.rs)
- [source/rust_verify/src/context.rs](source/rust_verify/src/context.rs)
- [source/rust_verify/src/erase.rs](source/rust_verify/src/erase.rs)
- [source/rust_verify/src/fn_call_to_vir.rs](source/rust_verify/src/fn_call_to_vir.rs)
- [source/rust_verify/src/rust_to_vir.rs](source/rust_verify/src/rust_to_vir.rs)
- [source/rust_verify/src/rust_to_vir_adts.rs](source/rust_verify/src/rust_to_vir_adts.rs)
- [source/rust_verify/src/rust_to_vir_base.rs](source/rust_verify/src/rust_to_vir_base.rs)
- [source/rust_verify/src/rust_to_vir_func.rs](source/rust_verify/src/rust_to_vir_func.rs)
- [source/rust_verify/src/verus_items.rs](source/rust_verify/src/verus_items.rs)

</details>



## Purpose and Scope

This page documents the translation process from Rust's High-level Intermediate Representation (HIR) and Typed High-level Intermediate Representation (THIR) to Verus Intermediate Representation (VIR). This translation is the first major transformation in Verus's verification pipeline, converting Rust's typed abstract syntax tree into VIR's simplified, verification-oriented representation.

As a parent page, this section provides a high-level overview of the translation architecture. For detailed mechanics, refer to the child pages:
- Expression translation: see [Expression Translation](#2.1.1)
- Function and type translation: see [Function and Type Translation](#2.1.2)

Sources: [source/rust_verify/src/rust_to_vir.rs:1-50](), [source/rust_verify/src/rust_to_vir_func.rs:1-100]()

## Translation Pipeline Overview

```mermaid
graph TB
    subgraph "RustCompiler"
        HIR["HIR"]
        THIR["THIR"]
        TypeckResults["TypeckResults"]
    end
    
    subgraph "TranslationEntryPoints"
        check_item["check_item"]
        check_item_fn["check_item_fn"]
        check_item_struct["check_item_struct"]
        check_item_enum["check_item_enum"]
    end
    
    subgraph "CoreTranslationModules"
        expr_to_vir["expr_to_vir"]
        body_to_vir["body_to_vir"]
        pattern_to_vir["pattern_to_vir"]
        mid_ty_to_vir["mid_ty_to_vir"]
    end
    
    subgraph "ContextStructures"
        Context["Context"]
        BodyCtxt["BodyCtxt"]
    end
    
    subgraph "VIROutput"
        Krate["Krate"]
        Function["Function"]
        Expr["Expr"]
        Datatype["Datatype"]
    end
    
    HIR --> check_item
    THIR --> check_item
    TypeckResults --> BodyCtxt
    
    check_item --> check_item_fn
    check_item --> check_item_struct
    check_item --> check_item_enum
    
    check_item_fn --> body_to_vir
    body_to_vir --> expr_to_vir
    expr_to_vir --> pattern_to_vir
    
    check_item_fn --> mid_ty_to_vir
    check_item_struct --> mid_ty_to_vir
    check_item_enum --> mid_ty_to_vir
    
    Context --> check_item
    BodyCtxt --> expr_to_vir
    Context --> BodyCtxt
    
    check_item_fn --> Function
    check_item_struct --> Datatype
    check_item_enum --> Datatype
    expr_to_vir --> Expr
    
    Function --> Krate
    Datatype --> Krate
```

Sources: [source/rust_verify/src/rust_to_vir.rs:51-182](), [source/rust_verify/src/rust_to_vir_func.rs:1-50](), [source/rust_verify/src/rust_to_vir_expr.rs:1-50]()

## Core Context Structures

The translation process relies on two primary context structures defined in `context.rs` and used across translation modules:

### Context (Global Translation State)

The `Context` structure (wrapped as `Context<'tcx>`) contains global state shared across the entire crate being verified [source/rust_verify/src/context.rs:37-50]():
- `tcx`: Rust compiler's type context (`TyCtxt<'tcx>`) [source/rust_verify/src/context.rs:40-40]()
- `erasure_info`: Ghost code erasure information (`ErasureInfoRef`) [source/rust_verify/src/context.rs:41-41]()
- `verus_items`: Mapping of builtin Verus items (`Arc<VerusItems>`) [source/rust_verify/src/context.rs:43-43]()

### BodyCtxt (Function Body Translation State)

The `BodyCtxt` structure contains state specific to translating a single function body [source/rust_verify/src/context.rs:64-95]():
- `ctxt`: Reference to global context [source/rust_verify/src/context.rs:66-66]()
- `types`: Type-checking results for the body (`TypeckResults<'tcx>`) [source/rust_verify/src/context.rs:67-67]()
- `fun_id`: The `DefId` of the function being translated [source/rust_verify/src/context.rs:68-68]()
- `mode`: Current verification mode (`Mode`) [source/rust_verify/src/context.rs:70-70]()
- `in_ghost`: Boolean indicating whether translation is inside ghost code [source/rust_verify/src/context.rs:72-72]()

Sources: [source/rust_verify/src/context.rs:1-125](), [source/rust_verify/src/rust_to_vir_base.rs:1-50]()

## Translation Entry Points

```mermaid
graph LR
    subgraph "HIRItems"
        ItemFn["ItemKind::Fn"]
        ItemStruct["ItemKind::Struct"]
        ItemEnum["ItemKind::Enum"]
        ItemConst["ItemKind::Const"]
    end
    
    subgraph "EntryPoints"
        check_item["check_item"]
    end
    
    subgraph "SpecializedHandlers"
        check_item_fn["check_item_fn"]
        check_item_struct["check_item_struct"]
        check_item_enum["check_item_enum"]
        check_foreign_item_fn["check_foreign_item_fn"]
    end
    
    ItemFn --> check_item
    ItemStruct --> check_item
    ItemEnum --> check_item
    ItemConst --> check_item
    
    check_item --> check_item_fn
    check_item --> check_item_struct
    check_item --> check_item_enum
    check_item --> check_foreign_item_fn
```

The main entry point `check_item()` in `rust_to_vir.rs` dispatches to specialized handlers (`check_item_fn`, `check_item_struct`, `check_item_enum`) based on the HIR item kind [source/rust_verify/src/rust_to_vir.rs:51-182]().

Sources: [source/rust_verify/src/rust_to_vir.rs:51-182](), [source/rust_verify/src/rust_to_vir_func.rs:1-30]()

## The ExprOrPlace Abstraction

A critical design pattern in expression translation is the `ExprOrPlace` abstraction, which distinguishes between value expressions and place expressions (memory locations) during HIR traversal. This distinction ensures correct handling of reference taking (`&mut a`), move vs. copy semantics, and mutable reference tracking.

For details on how `ExprOrPlace` is implemented and consumed, see [Expression Translation](#2.1.1).

Sources: [source/rust_verify/src/rust_to_vir_expr.rs:1-100]()

## Expression Translation Overview

Expression translation converts Rust expressions into VIR expressions via `expr_to_vir` and related helpers. It handles literals, variables, operations, control flow (loops, branches), and function calls.

For a deep dive into expression translation mechanics, pattern matching, and control flow, see [Expression Translation](#2.1.1).

Sources: [source/rust_verify/src/rust_to_vir_expr.rs:1-200]()

## Function and Type Translation Overview

Function translation (`check_item_fn`) processes signatures, parameters, preconditions (`requires`), postconditions (`ensures`), and decreases clauses. Type translation (`mid_ty_to_vir`) converts Rust types (`Ty`) into VIR types (`Typ`), handling architecture-specific integers, datatypes, and type decorations (such as `Ref`, `Box`, `Rc`, `Arc`).

For details on function signatures, attributes, type translation, and global/const handling, see [Function and Type Translation](#2.1.2).

Sources: [source/rust_verify/src/rust_to_vir_func.rs:1-200](), [source/rust_verify/src/rust_to_vir_base.rs:1-100]()

## Integration with Later Passes

After the Rust-to-VIR translation produces the `Krate` structure, VIR undergoes validation (`well_formed.rs`), mode checking (`modes.rs`), AST simplification (`ast_simplify.rs`), and lowering to SST (`ast_to_sst.rs`).

```mermaid
graph LR
    rust_to_vir["rust_to_vir"]
    well_formed["well_formed"]
    modes["modes"]
    ast_simplify["ast_simplify"]
    ast_to_sst["ast_to_sst"]
    
    rust_to_vir --> well_formed
    well_formed --> modes
    modes --> ast_simplify
    ast_simplify --> ast_to_sst
```

Sources: [source/rust_verify/src/rust_to_vir.rs:1-50](), [source/rust_verify/src/context.rs:1-50]()

## Summary

The Rust-to-VIR translation phase bridges Rust's HIR/THIR and Verus's verification infrastructure by translating items, functions, types, and expressions into VIR AST structures. For specific implementation details, proceed to the child pages:
- [Expression Translation](#2.1.1)
- [Function and Type Translation](#2.1.2)

Sources: [source/rust_verify/src/rust_to_vir.rs:1-100]()

---

# Page: Expression Translation

# Expression Translation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [source/rust_verify/src/rust_to_vir_expr.rs](source/rust_verify/src/rust_to_vir_expr.rs)
- [source/rust_verify_test/tests/match.rs](source/rust_verify_test/tests/match.rs)
- [source/rust_verify_test/tests/mut_refs_time_travel.rs](source/rust_verify_test/tests/mut_refs_time_travel.rs)
- [source/rustc_mir_build/src/builder/expr/into.rs](source/rustc_mir_build/src/builder/expr/into.rs)
- [source/rustc_mir_build/src/builder/mod.rs](source/rustc_mir_build/src/builder/mod.rs)
- [source/rustc_mir_build/src/thir/cx/expr.rs](source/rustc_mir_build/src/thir/cx/expr.rs)
- [source/rustc_mir_build/src/thir/cx/mod.rs](source/rustc_mir_build/src/thir/cx/mod.rs)
- [source/rustc_mir_build_additional_files/verus.rs](source/rustc_mir_build_additional_files/verus.rs)
- [source/rustc_mir_build_additional_files/verus_expr.rs](source/rustc_mir_build_additional_files/verus_expr.rs)
- [source/rustc_mir_build_additional_files/verus_time_travel_prevention.rs](source/rustc_mir_build_additional_files/verus_time_travel_prevention.rs)
- [source/vir/src/ast.rs](source/vir/src/ast.rs)
- [source/vir/src/ast_simplify.rs](source/vir/src/ast_simplify.rs)
- [source/vir/src/ast_to_sst.rs](source/vir/src/ast_to_sst.rs)
- [source/vir/src/ast_util.rs](source/vir/src/ast_util.rs)
- [source/vir/src/ast_visitor.rs](source/vir/src/ast_visitor.rs)
- [source/vir/src/context.rs](source/vir/src/context.rs)
- [source/vir/src/modes.rs](source/vir/src/modes.rs)
- [source/vir/src/poly.rs](source/vir/src/poly.rs)
- [source/vir/src/recursion.rs](source/vir/src/recursion.rs)
- [source/vir/src/sst.rs](source/vir/src/sst.rs)
- [source/vir/src/sst_to_air.rs](source/vir/src/sst_to_air.rs)
- [source/vir/src/sst_vars.rs](source/vir/src/sst_vars.rs)
- [source/vir/src/sst_visitor.rs](source/vir/src/sst_visitor.rs)
- [source/vir/src/well_formed.rs](source/vir/src/well_formed.rs)

</details>



## Purpose and Scope

This document details the translation of Rust expressions from HIR/THIR (the Rust compiler's typed intermediate representations) to VIR's expression-based AST. This translation is the core of converting Rust code into Verus's verification-friendly representation.

This page specifically covers the expression-level translation performed in `source/rust_verify/src/rust_to_vir_expr.rs` [source/rust_verify/src/rust_to_vir_expr.rs:1-53](). For function and type translation, see [Function and Type Translation](#2.1.2). For the broader VIR processing pipeline, see [VIR Processing and Validation](#2.2).

Sources: [source/rust_verify/src/rust_to_vir_expr.rs:1-53]()

## Overview of Expression Translation

Expression translation is the process of converting Rust compiler HIR/THIR expression nodes into VIR `Expr` and `Place` nodes. The translation is performed by `expr_to_vir` and related functions in the `rust_verify` crate [source/rust_verify/src/rust_to_vir_expr.rs:382-453]().

Diagram 1: Expression translation pipeline mapping code entities to system concepts.
```mermaid
graph TB
    HIR["rustc_hir::Expr"]
    ExprMod["expr_to_vir_inner<br/>source/rust_verify/src/rust_to_vir_expr.rs"]
    ExprOrPlace["ExprOrPlace enum"]
    VIRExpr["vir::ast::Expr"]
    VIRPlace["vir::ast::Place"]
    
    HIR --> ExprMod
    ExprMod --> ExprOrPlace
    ExprOrPlace --> VIRExpr
    ExprOrPlace --> VIRPlace
    
    Adjustments["expr_adjustments"]
    Patterns["pattern_to_vir"]
    Blocks["block_to_vir"]
    
    HIR --> Adjustments
    HIR --> Patterns
    HIR --> Blocks
    
    Adjustments --> ExprOrPlace
    Patterns --> VIRExpr
    Blocks --> VIRExpr
```
Sources: [source/rust_verify/src/rust_to_vir_expr.rs:382-453]()

**Key Translation Functions**

| Function | Purpose | Returns |
|----------|---------|---------|
| `expr_to_vir` | Main entry point with attribute processing | `ExprOrPlace` |
| `expr_to_vir_inner` | Core expression translation logic | `ExprOrPlace` |
| `expr_to_vir_consume` | Convert to `Expr` with move/copy | `Expr` |
| `expr_to_vir_place` | Convert to `Place` | `Place` |
| `pattern_to_vir` | Translate patterns for match/let | `Pattern` |
| `block_to_vir` | Translate statement blocks | `Expr` |

Sources: [source/rust_verify/src/rust_to_vir_expr.rs:382-453]()

## The ExprOrPlace Abstraction

The central abstraction in expression translation is the `ExprOrPlace` enum, which represents the fundamental distinction in Rust between **value expressions** and **place expressions** [source/rust_verify/src/rust_to_vir_expr.rs:112-128]().

Diagram 2: Code entity mapping for the `ExprOrPlace` abstraction.
```mermaid
graph TB
    subgraph "Code Entities"
        EOP["ExprOrPlace"]
        Expr["ExprX (Value expression)"]
        Place["PlaceX (Place expression)"]
    end
    
    EOP --> Expr
    EOP --> Place
    
    subgraph "Value Expressions"
        Lit["ExprKind::Lit"]
        BinOp["ExprKind::Binary"]
        Call["ExprKind::Call"]
    end
    
    subgraph "Place Expressions"
        Var["ExprKind::Path (Local)"]
        Field["ExprKind::Field"]
        Deref["ExprKind::Unary(UnOp::Deref)"]
    end
    
    Expr -.-> Lit
    Expr -.-> BinOp
    Expr -.-> Call
    
    Place -.-> Var
    Place -.-> Field
    Place -.-> Deref
```
Sources: [source/rust_verify/src/rust_to_vir_expr.rs:112-154]()

**Why ExprOrPlace Exists**

During HIR → VIR translation, every HIR node becomes either a value expression or a place expression. Place expressions include local variables (`x`), field accesses (`x.foo`), and dereferences (`*x`). This distinction is critical because:

1. **Different operations require different forms**: Taking a reference requires a place, while arithmetic requires a value [source/rust_verify/src/rust_to_vir_expr.rs:112-135]()
2. **Move/copy semantics depend on the form**: Places can be moved from or copied, values are already evaluated [source/rust_verify/src/rust_to_vir_expr.rs:125-140]()
3. **Temporary creation follows Rust's rules**: Converting a value to a place requires creating a temporary [source/rust_verify/src/rust_to_vir_expr.rs:135-154]()

Sources: [source/rust_verify/src/rust_to_vir_expr.rs:112-154]()

### Critical Example: Temporaries Matter

The presence or absence of temporary nodes has semantic significance in Rust and Verus:

```rust
// Case 1: Direct reference to a variable
let a_ref = &mut a;        // MutRef(Local("a"))
*a_ref = 20;               // Updates 'a'

// Case 2: Reference to a temporary containing a's value
let a_ref = &mut { a };    // MutRef(Temporary(Block([], ReadPlace(Local("a")))))
*a_ref = 20;               // Updates the temporary, NOT 'a'
```

The VIR must preserve this distinction exactly as Rust does. The `to_place` method creates temporaries when converting `Expr` to `Place` [source/rust_verify/src/rust_to_vir_expr.rs:112-154]().

Sources: [source/rust_verify/src/rust_to_vir_expr.rs:112-154]()

## Converting Between Expr and Place

The `ExprOrPlace` type provides several methods to convert between the two forms as needed [source/rust_verify/src/rust_to_vir_expr.rs:155-244]():

```mermaid
graph LR
    subgraph "Conversion Methods"
        EOP["ExprOrPlace"]
        
        ToPlace["to_place()"]
        Consume["consume()"]
        ImmutBor["immut_bor()"]
        Unused["unused()"]
        ToSpecExpr["to_spec_expr()"]
    end
    
    EOP --> ToPlace
    EOP --> Consume
    EOP --> ImmutBor
    EOP --> Unused
    EOP --> ToSpecExpr
    
    ToPlace --> Place["Place"]
    Consume --> Expr["Expr"]
    ImmutBor --> Expr2["Expr"]
    Unused --> Expr3["Expr"]
    ToSpecExpr --> Expr4["Expr"]
```
Sources: [source/rust_verify/src/rust_to_vir_expr.rs:155-244]()

**Conversion Method Details**

| Method | Input | Output | Creates Temporary? | Use Case |
|--------|-------|--------|-------------------|----------|
| `to_place` | `ExprOrPlace` | `Place` | Yes, if `Expr` | Need a place for `&mut` or assignment |
| `consume` | `ExprOrPlace` | `Expr` | No | Read a value (move or copy) |
| `immut_bor` | `ExprOrPlace` | `Expr` | Yes (always) | Take immutable reference `&` |
| `unused` | `ExprOrPlace` | `Expr` | Yes (when needed) | Statement expression result |
| `to_spec_expr` | `ExprOrPlace` | `Expr` | No | Spec-mode snapshot |
| `expect_expr` | `ExprOrPlace` | `Expr` | No | Assert already an `Expr` |

Sources: [source/rust_verify/src/rust_to_vir_expr.rs:155-244]()

**Key Implementation Points**

The `consume` method determines whether to move or copy based on whether the type implements the `Copy` trait according to the context (`bctx.is_copy(ty)`). The `immut_bor` method always creates a temporary because the expression might require resolution [source/rust_verify/src/rust_to_vir_expr.rs:155-244]().

Sources: [source/rust_verify/src/rust_to_vir_expr.rs:155-244]()

## Expression Translation Pipeline

The expression translation follows a multi-stage pipeline with adjustment handling [source/rust_verify/src/rust_to_vir_expr.rs:382-453]():

```mermaid
graph TB
    Start["Expr"]
    ExtBody{"external_body?"}
    Block["Return empty Block"]
    GetAdj["expr_adjustments"]
    WithAdj["expr_to_vir_with_adjustments"]
    Inner["expr_to_vir_inner"]
    Attrs["parse_attrs"]
    Result["ExprOrPlace"]
    
    Start --> ExtBody
    ExtBody -->|Yes| Block
    ExtBody -->|No| GetAdj
    GetAdj --> WithAdj
    WithAdj --> Inner
    Inner --> Attrs
    Attrs --> Result
```
Sources: [source/rust_verify/src/rust_to_vir_expr.rs:382-453]()

**Type Adjustments**

Rust's type system performs implicit adjustments (auto-deref, auto-borrow, coercions). These are recorded in the `expr_adjustments` from the type context and must be applied during VIR translation:
- **Deref**: Auto-dereference adjustments.
- **Borrow**: Auto-borrow adjustments for references and method receivers.
- **Pointer coercions**: Pointer casts and trait upcasts.

Sources: [source/rust_verify/src/rust_to_vir_expr.rs:1-53, 382-453]()

## Pattern Translation

Pattern translation converts Rust patterns (`Pat<'tcx>`) into VIR `Pattern` nodes using `pattern_to_vir` [source/rust_verify/src/rust_to_vir_expr.rs:571-831]().

```mermaid
graph TB
    HIRPat["rustc_hir::Pat"]
    PatAdj["pat_adjustments"]
    Unadj["pattern_to_vir_unadjusted"]
    VIRPat["vir::ast::Pattern"]
    
    HIRPat --> PatAdj
    PatAdj --> Unadj
    Unadj --> VIRPat
```
Sources: [source/rust_verify/src/rust_to_vir_expr.rs:571-831]()

**Pattern Translation Table**

| HIR Pattern Kind | VIR Pattern | Key Considerations |
|------------------|-------------|-------------------|
| `PatKind::Wild` | `PatternX::Wildcard(false)` | Simple wildcard |
| `PatKind::Binding` | `PatternX::Var(binding)` | Handle binding mode (by-ref, mutability) |
| `PatKind::Tuple` | `PatternX::Constructor(Dt::Tuple, ...)` | Handle `..` for rest patterns |
| `PatKind::TupleStruct` | `PatternX::Constructor(Dt::Path, ...)` | Resolve constructor |
| `PatKind::Struct` | `PatternX::Constructor(Dt::Path, ...)` | Named field bindings |
| `PatKind::Or` | `PatternX::Or(p1, p2)` | Nested Or alternatives |
| `PatKind::Range` | `PatternX::Range(e1, e2)` | Integer range patterns |

Sources: [source/rust_verify/src/rust_to_vir_expr.rs:571-831]()

## Major Expression Kinds Translation

The `expr_to_vir_inner` function handles different expression kinds via pattern matching on `ExprKind` [source/rust_verify/src/rust_to_vir_expr.rs:1112-2804]().

**Core Expression Translation Mapping**

| HIR ExprKind | VIR ExprX | Translation Function/Logic |
|--------------|-----------|---------------------------|
| `Lit` | `Const(...)` | Literal conversion |
| `Path` | `Var(...)` / `ConstVar(...)` | Variable or constant resolution |
| `Call` | `Call(...)` | `fn_call_to_vir` |
| `MethodCall` | `Call(...)` | Method resolution and call lowering |
| `Binary` | `Binary(...)` | Binary operator translation |
| `Unary` | `Unary(...)` | Unary operator translation |
| `Block` | `Block(...)` | `block_to_vir` |
| `If` | `If(...)` | Conditional expressions |
| `Match` | `Match(...)` | Pattern matching |
| `Loop` | `Loop { ... }` | Loop constructs |
| `Closure` | `Closure(...)` | Lambda/closure translation |
| `Struct` | `Ctor(...)` | Struct constructor via `resolve_ctor` |
| `Field` | `UnaryOpr(Field(...))` | Field access |

Sources: [source/rust_verify/src/rust_to_vir_expr.rs:1112-2804]()

## Block and Statement Translation

Block translation (`block_to_vir`) converts sequences of statements followed by an optional tail expression [source/rust_verify/src/rust_to_vir_expr.rs:833-1110]().

```mermaid
graph TB
    BlockInput["rustc_hir::Block"]
    StmtIter["stmts_to_vir"]
    VirStmts["Vec<vir::ast::Stmt>"]
    TailExpr["expr_to_vir_consume"]
    BlockNode["ExprX::Block"]
    
    BlockInput --> StmtIter
    StmtIter --> VirStmts
    VirStmts --> TailExpr
    TailExpr --> BlockNode
```
Sources: [source/rust_verify/src/rust_to_vir_expr.rs:833-1110]()

**Statement Translation**
- **`StmtKind::Local`**: Variable declarations (`StmtX::Decl`).
- **`StmtKind::Semi` / `Expr`**: Expression statements.

**Invariant Blocks**
Invariant blocks (`#[verifier(invariant_block)]`) are translated into `ExprX::OpenInvariant` nodes after validating required runtime semantics [source/rust_verify/src/rust_to_vir_expr.rs:833-1110]().

Sources: [source/rust_verify/src/rust_to_vir_expr.rs:833-1110]()

## Attribute Processing

Attributes attached to expressions are parsed and transformed into unary operators or wrappers [source/rust_verify/src/rust_to_vir_expr.rs:55-58, 434-453]().

```mermaid
graph LR
    Expr["ExprOrPlace"]
    Attrs["parse_attrs"]
    Trigger["UnaryOp::Trigger"]
    ProofNote["UnaryOpr::ProofNote"]
    Result["Final ExprOrPlace"]
    
    Expr --> Attrs
    Attrs --> Trigger
    Trigger --> ProofNote
    ProofNote --> Result
```
Sources: [source/rust_verify/src/rust_to_vir_expr.rs:55-58, 434-453]()

**Supported Attributes**
- `#[trigger]`: Marked via `get_trigger` [source/rust_verify/src/rust_to_vir_expr.rs:56]() to generate `UnaryOp::Trigger`.
- `#[verus::proof_note(...)]`: Marked via `get_proof_note_annotation` [source/rust_verify/src/rust_to_vir_expr.rs:56]() to generate proof notes.

Sources: [source/rust_verify/src/rust_to_vir_expr.rs:55-58, 434-453]()

---

# Page: Function and Type Translation

# Function and Type Translation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [source/rust_verify/src/attributes.rs](source/rust_verify/src/attributes.rs)
- [source/rust_verify/src/rust_to_vir.rs](source/rust_verify/src/rust_to_vir.rs)
- [source/rust_verify/src/rust_to_vir_adts.rs](source/rust_verify/src/rust_to_vir_adts.rs)
- [source/rust_verify/src/rust_to_vir_base.rs](source/rust_verify/src/rust_to_vir_base.rs)
- [source/rust_verify/src/rust_to_vir_func.rs](source/rust_verify/src/rust_to_vir_func.rs)
- [source/rust_verify/src/rust_to_vir_global.rs](source/rust_verify/src/rust_to_vir_global.rs)

</details>



## Purpose and Scope

This page documents how Rust functions and types are translated from Rust's HIR/THIR representation into VIR (Verus Intermediate Representation). This translation occurs after Rust's type checking and before VIR validation and SST generation.

For information about expression translation, see [Expression Translation](#2.1.1). For the overall Rust to VIR pipeline, see [Rust to VIR Translation](#2.1).

Sources: [source/rust_verify/src/rust_to_vir_func.rs:1-100](), [source/rust_verify/src/rust_to_vir_base.rs:1-50]()

## Overview

Function and type translation is the process of converting Rust's type-checked AST into VIR's functional representation. This involves:

1. **Function Translation**: Converting function signatures, bodies, parameters, and return types.
2. **Type Translation**: Mapping Rust types to VIR types with proper path resolution.
3. **ADT Translation**: Handling structs, enums, and unions with their variants and fields.
4. **Global/Const Handling**: Managing global constants, statics, and architecture configuration items.
5. **Call Resolution**: Resolving function calls, including trait method dispatch.

The translation preserves Verus-specific information like modes (spec/proof/exec), visibility, and verification attributes while erasing information irrelevant to verification.

Sources: [source/rust_verify/src/rust_to_vir_func.rs:1-100](), [source/rust_verify/src/rust_to_vir_base.rs:1-50]()

## Function Translation Pipeline

```mermaid
graph TB
    HIR["Rust HIR/THIR<br/>Function Definition"]
    CheckItemFn["check_item_fn<br/>(rust_to_vir_func.rs)"]
    SigTranslate["Signature Translation"]
    ParamTranslate["Parameter Translation"]
    BodyTranslate["Body Translation<br/>body_to_vir"]
    RetTypeTranslate["Return Type Translation"]
    AttrsProcess["Process Verifier Attributes<br/>(modes, specs, etc.)"]
    VIRFunc["VIR Function"]
    
    HIR --> CheckItemFn
    CheckItemFn --> SigTranslate
    CheckItemFn --> AttrsProcess
    SigTranslate --> ParamTranslate
    SigTranslate --> RetTypeTranslate
    CheckItemFn --> BodyTranslate
    ParamTranslate --> VIRFunc
    RetTypeTranslate --> VIRFunc
    BodyTranslate --> VIRFunc
    AttrsProcess --> VIRFunc
    
    subgraph SpecialHandling ["Special Handling"]
        ExternalFn["External Function<br/>handle_external_fn"]
        AutoSpec["Autospec Processing<br/>handle_autospec"]
    end
    
    CheckItemFn -.-> ExternalFn
    CheckItemFn -.-> AutoSpec
```
*Figure 1: Function Translation Data Flow*

Sources: [source/rust_verify/src/rust_to_vir_func.rs:1-177]()

### Entry Points

The main entry point for function translation is `check_item_fn`, which handles regular functions, trait methods, and impl block methods.

```mermaid
graph LR
    CheckItem["check_item<br/>(rust_to_vir.rs)"]
    ItemFn["ItemKind::Fn"]
    ItemConst["ItemKind::Const"]
    TraitMethod["Trait Method"]
    ImplMethod["Impl Method"]
    
    CheckItemFn["check_item_fn<br/>Main Entry Point"]
    CheckConst["check_item_const_or_static"]
    
    CheckItem --> ItemFn
    CheckItem --> ItemConst
    CheckItem --> TraitMethod
    CheckItem --> ImplMethod
    
    ItemFn --> CheckItemFn
    TraitMethod --> CheckItemFn
    ImplMethod --> CheckItemFn
    ItemConst --> CheckConst
```
*Figure 2: Entry Points for Items*

Sources: [source/rust_verify/src/rust_to_vir.rs:1-182](), [source/rust_verify/src/rust_to_vir_func.rs:1-50]()

### FnOrConstSig Abstraction

The `FnOrConstSig` enum unifies handling of function signatures and const items [source/rust_verify/src/rust_to_vir_func.rs:40-50]():

| Variant | Purpose | Key Methods |
|---------|---------|-------------|
| `Fn(&FnSig)` | Regular function signatures | `output_span()`, `safety()`, `item_kind()` [source/rust_verify/src/rust_to_vir_func.rs:61-90]() |
| `ConstVar(Typ)` | Const items as nullary functions | Returns `ItemKind::Const` [source/rust_verify/src/rust_to_vir_func.rs:85-90]() |

Sources: [source/rust_verify/src/rust_to_vir_func.rs:39-110]()

### Signature Translation

Function signature translation extracts parameters, return types, generics, and bounds, converting them into VIR structures.

Sources: [source/rust_verify/src/rust_to_vir_func.rs:1-100]()

### Autospec Mechanism

The autospec feature allows exec-mode functions to be called from spec-mode contexts by automatically generating spec-mode wrappers via `handle_autospec` [source/rust_verify/src/rust_to_vir_func.rs:136-177]():

| Attribute | Behavior | Generated Function |
|-----------|----------|-------------------|
| `#[verifier::when_used_as_spec(name)]` | User provides spec function | Redirects to user-provided function [source/rust_verify/src/rust_to_vir_func.rs:137-152]() |
| `#[verifier::allow_in_spec]` | Auto-generate from returns clause | Creates spec function from returns clause [source/rust_verify/src/rust_to_vir_func.rs:153-177]() |

Sources: [source/rust_verify/src/rust_to_vir_func.rs:120-271]()

## Global and Const Handling

Verus handles global constants, statics, and configuration items (such as `size_of` specifications) through early processing passes and the `FnOrConstSig` abstraction.

### Early Global Processing

Constants marked with special verifier attributes like `size_of_global` are processed early by `process_const_early` [source/rust_verify/src/rust_to_vir_global.rs:30-131](). This function extracts architecture word bit widths (e.g., ensuring `usize` or `isize` are consistently 32 or 64 bits) and records global layout information [source/rust_verify/src/rust_to_vir_global.rs:107-128]().

### Const Items as Nullary Functions

Using `FnOrConstSig` [source/rust_verify/src/rust_to_vir_func.rs:39-50](), constant items (`ItemKind::Const`) are unified with functions. A constant variable is treated as a function returning a `Typ` with zero parameters (`FnOrConstSigEnum::ConstVar`) [source/rust_verify/src/rust_to_vir_func.rs:43]().

Sources: [source/rust_verify/src/rust_to_vir_global.rs:30-131](), [source/rust_verify/src/rust_to_vir_func.rs:39-50]()

## Type Translation

### Path Translation

VIR uses `Path` to identify types and functions uniquely across crates [source/rust_verify/src/rust_to_vir_base.rs:27-31](). The translation from Rust `DefId` to VIR `Path` is handled by `def_id_to_vir_path` and `def_path_to_vir_path` [source/rust_verify/src/rust_to_vir_base.rs:45-76]().

Sources: [source/rust_verify/src/rust_to_vir_base.rs:40-192]()

### Type Conversion

Type conversion from rustc's `TyKind` to VIR's `TypX` is performed by `mid_ty_to_vir` (implemented in context). It maps primitive types, ADTs, tuples, and references into their corresponding VIR representation [source/rust_verify/src/rust_to_vir_base.rs:443-631]().

Sources: [source/rust_verify/src/rust_to_vir_base.rs:443-631]()

## ADT Translation

### Struct Translation

The `check_item_struct` function translates struct definitions, resolving their fields, transparency, and generic bounds [source/rust_verify/src/rust_to_vir_adts.rs:119-200]().

```mermaid
graph TB
    StructItem["StructItem"]
    CheckStruct["check_item_struct<br/>(rust_to_vir_adts.rs)"]
    CheckBounds["check_generics_bounds_with_polarity"]
    CheckVariant["check_variant_data"]
    VIRDatatype["DatatypeX"]

    StructItem --> CheckStruct
    CheckStruct --> CheckBounds
    CheckStruct --> CheckVariant
    CheckBounds --> VIRDatatype
    CheckVariant --> VIRDatatype
```
*Figure 3: Struct Translation Pipeline*

Sources: [source/rust_verify/src/rust_to_vir_adts.rs:119-200]()

### Enum and Union Translation

Enums are translated via `check_item_enum` to process multiple variants, whereas unions enforce strict constraints (public exec-mode fields, no generics) [source/rust_verify/src/rust_to_vir_adts.rs:202-350]().

Sources: [source/rust_verify/src/rust_to_vir_adts.rs:202-350]()

## Function Call Translation

Function calls are translated and resolved to specific static targets, dynamic dispatches, or resolved trait implementations depending on the item kind and context.

Sources: [source/rust_verify/src/rust_to_vir_func.rs:1-100]()

---

# Page: VIR Processing and Validation

# VIR Processing and Validation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [source/rust_verify/src/rust_to_vir_expr.rs](source/rust_verify/src/rust_to_vir_expr.rs)
- [source/vir/src/ast.rs](source/vir/src/ast.rs)
- [source/vir/src/ast_simplify.rs](source/vir/src/ast_simplify.rs)
- [source/vir/src/ast_to_sst.rs](source/vir/src/ast_to_sst.rs)
- [source/vir/src/ast_util.rs](source/vir/src/ast_util.rs)
- [source/vir/src/ast_visitor.rs](source/vir/src/ast_visitor.rs)
- [source/vir/src/context.rs](source/vir/src/context.rs)
- [source/vir/src/lib.rs](source/vir/src/lib.rs)
- [source/vir/src/modes.rs](source/vir/src/modes.rs)
- [source/vir/src/poly.rs](source/vir/src/poly.rs)
- [source/vir/src/printer.rs](source/vir/src/printer.rs)
- [source/vir/src/prune.rs](source/vir/src/prune.rs)
- [source/vir/src/recursion.rs](source/vir/src/recursion.rs)
- [source/vir/src/sst.rs](source/vir/src/sst.rs)
- [source/vir/src/sst_to_air.rs](source/vir/src/sst_to_air.rs)
- [source/vir/src/sst_vars.rs](source/vir/src/sst_vars.rs)
- [source/vir/src/sst_visitor.rs](source/vir/src/sst_visitor.rs)
- [source/vir/src/well_formed.rs](source/vir/src/well_formed.rs)

</details>



## Purpose and Scope

This page documents the VIR (Verus Intermediate Representation) processing and validation stage of the Verus verification pipeline. After Rust code is translated to VIR AST (covered in [Rust to VIR Translation](#2.1)), the VIR undergoes several processing and validation passes before being converted to SST (covered in [SST Generation](#2.3)).

The VIR processing stage implemented across `source/vir/src/` includes:
- **VIR AST structure** (`source/vir/src/ast.rs`) - The core intermediate representation data types
- **Mode checking** (`source/vir/src/modes.rs`) - Validation of the three-mode system (`spec`/`proof`/`exec`)
- **Well-formedness validation** (`source/vir/src/well_formed.rs`) - Type checking, visibility, and accessibility validation
- **AST simplification** (`source/vir/src/ast_simplify.rs`) - Transformations in `simplify_krate` that desugar complex Rust features into simpler VIR constructs

These passes ensure that the VIR is valid, well-typed, and ready for conversion to the statement-oriented SST representation.

Sources: [source/vir/src/ast.rs:1-1940](), [source/vir/src/modes.rs:1-4080](), [source/vir/src/well_formed.rs:1-2140](), [source/vir/src/ast_simplify.rs:1-1724]()

---

## VIR AST Structure

The VIR AST is defined in `source/vir/src/ast.rs` and represents Verus programs in a form closer to verification logic than Rust's HIR. The AST is organized around expressions, statements, patterns, and types.

### Core AST Types

```mermaid
graph TB
    subgraph "Primary AST Nodes"
        Expr["Expr<br/>Arc&lt;SpannedTyped&lt;ExprX&gt;&gt;"]
        Stmt["Stmt<br/>Arc&lt;Spanned&lt;StmtX&gt;&gt;"]
        Pattern["Pattern<br/>Arc&lt;SpannedTyped&lt;PatternX&gt;&gt;"]
        Typ["Typ<br/>Arc&lt;TypX&gt;"]
        Place["Place<br/>Arc&lt;SpannedTyped&lt;PlaceX&gt;&gt;"]
    end
    
    subgraph "Expression Variants"
        ExprConst["Const(Constant)"]
        ExprVar["Var(VarIdent)"]
        ExprCall["Call(CallTarget, ...)"]
        ExprUnary["Unary(UnaryOp, Expr)"]
        ExprBinary["Binary(BinaryOp, Expr, Expr)"]
        ExprIf["If(Expr, Expr, Option&lt;Expr&gt;)"]
        ExprBlock["Block(Stmts, Option&lt;Expr&gt;)"]
        ExprMatch["Match(Expr, Arms)"]
        ExprQuant["Quant(Quant, VarBinders, Expr)"]
        ExprCtor["Ctor(Path, Variant, Binders)"]
    end
    
    subgraph "Statement Variants"
        StmtExpr["Expr(Expr)"]
        StmtDecl["Decl(Pattern, init, els)"]
        StmtAssign["Assign(Place, Expr)"]
    end
    
    subgraph "Type Variants"
        TypBool["Bool"]
        TypInt["Int(IntRange)"]
        TypDatatype["Datatype(Path, Typs, ImplPaths)"]
        TypTypParam["TypParam(Ident)"]
        TypDecorate["Decorate(TypDecoration, Typ)"]
    end
    
    Expr --> ExprConst
    Expr --> ExprVar
    Expr --> ExprCall
    Expr --> ExprUnary
    Expr --> ExprBinary
    Expr --> ExprIf
    Expr --> ExprBlock
    Expr --> ExprMatch
    Expr --> ExprQuant
    Expr --> ExprCtor
    
    Stmt --> StmtExpr
    Stmt --> StmtDecl
    Stmt --> StmtAssign
    
    Typ --> TypBool
    Typ --> TypInt
    Typ --> TypDatatype
    Typ --> TypTypParam
    Typ --> TypDecorate
```
*Figure 1: VIR AST Node Hierarchy (`source/vir/src/ast.rs`)*

Sources: [source/vir/src/ast.rs:1-1940]()

### SpannedTyped Wrapper

All VIR expressions are wrapped in `SpannedTyped<ExprX>`, which attaches span information (for error reporting) and type information to each expression node:

| Field | Type | Purpose |
|-------|------|---------|
| `span` | `Span` | Source location for error messages |
| `typ` | `Typ` | Inferred or annotated type |
| `x` | `ExprX` | The actual expression variant |

This ensures every expression has location and type information available throughout the pipeline.

Sources: [source/vir/src/ast.rs:1-1940]()

### Expression Categories

VIR expressions are categorized into several major groups:

```mermaid
graph LR
    subgraph "Value Expressions"
        Const["Constants<br/>Const(Constant)"]
        Var["Variables<br/>Var(VarIdent)"]
        Call["Function Calls<br/>Call(CallTarget, ...)"]
        Ctor["Constructors<br/>Ctor(Path, Variant, ...)"]
    end
    
    subgraph "Control Flow"
        If["Conditionals<br/>If(cond, then, else)"]
        Match["Pattern Matching<br/>Match(scrutinee, arms)"]
        Loop["Loops<br/>Loop(body, ...)"]
        Block["Blocks<br/>Block(stmts, expr)"]
    end
    
    subgraph "Operations"
        Unary["Unary Ops<br/>Unary(op, expr)"]
        Binary["Binary Ops<br/>Binary(op, e1, e2)"]
        UnaryOpr["Complex Unary<br/>UnaryOpr(op, expr)"]
        BinaryOpr["Complex Binary<br/>BinaryOpr(op, e1, e2)"]
    end
    
    subgraph "Verification"
        Quant["Quantifiers<br/>Quant(kind, binders, body)"]
        Old["Old Values<br/>Old(snap, var)"]
        Assert["Assertions<br/>AssertAssume"]
        Ghost["Ghost Code<br/>Ghost(body)"]
    end
```
*Figure 2: VIR Expression Categories (`source/vir/src/ast.rs`)*

Sources: [source/vir/src/ast.rs:1-1940]()

### Mode Annotation

The `Mode` enum defined in `source/vir/src/ast.rs` specifies the three-mode system central to Verus:

| Mode | Compiled? | Purpose | Restrictions |
|------|-----------|---------|--------------|
| `Spec` | No | Specifications, mathematical expressions | Pure, no side effects, can be non-terminating |
| `Proof` | No | Proof code, lemmas | Can manipulate ghost state, must terminate |
| `Exec` | Yes | Executable code | Must be executable, no unbounded quantifiers |

Modes are attached to function declarations, parameters, variables, and return types.

Sources: [source/vir/src/ast.rs:127-136]()

---

## Mode Checking System

Mode checking is implemented in `source/vir/src/modes.rs` and validates that expressions and statements respect the mode system's rules (`mode_le`, `mode_join`, `mode_meet`).

### Mode Checking Entry Point

```mermaid
graph TB
    Entry["check_crate(krate)<br/>Entry point for mode checking in modes.rs"]
    
    FuncCheck["For each Function"]
    CheckBody["check_function_body()"]
    
    CheckExpr["check_expr()<br/>Mode check expression"]
    CheckStmt["check_stmt()<br/>Mode check statement"]
    CheckPattern["check_pattern()<br/>Mode check pattern"]
    
    Result["ErasureModes<br/>Records variable/call modes"]
    
    Entry --> FuncCheck
    FuncCheck --> CheckBody
    CheckBody --> CheckExpr
    CheckBody --> CheckStmt
    CheckBody --> CheckPattern
    CheckExpr --> Result
    CheckStmt --> Result
```
*Figure 3: Mode Checking Pipeline (`source/vir/src/modes.rs`)*

Sources: [source/vir/src/modes.rs:1-4080]()

### Mode Inference and Coercion

The mode checker tracks the mode of each expression and performs automatic mode coercion where valid using helper functions like `mode_le`, `mode_join`, and `mode_meet`.

Sources: [source/vir/src/modes.rs:21-52]()

### Prophetic Value Tracking

Mode checking tracks `Proph` values (`Proph::No`, `Proph::Yes(ProphReason)`), which represent future values of mutable references or prophetic spec functions:

```mermaid
graph TB
    subgraph "Prophetic Sources"
        MutRefFuture["mut_ref_future(e)<br/>UnaryOp::MutRefFuture"]
        FinalDeref["*final(e)<br/>Dereference of final"]
        AfterBorrow["after_borrow(e)<br/>Future after borrow"]
        ProphFunc["Prophetic spec function"]
        ProphVar["Variable inferred prophetic"]
    end
    
    subgraph "Allowed Contexts"
        SpecFunc["Spec function bodies<br/>(if marked prophetic)"]
        SpecAssert["Assert/assume statements"]
        SpecExpr["Pure spec expressions"]
    end
    
    subgraph "Disallowed Contexts"
        ExecFunc["Exec function arguments"]
        ProofFunc["Proof function with tracked params"]
        Return["Return values"]
        Decreases["Decreases clauses"]
        LoopCond["Loop conditions"]
        MutBorrow["&mut expressions"]
    end
    
    MutRefFuture -.prophetic.-> SpecFunc
    FinalDeref -.prophetic.-> SpecFunc
    AfterBorrow -.prophetic.-> SpecFunc
    ProphFunc -.prophetic.-> SpecFunc
    
    MutRefFuture -.error.-> ExecFunc
    MutRefFuture -.error.-> ProofFunc
    MutRefFuture -.error.-> Return
    MutRefFuture -.error.-> Decreases
```
*Figure 4: Prophetic Value Restrictions (`source/vir/src/modes.rs`)*

Sources: [source/vir/src/modes.rs:53-122]()

---

## Well-Formedness Validation

Well-formedness checking is implemented in `source/vir/src/well_formed.rs` and validates that VIR constructs are semantically valid, properly scoped, and respect visibility rules (`check_typ`, `check_path_and_get_datatype`).

### Well-Formedness Checks Overview

```mermaid
graph TB
    Entry["check_crate(krate) in well_formed.rs"]
    
    subgraph "Global Checks"
        CheckDts["Check all Datatypes<br/>check_datatype()"]
        CheckTraits["Check all Traits<br/>check_trait()"]
        CheckFuncs["Check all Functions<br/>check_function()"]
    end
    
    subgraph "Per-Function Checks"
        CheckVis["Visibility checks"]
        CheckTypes["Type well-formedness<br/>check_typ()"]
        CheckExprs["Expression validity<br/>check_expr()"]
        CheckPats["Pattern validity<br/>check_pattern()"]
    end
    
    subgraph "Type System Checks"
        CheckPath["Path resolution<br/>check_path_and_get_datatype()"]
        CheckAccess["Accessibility<br/>check_datatype_access()"]
        CheckProj["Projection types<br/>check_projection()"]
    end
    
    Entry --> CheckDts
    Entry --> CheckTraits
    Entry --> CheckFuncs
    
    CheckFuncs --> CheckVis
    CheckFuncs --> CheckTypes
    CheckFuncs --> CheckExprs
    CheckFuncs --> CheckPats
    
    CheckTypes --> CheckPath
    CheckPath --> CheckAccess
    CheckTypes --> CheckProj
```
*Figure 5: Well-Formedness Verification Flow (`source/vir/src/well_formed.rs`)*

Sources: [source/vir/src/well_formed.rs:1-165]()

---

## AST Simplification

AST simplification is implemented in `source/vir/src/ast_simplify.rs` and transforms complex VIR-AST constructs into simpler, more uniform representations before SST conversion.

### Simplification Pipeline

```mermaid
graph LR
    Input["VIR AST<br/>from rust_to_vir"]
    
    SimplifyKrate["simplify_krate() in ast_simplify.rs"]
    
    subgraph "Simplification Passes"
        TupleRewrite["Tuple Type Rewriting<br/>N-tuples → Datatype"]
        ClosureRewrite["Closure Rewriting<br/>AnonymousClosure → Datatype"]
        FnDefRewrite["FnDef Rewriting<br/>Track used FnDef types"]
        PatternDesugar["Pattern Desugaring<br/>Complex patterns → simple tests"]
        ChainedOps["Chained Op Desugaring<br/>a <= b <= c → a <= b && b <= c"]
        UpdateDesugar["Struct Update Desugaring<br/>S{f, ..s} → explicit fields"]
    end
    
    Output["Simplified VIR AST"]
    
    Input --> SimplifyKrate
    SimplifyKrate --> TupleRewrite
    TupleRewrite --> ClosureRewrite
    ClosureRewrite --> FnDefRewrite
    FnDefRewrite --> PatternDesugar
    PatternDesugar --> ChainedOps
    ChainedOps --> UpdateDesugar
    UpdateDesugar --> Output
```
*Figure 6: AST Simplification Pipeline (`source/vir/src/ast_simplify.rs`)*

Sources: [source/vir/src/ast_simplify.rs:1-100]()

---

## AST Visitor Infrastructure

The AST visitor pattern is implemented in `source/vir/src/ast_visitor.rs` and provides a generic framework for traversing and transforming VIR AST nodes (`AstVisitor`).

### Visitor Trait

```mermaid
graph TB
    Visitor["AstVisitor&lt;R, Err, Scope&gt; in ast_visitor.rs"]
    
    subgraph "Core Methods (Override these)"
        VisitTyp["visit_typ(&Typ)<br/>→ R::Ret&lt;Typ&gt;"]
        VisitExpr["visit_expr(&Expr)<br/>→ R::Ret&lt;Expr&gt;"]
        VisitStmt["visit_stmt(&Stmt)<br/>→ R::Vec&lt;Stmt&gt;"]
        VisitPattern["visit_pattern(&Pattern)<br/>→ R::Ret&lt;Pattern&gt;"]
        VisitPlace["visit_place(&Place)<br/>→ R::Ret&lt;Place&gt;"]
    end
    
    subgraph "Recursive Traversal (Provided)"
        VisitExprRec["visit_expr_rec()"]
        VisitStmtRec["visit_stmt_rec()"]
        VisitPatternRec["visit_pattern_rec()"]
    end
    
    Visitor --> VisitTyp
    Visitor --> VisitExpr
    Visitor --> VisitStmt
    Visitor --> VisitPattern
    Visitor --> VisitPlace
    
    VisitExpr --> VisitExprRec
    VisitStmt --> VisitStmtRec
    VisitPattern --> VisitPatternRec
```
*Figure 7: Visitor Trait Architecture (`source/vir/src/ast_visitor.rs`)*

Sources: [source/vir/src/ast_visitor.rs:63-115]()

---

## Processing Flow Summary

The complete VIR processing flow connects AST construction, mode validation, well-formedness checks, and AST simplification:

```mermaid
graph TB
    Input["HIR/THIR from rustc"]
    RustToVir["rust_to_vir_* translation<br/>(rust_to_vir_expr.rs)"]
    
    VirAst["VIR AST (ast.rs)"]
    
    subgraph "VIR Processing (This Section)"
        ModeCheck["Mode Checking<br/>modes::check_crate()"]
        WellFormed["Well-Formedness<br/>well_formed::check_crate()"]
        Simplify["AST Simplification<br/>ast_simplify::simplify_krate()"]
    end
    
    SimplifiedAst["Simplified VIR AST"]
    
    ToSst["AST to SST Conversion<br/>(ast_to_sst.rs)"]
    Sst["VIR SST"]
    
    Input --> RustToVir
    RustToVir --> VirAst
    
    VirAst --> ModeCheck
    ModeCheck --> WellFormed
    WellFormed --> Simplify
    
    Simplify --> SimplifiedAst
    SimplifiedAst --> ToSst
    ToSst --> Sst
```
*Figure 8: VIR Processing Pipeline Flow*

Sources: [source/rust_verify/src/rust_to_vir_expr.rs:1-54](), [source/vir/src/ast.rs:1-10](), [source/vir/src/modes.rs:1-20](), [source/vir/src/well_formed.rs:1-35](), [source/vir/src/ast_simplify.rs:1-20](), [source/vir/src/ast_to_sst.rs:1-20]()

---

# Page: SST Generation

# SST Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [source/rust_verify/src/rust_to_vir_expr.rs](source/rust_verify/src/rust_to_vir_expr.rs)
- [source/rust_verify_test/tests/inline.rs](source/rust_verify_test/tests/inline.rs)
- [source/vir/src/ast.rs](source/vir/src/ast.rs)
- [source/vir/src/ast_simplify.rs](source/vir/src/ast_simplify.rs)
- [source/vir/src/ast_to_sst.rs](source/vir/src/ast_to_sst.rs)
- [source/vir/src/ast_util.rs](source/vir/src/ast_util.rs)
- [source/vir/src/ast_visitor.rs](source/vir/src/ast_visitor.rs)
- [source/vir/src/context.rs](source/vir/src/context.rs)
- [source/vir/src/early_exit_cf.rs](source/vir/src/early_exit_cf.rs)
- [source/vir/src/headers.rs](source/vir/src/headers.rs)
- [source/vir/src/modes.rs](source/vir/src/modes.rs)
- [source/vir/src/poly.rs](source/vir/src/poly.rs)
- [source/vir/src/recursion.rs](source/vir/src/recursion.rs)
- [source/vir/src/sst.rs](source/vir/src/sst.rs)
- [source/vir/src/sst_elaborate.rs](source/vir/src/sst_elaborate.rs)
- [source/vir/src/sst_to_air.rs](source/vir/src/sst_to_air.rs)
- [source/vir/src/sst_vars.rs](source/vir/src/sst_vars.rs)
- [source/vir/src/sst_visitor.rs](source/vir/src/sst_visitor.rs)
- [source/vir/src/well_formed.rs](source/vir/src/well_formed.rs)

</details>



This wiki page documents the transformation from expression-oriented VIR AST (Verus Intermediate Representation Abstract Syntax Tree) to statement-oriented SST (Statement-oriented Syntax Tree), a foundational normalization step in the Verus verification pipeline. 

For the preceding translation phase from Rust HIR/THIR to VIR, see [Rust to VIR Translation](#2.1). For information on subsequent lowering from SST to AIR, see [AIR Generation and Encoding](#2.4).

---

## 1. Overview and Core Architecture

SST simplifies VIR AST by removing expression-embedded statements, flattening control flow, and isolating side-effects into explicit statement sequences. While VIR AST expressions can contain nested statements and blocks (`ExprX::Block`), SST expressions (`Exp`) are strictly pure computations [source/vir/src/sst.rs:67-118](). All control flow, assignments, assertions, and variable declarations are lifted into statement sequences (`Stms`) [source/vir/src/sst.rs:176-224]().

The primary entry point for converting a VIR function definition into its SST counterpart is `func_def_to_sst`, located in `source/vir/src/ast_to_sst.rs` [source/vir/src/ast_to_sst.rs:4757]().

**Diagram: AST to SST Core Transformation Flow**
```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
    FunctionAST[""VIRFunctionDefinition""]
    ExpressionAST[""VIRastExpression""]
    StatementAST[""VIRastStatement""]
    end

    subgraph "CodeEntitySpace"
    func_def_to_sst[""ast_to_sst::func_def_to_sst""[ast_to_sst.rs:5585-5886]]
    expr_to_exp_as_stms[""ast_to_sst::expr_to_exp_as_stms""[ast_to_sst.rs:910-1626]]
    stmt_to_stm[""ast_to_sst::stmt_to_stm""[ast_to_sst.rs:2611-3231]]
    StateStruct[""ast_to_sst::State""[ast_to_sst.rs:67-110]]
    FunctionSst[""sst::FunctionSst""[sst.rs:37-65]]
    end

    FunctionAST --> func_def_to_sst
    ExpressionAST --> expr_to_exp_as_stms
    StatementAST --> stmt_to_stm
    func_def_to_sst --> StateStruct
    expr_to_exp_as_stms --> FunctionSst
    stmt_to_stm --> FunctionSst
```
Sources: [source/vir/src/ast_to_sst.rs:910-1626](), [source/vir/src/ast_to_sst.rs:2611-3231](), [source/vir/src/ast_to_sst.rs:4757](), [source/vir/src/sst.rs:37-65]()

---

## 2. SST Data Structures

SST is defined in `source/vir/src/sst.rs` [source/vir/src/sst.rs:1-224]() and mirrors the hierarchical layout of VIR while stripping away language-level syntactical sugars.

| SST Construct | Code Definition | Role in Pipeline |
| :--- | :--- | :--- |
| `Exp` | `source/vir/src/sst.rs:67-118` | Pure expression node used in assertions, conditions, and calculations. Cannot contain statements. |
| `Stm` | `source/vir/src/sst.rs:176-224` | Statement node governing control flow, assignments (`StmX::Assign`), assumptions (`StmX::Assume`), and assertions (`StmX::Assert`). |
| `LocalDecl` | `source/vir/src/sst.rs:120-133` | Explicit declaration of local variables, parameters, and temporaries hoisted to function scopes. |
| `Dest` | `source/vir/src/sst.rs:135-174` | Assignment destination representing lvalues or mutable references receiving values. |

Sources: [source/vir/src/sst.rs:67-224]()

---

## 3. Transformation State and Variable Tracking

The struct `State` in `source/vir/src/ast_to_sst.rs` [source/vir/src/ast_to_sst.rs:67-110]() coordinates scoping, unique variable generation, and renaming across the AST-to-SST boundary. 

### Variable Renaming & Scoping
To prevent variable shadowing conflicts during verification query generation, `State` utilizes scope maps (`ScopeMap<VarIdent, VarIdent>`) via `rename_map` [source/vir/src/ast_to_sst.rs:84-84] and `rename_exp_idents` [source/vir/src/ast_to_sst.rs:88-88]. Variables are distinguished as statement-bound or expression-bound using `VarIdentDisambiguate` variants defined in `source/vir/src/ast.rs` [source/vir/src/ast.rs:61-88]().

**Diagram: State Renaming Architecture**
```mermaid
graph TB
    subgraph "CodeEntitySpace"
    State[""ast_to_sst::State""[ast_to_sst.rs:67-110]]
    rename_var_stm[""ast_to_sst::State::rename_var_stm""[ast_to_sst.rs:299-301]]
    rename_var_exp[""ast_to_sst::State::rename_var_exp""[ast_to_sst.rs:303-305]]
    rename_delayed_to_exp[""ast_to_sst::State::rename_delayed_to_exp""[ast_to_sst.rs:318-333]]
    VarIdentDisambiguate[""ast::VarIdentDisambiguate""[ast.rs:61-88]]
    end

    State --> rename_var_stm
    State --> rename_var_exp
    rename_var_stm --> VarIdentDisambiguate
    rename_var_exp --> VarIdentDisambiguate
    rename_delayed_to_exp --> VarIdentDisambiguate
```
Sources: [source/vir/src/ast.rs:61-88](), [source/vir/src/ast_to_sst.rs:67-110](), [source/vir/src/ast_to_sst.rs:299-333]()

Sources: [source/vir/src/ast.rs:61-88](), [source/vir/src/ast_to_sst.rs:67-110](), [source/vir/src/ast_to_sst.rs:209-357]()

---

## 4. The Sequencer, Early Exits, and Control Flow

Control flow operations such as `break`, `continue`, and `return` in expression-oriented Rust syntax must be normalized into flat statement graphs in SST. This is managed by the `Sequencer` utility and helper types in `source/vir/src/ast_to_sst.rs`.

### The `Maybe` and `Value` Types
To account for diverging control flow (e.g., functions or branches that never return), AST-to-SST functions return `Maybe<Value>` [source/vir/src/ast_to_sst.rs:138-149]():
- `Maybe::Some(Value::Exp(exp))` represents a successfully evaluated expression.
- `Maybe::Some(Value::ImplicitUnit(span))` represents a synthesized unit type value [source/vir/src/ast_to_sst.rs:148-148].
- `Maybe::Never` signifies divergence (e.g., an early `return` or infinite loop), halting subsequent statement emission in the current block [source/vir/src/ast_to_sst.rs:141-141].

### Statement Sequencing
Statement sequences are assembled via `stmts_to_vir` [source/vir/src/ast_to_sst.rs:1685-1847](), which uses `Sequencer` ([source/vir/src/ast_to_sst.rs:1875-1983]()) to append statements sequentially while threading early-exit tracking and variable contexts through block scopes.

Sources: [source/vir/src/ast_to_sst.rs:118-176](), [source/vir/src/ast_to_sst.rs:1685-1983]()

---

## 5. Function Headers and Preconditions

Function specifications (`requires`, `ensures`, `recommends`, and `decreases` clauses) are parsed into function headers during VIR generation and lowered into SST checking blocks. 

The header translation phase constructs `PostConditionInfo` structs [source/vir/src/sst_to_air.rs:46-57]() and hooks precondition and postcondition evaluation expressions into the function body's preamble and epilogue. Recommends checks and decreases clauses are validated to ensure soundness prior to SMT encoding.

Sources: [source/vir/src/sst_to_air.rs:46-57](), [source/vir/src/ast_to_sst.rs:4757]()

---

## 6. Expression and Statement Translation

The lowering process relies on two core mutually recursive transformation routines:
1. `expr_to_exp_as_stms` ([source/vir/src/ast_to_sst.rs:910-1626]()): Lowers a VIR `Expr` into side-effect statements and a `Maybe<Value>`.
2. `stmt_to_stm` ([source/vir/src/ast_to_sst.rs:2611-3231]()): Transforms VIR `Stmt` nodes into SST `Stm` nodes, handling variable declarations, pattern bindings via `pattern_to_vir` [source/rust_verify/src/rust_to_vir_expr.rs:537-797](), loops, and conditional branches.

Sources: [source/rust_verify/src/rust_to_vir_expr.rs:537-797](), [source/vir/src/ast_to_sst.rs:910-1626](), [source/vir/src/ast_to_sst.rs:2611-3231]()

---

## 7. Polymorphism and Place Expressions

### Polymorphism Encoding
Polymorphic types are normalized by `source/vir/src/poly.rs`, which maps generic arguments to universal `Poly` sorts and inserts explicit `Box` and `Unbox` operations (`ExprOrPlace` handling) [source/vir/src/poly.rs:1-99]().

### Place Expressions and ReadKind
Place expressions (lvalues such as variables, field accesses, and dereferences) use `UnfinalizedReadKind` and `ReadKind` (e.g., `ReadKind::Copy`, `ReadKind::Move`, `ReadKind::ImmutBor`, `ReadKind::Spec`) during translation [source/rust_verify/src/rust_to_vir_expr.rs:107-226](), mapping ultimately to SST location expressions (`ExpX::Loc`, `ExpX::VarLoc`) [source/vir/src/sst.rs:67-118]().

Sources: [source/rust_verify/src/rust_to_vir_expr.rs:107-226](), [source/vir/src/poly.rs:1-99](), [source/vir/src/sst.rs:67-118]()

---

# Page: AIR Generation and Encoding

# AIR Generation and Encoding

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [source/rust_verify/src/rust_to_vir_expr.rs](source/rust_verify/src/rust_to_vir_expr.rs)
- [source/vir/src/ast.rs](source/vir/src/ast.rs)
- [source/vir/src/ast_simplify.rs](source/vir/src/ast_simplify.rs)
- [source/vir/src/ast_to_sst.rs](source/vir/src/ast_to_sst.rs)
- [source/vir/src/ast_util.rs](source/vir/src/ast_util.rs)
- [source/vir/src/ast_visitor.rs](source/vir/src/ast_visitor.rs)
- [source/vir/src/context.rs](source/vir/src/context.rs)
- [source/vir/src/datatype_to_air.rs](source/vir/src/datatype_to_air.rs)
- [source/vir/src/def.rs](source/vir/src/def.rs)
- [source/vir/src/modes.rs](source/vir/src/modes.rs)
- [source/vir/src/poly.rs](source/vir/src/poly.rs)
- [source/vir/src/prelude.rs](source/vir/src/prelude.rs)
- [source/vir/src/recursion.rs](source/vir/src/recursion.rs)
- [source/vir/src/sst.rs](source/vir/src/sst.rs)
- [source/vir/src/sst_to_air.rs](source/vir/src/sst_to_air.rs)
- [source/vir/src/sst_vars.rs](source/vir/src/sst_vars.rs)
- [source/vir/src/sst_visitor.rs](source/vir/src/sst_visitor.rs)
- [source/vir/src/well_formed.rs](source/vir/src/well_formed.rs)

</details>



This page documents the final VIR transformation stage that lowers SST (Statement-oriented Syntax Tree) to AIR (Abstract Intermediate Representation), which is then passed to the SMT solver. This encoding bridges the gap between Verus's verification logic and the underlying SMT solver semantics.

For information about the preceding SST generation phase, see [SST Generation](#2.3). For information about SMT solver integration, see [SMT Encoding and Solver Integration](#2.5).

## Overview

The AIR generation phase transforms VIR-SST nodes into AIR commands and expressions that can be understood by SMT solvers (Z3/CVC5). This transformation handles:

- **Type encoding**: Mapping Rust types to SMT sorts via `typ_to_air` in `source/vir/src/sst_to_air.rs`, including polymorphism via boxing (`Poly`)
- **Expression translation**: Converting SST expressions (`Exp`, `ExpX`) to AIR logical formulas via `exp_to_expr`
- **Statement sequencing**: Translating imperative SST statements (`Stm`, `StmX`) to logical assertions and assumptions
- **Function encoding**: Creating SMT function declarations with preconditions (`prefix_requires`), postconditions (`prefix_ensures`), and bodies
- **Datatype encoding**: Generating constructor and accessor axioms for algebraic datatypes

The main entry point is the `sst_to_air` module (`source/vir/src/sst_to_air.rs`), which orchestrates the translation of entire functions and their components into `CommandsWithContext` [source/vir/src/sst_to_air.rs:1-100]().

```mermaid
graph TB
    SST["SST Expression/Statement<br/>(source/vir/src/sst.rs)"]
    SstToAir["sst_to_air.rs<br/>(sst_to_air)"]
    AirAST["AIR AST<br/>(air::ast)"]
    SmtSolver["SMT Solver (Z3/CVC5)"]

    SST --> SstToAir
    SstToAir --> AirAST
    AirAST --> SmtSolver
```
Sources: [source/vir/src/sst_to_air.rs:1-100]()

## Type System Encoding

### Native vs Boxed Types

AIR uses a two-tier type system defined in `source/vir/src/sst_to_air.rs` and `source/vir/src/poly.rs` to handle polymorphism:

```mermaid
graph TB
    VIRType["VIR Type<br/>(Typ / TypX)"]
    Decision{"Type is<br/>polymorphic?"}
    NativeSort["Native SMT Sort<br/>(bool_typ, int_typ, datatypes)"]
    PolySort["Poly Sort<br/>(universal boxed type)"]
    BoxOp["Box / Unbox<br/>Coercions"]

    VIRType --> Decision
    Decision -->|"No"| NativeSort
    Decision -->|"Yes"| PolySort
    NativeSort -.->|"When needed"| BoxOp
    BoxOp --> PolySort

    NativeSort --> AIRExpr["AIR Expression"]
    PolySort --> AIRExpr
```

The `typ_to_air` function (`source/vir/src/sst_to_air.rs`) maps VIR types (`Typ`) to AIR sorts (`air::ast::Typ`):

- **Native types**: `TypX::Bool` maps via `bool_typ()`, integer types (`TypX::Int(_)`) map via `int_typ()`, real numbers map to `TypX::Real`, and transparent datatypes map directly to SMT sorts [source/vir/src/sst_to_air.rs:151-161]().
- **Boxed types**: Type parameters (`TypX::TypParam`), abstract datatypes, and polymorphic instantiations use the universal `Poly` sort [source/vir/src/poly.rs:1-50]().
- **Function types**: `TypX::SpecFn` and array primitives map to AIR's `Fun` sort [source/vir/src/sst_to_air.rs:156-159]().

```mermaid
graph LR
    TypX_Bool["TypX::Bool"] --> bool_typ["bool_typ()"]
    TypX_Int["TypX::Int(_)"] --> int_typ["int_typ()"]
    TypX_Real["TypX::Real"] --> Real["Real sort"]
    TypX_Datatype["TypX::Datatype<br/>(transparent)"] --> DTSort["Datatype sort"]
    TypX_Datatype_Abstract["TypX::Datatype<br/>(abstract)"] --> Poly["Poly sort"]
    TypX_TypParam["TypX::TypParam"] --> Poly
    TypX_Boxed["TypX::Boxed"] --> Poly
    TypX_SpecFn["TypX::SpecFn"] --> Fun["Fun sort"]
```
Sources: [source/vir/src/sst_to_air.rs:151-202](), [source/vir/src/poly.rs:1-50]()

### Type Identifiers and HasType

Every SMT value has an associated **type identifier** that enables runtime type checking via `has_type` predicates [source/vir/src/sst_to_air.rs:328-437]().

```mermaid
graph TB
    typ_to_ids["typ_to_ids(typ)"]

    typ_to_ids --> decorations["Decoration ID<br/>(TypDecoration)"]
    typ_to_ids --> type_id["Core Type ID"]

    type_id --> primitive["Primitive IDs<br/>(TYPE%Array, TYPE%Slice)"]
    type_id --> datatype["Datatype ID<br/>prefix_type_id(path)"]
    type_id --> projection["Projection ID<br/>trait associated types"]

    decorations --> has_type["has_type(expr, type_id)"]
    type_id --> has_type
```

Sources: [source/vir/src/sst_to_air.rs:328-437](), [source/vir/src/sst_to_air.rs:204-214]()

### Monomorphization and Type Paths

Abstract datatypes applied to concrete types are **monomorphized** into distinct SMT sorts using `monotyp_to_path` (`source/vir/src/sst_to_air.rs`) and `MonoTypX` (`source/vir/src/poly.rs`):

```mermaid
graph LR
    MonoTyp["MonoTyp<br/>(MonoTypX)"]
    monotyp_to_path["monotyp_to_path()"]
    Path["Path<br/>(PathX)"]

    MonoTyp --> monotyp_to_path
    monotyp_to_path --> Path

    Path --> prefix_box["prefix_box(path)"]
    Path --> prefix_unbox["prefix_unbox(path)"]
    Path --> prefix_type_id["prefix_type_id(path)"]

    subgraph "Examples"
        Set_u64["Set&lt;u64&gt;"] --> set_u64_path["Set&lt;u64&gt;"]
        Set_bool["Set&lt;bool&gt;"] --> set_bool_path["Set&lt;bool&gt;"]
        Set_T["Set&lt;T&gt;<br/>(generic)"] -.-> Poly_sort["Poly sort"]
    end
```
Sources: [source/vir/src/sst_to_air.rs:113-154](), [source/vir/src/poly.rs:1-100]()

## Expression Translation

### Core Expression Encoding

The core translation routine converts SST expressions (`Exp`, `ExpX`) into AIR expressions (`air::ast::Expr`) [source/vir/src/sst_to_air.rs:1100-1600]().

```mermaid
graph TB
    ExpX["SST ExpX"]

    ExpX --> Const["Const → AIR Const"]
    ExpX --> Var["Var → AIR Ident"]
    ExpX --> Binary["Binary → AIR Binary"]
    ExpX --> Unary["Unary → AIR Unary"]
    ExpX --> Call["Call → Function Application"]
    ExpX --> Bind["Bind → AIR Bind"]

    Const --> ConstInt["Int/Bool/Real literals"]
    Binary --> ArithOps["Arithmetic (+, -, *, /, %)"]
    Binary --> Comparison["Comparison (==, !=, <, <=)"]
    Binary --> BoolOps["Boolean (&&, ||, ==>)"]

    Call --> FuncCall["Static function calls"]
    Call --> CtorCall["Datatype constructors"]
    Call --> InternalFun["Internal functions<br/>(CheckDecreaseHeight, etc.)"]

    Bind --> Quant["Quantifiers (∀, ∃)"]
    Bind --> Lambda["Lambda expressions"]
    Bind --> Let["Let bindings"]
```
Sources: [source/vir/src/sst_to_air.rs:1100-1600]()

### Boxing and Type Invariants

When expressions cross polymorphic boundaries, the encoder inserts box/unbox operations and adds type invariants via `typ_invariant` [source/vir/src/sst_to_air.rs:522-602]():

```mermaid
graph TB
    NativeExpr["Native Expression<br/>(e.g., int)"]
    PolyContext["Polymorphic Context<br/>(e.g., type param)"]

    NativeExpr --> as_box["as_box(ctx, expr, typ)"]
    as_box --> BoxedExpr["Box(expr)"]
    BoxedExpr --> HasType["has_type(Box(expr), type_id)"]

    PolyExpr["Poly Expression"] --> Unbox["Unbox operation"]
    Unbox --> NativeExpr2["Native expression"]

    subgraph "Type Invariants"
        typ_invariant["typ_invariant(typ, expr)"]
        typ_invariant --> IntRange["Integer range checks<br/>(0 ≤ x < 2^64 for u64)"]
        typ_invariant --> NatCheck["Nat check (0 ≤ x)"]
        typ_invariant --> HasTypeCheck["has_type checks"]
    end
```
Sources: [source/vir/src/sst_to_air.rs:522-602](), [source/vir/src/sst_to_air.rs:630-700]()

### Operations and Internal Functions

Arithmetic and bitwise operations are encoded through AIR operations or internal function calls (`InternalFun`):

| VIR Operation | AIR Encoding | Notes |
|---------------|--------------|-------|
| `Add`, `Sub`, `Mul` | AIR arithmetic ops | Unbounded integer arithmetic |
| `EuclideanDiv`, `EuclideanMod` | `EucDiv`, `EucMod` | Euclidean division (rounds toward -∞) [source/vir/src/def.rs:153-154]() |
| `BitXor`, `BitAnd`, `BitOr` | Internal functions | Encoded as mathematical operations |
| `Shl`, `Shr` | Shift functions | Bitwidth-parameterized |
| `Clip{range}` | `Clip(range, expr)` | Truncates to finite range |

Sources: [source/vir/src/sst_to_air.rs:1200-1400](), [source/vir/src/def.rs:150-160]()

## Statement Translation

### Statement Sequencing

SST statements (`Stm`, `StmX`) are translated to AIR using a sequencer mechanism that accumulates assertions and maintains logical context [source/vir/src/sst_to_air.rs:2200-2600]().

```mermaid
graph TB
    StmX["SST StmX"]

    StmX --> Assume["Assume → AIR Assume"]
    StmX --> Assert["Assert → AIR Assert"]
    StmX --> Assign["Assign → Variable update"]
    StmX --> If["If → Branching logic"]
    StmX --> Block["Block → Sequence"]

    Sequencer["Sequencer State"]
    Sequencer --> stms["Statement list"]
    Sequencer --> snapshot_count["Snapshot counter"]

    Assign --> VarVersion["Variable versioning<br/>(x@0, x@1, ...) using SUFFIX_LOCAL_STMT"]
    Assert --> ErrorLabel["Error messages<br/>and spans"]

    If --> ThenBranch["Then branch"]
    If --> ElseBranch["Else branch"]
    ThenBranch --> Merge["Merge contexts"]
    ElseBranch --> Merge
```
Sources: [source/vir/src/sst_to_air.rs:2200-2600](), [source/vir/src/def.rs:37-45]()

### Control Flow and Loops

Loop encoding transforms imperative loops into logical reasoning about loop invariants and decreases clauses [source/vir/src/sst_to_air.rs:2800-3200]().

```mermaid
graph TB
    WhileLoop["While Loop"]

    WhileLoop --> SaveInvars["Save loop invariants<br/>at entry"]
    SaveInvars --> AssumeInvars["Assume invariants"]
    AssumeInvars --> CheckCond["Check loop condition"]

    CheckCond --> LoopBody["Execute loop body"]
    LoopBody --> CheckInvarsHold["Assert invariants<br/>still hold"]
    CheckInvarsHold --> CheckDecreases["Check decreases clause"]

    CheckCond --> ExitLoop["Exit: Assume !condition<br/>Assume invariants"]

    subgraph "Snapshot Points"
        snap_begin["SUFFIX_SNAP_WHILE_BEGIN"]
        snap_end["SUFFIX_SNAP_WHILE_END"]
    end
```
Sources: [source/vir/src/sst_to_air.rs:2800-3200](), [source/vir/src/def.rs:116-120]()

## Function Encoding

### Function Structure

Each VIR function (`Function`) generates multiple AIR components handled by function translation routines:

```mermaid
graph TB
    Function["VIR Function<br/>(Function)"]

    Function --> Decl["Function Declaration<br/>(declare-fun)"]
    Function --> Axioms["Function Axioms"]
    Function --> Body["Function Body Check"]

    Decl --> Params["Parameters"]
    Decl --> RetType["Return Type"]

    Axioms --> ReqAxiom["Precondition Axiom<br/>prefix_requires"]
    Axioms --> EnsAxiom["Postcondition Axiom<br/>prefix_ensures"]
    Axioms --> FuelAxiom["Fuel Axiom<br/>(for recursive functions)"]

    Body --> BodyStm["Body Statement"]
    BodyStm --> ReqAssume["Assume preconditions"]
    BodyStm --> BodyExec["Execute body"]
    BodyStm --> EnsAssert["Assert postconditions"]
```
Sources: [source/vir/src/sst_to_air.rs:1-100]()

### Preconditions and Postconditions

Specifications are encoded as separate functions and axioms using `PostConditionInfo` [source/vir/src/sst_to_air.rs:46-57]():

```mermaid
graph LR
    subgraph "Specification Functions"
        req_fun["req%f"]
        ens_fun["ens%f"]
        f_impl["f (implementation)"]
    end

    req_fun --> params_req["Parameters"]
    ens_fun --> params_ens["Parameters + Return"]

    axiom_req["Axiom: req%f ≡ requires-expr"]
    axiom_ens["Axiom: ens%f ≡ ensures-expr"]

    call_site["Call Site: g()"]
    call_site --> assume_req["Assume: req%f(args)"]
    call_site --> assert_ens["Assert: ens%f(args, result)"]
```
Sources: [source/vir/src/sst_to_air.rs:46-57](), [source/vir/src/def.rs:18-21]()

### Fuel for Recursive Functions

Recursive function unfolding is controlled by **fuel** constants and parameters defined in `source/vir/src/def.rs`:

```mermaid
graph TB
    FuelBool["fuel_bool: Bool"]
    FuelParam["fuel%: Fuel"]

    FuelBool --> zero_fuel["zero (no unfolding)"]
    FuelBool --> succ_fuel["succ(fuel%) (limited unfolding)"]

    RecursiveFunc["Recursive Function f"]
    RecursiveFunc --> FuelCheck{"Has fuel?"}

    FuelCheck -->|"Yes"| Unfold["Unfold f definition"]
    FuelCheck -->|"No"| Opaque["Treat f as opaque"]

    Unfold --> DecreaseFuel["Recursive calls use<br/>decreased fuel"]

    subgraph "Fuel Constants"
        fuel_id["FUEL_ID / FuelId"]
        fuel_type["FUEL_TYPE / Fuel"]
    end
```
Sources: [source/vir/src/def.rs:128-140]()

### Decreases Clauses and Termination

Decreases clauses are checked via internal functions such as `CheckDecreaseHeight` (`source/vir/src/recursion.rs` and `source/vir/src/sst_to_air.rs`):

```mermaid
graph TB
    DecClause["Decreases Clause"]

    DecClause --> SaveAtEntry["Save decreases value<br/>at function entry"]
    SaveAtEntry --> decrease_init["decrease%init variables"]

    RecCall["Recursive Call"]
    RecCall --> EvalNew["Evaluate new<br/>decreases value"]
    EvalNew --> CheckDec["CheckDecreaseInt or<br/>CheckDecreaseHeight"]

    CheckDec --> IntCheck["Integer: 0 ≤ new < old"]
    CheckDec --> HeightCheck["Datatype: height(new) < height(old)"]

    subgraph "Internal Functions"
        CheckDecreaseInt["CheckDecreaseInt(new, old, when_equal)"]
        CheckDecreaseHeight["CheckDecreaseHeight(new, old, when_equal)"]
    end
```
Sources: [source/vir/src/recursion.rs:118-160](), [source/vir/src/sst_to_air.rs:3400-3446]()

## Datatype Encoding

### Constructor and Accessor Functions

Datatypes are encoded as uninterpreted functions with axioms relating constructors and accessors:

```mermaid
graph TB
    Datatype["Datatype: enum Option<T>"]

    Datatype --> Variants["Variants"]
    Variants --> None_Ctor["None constructor"]
    Variants --> Some_Ctor["Some(T) constructor"]

    Some_Ctor --> Some_Field["Some/0 accessor"]

    subgraph "SMT Encoding"
        ctor_fun["option%Some : T → Option<T>"]
        acc_fun["option%Some/0 : Option<T> → T"]

        axiom1["∀ x. option%Some/0(option%Some(x)) = x"]
        axiom2["∀ v. is_variant(v, Some)<br/>⟹ option%Some(option%Some/0(v)) = v"]
    end

    Some_Ctor -.-> ctor_fun
    Some_Field -.-> acc_fun
```
Sources: [source/vir/src/sst_to_air.rs:1-100]()

### Transparent vs Abstract Datatypes

```mermaid
graph LR
    DatatypeTransparency["Datatype Transparency"]

    DatatypeTransparency --> WhenVisible["WhenVisible"]
    DatatypeTransparency --> Never["Never"]

    WhenVisible --> FullAxioms["Full constructor/accessor<br/>axioms generated"]
    Never --> LimitedAxioms["Only has_type axioms"]

    FullAxioms --> ExhaustMatch["Exhaustive pattern<br/>matching support"]
    LimitedAxioms --> OpaqueReasoning["Opaque reasoning"]
```
Sources: [source/vir/src/sst_to_air.rs:1-100]()

### Type Invariants for Datatypes

Datatypes containing bounded integer types or type parameters require type invariants:

```mermaid
graph TB
    Datatype_HasType["has_type(value, datatype_id)"]

    Datatype_HasType --> Fields["For each field"]
    Fields --> FieldType["has_type(field(value), field_type_id)"]

    subgraph "Example: struct Pair { x: u64, y: T }"
        pair_inv["has_type(p, Pair<T>)"]
        pair_inv --> x_inv["0 ≤ p.x < 2^64"]
        pair_inv --> y_inv["has_type(p.y, T)"]
    end
```
Sources: [source/vir/src/sst_to_air.rs:328-437]()

## Special Features

### Quantifiers and Triggers

Quantifiers are encoded with trigger patterns to guide SMT instantiation:

```mermaid
graph TB
    Quant["SST Quantifier<br/>(BndX::Quant)"]

    Quant --> Binders["Variable binders"]
    Quant --> Body["Quantifier body"]
    Quant --> Triggers["Trigger patterns"]

    Binders --> PolyVars["Variables as Poly"]
    Triggers --> AutoTriggers["Automatic trigger<br/>selection"]
    Triggers --> ManualTriggers["Manual #[trigger]<br/>annotations"]

    AIR_Quant["AIR Quantifier<br/>(QuantX)"]
    PolyVars --> AIR_Quant
    Body --> AIR_Quant
    Triggers --> AIR_Quant

    AIR_Quant --> SMT["SMT ∀/∃ with<br/>trigger patterns"]
```
Sources: [source/vir/src/sst_to_air.rs:1100-1600]()

### Internal Functions and Predicates

Special verification constructs use internal functions (`InternalFun`):

| Internal Function | Purpose |
|-------------------|---------|
| `CheckDecreaseInt` | Validate decreases clause for integers [source/vir/src/recursion.rs:118-160]() |
| `CheckDecreaseHeight` | Validate decreases clause for datatypes [source/vir/src/recursion.rs:118-160]() |
| `ClosureReq` | Closure preconditions |
| `ClosureEns` | Closure postconditions |

Sources: [source/vir/src/recursion.rs:118-160](), [source/vir/src/sst_to_air.rs:1100-1600]()

### Snapshot Points and Mutable References

The mutable reference system uses snapshot identifiers and constants from `source/vir/src/def.rs` to track prophetic values:

```mermaid
graph LR
    MutRef["&mut T"]

    MutRef --> Current["MUT_REF_CURRENT"]
    MutRef --> Future["MUT_REF_FUTURE"]

    Current --> CurrentValue["Current value<br/>(at this point)"]
    Future --> PropheticValue["Prophetic value<br/>(at resolution)"]

    Snapshot["Snapshot identifier"]
    Snapshot --> SNAP_CALL["SNAPSHOT_CALL"]
    Snapshot --> SNAP_PRE["SNAPSHOT_PRE"]
    Snapshot --> SNAP_ASSIGN["SNAPSHOT_ASSIGN"]
```
Sources: [source/vir/src/def.rs:111-120](), [source/vir/src/sst_to_air.rs:800-1000]()

---

This completes the AIR generation and encoding phase. The generated AIR commands are then passed to the SMT solver for verification (see [SMT Encoding and Solver Integration](#2.5)).

---

# Page: SMT Encoding and Solver Integration

# SMT Encoding and Solver Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [source/air/src/ast.rs](source/air/src/ast.rs)
- [source/air/src/ast_util.rs](source/air/src/ast_util.rs)
- [source/air/src/block_to_assert.rs](source/air/src/block_to_assert.rs)
- [source/air/src/closure.rs](source/air/src/closure.rs)
- [source/air/src/context.rs](source/air/src/context.rs)
- [source/air/src/main.rs](source/air/src/main.rs)
- [source/air/src/model.rs](source/air/src/model.rs)
- [source/air/src/parser.rs](source/air/src/parser.rs)
- [source/air/src/printer.rs](source/air/src/printer.rs)
- [source/air/src/smt_process.rs](source/air/src/smt_process.rs)
- [source/air/src/smt_verify.rs](source/air/src/smt_verify.rs)
- [source/air/src/tests.rs](source/air/src/tests.rs)
- [source/air/src/typecheck.rs](source/air/src/typecheck.rs)
- [source/air/src/var_to_const.rs](source/air/src/var_to_const.rs)
- [source/air/src/visitor.rs](source/air/src/visitor.rs)
- [source/rust_verify/src/commands.rs](source/rust_verify/src/commands.rs)
- [source/rust_verify/src/expand_errors_driver.rs](source/rust_verify/src/expand_errors_driver.rs)
- [source/rust_verify/src/singular.rs](source/rust_verify/src/singular.rs)
- [source/rust_verify_test/tests/expand_errors.rs](source/rust_verify_test/tests/expand_errors.rs)
- [source/vir/src/expand_errors.rs](source/vir/src/expand_errors.rs)
- [source/vstd/build.rs](source/vstd/build.rs)

</details>



## Purpose and Scope

This page documents the final stage of Verus's verification pipeline: converting AIR (Abstract Intermediate Representation) to SMT-LIB format and interfacing with SMT solvers (Z3 and CVC5) to verify correctness properties. This stage takes the output from AIR generation (see [AIR Generation and Encoding](#2.4)) and produces verification results.

The SMT encoding and solver integration system is responsible for:
- Converting AIR AST nodes to SMT-LIB S-expressions via `air::printer::Printer` [source/air/src/printer.rs:78-92]()
- Managing SMT solver processes via `air::context::Context` [source/air/src/context.rs:96-128]()
- Checking queries and collecting results via `air::smt_verify::smt_check_assertion` [source/air/src/smt_verify.rs:145-152]()
- Extracting counterexample models via `air::model::Model` [source/air/src/model.rs:25-31]()
- Reporting errors with proper labels and diagnostics

Sources: [source/air/src/printer.rs:78-92](), [source/air/src/context.rs:96-128](), [source/air/src/smt_verify.rs:145-152](), [source/air/src/model.rs:25-31]()

## Architecture Overview

The SMT encoding system transforms AIR queries into SMT-LIB format and coordinates with external SMT solvers to determine validity.

### High-Level Data Flow (Code Entity Bridge)

```mermaid
graph TB
    subgraph "AIR Layer"
        Query["air::ast::QueryX"]
        Decls["air::ast::DeclX"]
        Assertion["air::ast::StmtX"]
    end
    
    subgraph "Preprocessing"
        VarToConst["air::var_to_const::lower_expr"]
        BlockToAssert["air::block_to_assert"]
    end
    
    subgraph "SMT-LIB Generation"
        Printer["air::printer::Printer"]
        Emitter["air::context::Context::smt_log"]
        SMTNodes["sise::TreeNode"]
    end
    
    subgraph "Solver Interface"
        SmtProcess["air::smt_process::SmtProcess"]
        Z3["Z3 Solver"]
        CVC5["CVC5 Solver"]
    end
    
    subgraph "Results"
        Parser["air::parser::Parser"]
        Model["air::model::Model"]
        ValidityResult["air::context::ValidityResult"]
    end
    
    Query --> VarToConst
    VarToConst --> BlockToAssert
    BlockToAssert --> Printer
    Decls --> Printer
    Assertion --> Printer
    
    Printer --> Emitter
    Emitter --> SMTNodes
    
    SMTNodes --> SmtProcess
    SmtProcess --> Z3
    SmtProcess --> CVC5
    
    Z3 --> Parser
    CVC5 --> Parser
    Parser --> Model
    Model --> ValidityResult
```

Sources: [source/air/src/smt_verify.rs:475-553](), [source/air/src/context.rs:458-488](), [source/air/src/var_to_const.rs:18-35](), [source/air/src/model.rs:25-31]()

## Key Components

### Context: The Central Coordinator

The `air::context::Context` struct orchestrates all SMT interaction and maintains state across verification queries.

```mermaid
graph TB
    Context["air::context::Context"]
    
    subgraph "Solver Management"
        SmtProcess["smt_process: Option<SmtProcess>"]
        Solver["solver: SmtSolver"]
        ExpectedVersion["expected_solver_version: Option<String>"]
    end
    
    subgraph "Logging and Emitters"
        AirInitLog["air_initial_log: Emitter"]
        AirMiddleLog["air_middle_log: Emitter"]
        AirFinalLog["air_final_log: Emitter"]
        SmtLog["smt_log: Emitter"]
        TranscriptLog["smt_transcript_log: Option<Box<dyn Write>>"]
    end
    
    subgraph "State Tracking"
        ContextState["state: ContextState"]
        AxiomInfos["axiom_infos: ScopeMap<Ident, Arc<AxiomInfo>>"]
        Typing["typing: Typing"]
    end
    
    subgraph "Configuration"
        Rlimit["rlimit: u32"]
        Debug["debug: bool"]
        UsageInfo["usage_info_enabled: bool"]
    end
    
    Context --> SmtProcess
    Context --> Solver
    Context --> SmtLog
    Context --> ContextState
    Context --> Rlimit
```

**Key Fields:**
- `smt_process`: Lazily-initialized SMT solver process [source/air/src/context.rs:98]()
- `solver`: Either `SmtSolver::Z3` or `SmtSolver::Cvc5` [source/air/src/context.rs:127]()
- `smt_log`: Emitter that generates SMT-LIB commands [source/air/src/context.rs:116]()
- `state`: Tracks query state (`ContextState`) [source/air/src/context.rs:121]()
- `rlimit`: Resource limit for solver (Z3 only) [source/air/src/context.rs:112]()
- `axiom_infos`: Tracks labeled axioms for error reporting [source/air/src/context.rs:99]()

Sources: [source/air/src/context.rs:96-128](), [source/air/src/context.rs:130-204]()

### Printer: AIR to SMT-LIB Conversion

The `air::printer::Printer` struct converts AIR AST nodes to SMT-LIB S-expressions represented as `sise::TreeNode` trees [source/air/src/printer.rs:78-92]().

| Method | Purpose | Returns |
|--------|---------|---------|
| `typ_to_node(&Typ)` | Convert AIR type to SMT sort | `Node` [source/air/src/printer.rs:94]() |
| `expr_to_node(&Expr)` | Convert AIR expression to SMT term | `Node` [source/air/src/printer.rs:144]() |

Sources: [source/air/src/printer.rs:78-92](), [source/air/src/printer.rs:94-118](), [source/air/src/printer.rs:144-185]()

## Query Preprocessing

Before SMT encoding, queries undergo two critical transformations to convert high-level AIR constructs to first-order logic.

### Variable-to-Constant Lowering

The `air::var_to_const` module converts mutable variables and snapshots into immutable constants for SMT solvers [source/air/src/var_to_const.rs:1-4]().

**Key Function:** `air::var_to_const::lower_expr` [source/air/src/var_to_const.rs:18-35]()

The transformation maintains a version counter for each variable and creates new constants for each assignment:
- `x@0`: initial value (havoc'd)
- `x@1`: value after first assignment
- `x@2`: value after second assignment

Sources: [source/air/src/var_to_const.rs:10-35](), [source/air/src/var_to_const.rs:128-158]()

### Block-to-Assert Transformation

The `air::block_to_assert` module converts imperative statement blocks to single assertions using weakest precondition calculus.

Sources: [source/air/src/block_to_assert.rs:1-89]()

## SMT-LIB Generation Pipeline

### Emitter and Node Structure

The `air::emitter::Emitter` class buffers SMT-LIB commands and manages logging. SMT-LIB commands are represented as S-expressions using the `sise::TreeNode` enum [source/air/src/printer.rs:9-14]().

```rust
pub enum TreeNode {
    Atom(String),
    List(Vec<TreeNode>),
}
```

Sources: [source/air/src/printer.rs:9-14](), [source/air/src/emitter.rs:1-100]()

## Assertion Labeling and Error Reporting

To enable precise error reporting, Verus labels assertions and axioms using `air::smt_verify::label_asserts` before sending them to the solver [source/air/src/smt_verify.rs:13-84]().

### Label Assignment Process

1. Traverse expression tree looking for `ExprX::LabeledAssertion` and `ExprX::LabeledAxiom` [source/air/src/smt_verify.rs:44-81]()
2. Generate unique label identifiers (e.g., `@PREFIX_LABEL_0`) [source/air/src/smt_verify.rs:45]()
3. Create boolean constant declarations and store `AssertionInfo` or `AxiomInfo` [source/air/src/smt_verify.rs:47-74]()
4. Replace labeled node with an implication `(label => expr)` [source/air/src/smt_verify.rs:57-80]()

Sources: [source/air/src/smt_verify.rs:13-84](), [source/air/src/context.rs:21-38]()

## Query Verification Process

### Main Verification Flow (Code Entity Bridge)

```mermaid
sequenceDiagram
    participant User as air::main
    participant Context as air::context::Context
    participant Preprocessor as air::var_to_const
    participant Printer as air::printer::Printer
    participant Solver as air::smt_verify::smt_check_assertion
    participant ModelParser as air::parser::Parser
    
    User->>Context: command(CheckValid)
    Context->>Preprocessor: lower_query()
    Preprocessor->>Printer: expr_to_node()
    Context->>Solver: smt_check_assertion()
    Solver->>Solver: check-sat
    
    alt Result is unsat (Valid)
        Solver-->>Context: ValidityResult::Valid
        Context-->>User: Valid
    else Result is sat (Invalid)
        Solver-->>Context: ValidityResult::Invalid
        Context->>ModelParser: lines_to_model()
        ModelParser-->>Context: Model
        Context-->>User: Invalid with Model
    end
```

Sources: [source/air/src/context.rs:458-488](), [source/air/src/smt_verify.rs:145-362](), [source/air/src/parser.rs:715-825]()

### Assertion Checking Details

The `air::smt_verify::smt_check_assertion` function implements the core verification loop:
1. Setup disabled assertions for incremental reporting [source/air/src/smt_verify.rs:153-174]()
2. Set resource limits (`rlimit`) for Z3 [source/air/src/context.rs:112]()
3. Issue `(check-sat)` and parse result ("unsat", "sat", "unknown") [source/air/src/smt_verify.rs:145-362]()
4. Extract counterexample model via `air::model::Model` when `sat` is returned [source/air/src/smt_verify.rs:401-473]()

Sources: [source/air/src/smt_verify.rs:140-362](), [source/air/src/context.rs:112]()

## Model Extraction and Error Reporting

When verification fails, `air::model::Model` provides an AIR-level interface to the counterexample model returned by the SMT solver [source/air/src/model.rs:1-31]().

### Model Structure and Parsing

The `air::parser::Parser::lines_to_model` method parses SMT-LIB model output into `ModelDef` structures containing parameter lists, return types, and expression bodies [source/air/src/model.rs:11-21]().

Sources: [source/air/src/model.rs:1-69](), [source/air/src/parser.rs:715-825]()

## Solver-Specific Handling

Verus supports two SMT solvers (`air::context::SmtSolver`): `Z3` and `Cvc5` [source/air/src/context.rs:74-78]().

- **Z3**: Supports resource limits (`rlimit`), statistics, unsat cores, and trace files [source/air/src/context.rs:112](), [source/air/src/smt_verify.rs:364-399]().
- **CVC5**: Uses `(set-logic ALL)` and `:incremental true` [source/air/src/context.rs:321-325]().

Sources: [source/air/src/context.rs:74-94](), [source/air/src/context.rs:307-336](), [source/air/src/smt_verify.rs:119-138]()

## Solver Process Management

Communication with the external solver binary is managed by `air::smt_process::SmtProcess`, providing lazy initialization, command buffering, and process lifecycle control [source/air/src/context.rs:206-215]().

Sources: [source/air/src/context.rs:206-215](), [source/air/src/smt_process.rs:1-243]()

## Summary of Key Files

| File | Primary Responsibility |
|------|----------------------|
| `source/air/src/smt_verify.rs` | Query checking, assertion labeling, and model extraction [source/air/src/smt_verify.rs:1-575]() |
| `source/air/src/context.rs` | Context management, solver coordination, and query lifecycle [source/air/src/context.rs:1-605]() |
| `source/air/src/printer.rs` | AIR to SMT-LIB AST-to-Node conversion [source/air/src/printer.rs:1-665]() |
| `source/air/src/model.rs` | Counterexample model representation [source/air/src/model.rs:1-69]() |
| `source/air/src/parser.rs` | SMT output and model parsing [source/air/src/parser.rs:1-890]() |
| `source/air/src/var_to_const.rs` | Mutable variable elimination [source/air/src/var_to_const.rs:1-258]() |

Sources: [source/air/src/smt_verify.rs:1-575](), [source/air/src/context.rs:1-605](), [source/air/src/printer.rs:1-665](), [source/air/src/model.rs:1-69](), [source/air/src/parser.rs:1-890](), [source/air/src/var_to_const.rs:1-258]()

---

# Page: Macro System and Syntax

# Macro System and Syntax

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dependencies/syn/src/parse.rs](dependencies/syn/src/parse.rs)
- [source/builtin_macros/src/attr_block_trait.rs](source/builtin_macros/src/attr_block_trait.rs)
- [source/builtin_macros/src/attr_rewrite.rs](source/builtin_macros/src/attr_rewrite.rs)
- [source/builtin_macros/src/lib.rs](source/builtin_macros/src/lib.rs)
- [source/builtin_macros/src/syntax.rs](source/builtin_macros/src/syntax.rs)
- [source/rust_verify_test/tests/lifetime.rs](source/rust_verify_test/tests/lifetime.rs)
- [source/rust_verify_test/tests/regression.rs](source/rust_verify_test/tests/regression.rs)
- [source/rust_verify_test/tests/syntax_attr.rs](source/rust_verify_test/tests/syntax_attr.rs)

</details>



## Overview

Verus extends Rust syntax with verification annotations through a procedural macro system. The macro layer transforms verification-specific syntax (specifications, ghost code, proof blocks) into standard Rust code annotated with attributes that the verifier can process. The system supports selective ghost code erasure, allowing the same source to compile for both verification and executable builds.

The macro system consists of three primary child topics, documented in detail below:
1. **`verus!` and attribute-based syntax** — Documented in [verus! Macro and Attribute System](#3.1) [source/builtin_macros/src/lib.rs:84-116]()
2. **State machine macros** — Documented in [State Machine Macros](#3.2) [source/state_machines_macros/src/lib.rs:1-40]()
3. **Parser and pretty-printer forks** — Documented in [verus_syn and prettyplease Forks](#3.3)

**Related Pages**: For VIR translation of macro output, see [Rust to VIR Translation](#2.1). For the mode system, see [Three-Mode System (Spec/Proof/Exec)](#5.1).

**Sources**: [source/builtin_macros/src/lib.rs:1-50](), [source/state_machines_macros/src/lib.rs:1-40]()

---

## High-Level Architecture

The macro system transforms user-written Verus syntax through multiple stages in the `builtin_macros` and `state_machines_macros` crates before reaching the verifier (`rust_verify`).

**Diagram: Macro System Processing Flow**

```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        VerusMacro["VerusMacroCode<br/>verus! { fn f() requires x > 0 { } }"]
        AttrSyntax["AttributeSyntax<br/>#[verus_spec(...)] fn f() { }"]
        StateMachine["ProtocolDSL<br/>state_machine! { ... }"]
    end
    
    subgraph "CodeEntitySpace"
        BuiltinMacros["builtin_macros::syntax<br/>syntax.rs, attr_rewrite.rs"]
        SMacros["state_machines_macros<br/>parse_transition.rs"]
        VerusSyn["verus_syn::parse<br/>Extended Rust grammar"]
        ExtractSpecs["syntax::Visitor<br/>Extract specifications"]
        EraseGhost["EraseGhost::erase<br/>Ghost code erasure"]
        VerifierAttrs["rust_verify::attributes<br/>#[verifier::*] attributes"]
    end
    
    VerusMacro --> BuiltinMacros
    AttrSyntax --> BuiltinMacros
    StateMachine --> SMacros
    
    BuiltinMacros --> VerusSyn
    SMacros --> VerusSyn
    
    VerusSyn --> ExtractSpecs
    VerusSyn --> EraseGhost
    
    ExtractSpecs --> VerifierAttrs
    EraseGhost --> VerifierAttrs
```

**Sources**: [source/builtin_macros/src/lib.rs:86-136](), [source/builtin_macros/src/syntax.rs:74-100]()

---

## 3.1. verus! Macro and Attribute System

The `verus!` macro is the primary interface for adding verification annotations to Rust code. It processes Verus-specific syntax and converts it to standard Rust with verifier attributes. For executable code that needs verification without wrapping blocks, `#[verus_spec]` and `#[verus_verify]` attributes provide an alternative attribute-based syntax.

**Diagram: verus! Macro Transformation**

```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        UserSpecs["UserSpecifications<br/>requires, ensures, invariant, decreases"]
        GhostBlocks["GhostAndProofBlocks<br/>ghost, tracked, proof! { }"]
    end
    
    subgraph "CodeEntitySpace"
    classDef codeClass font-family:monospace;
        VisitorStruct["syntax::Visitor<br/>source/builtin_macros/src/syntax.rs:81"]
        RewriteItems["syntax::rewrite_items<br/>source/builtin_macros/src/lib.rs:91"]
        AttrRewrite["attr_rewrite::rewrite_verus_attribute<br/>source/builtin_macros/src/attr_rewrite.rs:109"]
        VerifierAttrs["verifier::* attributes<br/>#[verifier::spec], #[verifier::proof]"]
    end
    
    UserSpecs --> VisitorStruct
    GhostBlocks --> VisitorStruct
    RewriteItems --> VisitorStruct
    AttrRewrite --> VisitorStruct
    VisitorStruct --> VerifierAttrs
```

For full details on syntax transformation, ghost code erasure, attribute-based specs, and specification statement handling, see [verus! Macro and Attribute System](#3.1).

**Sources**: [source/builtin_macros/src/lib.rs:86-116](), [source/builtin_macros/src/syntax.rs:74-100](), [source/builtin_macros/src/attr_rewrite.rs:109-150]()

---

## 3.2. State Machine Macros

State machine macros provide a domain-specific language (`state_machine!` and `tokenized_state_machine!`) for specifying protocols and concurrent systems. They generate verified state machine implementations with strong safety guarantees and concurrency tokens.

**Key Concepts**:
- **Field Declarations**: Sharding strategies for partitioning resources (`#[sharding(option)]`, `#[sharding(variable)]`)
- **Transition DSL**: Special statements like `update`, `add`, `remove`, `have`, `guard`
- **Token Generation**: Creating proof token types and exchange methods for concurrent access

For detailed information on the transition DSL, parsing logic, and token generation, see [State Machine Macros](#3.2).

**Sources**: [source/state_machines_macros/src/parse_transition.rs:1-100](), [source/state_machines_macros/src/to_token_stream.rs:33-85]()

---

## 3.3. verus_syn and prettyplease Forks

Verus maintains specialized forks of the popular Rust parsing and pretty-printing libraries (`syn` and `prettyplease`), referred to as `verus_syn`. These forks extend the standard Rust grammar to support Verus-specific constructs (such as spec clauses, quantifiers, and ghost syntax) without conflicting with standard Rust macro parsing.

For details on the forked parser structure, grammar extensions, and pretty-printing support, see [verus_syn and prettyplease Forks](#3.3).

**Sources**: [source/builtin_macros/src/syntax.rs:15-45](), [dependencies/syn/src/parse.rs:1-50]()

---

# Page: verus! Macro and Attribute System

# verus! Macro and Attribute System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dependencies/syn/src/parse.rs](dependencies/syn/src/parse.rs)
- [examples/guide/exec_spec_unverified.rs](examples/guide/exec_spec_unverified.rs)
- [examples/guide/exec_spec_verified.rs](examples/guide/exec_spec_verified.rs)
- [source/builtin_macros/src/atomic_ghost.rs](source/builtin_macros/src/atomic_ghost.rs)
- [source/builtin_macros/src/attr_block_trait.rs](source/builtin_macros/src/attr_block_trait.rs)
- [source/builtin_macros/src/attr_rewrite.rs](source/builtin_macros/src/attr_rewrite.rs)
- [source/builtin_macros/src/contrib/exec_spec.rs](source/builtin_macros/src/contrib/exec_spec.rs)
- [source/builtin_macros/src/lib.rs](source/builtin_macros/src/lib.rs)
- [source/builtin_macros/src/struct_decl_inv.rs](source/builtin_macros/src/struct_decl_inv.rs)
- [source/builtin_macros/src/syntax.rs](source/builtin_macros/src/syntax.rs)
- [source/docs/guide/src/exec_spec.md](source/docs/guide/src/exec_spec.md)
- [source/rust_verify_test/tests/exec_spec_unverified.rs](source/rust_verify_test/tests/exec_spec_unverified.rs)
- [source/rust_verify_test/tests/exec_spec_verified.rs](source/rust_verify_test/tests/exec_spec_verified.rs)
- [source/rust_verify_test/tests/lifetime.rs](source/rust_verify_test/tests/lifetime.rs)
- [source/rust_verify_test/tests/regression.rs](source/rust_verify_test/tests/regression.rs)
- [source/rust_verify_test/tests/struct_with_invariants.rs](source/rust_verify_test/tests/struct_with_invariants.rs)
- [source/rust_verify_test/tests/syntax_attr.rs](source/rust_verify_test/tests/syntax_attr.rs)
- [source/rust_verify_test/tests/user_defined_type_invariants.rs](source/rust_verify_test/tests/user_defined_type_invariants.rs)
- [source/vir/src/user_defined_type_invariants.rs](source/vir/src/user_defined_type_invariants.rs)
- [source/vstd/contrib/exec_spec/map.rs](source/vstd/contrib/exec_spec/map.rs)
- [source/vstd/contrib/exec_spec/mod.rs](source/vstd/contrib/exec_spec/mod.rs)

</details>



## Purpose and Scope

This document describes the `verus!` macro and its associated attribute system, which serves as the primary interface between user-written Verus code and the verification pipeline. The system performs macro expansion, syntax transformation via a fork of `syn` (`verus_syn`), conditional ghost code erasure, attribute-based specifications, and specification statement processing before feeding code into the Rust compiler and VIR translation pipeline.

Sources: [source/builtin_macros/src/lib.rs:84-135](), [source/builtin_macros/src/syntax.rs:1-100]()

## Macro System Architecture and Entry Points

The `builtin_macros` crate exposes procedural macros defined at the crate root [source/builtin_macros/src/lib.rs:84-116](). These macros parse incoming token streams and dispatch them to syntax rewriting engines located in `builtin_macros/src/syntax.rs`.

```mermaid
graph TB
    subgraph "Natural Language Space"
    UserCode["Verus Source Block"]
    MacroCall["Macro Invocation"]
    end

    subgraph "Code Entity Space"
    VerusMacro["builtin_macros::verus(input)"]
    RewriteItems["builtin_macros::syntax::rewrite_items()"]
    VisTransform["builtin_macros::syntax::Visitor"]
    OutputTokenStream["proc_macro2::TokenStream"]
    end

    UserCode --> MacroCall
    MacroCall --> VerusMacro
    VerusMacro --> RewriteItems
    RewriteItems --> VisTransform
    VisTransform --> OutputTokenStream

    classDef default fill:none,stroke:#000,stroke-width:1px;
```
*Diagram 1: Macro Processing Architecture bridging natural language concepts to source code entities.*

Sources: [source/builtin_macros/src/lib.rs:84-116](), [source/builtin_macros/src/syntax.rs:1-100]()

The available macro entry points include:
- `verus!`: Processes standard blocks containing items and statements [source/builtin_macros/src/lib.rs:100-102]().
- `verus_impl!`: Specialized for non-trait impl blocks [source/builtin_macros/src/lib.rs:105-108]().
- `verus_trait_impl!`: Specialized for trait impl blocks [source/builtin_macros/src/lib.rs:110-114]().
- `verus_keep_ghost!` / `verus_erase_ghost!`: Explicitly force ghost preservation or erasure [source/builtin_macros/src/lib.rs:90-98]().

Sources: [source/builtin_macros/src/lib.rs:84-116]()

## Ghost Code Erasure Modes

Ghost code handling is controlled by the `EraseGhost` enum, which determines whether ghost annotations and blocks are retained for verification, compiled into stubs, or completely stripped [source/builtin_macros/src/lib.rs:50-81]().

```mermaid
graph TB
    subgraph "Natural Language Space"
    KeepMode["Keep Ghost Code"]
    EraseMode["Erase Ghost, Keep Stubs"]
    EraseAllMode["Erase All Ghost Code"]
    end

    subgraph "Code Entity Space"
    EnumKeep["EraseGhost::Keep"]
    EnumErase["EraseGhost::Erase"]
    EnumEraseAll["EraseGhost::EraseAll0"]
    CfgFunc["builtin_macros::cfg_erase()"]
    end

    KeepMode --> EnumKeep
    EraseMode --> EnumErase
    EraseAllMode --> EnumEraseAll
    CfgFunc --> EnumKeep
    CfgFunc --> EnumErase
    CfgFunc --> EnumEraseAll

    classDef default fill:none,stroke:#000,stroke-width:1px;
```
*Diagram 2: Erasure Modes bridging user configuration to `EraseGhost` variants.*

The active mode is resolved at compile time via `cfg_erase()`, inspecting environment variables like `VSTD_KIND` and conditional compilation flags such as `verus_keep_ghost` and `verus_keep_ghost_body` [source/builtin_macros/src/lib.rs:136-160]().

Sources: [source/builtin_macros/src/lib.rs:50-160](), [source/builtin_macros/src/syntax.rs:64-71]()

## Visitor Pattern and AST Transformation

Syntax rewriting relies heavily on the `Visitor` struct, which implements mutable traversal over the `verus_syn` AST [source/builtin_macros/src/syntax.rs:74-112]().

```mermaid
graph TB
    subgraph "Natural Language Space"
    ASTTraversal["AST Tree Traversal"]
    StateTracking["Context State Tracking"]
    end

    subgraph "Code Entity Space"
    VisitorStruct["builtin_macros::syntax::Visitor"]
    VisitFn["builtin_macros::syntax::Visitor::visit_item_fn_mut"]
    VisitExpr["builtin_macros::syntax::Visitor::visit_expr_mut"]
    VisitLocal["builtin_macros::syntax::Visitor::visit_local_mut"]
    end

    ASTTraversal --> VisitorStruct
    StateTracking --> VisitorStruct
    VisitorStruct --> VisitFn
    VisitorStruct --> VisitExpr
    VisitorStruct --> VisitLocal

    classDef default fill:none,stroke:#000,stroke-width:1px;
```
*Diagram 3: Visitor Pattern mapping structural traversal to `Visitor` methods.*

The `Visitor` maintains various counters and context flags:
- `erase_ghost`: Determines active erasure policy [source/builtin_macros/src/syntax.rs:82]()
- `inside_ghost`: Nesting depth counter for ghost scopes [source/builtin_macros/src/syntax.rs:85]()
- `inside_type`: Tracks type context during translation [source/builtin_macros/src/syntax.rs:89]()
- `inside_arith`: Tracks arithmetic widening and fixed bitwidth context [source/builtin_macros/src/syntax.rs:103]()

Sources: [source/builtin_macros/src/syntax.rs:74-112]()

## Specification Statement Processing

Specification clauses attached to function signatures (such as `requires`, `ensures`, `decreases`, and `opens_invariants`) are transformed into explicit runtime or verification statement calls at the entry of the function body [source/builtin_macros/src/syntax.rs:549-826]().

For instance, an `ensures` clause with a return pattern is translated to call `verus_builtin::ensures` [source/builtin_macros/src/syntax.rs:864-900](). If a return pattern name conflicts with local identifiers or function names, it undergoes hygienic renaming to `__verus_tmp_ret`, and `verus_builtin::constrain_type` is injected [source/builtin_macros/src/syntax.rs:656-714]().

Sources: [source/builtin_macros/src/syntax.rs:549-900]()

## Attribute System and `attr_rewrite`

In addition to explicit `verus!` blocks, Verus supports standard Rust syntax annotated with attributes via the `attr_rewrite` module [source/builtin_macros/src/attr_rewrite.rs:1-50]().
- `#[verus_verify]`: Annotates items (structs, traits, constants) requiring verification [source/builtin_macros/src/attr_rewrite.rs:1-12]().
- `#[verus_spec(...)]`: Attaches preconditions, postconditions, and loop invariants directly to standard Rust functions or loops [source/builtin_macros/src/attr_rewrite.rs:8-13]().
- Verifier attributes like `#[verifier(external)]`, `#[verifier(opaque)]`, and `#[verifier(rlimit)]` are preserved and passed to the internal verifier [source/builtin_macros/src/attr_rewrite.rs:120-150]().

Sources: [source/builtin_macros/src/attr_rewrite.rs:1-150](), [source/builtin_macros/src/syntax.rs:518-527]()

## Mode Tracking, Ghost Unwrapping, and Arithmetic Context

The macro processor automatically unwraps `Ghost(x)` and `Tracked(x)` parameters in function signatures [source/builtin_macros/src/syntax.rs:441-484](). Parameters are renamed to temporary identifiers, and proof blocks are injected into the function body to initialize the user variables via `.view()` or `.get()` methods [source/builtin_macros/src/syntax.rs:456-482]().

Arithmetic expressions are analyzed using the `InsideArith` context. Under `InsideArith::Widen`, numeric literals automatically receive the unbounded `int` type rather than falling back to default Rust fixed-width integer inference [source/builtin_macros/src/syntax.rs:73-103]().

Sources: [source/builtin_macros/src/syntax.rs:73-103](), [source/builtin_macros/src/syntax.rs:441-484]()

Sources: [source/builtin_macros/src/lib.rs:1-160](), [source/builtin_macros/src/syntax.rs:1-1147](), [source/builtin_macros/src/attr_rewrite.rs:1-150]()

---

# Page: State Machine Macros

# State Machine Macros

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/state_machines/arc.rs](examples/state_machines/arc.rs)
- [examples/state_machines/reference-examples/strategy_option.rs](examples/state_machines/reference-examples/strategy_option.rs)
- [source/builtin_macros/src/is_variant.rs](source/builtin_macros/src/is_variant.rs)
- [source/docs/state_machines/src/SUMMARY.md](source/docs/state_machines/src/SUMMARY.md)
- [source/docs/state_machines/src/components.md](source/docs/state_machines/src/components.md)
- [source/docs/state_machines/src/examples/rc-exercises.md](source/docs/state_machines/src/examples/rc-exercises.md)
- [source/docs/state_machines/src/examples/rc.md](source/docs/state_machines/src/examples/rc.md)
- [source/docs/state_machines/src/invariants.md](source/docs/state_machines/src/invariants.md)
- [source/docs/state_machines/src/strategy-persistent-bool.md](source/docs/state_machines/src/strategy-persistent-bool.md)
- [source/docs/state_machines/src/transition-language.md](source/docs/state_machines/src/transition-language.md)
- [source/rust_verify/src/def.rs](source/rust_verify/src/def.rs)
- [source/rust_verify_test/tests/state_machines.rs](source/rust_verify_test/tests/state_machines.rs)
- [source/state_machines_macros/src/ast.rs](source/state_machines_macros/src/ast.rs)
- [source/state_machines_macros/src/case_macro.rs](source/state_machines_macros/src/case_macro.rs)
- [source/state_machines_macros/src/concurrency_tokens.rs](source/state_machines_macros/src/concurrency_tokens.rs)
- [source/state_machines_macros/src/field_access_visitor.rs](source/state_machines_macros/src/field_access_visitor.rs)
- [source/state_machines_macros/src/ident_visitor.rs](source/state_machines_macros/src/ident_visitor.rs)
- [source/state_machines_macros/src/inherent_safety_conditions.rs](source/state_machines_macros/src/inherent_safety_conditions.rs)
- [source/state_machines_macros/src/lib.rs](source/state_machines_macros/src/lib.rs)
- [source/state_machines_macros/src/parse_token_stream.rs](source/state_machines_macros/src/parse_token_stream.rs)
- [source/state_machines_macros/src/parse_transition.rs](source/state_machines_macros/src/parse_transition.rs)
- [source/state_machines_macros/src/safety_conditions.rs](source/state_machines_macros/src/safety_conditions.rs)
- [source/state_machines_macros/src/self_type_visitor.rs](source/state_machines_macros/src/self_type_visitor.rs)
- [source/state_machines_macros/src/simplification.rs](source/state_machines_macros/src/simplification.rs)
- [source/state_machines_macros/src/to_relation.rs](source/state_machines_macros/src/to_relation.rs)
- [source/state_machines_macros/src/to_token_stream.rs](source/state_machines_macros/src/to_token_stream.rs)
- [source/state_machines_macros/src/token_transition_checks.rs](source/state_machines_macros/src/token_transition_checks.rs)
- [source/state_machines_macros/src/transitions.rs](source/state_machines_macros/src/transitions.rs)
- [source/state_machines_macros/src/util.rs](source/state_machines_macros/src/util.rs)

</details>



## Purpose and Scope

This page documents the state machine macro system in Verus, which provides procedural macros for defining protocol state machines with formal verification. The system offers two primary macros: `state_machine!` for sequential state machines and `tokenized_state_machine!` for concurrent protocols with token-based reasoning. This page covers the macro processing pipeline, DSL syntax, code generation, and the transformation from user-defined transitions to verified implementations.

For information about using state machines in verification proofs, see the standard library documentation. For details on the underlying verification pipeline (VIR, SST, AIR), see [Verification Pipeline](#2).

Sources: [source/state_machines_macros/src/parse_token_stream.rs:1-120](), [source/state_machines_macros/src/ast.rs:1-100]()

---

## Overview

The state machine macros transform a domain-specific language (DSL) for state machines into Rust code with embedded verification conditions. The system supports:

- **Fields** with various sharding strategies (variable, constant, option, map, multiset, etc.)
- **Transitions** that modify state with preconditions and postconditions
- **Invariants** that hold across all reachable states
- **Tokenized state machines** that generate proof tokens for concurrent reasoning

Sources: [source/state_machines_macros/src/parse_token_stream.rs:1-120](), [source/state_machines_macros/src/ast.rs:1-100]()

---

## Macro Processing Pipeline

```mermaid
graph TB
    UserCode["User Code<br/>state_machine! or<br/>tokenized_state_machine!"]
    ParseTokenStream["parse_token_stream.rs<br/>Parse macro tokens"]
    ParseResult["ParseResult struct<br/>name, fields, items, generics"]
    ParseTransition["parse_transition.rs<br/>Parse transition DSL"]
    TransitionAST["Transition AST<br/>TransitionStmt tree"]
    
    Validation["Validation Phase"]
    CheckTransitions["transitions.rs<br/>check_transitions()"]
    ValidateIdents["ident_visitor.rs<br/>validate_idents_transition()"]
    CheckSafety["inherent_safety_conditions.rs<br/>check_inherent_conditions()"]
    
    Simplification["simplification.rs<br/>simplify_ops()"]
    SimplStmt["SimplStmt tree<br/>Assign, Require, Assert, PostCondition"]
    
    ToRelation["to_relation.rs<br/>to_relation()"]
    RelationExpr["Boolean predicate<br/>pre -> post relation"]
    
    TokenGeneration["concurrency_tokens.rs<br/>output_token_types_and_fns()"]
    InstanceType["Instance struct"]
    TokenTypes["Token types per field"]
    ExchangeMethods["Exchange methods per transition"]
    
    ToTokenStream["to_token_stream.rs<br/>output_token_stream()"]
    GeneratedCode["Generated Rust module<br/>State struct, impl methods"]
    
    UserCode --> ParseTokenStream
    ParseTokenStream --> ParseResult
    ParseResult --> ParseTransition
    ParseTransition --> TransitionAST
    
    TransitionAST --> Validation
    Validation --> CheckTransitions
    Validation --> ValidateIdents
    Validation --> CheckSafety
    
    TransitionAST --> Simplification
    Simplification --> SimplStmt
    
    SimplStmt --> ToRelation
    ToRelation --> RelationExpr
    
    SimplStmt --> TokenGeneration
    TokenGeneration --> InstanceType
    TokenGeneration --> TokenTypes
    TokenGeneration --> ExchangeMethods
    
    RelationExpr --> ToTokenStream
    InstanceType --> ToTokenStream
    TokenTypes --> ToTokenStream
    ExchangeMethods --> ToTokenStream
    ToTokenStream --> GeneratedCode
```

**Figure 1: Macro Processing Pipeline**

Sources: [source/state_machines_macros/src/parse_token_stream.rs:35-120](), [source/state_machines_macros/src/to_token_stream.rs:33-85]()

The pipeline consists of five major phases:

1. **Parsing** - Converts macro tokens into AST structures
2. **Validation** - Checks well-formedness and semantics
3. **Simplification** - Transforms high-level operations into core primitives
4. **Relation Generation** - Creates boolean predicates for transitions
5. **Code Generation** - Outputs Rust code with verification annotations

Sources: [source/state_machines_macros/src/parse_token_stream.rs:35-120](), [source/state_machines_macros/src/to_token_stream.rs:33-85]()

---

## State Machine AST

```mermaid
graph TB
    SM["SM struct<br/>State machine definition"]
    Fields["Vec&lt;Field&gt;<br/>State fields"]
    Transitions["Vec&lt;Transition&gt;<br/>State transitions"]
    
    Field["Field struct"]
    FieldName["name: Ident"]
    ShardableType["stype: ShardableType"]
    
    ShardingStrategies["ShardableType enum"]
    Variable["Variable(Type)"]
    Constant["Constant(Type)"]
    Option["Option(Type)"]
    Map["Map(Type, Type)"]
    Multiset["Multiset(Type)"]
    Storage["StorageOption/StorageMap"]
    Persistent["PersistentOption/PersistentMap/..."]
    
    Transition["Transition struct"]
    TransitionKind["kind: TransitionKind"]
    TransitionParams["params: Vec&lt;TransitionParam&gt;"]
    TransitionBody["body: TransitionStmt"]
    
    Kinds["TransitionKind enum"]
    Init["Init"]
    Trans["Transition"]
    Readonly["ReadonlyTransition"]
    Property["Property"]
    
    TransitionStmt["TransitionStmt enum"]
    Block["Block(Vec&lt;TransitionStmt&gt;)"]
    Split["Split(SplitKind, Vec&lt;...&gt;)"]
    Update["Update(Ident, Expr)"]
    Require["Require(Expr)"]
    Assert["Assert(Expr, AssertProof)"]
    
    SM --> Fields
    SM --> Transitions
    
    Fields --> Field
    Field --> FieldName
    Field --> ShardableType
    
    ShardableType --> ShardingStrategies
    ShardingStrategies --> Variable
    ShardingStrategies --> Constant
    ShardingStrategies --> Option
    ShardingStrategies --> Map
    ShardingStrategies --> Multiset
    ShardingStrategies --> Storage
    ShardingStrategies --> Persistent
    
    Transitions --> Transition
    Transition --> TransitionKind
    Transition --> TransitionParams
    Transition --> TransitionBody
    
    TransitionKind --> Kinds
    Kinds --> Init
    Kinds --> Trans
    Kinds --> Readonly
    Kinds --> Property
    
    TransitionBody --> TransitionStmt
    TransitionStmt --> Block
    TransitionStmt --> Split
    TransitionStmt --> Update
    TransitionStmt --> Require
    TransitionStmt --> Assert
```

**Figure 2: State Machine AST Structure**

Sources: [source/state_machines_macros/src/ast.rs:1-100](), [source/state_machines_macros/src/ast.rs:60-81]()

The core AST consists of:

- **`SM`** - Top-level state machine with fields and transitions
- **`Field`** - State field with sharding strategy
- **`ShardableType`** - Enumeration of field storage strategies
- **`Transition`** - State transition with kind, parameters, and body
- **`TransitionStmt`** - Statement in transition DSL

Sources: [source/state_machines_macros/src/ast.rs:1-100](), [source/state_machines_macros/src/ast.rs:60-81]()

---

## Transition DSL

### DSL Syntax

The transition DSL supports the following statement types:

| Statement | Syntax | Purpose |
|-----------|--------|---------|
| **require** | `require(expr);` | Precondition for transition |
| **assert** | `assert(expr) by { proof };` | Safety condition to verify |
| **update** | `update field = expr;` | Update variable field |
| **init** | `init field = expr;` | Initialize field (init transitions only) |
| **add** | `add field += (expr);` | Add to collection |
| **remove** | `remove field -= (expr);` | Remove from collection |
| **have** | `have field >= (expr);` | Require token ownership |
| **deposit** | `deposit field += (expr);` | Add to storage field |
| **withdraw** | `withdraw field -= (expr);` | Remove from storage field |
| **guard** | `guard field >= (expr);` | Assert on storage field (readonly) |
| **let** | `let x = expr;` | Bind variable |
| **birds_eye** | `birds_eye let x = expr;` | Nondeterministic read |
| **if** | `if cond { ... } else { ... }` | Conditional |
| **match** | `match expr { ... }` | Pattern matching |

Sources: [source/state_machines_macros/src/parse_transition.rs:23-199]()

### Special Operations by Sharding Strategy

```mermaid
graph TB
    subgraph Variable["Variable Strategy"]
        VarUpdate["update field = expr"]
    end
    
    subgraph OptionStrategy["Option Strategy"]
        OptAdd["add field += Some(value)"]
        OptRemove["remove field -= Some(let x)"]
        OptHave["have field >= Some(value)"]
    end
    
    subgraph MapStrategy["Map Strategy"]
        MapAdd["add field += [key => value]"]
        MapRemove["remove field -= [key => let v]"]
        MapHave["have field >= [key => value]"]
    end
    
    subgraph MultisetStrategy["Multiset Strategy"]
        MSetAdd["add field += {value}"]
        MSetRemove["remove field -= {value}"]
    end
    
    subgraph StorageOption["StorageOption Strategy"]
        StorOptDeposit["deposit field += Some(value)"]
        StorOptWithdraw["withdraw field -= Some(let x)"]
        StorOptGuard["guard field >= Some(value)"]
    end
    
    subgraph StorageMap["StorageMap Strategy"]
        StorMapDeposit["deposit field += [key => value]"]
        StorMapWithdraw["withdraw field -= [key => let v]"]
        StorMapGuard["guard field >= [key => value]"]
    end
    
    subgraph PersistentOption["PersistentOption Strategy"]
        PersOptAdd["add field (union)= Some(value)"]
        PersOptHave["have field >= Some(value)"]
    end
```

**Figure 3: Special Operations by Sharding Strategy**

Sources: [source/state_machines_macros/src/transitions.rs:270-379](), [source/state_machines_macros/src/parse_transition.rs:258-357]()

Each sharding strategy supports different operations:

- **Variable**: Simple update
- **Option/Map/Multiset**: Add, remove, have operations
- **StorageOption/StorageMap**: Deposit, withdraw, guard operations for external resources
- **PersistentOption/PersistentMap**: Add (union) and have operations, values only grow

Sources: [source/state_machines_macros/src/transitions.rs:270-379](), [source/state_machines_macros/src/parse_transition.rs:258-357]()

---

## Simplification Phase

```mermaid
graph TB
    TransitionStmt["TransitionStmt<br/>User DSL statements"]
    
    Phase1["Phase 1: simplify_ops_rec()<br/>Translate special ops"]
    
    SpecialOp["SpecialOp handling"]
    AddOp["add -> assert safety + assign"]
    RemoveOp["remove -> require + assign"]
    HaveOp["have -> require"]
    GuardOp["guard -> assert"]
    DepositOp["deposit -> assert safety + assign"]
    WithdrawOp["withdraw -> assert + assign"]
    
    SimplStmtIntermediate["SimplStmt intermediate<br/>Require, Assert, Assign"]
    
    Phase2["Phase 2: add_postconditions()<br/>Add PostCondition statements"]
    
    PostConditions["PostCondition generation"]
    FieldEq["post.field == tmp_update_field"]
    ConditionalPost["PostCondition per branch"]
    
    SimplStmt["Final SimplStmt tree<br/>Ready for relation generation"]
    
    TransitionStmt --> Phase1
    Phase1 --> SpecialOp
    
    SpecialOp --> AddOp
    SpecialOp --> RemoveOp
    SpecialOp --> HaveOp
    SpecialOp --> GuardOp
    SpecialOp --> DepositOp
    SpecialOp --> WithdrawOp
    
    AddOp --> SimplStmtIntermediate
    RemoveOp --> SimplStmtIntermediate
    HaveOp --> SimplStmtIntermediate
    GuardOp --> SimplStmtIntermediate
    DepositOp --> SimplStmtIntermediate
    WithdrawOp --> SimplStmtIntermediate
    
    SimplStmtIntermediate --> Phase2
    
    Phase2 --> PostConditions
    PostConditions --> FieldEq
    PostConditions --> ConditionalPost
    
    PostConditions --> SimplStmt
```

**Figure 4: Simplification Phase**

Sources: [source/state_machines_macros/src/simplification.rs:87-95](), [source/state_machines_macros/src/simplification.rs:398-488]()

The simplification process has two phases:

**Phase 1: Translate Operations** ([source/state_machines_macros/src/simplification.rs:261-396]())
- Translates `update`, `init`, and special ops into core primitives
- Creates temporary variables with prefix `update_tmp_` for each field
- Converts operations:
  - `add` → safety assertion + assignment
  - `remove` → precondition + assignment
  - `have` → precondition only
  - `guard` → assertion only
  - `deposit` → safety assertion + assignment
  - `withdraw` → assertion + assignment

**Phase 2: Add Postconditions** ([source/state_machines_macros/src/simplification.rs:97-223]())
- Inserts `PostCondition` statements relating final values to `post.field`
- Places postconditions after last update to each field
- Handles conditionals by adding postconditions to all branches

Sources: [source/state_machines_macros/src/simplification.rs:87-95](), [source/state_machines_macros/src/simplification.rs:398-488]()

---

## Relation Generation

```mermaid
graph TB
    SimplStmt["SimplStmt tree<br/>From simplification"]
    
    AnnotateExtractions["annotate_extractions()<br/>Mark variables to extract"]
    
    Analysis["Variable usage analysis"]
    GetAllAssigns["get_all_assigns()<br/>Find all assigned variables"]
    AddUsedIds["add_used_ids_from_expr()<br/>Find all used variables"]
    
    AnnotatedTree["Annotated SimplStmt<br/>With extraction info"]
    
    ToRelation["to_relation()<br/>Generate boolean predicate"]
    
    WeakRelation["Weak relation<br/>A && (B ==> C)"]
    StrongRelation["Strong relation<br/>A && B && C"]
    
    SimplifyAsserts["simplify_asserts()<br/>Move asserts to LHS"]
    
    ConjunctVec["simpl_conjunct_vec()<br/>Build conjunctions"]
    
    HandleRequire["Require -> conjunct"]
    HandleAssert["Assert -> conjunct"]
    HandlePostCondition["PostCondition -> conjunct"]
    HandleAssign["Assign -> let binding"]
    HandleSplit["Split -> conditional"]
    
    FinalExpr["Final Expr<br/>Boolean predicate"]
    
    SimplStmt --> AnnotateExtractions
    AnnotateExtractions --> Analysis
    Analysis --> GetAllAssigns
    Analysis --> AddUsedIds
    Analysis --> AnnotatedTree
    
    AnnotatedTree --> ToRelation
    
    ToRelation --> WeakRelation
    ToRelation --> StrongRelation
    
    WeakRelation --> SimplifyAsserts
    StrongRelation --> ConjunctVec
    
    SimplifyAsserts --> ConjunctVec
    
    ConjunctVec --> HandleRequire
    ConjunctVec --> HandleAssert
    ConjunctVec --> HandlePostCondition
    ConjunctVec --> HandleAssign
    ConjunctVec --> HandleSplit
    
    HandleRequire --> FinalExpr
    HandleAssert --> FinalExpr
    HandlePostCondition --> FinalExpr
    HandleAssign --> FinalExpr
    HandleSplit --> FinalExpr
```

**Figure 5: Relation Generation Process**

Sources: [source/state_machines_macros/src/to_relation.rs:44-64](), [source/state_machines_macros/src/to_relation.rs:237-370]()

The relation generation converts `SimplStmt` trees into boolean predicates:

**Weak vs Strong Relations** ([source/state_machines_macros/src/to_relation.rs:9-43]())
- **Weak**: Puts assertions on left side of implication `A && (B ==> C)`
- **Strong**: Treats assertions like preconditions `A && B && C`
- Both are equivalent subject to invariants

**Conversion Rules**:
- `Require(e)` → conjunct `e`
- `Assert(e)` → conjunct `e` (strong) or implication (weak)
- `PostCondition(e)` → conjunct `e`
- `Assign(x, e)` → let binding `let x = e in ...`
- `Split(If, ...)` → `if cond { ... } else { ... }`
- `Split(Match, ...)` → `match expr { ... }`

Sources: [source/state_machines_macros/src/to_relation.rs:44-64](), [source/state_machines_macros/src/to_relation.rs:237-370]()

---

## Token Generation for Concurrent State Machines

```mermaid
graph TB
    SMBundle["SMBundle<br/>Parsed state machine"]
    
    OutputTypes["output_token_types_and_fns()<br/>Generate token types and methods"]
    
    InstanceStruct["Instance struct<br/>Opaque protocol identifier"]
    InstanceFields["Fields:<br/>send_sync: SyncSendIfSyncSend<br/>state: Option<Ghost<State>><br/>location: int"]
    
    TokenStructs["Token structs per field"]
    OptionToken["Field token (Option)<br/>dummy_instance: Instance"]
    MapToken["Field token (Map)<br/>dummy_instance: Instance"]
    VariableToken["Field token (Variable)<br/>dummy_instance: Instance"]
    
    ExchangeMethods["Exchange methods per transition"]
    
    MethodGeneration["exchange_stream()<br/>Generate exchange method"]
    
    DetermineIO["Determine input/output tokens"]
    FieldsRead["fields_read: pre.field accesses"]
    FieldsWritten["fields_written: update statements"]
    SpecialOps["params: from remove/have/add ops"]
    
    Parameters["Method parameters"]
    InstanceParam["&self (or out Instance for init)"]
    TransitionParams["Transition parameters (spec)"]
    TokenParamsIn["Input tokens (tracked)"]
    TokenParamsOut["Output tokens (tracked)"]
    
    Conditions["Preconditions and postconditions"]
    InstanceEq["Token instance IDs match"]
    TransitionReqs["From requires and special ops"]
    TransitionEnss["From updates and postconditions"]
    
    GeneratedMethod["Generated proof function<br/>with requires/ensures"]
    
    SMBundle --> OutputTypes
    
    OutputTypes --> InstanceStruct
    InstanceStruct --> InstanceFields
    
    OutputTypes --> TokenStructs
    TokenStructs --> OptionToken
    TokenStructs --> MapToken
    TokenStructs --> VariableToken
    
    OutputTypes --> ExchangeMethods
    
    ExchangeMethods --> MethodGeneration
    
    MethodGeneration --> DetermineIO
    DetermineIO --> FieldsRead
    DetermineIO --> FieldsWritten
    DetermineIO --> SpecialOps
    
    MethodGeneration --> Parameters
    Parameters --> InstanceParam
    Parameters --> TransitionParams
    Parameters --> TokenParamsIn
    Parameters --> TokenParamsOut
    
    MethodGeneration --> Conditions
    Conditions --> InstanceEq
    Conditions --> TransitionReqs
    Conditions --> TransitionEnss
    
    MethodGeneration --> GeneratedMethod
```

**Figure 6: Token Generation for Concurrent State Machines**

Sources: [source/state_machines_macros/src/concurrency_tokens.rs:325-399](), [source/state_machines_macros/src/concurrency_tokens.rs:420-474]()

For `tokenized_state_machine!`, the system generates:

**Instance Type** ([source/state_machines_macros/src/concurrency_tokens.rs:89-140]())
- Opaque struct identifying a protocol instance
- Contains constants for the instance
- Has `clone()` and `Copy` implementations
- Send/Sync traits depend on storage types

**Token Types** ([source/state_machines_macros/src/concurrency_tokens.rs:200-299]())
- One struct per field (except `NotTokenized` and `Constant`)
- Contains `dummy_instance: Instance` field
- Persistent tokens implement `Copy`
- Helper type aliases for collections (e.g., `field_map`, `field_set`)

**Exchange Methods** ([source/state_machines_macros/src/concurrency_tokens.rs:481-897]())
- One proof function per transition
- Input: `&self` (Instance), transition parameters, input tokens
- Output: modified tokens
- Preconditions: token instance IDs match, enabling conditions
- Postconditions: output tokens have correct values and instance IDs

Sources: [source/state_machines_macros/src/concurrency_tokens.rs:325-399](), [source/state_machines_macros/src/concurrency_tokens.rs:420-474]()

---

## Field Access Analysis

```mermaid
graph TB
    TransitionBody["Transition body<br/>Contains expressions"]
    
    FindAllAccesses["find_all_accesses()<br/>Analyze field accesses"]
    
    FieldAccessVisitor["FieldAccessVisitor<br/>Walks expression tree"]
    
    PreFieldAccess["Detect pre.field patterns"]
    BirdsEyeContext["Track birds_eye let context"]
    
    Results["Analysis results"]
    FieldsRead["fields_read: HashSet<String><br/>Normal reads"]
    FieldsReadBirdsEye["fields_read_birds_eye: HashSet<String><br/>Nondeterministic reads"]
    
    Substitution["visit_field_accesses()<br/>Substitute expressions"]
    
    SubstituteToken["Replace pre.field with token access"]
    SubstituteValue["For Variable: param_token_field.value()"]
    SubstituteCollection["For collections: use token parameter"]
    
    TransformedExpr["Transformed expressions<br/>Ready for code generation"]
    
    TransitionBody --> FindAllAccesses
    FindAllAccesses --> FieldAccessVisitor
    
    FieldAccessVisitor --> PreFieldAccess
    FieldAccessVisitor --> BirdsEyeContext
    
    PreFieldAccess --> Results
    BirdsEyeContext --> Results
    
    Results --> FieldsRead
    Results --> FieldsReadBirdsEye
    
    Results --> Substitution
    Substitution --> SubstituteToken
    
    SubstituteToken --> SubstituteValue
    SubstituteToken --> SubstituteCollection
    
    SubstituteValue --> TransformedExpr
    SubstituteCollection --> TransformedExpr
```

**Figure 7: Field Access Analysis and Transformation**

Sources: [source/state_machines_macros/src/field_access_visitor.rs:1-43](), [source/state_machines_macros/src/field_access_visitor.rs:56-113]()

The field access analysis determines which fields are read and performs substitutions:

**Analysis Phase** ([source/state_machines_macros/src/field_access_visitor.rs:129-247]())
- `find_all_accesses()` walks the transition body
- Identifies `pre.field` expressions
- Tracks context (normal vs `birds_eye` let)
- Returns two sets: `fields_read` and `fields_read_birds_eye`

**Substitution Phase** ([source/state_machines_macros/src/concurrency_tokens.rs:574-581]())
- `visit_field_accesses()` transforms expressions
- Replaces `pre.field` with appropriate token access
- For `Variable` fields: `param_token_field.value()`
- For collections: uses token parameter directly
- For `birds_eye` reads: generates nondeterministic output

**Error Detection**:
- Disallows opaque use of `pre` ([source/state_machines_macros/src/field_access_visitor.rs:88-91]())
- Ensures field names are valid ([source/state_machines_macros/src/field_access_visitor.rs:122-127]())
- Forbids macros in expressions ([source/state_machines_macros/src/ident_visitor.rs:235-237]())

Sources: [source/state_machines_macros/src/field_access_visitor.rs:1-43](), [source/state_machines_macros/src/field_access_visitor.rs:56-113]()

---

## Validation and Well-Formedness

### Transition Validation

The system performs extensive validation on transitions:

| Check | Function | Purpose |
|-------|----------|---------|
| **Field validity** | `check_updates_refer_to_valid_fields()` | Ensure field names exist |
| **Init completeness** | `check_exactly_one_init()` | All fields initialized exactly once |
| **Update uniqueness** | `check_at_most_one_update()` | Variable fields updated at most once |
| **Operation validity** | `check_valid_ops()` | Operations match sharding strategies |
| **Identifier safety** | `validate_idents_transition()` | No reserved identifiers used |
| **Birds-eye scope** | `check_birds_eye()` | Nondeterministic reads properly scoped |
| **Inherent safety** | `check_inherent_conditions()` | Safety conditions for special ops |
| **Token ordering** | `check_ordering_remove_have_add()` | Correct order for token operations |

Sources: [source/state_machines_macros/src/transitions.rs:26-63](), [source/state_machines_macros/src/transitions.rs:65-182](), [source/state_machines_macros/src/token_transition_checks.rs:1-183]()

### Sharding Strategy Constraints

Each sharding strategy has specific constraints on allowed operations:

**Variable/NotTokenized** ([source/state_machines_macros/src/transitions.rs:249-268]())
- Only `update` statements allowed
- Cannot use special ops

**Option/Map/Multiset** ([source/state_machines_macros/src/transitions.rs:290-378]())
- Must use `add`, `remove`, `have` operations
- Element syntax must match type (e.g., `Some(...)` for Option)
- Cannot use `update` directly

**StorageOption/StorageMap** ([source/state_machines_macros/src/transitions.rs:290-378]())
- Must use `deposit`, `withdraw`, `guard` operations
- Represents external resources

**PersistentOption/PersistentMap** ([source/state_machines_macros/src/transitions.rs:319-343]())
- Use `add` with `(union)=` syntax
- Cannot remove elements (monotonic)

**Constant** ([source/state_machines_macros/src/transitions.rs:277-288]())
- Cannot be updated after initialization
- Can only be initialized in `init!` transitions

Sources: [source/state_machines_macros/src/transitions.rs:431-458]()

---

## Code Generation Output

### Generated Module Structure

For a state machine named `Example`, the macro generates:

```
mod Example {
    // Core state struct
    struct State { /* fields */ }
    
    // Transition relations (for state_machine!)
    impl State {
        fn transition_name(pre: Self, post: Self, params...) -> bool { /* relation */ }
        fn transition_name_strong(pre: Self, post: Self, params...) -> bool { /* strong relation */ }
        fn transition_name_enabled(pre: Self, params...) -> bool { /* enabling condition */ }
        
        fn init_name(post: Self, params...) -> bool { /* init relation */ }
        
        fn init_by(post: Self, label, step: Config) -> bool { /* witness */ }
        fn init(post: Self, label) -> bool { /* existential */ }
        fn next_by(pre: Self, post: Self, label, step: Step) -> bool { /* witness */ }
        fn next(pre: Self, post: Self, label) -> bool { /* existential */ }
        fn next_strong(pre: Self, post: Self, label) -> bool { /* strong version */ }
        
        fn invariant(&self) -> bool { /* user-defined invariant */ }
    }
    
    // For tokenized_state_machine! only:
    struct Instance { /* opaque protocol ID */ }
    
    struct field_name { /* token type */ }
    
    impl Instance {
        fn transition_name(&self, params, tokens...) -> (outputs...) { /* exchange method */ }
        fn field_name(&self) -> Type { /* constant accessor */ }
    }
}
```

Sources: [source/state_machines_macros/src/to_token_stream.rs:279-484]()

### Transition Relation Example

For a transition:
```rust
transition!{
    add_one(x: int) {
        require(x >= 0);
        update counter = pre.counter + x;
    }
}
```

Generated relation (simplified):
```rust
fn add_one(pre: Self, post: Self, x: int) -> bool {
    x >= 0 && post.counter == pre.counter + x
}
```

Sources: [source/state_machines_macros/src/to_token_stream.rs:318-356]()

### Exchange Method Example

For a tokenized transition:
```rust
transition!{
    add_one(x: int) {
        require(x >= 0);
        update counter = pre.counter + x;
    }
}
```

Generated exchange method (simplified):
```rust
fn add_one(
    tracked &self,
    x: int,
    tracked counter_token: &mut counter
) {
    requires([
        counter_token.instance_id() == self.id(),
        x >= 0,
    ]);
    ensures([
        counter_token.instance_id() == self.id(),
        counter_token.value() == old(counter_token).value() + x,
    ]);
}
```

Sources: [source/state_machines_macros/src/concurrency_tokens.rs:481-897]()

---

## Key Transformations

### Update Statement Expansion

An `update` statement expands to:

1. **Prologue** (for non-init transitions): `assign tmp_update_field = pre.field`
2. **Update**: `assign tmp_update_field = value`
3. **Postcondition**: `postcondition post.field == tmp_update_field`

Sources: [source/state_machines_macros/src/simplification.rs:36-49](), [source/state_machines_macros/src/simplification.rs:375-384]()

### Add Operation Expansion

An `add field += (value)` expands to:

1. **Safety check** (if applicable): `assert(can_add_condition)`
2. **Assignment**: `assign tmp_update_field = tmp_update_field.compose(value)`
3. **Postcondition**: `postcondition post.field == tmp_update_field`

Sources: [source/state_machines_macros/src/simplification.rs:412-429](), [source/state_machines_macros/src/simplification.rs:535-610]()

### Remove Operation Expansion

A `remove field -= (value)` expands to:

1. **Precondition**: `require(tmp_update_field >= value)`
2. **Assignment**: `assign tmp_update_field = tmp_update_field.remove(value)`
3. **Postcondition**: `postcondition post.field == tmp_update_field`

Sources: [source/state_machines_macros/src/simplification.rs:431-445]()

### Have Operation Expansion

A `have field >= (value)` expands to:

1. **Precondition**: `require(tmp_update_field >= value)`
2. (No assignment or postcondition - field unchanged)

Sources: [source/state_machines_macros/src/simplification.rs:406-410]()

---

## Implementation Details

### Reserved Identifiers

The macro uses several identifier prefixes that are reserved:

- `update_tmp_*` - Temporary variables for field updates
- `param_token_*` - Token parameters in exchange methods
- `instance` - Protocol instance
- `pre` - Previous state (user-visible)
- `post` - Next state (internal use)

Sources: [source/state_machines_macros/src/simplification.rs:245](), [source/state_machines_macros/src/concurrency_tokens.rs:84-87]()

### Conditional Handling

Conditionals require special handling to ensure all branches have consistent postconditions:

1. Each field must be updated in all branches or no branches
2. Postconditions are added to each branch where a field is updated
3. If a field is not updated in a branch, an explicit postcondition `post.field == pre.field` may be added

Sources: [source/state_machines_macros/src/simplification.rs:159-213]()

### Birds-Eye Let Statements

Birds-eye let statements introduce nondeterministic values:

- Used for `NotTokenized` fields and fields without explicit token operations
- Cannot be used in `require`, `remove`, or `guard` statements (would introduce nondeterminism in preconditions)
- Can be used in `assert` statements and for computing outputs

Sources: [source/state_machines_macros/src/check_birds_eye.rs:1-231]()

### Safety Condition Lemmas

For transitions with `assert` statements, the macro generates a lemma to prove safety conditions:

```rust
fn transition_name_asserts(pre: Self, params...) {
    assume_(pre.invariant());
    // Proof obligations for each assert
    assert(condition_1);
    assert(condition_2);
    // ...
}
```

Sources: [source/state_machines_macros/src/to_token_stream.rs:416-444](), [source/state_machines_macros/src/safety_conditions.rs:1-169]()

---

## Error Handling

The macro system provides detailed error messages for common mistakes:

| Error | Cause | Example |
|-------|-------|---------|
| Field not found | Reference to non-existent field | `update foo = 5;` when `foo` doesn't exist |
| Invalid operation | Wrong operation for sharding strategy | `update` on an `option` field |
| Multiple updates | Field updated more than once | Two `update` statements for same field |
| Missing initialization | Field not initialized in `init!` | Forgetting to `init` a field |
| Reserved identifier | Using reserved name | `let instance = 5;` |
| Opaque pre use | Using `pre` without field access | `let x = pre;` |
| Macro in transition | Macro call in transition body | `update x = some_macro!();` |
| Conditional special op | Special op inside if statement | `if cond { add x += (5); }` (not supported) |

Sources: [source/state_machines_macros/src/transitions.rs:27-63](), [source/state_machines_macros/src/ident_visitor.rs:212-232](), [source/state_machines_macros/src/token_transition_checks.rs:8-85]()

---

# Page: verus_syn and prettyplease Forks

# verus_syn and prettyplease Forks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dependencies/prettyplease/src/expr.rs](dependencies/prettyplease/src/expr.rs)
- [dependencies/prettyplease/src/lib.rs](dependencies/prettyplease/src/lib.rs)
- [dependencies/prettyplease/src/stmt.rs](dependencies/prettyplease/src/stmt.rs)
- [dependencies/syn/dev/Cargo.toml](dependencies/syn/dev/Cargo.toml)
- [dependencies/syn/dev/main.rs](dependencies/syn/dev/main.rs)
- [dependencies/syn/dev/parse.rs](dependencies/syn/dev/parse.rs)
- [dependencies/syn/src/gen/clone.rs](dependencies/syn/src/gen/clone.rs)
- [dependencies/syn/src/gen/debug.rs](dependencies/syn/src/gen/debug.rs)
- [dependencies/syn/src/gen/eq.rs](dependencies/syn/src/gen/eq.rs)
- [dependencies/syn/src/gen/fold.rs](dependencies/syn/src/gen/fold.rs)
- [dependencies/syn/src/gen/hash.rs](dependencies/syn/src/gen/hash.rs)
- [dependencies/syn/src/gen/visit.rs](dependencies/syn/src/gen/visit.rs)
- [dependencies/syn/src/gen/visit_mut.rs](dependencies/syn/src/gen/visit_mut.rs)
- [dependencies/syn/src/lib.rs](dependencies/syn/src/lib.rs)
- [dependencies/syn/src/ty.rs](dependencies/syn/src/ty.rs)
- [dependencies/syn/src/verus.rs](dependencies/syn/src/verus.rs)
- [dependencies/syn/syn.json](dependencies/syn/syn.json)
- [dependencies/syn/tests/debug/gen.rs](dependencies/syn/tests/debug/gen.rs)
- [source/builtin_macros/src/rustdoc.rs](source/builtin_macros/src/rustdoc.rs)
- [source/tools/docs.sh](source/tools/docs.sh)
- [source/verusdoc/src/main.rs](source/verusdoc/src/main.rs)

</details>



## Purpose and Scope

Verus extends the Rust programming language with formal verification features such as specification blocks, proof/exec/spec modes, loop invariants, decreases clauses, and resource management annotations. Standard parsers and pretty-printers like `syn` and `prettyplease` do not recognize these custom syntactic forms. To bridge this gap, Verus maintains customized forks of `syn` (referred to as `verus_syn`) and `prettyplease`. 

This page documents the internal architecture of `verus_syn`, its context-sensitive parsing mechanisms, its representation of Verus-specific abstract syntax tree (AST) nodes (such as modes, contracts, and invariants), its AST traversal traits (`Fold`, `Visit`, `VisitMut`), and the `prettyplease` fork utilized for code generation and formatting.

Sources:
- `dependencies/syn/src/verus.rs:8-19`
- `dependencies/syn/src/lib.rs`

---

## verus_syn Architecture and Context-Sensitive Parsing

Standard Rust syntax is context-free enough to be parsed by `syn`, but Verus introduces grammar extensions whose interpretation depends on whether the parser is operating within an expression context (e.g., inside a closure) or an item context (e.g., a function definition). 

To resolve this ambiguity, `verus_syn` introduces a parsing context abstraction (`Context`) defined in `dependencies/syn/src/verus.rs` [dependencies/syn/src/verus.rs:8-19]():

```rust
pub enum Context {
    Expr,
    Item,
}
```

- **`Context::Expr`**: Used inside expressions (such as closures or specification blocks), where conditions enclosed in braces must be explicitly parenthesized (e.g., `({ ... })`) [dependencies/syn/src/verus.rs:10-16]().
- **`Context::Item`**: Used at the item level (such as function definitions or trait headers), where specification clauses in braces appear unparenthesized (e.g., `{ ... }`) [dependencies/syn/src/verus.rs:10-18]().

Title: "Context-Sensitive Parsing Pipeline in verus_syn"
```mermaid
graph TD
    TokenStream["TokenStream"] --> ParseStream["ParseStream"]
    ParseStream --> VerusParser["verus_syn Parser"]
    VerusParser --> CheckContext{"Context Selection"}
    CheckContext -->|Context::Expr| ExprRule["Parse Parenthesized Braces ({ ... })"]
    CheckContext -->|Context::Item| ItemRule["Parse Unparenthesized Braces {...}"]
    ExprRule --> VerusAST["Verus AST Nodes"]
    ItemRule --> VerusAST
```

Sources:
- `dependencies/syn/src/verus.rs:8-19`

---

## Verus AST Node Definitions: Modes and Specification Clauses

`verus_syn` expands the standard Rust AST with dedicated structures representing Verus syntax elements. These include publish levels, execution modes, and contract clauses.

### Publish Levels and Modes

Verus categorizes items and data by visibility/publish levels (`Publish`) and execution modes (`Mode`, `FnMode`, `DataMode`) [dependencies/syn/src/verus.rs:21-85]().

- **`Publish`**: Encapsulates `Closed`, `Open`, `OpenRestricted`, `Uninterp`, and `Default` visibility attributes [dependencies/syn/src/verus.rs:21-29]().
- **`Mode` / `FnMode` / `DataMode`**: Differentiates between `Spec`, `Proof`, `Exec`, `Ghost`, `Tracked`, and `Axiom` semantics [dependencies/syn/src/verus.rs:58-85]().

### Specification and Contract Clauses

Contract annotations like pre-conditions, post-conditions, and termination metrics are modeled as structured AST nodes rather than raw attribute macros:

- `Requires`: Represents function pre-conditions introduced by `requires` [dependencies/syn/src/verus.rs:146-150]().
- `Recommends`: Represents conditions checked statically via recommends verification [dependencies/syn/src/verus.rs:153-158]().
- `Ensures`: Represents function post-conditions introduced by `ensures` [dependencies/syn/src/verus.rs:161-166]().
- `Decreases`: Represents termination metrics introduced by `decreases` [dependencies/syn/src/verus.rs:204-208]().
- `Invariant`: Represents loop or state machine invariants [dependencies/syn/src/verus.rs:190-194]().

Title: "AST Node Mapping for Verus Specifications"
```mermaid
graph LR
    VerusSyntax["Verus Source Code"] --> SynParser["verus_syn::parse"]
    SynParser --> RequiresNode["Requires struct"]
    SynParser --> EnsuresNode["Ensures struct"]
    SynParser --> DecreasesNode["Decreases struct"]
    SynParser --> InvariantNode["Invariant struct"]
    
    RequiresNode --> SpecificationField["Specification (Punctuated<Expr, Token![,]>)"]
    EnsuresNode --> SpecificationField
    DecreasesNode --> SpecificationField
    InvariantNode --> SpecificationField
```

Sources:
- `dependencies/syn/src/verus.rs:21-129`
- `dependencies/syn/src/verus.rs:132-208`
- `dependencies/syn/syn.json:3-22`

---

## Trait Derivations and AST Traversals (`Fold`, `Visit`, `VisitMut`)

Like standard `syn`, `verus_syn` utilizes internal code generation (`syn-internal-codegen`) to generate implementations of core AST traits across all custom syntax nodes, including `Clone`, `Debug`, `Eq`, `Hash`, `Fold`, `Visit`, and `VisitMut`.

- **`Fold`**: Defines syntax tree traversal to transform owned nodes (`dependencies/syn/src/gen/fold.rs`) [dependencies/syn/src/gen/fold.rs:26-36]().
- **`Visit`**: Defines read-only traversal to walk shared borrows of the AST (`dependencies/syn/src/gen/visit.rs`) [dependencies/syn/src/gen/visit.rs:23-33]().
- **`VisitMut`**: Defines mutable traversal to modify exclusive borrows of the AST in place (`dependencies/syn/src/gen/visit_mut.rs`) [dependencies/syn/src/gen/visit_mut.rs:25-36]().

Title: "AST Traversal Framework in verus_syn"
```mermaid
graph TD
    AST["Verus AST (e.g., Assert, AssumeSpecification)"] --> TraitDispatch{Traversal Trait}
    TraitDispatch -->|Fold::fold_assert| FoldImpl["transform owned nodes"]
    TraitDispatch -->|Visit::visit_assert| VisitImpl["read-only shared borrow walk"]
    TraitDispatch -->|VisitMut::visit_assert_mut| VisitMutImpl["in-place exclusive mutation"]
```

Sources:
- `dependencies/syn/src/gen/clone.rs:7-14`
- `dependencies/syn/src/gen/debug.rs:8-15`
- `dependencies/syn/src/gen/eq.rs:10-17`
- `dependencies/syn/src/gen/fold.rs:26-36`
- `dependencies/syn/src/gen/hash.rs:11-18`
- `dependencies/syn/src/gen/visit.rs:23-33`
- `dependencies/syn/src/gen/visit_mut.rs:25-36`

---

## prettyplease Fork and Code Generation Support

The `prettyplease` fork in `dependencies/prettyplease` provides custom formatting rules for the extended Verus AST nodes defined in `verus_syn`. 

When macro expansions or compiler plugins rewrite or inspect Verus code, `prettyplease` formats expressions (`dependencies/prettyplease/src/expr.rs`) and statements (`dependencies/prettyplease/src/stmt.rs`) containing Verus keywords (`requires`, `ensures`, `decreases`, `invariant`) back into clean, readable Rust syntax without stripping verification metadata.

Sources:
- `dependencies/prettyplease/src/lib.rs`
- `dependencies/prettyplease/src/expr.rs`
- `dependencies/prettyplease/src/stmt.rs`

---

# Page: Core Verification Systems

# Core Verification Systems

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [source/rust_verify/src/config.rs](source/rust_verify/src/config.rs)
- [source/rust_verify/src/driver.rs](source/rust_verify/src/driver.rs)
- [source/rust_verify/src/main.rs](source/rust_verify/src/main.rs)
- [source/rust_verify/src/util.rs](source/rust_verify/src/util.rs)
- [source/rust_verify/src/verifier.rs](source/rust_verify/src/verifier.rs)
- [source/rust_verify_test/Cargo.toml](source/rust_verify_test/Cargo.toml)
- [source/vstd_build/Cargo.toml](source/vstd_build/Cargo.toml)
- [source/vstd_build/src/main.rs](source/vstd_build/src/main.rs)
- [tools/vargo/src/main.rs](tools/vargo/src/main.rs)

</details>



## Purpose and Scope

This document provides a high-level overview of the core verification systems that enable Verus to formally verify Rust code [source/rust_verify/src/verifier.rs:1-1400](). These systems operate on the Verus Intermediate Representation (VIR) and manage tasks such as parallel bucket execution, lifetime analysis, trigger inference, termination checking, trait resolution, and symbolic computation.

As a parent page, this section introduces each key verification subsystem briefly and links to detailed child pages for deeper technical documentation.

---

## Architecture Overview

The verification orchestration ties together multiple analysis and translation passes before dispatching verification queries to SMT solvers.

```mermaid
graph TB
    subgraph "Orchestration Layer"
        Verifier["Verifier<br/>source/rust_verify/src/verifier.rs"]
        Reporter["Reporter<br/>source/rust_verify/src/verifier.rs"]
        BucketGen["Bucket Generation<br/>source/rust_verify/src/buckets.rs"]
    end
    
    subgraph "Core Verification Systems"
        LifetimeAna["Lifetime & Borrow Analysis<br/>source/rust_verify/src/lifetime.rs"]
        TriggerInf["Trigger Inference<br/>source/vir/src/triggers_auto.rs"]
        TermCheck["Termination Checking<br/>source/vir/src/recursion.rs"]
        TraitSys["Trait System & Resolution<br/>source/rust_verify/src/rust_to_vir_base.rs"]
    end
    
    Verifier --> BucketGen
    BucketGen --> Verifier
    Verifier --> LifetimeAna
    Verifier --> TriggerInf
    Verifier --> TermCheck
    Verifier --> TraitSys
    Verifier --> Reporter
```

**Verification Architecture**: The `Verifier` coordinates execution across buckets, invoking specific analyses like lifetime checking, trigger selection, termination analysis, and trait resolution.

Sources: [source/rust_verify/src/verifier.rs:277-339](), [source/rust_verify/src/driver.rs:41-116]()

---

## 4.1 Verifier Orchestration and Execution

The main verifier loop coordinates crate-level verification, splitting work into isolated verification units called buckets, executing them in parallel across multiple worker threads, and reporting diagnostics through a synchronized reporter [source/rust_verify/src/verifier.rs:1-184](). It manages resource limits (rlimits) per query and handles configuration settings defined in CLI arguments [source/rust_verify/src/config.rs:44-123]().

For details, see [Verifier Orchestration and Execution](#4.1).

Sources: [source/rust_verify/src/verifier.rs:1-184](), [source/rust_verify/src/config.rs:44-123]()

---

## 4.2 Lifetime and Mutable Reference Analysis

Verus implements specialized lifetime and mutable reference tracking to verify safety properties across spec, proof, and execution modes [source/rust_verify/src/driver.rs:41-116](). By interacting with a forked `rustc_mir_build` and tracking places through prophetic reasoning, Verus ensures that ghost variables and tracked resources adhere to Rust's ownership model without unsound aliasing.

For details, see [Lifetime and Mutable Reference Analysis](#4.2).

Sources: [source/rust_verify/src/driver.rs:41-116]()

---

## 4.3 Trigger Inference and Quantifier Handling

Quantifiers used in specifications require instantiation triggers to guide SMT solvers like Z3 and CVC5 efficiently. Verus includes an automated trigger inference system that selects candidate expressions, evaluates their validity based on bound variables, and handles complex theories such as nonlinear arithmetic and bitvectors.

For details, see [Trigger Inference and Quantifier Handling](#4.3).

Sources: [source/rust_verify/src/verifier.rs:363-381]()

---

## 4.4 Recursion and Termination Checking

To ensure soundness in logic, recursive functions and mutually recursive strongly connected components (SCCs) must be proved terminating via `decreases` clauses [source/vir/src/recursion.rs:1-100](). The termination system analyzes call graphs, validates compatibility of decreases expressions across recursive calls, and generates proof obligations ensuring strict descent.

For details, see [Recursion and Termination Checking](#4.4).

Sources: [source/vir/src/recursion.rs:1-100]()

---

## 4.5 Trait System and Associated Types

Verus supports trait bounds, associated types, dynamic traits, and external trait specifications [source/rust_verify/src/rust_to_vir_base.rs:443-631](). The trait resolution system maps trait requirements to concrete implementations (`ImplPath`), manages trait conflict detection, and handles polymorphic instantiations during translation.

For details, see [Trait System and Associated Types](#4.5).

Sources: [source/rust_verify/src/rust_to_vir_base.rs:443-631]()

---

## 4.6 Proof by Computation and Error Expansion

For complex arithmetic or functional properties, Verus provides `assert_by_compute`, a symbolic interpreter that evaluates expressions directly within the verifier. When verification fails, the error expansion diagnostics engine expands counterexamples and highlights specific failing assertions to assist debugging.

For details, see [Proof by Computation and Error Expansion](#4.6).

Sources: [source/rust_verify/src/verifier.rs:1-100]()

---

# Page: Verifier Orchestration and Execution

# Verifier Orchestration and Execution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [.vscode/settings.json.template](.vscode/settings.json.template)
- [source/air/src/messages.rs](source/air/src/messages.rs)
- [source/docs/internal/record-history.md](source/docs/internal/record-history.md)
- [source/rust_verify/src/config.rs](source/rust_verify/src/config.rs)
- [source/rust_verify/src/driver.rs](source/rust_verify/src/driver.rs)
- [source/rust_verify/src/main.rs](source/rust_verify/src/main.rs)
- [source/rust_verify/src/spans.rs](source/rust_verify/src/spans.rs)
- [source/rust_verify/src/util.rs](source/rust_verify/src/util.rs)
- [source/rust_verify/src/verifier.rs](source/rust_verify/src/verifier.rs)
- [source/rust_verify_test/Cargo.toml](source/rust_verify_test/Cargo.toml)
- [source/rust_verify_test/tests/basic.rs](source/rust_verify_test/tests/basic.rs)
- [source/rust_verify_test/tests/output_json.rs](source/rust_verify_test/tests/output_json.rs)
- [source/verus/src/record_history.rs](source/verus/src/record_history.rs)
- [source/vir/src/messages.rs](source/vir/src/messages.rs)
- [source/vstd_build/Cargo.toml](source/vstd_build/Cargo.toml)
- [source/vstd_build/src/main.rs](source/vstd_build/src/main.rs)
- [tools/vargo/src/main.rs](tools/vargo/src/main.rs)

</details>



The verifier orchestrates the entire verification process through a bucket-based parallel execution model. The `Verifier` struct in [source/rust_verify/src/verifier.rs:277-336]() serves as the central coordinator, receiving AIR commands from the VIR-to-AIR pipeline, organizing them into verification buckets, spawning worker threads with isolated SMT solver instances, collecting results through message passing, and emitting diagnostics via rustc's error system. The orchestrator implements a producer-consumer pattern where the main thread distributes buckets to workers, each worker verifies its assigned buckets independently with its own `air::Context` and SMT solver process, and results flow back through an `mpsc::channel` for aggregation.

Sources: [source/rust_verify/src/verifier.rs:277-336]()

## Verification Orchestration Overview

The `Verifier` struct serves as the central coordinator for all verification activities. It manages the complete verification lifecycle from initialization through parallel bucket execution to final result aggregation. The orchestration process involves:

1. **Initialization**: Creating the `Verifier` instance with configuration from command-line arguments in [source/rust_verify/src/config.rs:78-123]()
2. **Bucket Management**: Organizing AIR commands into verification units (buckets) for parallel execution
3. **Worker Coordination**: Distributing buckets to worker threads with isolated SMT solver instances
4. **Diagnostics Handling**: Collecting and routing error messages from workers to rustc's diagnostic system
5. **Result Aggregation**: Merging statistics and results from all workers into final verification output

**Verification Orchestration Architecture**

```mermaid
graph TB
    Verifier["Verifier"]
    
    subgraph Initialization
        Args["Args"]
        BucketsCreate["Create Buckets from AIR Commands"]
        BucketMap["buckets: HashMap<BucketId, Bucket>"]
    end
    
    subgraph WorkerCoordination
        ThreadPool["Thread Pool (num_threads)"]
        Worker1["Worker 1: Verifier::from_self()"]
        Worker2["Worker 2: Verifier::from_self()"]
        WorkerN["Worker N: Verifier::from_self()"]
    end
    
    subgraph Execution
        Verify1["verify_bucket() + air::Context"]
        Verify2["verify_bucket() + air::Context"]
        VerifyN["verify_bucket() + air::Context"]
        
        SMT1["SMT Solver Process"]
        SMT2["SMT Solver Process"]
        SMTN["SMT Solver Process"]
    end
    
    subgraph ResultCollection
        ReporterQueue["mpsc::channel<ReporterMessage>"]
        ResultMerge["Verifier::merge()"]
        FinalStats["Final Statistics & Exit Status"]
    end
    
    Verifier --> Args
    Args --> BucketsCreate
    BucketsCreate --> BucketMap
    
    Verifier --> ThreadPool
    ThreadPool --> Worker1
    ThreadPool --> Worker2
    ThreadPool --> WorkerN
    
    Worker1 --> Verify1
    Worker2 --> Verify2
    WorkerN --> VerifyN
    
    Verify1 --> SMT1
    Verify2 --> SMT2
    VerifyN --> SMTN
    
    Verify1 --> ReporterQueue
    Verify2 --> ReporterQueue
    VerifyN --> ReporterQueue
    
    ReporterQueue --> ResultMerge
    ResultMerge --> Verifier
    Verifier --> FinalStats
```

The orchestrator ensures isolated execution contexts for each worker while maintaining coordinated reporting through a message-passing channel. Each worker operates independently with its own `air::Context` and SMT solver process, preventing interference between parallel verification tasks.

Sources: [source/rust_verify/src/verifier.rs:277-336](), [source/rust_verify/src/verifier.rs:461-511](), [source/rust_verify/src/verifier.rs:513-559]()

## Verifier Lifecycle and Entry Points

The verifier lifecycle progresses through initialization, rustc integration, verification execution, and result reporting. The `Verifier::new()` constructor in [source/rust_verify/src/verifier.rs:461-511]() creates the initial verifier instance with configuration from command-line arguments.

**Verifier Initialization and Rustc Integration**

```mermaid
graph TB
    Main["main()"]
    ParseArgs["config::parse_args_with_imports()"]
    VerifierNew["Verifier::new()"]
    
    Verifier["Verifier"]
    
    DriverRun["driver::run()"]
    Callbacks["VerifierCallbacksEraseMacro"]
    Rustc["rustc_driver::run_compiler()"]
    
    AfterExp["after_expansion()"]
    VirTranslate["crate_to_vir()"]
    VerifyCrate["verify_crate()"]
    
    BucketCreation["Populate verifier.buckets"]
    ParallelExec["execute_buckets_parallel()"]
    MergeResults["Verifier::merge()"]
    FinalStats["Output statistics"]
    
    Main --> ParseArgs
    ParseArgs --> VerifierNew
    VerifierNew --> Verifier
    
    Verifier --> DriverRun
    DriverRun --> Callbacks
    Callbacks --> Rustc
    Rustc --> AfterExp
    
    AfterExp --> VirTranslate
    VirTranslate --> VerifyCrate
    VerifyCrate --> BucketCreation
    BucketCreation --> ParallelExec
    ParallelExec --> MergeResults
    MergeResults --> FinalStats
```

The integration with rustc occurs through the `VerifierCallbacksEraseMacro` struct which implements `rustc_driver::Callbacks`. The `after_expansion()` callback in [source/rust_verify/src/verifier.rs:2066-2234]() is invoked after rustc completes macro expansion and type checking. This callback triggers VIR translation, followed by the main `verify_crate()` orchestration method that coordinates bucket creation and parallel execution.

Sources: [source/rust_verify/src/main.rs:27-148](), [source/rust_verify/src/verifier.rs:461-511](), [source/rust_verify/src/verifier.rs:2066-2234](), [source/rust_verify/src/driver.rs:284-369]()

## Verifier State and Structure

The `Verifier` struct at [source/rust_verify/src/verifier.rs:277-336]() maintains all state needed to orchestrate verification. Its key responsibilities include tracking verification results, managing execution timing, storing buckets for parallel distribution, and coordinating with cargo integration.

Key state fields:

| Field | Type | Purpose |
|---|---|---|
| `args` | `Args` | Configuration from command-line arguments |
| `buckets` | `HashMap<BucketId, Bucket>` | Verification units for parallel execution |
| `bucket_stats` | `HashMap<BucketId, BucketStats>` | Per-bucket timing and resource usage |
| `count_verified` | `u64` | Total successful verifications |
| `count_errors` | `u64` | Total verification failures |
| `func_fails` | `HashSet<Fun>` | Functions that failed verification |
| `encountered_error` | `bool` | Whether any error occurred |

The orchestrator uses this state to coordinate bucket execution and aggregate results.

Sources: [source/rust_verify/src/verifier.rs:277-336](), [source/rust_verify/src/verifier.rs:461-511](), [source/rust_verify/src/verifier.rs:513-559]()

## Bucket Management System

The verifier organizes verification work into buckets through the `Bucket` type defined in [source/rust_verify/src/buckets.rs](). Each bucket contains AIR commands for a single verification unit (typically one function) and enables independent parallel execution. The verifier stores buckets in `buckets: HashMap<BucketId, Bucket>` at [source/rust_verify/src/verifier.rs:332]().

**Bucket Organization**

| Component | Type | Purpose |
|---|---|---|
| `BucketId` | Struct in `buckets.rs` | Identifies bucket by module path and function name |
| `Bucket` | Struct in `buckets.rs` | Contains `CommandsWithContext` for verification |
| `CommandsWithContext` | `vir::def::CommandsWithContext` | AIR commands with span/context metadata |
| `BucketStats` | Struct at [source/rust_verify/src/verifier.rs:259-270]() | Per-bucket timing and resource usage |

Buckets are populated during AIR generation. The SST-to-AIR conversion produces `CommandsWithContext` structures which are inserted into `verifier.buckets` keyed by their `BucketId`. Each bucket is an independent verification unit that can be processed by any available worker thread.

Sources: [source/rust_verify/src/verifier.rs:259-270](), [source/rust_verify/src/verifier.rs:332]()

## Parallel Execution Orchestration

The verifier executes buckets in parallel using a thread pool pattern with message-based coordination. The main thread distributes bucket IDs to workers through a shared work queue, workers process buckets independently with isolated SMT solver instances, and results flow back through an `mpsc::channel<ReporterMessage>`.

**Worker Thread Coordination**

```mermaid
graph TB
    MainVerifier["Verifier"]
    Buckets["buckets: HashMap<BucketId, Bucket>"]
    BucketIds["Vec<BucketId>"]
    
    Channel["mpsc::channel<ReporterMessage>()"]
    Sender["Sender<ReporterMessage>"]
    Receiver["Receiver<ReporterMessage>"]
    
    Spawn["spawn worker threads"]
    
    W1["WorkerThread1"]
    W2["WorkerThread2"]
    WN["WorkerThreadN"]
    
    Clone1["Verifier::from_self()"]
    Clone2["Verifier::from_self()"]
    CloneN["Verifier::from_self()"]
    
    Reporter1["QueuedReporter"]
    Reporter2["QueuedReporter"]
    ReporterN["QueuedReporter"]
    
    Verify1["verify_bucket()"]
    Verify2["verify_bucket()"]
    VerifyN["verify_bucket()"]
    
    Air1["air::Context::new()"]
    Air2["air::Context::new()"]
    AirN["air::Context::new()"]
    
    Done1["send(ReporterMessage::Done)"]
    Done2["send(Done)"]
    DoneN["send(Done)"]
    
    Loop["Main thread message loop"]
    Merge["Verifier::merge()"]
    Final["Final statistics"]
    
    MainVerifier --> Buckets
    MainVerifier --> BucketIds
    MainVerifier --> Channel
    Channel --> Sender
    Channel --> Receiver
    
    MainVerifier --> Spawn
    Spawn --> W1
    Spawn --> W2
    Spawn --> WN
    
    W1 --> Clone1
    W2 --> Clone2
    WN --> CloneN
    
    Clone1 --> Reporter1
    Clone2 --> Reporter2
    CloneN --> ReporterN
    
    Reporter1 --> Verify1
    Reporter2 --> Verify2
    ReporterN --> VerifyN
    
    Verify1 --> Air1
    Verify2 --> Air2
    VerifyN --> AirN
    
    Air1 --> Done1
    Air2 --> Done2
    AirN --> DoneN
    
    Done1 --> Receiver
    Done2 --> Receiver
    DoneN --> Receiver
    
    Receiver --> Loop
    Loop --> Merge
    Merge --> Final
```

**Parallel Execution Steps**

1. **Thread Pool Setup**: Main thread determines `num_threads` and creates an `mpsc::channel<ReporterMessage>`
2. **Worker Creation**: For each thread, call `Verifier::from_self()` at [source/rust_verify/src/verifier.rs:518-565]() to create an isolated worker instance that shares configuration but has independent execution state
3. **Reporter Assignment**: Each worker receives a `QueuedReporter` at [source/rust_verify/src/verifier.rs:183-196]() with the message channel sender for communication back to main thread
4. **Bucket Processing**: Workers iterate through assigned buckets, calling `verify_bucket()` which creates an `air::Context` and processes all commands in the bucket
5. **Message Handling**: Main thread runs a message loop receiving `ReporterMessage` variants from workers
6. **Result Aggregation**: When a worker completes, main thread calls `Verifier::merge()` at [source/rust_verify/src/verifier.rs:568-578]() to accumulate statistics into the main verifier

Sources: [source/rust_verify/src/verifier.rs:259-270](), [source/rust_verify/src/verifier.rs:280](), [source/rust_verify/src/verifier.rs:183-196](), [source/rust_verify/src/verifier.rs:518-565](), [source/rust_verify/src/verifier.rs:568-578]()

## SMT Solver Invocation

The verifier invokes SMT solvers through the `air::Context` interface, which abstracts over Z3 and CVC5. Each worker thread maintains its own `air::Context` instance and spawns an independent SMT solver process, ensuring isolated execution without interference.

**SMT Invocation Flow**

```mermaid
graph TB
    VerifyBucket["verify_bucket()"]
    Bucket["Bucket"]
    Commands["CommandsWithContext"]
    
    AirCtx["air::Context::new()"]
    SolverSpawn["Spawn Z3/CVC5 process"]
    
    Setup["Send declarations to solver"]
    Loop["For each command"]
    
    Cmd["air::Command"]
    ContextCmd["air_context.command()"]
    SmtQuery["Send SMT-LIB query"]
    SolverProc["SolverProcess"]
    
    Result["ValidityResult"]
    Check["check_result_validity()"]
    
    UpdateStats["Update bucket_stats"]
    Report["Send diagnostics"]
    
    VerifyBucket --> Bucket
    Bucket --> Commands
    
    VerifyBucket --> AirCtx
    AirCtx --> SolverSpawn
    
    SolverSpawn --> Setup
    Setup --> Loop
    
    Loop --> Cmd
    Cmd --> ContextCmd
    ContextCmd --> SmtQuery
    SmtQuery --> SolverProc
    
    SolverProc --> Result
    Result --> Check
    
    Check --> UpdateStats
    Check --> Report
    Check --> Loop
```

The orchestration of SMT invocation:
1. **Solver Initialization**: `air::Context::new()` creates a context and spawns an SMT solver process (Z3 or CVC5 based on configuration)
2. **Setup Phase**: Send type declarations, function definitions, and axioms from `CommandsWithContext` to the solver
3. **Query Loop**: For each AIR command, invoke `air_context.command()` which translates to SMT-LIB and sends to solver
4. **Result Processing**: Receive `ValidityResult` from solver and call `check_result_validity()` to process outcome
5. **Statistics Update**: Record timing in `bucket_stats.time_smt_run` and resource usage

Sources: [source/rust_verify/src/verifier.rs:711-945](), [source/air/src/context.rs]()

## Diagnostics and Reporting

The verifier coordinates diagnostic reporting through a dual-mode system that integrates with rustc's diagnostic infrastructure. The `Diagnostics` trait at [source/rust_verify/src/verifier.rs:54-58]() abstracts over direct and queued reporting, enabling the orchestrator to collect messages from parallel workers.

**Reporter Coordination**

| Reporter Type | Location | Context | Coordination Method |
|---|---|---|---|
| `Reporter<'tcx>` | [source/rust_verify/src/verifier.rs:60-74]() | Main thread | Direct rustc diagnostic emission |
| `QueuedReporter` | [source/rust_verify/src/verifier.rs:183-196]() | Worker threads | Message queue to main thread |

**Diagnostic Message Coordination**

```mermaid
graph TB
    Worker1["Worker 1"]
    Worker2["Worker 2"]
    WorkerN["Worker N"]
    
    QR1["QueuedReporter"]
    QR2["QueuedReporter"]
    QRN["QueuedReporter"]
    
    Send["send(ReporterMessage)"]
    
    Chan["mpsc::channel"]
    Tx["Sender"]
    Rx["Receiver"]
    
    Main["Main thread loop"]
    Router["Message routing"]
    
    Rpt["Reporter"]
    Span["SpanContext"]
    Dcx["rustc DiagCtxt"]
    
    Emit["Emit to rustc"]
    
    Worker1 --> QR1
    Worker2 --> QR2
    WorkerN --> QRN
    
    QR1 --> Send
    QR2 --> Send
    QRN --> Send
    
    Send --> Tx
    Chan --> Tx
    Chan --> Rx
    
    Rx --> Main
    Main --> Router
    
    Router --> Rpt
    Rpt --> Span
    Rpt --> Dcx
    Dcx --> Emit
```

The orchestrator routes messages from workers through the channel to the main thread's `Reporter`, which converts VIR spans to rustc spans and emits diagnostics through `rustc_errors::DiagCtxt`.

Sources: [source/rust_verify/src/verifier.rs:54-58](), [source/rust_verify/src/verifier.rs:60-74](), [source/rust_verify/src/verifier.rs:80-157](), [source/rust_verify/src/verifier.rs:173-180](), [source/rust_verify/src/verifier.rs:183-256]()

## Result Aggregation

The verifier orchestrates result collection from parallel workers and aggregates statistics into final verification output. The `Verifier::merge()` method combines worker state into the main verifier's state.

**Result Collection Orchestration**

```mermaid
graph TB
    subgraph WorkerState
        Worker["Worker Verifier"]
        WCountV["count_verified"]
        WCountE["count_errors"]
        WFails["func_fails"]
        WStats["bucket_stats"]
    end
    
    subgraph QueryResults
        Check["check_result_validity()"]
        Valid["ValidityResult::Valid"]
        Invalid["ValidityResult::Invalid"]
        Canceled["ValidityResult::Canceled"]
        
        IncV["count_verified++"]
        IncE["count_errors++"]
        AddFail["func_fails.insert()"]
        Update["bucket_stats update"]
    end
    
    subgraph MainAggregation
        Done["ReporterMessage::Done"]
        Merge["Verifier::merge()"]
        Main["Main Verifier"]
        
        MCountV["count_verified += worker"]
        MCountE["count_errors += worker"]
        MFails["func_fails.extend()"]
        MStats["bucket_stats.extend()"]
    end
    
    Check --> Valid
    Check --> Invalid
    Check --> Canceled
    
    Valid --> IncV
    Invalid --> IncE
    Invalid --> AddFail
    Check --> Update
    
    IncV --> WCountV
    IncE --> WCountE
    AddFail --> WFails
    Update --> WStats
    
    WCountV --> Worker
    WCountE --> Worker
    WFails --> Worker
    WStats --> Worker
    
    Worker --> Done
    Done --> Merge
    
    Merge --> MCountV
    Merge --> MCountE
    Merge --> MFails
    Merge --> MStats
    
    MCountV --> Main
    MCountE --> Main
    MFails --> Main
    MStats --> Main
```

The state merging is executed in `Verifier::merge()` at [source/rust_verify/src/verifier.rs:562-571](), updating counters, function failures, and performance statistics.

Sources: [source/rust_verify/src/verifier.rs:277-336](), [source/rust_verify/src/verifier.rs:562-571](), [source/rust_verify/src/verifier.rs:711-945]()

## Query Execution and Result Handling

Each worker executes AIR commands through an `air::Context` instance which manages the SMT solver process. The `check_result_validity()` method in [source/rust_verify/src/verifier.rs:718-957]() processes each `ValidityResult` from the solver and updates verification state accordingly.

**Result Processing Logic**

1. **Valid**: Query succeeded. Increment `self.count_verified`.
2. **Invalid**: Query found counterexample. Increment `self.count_errors`, add function to `self.func_fails`, and report error via `reporter.report_as()`.
3. **Canceled**: Query timed out or resource limit exceeded. Increment `self.count_errors` and report timeout.
4. **TypeError**: AIR generated invalid SMT. Panic with internal error.

The constant `RLIMIT_PER_SECOND` at [source/rust_verify/src/verifier.rs:49]() converts user-specified time limits into Z3 resource units.

Sources: [source/rust_verify/src/verifier.rs:49](), [source/rust_verify/src/verifier.rs:718-957]()

## Statistics and Profiling

The verification engine maintains comprehensive statistics and profiling information to help users understand verification performance and identify bottlenecks.

| Statistic Type | Purpose | Storage |
|---|---|---|
| `time_vir` | Total VIR processing time | `Verifier` |
| `time_vir_rust_to_vir` | Rust to VIR translation time | `Verifier` |  
| `bucket_stats` | Per-bucket timing | `HashMap<BucketId, BucketStats>` |

The `BucketStats` structure tracks detailed timing for each verification bucket:

```rust
pub struct BucketStats {
    pub time_air: Duration,        // Total AIR verification time
    pub time_smt_init: Duration,   // SMT solver initialization
    pub time_smt_run: Duration,    // SMT query execution
    pub time_verify: Duration,     // Total bucket verification
    pub rlimit_count: Option<u64>, // Resource limit usage
}
```

Sources: [source/rust_verify/src/verifier.rs:255-267](), [source/rust_verify/src/verifier.rs:269-272](), [source/rust_verify/src/verifier.rs:623-705]()

---

# Page: Lifetime and Mutable Reference Analysis

# Lifetime and Mutable Reference Analysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [source/builtin_macros/src/enum_synthesize.rs](source/builtin_macros/src/enum_synthesize.rs)
- [source/rust_verify_test/tests/loops_havoc.rs](source/rust_verify_test/tests/loops_havoc.rs)
- [source/rust_verify_test/tests/match.rs](source/rust_verify_test/tests/match.rs)
- [source/rust_verify_test/tests/mut_refs.rs](source/rust_verify_test/tests/mut_refs.rs)
- [source/rust_verify_test/tests/mut_refs_closures.rs](source/rust_verify_test/tests/mut_refs_closures.rs)
- [source/rust_verify_test/tests/mut_refs_loops.rs](source/rust_verify_test/tests/mut_refs_loops.rs)
- [source/rust_verify_test/tests/mut_refs_patterns.rs](source/rust_verify_test/tests/mut_refs_patterns.rs)
- [source/rust_verify_test/tests/mut_refs_slices_arrays.rs](source/rust_verify_test/tests/mut_refs_slices_arrays.rs)
- [source/rust_verify_test/tests/mut_refs_temporaries.rs](source/rust_verify_test/tests/mut_refs_temporaries.rs)
- [source/rust_verify_test/tests/mut_refs_time_travel.rs](source/rust_verify_test/tests/mut_refs_time_travel.rs)
- [source/rust_verify_test/tests/mut_refs_unions.rs](source/rust_verify_test/tests/mut_refs_unions.rs)
- [source/rust_verify_test/tests/recommends.rs](source/rust_verify_test/tests/recommends.rs)
- [source/rustc_mir_build/src/builder/expr/into.rs](source/rustc_mir_build/src/builder/expr/into.rs)
- [source/rustc_mir_build/src/builder/mod.rs](source/rustc_mir_build/src/builder/mod.rs)
- [source/rustc_mir_build/src/thir/cx/expr.rs](source/rustc_mir_build/src/thir/cx/expr.rs)
- [source/rustc_mir_build/src/thir/cx/mod.rs](source/rustc_mir_build/src/thir/cx/mod.rs)
- [source/rustc_mir_build_additional_files/verus.rs](source/rustc_mir_build_additional_files/verus.rs)
- [source/rustc_mir_build_additional_files/verus_expr.rs](source/rustc_mir_build_additional_files/verus_expr.rs)
- [source/rustc_mir_build_additional_files/verus_time_travel_prevention.rs](source/rustc_mir_build_additional_files/verus_time_travel_prevention.rs)
- [source/vir/src/patterns.rs](source/vir/src/patterns.rs)
- [source/vir/src/place_preconditions.rs](source/vir/src/place_preconditions.rs)
- [source/vir/src/resolution_inference.rs](source/vir/src/resolution_inference.rs)

</details>



## Purpose and Scope

This document describes the **resolution inference algorithm** for mutable references in Verus, alongside the **prophetic reasoning model** and the `rustc_mir_build` fork infrastructure (`rustc_mir_build_additional_files/`). This analysis computes where to insert assumptions that mutable references have been "resolved"—i.e., where their prophetic future value equals their current value. The analysis operates independently of Rust's lifetime system and instead tracks ownership, moves, and mutations at a fine-grained place level (e.g., individual struct fields) to determine safe resolution points.

This analysis is distinct from Rust's lifetime checking, which Verus delegates to `rustc`. For information about how verified code compiles to executable binaries, see [Verifier Orchestration and Execution](#4.1).

Sources: `[source/vir/src/resolution_inference.rs:1-40]`, `[source/rustc_mir_build_additional_files/verus.rs:1-186]()`

---

## Prophetic Reasoning Model and the `rustc_mir_build` Fork

Verus represents mutable references `&mut T` using a **prophetic model** where each reference has two logical values:
- **Current value** (`mut_ref_current`): The value at the time the reference was created.
- **Future value** (`mut_ref_future`): The value when the reference is no longer usable (prophetic).

When a mutable reference is "resolved," we insert an assumption that `mut_ref_current(r) == mut_ref_future(r)`.

```mermaid
graph TB
    subgraph "PropheticMutableReferenceModel"
        Create["Create &mut x<br/>mut_ref_current = 5"]
        Use1["*x_ref = 10<br/>mut_ref_future = 10"]
        Resolution["ResolutionPoint<br/>Assume: mut_ref_current == mut_ref_future"]
        NoMoreMut["x never mutated again"]
    end
    
    Create --> Use1
    Use1 --> Resolution
    Resolution --> NoMoreMut
```

Sources: `[source/vir/src/resolution_inference.rs:1-40]`, `[source/rust_verify_test/tests/mut_refs.rs:100-121]()`

### The `rustc_mir_build` Fork and Shadow Variables

To prevent prophetic paradoxes that arise from taking a spec snapshot of a variable while it is mutably borrowed, Verus maintains a fork of parts of `rustc_mir_build` stored in `source/rustc_mir_build_additional_files/`. 

```mermaid
graph TB
    subgraph "CodeEntitySpace"
        VerusErasureCtxt["VerusErasureCtxt<br/>(source/rustc_mir_build_additional_files/verus.rs)"]
        ApplyAdj["apply_adjustment_post<br/>(source/rustc_mir_build_additional_files/verus_expr.rs)"]
        TimeTravel["try_move_head_into_shadow<br/>(source/rustc_mir_build_additional_files/verus_time_travel_prevention.rs)"]
        MutableTie["mutable_reference_tie<br/>(source/rustc_mir_build_additional_files/verus_time_travel_prevention.rs)"]
    end

    VerusErasureCtxt -->|"informs erasure & shadow"| ApplyAdj
    ApplyAdj -->|"rewrites head"| TimeTravel
    TimeTravel -->|"ties references"| MutableTie
```

- **Shadow Variables (`x_shadow`)**: For any non-ghost variable `x`, Verus introduces a secondary variable `x_shadow` initialized via `arbitrary_ghost_value::<T>()` [source/rustc_mir_build_additional_files/verus_time_travel_prevention.rs:41-51]().
- **Reference Tying**: When taking a mutable reference `&mut place`, it is transformed into `mutable_reference_tie(&mut place, &mut place_shadow)`, forcing `place_shadow` to be mutably borrowed as long as `place` is borrowed [source/rustc_mir_build_additional_files/verus_time_travel_prevention.rs:59-69]().
- **Two-Phase Borrows**: Handled via `two_phase_mutable_reference_tie` to ensure correct evaluation order in MIR building [source/rustc_mir_build_additional_files/verus_time_travel_prevention.rs:75-109]().

Sources: `[source/rustc_mir_build_additional_files/verus.rs:97-128]`, `[source/rustc_mir_build_additional_files/verus_expr.rs:16-53]`, `[source/rustc_mir_build_additional_files/verus_time_travel_prevention.rs:1-110]()`

---

## Resolution vs Lifetimes

Resolution is **independent of lifetimes**. A value can be resolved even if its lifetime extends beyond the resolution point, as long as it will never be mutated again:

```mermaid
graph LR
    subgraph "FunctionScope"
        FnStart["fn example(pair: &mut (u64, u64))"]
        Borrow["return_value = &mut pair.0"]
        ResolveP["Resolve 'pair' here<br/>(never mutated again)"]
        Return["return return_value"]
    end
    
    FnStart --> Borrow
    Borrow --> ResolveP
    ResolveP --> Return
    
    LifetimeExtends["Lifetime 'a extends<br/>beyond function"]
    Return -.lifetime continues.-> LifetimeExtends
```

Sources: `[source/vir/src/resolution_inference.rs:11-36]()`

---

## Resolution Inference Algorithm Overview

The resolution inference operates in four main phases:

```mermaid
graph TB
    subgraph "ResolutionInferencePipeline"
        Input["VIR Expr<br/>(Function Body)"]
        Phase1["Phase 1: CFG Construction<br/>- Build control flow graph<br/>- Extract move/mutate operations<br/>- Track temporaries"]
        Phase2["Phase 2: Forward Analysis<br/>- Compute initialization state<br/>- Track which places are init"]
        Phase3["Phase 3: Backward Analysis<br/>- Compute future mutations<br/>- Find safe resolution points"]
        Phase4["Phase 4: Resolution Insertion<br/>- Insert AssumeResolved nodes<br/>- Handle temporaries"]
        Output["VIR Expr with<br/>AssumeResolved nodes"]
    end
    
    Input --> Phase1
    Phase1 --> Phase2
    Phase2 --> Phase3
    Phase3 --> Phase4
    Phase4 --> Output
```

**Entry Point**: The analysis is invoked via the `infer_resolution` function in `source/vir/src/resolution_inference.rs` which takes a function's parameters and body, returning the body with resolution assumptions inserted.

Sources: `[source/vir/src/resolution_inference.rs:257-286]`, `[source/vir/src/resolution_inference.rs:67-78]()`

---

## Place Representation and Place Tracking

The analysis tracks **places**—local variables and their projections (fields, derefs). Places form a tree structure that mirrors the ownership structure:

```mermaid
graph TB
    subgraph "PlaceTreeStructure"
        Local["Local: x<br/>(type: Struct)"]
        Field0["x.field0<br/>(u64)"]
        Field1["x.field1<br/>(Pair)"]
        Field1_0["x.field1.0<br/>(&mut u64)"]
        Field1_1["x.field1.1<br/>(bool)"]
        Deref["*x.field1.0<br/>(u64)"]
    end
    
    Local --> Field0
    Local --> Field1
    Field1 --> Field1_0
    Field1 --> Field1_1
    Field1_0 --> Deref
```

### Key Place Types

| Type | Description | Example |
|------|-------------|---------|
| `LocalName::Named` | Named local variable | `x`, `pair` |
| `LocalName::Temporary` | Unnamed temporary place | `&mut foo()` |
| `ProjectionTyped::StructField` | Field projection | `x.field` |
| `ProjectionTyped::DerefMut` | Mutable dereference | `*x_ref` |

**Important**: Resolving a place `x` does NOT imply resolving `*x`. Dereferenced places must be tracked independently because the value lives on in the originally borrowed location.

Sources: `[source/vir/src/resolution_inference.rs:288-369]`, `[source/vir/src/resolution_inference.rs:80-98]()`

---

## Control Flow Graph Construction

The CFG builder (`Builder`) constructs a graph of basic blocks with instructions representing moves, mutations, overwrites, and drops:

```mermaid
graph TB
    subgraph "CFGStructure"
        EntryBB["Entry Basic Block<br/>position_of_start: Before(body_id)"]
        BB1["Basic Block 1<br/>Instructions:<br/>- Overwrite(x)<br/>- Mutate(x.field)"]
        BB2["Basic Block 2"]
        BB3["Basic Block 3"]
        ExitBB["Exit Basic Block<br/>is_exit: true"]
    end
    
    EntryBB -->|"successor"| BB1
    BB1 -->|"conditional"| BB2
    BB1 -->|"conditional"| BB3
    BB2 --> ExitBB
    BB3 --> ExitBB
```

### Basic Block Structure

Each `BasicBlock` contains:
- `instructions`: Vector of move/mutate/overwrite/drop operations
- `predecessors`: Basic blocks that can jump here
- `successors`: Basic blocks we can jump to
- `is_entry`: True for function entry points
- `is_exit`: True if execution can return from function here
- `always_add_resolution_at_start`: True for loop headers

Sources: `[source/vir/src/resolution_inference.rs:419-444]`, `[source/vir/src/resolution_inference.rs:404-417]()`

---

## Dataflow Analysis (Forward and Backward)

### Forward Analysis: Initialization Tracking

The forward pass computes which places are initialized at each program point:

```mermaid
graph LR
    subgraph "ForwardDataflow"
        Entry["Entry<br/>Initialized: params"]
        BB1["Basic Block 1<br/>After: {x, y}"]
        BB2["Basic Block 2<br/>After: {x}"]
        Join["Join Point<br/>Initialized: intersection"]
    end
    
    Entry -->|"Overwrite(x)<br/>Overwrite(y)"| BB1
    Entry -->|"Overwrite(x)<br/>MoveFrom(y)"| BB2
    BB1 --> Join
    BB2 --> Join
```

The algorithm initializes entry points with parameters as initialized, propagates through instructions, and takes intersections at control-flow joins.

Sources: `[source/vir/src/resolution_inference.rs:1718-1833]()`

### Backward Analysis: Future Mutation Tracking

The backward pass computes which places will be mutated or moved in the future:

```mermaid
graph RL
    subgraph "BackwardDataflow"
        Exit["Exit<br/>Never mutated: all"]
        BB1["Basic Block 1<br/>Before: {}"]
        BB2["Basic Block 2<br/>Before: {x}"]
        Join["Join Point<br/>Will mutate: union"]
    end
    
    BB1 -->|"No operations"| Exit
    BB2 -->|"Mutate(x)"| Exit
    Exit -->|"propagate"| Join
```

The algorithm initializes exits with empty sets and takes unions at joins (any future mutation blocks resolution).

Sources: `[source/vir/src/resolution_inference.rs:1835-1948]()`

---

## Special Cases

### Loops
Loops require resetting uninitialized states at loop headers and inserting resolution assumptions at loop entries and exits.

Sources: `[source/vir/src/resolution_inference.rs:130-143]`, `[source/vir/src/resolution_inference.rs:946-1011]()`

### Closures
Closures construct a separate CFG, tracking captured upvars and emitting corresponding instructions in the parent function at closure construction time.

Sources: `[source/vir/src/resolution_inference.rs:179-218]`, `[source/vir/src/resolution_inference.rs:915-938]()`

### Temporaries
Temporaries (e.g., `&mut foo()`) are assigned a unique `TempId`, tracked in dataflow, and eventually replaced with named local declarations.

Sources: `[source/vir/src/resolution_inference.rs:145-177]`, `[source/vir/src/resolution_inference.rs:2206-2285]()`

### Enums and Patterns
Enum resolution is conditional on the variant (`assume(opt is Some ==> has_resolved(opt->Some_0))`). Pattern matching with mutable references (`ref mut x`) extracts fields as mutable references while tying them correctly.

Sources: `[source/vir/src/resolution_inference.rs:99-128]`, `[source/vir/src/patterns.rs:10-47]()`

---

## Resolution Application and Test Coverage

After computing safe resolution points, `AssumeResolved` nodes are inserted into the VIR expression tree before SST generation.

```mermaid
graph TB
    subgraph "ResolutionInsertion"
        Resolutions["ResolutionToInsert"]
        SortFilter["Sort & Filter<br/>Remove redundant"]
        GroupByPos["Group by AstPosition"]
        Transform["Insert into VIR"]
        HandleTemps["Replace temporaries<br/>with named locals"]
    end
    
    Resolutions --> SortFilter
    SortFilter --> GroupByPos
    GroupByPos --> Transform
    Transform --> HandleTemps
```

### Test Coverage
- Basic mutable reference operations and nested references: `[source/rust_verify_test/tests/mut_refs.rs:7-78]()`
- Pattern matching with mutable references: `[source/rust_verify_test/tests/mut_refs_patterns.rs:7-84]()`
- Prophetic time travel prevention: `[source/rust_verify_test/tests/mut_refs_time_travel.rs:25-33]()`
- Loop control flow and resolution: `[source/rust_verify_test/tests/mut_refs_loops.rs:7-27]()`

Sources: `[source/vir/src/resolution_inference.rs:378-395]`, `[source/rust_verify_test/tests/mut_refs.rs:1-121]()`

---

# Page: Trigger Inference and Quantifier Handling

# Trigger Inference and Quantifier Handling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/guide/nonlinear_bitvec.rs](examples/guide/nonlinear_bitvec.rs)
- [source/docs/guide/src/bitvec.md](source/docs/guide/src/bitvec.md)
- [source/docs/guide/src/install-singular.md](source/docs/guide/src/install-singular.md)
- [source/docs/guide/src/nonlinear.md](source/docs/guide/src/nonlinear.md)
- [source/docs/guide/src/reference-type-invariants.md](source/docs/guide/src/reference-type-invariants.md)
- [source/docs/guide/src/reference-unwind-sig.md](source/docs/guide/src/reference-unwind-sig.md)
- [source/rust_verify_test/tests/bitvector.rs](source/rust_verify_test/tests/bitvector.rs)
- [source/rust_verify_test/tests/generics.rs](source/rust_verify_test/tests/generics.rs)
- [source/rust_verify_test/tests/mut_refs_old.rs](source/rust_verify_test/tests/mut_refs_old.rs)
- [source/rust_verify_test/tests/overflow.rs](source/rust_verify_test/tests/overflow.rs)
- [source/rust_verify_test/tests/triggers.rs](source/rust_verify_test/tests/triggers.rs)
- [source/vir/src/bitvector_to_air.rs](source/vir/src/bitvector_to_air.rs)
- [source/vir/src/heuristics.rs](source/vir/src/heuristics.rs)
- [source/vir/src/interpreter.rs](source/vir/src/interpreter.rs)
- [source/vir/src/sst_util.rs](source/vir/src/sst_util.rs)
- [source/vir/src/triggers.rs](source/vir/src/triggers.rs)
- [source/vir/src/triggers_auto.rs](source/vir/src/triggers_auto.rs)

</details>



## Purpose and Scope

This page documents Verus's system for selecting and handling **triggers** for quantified formulas (`forall` and `exists` expressions), along with related SMT performance optimizations, bitvector reasoning (`by(bit_vector)`), and nonlinear arithmetic reasoning (`by(nonlinear_arith)`). Triggers are pattern expressions used by SMT solvers to determine when to instantiate quantifiers. The system includes both automatic trigger inference (`[source/vir/src/triggers_auto.rs:1-183]()`) and manual trigger annotation mechanisms (`[source/vir/src/triggers.rs:1-43]()`), as well as specialized solvers for bitvectors (`[source/vir/src/bitvector_to_air.rs:27-43]()`) and nonlinear arithmetic (`[source/docs/guide/src/nonlinear.md:1-50]()`).

Sources: [source/vir/src/triggers_auto.rs:1-183](), [source/vir/src/triggers.rs:1-43](), [source/vir/src/bitvector_to_air.rs:27-43](), [source/docs/guide/src/nonlinear.md:1-50]()

## Overview: Triggers and Quantifier Instantiation

SMT solvers require **triggers** (patterns) to instantiate universally quantified formulas. A trigger is a set of expressions that must match concrete terms in the SMT context before the quantifier is instantiated.

```mermaid
graph TB
    Quantifier["forall x: int. f(x) implies g(x)"]
    NoTrigger["Without trigger:<br/>Solver may never instantiate"]
    WithTrigger["With trigger {f(x)}:<br/>When f(5) appears, instantiate with x=5"]
    BadTrigger["Bad trigger {g(x)}:<br/>May cause matching loops"]
    
    Quantifier --> NoTrigger
    Quantifier --> WithTrigger
    Quantifier --> BadTrigger
```
Sources: [source/vir/src/triggers_auto.rs:13-31](), [source/vir/src/triggers.rs:1-43]()

## Manual Trigger Annotation System

Users can manually specify triggers using the `#[trigger]` attribute or `#[spec]` macro extensions. During HIR-to-VIR translation, these attributes are collected and attached to expressions via `TriggerAnnotation` variants (`[source/vir/src/ast.rs:324-336]()`).

```mermaid
graph LR
    A["#[trigger] expr"] --> B["TriggerAnnotation::Trigger(None)"]
    C["#[trigger(1,2,3)] expr"] --> D["Multiple groups:<br/>Trigger(Some(1))<br/>Trigger(Some(2))<br/>Trigger(Some(3))"]
    E["#[auto] expr"] --> F["TriggerAnnotation::AutoTrigger"]
    G["No attribute"] --> H["AutoTrigger by default"]
```
Sources: [source/vir/src/triggers.rs:16-26](), [source/vir/src/ast.rs:324-336]()

## Automatic Trigger Selection Algorithm

When no manual triggers are specified, `[source/vir/src/triggers_auto.rs]()` automatically selects triggers using a conservative heuristic-based approach.

### Code-Entity to Algorithm Bridge

The following diagram maps the natural-language trigger selection pipeline to its corresponding code entities in `[source/vir/src/triggers_auto.rs]()` and `[source/vir/src/triggers.rs]()`:

```mermaid
graph TB
    Start["Quantified Expression"] --> ExtractTerms["extract_terms()"]
    ExtractTerms --> BuildCandidates["build_triggers()"]
    BuildCandidates --> FilterCoverage["check_trigger_expr_arg() / coverage validation"]
    FilterCoverage --> ScoreCandidates["Score struct evaluation"]
    ScoreCandidates --> SelectBest["Select best Score"]
    
    subgraph "Code Entity Space"
        ExtractTerms --> TermX["TermX::App / TermX::Var"]
        BuildCandidates --> AppEnum["enum App"]
        ScoreCandidates --> ScoreStruct["struct Score"]
    end
```
Sources: [source/vir/src/triggers_auto.rs:40-181](), [source/vir/src/triggers.rs:46-112]()

### Term Extraction and Structure

The algorithm converts SST `Exp` nodes into simplified `Term` structures (`[source/vir/src/triggers_auto.rs:69-76]()`):
- `Term = Arc<TermX>`
- `TermX::Var(UniqueIdent)`
- `TermX::App(App, Terms)` where `App` enumerates function calls, constructors, field accesses, and bitwise operations (`[source/vir/src/triggers_auto.rs:40-67]()`).

Sources: [source/vir/src/triggers_auto.rs:40-134]()

### Trigger Scoring Heuristic

The scoring function (`[source/vir/src/triggers_auto.rs:168-181]()`) prioritizes triggers with lower scores:
1. **Fewer terms**: `{f(x,y)}` is better than `{g(x), h(y)}` to prevent excessive instantiations.
2. **Depth and size**: Prefers terms near logical operators or `==` rather than deeply buried arithmetic expressions.
3. **Function calls**: Prefers terms containing function calls over raw constructors (`[source/vir/src/triggers_auto.rs:151-157]()`).

Sources: [source/vir/src/triggers_auto.rs:136-198]()

## Trigger Processing Pipeline

The complete pipeline from user-level annotations to AIR SMT queries integrates multiple modules:

```mermaid
graph TB
    subgraph "rust_verify/src/rust_to_vir_expr.rs"
        HIR["expr_to_vir()"] --> GetTrig["get_trigger(attrs)"]
    end

    subgraph "vir/src/triggers.rs"
        GetTrig --> ProcTrig["process_trigger()"]
        ProcTrig --> NativeVars["native_quant_vars()"]
    end

    subgraph "vir/src/triggers_auto.rs"
        NativeVars --> AutoTrig["triggers_auto::build_triggers()"]
    end

    subgraph "vir/src/sst_to_air.rs"
        AutoTrig --> AirTrig["triggers() / convert to AIR"]
    end
```
Sources: [source/vir/src/triggers.rs:46-112](), [source/vir/src/triggers_auto.rs:1-183]()

## Native vs Polymorphic Variables in Triggers

Quantified variables can be encoded as **native types** (e.g., `int`, `bool`) or **polymorphic types** (`Poly`) in SMT. `[source/vir/src/triggers.rs:46-112]()` implements `native_quant_vars` to detect whether variables participating in arithmetic or bounds checks must be native (`[source/vir/src/triggers.rs:69-84]()`).

Sources: [source/vir/src/triggers.rs:46-84]()

## Bitvector and Nonlinear Reasoning Integration

Beyond standard quantifier reasoning, Verus supports specialized theories for bitvectors (`[source/vir/src/bitvector_to_air.rs:27-43]()`) and nonlinear arithmetic (`[source/docs/guide/src/nonlinear.md:18-25]()`).

### Bitvector Translation Pipeline

When an assertion uses `by(bit_vector)`, `[source/vir/src/bitvector_to_air.rs:27-43]()` (`bv_to_queries`) splits expressions across arch-sizes (`Either32Or64`) if necessary, producing specialized bitvector queries for Z3 (`[source/vir/src/bitvector_to_air.rs:126-171]()`).

Sources: [source/vir/src/bitvector_to_air.rs:27-43](), [source/vir/src/bitvector_to_air.rs:126-171]()

### Nonlinear Arithmetic and ExtEq Heuristics

Nonlinear reasoning is intentionally disabled by default (`[source/docs/guide/src/nonlinear.md:16-17]()`) to avoid solver timeouts. Users opt-in via `nonlinear_arith` or `integer_ring` (`[source/docs/guide/src/nonlinear.md:18-25]()`). Additionally, `[source/vir/src/heuristics.rs:6-36]()` automatically injects extensional equality (`=~=`) for types supporting `ext_eq` (`[source/vir/src/heuristics.rs:38-151]()`).

Sources: [source/docs/guide/src/nonlinear.md:1-50](), [source/vir/src/heuristics.rs:6-151]()

---

# Page: Recursion and Termination Checking

# Recursion and Termination Checking

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/guide/recursion.rs](examples/guide/recursion.rs)
- [source/docs/guide/src/reference-decreases.md](source/docs/guide/src/reference-decreases.md)
- [source/docs/guide/src/reference-exec-signature.md](source/docs/guide/src/reference-exec-signature.md)
- [source/docs/guide/src/reference-recommends.md](source/docs/guide/src/reference-recommends.md)
- [source/docs/guide/src/reference-returns.md](source/docs/guide/src/reference-returns.md)
- [source/docs/guide/src/reference-spec-signature.md](source/docs/guide/src/reference-spec-signature.md)
- [source/docs/guide/src/triangle.md](source/docs/guide/src/triangle.md)
- [source/rust_verify_test/tests/external_type_specification.rs](source/rust_verify_test/tests/external_type_specification.rs)
- [source/rust_verify_test/tests/recursion.rs](source/rust_verify_test/tests/recursion.rs)
- [source/rust_verify_test/tests/recursive_types.rs](source/rust_verify_test/tests/recursive_types.rs)
- [source/rust_verify_test/tests/returns_postcondition.rs](source/rust_verify_test/tests/returns_postcondition.rs)
- [source/rust_verify_test/tests/when_used_as_spec.rs](source/rust_verify_test/tests/when_used_as_spec.rs)
- [source/vir/src/scc.rs](source/vir/src/scc.rs)
- [source/vstd/bytes.rs](source/vstd/bytes.rs)
- [source/vstd/map.rs](source/vstd/map.rs)
- [source/vstd/map_lib.rs](source/vstd/map_lib.rs)
- [source/vstd/multiset.rs](source/vstd/multiset.rs)
- [source/vstd/relations.rs](source/vstd/relations.rs)
- [source/vstd/seq.rs](source/vstd/seq.rs)
- [source/vstd/seq_lib.rs](source/vstd/seq_lib.rs)
- [source/vstd/set.rs](source/vstd/set.rs)
- [source/vstd/set_lib.rs](source/vstd/set_lib.rs)
- [source/vstd/std_specs/bits.rs](source/vstd/std_specs/bits.rs)

</details>



## Purpose and Scope

This document describes Verus's recursion and termination checking system, which ensures that recursive functions terminate. Sound termination checking is critical for soundness: since proof-mode and spec-mode functions are used in verification conditions, they must always terminate to prevent logical inconsistencies and the ability to prove `false`.

The system analyzes call graphs via Tarjan's strongly connected components (SCC) algorithm to detect recursion, enforces `decreases` clauses on recursive functions, and verifies that each recursive call has a strictly decreasing termination measure. For trait-related termination concerns, see [Trait System and Associated Types](#4.5). For loop termination, see [Loop Verification](#5.4).

**Sources:** [source/vir/src/recursion.rs:1-686](), [source/vir/src/scc.rs:1-223]()

## Overview: Termination Checking Architecture

Verus's termination checking operates in two main phases: call graph analysis to identify recursive functions using `Graph` [source/vir/src/scc.rs:14-27]() and `compute_sccs` [source/vir/src/scc.rs:148-159](), and decreases clause verification to ensure termination. The system distinguishes between different types of recursion (direct, mutual, through traits) and handles both integer-based and datatype height-based termination measures.

Diagram: Termination Checking Pipeline
```mermaid
graph TB
    subgraph "Phase1:CallGraphAnalysis"
        BuildGraph["expand_call_graph"]
        ComputeSCC["Graph::compute_sccs"]
        IdentifyRec["fun_is_recursive"]
    end
    
    subgraph "Phase2:DecreasesVerification"
        CheckTerm["check_termination"]
        MkEntry["mk_decreases_at_entry"]
        CheckCalls["check_decrease_call"]
        CheckDec["check_decrease"]
    end
    
    subgraph "Phase3:Transformation"
        RewriteFuel["rewrite_spec_recursive_fun_with_fueled_rec_call"]
        TransformBody["Transform_function_body"]
    end
    
    BuildGraph --> ComputeSCC
    ComputeSCC --> IdentifyRec
    IdentifyRec --> CheckTerm
    CheckTerm --> MkEntry
    CheckTerm --> CheckCalls
    CheckCalls --> CheckDec
    CheckTerm --> RewriteFuel
    RewriteFuel --> TransformBody
```

**Sources:** [source/vir/src/recursion.rs:361-472](), [source/vir/src/context.rs:275-694](), [source/vir/src/scc.rs:148-159]()

## Call Graph Node Types

The call graph represents dependencies between various program constructs using the `Node` enum. Each node type represents a different kind of declaration or definition that can participate in recursive cycles.

Diagram: Call Graph Nodes and Operations
```mermaid
graph LR
    subgraph "NodeTypes"
        FunNode["Node::Fun"]
        DatatypeNode["Node::Datatype"]
        TraitNode["Node::Trait"]
        TraitImplNode["Node::TraitImpl"]
        TraitReqEnsNode["Node::TraitReqEns"]
        ModuleRevealNode["Node::ModuleReveal"]
        CrateNode["Node::Crate"]
        SpanInfoNode["Node::SpanInfo"]
    end
    
    subgraph "Operations"
        GetEdges["get_edges_from"]
        GetSccRep["Graph::get_scc_rep"]
        NodeInCycle["Graph::node_is_in_cycle"]
    end
    
    FunNode --> GetEdges
    TraitImplNode --> GetEdges
    GetEdges --> GetSccRep
    GetSccRep --> NodeInCycle
```

**Key Node Types:**

| Node Type | Purpose | Created In |
|-----------|---------|------------|
| `Node::Fun(Fun)` | Represents a function that can call other functions | [source/vir/src/recursion.rs:30]() |
| `Node::Datatype(Dt)` | Represents a datatype for positivity checking | [source/vir/src/recursion.rs:31]() |
| `Node::Trait(Path)` | Represents a trait declaration | [source/vir/src/recursion.rs:32]() |
| `Node::TraitImpl(ImplPath)` | Represents a trait implementation | [source/vir/src/recursion.rs:33]() |
| `Node::TraitReqEns(ImplPath, bool)` | Tracks requires/ensures dependencies | [source/vir/src/recursion.rs:34]() |
| `Node::ModuleReveal(Path)` | Module-level reveal dependencies | [source/vir/src/recursion.rs:35]() |
| `Node::SpanInfo` | Provides diagnostic information for cycles | [source/vir/src/recursion.rs:41]() |

**Sources:** [source/vir/src/recursion.rs:28-42](), [source/vir/src/recursion.rs:54-65]()

## Building the Call Graph

The function `expand_call_graph` constructs the call graph by analyzing function bodies, trait declarations, and trait implementations. It adds edges representing various dependency relationships.

Diagram: Call Graph Edge Dependencies
```mermaid
graph TB
    subgraph "FunctionDependencies"
        FunCall["ExprX::Call"]
        FunToFun["Direct_call_edge"]
        FuelUse["ExprX::Fuel"]
        BroadcastEdge["Broadcast_forall_edge"]
    end
    
    subgraph "TraitDependencies"
        TraitMethodDecl["FunctionKind::TraitMethodDecl"]
        TraitToMethod["Trait_declares_method"]
        MethodImpl["FunctionKind::TraitMethodImpl"]
        ImplToMethod["Impl_provides_method"]
        MethodToTrait["Method_implements_trait"]
    end
    
    subgraph "TypeParameterBounds"
        TypeBound["where_A_colon_T"]
        BoundEdge["Uses_trait_bound"]
        ImplPath["impl_paths"]
        ImplEdge["Uses_trait_impl"]
    end
    
    FunCall --> FunToFun
    FuelUse --> BroadcastEdge
    TraitMethodDecl --> TraitToMethod
    MethodImpl --> ImplToMethod
    MethodImpl --> MethodToTrait
    TypeBound --> BoundEdge
    ImplPath --> ImplEdge
```

**Key Edge Types Added:**

1. **Function Calls**: `f --> g` when function `f` calls function `g`
2. **Trait Method Declarations**: `T --> f` when trait `T` declares method `f`
3. **Trait Method Implementations**: `D: T --> f` and `f --> T` for implementations
4. **Type Bounds**: `f --> T` when function `f` has bound `A: T`
5. **Trait Instantiations**: `f --> D: T` when `f` instantiates `A: T` with `D: T`
6. **Decreases By**: `f --> fd` when `f` uses `fd` as its decreases proof function

**Sources:** [source/vir/src/recursion.rs:474-685](), [source/vir/src/context.rs:375-562]()

## Decreases Clauses and Types

Decreases clauses specify termination measures that must strictly decrease on each recursive call. Verus supports two main types of decreases measures: integer-based and datatype height-based.

### Supported Decreases Types

Diagram: Decreases Type Resolution
```mermaid
graph TB
    subgraph "IntegerDecreases"
        IntType["TypX::Int"]
        IntCheck["InternalFun::CheckDecreaseInt"]
    end
    
    subgraph "DatatypeHeightDecreases"
        DatatypeType["TypX::Datatype"]
        HeightCheck["InternalFun::CheckDecreaseHeight"]
    end
    
    subgraph "DecreasesExpression"
        ExpForDec["exp_for_decrease"]
        HeightTyp["height_typ"]
    end
    
    IntType --> ExpForDec
    DatatypeType --> ExpForDec
    ExpForDec --> HeightTyp
    HeightTyp --> IntCheck
    HeightTyp --> HeightCheck
```

**Type Validation:**

The function `height_is_int` [source/vir/src/recursion.rs:93-98]() determines whether a decreases expression uses integer comparison or datatype height comparison. The function `height_typ` [source/vir/src/recursion.rs:100-102]() converts integer types to `IntRange::Int` for uniform handling.

**Sources:** [source/vir/src/recursion.rs:93-116](), [source/vir/src/recursion.rs:118-160]()

## Decreases Clause Compatibility

For mutually recursive functions (functions in the same SCC computed via `compute_sccs` [source/vir/src/scc.rs:148-159]()), decreases clauses must be compatible. This means:

1. All functions must have the same number of decreases clauses (or more)
2. Decreases clauses at the same position must have compatible types (both int or both datatype)

### Compatibility Checking Process

Diagram: Decreases Compatibility Check
```mermaid
graph TB
    CheckCall["check_decrease_call"]
    GetCallee["get_callee"]
    BindParams["rename_rec_param"]
    
    subgraph "TypeCompatibility"
        NumToCheck["min_caller_callee_decreases"]
        CompareTypes["caller_is_int_eq_callee_is_int"]
        TypeError["Error_incompatible_types"]
    end
    
    subgraph "VerificationCondition"
        CheckDec["check_decrease"]
        IntVc["zero_le_new_lt_old"]
        HeightVc["height_new_lt_height_old"]
    end
    
    CheckCall --> GetCallee
    GetCallee --> BindParams
    BindParams --> NumToCheck
    NumToCheck --> CompareTypes
    CompareTypes --> TypeError
    CompareTypes --> CheckDec
    CheckDec --> IntVc
    CheckDec --> HeightVc
```

**Compatibility Rules:**

| Caller Type | Callee Type | Result |
|-------------|-------------|--------|
| `int` | `int` | ✓ Compatible |
| `datatype` | `datatype` | ✓ Compatible |
| `int` | `datatype` | ✗ Error |
| `datatype` | `int` | ✗ Error |

The compatibility check occurs in `check_decrease_call` [source/vir/src/recursion.rs:162-241](), specifically at lines 220-238 where type compatibility is validated.

**Sources:** [source/vir/src/recursion.rs:162-241](), [source/vir/src/recursion.rs:218-238]()

## Verification Condition Generation

The `check_decrease` function generates the SMT verification condition that proves recursive calls decrease the termination measure. The condition is built from the outermost decreases clause inward.

### Check Decrease Algorithm

Diagram: Check Decrease Lexicographic Ordering
```mermaid
graph LR
    subgraph "Input"
        DecExps["decreases_exps"]
        NumDec["num_decreases"]
    end
    
    subgraph "BaseCase"
        WhenEqual["when_equal"]
    end
    
    subgraph "RecursiveConstruction"
        IterRev["iter_reverse"]
        GetOld["decrease_at_entry"]
        GenCheck["generate_check"]
        Combine["combine_lexicographic"]
    end
    
    DecExps --> IterRev
    NumDec --> WhenEqual
    WhenEqual --> IterRev
    IterRev --> GetOld
    GetOld --> GenCheck
    GenCheck --> Combine
```

**Lexicographic Ordering:** The generated condition checks decreases lexicographically. For decreases `(a, b, c)`:
- Either `a` strictly decreases, OR
- `a` stays equal AND `b` strictly decreases, OR
- `a` and `b` stay equal AND `c` strictly decreases

**Sources:** [source/vir/src/recursion.rs:118-160]()

## Recursive Function Transformation

### Decreases Storage

At function entry, the initial values of decreases expressions are stored in special local variables using `mk_decreases_at_entry`.

Diagram: Decreases Variable Storage
```mermaid
graph TB
    Entry["FunctionEntry"]
    DeclVars["LocalDeclKind::Decreases"]
    AssignVars["StmX::Assign_is_init_true"]
    BodyExec["Execute_body"]
    CheckRecCall["Check_recursive_call"]
    
    Entry --> DeclVars
    DeclVars --> AssignVars
    AssignVars --> BodyExec
    BodyExec --> CheckRecCall
```

**Variable Naming:** Decreases entry variables follow the pattern defined by `decrease_at_entry` [source/vir/src/def.rs:305-308]():
- Format: `"decrease%init" + loop_id + "%" + index`
- Example: `decrease%init0` for the first decreases clause
- Loop decreases include loop_id: `decrease%init42%0` for loop with id 42

**Sources:** [source/vir/src/recursion.rs:249-279](), [source/vir/src/def.rs:305-308]()

### Spec Function Fuel Transformation

Spec functions that are recursive are transformed to use fuel parameters, which control unfolding during SMT reasoning. The transformation is performed by `rewrite_spec_recursive_fun_with_fueled_rec_call`.

Diagram: Fuel Transformation
```mermaid
graph TB
    SpecFunc["SpecFunctionBody"]
    IsFuel["is_recursive_and_has_decrease"]
    Transform["rewrite_spec_recursive_fun_with_fueled_rec_call"]
    
    subgraph "TransformationLogic"
        FindCalls["ExpX::Call"]
        CheckRec["is_recursive_call"]
        AddFuel["CallFun::Recursive_with_fuel"]
    end
    
    SpecFunc --> IsFuel
    IsFuel -->|Yes| Transform
    Transform --> FindCalls
    FindCalls --> CheckRec
    CheckRec --> AddFuel
```

**Fuel Parameter Details:**
- Type: `Air(FUEL_TYPE)` [source/vir/src/recursion.rs:337]()
- Variable name: `FUEL_PARAM` (defined as `"fuel%"` in [source/vir/src/def.rs:127]())
- Used to control how many times the function definition can be unfolded in SMT
- Applied by `rewrite_rec_call_with_fuel_const` to set specific fuel amounts

**Sources:** [source/vir/src/recursion.rs:301-347](), [source/vir/src/recursion.rs:349-359]()

## Termination Checking Workflow

The complete termination checking process for a single function proceeds through several stages coordinated by `check_termination_stm`.

### Full Workflow Diagram

Diagram: Termination Checking Workflow
```mermaid
graph TB
    Start["check_termination_stm"]
    IsRec["fun_is_recursive"]
    
    subgraph "EarlyExits"
        NotRec["Not_recursive"]
        ExecNoCheck["exec_allows_no_decreases_clause"]
    end
    
    subgraph "Validation"
        CheckNoDecreases["decrease_is_empty"]
        ModeCheck["mode_not_exec"]
        ErrorNoDec["Error_missing_decreases_clause"]
    end
    
    subgraph "MainChecking"
        CheckTermFn["check_termination"]
        CreateDecreases["mk_decreases_at_entry"]
        TransformBody["transform_body_insert_checks"]
    end
    
    Start --> IsRec
    IsRec -->|false| NotRec
    IsRec -->|true| CheckNoDecreases
    CheckNoDecreases -->|true and exec| ExecNoCheck
    CheckNoDecreases -->|true| ModeCheck
    ModeCheck -->|not exec| ErrorNoDec
    ModeCheck -->|exec| ExecNoCheck
    CheckNoDecreases -->|false| CheckTermFn
    CheckTermFn --> CreateDecreases
    CreateDecreases --> TransformBody
```

**Key Decision Points:**

1. **Recursion Detection** [source/vir/src/recursion.rs:454-456](): If `fun_is_recursive` returns false, no checking needed
2. **Exec Mode Exception** [source/vir/src/recursion.rs:458-460](): Exec functions with `#[verifier::exec_allows_no_decreases_clause]` skip checking
3. **Missing Decreases Clause** [source/vir/src/recursion.rs:368-378](): Error unless in exec mode with appropriate attribute
4. **Statement Transformation** [source/vir/src/recursion.rs:394-442](): Uses `map_stm_visitor` to find and wrap recursive calls

**Sources:** [source/vir/src/recursion.rs:446-472](), [source/vir/src/recursion.rs:361-443]()

## Integration with Call Graph Analysis

The call graph is built during `GlobalCtx` initialization and used throughout compilation. The graph distinguishes preliminary and final versions to handle trait implementation visibility.

### Call Graph Construction Stages

Diagram: Call Graph Construction Stages
```mermaid
graph TB
    subgraph "Stage1:PreliminaryGraph"
        BuildPrelim["preliminary_call_graph"]
        ComputePrelimSCC["compute_sccs"]
        SortPrelimSCC["sort_sccs"]
    end
    
    subgraph "Stage2:AddMissingEdges"
        IterSCC["for_each_scc"]
        CheckNodes["for_each_node"]
        GetEdges["get_edges_from"]
        FindMethods["find_trait_method_impl"]
        CheckReach["can_reach"]
        AddEdge["add_edge"]
    end
    
    subgraph "Stage3:FinalGraph"
        BuildFinal["func_call_graph"]
        ComputeFinalSCC["compute_sccs"]
        SortFinal["sort_sccs"]
    end
    
    BuildPrelim --> ComputePrelimSCC
    ComputePrelimSCC --> SortPrelimSCC
    SortPrelimSCC --> IterSCC
    IterSCC --> CheckNodes
    CheckNodes --> GetEdges
    GetEdges --> FindMethods
    FindMethods --> CheckReach
    CheckReach --> AddEdge
    AddEdge --> BuildFinal
    BuildFinal --> ComputeFinalSCC
    ComputeFinalSCC --> SortFinal
```

**Trait Implementation Visibility Issue:**

The two-stage approach solves the problem where a trait implementation function needs to be correctly ordered and integrated into the SCC structure [source/vir/src/context.rs:502-554]().

**Sources:** [source/vir/src/context.rs:502-558](), [source/vir/src/recursion.rs:243-247]()

## Error Reporting

When a cycle is detected involving recursive functions without proper decreases clauses, or when trait/datatype cycles occur, detailed error messages are generated showing the cycle path.

### Recursive Function Error Example

When `is_recursive_call` detects a recursive call without a valid decreases clause during `check_termination`, an error is generated with message `"could not prove termination"` [source/vir/src/recursion.rs:400]().

**Sources:** [source/vir/src/recursion.rs:394-442](), [source/vir/src/recursion.rs:311-312]()

## Key Data Structures

### Ctxt Structure

The `Ctxt` struct [source/vir/src/recursion.rs:44-52]() carries context during recursive call analysis:

| Field | Type | Purpose |
|-------|------|---------|
| `recursive_function_name` | `Fun` | Name of the function being checked |
| `num_decreases` | `Option<usize>` | Expected number of decreases clauses (None for spec functions) |
| `scc_rep` | `Node` | Representative node of the SCC in call graph |
| `ctx` | `&Ctx` | Reference to global context |
| `caller_decreases_typs` | `Vec<Typ>` | Types of caller's decreases clauses for compatibility checking |

### Helper Functions Reference

| Function | Purpose | Key Logic |
|----------|---------|-----------|
| `get_callee` | Resolve method calls to concrete functions | Handles trait method resolution [source/vir/src/recursion.rs:67-81]() |
| `is_recursive_call` | Determine if call is recursive | Checks if callee in same SCC [source/vir/src/recursion.rs:83-91]() |
| `fun_is_recursive` | Check if function is in a cycle | Uses `node_is_in_cycle` [source/vir/src/recursion.rs:243-247]() |
| `height_is_int` | Check if type uses integer comparison | Returns true for `TypX::Int` [source/vir/src/recursion.rs:93-98]() |
| `exp_for_decrease` | Validate decreases expression type | Allows int and datatype [source/vir/src/recursion.rs:104-116]() |

**Sources:** [source/vir/src/recursion.rs:44-116](), [source/vir/src/recursion.rs:243-247]()

---

# Page: Trait System and Associated Types

# Trait System and Associated Types

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [source/rust_verify/src/lib.rs](source/rust_verify/src/lib.rs)
- [source/rust_verify/src/rust_to_vir_impl.rs](source/rust_verify/src/rust_to_vir_impl.rs)
- [source/rust_verify/src/rust_to_vir_trait.rs](source/rust_verify/src/rust_to_vir_trait.rs)
- [source/rust_verify/src/trait_check.rs](source/rust_verify/src/trait_check.rs)
- [source/rust_verify/src/trait_check_ast.rs](source/rust_verify/src/trait_check_ast.rs)
- [source/rust_verify/src/trait_check_emit.rs](source/rust_verify/src/trait_check_emit.rs)
- [source/rust_verify/src/trait_conflicts.rs](source/rust_verify/src/trait_conflicts.rs)
- [source/rust_verify_test/tests/assoc_type_impls.rs](source/rust_verify_test/tests/assoc_type_impls.rs)
- [source/rust_verify_test/tests/external_traits.rs](source/rust_verify_test/tests/external_traits.rs)
- [source/rust_verify_test/tests/iterators.rs](source/rust_verify_test/tests/iterators.rs)
- [source/rust_verify_test/tests/loops.rs](source/rust_verify_test/tests/loops.rs)
- [source/rust_verify_test/tests/loops_no_spinoff.rs](source/rust_verify_test/tests/loops_no_spinoff.rs)
- [source/rust_verify_test/tests/traits.rs](source/rust_verify_test/tests/traits.rs)
- [source/rust_verify_test/tests/traits_dyn.rs](source/rust_verify_test/tests/traits_dyn.rs)
- [source/rust_verify_test/tests/traits_modules.rs](source/rust_verify_test/tests/traits_modules.rs)
- [source/rust_verify_test/tests/traits_modules_pub_crate.rs](source/rust_verify_test/tests/traits_modules_pub_crate.rs)
- [source/vir/src/assoc_types_to_air.rs](source/vir/src/assoc_types_to_air.rs)
- [source/vir/src/ast_to_sst_func.rs](source/vir/src/ast_to_sst_func.rs)
- [source/vir/src/recursive_types.rs](source/vir/src/recursive_types.rs)
- [source/vir/src/sst_to_air_func.rs](source/vir/src/sst_to_air_func.rs)
- [source/vir/src/traits.rs](source/vir/src/traits.rs)
- [source/vstd/std_specs/iter.rs](source/vstd/std_specs/iter.rs)

</details>



## Purpose and Scope

This document explains how Verus processes Rust traits and associated types during the translation from Rust to VIR (Verus Intermediate Representation). It covers trait declaration translation, trait method resolution (static vs. dynamic dispatch), associated type handling, trait implementation collection, trait demotion/lowering, and external trait specifications.

For information about how traits are used in verification conditions and SMT encoding, see [AIR Generation and Encoding](#2.4). For details on how trait bounds interact with generic types, see [Function and Type Translation](#2.1.2).

---

## Trait Declaration Translation

When Verus encounters a trait declaration in Rust code, it translates it into a VIR `Trait` structure that preserves verification-relevant information while abstracting away implementation details.

### Translation Process

```mermaid
graph TD
    RustTrait[""Rust Trait Declaration (rustc_hir::Item)""] --> TranslateTrait[""translate_trait() source/rust_verify/src/rust_to_vir_trait.rs""]
    TranslateTrait --> CheckGenerics[""check_generics_bounds_with_polarity() Extract type parameters""]
    TranslateTrait --> ProcessItems[""Process Trait Items (methods, assoc types)""]
    ProcessItems --> CheckItemFn[""check_item_fn() For each method""]
    ProcessItems --> TranslateAssoc[""Process Associated Types (assoc_typs, bounds)""]
    CheckGenerics --> VIRTrait[""VIR Trait (TraitX)""]
    CheckItemFn --> VIRTrait
    TranslateAssoc --> VIRTrait
```
Sources: [source/rust_verify/src/rust_to_vir_trait.rs:117-498]()

The core translation function `translate_trait` performs these steps:
1. **Extract Generics**: Calls `check_generics_bounds_with_polarity` to extract type parameters and trait bounds [source/rust_verify/src/rust_to_vir_trait.rs:135-147]().
2. **Process Trait Items**: Iterates through trait methods and associated types [source/rust_verify/src/rust_to_vir_trait.rs:216-459]().
3. **Translate Methods**: Each trait method becomes a `Function` with `FunctionKind::TraitMethodDecl` [source/rust_verify/src/rust_to_vir_trait.rs:306-346]().
4. **Collect Associated Types**: Extracts associated type names and their bounds [source/rust_verify/src/rust_to_vir_trait.rs:387-402]().

### VIR Trait Structure

| Field | Type | Purpose |
|-------|------|---------|
| `name` | `Path` | Fully qualified trait path |
| `proxy` | `Option<Path>` | For external trait specifications |
| `visibility` | `Visibility` | Public/private visibility |
| `methods` | `Arc<Vec<Fun>>` | Trait method signatures |
| `assoc_typs` | `Arc<Vec<Ident>>` | Associated type names |
| `typ_params` | Type parameters | Generic parameters |
| `typ_bounds` | Bounds | Trait bounds on generics |
| `assoc_typs_bounds` | Bounds | Bounds on associated types |
| `is_unsafe` | `bool` | Whether trait is unsafe |

Sources: [source/rust_verify/src/rust_to_vir_trait.rs:480-495]()

---

## Trait Method Resolution

When Verus encounters a trait method call, it must determine whether the call can be statically resolved to a concrete implementation or must be handled as dynamic dispatch.

### Resolution Algorithm

```mermaid
graph TD
    MethodCall[""Trait Method Call (ExprKind::Call)""] --> ComputeTargetKind[""Compute CallTargetKind source/rust_verify/src/fn_call_to_vir.rs""]
    ComputeTargetKind --> CheckTraitAssoc[""Is trait_of_assoc(f)?""]
    CheckTraitAssoc -->|No| StaticKind[""CallTargetKind::Static (non-trait function)""]
    CheckTraitAssoc -->|Yes| ResolveTrait[""resolve_trait_item() source/rust_verify/src/resolve_traits.rs""]
    
    ResolveTrait -->|Resolved::FromImpl| DynamicResolved[""CallTargetKind::DynamicResolved (concrete impl found)""]
    ResolveTrait -->|Resolved::FromTrait| DynamicResolved
    ResolveTrait -->|Unresolved| DynamicKind[""CallTargetKind::Dynamic (generic parameter)""]
    ResolveTrait -->|Builtin::Object| DynamicKind
    
    StaticKind --> RecordCall[""record_call() Track for lifetime analysis""]
    DynamicKind --> RecordCall
    DynamicResolved --> RecordCall
    RecordCall --> MkVirArgs[""mk_vir_args() Translate arguments""]
    MkVirArgs --> GenCallTarget[""CallTarget::Fun (target_kind, name, typ_args, impl_paths)""]
```
Sources: [source/rust_verify/src/fn_call_to_vir.rs:182-322]()

### Target Kind Determination

The `target_kind` field in `CallTarget::Fun` determines how the call is encoded:
* **Static (`CallTargetKind::Static`)**: Used for non-trait functions [source/rust_verify/src/fn_call_to_vir.rs:217-218]().
* **Dynamic (`CallTargetKind::Dynamic`)**: Used when resolution fails, typically for generic parameters [source/rust_verify/src/fn_call_to_vir.rs:295-303]().
* **DynamicResolved (`CallTargetKind::DynamicResolved`)**: Used when a concrete implementation is found [source/rust_verify/src/fn_call_to_vir.rs:223-290]().
  * Contains `resolved: Fun` — the concrete function path.
  * Contains `typs: Typs` — type arguments.
  * Contains `impl_paths: Vec<ImplPath>` — trait impl paths for verification.
  * Contains `is_trait_default: bool` — whether it's a default implementation.

---

## Associated Type Handling

Associated types in trait implementations are translated to VIR `AssocTypeImpl` structures that connect trait declarations with concrete type instantiations.

### Associated Type Translation

```mermaid
graph TD
    ImplBlock[""Impl Block (rustc_hir::Impl)""] --> TraitImplVir[""trait_impl_to_vir() Create TraitImpl""]
    TraitImplVir --> IterateItems[""Iterate impl items""]
    IterateItems --> CheckAssocKind[""AssocKind::Type?""]
    CheckAssocKind -->|Yes| TranslateAssoc[""translate_assoc_type() source/rust_verify/src/rust_to_vir_impl.rs""]
    CheckAssocKind -->|No| IterateItems
    
    TranslateAssoc --> GetImplItem[""Get impl_item_id type""]
    GetImplItem --> MidTyToVir[""mid_ty_to_vir() Convert to VIR Typ""]
    TranslateAssoc --> GetBounds[""Get associated type bounds from trait declaration""]
    GetBounds --> ResolveImplPaths[""Resolve impl_paths for trait bounds""]
    MidTyToVir --> AssocTypeImpl[""AssocTypeImplX (name, impl_path, typ, impl_paths)""]
    ResolveImplPaths --> AssocTypeImpl
```
Sources: [source/rust_verify/src/rust_to_vir_impl.rs:151-227]()

### AssocTypeImpl Structure

The `AssocTypeImplX` structure captures:

| Field | Purpose |
|-------|---------|
| `name` | Associated type identifier (e.g., `"Item"`) |
| `impl_path` | Path to the trait impl block |
| `typ_params` | Type parameters from the impl |
| `typ_bounds` | Generic bounds from the impl |
| `trait_path` | Path to the trait being implemented |
| `trait_typ_args` | Type arguments for the trait (includes `Self`) |
| `typ` | The concrete type assigned to the associated type |
| `impl_paths` | Trait implementations required by bounds |

Sources: [source/rust_verify/src/rust_to_vir_impl.rs:216-225]()

---

## Trait Implementation Collection

Verus collects trait implementations from both the current crate and imported crates to enable verification of trait method calls and trait bounds.

### Collection Architecture

```mermaid
graph TD
    TranslateImpl[""translate_impl() Process local impl blocks""] --> VIRTraitImpls[""krate.trait_impls""]
    CollectExternal[""collect_external_trait_impls() Import external impls""] --> BuildTraitSet[""Build all_trait_ids From imported + local traits""]
    BuildTraitSet --> IterateImpls[""For each trait_id: tcx.all_impls(trait_id)""]
    IterateImpls --> FilterImpls[""Filter implementations""]
    FilterImpls --> TraitImplToVir[""trait_impl_to_vir() Create TraitImpl""]
    TraitImplToVir --> TranslateAssocTypes[""translate_assoc_type() For each assoc type""]
    TraitImplToVir --> VIRTraitImpls
    TranslateAssocTypes --> VIRAssocImpls[""krate.assoc_type_impls""]
```
Sources: [source/rust_verify/src/rust_to_vir_impl.rs:229-405](), [source/rust_verify/src/rust_to_vir_impl.rs:564-811]()

### Local Implementation Translation

For impl blocks in the current crate, `translate_impl` processes each implementation [source/rust_verify/src/rust_to_vir_impl.rs:229-405]():
1. **Trait Impl Creation**: Calls `trait_impl_to_vir` to create the `TraitImpl` structure [source/rust_verify/src/rust_to_vir_impl.rs:342-358]().
2. **Item Translation**: For each item in the impl block:
   - **Methods**: Use `check_item_fn` with `FunctionKind::TraitMethodImpl` [source/rust_verify/src/rust_to_vir_impl.rs:454-478]().
   - **Associated Types**: Use `translate_assoc_type` [source/rust_verify/src/rust_to_vir_impl.rs:495-507]().
   - **Associated Constants**: Translate as trait method impls [source/rust_verify/src/rust_to_vir_impl.rs:535-554]().
3. **Special Handling**: Negative impls (e.g., `!Send`) are currently filtered out or ignored [source/rust_verify/src/rust_to_vir_impl.rs:81-101]().

---

## Trait Demotion and Normalization

In VIR processing, `demote_one_expr` handles rewriting calls to reflect whether traits are internal or external, or if traits require demotion to static calls or dynamic calls depending on whether they belong to known set of traits or extension traits [source/vir/src/traits.rs:23-190]().

Sources: [source/vir/src/traits.rs:23-190]()

---

## External Trait Specifications

Verus provides mechanisms to specify verification properties for traits defined in external (non-Verus) crates, enabling verification of code that uses standard library traits (such as `Iterator` in `vstd::std_specs::iter`) [source/vstd/std_specs/iter.rs:10-54]().

### External Trait Specification Mechanism

```mermaid
graph TD
    ProxyTrait[""Proxy Trait Declaration #[verifier::external_trait_specification]""] --> TypeBound[""Associated Type with Bound type ExternalTraitFor: ExternalTrait""]
    TypeBound --> ExtractBound[""external_trait_specification_of() Extract trait reference""]
    ExtractBound --> ProcessItems[""Process Trait Items""]
    ProcessItems --> MapToExternal[""Map proxy methods to external trait methods""]
    ProcessItems --> ValidateBounds[""Validate proxy bounds match external bounds""]
    ValidateBounds --> VIRTrait[""VIR Trait (name = external_trait_path, proxy = Some(proxy_path))""]
```
Sources: [source/rust_verify/src/rust_to_vir_trait.rs:68-115](), [source/rust_verify/src/rust_to_vir_trait.rs:152-214]()

### External Trait Extensions

External trait extensions allow adding spec-mode methods to external traits using a separate trait [source/rust_verify/src/rust_to_vir_trait.rs:154-161](), [source/vstd/std_specs/iter.rs:11]():
```rust
#[verifier::external_trait_specification]
#[verifier::external_trait_extension(IteratorSpec via IteratorSpecImpl)]
pub trait ExIterator { ... }
```
This maps implementation paths via `external_trait_extension_impl_map` [source/rust_verify/src/rust_to_vir_impl.rs:41-44]().

Sources: [source/rust_verify/src/rust_to_vir_impl.rs:41-44](), [source/rust_verify/src/rust_to_vir_trait.rs:154-161](), [source/vstd/std_specs/iter.rs:10-12]()

---

## Built-in Marker Traits

Verus defines several marker traits that have special meaning during verification.

### Marker Trait Hierarchy

```mermaid
graph TD
    VerusItem[""VerusItem enum""] --> MarkerItem[""VerusItem::Marker(MarkerItem)""]
    VerusItem --> BuiltinTraitItem[""VerusItem::BuiltinTrait(BuiltinTraitItem)""]
    MarkerItem --> Structural[""MarkerItem::Structural""]
    BuiltinTraitItem --> Integer[""BuiltinTraitItem::Integer""]
    BuiltinTraitItem --> Chainable[""BuiltinTraitItem::Chainable""]
    BuiltinTraitItem --> Sealed[""BuiltinTraitItem::Sealed""]
```
Sources: [source/rust_verify/src/verus_items.rs:333-353](), [source/rust_verify/src/verus_items.rs:612-623]()

---

# Page: Proof by Computation and Error Expansion

# Proof by Computation and Error Expansion

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/integer_ring/circular_by_d.rs](examples/integer_ring/circular_by_d.rs)
- [examples/integer_ring/integer_ring.rs](examples/integer_ring/integer_ring.rs)
- [examples/integer_ring/integer_ring_bound_check.rs](examples/integer_ring/integer_ring_bound_check.rs)
- [source/docs/guide/src/assert_by.md](source/docs/guide/src/assert_by.md)
- [source/docs/guide/src/assert_by_compute.md](source/docs/guide/src/assert_by_compute.md)
- [source/docs/guide/src/complex_ownership.md](source/docs/guide/src/complex_ownership.md)
- [source/docs/guide/src/concurrency.md](source/docs/guide/src/concurrency.md)
- [source/docs/guide/src/higher-order-fns.md](source/docs/guide/src/higher-order-fns.md)
- [source/docs/guide/src/memory-safety.md](source/docs/guide/src/memory-safety.md)
- [source/docs/guide/src/pointers.md](source/docs/guide/src/pointers.md)
- [source/docs/guide/src/reference-attributes.md](source/docs/guide/src/reference-attributes.md)
- [source/rust_verify/src/commands.rs](source/rust_verify/src/commands.rs)
- [source/rust_verify/src/expand_errors_driver.rs](source/rust_verify/src/expand_errors_driver.rs)
- [source/rust_verify_test/tests/assert_by_compute.rs](source/rust_verify_test/tests/assert_by_compute.rs)
- [source/rust_verify_test/tests/expand_errors.rs](source/rust_verify_test/tests/expand_errors.rs)
- [source/rust_verify_test/tests/proph.rs](source/rust_verify_test/tests/proph.rs)
- [source/rust_verify_test/tests/seqs.rs](source/rust_verify_test/tests/seqs.rs)
- [source/rust_verify_test/tests/summer_school.rs](source/rust_verify_test/tests/summer_school.rs)
- [source/vir/src/expand_errors.rs](source/vir/src/expand_errors.rs)
- [source/vstd/compute.rs](source/vstd/compute.rs)
- [source/vstd/proph.rs](source/vstd/proph.rs)

</details>



## Purpose and Scope
This document details Verus's mechanisms for **Proof by Computation** (`assert_by_compute`), which allows developers to evaluate expressions symbolically or concretely using an internal interpreter, and **Error Expansion Diagnostics** (`--expand-errors`), which recursively unfolds definitions and breaks down complex logical propositions to pinpoint the exact source of verification failures. Additionally, it covers **Recommends Checking**, which ensures that function preconditions and safety conditions (like array bounds) are met during verification.

---

## 1. Symbolic Interpreter (`assert_by_compute`)

The symbolic interpreter enables developers to prove properties by direct evaluation rather than relying entirely on SMT solver heuristics (such as Z3 quantifier instantiation or fuel limits). Verus supports two modes for computation-based assertions: `assert(e) by (compute)` and `assert(e) by (compute_only)` [source/docs/guide/src/assert_by_compute.md:18-47]().

### Prover Modes and Semantics
- **`assert(e) by (compute)`**: The interpreter reduces the expression `e` as far as possible. Verus then asserts whatever remains after simplification and *assumes* the original expression `e` in the SMT context [source/docs/guide/src/assert_by_compute.md:31-40](). This allows the SMT solver to complete partial reductions or use the original expression for subsequent trigger instantiations.
- **`assert(e) by (compute_only)`**: The interpreter must reduce the expression entirely down to `true`. If any residual symbolic or unreduced term remains, verification fails. This ensures proof stability independent of SMT heuristics [source/docs/guide/src/assert_by_compute.md:44-50]().

Because the interpreter evaluates expressions in isolation from surrounding environment context (such as outer `let` bindings or external variable assumptions), variables must either be concrete or bound within the asserted expression [source/docs/guide/src/assert_by_compute.md:51-66]().

### Memoization and Ranges
To prevent redundant evaluations of recursive functions, functions can be annotated with `#[verifier::memoize]`, which caches computation results across identical argument values [source/docs/guide/src/assert_by_compute.md:100-106]() [source/docs/guide/src/reference-attributes.md:144-149](). Furthermore, the standard library provides range-checking support via the `RangeAll` trait (`all_spec`), enabling efficient evaluation over integer ranges [source/docs/guide/src/assert_by_compute.md:75-84]() [source/vstd/compute.rs:7-11]().

```mermaid
graph TD
    UserCode["UserCode: assert(pow(2, 8) == 256) by (compute)"] --> Parser["vir::ast::Exp"]
    Parser --> Interpreter["Interpreter Evaluation"]
    Interpreter --> Decision{"Mode?"}
    Decision -- "compute" --> Hybrid["Assert Simplified & Assume Original"]
    Decision -- "compute_only" --> Strict["Assert Only if Reduced to True"]
    Hybrid --> SMT["air::ast::Command / Z3"]
    Strict --> SMT

    sub:Sources["Sources: source/docs/guide/src/assert_by_compute.md:18-50, source/vstd/compute.rs:7-27"]
```
*Figure 1: Code Entity Space for Proof by Computation evaluation pipeline.*

Sources: `source/docs/guide/src/assert_by_compute.md:1-121`, `source/vstd/compute.rs:1-40`, `source/rust_verify_test/tests/assert_by_compute.rs:1-49`

---

## 2. Error Expansion Diagnostics (`--expand-errors`)

When a complex query fails during verification, `--expand-errors` invokes a diagnostic driver (`ExpandErrorsDriver`) that systematically breaks down the failing assertion into sub-assertions, unfolding function definitions, split equalities, and quantified formulas [source/rust_verify/src/expand_errors_driver.rs:26-68]().

### Data Structures and the Expansion Tree
The breakdown of an assertion is represented by an `ExpansionTree`, which tracks introductions (like `UnfoldFunctionDef`, `SplitEquality`, or `Let`) and leaves corresponding to individual `AssertId` items [source/vir/src/expand_errors.rs:28-48]().

```rust
// Core expansion tree representation in vir::expand_errors
pub enum ExpansionTree {
    Branch(Vec<ExpansionTree>),
    Intro(Introduction, Box<ExpansionTree>),
    Leaf(AssertId, Exp, CanExpandFurther),
}
```

The `ExpandErrorsDriver` maintains a queue of sub-queries, bounds failures using `MAX_FAILURES` and `MAX_DEPTH` constants, and records results (`ExpandErrorsResult::Fail`, `Pass`, `Timeout`, `PresumedFail`) to present a hierarchical failure tree to the user [source/rust_verify/src/expand_errors_driver.rs:11-105]().

```mermaid
graph TD
    FailQuery["Query Failure: Base AssertId"] --> Driver["ExpandErrorsDriver::new"]
    Driver --> Context["vir::expand_errors::get_expansion_ctx"]
    Context --> ExpTree["vir::expand_errors::do_expansion"]
    ExpTree --> TreeStruct["ExpansionTree: Branch / Intro / Leaf"]
    TreeStruct --> SubQueries["Iterative Sub-Query Generation & Reporting"]

    sub:Sources["Sources: source/rust_verify/src/expand_errors_driver.rs:68-187, source/vir/src/expand_errors.rs:28-196"]
```
*Figure 2: Code Entity Space for Error Expansion diagnostic execution.*

Sources: `source/vir/src/expand_errors.rs:1-201`, `source/rust_verify/src/expand_errors_driver.rs:1-195`, `source/rust_verify_test/tests/expand_errors.rs:1-58`

---

## 3. Recommends Checking and Followup Queries

Verus uses specialized query styles to verify API safety and preconditions, known as **Recommends Checking**. When functions or expressions contain potential runtime safety violations (such as division by zero, out-of-bounds indexing, or unmet function `requires` clauses), Verus generates dedicated recommends checking queries [source/rust_verify/src/commands.rs:23-39]().

### Query Styles and Context Ops
The verification orchestration pipeline defines several `Style` variants within `QueryOp` to handle secondary checks and error follow-ups [source/rust_verify/src/commands.rs:23-39]():

| Style / QueryOp Enum | Code Entity / Role | Description |
| :--- | :--- | :--- |
| `Style::Normal` | `QueryOp::Body(Style::Normal)` | Standard proof or execution body verification. |
| `Style::RecommendsChecked` | `QueryOp::Body(Style::RecommendsChecked)` | Verifies that all sub-expressions satisfy their recommends conditions. |
| `Style::RecommendsFollowupFromError` | `QueryOp::Body(Style::RecommendsFollowupFromError)` | Follow-up query triggered when a recommends violation is suspected. |
| `Style::CheckApiSafety` | `QueryOp::Body(Style::CheckApiSafety)` | Validates safe API boundaries and internal invariants. |

These query styles are scheduled by `OpGenerator` during SCC (Strongly Connected Component) processing, ensuring that axioms, trait implementations, and function specifications are introduced in correct dependency order [source/rust_verify/src/commands.rs:66-177]().

Sources: `source/rust_verify/src/commands.rs:1-186`, `source/vir/src/expand_errors.rs:1-201`

---

# Page: Language Features

# Language Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [source/rust_verify/src/external.rs](source/rust_verify/src/external.rs)
- [source/rust_verify_test/tests/consts.rs](source/rust_verify_test/tests/consts.rs)
- [source/rust_verify_test/tests/exec_closures.rs](source/rust_verify_test/tests/exec_closures.rs)
- [source/rust_verify_test/tests/modes.rs](source/rust_verify_test/tests/modes.rs)
- [source/rust_verify_test/tests/mut_refs_modes.rs](source/rust_verify_test/tests/mut_refs_modes.rs)

</details>



## Purpose and Scope

This page provides a high-level overview of Verus-specific language features and their verification semantics. Verus extends Rust with constructs designed for formal verification while maintaining compatibility with the Rust type system and execution model. 

As a **PARENT** page, this document outlines core feature categories and links to detailed child pages. For deep technical descriptions, AST definitions, and translation algorithms, consult the respective child pages.

**Verus Feature Overview:**
- **[Three-Mode System (Spec/Proof/Exec)](#5.1)**: Computation modes (`spec`, `proof`, `exec`), mode checking, external item declarations, and ghost code erasure [source/rust_verify_test/tests/modes.rs:1-43]().
- **[Algebraic Data Types and Datatypes](#5.2)**: Struct and enum translations, datatype well-foundedness, type invariants, and recursive type handling [source/rust_verify_test/tests/modes.rs:26-43]().
- **[Builtin Types and Verus Items](#5.3)**: `Ghost`, `Tracked`, specification clauses (`requires`, `ensures`), arithmetic types (`int`, `nat`), and special constructs [source/rust_verify_test/tests/consts.rs:26-41]().
- **[Loop Verification](#5.4)**: Loop invariants, `loop_isolation`, termination measures (`decreases`), and break handling [source/rust_verify_test/tests/exec_closures.rs:126-141]().

Sources: [source/rust_verify_test/tests/modes.rs:1-43](), [source/rust_verify_test/tests/consts.rs:26-41](), [source/rust_verify_test/tests/exec_closures.rs:126-141]()

---

## 5.1 Three-Mode System (Spec/Proof/Exec)

Verus classifies every expression, function, and variable into one of three **modes**:
1. **Spec Mode**: Pure mathematical logic used strictly for specifications (`spec fn`, `Ghost<T>`). Erased during compilation.
2. **Proof Mode**: Logical reasoning and proof steps (`proof fn`, `Tracked<T>`). Used to establish correctness obligations; erased during compilation.
3. **Exec Mode**: Executable Rust code that runs at runtime (`fn`). Subject to standard Rust compilation and execution.

Mode checking enforces strict isolation: executable code cannot read spec-mode local variables directly without unwrapping `Ghost` or `Tracked` containers, and spec expressions cannot have side effects [source/rust_verify_test/tests/mut_refs_modes.rs:26-43](). The verifier also categorizes crate items as verus-aware or external via source traversal [source/rust_verify/src/external.rs:1-37]().

**Diagram: Mode System Mapping to Code Entities**

```mermaid
graph TB
    subgraph NaturalLanguage["Concept Space"]
        SpecConcept["Pure Specifications"]
        ProofConcept["Logical Deduction"]
        ExecConcept["Runtime Execution"]
    end

    subgraph CodeSpace["Code Entity Space"]
        SpecEntity["spec fn / Ghost<T><br/>(modes.rs)"]
        ProofEntity["proof fn / Tracked<T><br/>(mut_refs_modes.rs)"]
        ExecEntity["fn / exec code<br/>(exec_closures.rs)"]
    end

    SpecConcept --> SpecEntity
    ProofConcept --> ProofEntity
    ExecConcept --> ExecEntity
```

For details, see [Three-Mode System (Spec/Proof/Exec)](#5.1).

Sources: [source/rust_verify_test/tests/mut_refs_modes.rs:26-43](), [source/rust_verify/src/external.rs:1-37]()

---

## 5.2 Algebraic Data Types and Datatypes

Verus supports verifying standard Rust structs and enums, enriching them with verification capabilities such as type invariants, ghost fields, and recursive definitions. Datatypes can hold `Ghost<T>` or `Tracked<T>` fields to carry specification state or resource permissions alongside runtime data [source/rust_verify_test/tests/modes.rs:26-43]().

The verification pipeline checks datatype well-foundedness to ensure recursive structures terminate or are well-scoped in pure logic, preventing paradoxes in the SMT solver.

**Diagram: Datatype Layout in Code**

```mermaid
graph TB
    subgraph DatatypeTypes["Datatype Categories"]
        Struct["Struct with Ghost/Tracked Fields<br/>(modes.rs:28)"]
        Enum["Enum / Datatype Variants<br/>(consts.rs:8)"]
    end

    subgraph VerificationSemantics["Verification Handling"]
        WellFounded["Well-foundedness Check"]
        Invariants["Type Invariants"]
    end

    Struct --> WellFounded
    Enum --> Invariants
```

For details, see [Algebraic Data Types and Datatypes](#5.2).

Sources: [source/rust_verify_test/tests/modes.rs:26-43](), [source/rust_verify_test/tests/consts.rs:8-14]()

---

## 5.3 Builtin Types and Verus Items

To interface specification logic with executable code, Verus provides container types like `Ghost<T>` and `Tracked<T>` [source/rust_verify_test/tests/modes.rs:26-43](). Function contracts are specified using builtin annotation blocks such as `requires` (preconditions) and `ensures` (postconditions) [source/rust_verify_test/tests/exec_closures.rs:13-26]().

Additionally, Verus extends primitive types with arbitrary-precision mathematical integers (`int`), natural numbers (`nat`), and specification constants (`spec const`) [source/rust_verify_test/tests/consts.rs:26-41]().

**Diagram: Verus Builtin Items and Attributes**

```mermaid
graph TB
    subgraph BuiltinFeatures["Verus Builtin Constructs"]
        Wrappers["Ghost<T> / Tracked<T><br/>(modes.rs)"]
        Contracts["requires / ensures<br/>(exec_closures.rs)"]
        Constants["spec const / exec const<br/>(consts.rs)"]
    end

    subgraph VerificationEngine["Verification Pipeline"]
        SMTSolver["SMT Translation & Solver"]
    end

    Wrappers --> SMTSolver
    Contracts --> SMTSolver
    Constants --> SMTSolver
```

For details, see [Builtin Types and Verus Items](#5.3).

Sources: [source/rust_verify_test/tests/modes.rs:26-43](), [source/rust_verify_test/tests/exec_closures.rs:13-26](), [source/rust_verify_test/tests/consts.rs:26-41]()

---

## 5.4 Loop Verification

Loops in Verus require explicit inductive loop invariants to prove safety and functional correctness properties across iterations. Verus supports loop invariants via dedicated verification syntax, alongside `decreases` clauses to guarantee loop termination [source/rust_verify_test/tests/exec_closures.rs:126-141]().

The verification engine isolates loop bodies when requested via attributes (`loop_isolation`), checking that invariants hold initially, are preserved by arbitrary iterations, and establish the post-loop properties upon exit.

**Diagram: Loop Verification Flow**

```mermaid
graph TB
    subgraph LoopConstructs["Loop Constructs in Code"]
        LoopBody["loop { ... }<br/>(exec_closures.rs:134)"]
        Invariants["Loop Invariants & Decreases"]
    end

    subgraph VerificationSteps["Verification Semantics"]
        BaseCase["Base Case (Pre-loop)"]
        InductiveStep["Inductive Step (Preservation)"]
        Termination["Termination Check"]
    end

    LoopBody --> Invariants
    Invariants --> BaseCase
    Invariants --> InductiveStep
    Invariants --> Termination
```

For details, see [Loop Verification](#5.4).

Sources: [source/rust_verify_test/tests/exec_closures.rs:126-141]()

---

# Page: Three-Mode System (Spec/Proof/Exec)

# Three-Mode System (Spec/Proof/Exec)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/guide/exec_attr.rs](examples/guide/exec_attr.rs)
- [source/builtin/src/lib.rs](source/builtin/src/lib.rs)
- [source/docs/guide/src/contributed.md](source/docs/guide/src/contributed.md)
- [source/docs/guide/src/exec_attr.md](source/docs/guide/src/exec_attr.md)
- [source/docs/guide/src/exec_to_spec.md](source/docs/guide/src/exec_to_spec.md)
- [source/docs/guide/src/ghost_vs_exec.md](source/docs/guide/src/ghost_vs_exec.md)
- [source/rust_verify/src/context.rs](source/rust_verify/src/context.rs)
- [source/rust_verify/src/erase.rs](source/rust_verify/src/erase.rs)
- [source/rust_verify/src/external.rs](source/rust_verify/src/external.rs)
- [source/rust_verify/src/fn_call_to_vir.rs](source/rust_verify/src/fn_call_to_vir.rs)
- [source/rust_verify/src/verus_items.rs](source/rust_verify/src/verus_items.rs)
- [source/rust_verify_test/tests/consts.rs](source/rust_verify_test/tests/consts.rs)
- [source/rust_verify_test/tests/exec_closures.rs](source/rust_verify_test/tests/exec_closures.rs)
- [source/rust_verify_test/tests/modes.rs](source/rust_verify_test/tests/modes.rs)
- [source/rust_verify_test/tests/mut_refs_modes.rs](source/rust_verify_test/tests/mut_refs_modes.rs)

</details>



## Purpose and Scope

Verus's three-mode system distinguishes between three kinds of code:
- **Spec mode**: Pure, mathematical specifications (e.g., `spec fn`, function preconditions/postconditions)
- **Proof mode**: Ghost code that proves specifications (e.g., `proof fn`, proof blocks)
- **Exec mode**: Executable Rust code that compiles to the final binary (e.g., regular `fn`)

The mode system achieves **zero-overhead verification**: spec and proof code are completely erased after verification, leaving only exec code in the compiled binary. This erasure is sound because mode checking enforces that exec code never depends on ghost (spec/proof) values at runtime.

**Key Design Goals**:
1. **Zero Runtime Cost**: Ghost code imposes no performance penalty
2. **Type Safety**: Prevent exec code from depending on erased ghost values
3. **Expressiveness**: Allow rich specifications and proofs without exec overhead

The mode checker validates mode constraints during VIR processing, and the erasure pass (`source/rust_verify/src/erase.rs` [source/rust_verify/src/erase.rs:1-21]()) removes ghost code before Rust compilation.

Sources: [source/rust_verify/src/erase.rs:1-21](), [source/builtin/src/lib.rs:1-30]()

## Mode Definitions and Hierarchy

Verus defines three modes (represented by the `Mode` enum in VIR) that form a hierarchy, determining what code can call what and whether code is compiled or erased:

**Diagram: Mode Lattice and Compilation Mapping**
```mermaid
graph TB
    subgraph "Mode Lattice"
        Spec["Mode::Spec<br/>source/vir/src/ast.rs"]
        Proof["Mode::Proof<br/>source/vir/src/ast.rs"]
        Exec["Mode::Exec<br/>source/vir/src/ast.rs"]
    end
    
    subgraph "Partial Order"
        Exec2["Exec"] -->|"mode_le"| Proof2["Proof"]
        Proof2 -->|"mode_le"| Spec2["Spec"]
    end
    
    subgraph "Compilation Mapping"
        ExecCode["Exec Code"] -->|"Compiled"| Binary["Final Binary"]
        ProofCode["Proof Code"] -.->|"Erasure"| Binary
        SpecCode["Spec Code"] -.->|"Erasure"| Binary
    end
```
Sources: [source/rust_verify/src/erase.rs:146-157]()

**Mode Hierarchy Properties**:

| Mode | Enum Variant | Compiled? | Purpose | Can Call | Restrictions | Example |
|------|-------------|-----------|---------|----------|--------------|---------|
| `Exec` | `Mode::Exec` | Yes | Executable code in final binary | Exec only | Full Rust semantics, must terminate | `fn foo(x: u32) -> u32` |
| `Proof` | `Mode::Proof` | No (Ghost) | Proof code that proves specs | Exec, Proof | May not terminate, erased | `proof fn lemma(x: int)` |
| `Spec` | `Mode::Spec` | No (Ghost) | Pure mathematical specs | Exec, Proof, Spec | Pure/immutable, erased | `spec fn abs(x: int) -> int` |

Sources: [source/rust_verify/src/erase.rs:146-157]()

## Mode Lattice Operations

The mode system implements lattice operations for computing least upper bounds (`mode_join`) and greatest lower bounds (`mode_meet`), alongside partial ordering checks (`mode_le`).

**Diagram: Lattice Operators Implementation**
```mermaid
graph TB
    subgraph "Code Entity Space"
        JoinFn["mode_join<br/>source/vir/src/modes.rs"]
        MeetFn["mode_meet<br/>source/vir/src/modes.rs"]
        LeFn["mode_le<br/>source/vir/src/modes.rs"]
    end
    
    subgraph "Lattice Behavior"
        JoinFn -->|"LUB"| SpecResult["Spec"]
        MeetFn -->|"GLB"| ExecResult["Exec"]
        LeFn -->|"Ordering"| BoolResult["bool"]
    end
```
Sources: [source/rust_verify/src/erase.rs:146-157]()

## Function Mode Declaration

Functions are declared with explicit modes that determine their compilation and usage. The mode affects the entire function signature including parameters and return type.

**Function Mode Examples**:
```rust
// Spec function - pure specification (immutable, mathematical)
spec fn abs(x: int) -> int {
    if x < 0 { -x } else { x }
}

// Proof function - ghost code for proofs (may not terminate)
proof fn lemma_abs_nonnegative(x: int)
    ensures abs(x) >= 0
{
}

// Exec function - compiled code (must use concrete types)
fn add_one(x: u32) -> u32
    requires x < u32::MAX
    ensures result == x + 1
{
    x + 1
}
```
Sources: [source/builtin/src/lib.rs:25-36](), [source/rust_verify_test/tests/consts.rs:27-31]()

## Type-Level Mode Wrappers

Verus provides `Ghost<T>` and `Tracked<T>` wrapper types to hold ghost values in exec contexts.

- **`Ghost<T>`**: Holds spec-mode data in exec contexts [source/rust_verify_test/tests/modes.rs:28-42]().
- **`Tracked<T>`**: Holds proof-mode data (such as linear permission tokens) in exec contexts [source/rust_verify_test/tests/mut_refs_modes.rs:16-23]().

Sources: [source/rust_verify_test/tests/modes.rs:28-42](), [source/rust_verify_test/tests/mut_refs_modes.rs:16-23]()

## Mode Coercion System

Values can be coerced between modes following the hierarchy via constructors (`Ghost(...)`, `Tracked(...)`) and field accessors (`.view()`, `.get()`, `.borrow_mut()`) [source/rust_verify/src/erase.rs:30-41]().

Sources: [source/rust_verify/src/erase.rs:30-41]()

## Mode Checking Architecture

Mode checking ensures type safety and prevents exec code from depending on ghost code. The mode checker processes VIR AST structures, validating variable usages and call targets against declared modes (`BodyCtxt` in [source/rust_verify/src/context.rs:65-95]()).

**Diagram: Mode Checking Architecture**
```mermaid
graph TB
    subgraph "Code Entity Space"
        ContextStruct["BodyCtxt<br/>source/rust_verify/src/context.rs"]
        FnCallToVir["fn_call_to_vir<br/>source/rust_verify/src/fn_call_to_vir.rs"]
        ErasureInfoStruct["ErasureInfo<br/>source/rust_verify/src/context.rs"]
    end
    
    subgraph "Verification Flow"
        ContextStruct -->|"inspects mode"| FnCallToVir
        FnCallToVir -->|"records info"| ErasureInfoStruct
    end
```
Sources: [source/rust_verify/src/context.rs:65-95](), [source/rust_verify/src/fn_call_to_vir.rs:45-53]()

## Ghost Blocks and Context

Verus supports syntactic ghost blocks (`proof { ... }` or `ghost { ... }`) that allow ghost code within exec functions [examples/guide/exec_attr.rs:35-47](). Inside these blocks, the verifier permits proof-mode operations and spec calls that would otherwise be rejected in exec code.

Sources: [examples/guide/exec_attr.rs:35-47]()

## Erasure Process

Ghost code (Spec and Proof modes) is erased after verification, achieving zero runtime overhead [source/rust_verify/src/erase.rs:44-70](). The `ErasureHints` and `ErasureInfo` structures map source HIR and VIR nodes to their respective erasure categories (`ResolvedCall::SpecPure`, `ResolvedCall::MiscCall`, etc.) [source/rust_verify/src/erase.rs:44-70]().

Sources: [source/rust_verify/src/erase.rs:44-70](), [source/rust_verify/src/context.rs:19-33]()

## Special Mode Checking Cases

### External Items and Bodies
Functions and items marked with `#[verifier::external_body]` or `#[verifier::external]` are handled specially during translation and mode checking (`CrateItems` in [source/rust_verify/src/external.rs:56-62]()). External bodies bypass detailed method body verification while retaining signature specifications.

Sources: [source/rust_verify/src/external.rs:56-62](), [source/rust_verify/src/fn_call_to_vir.rs:61-82]()

### Closures
Exec closures can capture variables and specify preconditions and postconditions (`requires`/`ensures`), subject to mode consistency checks [source/rust_verify_test/tests/exec_closures.rs:13-28]().

Sources: [source/rust_verify_test/tests/exec_closures.rs:13-28]()

---

# Page: Algebraic Data Types and Datatypes

# Algebraic Data Types and Datatypes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dependencies/syn/src/expr.rs](dependencies/syn/src/expr.rs)
- [source/builtin_macros/src/atomic_ghost.rs](source/builtin_macros/src/atomic_ghost.rs)
- [source/builtin_macros/src/struct_decl_inv.rs](source/builtin_macros/src/struct_decl_inv.rs)
- [source/rust_verify_test/tests/adts.rs](source/rust_verify_test/tests/adts.rs)
- [source/rust_verify_test/tests/struct_with_invariants.rs](source/rust_verify_test/tests/struct_with_invariants.rs)
- [source/rust_verify_test/tests/user_defined_type_invariants.rs](source/rust_verify_test/tests/user_defined_type_invariants.rs)
- [source/vir/src/datatype_to_air.rs](source/vir/src/datatype_to_air.rs)
- [source/vir/src/def.rs](source/vir/src/def.rs)
- [source/vir/src/prelude.rs](source/vir/src/prelude.rs)
- [source/vir/src/user_defined_type_invariants.rs](source/vir/src/user_defined_type_invariants.rs)

</details>



## Purpose and Scope

This document describes how Verus handles algebraic data types (ADTs) including Rust `struct`, `enum`, and `union` definitions. It covers the complete pipeline from Rust HIR representation through VIR (Verus Intermediate Representation) to AIR (Abstract Intermediate Representation) and ultimately SMT encoding. This includes datatype translation, well-foundedness checking for recursive types, transparency and visibility rules, and the generation of constructor and accessor functions.

For trait implementations on datatypes, see [Trait System and Associated Types](#4.5). For type translation more broadly, see [Function and Type Translation](#2.1.2).

## Datatype Translation Pipeline

The translation of algebraic data types proceeds through several stages, each progressively lowering the representation toward SMT-LIB.

### High-Level Pipeline

```mermaid
graph TB
    subgraph "Rust Compiler Layer"
        HIR["Rust HIR<br/>ItemKind::Struct/Enum/Union"]
        AdtDef["rustc_middle::ty::AdtDef<br/>Type information"]
    end
    
    subgraph "VIR Translation - rust_to_vir_adts.rs"
        CheckStruct["check_item_struct"]
        CheckEnum["check_item_enum"]
        CheckUnion["check_item_union"]
        CheckVariant["check_variant_data<br/>Process fields"]
    end
    
    subgraph "VIR AST - vir::ast"
        Datatype["Datatype<br/>name, variants, transparency"]
        Variant["Variant<br/>name, fields, ctor_style"]
        Field["Field<br/>typ, mode, visibility"]
    end
    
    subgraph "Well-Foundedness - recursive_types.rs"
        CheckWF["check_well_founded<br/>Ensure base cases exist"]
        DatatypeGraph["Datatype dependency graph"]
    end
    
    subgraph "AIR Generation - datatype_to_air.rs"
        DatatypeToAir["datatype_to_air<br/>Convert to AIR datatype"]
        ConstructorAxioms["Constructor axioms<br/>mk_datatype_axioms"]
        AccessorFunctions["Field accessor functions"]
        InvariantAxioms["Type invariant axioms"]
    end
    
    subgraph "SMT Encoding"
        AIRDatatype["AIR Datatype declaration"]
        SMTDatatype["SMT-LIB (declare-datatype)"]
    end
    
    HIR --> CheckStruct
    HIR --> CheckEnum
    HIR --> CheckUnion
    AdtDef --> CheckStruct
    AdtDef --> CheckEnum
    AdtDef --> CheckUnion
    
    CheckStruct --> CheckVariant
    CheckEnum --> CheckVariant
    CheckUnion --> CheckVariant
    
    CheckVariant --> Datatype
    Datatype --> Variant
    Variant --> Field
    
    Datatype --> CheckWF
    CheckWF --> DatatypeGraph
    
    Datatype --> DatatypeToAir
    Datatype --> ConstructorAxioms
    Datatype --> AccessorFunctions
    Datatype --> InvariantAxioms
    
    DatatypeToAir --> AIRDatatype
    ConstructorAxioms --> AIRDatatype
    AccessorFunctions --> AIRDatatype
    InvariantAxioms --> AIRDatatype
    
    AIRDatatype --> SMTDatatype
    
    style Datatype fill:#e1f5ff
    style AIRDatatype fill:#ffe1e1
```

**High-Level Datatype Translation Pipeline**

Sources: [source/rust_verify/src/rust_to_vir_adts.rs:1-350](), [source/vir/src/datatype_to_air.rs:1-100](), [source/vir/src/recursive_types.rs:1-50]()

## VIR Datatype Structure

### Core Components

The VIR representation of datatypes consists of three primary structures that mirror Rust's ADT system while adding verification-specific metadata.

```mermaid
graph TB
    subgraph "vir::ast::Datatype"
        DatatypeX["DatatypeX"]
        Name["name: Path<br/>Fully qualified path"]
        Proxy["proxy: Option&lt;Path&gt;<br/>External type specification"]
        Visibility["visibility: Visibility"]
        Transparency["transparency: DatatypeTransparency<br/>Never | WhenVisible"]
        TypParams["typ_params: Idents<br/>Generic parameters"]
        Variants["variants: Variants<br/>Vec&lt;Variant&gt;"]
        Mode["mode: Mode<br/>Spec | Proof | Exec"]
        ExtEqual["ext_equal: bool<br/>Use extensional equality"]
    end
    
    subgraph "Variant"
        VarName["name: Ident"]
        VarFields["fields: Vec&lt;Binder&lt;Field&gt;&gt;"]
        CtorStyle["ctor_style: CtorPrintStyle<br/>Braces | Parens | Const"]
    end
    
    subgraph "Field - (Typ, Mode, Visibility)"
        FieldTyp["typ: Typ<br/>Field type"]
        FieldMode["mode: Mode<br/>spec | proof | exec"]
        FieldVis["visibility: Visibility"]
    end
    
    DatatypeX --> Name
    DatatypeX --> Proxy
    DatatypeX --> Visibility
    DatatypeX --> Transparency
    DatatypeX --> TypParams
    DatatypeX --> Variants
    DatatypeX --> Mode
    DatatypeX --> ExtEqual
    
    Variants --> VarName
    Variants --> VarFields
    Variants --> CtorStyle
    
    VarFields --> FieldTyp
    VarFields --> FieldMode
    VarFields --> FieldVis
```

**VIR Datatype Structure**

Sources: [source/vir/src/ast.rs]() (inferred from usage in rust_to_vir_adts.rs), [source/rust_verify/src/rust_to_vir_adts.rs:15-20]()

### Field Processing

The `check_variant_data` function handles core field translation, mapping Rust HIR field definitions and `rustc_middle::ty::FieldDef` entries into verified `Field` binders containing type, mode, and visibility attributes [source/rust_verify/src/rust_to_vir_adts.rs:29-108]().

```mermaid
graph LR
    subgraph "Input"
        HIRField["rustc_hir::FieldDef"]
        MidField["rustc_middle::ty::FieldDef"]
    end
    
    subgraph "Processing"
        GetType["Extract field type<br/>via field_def.ty()"]
        GetMode["get_mode from attributes<br/>spec/proof/exec"]
        GetVis["mk_visibility_from_vis<br/>pub/private"]
        ConvertType["mid_ty_to_vir<br/>Type conversion"]
    end
    
    subgraph "Output"
        VIRField["Binder&lt;Field&gt;<br/>(Typ, Mode, Visibility)"]
    end
    
    HIRField --> GetMode
    MidField --> GetType
    MidField --> GetVis
    GetType --> ConvertType
    
    ConvertType --> VIRField
    GetMode --> VIRField
    GetVis --> VIRField
```

**Field Translation Process**

Sources: [source/rust_verify/src/rust_to_vir_adts.rs:29-108]()

## Constructor Styles and Naming

Verus distinguishes three constructor styles based on how the datatype is declared in Rust:

| Constructor Style | Rust Syntax | Example | VIR Representation |
|------------------|-------------|---------|-------------------|
| `CtorPrintStyle::Braces` | Struct syntax | `Point { x: 1, y: 2 }` | Named fields with braces |
| `CtorPrintStyle::Parens` | Tuple syntax | `Some(42)` | Positional fields with parens |
| `CtorPrintStyle::Const` | Unit variant | `None` | No fields, constant |

The constructor style is determined by `get_ctor_print_style` [source/rust_verify/src/rust_to_vir_adts.rs:110-116]() which examines the `CtorKind` from rustc's type system.

Sources: [source/rust_verify/src/rust_to_vir_adts.rs:110-116]()

## AIR Encoding of Datatypes

### Datatype Declaration

The `datatype_to_air` function [source/vir/src/datatype_to_air.rs:29-42]() converts VIR datatypes to AIR datatypes, which are then emitted as SMT-LIB declarations.

```mermaid
graph TB
    subgraph "VIR Datatype"
        VIRDt["Datatype"]
        VIRVariants["variants: Vec&lt;Variant&gt;"]
        VIRFields["fields: Vec&lt;Binder&lt;Field&gt;&gt;"]
    end
    
    subgraph "AIR Conversion"
        ProcessVariants["For each variant"]
        ProcessFields["For each field"]
        FieldIdent["variant_field_ident_internal<br/>Generate unique field name"]
        TypToAir["typ_to_air<br/>Convert field type"]
        VariantIdent["variant_ident<br/>Constructor name"]
    end
    
    subgraph "AIR Datatype"
        AIRDt["air::ast::Datatype"]
        AIRVariants["Vec&lt;air::ast::Variant&gt;"]
        AIRFields["Vec&lt;air::ast::Field&gt;"]
        DtIdent["dt_to_air_ident<br/>Datatype name in AIR"]
    end
    
    VIRDt --> ProcessVariants
    VIRVariants --> ProcessVariants
    ProcessVariants --> ProcessFields
    VIRFields --> ProcessFields
    
    ProcessFields --> FieldIdent
    ProcessFields --> TypToAir
    ProcessVariants --> VariantIdent
    
    FieldIdent --> AIRFields
    TypToAir --> AIRFields
    VariantIdent --> AIRVariants
    AIRVariants --> AIRDt
    AIRFields --> AIRDt
    DtIdent --> AIRDt
```

**AIR Datatype Conversion**

Sources: [source/vir/src/datatype_to_air.rs:29-42]()

### Constructor and Accessor Axioms

Datatype encoding generates comprehensive axioms for each datatype via functions such as `datatype_or_fun_to_air_commands` [source/vir/src/datatype_to_air.rs:122-185]():
1. **Constructor Axioms** - Ensure constructors produce values of the correct type
2. **Accessor Axioms** - Define field projection operations
3. **Injectivity Axioms** - Constructors are injective (different inputs → different outputs)
4. **Discriminator Axioms** - Distinguish between different variants
5. **Invariant Axioms** - Encode type invariants for certain field types

Field accessors are generated with unique names using internal variant field identifiers [source/vir/src/datatype_to_air.rs:33-36]() to avoid name collisions between variants.

Sources: [source/vir/src/datatype_to_air.rs:29-185]()

## Well-Foundedness and Recursive Types

### Motivation and Requirements

Verus requires recursive datatypes to be **well-founded** to enable:
- Decreases clauses on datatype heights
- Safe pattern matching in specifications
- Construction of default values for formal semantics

A datatype is well-founded if it has at least one **base case variant** - a variant whose fields do not directly or indirectly contain the datatype itself.

### Well-Foundedness Checking Algorithm

```mermaid
graph TB
    subgraph "Input"
        AllDatatypes["HashMap&lt;Path, Datatype&gt;<br/>All datatypes in crate"]
    end
    
    subgraph "check_well_founded Algorithm"
        CheckDt["check_well_founded(path)"]
        AlreadyWF{"Already proven<br/>well-founded?"}
        CheckVariants["For each variant"]
        CheckFields["For each field"]
        CheckFieldTyp["check_well_founded_typ(field.typ)"]
        IsBase{"Field type<br/>well-founded?"}
        FoundBase["Found base case variant"]
        RecurseOnDt["Recursively check<br/>referenced datatype"]
        NoBase["No base case found<br/>Error"]
    end
    
    subgraph "Type Checking Rules"
        PrimitiveWF["Primitives: Bool, Int, Real<br/>→ well-founded"]
        TypParamWF["Type param with<br/>AcceptRecursiveType::Reject<br/>→ well-founded"]
        DatatypeRecurse["Datatype(path, args)<br/>→ recurse on path"]
        SpecFnWF["SpecFn(args, ret)<br/>→ check ret"]
        TupleWF["Tuple(typs)<br/>→ check all typs"]
    end
    
    AllDatatypes --> CheckDt
    CheckDt --> AlreadyWF
    AlreadyWF -->|Yes| FoundBase
    AlreadyWF -->|No| CheckVariants
    
    CheckVariants --> CheckFields
    CheckFields --> CheckFieldTyp
    
    CheckFieldTyp --> PrimitiveWF
    CheckFieldTyp --> TypParamWF
    CheckFieldTyp --> DatatypeRecurse
    CheckFieldTyp --> SpecFnWF
    CheckFieldTyp --> TupleWF
    
    PrimitiveWF --> IsBase
    TypParamWF --> IsBase
    DatatypeRecurse --> RecurseOnDt
    RecurseOnDt --> IsBase
    SpecFnWF --> IsBase
    TupleWF --> IsBase
    
    IsBase -->|Yes, all fields WF| FoundBase
    IsBase -->|No, inductive field| CheckVariants
    CheckVariants -->|No variant is base case| NoBase
```

**Well-Foundedness Checking Algorithm**

Sources: [source/vir/src/recursive_types.rs:18-136]()

### Datatype Dependency Graph

The system builds a dependency graph to detect cycles and track which datatypes depend on others, checking for violations via strongly connected components (SCCs) [source/vir/src/recursive_types.rs:138-250]().

Sources: [source/vir/src/recursive_types.rs:138-250]()

## Transparency and Visibility

### Transparency Levels

Datatypes have two transparency settings that control when their internal structure is visible during verification:

```mermaid
graph TB
    subgraph "DatatypeTransparency"
        Never["DatatypeTransparency::Never<br/>Always opaque"]
        WhenVisible["DatatypeTransparency::WhenVisible(vis)<br/>Transparent to specified visibility"]
    end
    
    subgraph "Visibility Check"
        SourceMod["source_module: Path"]
        RestrictedTo["vis.restricted_to: Path"]
        IsVisibleTo["is_visible_to_of_owner"]
        Result{"Transparent?"}
    end
    
    WhenVisible --> IsVisibleTo
    SourceMod --> IsVisibleTo
    RestrictedTo --> IsVisibleTo
    IsVisibleTo --> Result
    Result -->|Yes| Transparent["Fields accessible<br/>Constructors/accessors available"]
    Result -->|No| Opaque["Fields hidden<br/>Only abstract operations"]
```

**Datatype Transparency Resolution**

The `is_datatype_transparent` function [source/vir/src/datatype_to_air.rs:47-54]() determines whether a datatype's fields are visible from a given source module:
- `Never` - Datatype is always opaque, even in its own module
- `WhenVisible(vis)` - Datatype is transparent when the source module satisfies the visibility restriction

Sources: [source/vir/src/datatype_to_air.rs:47-54]()

## Type Invariants for Datatypes

### User-Defined Type Invariants and Annotations

User-defined type invariants allow attaching a `#[verifier::type_invariant]` function to a struct [source/rust_verify_test/tests/user_defined_type_invariants.rs:1-250](). During translation and resolution inference ([source/vir/src/user_defined_type_invariants.rs:10-81]()), constructor expressions and shared reference struct wraps are automatically annotated to check or assume these invariants based on context.

```mermaid
graph TB
    subgraph "Resolution Inference - user_defined_type_invariants.rs"
        AnnotateOne["annotate_one(expr, info, ...)"]
        CheckCtor["ExprX::Ctor / ShrRefStructWrap"]
        NeedsCheck{"needs_check is true?"}
        HasInv{"typ_has_user_defined_type_invariant?"}
    end
    
    subgraph "Invariant Action"
        GetInvFn["typ_get_user_defined_type_invariant"]
        AssertAndReturn["assert_and_return<br/>Insert assertion for invariant"]
        PassThrough["Return expression unchanged"]
    end
    
    AnnotateOne --> CheckCtor
    CheckCtor --> NeedsCheck
    NeedsCheck -->|Yes| HasInv
    NeedsCheck -->|No| PassThrough
    HasInv -->|Yes| GetInvFn
    HasInv -->|No| PassThrough
    GetInvFn --> AssertAndReturn
```

**User-Defined Type Invariants Flow**

Sources: [source/vir/src/user_defined_type_invariants.rs:10-81]()

## External Datatype Specifications

Verus supports specifying verification properties for external Rust datatypes (from std or other crates) without modifying their source code using `#[verifier::external_type_specification]` [source/rust_verify/src/rust_to_vir.rs:53-65]().

Sources: [source/rust_verify/src/rust_to_vir.rs:53-65]()

## Key Functions and Entry Points

| Function | Location | Purpose |
|----------|----------|---------|
| `check_item_struct` | [source/rust_verify/src/rust_to_vir_adts.rs]() | Translate Rust struct to VIR Datatype |
| `check_item_enum` | [source/rust_verify/src/rust_to_vir_adts.rs]() | Translate Rust enum to VIR Datatype |
| `check_item_union` | [source/rust_verify/src/rust_to_vir_adts.rs]() | Translate Rust union to VIR Datatype |
| `check_variant_data` | [source/rust_verify/src/rust_to_vir_adts.rs:29-108]() | Process variant fields with modes and visibility |
| `datatype_to_air` | [source/vir/src/datatype_to_air.rs:28-45]() | Convert VIR Datatype to AIR datatype |
| `datatype_or_fun_to_air_commands` | [source/vir/src/datatype_to_air.rs:122-185]() | Generate constructor, accessor, and invariant axioms |
| `is_datatype_transparent` | [source/vir/src/datatype_to_air.rs:47-54]() | Determine if datatype fields are visible |
| `annotate_one` | [source/vir/src/user_defined_type_invariants.rs:11-81]() | Inject user-defined type invariant checks on constructors |

Sources: Multiple files as listed in table

---

# Page: Builtin Types and Verus Items

# Builtin Types and Verus Items

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [source/builtin/src/lib.rs](source/builtin/src/lib.rs)
- [source/builtin_macros/src/contrib/hooks.rs](source/builtin_macros/src/contrib/hooks.rs)
- [source/builtin_macros/src/contrib/mod.rs](source/builtin_macros/src/contrib/mod.rs)
- [source/builtin_macros/src/contrib/set_build.rs](source/builtin_macros/src/contrib/set_build.rs)
- [source/builtin_macros/src/contrib/spec_derive.rs](source/builtin_macros/src/contrib/spec_derive.rs)
- [source/builtin_macros/src/unerased_proxies.rs](source/builtin_macros/src/unerased_proxies.rs)
- [source/rust_verify/src/context.rs](source/rust_verify/src/context.rs)
- [source/rust_verify/src/erase.rs](source/rust_verify/src/erase.rs)
- [source/rust_verify/src/fn_call_to_vir.rs](source/rust_verify/src/fn_call_to_vir.rs)
- [source/rust_verify/src/verus_items.rs](source/rust_verify/src/verus_items.rs)
- [source/rust_verify_test/tests/float.rs](source/rust_verify_test/tests/float.rs)
- [source/rust_verify_test/tests/fndef_types.rs](source/rust_verify_test/tests/fndef_types.rs)
- [source/rust_verify_test/tests/integers.rs](source/rust_verify_test/tests/integers.rs)
- [source/rust_verify_test/tests/spec_derive.rs](source/rust_verify_test/tests/spec_derive.rs)
- [source/vstd/contrib/mod.rs](source/vstd/contrib/mod.rs)
- [source/vstd/float.rs](source/vstd/float.rs)

</details>



## Purpose and Scope

This page documents Verus's builtin types and special items that form the core vocabulary for writing verified code. Builtin types include ghost types (`Ghost<T>`, `Tracked<T>`), mathematical integers (`int`, `nat`, `real`), and function specification types (`FnSpec`, `FnProof`). Verus items are special functions and constructs recognized by the verifier for expressing specifications, quantifiers, assertions, and other proof constructs.

For information about the three-mode system that controls when ghost types can be used, see [Three-Mode System (Spec/Proof/Exec)](#5.1). For details on how these types are used in function signatures, see [Rust to VIR Translation](#2.1).

Sources: [source/builtin/src/lib.rs:1-1717](), [source/rust_verify/src/verus_items.rs:1-410]()

---

## Builtin Types Overview

Verus provides several builtin types that exist at the boundary between Rust's type system and the verification logic. These types are defined in `source/builtin/src/lib.rs` and are recognized specially by the verifier using diagnostic items [source/builtin/src/lib.rs:1-1717]().

### Core Builtin Types

Title: Builtin Types Taxonomy and Code Entities

```mermaid
graph TD
    Builtin["Builtin Types"]
    
    Ghost["Ghost&lt;T&gt;<br/>source/builtin/src/lib.rs:Ghost"]
    Tracked["Tracked&lt;T&gt;<br/>source/builtin/src/lib.rs:Tracked"]
    
    Int["int<br/>source/builtin/src/lib.rs:int"]
    Nat["nat<br/>source/builtin/src/lib.rs:nat"]
    Real["real<br/>source/builtin/src/lib.rs:real"]
    
    FnSpec["FnSpec&lt;Args,Output&gt;"]
    FnProof["FnProof&lt;...&gt;"]
    
    Builtin --> Ghost
    Builtin --> Tracked
    Builtin --> Int
    Builtin --> Nat
    Builtin --> Real
    Builtin --> FnSpec
    Builtin --> FnProof
```

**Builtin Types Taxonomy**

| Type | Mode | Purpose | Key Operations |
|------|------|---------|----------------|
| `Ghost<T>` | spec | Hold specification values | `new`, `view`, `borrow` |
| `Tracked<T>` | proof | Hold proof values | `new`, `get`, `borrow`, `borrow_mut` |
| `int` | spec | Unbounded integers | `+`, `-`, `*`, `/`, `%`, comparisons |
| `nat` | spec | Natural numbers (≥0) | Same as `int` |
| `real` | spec | Real numbers | `+`, `-`, `*`, `/`, `floor` |
| `FnSpec<Args,Output>` | spec | Specification functions | Call via `FnOnce`, `FnMut`, `Fn` |
| `FnProof<...>` | proof | Proof functions with modes | Call via `FnOnce`, `FnMut`, `Fn` |

Sources: [source/builtin/src/lib.rs:383-553](), [source/builtin/src/lib.rs:582-714]()

---

## Ghost and Tracked Types

The `Ghost<T>` and `Tracked<T>` types are wrapper types that allow specification and proof values to be stored and manipulated in Verus code.

### Ghost<T>

```rust
pub struct Ghost<A> {
    phantom: PhantomData<A>,
}
```

**Key Methods:**
- `Ghost::new(a: A) -> Ghost<A>` - Create from spec-mode value
- `self.view(self) -> A` - Extract the spec value (spec mode)
- `self.borrow(&self) -> &A` - Borrow the spec value (spec mode)

Sources: [source/builtin/src/lib.rs:383-462]()

### Tracked<T>

```rust
pub struct Tracked<A> {
    phantom: PhantomData<A>,
}
```

**Key Methods:**
- `Tracked::new(a: A) -> Tracked<A>` - Create from proof-mode value
- `self.get(self) -> A` - Consume and extract proof value (proof mode)
- `self.borrow(&self) -> &A` - Borrow the proof value (proof mode)
- `self.borrow_mut(&mut self) -> &mut A` - Mutably borrow (proof mode)

Sources: [source/builtin/src/lib.rs:464-553]()

### Ghost/Tracked Conversion Functions

The verifier provides conversion functions between modes, such as `ghost_exec` and `tracked_exec` [source/rust_verify/src/verus_items.rs:156-175](), [source/rust_verify/src/erase.rs:23-42]().

Sources: [source/builtin/src/lib.rs:554-568](), [source/rust_verify/src/verus_items.rs:156-175]()

---

## Integer Types

Verus provides unbounded integer types for mathematical reasoning that do not exist in standard Rust [source/builtin/src/lib.rs:582-713]().

### Integer Type Hierarchy

Title: Integer Types and Casting Hierarchy

```mermaid
graph LR
    int["int<br/>(all integers)"]
    nat["nat<br/>(natural numbers ≥ 0)"]
    
    int -->|"subset"| nat
    
    u8["u8"] -.->|"spec cast"| int
    u16["u16"] -.->|"spec cast"| int
    u32["u32"] -.->|"spec cast"| int
    u64["u64"] -.->|"spec cast"| int
    u128["u128"] -.->|"spec cast"| int
    usize["usize"] -.->|"spec cast"| int
    
    i8["i8"] -.->|"spec cast"| int
    i16["i16"] -.->|"spec cast"| int
    i32["i32"] -.->|"spec cast"| int
    i64["i64"] -.->|"spec cast"| int
    i128["i128"] -.->|"spec cast"| int
    isize["isize"] -.->|"spec cast"| int
```

**Integer Types and Casting**

Sources: [source/builtin/src/lib.rs:582-713](), [source/rust_verify_test/tests/integers.rs:1-140]()

### The `int` and `nat` Types

The `int` type represents unbounded mathematical integers, and `nat` represents non-negative integers. Both are restricted to spec and proof modes. Arithmetic operations use traits like `SpecAdd`, `SpecSub`, `SpecMul`, `SpecEuclideanOrRealDiv`, and `SpecEuclideanMod` [source/rust_verify/src/verus_items.rs:185-216]().

Sources: [source/builtin/src/lib.rs:582-713](), [source/rust_verify/src/verus_items.rs:185-216]()

---

## Verus Items Categories

Verus items are special functions and constructs recognized by the verifier and translated to VIR. They are tracked via the `VerusItem` enum in `source/rust_verify/src/verus_items.rs`.

### Verus Items Taxonomy

Title: VerusItem Enum Taxonomy

```mermaid
graph TD
    VerusItem["VerusItem Enum<br/>source/rust_verify/src/verus_items.rs:VerusItem"]
    
    Spec["SpecItem<br/>Requires, Ensures, Decreases"]
    Quant["QuantItem<br/>Forall, Exists"]
    Directive["DirectiveItem<br/>RevealHide, ExtraDependency"]
    Expr["ExprItem<br/>Choose, Old, IsVariant"]
    CompilableOpr["CompilableOprItem<br/>GhostExec, TrackedNew"]
    Assert["AssertItem<br/>Assert, Assume, Admit"]
    
    VerusItem --> Spec
    VerusItem --> Quant
    VerusItem --> Directive
    VerusItem --> Expr
    VerusItem --> CompilableOpr
    VerusItem --> Assert
```

Sources: [source/rust_verify/src/verus_items.rs:89-250]()

---

## Specification Items

Specification items declare function contracts and loop invariants.

### Function and Loop Specifications

| Item | Purpose | Syntax | Mode |
|------|---------|--------|------|
| `requires` | Precondition | `requires(...)` | proof |
| `ensures` | Postcondition | `ensures(...)` | proof |
| `invariant` | Loop invariant | `invariant(...)` | proof |
| `decreases` | Termination measure | `decreases(...)` | proof |

Sources: [source/builtin/src/lib.rs:31-108](), [source/rust_verify/src/verus_items.rs:90-116]()

---

## Quantifiers and Choice

Verus provides quantifiers (`forall`, `exists`) and choice operators (`choose`, `choose_tuple`) for logical reasoning [source/builtin/src/lib.rs:193-220](), [source/rust_verify/src/verus_items.rs:119-159]().

Sources: [source/builtin/src/lib.rs:193-230](), [source/rust_verify/src/verus_items.rs:119-159]()

---

## Item Recognition System

The Verus verifier uses a diagnostic item system to map rustc `DefId`s to `VerusItem` variants during HIR-to-VIR translation [source/rust_verify/src/fn_call_to_vir.rs:45-135](), [source/rust_verify/src/verus_items.rs:633-658]().

### Recognition and Translation Pipeline

Title: Verus Item Recognition and Translation Flow

```mermaid
graph TD
    HIR["Rust HIR Call<br/>source/rust_verify/src/fn_call_to_vir.rs:fn_call_to_vir"]
    GetVerusItem["verus_items::get_rust_item<br/>& bctx.ctxt.get_verus_item(f)"]
    MatchItem["Match VerusItem / RustItem"]
    TranslateVir["verus_item_to_vir / fn_call_or_assoc_const_to_vir"]
    VIR["VIR Expression<br/>vir::ast::Expr"]
    
    HIR --> GetVerusItem
    GetVerusItem --> MatchItem
    MatchItem --> TranslateVir
    TranslateVir --> VIR
```

Sources: [source/rust_verify/src/fn_call_to_vir.rs:45-162](), [source/rust_verify/src/verus_items.rs:633-658]()

---

## Summary

Builtin types (`Ghost`, `Tracked`, `int`, `nat`, `real`) and Verus items (`requires`, `ensures`, `forall`, `assert`, etc.) provide the foundational vocabulary for specifications and proofs in Verus, translated safely into VIR via diagnostic item matching.

Sources: [source/builtin/src/lib.rs:1-1717](), [source/rust_verify/src/verus_items.rs:1-895](), [source/rust_verify/src/fn_call_to_vir.rs:1-3196]()

---

# Page: Loop Verification

# Loop Verification

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/guide/iterators.rs](examples/guide/iterators.rs)
- [source/docs/guide/src/iterator-specs-finite.md](source/docs/guide/src/iterator-specs-finite.md)
- [source/docs/guide/src/iterator-specs-infinite.md](source/docs/guide/src/iterator-specs-infinite.md)
- [source/docs/guide/src/iterator-specs.md](source/docs/guide/src/iterator-specs.md)
- [source/docs/guide/src/iterators.md](source/docs/guide/src/iterators.md)
- [source/docs/migration-iterators.md](source/docs/migration-iterators.md)
- [source/rust_verify/src/lib.rs](source/rust_verify/src/lib.rs)
- [source/rust_verify/src/rust_to_vir_impl.rs](source/rust_verify/src/rust_to_vir_impl.rs)
- [source/rust_verify/src/rust_to_vir_trait.rs](source/rust_verify/src/rust_to_vir_trait.rs)
- [source/rust_verify_test/tests/external_traits.rs](source/rust_verify_test/tests/external_traits.rs)
- [source/rust_verify_test/tests/iterators.rs](source/rust_verify_test/tests/iterators.rs)
- [source/rust_verify_test/tests/loops.rs](source/rust_verify_test/tests/loops.rs)
- [source/rust_verify_test/tests/loops_havoc.rs](source/rust_verify_test/tests/loops_havoc.rs)
- [source/rust_verify_test/tests/loops_no_spinoff.rs](source/rust_verify_test/tests/loops_no_spinoff.rs)
- [source/rust_verify_test/tests/mut_refs_closures.rs](source/rust_verify_test/tests/mut_refs_closures.rs)
- [source/rust_verify_test/tests/mut_refs_loops.rs](source/rust_verify_test/tests/mut_refs_loops.rs)
- [source/vstd/std_specs/iter.rs](source/vstd/std_specs/iter.rs)

</details>



## Purpose and Scope

This document explains how Verus verifies loops, including `while` loops, `loop` statements, and `for` loops. It covers loop invariants, termination checking with `decreases` clauses, loop isolation modes, and variable havoc behavior. For information about recursive function termination, see [Trait System and Associated Types](#4.5). For background on specification vs executable code modes, see [Three-Mode System (Spec/Proof/Exec)](#5.1).

Sources: [source/rust_verify_test/tests/loops.rs:6-18](), [source/rust_verify_test/tests/loops_no_spinoff.rs:40-52]()

---

## Loop Verification Pipeline

Loop verification in Verus transforms loops into verification conditions for the SMT solver. The following diagram bridges natural language loop concepts to their corresponding code entities in the codebase:

```mermaid
graph TB
    subgraph "Natural Language Space"
        WhileLoop["While / Loop Statements"]
        Invariants["Loop Invariants & Decreases"]
        Isolation["Loop Isolation & Havoc"]
    end
    
    subgraph "Code Entity Space"
        StmtAST["vir::ast::StmtX::While / StmtX::Loop"]
        RustToVir["rust_to_vir_expr / rust_to_vir_stmt"]
        AstToSst["ast_to_sst desugaring"]
        Havoc["havoc_vars implementation"]
    end
    
    WhileLoop -->|Parsed via| StmtAST
    StmtAST -->|Translated in| RustToVir
    RustToVir -->|Lowered in| AstToSst
    Isolation -->|Controlled by| Havoc
```

Sources: [source/rust_verify_test/tests/loops.rs:6-18](), [source/rust_verify_test/tests/loops_no_spinoff.rs:40-52]()

---

## Core Loop Invariant Concepts

Verus requires loop invariants to verify loops. A loop invariant is a condition that must hold:
1. **Before** the loop begins
2. At the **beginning** of each iteration (assuming it held at the start of the previous iteration)
3. **After** the loop exits

```mermaid
graph LR
    PreLoop["Pre-loop state<br/>Verify: assert(invariant)"]
    LoopHeader["Loop header<br/>Assume: invariant"]
    LoopBody["Loop body<br/>May modify variables"]
    PostLoop["Post-loop state<br/>Know: invariant + !condition"]
    CheckInv["Check invariant<br/>assert(invariant)"]
    
    PreLoop --> LoopHeader
    LoopHeader --> LoopBody
    LoopBody --> CheckInv
    CheckInv --> LoopHeader
    LoopHeader -->|"!condition"| PostLoop
```

### Basic Invariant Syntax

| Invariant Type | Syntax | When It Holds |
|----------------|--------|---------------|
| Standard | `invariant expr` | Always at loop header |
| Except Break | `invariant_except_break expr` | At loop header except after break |
| Ensures | `ensures expr` | After loop exits via break |

**Example: Basic while loop with invariant**
```rust
fn test1() {
    let mut i = 0;
    while i < 10
        invariant i <= 10
        decreases 10 - i
    {
        i = i + 1;
    }
    assert(i == 10);
}
```

Sources: [source/rust_verify_test/tests/loops.rs:7-18](), [source/docs/guide/src/SUMMARY.md:26-32]()

---

## Termination Checking

Loops must prove termination using `decreases` clauses. The `decreases` expression must strictly decrease on each iteration according to a well-founded order.

### Decreases Clause Requirements

```mermaid
graph TB
    LoopStart["Loop iteration starts<br/>decreases = N"]
    LoopBody["Execute loop body"]
    LoopEnd["Loop iteration ends<br/>decreases = M"]
    Check["Verify: M < N<br/>in well-founded order"]
    
    LoopStart --> LoopBody
    LoopBody --> LoopEnd
    LoopEnd --> Check
    Check -->|Valid| LoopStart
    Check -->|Invalid| Error["Verification Error:<br/>decreases not decreasing"]
```

**Example: Termination verification**
```rust
// Success: decreases clause satisfied
fn test() {
    let mut i: u8 = 100;
    loop
        decreases i
    {
        if i == 0 {
            break;
        }
        i = i - 1;  // i strictly decreases
    }
}
```

Sources: [source/rust_verify_test/tests/loops.rs:379-390](), [source/rust_verify_test/tests/loops.rs:802-833]()

### Nested Loop Decreases

For nested loops, each loop has its own `decreases` clause. The outer loop's decreases value need not change during inner loop execution.

Sources: [source/rust_verify_test/tests/loops.rs:836-880]()

---

## Complex Invariants: Break and Ensures

Loops with `break` statements need more expressive invariants. Verus provides two special invariant types:

### Invariant Types for Break Statements

| Clause | Checked When | Use Case |
|--------|--------------|----------|
| `invariant` | Every loop header entry | Always required conditions |
| `invariant_except_break` | Loop header, not after break | Conditions that may be violated when breaking |
| `ensures` | After break exits | Post-conditions when loop breaks early |

```mermaid
graph TB
    LoopEntry["Loop Entry<br/>Check: invariant<br/>Check: invariant_except_break"]
    LoopBody["Loop Body"]
    BreakStmt["break statement<br/>Check: ensures clause<br/>May violate invariant_except_break"]
    Continue["continue or fall through<br/>Check: invariant<br/>Check: invariant_except_break"]
    PostLoop["After Loop<br/>Know: invariant<br/>Know: ensures (if broke)<br/>Know: !condition (if exited normally)"]
    
    LoopEntry --> LoopBody
    LoopBody --> BreakStmt
    LoopBody --> Continue
    Continue --> LoopEntry
    BreakStmt --> PostLoop
    LoopEntry -->|"!condition"| PostLoop
```

**Example: Loop with break**
```rust
fn test() {
    let mut i: i8 = 0;
    loop
        invariant_except_break i <= 9
        invariant 0 <= i <= 10
        ensures 1 <= i
        decreases 10 - i
    {
        assert(i <= 9);  // invariant_except_break holds here
        i = i + 1;
        if i == 10 {
            break;  // OK: ensures clause (1 <= i) satisfied
        }
    }
    assert(1 <= i <= 10);  // Both invariant and ensures hold
}
```

Sources: [source/rust_verify_test/tests/loops.rs:393-411](), [source/rust_verify_test/tests/loops.rs:414-453]()

---

## Loop Isolation Modes

Loop isolation controls what knowledge from outside the loop is available inside the loop body. This is controlled by the `#[verifier::loop_isolation(bool)]` attribute.

### Loop Isolation Mode Comparison

```mermaid
graph TB
    subgraph "loop_isolation(true) - Default"
        IsolatedTrue["Isolated Mode"]
        NoInfo["No information from<br/>outside loop available"]
        RequiresInv["All facts must be in<br/>invariant clauses"]
        HavocAll["Havoc all mutable variables<br/>not in scope"]
    end
    
    subgraph "loop_isolation(false)"
        IsolatedFalse["Non-Isolated Mode"]
        PreserveInfo["Preserve facts about<br/>unmutated variables"]
        WeakPre["Weakest precondition<br/>calculation through loop"]
        SelectiveHavoc["Havoc only mutated<br/>variables"]
    end
    
    IsolatedTrue --> NoInfo
    NoInfo --> RequiresInv
    RequiresInv --> HavocAll
    
    IsolatedFalse --> PreserveInfo
    PreserveInfo --> WeakPre
    WeakPre --> SelectiveHavoc
```

### Attribute Precedence

The `loop_isolation` attribute can be applied at multiple levels. The most specific attribute wins:

1. Individual loop attribute
2. Function attribute  
3. Module attribute
4. Default: `loop_isolation(true)`

Sources: [source/docs/guide/src/reference-attributes.md:112-126](), [source/rust_verify_test/tests/loops_no_spinoff.rs:6-52]()

---

## Variable Havoc Behavior

Verus "havocs" (forgets the value of) certain variables at loop boundaries to ensure sound verification. The havoc behavior depends on loop isolation mode.

### Havoc Rules & Code Mapping

```mermaid
graph TD
    subgraph "Concept Space"
        Variable["Variable at loop boundary"]
        CheckMutated{"Is variable mutated?"}
        Havoc["Havoc variable"]
    end

    subgraph "Code Entity Space"
        HavocFunc["havoc_vars (ast_to_sst)"]
        IsolationCheck["LoopIsolation attribute check"]
    end

    Variable --> CheckMutated
    CheckMutated -->|Yes| HavocFunc
    CheckMutated -->|No| IsolationCheck
    IsolationCheck -->|isolation(true)| HavocFunc
```

| Variable Type | Mutated in Loop | Isolation Mode | Havoced? |
|---------------|-----------------|----------------|----------|
| Mutable, outer scope | Yes | Any | Yes |
| Mutable, outer scope | No | `true` | Yes |
| Mutable, outer scope | No | `false` | No |
| Local to loop | Any | Any | No |
| Immutable | Any | Any | No |

Sources: [source/rust_verify_test/tests/loops.rs:148-180](), [source/rust_verify_test/tests/loops_no_spinoff.rs:180-211]()

---

## For Loops

Verus supports `for` loops over types implementing the `Iterator` trait. For loops are desugared into `while` loops with additional ghost state tracking.

### For Loop Desugaring

```mermaid
graph LR
    ForSyntax["for x in iter: expr<br/>  invariant inv"]
    Desugar["Desugared Form"]
    GhostIter["Ghost iterator state<br/>tracks progress"]
    WhileLoop["while let Some(x) = iter.next()<br/>  invariant inv<br/>  invariant ghost_invariant"]
    
    ForSyntax --> Desugar
    Desugar --> GhostIter
    Desugar --> WhileLoop
```

### For Loop Components

| Component | Purpose | Type |
|-----------|---------|------|
| `iter` | Explicit iterator name | Executable |
| `iter.cur` | Current index/position | Spec |
| `iter@` | Ghost view of progress | Spec (Seq) |
| `x` | Loop variable | Executable |

Sources: [source/rust_verify_test/tests/loops.rs:1122-1159]()

---

## Control Flow: Break and Continue

### Break Statement Semantics

```mermaid
graph TB
    LoopHeader["Loop Header<br/>Assume: invariant"]
    LoopBody["Loop Body"]
    BreakStmt["break statement"]
    ContinueStmt["continue statement"]
    EndBody["End of Body"]
    
    CheckInvFull["Check: invariant<br/>Check: invariant_except_break"]
    CheckEnsures["Check: ensures clause"]
    
    PostLoop["After Loop<br/>Know: ensures (if via break)"]
    
    LoopHeader --> LoopBody
    LoopBody --> BreakStmt
    LoopBody --> ContinueStmt
    LoopBody --> EndBody
    
    BreakStmt --> CheckEnsures
    ContinueStmt --> CheckInvFull
    EndBody --> CheckInvFull
    
    CheckInvFull --> LoopHeader
    CheckEnsures --> PostLoop
```

Sources: [source/rust_verify_test/tests/loops.rs:622-633](), [source/rust_verify_test/tests/loops.rs:697-707]()

---

## Special Considerations

### The old() Expression in Loops

The `old()` expression in loop invariants refers to the value at function entry, not loop entry.

Sources: [source/rust_verify_test/tests/loops.rs:898-949]()

### Recursive Calls in Loops

Functions containing loops can be recursive. The function's `decreases` clause must be distinct from the loop's `decreases` clause.

Sources: [source/rust_verify_test/tests/loops.rs:1521-1548]()

---

## Loop Verification Code Entities

| Concept | Code Entity | Location |
|---------|-------------|----------|
| Loop AST representation | `StmtX::While`, `StmtX::Loop` | vir crate |
| Loop invariant storage | `LoopInvariantX` struct | vir/src/ast.rs |
| Isolation mode | `LoopIsolation` enum | vir/src/ast.rs |
| For loop desugaring | `rewrite_for_loops` | rust_to_vir module |
| Variable havoc | `havoc_vars` | ast_to_sst module |
| Decreases checking | `check_termination_ensures` | recursion module |
| Break/continue handling | Control flow analysis in SST | sst module |

Sources: [source/rust_verify_test/tests/loops.rs]()

---

# Page: Standard Library (vstd)

# Standard Library (vstd)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/debug_expand.rs](examples/debug_expand.rs)
- [source/rust_verify_test/tests/arrays.rs](source/rust_verify_test/tests/arrays.rs)
- [source/rust_verify_test/tests/slices.rs](source/rust_verify_test/tests/slices.rs)
- [source/rust_verify_test/tests/strings.rs](source/rust_verify_test/tests/strings.rs)
- [source/vstd/array.rs](source/vstd/array.rs)
- [source/vstd/pervasive.rs](source/vstd/pervasive.rs)
- [source/vstd/prelude.rs](source/vstd/prelude.rs)
- [source/vstd/rwlock.rs](source/vstd/rwlock.rs)
- [source/vstd/slice.rs](source/vstd/slice.rs)
- [source/vstd/state_machine_internal.rs](source/vstd/state_machine_internal.rs)
- [source/vstd/std_specs/range.rs](source/vstd/std_specs/range.rs)
- [source/vstd/std_specs/slice.rs](source/vstd/std_specs/slice.rs)
- [source/vstd/std_specs/vec.rs](source/vstd/std_specs/vec.rs)
- [source/vstd/std_specs/vecdeque.rs](source/vstd/std_specs/vecdeque.rs)
- [source/vstd/string.rs](source/vstd/string.rs)
- [source/vstd/vstd.rs](source/vstd/vstd.rs)

</details>



## Purpose and Scope

The Verus standard library (`vstd`) is the foundational library for verified Rust code. It provides pure mathematical data structures for specifications, formal specifications for standard Rust types and traits, low-level memory management primitives, concurrency support, and proof utilities. 

As a parent page, this section provides a high-level architectural overview of `vstd` and links to detailed child pages covering specific domains.

```mermaid
graph TB
    vstd["vstd Crate Root<br/>source/vstd/vstd.rs"]
    
    subgraph ChildPages["Child Pages"]
        CP1["6.1 Collections and Data Structures"]
        CP2["6.2 PCell and Memory Management"]
        CP3["6.3 External Type Specifications"]
        CP4["6.4 Concurrency, Invariants, and Resources"]
        CP5["6.5 Arithmetic, Bits, and Views"]
    end
    
    vstd --> CP1
    vstd --> CP2
    vstd --> CP3
    vstd --> CP4
    vstd --> CP5
```
**vstd Library Architecture**

Sources: [source/vstd/vstd.rs:1-103]()

---

## Module Organization and Broadcast Groups

The `vstd` crate is organized into modules representing mathematical theories, standard library wrappers, memory abstractions, and concurrency utilities [source/vstd/vstd.rs:34-94](). When importing `vstd::prelude::*`, Verus automatically includes core types, traits, and default broadcast axiom groups (such as `group_vstd_default`) into the SMT solver context [source/vstd/vstd.rs:105-162]().

```mermaid
graph LR
    subgraph Modules["Key Module Categories"]
        math["Mathematical Types<br/>seq, set, map, multiset"]
        rust_specs["Rust Type Specs<br/>std_specs, array, slice, string"]
        concurrency["Concurrency & Resources<br/>atomic, invariant, rwlock, pcm"]
        memory["Memory Management<br/>cell, layout, raw_ptr"]
    end
    vstd_root["source/vstd/vstd.rs"] --> math
    vstd_root --> rust_specs
    vstd_root --> concurrency
    vstd_root --> memory
```
**Module Organization Overview**

Sources: [source/vstd/vstd.rs:34-94](), [source/vstd/vstd.rs:105-162]()

---

## 6.1. Collections and Data Structures

Verus provides both pure mathematical collections (`Seq`, `Set`, `Map`, `Multiset`) used in specifications and verified specifications for standard Rust collections (`Vec`, slices `[T]`, arrays `[T; N]`, strings `str`, and hash/btree collections). These bridge executable Rust containers to mathematical models via the `View` trait.

For details on sequence operations, set theories, map/multiset axioms, vector methods, slices, arrays, and string handling, see [Collections and Data Structures](#6.1).

Sources: [source/vstd/seq.rs:1-10](), [source/vstd/std_specs/vec.rs:20-38]()

---

## 6.2. PCell and Memory Management

Memory management in Verus relies on explicit permission models, low-level pointers, and heap cells. `PCell` provides interior mutability with fractional or exclusive ownership tokens (`PointsTo`), ensuring memory safety and absence of data races at compile time without a garbage collector. Layout primitives and allocation APIs manage raw memory allocation and type layouts.

For detailed coverage of `PCell`, raw pointers, type layouts, memory allocation/deallocation, and `PointsTo` permissions, see [PCell and Memory Management](#6.2).

Sources: [source/vstd/cell.rs:1-30](), [source/vstd/layout.rs:1-20]()

---

## 6.3. External Type Specifications

To allow verified Verus code to interoperate with standard Rust libraries and unverified code, `vstd` uses external specifications. Attributes like `#[verifier::external_type_specification]`, `#[verifier::external_trait_specification]`, and `assume_specification` bind standard library types (such as `Option`, `Result`, iterators, formatting) and their methods to Verus specifications without requiring the original source code to be verified.

For comprehensive documentation on wrapping external types, traits, and trusted function specifications, see [External Type Specifications](#6.3).

Sources: [source/vstd/std_specs/vec.rs:20-25](), [source/vstd/std_specs/range.rs:11-18]()

---

## 6.4. Concurrency, Invariants, and Resources

Verus supports concurrent verification through atomic operations, ghost atomics (`atomic_ghost`), thread synchronization primitives (`rwlock`), and general-purpose resource algebras (`pcm`). Invariants (`open_invariant`) and invariant masks govern safe access to shared state across multiple execution threads and proof threads.

For deep dives into concurrency atomics, invariant nesting, lock specifications, and storage protocol resource algebras, see [Concurrency, Invariants, and Resources](#6.4).

Sources: [source/vstd/atomic.rs:1-30](), [source/vstd/invariant.rs:1-30](), [source/vstd/rwlock.rs:1-25]()

---

## 6.5. Arithmetic, Bits, and Views

Mathematical reasoning in `vstd` is supported by specialized arithmetic libraries (power, division/modulo, logarithms), bit-manipulation lemmas, UTF-8 and endianness utilities, and the foundational `View` and `DeepView` traits. These traits connect concrete executable types to abstract specifications.

For detailed explanations of arithmetic functions, bit-vector lemmas, view conversions, and deep views, see [Arithmetic, Bits, and Views](#6.5).

Sources: [source/vstd/arithmetic.rs:1-20](), [source/vstd/view.rs:1-30]()

---

# Page: Collections and Data Structures

# Collections and Data Structures

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [source/rust_verify_test/tests/arrays.rs](source/rust_verify_test/tests/arrays.rs)
- [source/rust_verify_test/tests/btree.rs](source/rust_verify_test/tests/btree.rs)
- [source/rust_verify_test/tests/hash.rs](source/rust_verify_test/tests/hash.rs)
- [source/rust_verify_test/tests/recursion.rs](source/rust_verify_test/tests/recursion.rs)
- [source/rust_verify_test/tests/slices.rs](source/rust_verify_test/tests/slices.rs)
- [source/rust_verify_test/tests/strings.rs](source/rust_verify_test/tests/strings.rs)
- [source/vstd/array.rs](source/vstd/array.rs)
- [source/vstd/bytes.rs](source/vstd/bytes.rs)
- [source/vstd/hash_map.rs](source/vstd/hash_map.rs)
- [source/vstd/hash_set.rs](source/vstd/hash_set.rs)
- [source/vstd/map.rs](source/vstd/map.rs)
- [source/vstd/map_lib.rs](source/vstd/map_lib.rs)
- [source/vstd/multiset.rs](source/vstd/multiset.rs)
- [source/vstd/relations.rs](source/vstd/relations.rs)
- [source/vstd/seq.rs](source/vstd/seq.rs)
- [source/vstd/seq_lib.rs](source/vstd/seq_lib.rs)
- [source/vstd/set.rs](source/vstd/set.rs)
- [source/vstd/set_lib.rs](source/vstd/set_lib.rs)
- [source/vstd/slice.rs](source/vstd/slice.rs)
- [source/vstd/std_specs/bits.rs](source/vstd/std_specs/bits.rs)
- [source/vstd/std_specs/btree.rs](source/vstd/std_specs/btree.rs)
- [source/vstd/std_specs/hash.rs](source/vstd/std_specs/hash.rs)
- [source/vstd/std_specs/range.rs](source/vstd/std_specs/range.rs)
- [source/vstd/std_specs/slice.rs](source/vstd/std_specs/slice.rs)
- [source/vstd/std_specs/vec.rs](source/vstd/std_specs/vec.rs)
- [source/vstd/std_specs/vecdeque.rs](source/vstd/std_specs/vecdeque.rs)
- [source/vstd/string.rs](source/vstd/string.rs)
- [source/vstd/vstd.rs](source/vstd/vstd.rs)

</details>



This page documents the collection types and data structures provided by `vstd`, Verus's standard library. It covers both specification-only collections (`Seq`, `Set`, `Map`, `Multiset`) used in ghost code and proofs, and executable collections (`Vec`, `Array`, `Slice`, `VecDeque`, `HashMap`, `HashSet`, `String`) that can be used in executable code with their formal specifications.

For information about memory management and pointer types like `PCell`, see [PCell and Memory Management](#6.2). For external specifications of standard library traits and types, see [External Type Specifications](#6.3).

Sources: [source/vstd/vstd.rs:1-164]()

## Collection Type Architecture

The `vstd` library provides two categories of collections that bridge executable runtime code and pure mathematical specifications:

1. **Spec Collections**: Pure mathematical collections defined over tracked/ghost data structures used only in specifications and proofs.
2. **Executable Collections**: Runtime collections (vectors, slices, arrays, hash maps) equipped with external type specifications and trait implementations that relate their runtime states to spec collections via the `View` trait.

Title: Collection Type Architecture and Code Entities
```mermaid
graph TB
    subgraph "SpecCollectionsSpace"
        Seq["Seq<A><br/>source/vstd/seq.rs"]
        Set["Set<A><br/>source/vstd/set.rs"]
        Map["Map<K, V><br/>source/vstd/map.rs"]
        Multiset["Multiset<A><br/>source/vstd/multiset.rs"]
    end
    
    subgraph "ExecCollectionsSpace"
        Vec["Vec<T, A><br/>source/vstd/std_specs/vec.rs"]
        Array["[T; N]<br/>source/vstd/array.rs"]
        Slice["[T]<br/>source/vstd/slice.rs"]
        HashMap["HashMap<K, V><br/>source/vstd/std_specs/hash.rs"]
        String["str / String<br/>source/vstd/string.rs"]
    end
    
    subgraph "SupportLibrariesSpace"
        SeqLib["seq_lib<br/>source/vstd/seq_lib.rs"]
        SetLib["set_lib<br/>source/vstd/set_lib.rs"]
        MapLib["map_lib<br/>source/vstd/map_lib.rs"]
    end
    
    Vec -->|"view() -> Seq<T>"| Seq
    Array -->|"view() -> Seq<T>"| Seq
    Slice -->|"view() -> Seq<T>"| Seq
    HashMap -->|"view() -> Map<K, V>"| Map
    String -->|"view() -> Seq<char>"| Seq
    
    Seq -.supports.-> SeqLib
    Set -.supports.-> SetLib
    Map -.supports.-> MapLib
```

Sources: [source/vstd/vstd.rs:34-94](), [source/vstd/vstd.rs:108-162]()

## Spec Collections

Spec collections are mathematical data structures that exist only in ghost code and specifications. They are defined using underlying structures like `SeqInner` and exposed through `vstd`.

### Seq<T> - Sequences

`Seq<T>` represents an immutable, finite sequence (indexed list) of elements. Under the hood, it wraps a tracked enum `SeqInner<A>` which uses a recursive definition (`Nil` and `Cons`) to enable verification of sequence operations and termination checking [source/vstd/seq.rs:11-16]().

**Key Operations:**
- `Seq::empty()` - Creates an empty sequence
- `len()` - Returns the length as a `nat`
- `index(i: int) -> T` or `s[i]` - Accesses elements with preconditions `0 <= i < len()` [source/vstd/seq.rs:32-35]()
- `push(value: T)` - Appends an element, returning a new `SeqInner` [source/vstd/seq.rs:77-87]()
- `subrange(start: int, end: int)` - Extracts a subsegment [source/vstd/seq.rs:109-132]()
- `update(i: int, value: T)` - Replaces an element at index `i` [source/vstd/seq.rs:89-107]()

**Module Location:** `vstd::seq`, with higher-level combinators in `vstd::seq_lib` (such as `map`, `filter`, and `sort_by`) [source/vstd/seq_lib.rs:21-200]()

Sources: [source/vstd/seq.rs:11-160](), [source/vstd/seq_lib.rs:21-200]()

### Set<T> - Mathematical Sets

`Set<T>` represents an unordered, mathematical set of elements. Sets are extensional (`=~=`), meaning two sets are equal if and only if they contain the exact same elements.

**Key Operations:**
- `Set::empty()` - Creates an empty set
- `contains(value: T) -> bool` - Membership test
- `insert(value: T)` / `remove(value: T)` - Set modification operators returning new sets
- `union`, `intersect`, `difference` - Set algebra operators
- `map`, `map_by`, `map_flatten_by` - Higher-level transformations defined in `vstd::set_lib` [source/vstd/set_lib.rs:19-147]()

**Module Location:** `vstd::set` and `vstd::set_lib`

Sources: [source/vstd/set_lib.rs:19-147]()

### Map<K, V> - Finite Maps

`Map<K, V>` represents a finite map from keys to values, behaving like a mathematical function with a finite domain (`dom()`).

**Key Operations:**
- `Map::empty()` - Empty map construction
- `dom()` - Returns the `Set<K>` domain of active keys
- `index(key: K) -> V` or `m[key]` - Key lookup requiring membership in domain
- `insert(key: K, value: V)` / `remove(key: K)` - Functional map updates

**Module Location:** `vstd::map` and `vstd::map_lib`

Sources: [source/vstd/vstd.rs:64-65]()

### Multiset<T> - Multisets

`Multiset<T>` represents a collection where elements can appear multiple times, tracking exact frequencies via integer/natural counts.

**Key Operations:**
- `Multiset::empty()` - Empty multiset
- `count(value: T) -> nat` - Frequency query
- `insert(value: T)` - Increment count
- `add` / `sub` - Multiset combination operations

**Module Location:** `vstd::multiset` and `vstd::multiset_lib`

Sources: [source/vstd/vstd.rs:68-69]()

## Executable Collections

Executable collections connect standard Rust data structures to their spec-level abstractions using external specifications, traits, and `View` implementations.

### Vec<T> - Vectors

`Vec<T>` is Verus's specification for standard growable vectors (`alloc::vec::Vec`), wrapped via an external type specification `ExVec<T, A>` [source/vstd/std_specs/vec.rs:20-25]().

**View Relationship:**
```rust
impl<T, A: Allocator> View for Vec<T, A> { type V = Seq<T>; ... }
```

**Specified Operations:**
- `Vec::new()` / `Vec::new_in()` / `Vec::with_capacity()` - Ensure resulting vector view is `Seq::empty()` [source/vstd/std_specs/vec.rs:100-123]()
- `push(&mut self, value: T)` - Ensures `final(vec)@ == old(vec)@.push(value)` [source/vstd/std_specs/vec.rs:141-144]()
- `pop(&mut self)` - Returns `Option<T>` and drops the last element from the sequence [source/vstd/std_specs/vec.rs:146-152]()
- `vec[i]` (via `vec_index` / `vec_index_mut`) - Requires `i < vec.view().len()` and returns the element at index `i as int` [source/vstd/std_specs/vec.rs:51-78]()

Sources: [source/vstd/std_specs/vec.rs:20-213]()

### Arrays and Slices

Rust fixed-size arrays `[T; N]` and slices `&[T]` / `&mut [T]` implement `View` with `V = Seq<T>` [source/vstd/array.rs:15-21](), [source/vstd/slice.rs:13-17]().

**Array Specifications:**
- Array length matches constant `N` via `array_len_matches_n` [source/vstd/array.rs:85-88]()
- Indexing and updating map directly to sequence updates (`spec_array_update`) [source/vstd/array.rs:157-164]()
- Coercions between arrays and slices are supported via `array_as_slice` [source/vstd/array.rs:112-121]()

**Slice Specifications:**
- Slice indexing is mediated through `SliceIndexSpec` and `SliceIndexSpecImpl` implementations for `usize` and range types (`Range<usize>`, `RangeTo<usize>`, etc.) [source/vstd/std_specs/slice.rs:17-110]()
- Mutations via slice index assignment update the underlying sequence view correctly [source/vstd/slice.rs:48-58]()

Sources: [source/vstd/array.rs:9-212](), [source/vstd/slice.rs:11-221](), [source/vstd/std_specs/slice.rs:1-183]()

### Strings and Character Sequences

`str` and `String` implement views mapping to `Seq<char>` and maintain UTF-8 validity invariants [source/vstd/string.rs:36-40]().

**Key Operations & Specifications:**
- `str::len()` - Returns byte length (`spec_bytes().len()`) [source/vstd/string.rs:132-135]()
- `str::is_ascii()` - Verifies ASCII character constraints [source/vstd/string.rs:76-78]()
- `str::split_at()` - Preserves character boundaries and byte slice ranges [source/vstd/string.rs:152-158]()
- `StrSliceExecFns` trait provides helper methods like `unicode_len()`, `get_char()`, and `substring_ascii()` [source/vstd/string.rs:192-205]()

Sources: [source/vstd/string.rs:36-233]()

### Hash and BTree Collections

Standard library `HashMap`, `HashSet`, `BTreeMap`, and `BTreeSet` receive external specifications in `vstd::std_specs::hash` and `vstd::std_specs::btree`.

- **Key Model:** Hash maps require key types to obey `obeys_key_model::<Key>()`, ensuring deterministic hashing and equivalence matching executable `==` [source/vstd/std_specs/hash.rs:89-108]().
- Primitive types and `Box`es thereof have broadcast proofs establishing that they satisfy the key model automatically [source/vstd/std_specs/hash.rs:109-203]().

Sources: [source/vstd/std_specs/hash.rs:1-203]()

## The View Pattern and Lowering Mechanics

The `View` trait serves as the primary bridge between executable code entities and mathematical spec entities.

Title: View and Index Lowering Architecture
```mermaid
graph LR
    subgraph "ExecCollectionSpace"
        VecObj["Vec<T, A><br/>source/vstd/std_specs/vec.rs"]
        SliceObj["[T]<br/>source/vstd/slice.rs"]
    end
    
    subgraph "ViewResolution"
        ViewTrait["View::view(&self)<br/>source/vstd/view.rs"]
    end
    
    subgraph "SpecCollectionSpace"
        SeqModel["Seq<T><br/>source/vstd/seq.rs"]
        SeqInnerModel["SeqInner<A><br/>source/vstd/seq.rs"]
    end
    
    VecObj -->|"invokes view()"| ViewTrait
    SliceObj -->|"invokes view()"| ViewTrait
    ViewTrait -->|"evaluates to"| SeqModel
    SeqModel -->|"backed by"| SeqInnerModel
```

Sources: [source/vstd/view.rs](), [source/vstd/seq.rs:11-55]()

## Index Operations and Bounds Checking

All collection indexing operations (`vec[i]`, `slice[i]`, `array[i]`) require bounds checking at verification time.

- **Precondition Generation:** When an indexing expression is translated, Verus generates a proof obligation requiring that the index is strictly less than the length of the collection view.
- **Slice Indexing Implementation:** Slice indexing uses the `SliceIndex` trait mapped via `SliceIndexSpecImpl`, which establishes `in_bounds` and `index_postcondition` checks [source/vstd/std_specs/slice.rs:17-36]().

Sources: [source/vstd/std_specs/vec.rs:51-78](), [source/vstd/std_specs/slice.rs:17-36]()

## Broadcast Groups for Collection Axioms

To prevent proof clutter, `vstd` groups commonly required axioms and lemmas into broadcast groups that are imported automatically via `group_vstd_default`:
- `seq::group_seq_lemmas` [source/vstd/vstd.rs:112]()
- `set::group_set_lemmas` [source/vstd/vstd.rs:115]()
- `map::group_map_lemmas` [source/vstd/vstd.rs:114]()
- `slice::group_slice_axioms` [source/vstd/vstd.rs:127]()
- `array::group_array_axioms` [source/vstd/array.rs:202-212]()

Sources: [source/vstd/vstd.rs:107-162](), [source/vstd/array.rs:202-212]()

---

# Page: PCell and Memory Management

# PCell and Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/doubly_linked.rs](examples/doubly_linked.rs)
- [examples/doubly_linked_xor.rs](examples/doubly_linked_xor.rs)
- [examples/extensionality.rs](examples/extensionality.rs)
- [examples/guide/lib_examples.rs](examples/guide/lib_examples.rs)
- [source/docs/guide/src/interior_mutability.md](source/docs/guide/src/interior_mutability.md)
- [source/docs/guide/src/pervasive.md](source/docs/guide/src/pervasive.md)
- [source/docs/guide/src/spec_lib.md](source/docs/guide/src/spec_lib.md)
- [source/rust_verify/src/rust_intrinsics_to_vir.rs](source/rust_verify/src/rust_intrinsics_to_vir.rs)
- [source/rust_verify_test/tests/layout.rs](source/rust_verify_test/tests/layout.rs)
- [source/rust_verify_test/tests/raw_ptrs.rs](source/rust_verify_test/tests/raw_ptrs.rs)
- [source/rust_verify_test/tests/sets.rs](source/rust_verify_test/tests/sets.rs)
- [source/vstd/cell.rs](source/vstd/cell.rs)
- [source/vstd/cell/invcell.rs](source/vstd/cell/invcell.rs)
- [source/vstd/cell/pcell.rs](source/vstd/cell/pcell.rs)
- [source/vstd/cell/pcell_maybe_uninit.rs](source/vstd/cell/pcell_maybe_uninit.rs)
- [source/vstd/imap.rs](source/vstd/imap.rs)
- [source/vstd/layout.rs](source/vstd/layout.rs)
- [source/vstd/raw_ptr.rs](source/vstd/raw_ptr.rs)
- [source/vstd/resource/lib.rs](source/vstd/resource/lib.rs)
- [source/vstd/simple_pptr.rs](source/vstd/simple_pptr.rs)
- [source/vstd/std_specs/maybe_uninit.rs](source/vstd/std_specs/maybe_uninit.rs)
- [source/vstd/tokens.rs](source/vstd/tokens.rs)

</details>



## Purpose and Scope

This page documents Verus's `PCell<V>` type, raw pointer support, and memory layout specifications. `PCell` (Permissioned Cell) is the primitive verified cell type in Verus, providing interior mutability with compile-time verification guarantees. Unlike Rust's `RefCell` or `Cell`, `PCell` uses ghost permission tokens (`PointsTo`) to track ownership and state without runtime overhead.

This page also covers memory layout specifications including `size_of`, `align_of`, memory allocation/deallocation primitives, and layout axioms for reasoning about memory footprints and alignment constraints.

---

## PCell and Raw Pointer Architecture Overview

Verus provides two main abstractions for verified memory management:
1. **`PCell<V>`**: High-level permissioned cells that can be moved and referenced via `CellId`.
2. **Raw Pointers with `PointsTo<V>`**: Low-level heap pointers (`*mut T` / `*const T`) with fixed addresses and explicit provenance models.

**Title: Memory Management Architecture in Verus**

```mermaid
graph TB
    subgraph "PCell System"
        PCell["PCell&lt;T&gt;<br/>source/vstd/cell/pcell.rs"]
        PCellPointsTo["PointsTo&lt;T&gt;<br/>source/vstd/cell/pcell.rs"]
        CellId["CellId<br/>source/vstd/cell/mod.rs"]
    end
    
    subgraph "Raw Pointer System"
        RawPtr["*mut T / *const T<br/>source/vstd/raw_ptr.rs"]
        PtrData["PtrData&lt;T&gt;<br/>source/vstd/raw_ptr.rs"]
        RawPointsTo["raw_ptr::PointsTo&lt;T&gt;<br/>source/vstd/raw_ptr.rs"]
    end
    
    subgraph "Memory and Layout"
        Layout["layout_for_type_is_valid<br/>source/vstd/layout.rs"]
        MemContents["MemContents&lt;T&gt;<br/>source/vstd/raw_ptr.rs"]
    end
    
    PCell -->|"has id()"| CellId
    PCellPointsTo -->|"references"| CellId
    PCellPointsTo -->|"tracks value"| MemContents
    
    RawPtr -->|"has metadata"| PtrData
    RawPointsTo -->|"tracks contents"| MemContents
    
    Layout -->|"bounds"| RawPtr
```

Sources: [source/vstd/cell/pcell.rs:81-105](), [source/vstd/raw_ptr.rs:88-95](), [source/vstd/layout.rs:116-128]()

---

## `PCell<T>` Type

`PCell<T>` is defined as a wrapper around `ManuallyDrop<UnsafeCell<T>>` to prevent automatic dropping of contents without permission validation [source/vstd/cell/pcell.rs:81-87]():

```rust
pub struct PCell<T: ?Sized> {
    ucell: ManuallyDrop<UnsafeCell<T>>,
}
```

### Key Properties

| Property | Description |
|----------|-------------|
| **No Fixed Address** | `PCell` can be moved; its `id()` is not a memory address [source/vstd/cell/pcell.rs:28-31]() |
| **Always Sync/Send** | Safe to share across threads (access controlled by `PointsTo`) [source/vstd/cell/pcell.rs:89-94]() |
| **Zero Runtime Cost** | No runtime checks like `RefCell`; verification happens at compile-time |
| **ManuallyDrop Semantics** | Does not drop contents on scope exit; requires explicit `into_inner` [source/vstd/cell/pcell.rs:43-48]() |

Sources: [source/vstd/cell/pcell.rs:13-79]()

---

## PCell Operations

### State Transitions

**Title: PCell State Transition Operations**

```mermaid
stateDiagram-v2
    [*] --> Init: PCell::new(v)
    Init --> Init: cell.borrow(perm)
    Init --> Init: cell.borrow_mut(perm)
    Init --> [*]: cell.into_inner(perm)
```

Sources: [source/vstd/cell/pcell.rs:134-188]()

### Methods on `PCell<T>`

* **`PCell::new(v)`**: Constructs a new `PCell` with a fresh `CellId` and returns it alongside a tracked `PointsTo<T>` token [source/vstd/cell/pcell.rs:138-150]().
* **`PCell::borrow(&self, Tracked(perm))`**: Takes a shared reference using the shared `PointsTo<T>` permission [source/vstd/cell/pcell.rs:152-164]().
* **`PCell::borrow_mut(&self, Tracked(perm))`**: Takes a mutable reference using a mutable `PointsTo<T>` permission [source/vstd/cell/pcell.rs:166-180]().
* **`PCell::into_inner(self, Tracked(perm))`**: Consumes the cell and permission token to extract the inner value `T` [source/vstd/cell/pcell.rs:182-188]().

Sources: [source/vstd/cell/pcell.rs:134-188]()

---

## PointsTo<T> Permission Token

The `PointsTo<T>` type is a tracked ghost-mode permission token controlling access to a `PCell<T>` [source/vstd/cell/pcell.rs:96-105]():

```rust
pub tracked struct PointsTo<T: ?Sized> {
    phantom: PhantomData<T>,
    no_copy: NoCopy,
}
```

### Axioms and Methods

```rust
impl<T: ?Sized> PointsTo<T> {
    pub uninterp spec fn id(&self) -> CellId;
    pub uninterp spec fn value(&self) -> &T;

    pub axiom fn is_exclusive(tracked &mut self, tracked other: &PointsTo<T>)
        ensures *final(self) == *old(self), final(self).id() != other.id();

    pub axiom fn borrow(tracked &self) -> (tracked t: &T)
        ensures t == self.value();

    pub axiom fn borrow_mut(tracked &mut self) -> (tracked t: &mut T);
}
```

Sources: [source/vstd/cell/pcell.rs:107-132]()

---

## Memory Layout Specifications

Verus provides specification functions and execution lemmas to reason about type sizes, alignments, and memory layout validity [source/vstd/layout.rs:13-128]().

### Core Layout Functions

**Title: Memory Layout Specification Flow**

```mermaid
graph TB
    subgraph "Layout Spec"
        SizeOf["size_of&lt;V&gt;()<br/>source/vstd/layout.rs"]
        AlignOf["align_of&lt;V&gt;()<br/>source/vstd/layout.rs"]
        ValidLayout["valid_layout(size, align)<br/>source/vstd/layout.rs"]
    end
    
    subgraph "Layout Verification"
        LayoutValid["layout_for_type_is_valid&lt;V&gt;()<br/>source/vstd/layout.rs"]
        LayoutVal["layout_for_val_is_valid&lt;V&gt;()<br/>source/vstd/layout.rs"]
    end
    
    SizeOf --> ValidLayout
    AlignOf --> ValidLayout
    LayoutValid -->|"ensures"| ValidLayout
    LayoutVal -->|"ensures"| ValidLayout
```

Sources: [source/vstd/layout.rs:13-15](), [source/vstd/layout.rs:116-151]()

### Layout Validity Conditions

```rust
pub open spec fn valid_layout(size: usize, align: usize) -> bool {
    is_pow2(align as int) && size <= isize::MAX as int - (isize::MAX as int % align as int)
}
```

Sources: [source/vstd/layout.rs:13-15]()

---

## Raw Pointers and Memory Management

Low-level raw pointers (`*mut T` and `*const T`) in `source/vstd/raw_ptr.rs` model Rust's abstract machine pointers, tracking address, provenance, and metadata [source/vstd/raw_ptr.rs:7-95]().

### Pointer Model Components

* **`Provenance`**: Abstract token representing pointer provenance [source/vstd/raw_ptr.rs:62-68]().
* **`Metadata<T>`**: Pointee metadata (trivial for sized types, `usize` for slices/str) [source/vstd/raw_ptr.rs:77-87]().
* **`PtrData<T>`**: Struct containing `addr`, `provenance`, and `metadata` [source/vstd/raw_ptr.rs:90-95]().
* **`PointsTo<T>`**: Tracked permission to access typed, possibly-initialized memory [source/vstd/raw_ptr.rs:143-148]().

Sources: [source/vstd/raw_ptr.rs:1-179]()

---

## Global Layout Directives

Verus supports global layout declarations to fix architecture-specific constraints during verification [source/rust_verify_test/tests/layout.rs:149-171]().

```rust
global size_of usize == 8; // 64-bit architecture
global size_of usize == 4; // 32-bit architecture
```

Sources: [source/rust_verify_test/tests/layout.rs:149-171]()

---

# Page: External Type Specifications

# External Type Specifications

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/std_test/num.rs](examples/std_test/num.rs)
- [source/docs/guide/src/container_bst_clone.md](source/docs/guide/src/container_bst_clone.md)
- [source/docs/guide/src/external_trait_specifications.md](source/docs/guide/src/external_trait_specifications.md)
- [source/docs/guide/src/induction.md](source/docs/guide/src/induction.md)
- [source/docs/guide/src/lex_mutual.md](source/docs/guide/src/lex_mutual.md)
- [source/docs/guide/src/recursion.md](source/docs/guide/src/recursion.md)
- [source/docs/guide/src/recursion_loops.md](source/docs/guide/src/recursion_loops.md)
- [source/docs/guide/src/spec-operator-precedence.md](source/docs/guide/src/spec-operator-precedence.md)
- [source/docs/guide/src/while.md](source/docs/guide/src/while.md)
- [source/rust_verify/src/boundary_suggestions.rs](source/rust_verify/src/boundary_suggestions.rs)
- [source/rust_verify_test/tests/boundary_suggestions.rs](source/rust_verify_test/tests/boundary_suggestions.rs)
- [source/rust_verify_test/tests/external_fn_specification.rs](source/rust_verify_test/tests/external_fn_specification.rs)
- [source/rust_verify_test/tests/std.rs](source/rust_verify_test/tests/std.rs)
- [source/rust_verify_test/tests/unwind.rs](source/rust_verify_test/tests/unwind.rs)
- [source/vstd/std_specs/core.rs](source/vstd/std_specs/core.rs)
- [source/vstd/std_specs/mod.rs](source/vstd/std_specs/mod.rs)
- [source/vstd/std_specs/num.rs](source/vstd/std_specs/num.rs)

</details>



## Purpose and Scope

External Type Specifications enable Verus to interface with unverified Rust code by providing verification semantics for types, traits, and functions defined outside the verification boundary. The primary use case is specifying behavior of Rust standard library types (`Option`, `Result`, `Vec`, `VecDeque`, etc.) and traits (`Deref`, `Clone`, `From`, etc.) without modifying their implementations.

These specifications form a trust boundary: Verus assumes the specifications are correct and uses them during verification, but does not verify the external implementations themselves. The external code must be marked with attributes like `#[verifier::external]` or be in the Rust standard library.

This page documents core mechanisms for interfacing with external code:
- `#[verifier::external_type_specification]` — Specify verification semantics for external types [source/vstd/std_specs/core.rs:137-148]()
- `#[verifier::external_trait_specification]` — Specify verification semantics for external traits [source/vstd/std_specs/core.rs:7-100]()
- `assume_specification[...]` — Provide pre/postconditions for external functions [source/vstd/std_specs/core.rs:129-135]()
- `#[verifier::external_fn_specification]` — Alternative syntax for function specifications [source/rust_verify_test/tests/external_fn_specification.rs:15-21]()
- Boundary suggestion generation via `source/rust_verify/src/boundary_suggestions.rs` [source/rust_verify/src/boundary_suggestions.rs:18-38]()

For vstd's verified collections (Seq, Set, Map), see [Collections and Data Structures](#6.1). For memory specifications, see [PCell and Memory Management](#6.2).

Sources: [source/vstd/std_specs/mod.rs:1-39](), [source/vstd/std_specs/core.rs:7-148](), [source/rust_verify/src/boundary_suggestions.rs:18-38]()

## Architecture Overview

This diagram bridges natural language concepts of external interface specifications to the actual code entities and functions responsible for parsing, suggesting, and translating them within `rust_verify` and `vstd`.

Title: "External Specification Code Entity Architecture"

```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        ExtType[""External Type Spec""]
        ExtTrait[""External Trait Spec""]
        FnAssume[""Function Assume Spec""]
    end

    subgraph "CodeEntitySpaceRustVerify"
        SuggestMod[""source/rust_verify/src/boundary_suggestions.rs:build_boundary_suggestion""]
        TypeSugg[""source/rust_verify/src/boundary_suggestions.rs:build_external_type_suggestion""]
        FnSugg[""source/rust_verify/src/boundary_suggestions.rs:build_fn_assume_specification_suggestion""]
        VisCheck[""source/rust_verify/src/boundary_suggestions.rs:check_visibilities""]
    end

    subgraph "CodeEntitySpaceVStd"
        CoreSpecs[""source/vstd/std_specs/core.rs""]
        VecDeqSpecs[""source/vstd/std_specs/vecdeque.rs""]
        NumSpecs[""source/vstd/std_specs/num.rs""]
    end

    ExtType --> TypeSugg
    ExtTrait --> CoreSpecs
    FnAssume --> FnSugg
    TypeSugg --> SuggestMod
    FnSugg --> SuggestMod
    FnSugg --> VisCheck
    CoreSpecs --> CoreSpecs
    VecDeqSpecs --> VecDeqSpecs
    NumSpecs --> NumSpecs

    style SuggestMod fill:#fff4e1
    style CoreSpecs fill:#e8f5e9
    style VisCheck fill:#e1f5ff
```

**Architecture of External Specifications**: External specifications create a trust boundary between unverified Rust code and Verus verification. Specifications in `vstd::std_specs` provide verification semantics that are assumed (not verified) to match the behavior of external implementations. When users interact with unverified code, `source/rust_verify/src/boundary_suggestions.rs` automatically constructs helper suggestions via `build_boundary_suggestion`.

Sources: [source/rust_verify/src/boundary_suggestions.rs:18-38](), [source/vstd/std_specs/core.rs:1-203](), [source/vstd/std_specs/mod.rs:1-39]()

## Specification Mechanisms

Verus provides primary mechanisms for specifying external code:

| Mechanism | Attribute/Syntax | Purpose | Example File Reference |
|-----------|------------------|---------|------------------------|
| **External Type Specification** | `#[verifier::external_type_specification]` | Define View and verification semantics for external type | `ExOption<V>` for `core::option::Option<V>` [source/vstd/std_specs/core.rs:140-143]() |
| **External Trait Specification** | `#[verifier::external_trait_specification]` | Specify verification semantics for external trait | `ExDeref` for `core::ops::Deref` [source/vstd/std_specs/core.rs:30-36]() |
| **Assume Specification (Function)** | `pub assume_specification[Type::method]` | Provide pre/postconditions for external function | `core::mem::swap::<T>` [source/vstd/std_specs/core.rs:129-135]() |
| **External Function Specification** | `#[verifier::external_fn_specification]` | Alternative syntax for specifying external function in impl block | [source/rust_verify_test/tests/external_fn_specification.rs:15-21]() |
| **Boundary Suggestions** | `build_boundary_suggestion` | Automatically suggest specifications for missing externals | [source/rust_verify/src/boundary_suggestions.rs:18-38]() |

Sources: [source/vstd/std_specs/core.rs:30-143](), [source/rust_verify/src/boundary_suggestions.rs:18-38](), [source/rust_verify_test/tests/external_fn_specification.rs:15-21]()

## External Type Specifications

### Basic Pattern & Boundary Suggestions

External type specifications use the `#[verifier::external_type_specification]` attribute to create a wrapper type that defines verification semantics [source/vstd/std_specs/core.rs:137-148](). 

When unverified external types are referenced, Verus can automatically generate boilerplate specifications using `build_external_type_suggestion` in `source/rust_verify/src/boundary_suggestions.rs`:

```rust
pub(crate) fn build_external_type_suggestion<'tcx>(
    ctxt: &Context<'tcx>,
    external_def_id: DefId,
    path: &Arc<vir::ast::PathX>,
) -> Result<String, VirErr>
```
[source/rust_verify/src/boundary_suggestions.rs:39-43]()

This function inspects generics, region renamers, and predicates to emit a valid `#[verifier::external_type_specification]` struct declaration [source/rust_verify/src/boundary_suggestions.rs:47-107]().

Sources: [source/rust_verify/src/boundary_suggestions.rs:39-107](), [source/vstd/std_specs/core.rs:137-148]()

### Core Type Specifications

#### Option<T> and Result<T, E>

[source/vstd/std_specs/core.rs:140-148]() defines specifications for `Option` and `Result`:

```rust
#[verifier::external_type_specification]
#[verifier::accept_recursive_types(V)]
#[verifier::ext_equal]
pub struct ExOption<V>(core::option::Option<V>);

#[verifier::external_type_specification]
#[verifier::accept_recursive_types(T)]
#[verifier::reject_recursive_types_in_ground_variants(E)]
pub struct ExResult<T, E>(core::result::Result<T, E>);
```

Key attributes:
- `accept_recursive_types(...)`: Allows nested/recursive structures.
- `ext_equal`: Uses extensional equality (structural equality).
- `reject_recursive_types_in_ground_variants(...)`: Restricts recursion in non-generic positions.

Sources: [source/vstd/std_specs/core.rs:140-148]()

## External Trait Specifications

### Basic Pattern

External trait specifications define verification semantics for traits defined outside Verus [source/vstd/std_specs/core.rs:7-114]().

Title: "External Trait Code Entity Flow"

```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        TraitSpecReq[""Define trait specification with requires/ensures""]
        TraitExtReq[""Define extension trait with helper spec functions""]
    end

    subgraph "CodeEntitySpaceVStdCore"
        ExDerefTrait[""source/vstd/std_specs/core.rs:ExDeref""]
        ExIndexTrait[""source/vstd/std_specs/core.rs:ExIndex""]
        ExPartialEq[""source/vstd/std_specs/num.rs:PartialEqSpecImpl""]
    end

    subgraph "CodeEntitySpaceRustVerify"
        TraitResolution[""Trait Resolution & Associated Types""]
    end

    TraitSpecReq --> ExDerefTrait
    TraitSpecReq --> ExIndexTrait
    TraitExtReq --> ExPartialEq
    ExDerefTrait --> TraitResolution
    ExIndexTrait --> TraitResolution

    style ExDerefTrait fill:#fff4e1
    style ExIndexTrait fill:#e8f5e9
    style TraitResolution fill:#e1f5ff
```

**External Trait Specification Pattern**: Traits are specified using a wrapper trait that declares `type ExternalTraitSpecificationFor: ActualTrait`, optionally with extension traits for additional spec methods [source/vstd/std_specs/core.rs:8-60]().

Sources: [source/vstd/std_specs/core.rs:8-60](), [source/vstd/std_specs/num.rs:38-78]()

### Core and Num Trait Specifications

[source/vstd/std_specs/core.rs:30-70]() specifies `Deref`, `DerefMut`, `Index`, and `IndexMut`:

```rust
#[verifier::external_trait_specification]
pub trait ExDeref: PointeeSized {
    type ExternalTraitSpecificationFor: core::ops::Deref;
    type Target: ?Sized;
    fn deref(&self) -> &Self::Target;
}

#[verifier::external_trait_specification]
#[verifier::external_trait_extension(IndexSpec via IndexSpecImpl)]
pub trait ExIndex<Idx> where Idx: ?Sized {
    type ExternalTraitSpecificationFor: core::ops::Index<Idx>;
    type Output: ?Sized;
    spec fn index_req(&self, index: &Idx) -> bool;
    fn index(&self, index: Idx) -> (output: &Self::Output) where Idx: Sized
        requires self.index_req(&index);
}
```

Numeric types implement specialized spec traits like `PartialEqSpecImpl`, `OrdSpecImpl`, etc., in `source/vstd/std_specs/num.rs` [source/vstd/std_specs/num.rs:38-78]().

Sources: [source/vstd/std_specs/core.rs:30-70](), [source/vstd/std_specs/num.rs:38-78]()

## Function Specifications with assume_specification and external_fn_specification

### assume_specification Syntax

The `assume_specification` construct provides pre/postconditions for external functions without modifying their implementations [source/vstd/std_specs/core.rs:129-135](). For example, `core::mem::swap`:

```rust
pub assume_specification<T>[ core::mem::swap::<T> ](a: &mut T, b: &mut T)
    ensures
        *final(a) == *old(b),
        *final(b) == *old(a),
    opens_invariants none
    no_unwind
;
```
[source/vstd/std_specs/core.rs:129-135]()

### Boundary Suggestions for Functions

When calling unverified functions without specifications, `source/rust_verify/src/boundary_suggestions.rs` builds function assume-specification suggestions [source/rust_verify/src/boundary_suggestions.rs:30-32] via `build_fn_assume_specification_suggestion` [source/rust_verify/src/boundary_suggestions.rs:134-141](). It checks argument visibilities and generates signature templates.

Sources: [source/rust_verify/src/boundary_suggestions.rs:30-141](), [source/vstd/std_specs/core.rs:129-135]()

### external_fn_specification Attribute

The `#[verifier::external_fn_specification]` attribute provides an alternative syntax for specifying external functions or methods in trait implementations [source/rust_verify_test/tests/external_fn_specification.rs:15-21]().

If a trait implementation is marked `#[verifier::external]`, all methods in that block must be given explicit specifications using `external_fn_specification`, or Verus reports an error [source/rust_verify_test/tests/external_fn_specification.rs:6-125]().

Sources: [source/rust_verify_test/tests/external_fn_specification.rs:6-125]()

## Autospec with when_used_as_spec

Functions can be marked with `#[verifier::when_used_as_spec(...)]` to bridge executable function calls with specification-mode equivalents [source/vstd/std_specs/core.rs:162-186](). For instance, `core::intrinsics::likely`:

```rust
pub assume_specification[ core::intrinsics::likely ](b: bool) -> (c: bool)
    ensures
        c == b,
;
```
[source/vstd/std_specs/core.rs:162-165]()

And standard library boolean `then` combinator:
```rust
pub assume_specification<T, F: FnOnce() -> T>[ bool::then ](b: bool, f: F) -> (ret: Option<T>)
    requires
        b ==> f.requires(()),
    ensures
        if b {
            ret.is_some() && f.ensures((), ret.unwrap())
        } else {
            ret.is_none()
        },
;
```
[source/vstd/std_specs/core.rs:172-181]()

Sources: [source/vstd/std_specs/core.rs:162-181]()

## Integration with vstd

### Module Organization

The standard library specifications are organized under `source/vstd/std_specs/` [source/vstd/std_specs/mod.rs:1-30]() containing modules like `core.rs`, `num.rs`, `vec.rs`, `clone.rs`, `cmp.rs`, etc. These are automatically included when importing `vstd::prelude::*`.

Sources: [source/vstd/std_specs/mod.rs:1-30]()

---

# Page: Concurrency, Invariants, and Resources

# Concurrency, Invariants, and Resources

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [source/rust_verify_test/tests/atomic_lib.rs](source/rust_verify_test/tests/atomic_lib.rs)
- [source/rust_verify_test/tests/cell_lib.rs](source/rust_verify_test/tests/cell_lib.rs)
- [source/rust_verify_test/tests/logatom.rs](source/rust_verify_test/tests/logatom.rs)
- [source/rust_verify_test/tests/open_invariant.rs](source/rust_verify_test/tests/open_invariant.rs)
- [source/rustc_mir_build_additional_files/verus_builder.rs](source/rustc_mir_build_additional_files/verus_builder.rs)
- [source/vir/src/inv_masks.rs](source/vir/src/inv_masks.rs)
- [source/vstd/atomic.rs](source/vstd/atomic.rs)
- [source/vstd/atomic_ghost.rs](source/vstd/atomic_ghost.rs)
- [source/vstd/invariant.rs](source/vstd/invariant.rs)
- [source/vstd/resource/algebra.rs](source/vstd/resource/algebra.rs)
- [source/vstd/resource/mod.rs](source/vstd/resource/mod.rs)
- [source/vstd/resource/pcm.rs](source/vstd/resource/pcm.rs)
- [source/vstd/resource/relations.rs](source/vstd/resource/relations.rs)
- [source/vstd/resource/storage_protocol.rs](source/vstd/resource/storage_protocol.rs)

</details>



The Verus concurrency verification framework enables formal verification of multi-threaded Rust code using separation logic, thread-safe invariants, and resource algebras. These capabilities are housed in the `vstd` standard library, leveraging `Tracked` ghost state, invariant blocks, atomic wrappers, and protocol libraries.

---

## 1. Low-Level Atomics and `PAtomic`

Verus separates raw atomic memory locations from their verification permissions. Standard Rust atomics (`AtomicU64`, `AtomicU32`, etc.) are wrapped into verified counterparts (`PAtomicU64`, `PAtomicU32`, etc.) [source/vstd/atomic.rs:18-50]().

To access or mutate an atomic cell, a client must hold a `Tracked` permission token (`$p_ident`), which establishes ownership and associates the value with a unique identifier (`AtomicCellId`) [source/vstd/atomic.rs:51-96]().

### Key Code Entities
* `$at_ident` (e.g., `PAtomicU64`): The underlying atomic struct wrapping core synchronization primitives [source/vstd/atomic.rs:55-58]().
* `$p_ident` (e.g., `PAtomicU64Permission`): A `tracked` struct representing permission to access the atomic location [source/vstd/atomic.rs:60-64]().
* `load`, `store`, `compare_exchange`, `swap`: Sequentially consistent atomic operations requiring/ensuring valid permissions [source/vstd/atomic.rs:150-198]().

```mermaid
title "Atomic and Permission Data Flow"
graph TD
    subgraph "Execution Space"
        A["PAtomicU64"]
    end
    subgraph "Ghost Space"
        B["Tracked<PAtomicU64Permission>"]
    end
    A -->|"Load / Store / Swap"| B
    B -->|"view() -> PAtomicData"| C["Atomic Cell ID & Value"]
```
*Sources: [source/vstd/atomic.rs:51-198]()*

---

## 2. Higher-Level Atomics with Ghost State (`atomic_ghost`)

For concurrent algorithms requiring custom ghost state coupled with atomic values, Verus provides the `atomic_ghost` library [source/vstd/atomic_ghost.rs:1-10](). 

This system bundles a `PAtomic` cell inside an `AtomicInvariant`, combining the physical memory location with arbitrary user-defined ghost state governed by an `AtomicInvariantPredicate` [source/vstd/atomic_ghost.rs:17-51]().

```mermaid
title "Atomic Ghost Architecture"
graph TD
    A["AtomicU64<K, G, Pred>"] --> B["patomic: PAtomicU64"]
    A --> C["atomic_inv: Tracked<AtomicInvariant>"]
    C --> D["Invariant Predicate: AtomicInvariantPredicate"]
    D --> E["Maps Physical Value & Ghost State G"]
```
*Sources: [source/vstd/atomic_ghost.rs:17-61]()*

---

## 3. Invariants and Invariant Masks

Invariants provide interior mutability for ghost objects (`tracked` types) [source/vstd/invariant.rs:82-140](). Verus distinguishes two primary invariant types:

* **`AtomicInvariant`**: Thread-safe (`Sync`), but can only be opened for the duration of a single sequentially-consistent atomic operation [source/vstd/invariant.rs:82-96]().
* **`LocalInvariant`**: Thread-local (`!Sync`), allowing indefinite opening duration since race conditions are structurally impossible [source/vstd/invariant.rs:128-139]().

### Invariant Masks and Verification Checks
To prevent deadlocks, re-entrancy, and invariant collisions during nested openings, Verus tracks a **mask set** at every program point [source/vir/src/inv_masks.rs:7-15]().

The verifier uses `MaskSet` variants to represent allowed namespaces [source/vir/src/inv_masks.rs:16-24]():
* `MaskSet::Empty`: No invariants may be opened [source/vir/src/inv_masks.rs:18]() (`opens_invariants none`).
* `MaskSet::Full`: Any invariant may be opened [source/vir/src/inv_masks.rs:19]() (`opens_invariants any`).
* `MaskSet::Insert` / `MaskSet::Remove`: Dynamic mask modifications during invariant scoping [source/vir/src/inv_masks.rs:20-21]().

Errors are classified via `MaskQueryKind` to generate precise diagnostics when opening invariants or calling functions [source/vir/src/inv_masks.rs:30-65]().

*Sources: [source/vstd/invariant.rs:82-140](), [source/vir/src/inv_masks.rs:7-65](), [source/rust_verify_test/tests/open_invariant.rs:33-112]() *

---

## 4. Reader-Writer Locks (`rwlock`)

Reader-writer lock abstractions in Verus permit multiple concurrent readers or a single exclusive writer. Under the hood, `RwLock` leverages invariant machinery and fractional permissions or resource algebras to ensure that shared reader tokens (`Rfrac`) cannot overlap with exclusive writer tokens (`Rwrite`), preserving protocol invariants across thread boundaries.

*Sources: [source/vstd/invariant.rs:82-140]() *

---

## 5. Resource Algebras: PCMs and Storage Protocols

Verus implements concurrent separation logic resource algebras inspired by frameworks like Iris and Leaf [source/vstd/resource/pcm.rs:13-20](), [source/vstd/resource/storage_protocol.rs:14-19]().

### Partial Commutative Monoids (PCMs)
A PCM represents unitary resource algebras where elements compose via a partial operation `P::op` [source/vstd/resource/pcm.rs:57-81]().
* **`Resource<P>`**: A `tracked` struct representing ownership of a resource instance at a specific `Loc` [source/vstd/resource/pcm.rs:51-89]().
* **Core Axioms**: `alloc`, `join`, `split`, `validate`, and `update_nondeterministic` [source/vstd/resource/pcm.rs:90-151]().

### Storage Protocols
Storage protocols extend PCMs to support shared references and guarding via `StorageResource<K, V, P>` [source/vstd/resource/storage_protocol.rs:8-36](). Unlike standard PCMs, storage protocols enable:
* **`guards`**: Asserting that holding a resource protocol fragment guarantees properties about the underlying shared map state [source/vstd/resource/storage_protocol.rs:68-70]().
* **`exchanges` / `deposits` / `withdraws`**: Frame-preserving updates over shared map entries (`IMap<K, V>`) [source/vstd/resource/storage_protocol.rs:72-121]().

```mermaid
title "Resource Algebra Hierarchy"
graph TD
    A["ResourceAlgebra"] --> B["PCM"]
    B --> C["Resource<P>"]
    D["Protocol<K, V>"] --> E["StorageResource<K, V, P>"]
    E --> F["IMap<K, V> Storage State"]
```
*Sources: [source/vstd/resource/pcm.rs:13-81](), [source/vstd/resource/storage_protocol.rs:8-62]() *

---

# Page: Arithmetic, Bits, and Views

# Arithmetic, Bits, and Views

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [source/rust_verify_test/tests/char.rs](source/rust_verify_test/tests/char.rs)
- [source/rust_verify_test/tests/eq_cmp.rs](source/rust_verify_test/tests/eq_cmp.rs)
- [source/rust_verify_test/tests/utf8.rs](source/rust_verify_test/tests/utf8.rs)
- [source/vstd/arithmetic/div_mod.rs](source/vstd/arithmetic/div_mod.rs)
- [source/vstd/arithmetic/internals/div_internals.rs](source/vstd/arithmetic/internals/div_internals.rs)
- [source/vstd/arithmetic/internals/mod_internals.rs](source/vstd/arithmetic/internals/mod_internals.rs)
- [source/vstd/arithmetic/internals/mul_internals.rs](source/vstd/arithmetic/internals/mul_internals.rs)
- [source/vstd/arithmetic/logarithm.rs](source/vstd/arithmetic/logarithm.rs)
- [source/vstd/arithmetic/mul.rs](source/vstd/arithmetic/mul.rs)
- [source/vstd/arithmetic/power.rs](source/vstd/arithmetic/power.rs)
- [source/vstd/arithmetic/power2.rs](source/vstd/arithmetic/power2.rs)
- [source/vstd/bits.rs](source/vstd/bits.rs)
- [source/vstd/endian.rs](source/vstd/endian.rs)
- [source/vstd/function.rs](source/vstd/function.rs)
- [source/vstd/laws_cmp.rs](source/vstd/laws_cmp.rs)
- [source/vstd/laws_eq.rs](source/vstd/laws_eq.rs)
- [source/vstd/modes.rs](source/vstd/modes.rs)
- [source/vstd/std_specs/char.rs](source/vstd/std_specs/char.rs)
- [source/vstd/std_specs/clone.rs](source/vstd/std_specs/clone.rs)
- [source/vstd/std_specs/cmp.rs](source/vstd/std_specs/cmp.rs)
- [source/vstd/utf8.rs](source/vstd/utf8.rs)
- [source/vstd/view.rs](source/vstd/view.rs)

</details>



## 1. Purpose and Scope

This page documents section 6.5 of the Verus codebase, focusing on the standard library (`vstd`) support for formal reasoning about arithmetic libraries (power, div/mod, logarithm), bit-manipulation lemmas, endianness, UTF-8 encodings, and the foundational `View` and `DeepView` traits. These libraries provide the mathematical and bit-level foundations required to verify low-level systems code, cryptographic algorithms, memory layout managers, and parsers in Verus.

Sources: `source/vstd/bits.rs`, `source/vstd/arithmetic/power2.rs`, `source/vstd/arithmetic/div_mod.rs`, `source/vstd/view.rs`, `source/vstd/endian.rs`, `source/vstd/utf8.rs`

---

## 2. The View and DeepView Traits

The Verus standard library bridges the gap between executable Rust objects and mathematical models via the `View` and `DeepView` traits defined in `source/vstd/view.rs`.

### Trait Definitions and Implementations

Executable types that have a mathematical abstraction implement the `View` trait [source/vstd/view.rs:10-14](). For instance, `alloc::vec::Vec` implements `View` with an associated type `V = Seq<T>` [source/vstd/view.rs:104-108]().

```mermaid
graph TD
    A["View Trait"] -->|"associated type V"| B["Seq / Map / Set / etc."]
    C["Exec Types (Vec, HashMap, etc.)"] -->|"implements"| A
    D["DeepView Trait"] -->|"recursive view mapping"| E["Nested Container Views"]
    C -->|"implements"| D
```
*Diagram: Relationship between executable types, `View`, and `DeepView`.*

Sources: `source/vstd/view.rs`

---

## 3. Arithmetic Libraries (`vstd::arithmetic`)

Verus provides a comprehensive mathematical standard library ported and adapted from Dafny standard libraries. This includes exponentiation (`power.rs`, `power2.rs`), integer division and remainder (`div_mod.rs`), and logarithms (`logarithm.rs`).

### Powers and Exponentiation

The `pow` function recursively defines exponentiation for integers and natural numbers [source/vstd/arithmetic/power.rs:40-51](), while `pow2` specializes this for powers of 2 using opaque definitions to prevent unnecessary SMT solver unfolding overhead [source/vstd/arithmetic/power2.rs:29-34]().

```mermaid
graph TD
    A["pow(b: int, e: nat)"] -->|"e == 0"| B["1"]
    A -->|"e > 0"| C["b * pow(b, e - 1)"]
    D["pow2(e: nat)"] -->|"spec fn"| E["pow(2, e) as nat"]
    F["is_pow2(n: int)"] -->|"recursive check"| G["n % 2 == 0 && is_pow2(n / 2)"]
```
*Diagram: Exponentiation and power-of-two specifications in `vstd::arithmetic`.*

Sources: `source/vstd/arithmetic/power.rs`, `source/vstd/arithmetic/power2.rs`

### Division and Modulo (`div_mod.rs`)

Integer division (`/`) and remainder (`%`) in Rust differ from standard Euclidean division for negative numbers. Verus defines `rust_div` and `rust_rem` to capture Rust's exact truncation behavior [source/vstd/arithmetic/div_mod.rs:20-46](), backed by recursive induction helpers in `source/vstd/arithmetic/internals/div_internals.rs` [source/vstd/arithmetic/internals/div_internals.rs:39-60]().

Sources: `source/vstd/arithmetic/div_mod.rs`, `source/vstd/arithmetic/internals/div_internals.rs`

---

## 4. Bit-Manipulation Lemmas and Shift Operators

Bitwise operations are extensively supported via macros that establish equivalences between shift operators (`<<`, `>>)`) and arithmetic multiplication/division by powers of two [source/vstd/bits.rs:38-144]().

```mermaid
graph TD
    A["Bitwise Shift Lemmas (bits.rs)"] -->|"lemma_shr_is_div"| B["x >> shift == x as nat / pow2(shift)"]
    A -->|"lemma_shl_is_mul"| C["x << shift == x * pow2(shift)"]
    A -->|"lemma_pow2_no_overflow"| D["0 < pow2(n) < <$uN>::MAX"]
```
*Diagram: Bit-shift equivalence lemmas.*

Sources: `source/vstd/bits.rs`

---

## 5. Endianness and Base Conversions

The `vstd::endian` module provides traits and structs (`EndianNat`) to reason about positional number systems, bases, and little-endian versus big-endian serialization [source/vstd/endian.rs:1-73]().

### Core Endianness Traits

```mermaid
graph TD
    A["Base Trait"] -->|"spec fn base()"| B["BasePow2 Trait"]
    B -->|"spec fn bits()"| C["CompatibleSmallerBaseFor"]
    D["EndianNat<B>"] -->|"has field"| E["endian: Endian"]
    D -->|"has field"| F["digits: Seq<int>"]
```
*Diagram: Endianness trait hierarchy and structures.*

Sources: `source/vstd/endian.rs`

---

## 6. UTF-8 Encoding and Decoding Specifications

The `vstd::utf8` module formalizes the Unicode UTF-8 specification, defining valid leading bytes, continuation bytes, bit extractions, and multi-byte scalar decoding [source/vstd/utf8.rs:1-146]().

```mermaid
graph TD
    A["UTF-8 Byte Sequence"] --> B{"Leading Byte Width?"}
    B -->|Width 1: 0xxxxxxx| C["codepoint_width_1"]
    B -->|Width 2: 110xxxxx| D["codepoint_width_2"]
    B -->|Width 3: 1110xxxx| E["codepoint_width_3"]
    B -->|Width 4: 11110xxx| F["codepoint_width_4"]
    C & D & E & F --> G["Unicode Scalar / Codepoint Validation"]
```
*Diagram: UTF-8 decoding pipeline.*

Sources: `source/vstd/utf8.rs`

---

# Page: Build System and Development Tools

# Build System and Development Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dependencies/prettyplease/Cargo.toml](dependencies/prettyplease/Cargo.toml)
- [dependencies/syn/Cargo.toml](dependencies/syn/Cargo.toml)
- [source/Cargo.lock](source/Cargo.lock)
- [source/Cargo.toml](source/Cargo.toml)
- [source/builtin/Cargo.toml](source/builtin/Cargo.toml)
- [source/builtin_macros/Cargo.toml](source/builtin_macros/Cargo.toml)
- [source/cargo-verus/src/subcommands.rs](source/cargo-verus/src/subcommands.rs)
- [source/state_machines_macros/Cargo.toml](source/state_machines_macros/Cargo.toml)
- [source/tools/line_count/Cargo.toml](source/tools/line_count/Cargo.toml)
- [source/vstd/Cargo.toml](source/vstd/Cargo.toml)

</details>



The Verus build system and development tooling provide the infrastructure required to compile, verify, and test verified Rust projects. It manages compiler toolchains, workspace crates, custom build wrappers like `vargo` [tools/vargo/src/main.rs]() and `cargo-verus` [source/cargo-verus/src/subcommands.rs](), and continuous integration pipelines.

**Title: Build Infrastructure Overview**
```mermaid
graph TB
    subgraph UserInterface["User Interface"]
        CV["cargo_verus CLI<br/>source/cargo-verus/"]
    end
    
    subgraph Orchestrator["Build Orchestration"]
        VG["vargo Build Tool<br/>tools/vargo/"]
        VB["vstd_build<br/>source/vstd_build/"]
    end
    
    subgraph CompilerDriver["Compiler & Verifier"]
        RV["rust_verify<br/>source/rust_verify/"]
        VIR["vir crate<br/>source/vir/"]
        AIR["air crate<br/>source/air/"]
    end
    
    CV -->|"RUSTC_WRAPPER"| RV
    VG -->|"invokes cargo"| CV
    VG -->|"spawns"| VB
    VB -->|"builds vstd"| RV
    RV -->|"uses"| VIR
    VIR -->|"lowers to"| AIR
```
Sources: [source/cargo-verus/src/subcommands.rs:1-388](), [tools/vargo/src/main.rs:1-137](), [source/vstd_build/src/main.rs:1-161]()

## 7.1. Crate Structure and Dependencies

Verus is organized as a Cargo workspace [source/Cargo.toml:1-24]() containing core compiler crates, procedural macros, runtime libraries, and specific `rustc` forks (`rustc_mir_build` [source/Cargo.toml:90]() and `rustc_hir_analysis` [source/Cargo.toml:91]()). The workspace separates syntax processing (`verus_syn` [dependencies/syn/Cargo.toml](), `verus_prettyplease` [dependencies/prettyplease/Cargo.toml]()), macro expansions (`verus_builtin_macros` [source/builtin_macros/Cargo.toml](), `verus_state_machines_macros` [source/state_machines_macros/Cargo.toml]()), and standard libraries (`vstd` [source/vstd/Cargo.toml]()).

For deep technical details on workspace organization, crate dependencies, and rustc forks, see [Crate Structure and Dependencies](#7.1).

Sources: [source/Cargo.toml:1-97](), [source/vstd/Cargo.toml:1-47]()

## 7.2. vargo Build Tool

`vargo` is the custom build orchestrator for the Verus repository [tools/vargo/src/main.rs]() [tools/vargo/src/main.rs:1-137](). It wraps standard Cargo commands to manage the complex compilation and verification pipeline, coordinates Z3 and CVC5 SMT solver acquisition [tools/vargo/src/smt_solver.rs](), sets up target artifacts in `target-verus/` [tools/vargo/src/context.rs](), and invokes the `vstd_build` utility [source/vstd_build/src/main.rs]() to build the standard library.

For details on the vargo wrapper, its commands, environment setup, and the vstd build process, see [vargo Build Tool](#7.2).

Sources: [tools/vargo/src/main.rs:1-137](), [source/vstd_build/src/main.rs:1-161]()

## 7.3. cargo-verus CLI

`cargo-verus` is the user-facing command-line interface for integrating Verus into standard Cargo projects [source/cargo-verus/src/subcommands.rs]() [source/cargo-verus/src/subcommands.rs:1-388](). It sets up `RUSTC_WRAPPER=verus`, manages toolchain manifests, parses project metadata [source/cargo-verus/src/metadata.rs](), and communicates compilation and verification flags to the Verus driver via a structured environment variable protocol (`VERUS_DRIVER_ARGS` and `VERUS_DRIVER_ARGS_FOR`) [source/cargo-verus/src/subcommands.rs:13-30]().

For details on cargo-verus integration, subcommands, and environment variable protocols, see [cargo-verus CLI](#7.3).

Sources: [source/cargo-verus/src/subcommands.rs:1-388]()

## 7.4. CI/CD Pipeline

The Verus continuous integration pipeline automates building, multi-platform releases, documentation deployment, and regression testing via GitHub Actions. It also integrates with external test harnesses such as Verita to ensure long-term stability across language updates and verifier changes.

For details on GitHub Actions workflows, release processes, and external regression harnesses, see [CI/CD Pipeline](#7.4).

Sources: [source/Cargo.toml:1-24]()

## 7.5. Testing Infrastructure

Verus relies on a comprehensive testing framework centered around the `rust_verify_test` crate [source/Cargo.toml:13]() and the `rust_verify_test_macros` crate [source/Cargo.toml:14](). It includes test harnesses (`common/mod.rs`), custom test macros, example-based verification tests, and automated test runners that validate correct proof checking and error reporting.

For details on the test harness, test macros, and how to write verification tests, see [Testing Infrastructure](#7.5).

Sources: [source/Cargo.toml:13-14]()

## 7.6. Documentation and Auxiliary Tools

The ecosystem includes several auxiliary tools supporting development and documentation, such as `verusdoc` [source/Cargo.toml:16]() for generating documentation with verification specs, `mdbook` guides, and proof-metric utilities like the `line_count` tool [source/Cargo.toml:20]() that measure code size and verification annotation density.

For details on verusdoc, guides, line_count proof metrics, and doc scripts, see [Documentation and Auxiliary Tools](#7.6).

Sources: [source/Cargo.toml:16-20]()

---

# Page: Crate Structure and Dependencies

# Crate Structure and Dependencies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dependencies/prettyplease/Cargo.toml](dependencies/prettyplease/Cargo.toml)
- [dependencies/syn/Cargo.toml](dependencies/syn/Cargo.toml)
- [source/Cargo.lock](source/Cargo.lock)
- [source/Cargo.toml](source/Cargo.toml)
- [source/air/Cargo.toml](source/air/Cargo.toml)
- [source/builtin/Cargo.toml](source/builtin/Cargo.toml)
- [source/builtin_macros/Cargo.toml](source/builtin_macros/Cargo.toml)
- [source/cargo-verus/src/subcommands.rs](source/cargo-verus/src/subcommands.rs)
- [source/rust_verify/Cargo.toml](source/rust_verify/Cargo.toml)
- [source/rust_verify_test_macros/Cargo.toml](source/rust_verify_test_macros/Cargo.toml)
- [source/rust_verify_test_macros/src/examples.rs](source/rust_verify_test_macros/src/examples.rs)
- [source/rust_verify_test_macros/src/lib.rs](source/rust_verify_test_macros/src/lib.rs)
- [source/rustc_hir_analysis/Cargo.toml](source/rustc_hir_analysis/Cargo.toml)
- [source/rustc_hir_analysis/src/check/check.rs](source/rustc_hir_analysis/src/check/check.rs)
- [source/rustc_hir_analysis/src/check/compare_impl_item.rs](source/rustc_hir_analysis/src/check/compare_impl_item.rs)
- [source/rustc_hir_analysis/src/check/mod.rs](source/rustc_hir_analysis/src/check/mod.rs)
- [source/rustc_hir_analysis/src/coherence/inherent_impls_overlap.rs](source/rustc_hir_analysis/src/coherence/inherent_impls_overlap.rs)
- [source/rustc_hir_analysis/src/collect/resolve_bound_vars.rs](source/rustc_hir_analysis/src/collect/resolve_bound_vars.rs)
- [source/rustc_hir_analysis/src/hir_ty_lowering/dyn_trait.rs](source/rustc_hir_analysis/src/hir_ty_lowering/dyn_trait.rs)
- [source/rustc_hir_analysis/src/hir_ty_lowering/errors.rs](source/rustc_hir_analysis/src/hir_ty_lowering/errors.rs)
- [source/rustc_hir_analysis/src/hir_ty_lowering/generics.rs](source/rustc_hir_analysis/src/hir_ty_lowering/generics.rs)
- [source/rustc_hir_analysis/src/lib.rs](source/rustc_hir_analysis/src/lib.rs)
- [source/rustc_hir_analysis/src/outlives/utils.rs](source/rustc_hir_analysis/src/outlives/utils.rs)
- [source/state_machines_macros/Cargo.toml](source/state_machines_macros/Cargo.toml)
- [source/tools/line_count/Cargo.toml](source/tools/line_count/Cargo.toml)
- [source/verusdoc/Cargo.toml](source/verusdoc/Cargo.toml)
- [source/vir/Cargo.toml](source/vir/Cargo.toml)
- [source/vir_macros/Cargo.toml](source/vir_macros/Cargo.toml)
- [source/vstd/Cargo.toml](source/vstd/Cargo.toml)

</details>



This page documents the organization of the Verus codebase into Cargo crates, their dependency relationships, the workspace structure, and the internal forks of compiler components. For information about the build system and compilation process, see [vargo Build Tool](#7.2) and [cargo-verus CLI](#7.3).

## Purpose and Scope

The Verus repository is organized as a Cargo workspace containing multiple interconnected crates. This structure separates concerns between verification logic (`rust_verify`, `vir`, `air`), compiler forks (`rustc_mir_build`, `rustc_hir_analysis`), macro expansion (`builtin_macros`, `state_machines_macros`), the standard library (`vstd`), user-facing tools (`cargo-verus`, `verus`), and development utilities. Understanding this structure is essential for navigating the codebase and understanding how components interact.

Sources: [source/Cargo.toml:1-33]()

---

## Workspace Organization

The Verus workspace is defined in `source/Cargo.toml` [source/Cargo.toml:1-33](). The workspace uses Cargo's workspace resolver version 2 and contains members for core verification, macro expansion, user tools, and testing utilities, while excluding `vstd` due to its specialized compilation flow [source/Cargo.toml:20-22]().

### Diagram: Workspace Structure to Code Entities
```mermaid
graph TB
    subgraph "Cargo Workspace [source/Cargo.toml]"
        Core["Core Verification<br/>source/rust_verify<br/>source/vir<br/>source/air"]
        Forks["Rustc Forks<br/>source/rust_mir_build<br/>source/rust_hir_analysis"]
        Macros["Macro Crates<br/>source/builtin_macros<br/>source/state_machines_macros"]
        Tools["User Tools<br/>source/cargo-verus<br/>source/verus"]
        VSTD["vstd (Excluded)<br/>source/vstd"]
    end
    
    Core --> Forks
    Tools --> Core
    Macros --> Core
    VSTD --> Macros

    style VSTD fill:#f9f9f9
```
Sources: [source/Cargo.toml:1-33]()

---

## Core Verification Crates

The core verification pipeline consists of tightly coupled crates that transform Rust code into SMT queries:

### rust_verify
**Location:** `source/rust_verify/`  
**Cargo.toml:** [source/rust_verify/Cargo.toml:1-41]()  
The main verifier crate that orchestrates verification, depending on `vir` and `air` [source/rust_verify/Cargo.toml:9-10](), as well as compiler internal wrappers [source/rust_verify/Cargo.toml:21-22]().

### vir
**Location:** `source/vir/`  
**Cargo.toml:** [source/vir/Cargo.toml:1-24]()  
The Verus Intermediate Representation crate, designed to avoid direct `rustc` dependencies to keep VIR clean of compiler churn [source/vir/Cargo.toml:8]().

### air
**Location:** `source/air/`  
**Cargo.toml:** [source/air/Cargo.toml:1-25]()  
The Abstract Intermediate Representation and SMT interface crate [source/air/Cargo.toml:1-25]().

Sources: [source/rust_verify/Cargo.toml:1-41](), [source/air/Cargo.toml:1-25]()

---

## Rustc Compiler Forks (`rustc_mir_build` and `rustc_hir_analysis`)

To support deep integration with compiler intermediate representations and custom verification logic, Verus maintains internal forks of two critical `rustc` compiler crates: `rustc_mir_build` and `rustc_hir_analysis`.

### Code Entities and Integration

* **`rustc_mir_build`**: Located in `source/rustc_mir_build/` and integrated via workspace dependency `rustc_mir_build_verus` [source/Cargo.toml:90]() and `rust_verify` dependency [source/rust_verify/Cargo.toml:21](). This fork allows Verus to customize MIR building and pattern analysis for verification semantics.
* **`rustc_hir_analysis`**: Located in `source/rustc_hir_analysis/` and integrated via workspace dependency `rustc_hir_analysis_verus` [source/Cargo.toml:91]() and `rust_verify` dependency [source/rust_verify/Cargo.toml:22](). It supports specialized type checking, lifetime handling, and trait resolution alterations required by Verus.

### Diagram: Compiler Forks to Code Modules
```mermaid
graph LR
    RustVerify["rust_verify<br/>source/rust_verify/Cargo.toml"] --> MirBuild["rustc_mir_build_verus<br/>source/rust_mir_build"]
    RustVerify --> HirAnalysis["rustc_hir_analysis_verus<br/>source/rust_hir_analysis"]
    
    MirBuild --> MirBuildCode["source/rustc_mir_build/src/"]
    HirAnalysis --> HirAnalysisCode["source/rustc_hir_analysis/src/lib.rs"]
```
Sources: [source/Cargo.toml:90-91](), [source/rust_verify/Cargo.toml:21-22](), [source/rustc_hir_analysis/src/lib.rs]()

---

## Macro System Crates

Verus extends Rust's syntax through specialized macros:
* **`verus_builtin`**: Core runtime/ghost definitions (`source/builtin/` [source/builtin/Cargo.toml:1-19]()).
* **`verus_builtin_macros`**: Procedural macros handling `verus!` blocks (`source/builtin_macros/` [source/builtin_macros/Cargo.toml:1-32]()).
* **`verus_state_machines_macros`**: State machine and concurrency DSL macros (`source/state_machines_macros/` [source/state_machines_macros/Cargo.toml:1-26]()).

Sources: [source/builtin/Cargo.toml:1-19](), [source/builtin_macros/Cargo.toml:1-32](), [source/state_machines_macros/Cargo.toml:1-26]()

---

## Standard Library (`vstd`)

The Verus standard library is located in `source/vstd/` and excluded from the workspace [source/Cargo.toml:20-22]() to accommodate specialized compilation flows. It depends on `verus_builtin`, `verus_builtin_macros`, and `verus_state_machines_macros` using exact version matching [source/vstd/Cargo.toml:23-27]().

Sources: [source/Cargo.toml:20-22](), [source/vstd/Cargo.toml:23-27]()

---

## Parser Infrastructure (`verus_syn` and `verus_prettyplease`)

Verus maintains forked ecosystem parser tools under `dependencies/`:
* **`verus_syn`**: Located at `dependencies/syn/` ([dependencies/syn/Cargo.toml:1-220]()).
* **`verus_prettyplease`**: Located at `dependencies/prettyplease/` ([dependencies/prettyplease/Cargo.toml:1-52]()).

Sources: [dependencies/syn/Cargo.toml:1-220](), [dependencies/prettyplease/Cargo.toml:1-52]()

---

## User-Facing Tools

* **`cargo-verus`**: Cargo integration helper [source/cargo-verus/src/subcommands.rs:1-30]().
* **`verus`**: CLI driver executable [source/Cargo.toml:12]().
* **`verusdoc`**: Documentation generator [source/Cargo.toml:16]().

Sources: [source/Cargo.toml:12](), [source/Cargo.toml:16](), [source/cargo-verus/src/subcommands.rs:1-30]()

---

## Dependency Relationships

```mermaid
graph TB
    RV["rust_verify<br/>source/rust_verify/"] --> VIR["vir<br/>source/vir/"]
    RV --> AIR["air<br/>source/air/"]
    RV --> MB["rustc_mir_build_verus<br/>source/rust_mir_build/"]
    RV --> HA["rustc_hir_analysis_verus<br/>source/rust_hir_analysis/"]
    BM["verus_builtin_macros<br/>source/builtin_macros/"] --> SYN["verus_syn<br/>dependencies/syn/"]
```
Sources: [source/rust_verify/Cargo.toml:9-25](), [source/builtin_macros/Cargo.toml:21-23]()

---

## Version Management

Published crates share synchronized versioning under `0.0.0-YYYY-MM-DD-HHMM` governed by `source/tools/bump_crate_versions/` [source/tools/bump_crate_versions/Cargo.toml:1-15](), utilizing exact version matching (`=`) in dependency declarations [source/vstd/Cargo.toml:24]().

Sources: [source/tools/bump_crate_versions/Cargo.toml:1-15](), [source/vstd/Cargo.toml:24]()

---

## Package Metadata Convention

Verus relies on Cargo package metadata fields (`[package.metadata.verus]`) such as `verify = true`, `is-vstd = true`, and `is-builtin = true` to communicate compilation and verification flags to `cargo-verus` and the driver [source/vstd/Cargo.toml:37-40](), [source/builtin/Cargo.toml:15-16]().

Sources: [source/vstd/Cargo.toml:37-40](), [source/builtin/Cargo.toml:15-16]()

---

# Page: vargo Build Tool

# vargo Build Tool

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [BUILD.md](BUILD.md)
- [examples/imo_1988_6.rs](examples/imo_1988_6.rs)
- [source/docs/guide/src/profiling.md](source/docs/guide/src/profiling.md)
- [source/rust_verify_test/tests/operators.rs](source/rust_verify_test/tests/operators.rs)
- [source/tools/build-run-log.sh](source/tools/build-run-log.sh)
- [source/tools/get-z3.ps1](source/tools/get-z3.ps1)
- [source/tools/get-z3.sh](source/tools/get-z3.sh)
- [source/tools/run-tests.sh](source/tools/run-tests.sh)
- [source/tools/rust-verify.sh](source/tools/rust-verify.sh)
- [source/vstd/std_specs/ops.rs](source/vstd/std_specs/ops.rs)
- [tools/vargo/Cargo.lock](tools/vargo/Cargo.lock)
- [tools/vargo/Cargo.toml](tools/vargo/Cargo.toml)
- [tools/vargo/README.md](tools/vargo/README.md)
- [tools/vargo/src/cli.rs](tools/vargo/src/cli.rs)
- [tools/vargo/src/commands/build.rs](tools/vargo/src/commands/build.rs)
- [tools/vargo/src/commands/check.rs](tools/vargo/src/commands/check.rs)
- [tools/vargo/src/commands/clean.rs](tools/vargo/src/commands/clean.rs)
- [tools/vargo/src/commands/cmd.rs](tools/vargo/src/commands/cmd.rs)
- [tools/vargo/src/commands/fmt.rs](tools/vargo/src/commands/fmt.rs)
- [tools/vargo/src/commands/metadata.rs](tools/vargo/src/commands/metadata.rs)
- [tools/vargo/src/commands/mod.rs](tools/vargo/src/commands/mod.rs)
- [tools/vargo/src/commands/nextest.rs](tools/vargo/src/commands/nextest.rs)
- [tools/vargo/src/commands/run.rs](tools/vargo/src/commands/run.rs)
- [tools/vargo/src/commands/test.rs](tools/vargo/src/commands/test.rs)
- [tools/vargo/src/context.rs](tools/vargo/src/context.rs)
- [tools/vargo/src/macros.rs](tools/vargo/src/macros.rs)
- [tools/vargo/src/smt_solver.rs](tools/vargo/src/smt_solver.rs)
- [tools/vargo/src/util.rs](tools/vargo/src/util.rs)

</details>



## Purpose and Scope

The `vargo` tool is a specialized wrapper around Cargo that orchestrates the Verus build process [BUILD.md:13-15](). It sets up the necessary environment, manages build artifacts for the standard library (`vstd`), coordinates SMT solver binaries, and ensures that Verus dependencies are properly built and available for verification [BUILD.md:80-84](). This document covers vargo's architecture, artifact management, environment validation, and build coordination mechanisms.

For information about the higher-level CLI interface that users typically interact with, see [cargo-verus CLI](#7.3). For details about the overall crate structure, see [Crate Structure and Dependencies](#7.1).

Sources: [BUILD.md:13-15](), [tools/vargo/src/main.rs:1-6]()

## Overview and Architecture

Vargo solves a fundamental problem in the Verus build process: Cargo only places library artifacts in `target/debug` or `target/release` when they are the primary build target, rather than when they are dependencies. Since Verus verification requires access to intermediate artifacts like `vstd.vir` and `libvstd.rlib`, vargo collects and manages these artifacts in a dedicated `target-verus` directory.

```mermaid
graph TB
    subgraph "VargoEntryPoint"
        VargoCLI["VargoCli"]
        Main["main"]
        Run["run"]
    end
    
    subgraph "ContextSetup"
        VargoContext["VargoContext::construct"]
        CheckMeta["check_vargo_metadata_in_cargo_toml"]
        GetToolchain["get_rust_toolchain"]
    end
    
    subgraph "BuildOrchestration"
        BuildCmd["commands::build"]
        VstdBuild["vstd_build"]
        RustVerify["rust_verify"]
    end
    
    subgraph "Artifacts"
        TargetVerus["target-verus"]
        VstdVir["vstd.vir"]
        LibVstd["libvstd.rlib"]
        Fingerprint[".vstd-fingerprint"]
    end
    
    subgraph "SMTSolvers"
        SmtSolverBinary["SmtSolverBinary"]
        Z3["Z3Binary"]
    end
    
    Main --> VargoCLI
    Main --> Run
    Run --> VargoContext
    VargoContext --> CheckMeta
    VargoContext --> GetToolchain
    VargoContext --> SmtSolverBinary
    Run --> BuildCmd
    
    BuildCmd --> VstdBuild
    VstdBuild --> RustVerify
    
    VstdBuild --> VstdVir
    VstdBuild --> LibVstd
    VstdBuild --> Fingerprint
    
    VstdVir --> TargetVerus
    LibVstd --> TargetVerus
    Fingerprint --> TargetVerus
    
    SmtSolverBinary --> Z3
    Z3 --> TargetVerus
```

**Diagram: Vargo Architecture and Build Flow**

The core workflow is:
1. Parse command-line arguments via `VargoCli` [tools/vargo/src/cli.rs]()
2. Construct `VargoContext` which validates the environment and locates dependencies [tools/vargo/src/context.rs:136-175]()
3. Set environment variables for downstream tools [tools/vargo/src/commands/mod.rs:42-67]()
4. Execute the appropriate subcommand (e.g., `build`, `test`, `check`) [tools/vargo/src/commands/mod.rs:25-35]()
5. Collect artifacts in `target-verus` for subsequent compilation stages [tools/vargo/src/context.rs:170-174]()

Sources: [tools/vargo/src/context.rs:136-175](), [tools/vargo/src/commands/mod.rs:42-67]()

## VargoContext: Environment Setup and Validation

The `VargoContext` struct centralizes all environment configuration needed for a Verus build. It is constructed once at the beginning of each vargo invocation and passed to all subcommands [tools/vargo/src/context.rs:122-133]().

### VargoContext Structure

| Field | Type | Purpose |
|-------|------|---------|
| `repo_root` | `PathBuf` | Root of the Verus repository [tools/vargo/src/context.rs:124]() |
| `rust_toolchain` | `Option<String>` | Active Rust toolchain (e.g., `1.82.0-aarch64-unknown-linux-gnu`) [tools/vargo/src/context.rs:125]() |
| `in_nextest` | `bool` | Whether running under nextest test harness [tools/vargo/src/context.rs:126]() |
| `solver_binary_z3` | `SmtSolverBinary` | Location and metadata for Z3 solver [tools/vargo/src/context.rs:127]() |
| `solver_binary_cvc5` | `Option<SmtSolverBinary>` | Location and metadata for CVC5 solver (optional) [tools/vargo/src/context.rs:128]() |
| `verus_version` | `Option<VersionInfo>` | Git-based version information [tools/vargo/src/context.rs:129]() |
| `target_verus_artifact_dir_absolute` | `PathBuf` | Absolute path to `target-verus/debug` or `target-verus/release` [tools/vargo/src/context.rs:130]() |
| `target_verus_dir` | `PathBuf` | Path to `target-verus` directory [tools/vargo/src/context.rs:131]() |
| `target_dir` | `PathBuf` | Path to standard `target` directory [tools/vargo/src/context.rs:132]() |

Sources: [tools/vargo/src/context.rs:122-133]()

### Construction and Validation

```mermaid
graph TB
    Construct["VargoContext::construct"]
    CheckMeta["check_vargo_metadata_in_cargo_toml"]
    GetRoot["get_repo_root"]
    GetToolchain["get_rust_toolchain"]
    CheckSources["vargo_source_changed"]
    FindZ3["SmtSolverBinary::find_path"]
    CheckZ3Version["SmtSolverBinary::check_version"]
    GetVersion["version_info"]
    CreateTarget["create_target_verus_dir"]
    
    Construct --> CheckMeta
    Construct --> GetRoot
    Construct --> GetToolchain
    Construct --> CheckSources
    Construct --> FindZ3
    FindZ3 --> CheckZ3Version
    Construct --> GetVersion
    Construct --> CreateTarget
```

**Diagram: VargoContext Construction and Validation Flow**

Key validation checks performed during `VargoContext::construct()` [tools/vargo/src/context.rs:136-175]() include:
1. **Workspace Metadata**: Verifies `Cargo.toml` contains `[workspace.metadata.vargo]` with `tag = "workspace"` [tools/vargo/src/context.rs:87-107]()
2. **Rust Toolchain**: Parses `rust-toolchain.toml` and compares against the active toolchain from `rustup show active-toolchain` [tools/vargo/src/context.rs:32-85]()
3. **Vargo Source Freshness**: Compares embedded source hashes against current filesystem via `vargo_source_changed()` [tools/vargo/src/context.rs:23-30]()
4. **SMT Solver Versions**: Validates Z3 and CVC5 versions match expected version constants [tools/vargo/src/smt_solver.rs:103-143]()

Sources: [tools/vargo/src/context.rs:23-107](), [tools/vargo/src/smt_solver.rs:103-143]()

## Build Artifact Management

Vargo's primary responsibility is managing artifacts required for Verus verification. The key standard library files are defined in `VSTD_FILES`: `vstd.vir`, `libvstd.rlib`, and `.vstd-fingerprint` [tools/vargo/src/main.rs:63]().

### Target Directory Structure

```mermaid
graph TB
    subgraph "TargetVerus"
        TVDebug["target-verus/debug"]
        TVRelease["target-verus/release"]
    end
    
    subgraph "DebugArtifacts"
        TVDRustVerify["rust_verify"]
        TVDVstdVir["vstd.vir"]
        TVDLibVstd["libvstd.rlib"]
        TVDFingerprint[".vstd-fingerprint"]
        TVDZ3["z3"]
    end
    
    TVDebug --> TVDRustVerify
    TVDebug --> TVDVstdVir
    TVDebug --> TVDLibVstd
    TVDebug --> TVDFingerprint
    TVDebug --> TVDZ3
    
    TVRelease --> TVDRustVerify
    TVRelease --> TVDVstdVir
    TVRelease --> TVRLibVstd:libvstd.rlib
    TVRelease --> TVRFingerprint:.vstd-fingerprint
    TVRelease --> TVRZ3:z3
```

**Diagram: Vargo Target Directory Structure**

The `target-verus` directory contains:
- **Verifier binary** (`rust_verify`): The main Verus verifier executable.
- **vstd artifacts** (`vstd.vir`, `libvstd.rlib`): Serialized VIR and compiled library for the Verus standard library.
- **Dependency tracking** (`.vstd-fingerprint`): Used to determine when vstd needs rebuilding.
- **SMT solvers**: Copied locally for distribution and consistent execution [tools/vargo/src/smt_solver.rs:145-181]().

Sources: [tools/vargo/src/main.rs:63](), [tools/vargo/src/smt_solver.rs:145-181]()

## SMT Solver Integration

Vargo manages SMT solver binaries through the `SmtSolverBinary` type (`tools/vargo/src/smt_solver.rs:63`) [tools/vargo/src/smt_solver.rs:63](). Z3 4.16.0 is the primary supported solver version [source/tools/get-z3.sh:3]().

### Solver Discovery and Version Validation

```mermaid
graph TB
    FindPath["SmtSolverBinary::find_path"]
    CheckEnv["Check VERUS_Z3_PATH or VERUS_CVC5_PATH"]
    CheckExists["Check if path is file"]
    CheckVersion["SmtSolverBinary::check_version"]
    RunVersion["Run solver --version"]
    ParseVersion["Parse version output with regex"]
    CompareVersion["Compare against expected version"]
    
    FindPath --> CheckEnv
    CheckEnv --> CheckExists
    CheckExists --> CheckVersion
    CheckVersion --> RunVersion
    RunVersion --> ParseVersion
    ParseVersion --> CompareVersion
```

**Diagram: SMT Solver Discovery and Version Validation**

The discovery steps are:
1. Inspect environment variables (`VERUS_Z3_PATH`, `VERUS_CVC5_PATH`) or fall back to platform executables (`./z3`, `.\\z3.exe`) [tools/vargo/src/smt_solver.rs:69-76]().
2. Verify file existence, issuing a warning if Z3 is missing [tools/vargo/src/smt_solver.rs:78-87]().
3. Execute `z3 --version` and parse the output using regular expressions (expecting Z3 version `4.16.0`) [source/tools/get-z3.sh:3](), [tools/vargo/src/smt_solver.rs:38](), [tools/vargo/src/smt_solver.rs:103-143]().
4. Copy solver binaries to the target directory and remove macOS quarantine attributes if necessary [tools/vargo/src/smt_solver.rs:145-181]().

Sources: [source/tools/get-z3.sh:3](), [tools/vargo/src/smt_solver.rs:36-181]()

## File Modification Tracking and Version Information

- **mtime tracking**: `mtime_recursive()` recursively checks file modification times across directories and symlinks to determine if rebuilds are necessary [tools/vargo/src/util.rs:37-70]().
- **Git version info**: `version_info()` queries git (`git rev-parse`, `git show`, `git diff`) to construct version strings like `0.YYYY.MM.DD.SHA[.dirty]` [tools/vargo/src/util.rs:80-149]().

Sources: [tools/vargo/src/util.rs:37-149]()

---

# Page: cargo-verus CLI

# cargo-verus CLI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [source/.cargo/config.toml](source/.cargo/config.toml)
- [source/cargo-verus-toolchains/Cargo.toml](source/cargo-verus-toolchains/Cargo.toml)
- [source/cargo-verus-toolchains/src/create_manifest.rs](source/cargo-verus-toolchains/src/create_manifest.rs)
- [source/cargo-verus-toolchains/src/external_deps.rs](source/cargo-verus-toolchains/src/external_deps.rs)
- [source/cargo-verus-toolchains/src/installed.rs](source/cargo-verus-toolchains/src/installed.rs)
- [source/cargo-verus-toolchains/src/lib.rs](source/cargo-verus-toolchains/src/lib.rs)
- [source/cargo-verus-toolchains/src/tests.rs](source/cargo-verus-toolchains/src/tests.rs)
- [source/cargo-verus-toolchains/src/versions.rs](source/cargo-verus-toolchains/src/versions.rs)
- [source/cargo-verus/Cargo.toml](source/cargo-verus/Cargo.toml)
- [source/cargo-verus/src/cli.rs](source/cargo-verus/src/cli.rs)
- [source/cargo-verus/src/lib.rs](source/cargo-verus/src/lib.rs)
- [source/cargo-verus/src/main.rs](source/cargo-verus/src/main.rs)
- [source/cargo-verus/src/metadata.rs](source/cargo-verus/src/metadata.rs)
- [source/cargo-verus/src/plan.rs](source/cargo-verus/src/plan.rs)
- [source/cargo-verus/src/test_utils.rs](source/cargo-verus/src/test_utils.rs)
- [source/cargo-verus/src/toolchains.rs](source/cargo-verus/src/toolchains.rs)
- [source/cargo-verus/tests/test_build.rs](source/cargo-verus/tests/test_build.rs)
- [source/cargo-verus/tests/test_focus.rs](source/cargo-verus/tests/test_focus.rs)
- [source/cargo-verus/tests/test_late_args.rs](source/cargo-verus/tests/test_late_args.rs)
- [source/cargo-verus/tests/test_new.rs](source/cargo-verus/tests/test_new.rs)
- [source/cargo-verus/tests/test_toolchain.rs](source/cargo-verus/tests/test_toolchain.rs)
- [source/cargo-verus/tests/test_verify.rs](source/cargo-verus/tests/test_verify.rs)
- [source/cargo-verus/tests/test_verus_arg_fwd.rs](source/cargo-verus/tests/test_verus_arg_fwd.rs)
- [source/cargo-verus/toolchain-manifests/0.2026.08.23.fbbbbcf.toml](source/cargo-verus/toolchain-manifests/0.2026.08.23.fbbbbcf.toml)
- [source/cargo-verus/toolchain-manifests/0.2026.08.30.b432e82.toml](source/cargo-verus/toolchain-manifests/0.2026.08.30.b432e82.toml)
- [source/cargo-verus/toolchain-manifests/0.2026.09.06.8dea4a2.toml](source/cargo-verus/toolchain-manifests/0.2026.09.06.8dea4a2.toml)
- [source/rust_verify/build.rs](source/rust_verify/build.rs)
- [source/tools/bump_crate_versions/Cargo.toml](source/tools/bump_crate_versions/Cargo.toml)
- [source/tools/bump_crate_versions/src/main.rs](source/tools/bump_crate_versions/src/main.rs)
- [source/verus/Cargo.toml](source/verus/Cargo.toml)
- [source/verus/src/main.rs](source/verus/src/main.rs)
- [source/verus/src/record.rs](source/verus/src/record.rs)
- [tools/common/consts.rs](tools/common/consts.rs)

</details>



## Purpose and Scope

The `cargo-verus` CLI is the primary command-line extension and interface for creating, managing, and verifying Verus projects via Cargo. It acts as a wrapper that interprets user subcommands, inspects workspace metadata, sets up execution plans (`ExecutionPlan`), configures the environment variable protocol, and delegates compilation and verification tasks to Cargo and the Verus driver (`rust_verify` / `verus`).

For details on the lower-level build orchestration, see [vargo Build Tool](#7.2). For crate workspace organization, see [Crate Structure and Dependencies](#7.1).

Sources: [source/cargo-verus/src/main.rs:17-23](), [source/cargo-verus/src/cli.rs:6-42]()

## Command Architecture and Subcommands

The CLI is implemented using `clap` in `CargoVerusCli` [source/cargo-verus/src/cli.rs:6-21]() and supports several subcommands (`VerusSubcommand`) [source/cargo-verus/src/cli.rs:23-42]() including project creation (`New`), toolchain management (`Toolchain`), verification (`Verify`, `Focus`, `Build`), and checking (`Check`).

```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
    A["CLI Entry Point"]
    B["Project Scaffolding"]
    C["Verification & Build"]
    D["Toolchain Management"]
    end

    subgraph "CodeEntitySpace"
    E["CargoVerusCli<br/>source/cargo-verus/src/cli.rs:14"]
    F["VerusSubcommand::New<br/>source/cargo-verus/src/cli.rs:26"]
    G["VerusSubcommand::Verify<br/>source/cargo-verus/src/cli.rs:32"]
    H["VerusSubcommand::Toolchain<br/>source/cargo-verus/src/cli.rs:29"]
    I["plan_execution<br/>source/cargo-verus/src/lib.rs"]
    J["execute_plan<br/>source/cargo-verus/src/lib.rs"]
    end

    A --> E
    E --> F
    E --> G
    E --> H
    F --> I
    G --> I
    I --> J
```
*(Diagram 1: Bridging CLI command parsing to code structures in `CargoVerusCli` and execution planning.)*

Sources: [source/cargo-verus/src/main.rs:17-23](), [source/cargo-verus/src/cli.rs:6-42]()

## Project Creation and Templates

The `cargo verus new` subcommand provisions a new Verus project structure, generating `Cargo.toml`, `.gitignore`, and starter source files (`src/main.rs` or `src/lib.rs`), along with `[package.metadata.verus]` configuration blocks.

```mermaid
graph TB
    subgraph "CodeEntitySpace"
    NC["NewCommand<br/>source/cargo-verus/src/cli.rs:58"]
    Meta["VerusMetadata<br/>source/cargo-verus/src/metadata.rs:11"]
    Bump["bump_crate_versions<br/>source/tools/bump_crate_versions/src/main.rs:46"]
    end

    NC -->|"creates package"| Meta
    Bump -->|"updates vstd version"| Meta
```
*(Diagram 2: Project creation metadata structures.)*

Sources: [source/cargo-verus/src/cli.rs:58-66](), [source/cargo-verus/src/metadata.rs:11-38](), [source/tools/bump_crate_versions/src/main.rs:46-62]()

## Verification Planning and Execution Pipeline

The execution plan translates user arguments and `CargoOptions` into either a direct execution step or a Cargo invocation wrapped with environment variables [source/cargo-verus/src/test_verify.rs:18-31](). Argument ordering rules ensure that Cargo-relevant arguments precede Verus-relevant arguments [source/cargo-verus/src/cli.rs:168-202]().

```mermaid
graph LR
    subgraph "CodeEntitySpace"
    Args["env::args()<br/>source/cargo-verus/src/main.rs:18"]
    Plan["plan_execution<br/>source/cargo-verus/src/lib.rs"]
    Exec["execute_plan<br/>source/cargo-verus/src/lib.rs"]
    CheckArg["has_late_verus_arg<br/>source/cargo-verus/src/cli.rs:168"]
    end

    Args --> CheckArg
    CheckArg --> Plan
    Plan --> Exec
```
*(Diagram 3: Execution planning data flow.)*

Sources: [source/cargo-verus/src/main.rs:17-23](), [source/cargo-verus/src/cli.rs:168-202](), [source/cargo-verus/tests/test_verify.rs:18-31]()

## Environment Variable Protocol

The CLI communicates parameters and flags to the Verus compiler driver via an environment variable protocol. Variables include `__VERUS_DRIVER_VIA_CARGO__`, `__VERUS_DRIVER_ARGS__`, `RUSTC_WRAPPER`, and package-specific variables such as `__VERUS_DRIVER_VERIFY_{package}` [source/cargo-verus/tests/test_verify.rs:25-30]().

```mermaid
graph TB
    subgraph "CodeEntitySpace"
    TP["test_verify.rs<br/>source/cargo-verus/tests/test_verify.rs:25"]
    RC["RUSTC_WRAPPER<br/>source/cargo-verus/src/test_utils.rs:8"]
    ViaCargo["VERUS_DRIVER_VIA_CARGO<br/>source/cargo-verus/src/test_utils.rs:10"]
    VerifyKey["VERUS_DRIVER_VERIFY<br/>source/cargo-verus/tests/test_verify.rs:13"]
    end

    TP --> RC
    TP --> ViaCargo
    TP --> VerifyKey
```
*(Diagram 4: Environment variable protocol bindings tested in `test_verify.rs`.)*

Sources: [source/cargo-verus/src/test_utils.rs:1-11](), [source/cargo-verus/tests/test_verify.rs:10-31]()

## Package Metadata Configuration

Crates configure their verification behavior using `[package.metadata.verus]` blocks parsed by `VerusMetadata::parse_from_package` [source/cargo-verus/src/metadata.rs:28-38](). The `MetadataIndex` builds a relational view over packages, dependencies, and transitive closure imports [source/cargo-verus/src/metadata.rs:40-78]().

Sources: [source/cargo-verus/src/metadata.rs:11-138]()

## Toolchain Manifests and Version Management

Toolchain manifests under `source/cargo-verus/toolchain-manifests/` specify matching versions for Verus, `vstd`, `z3`, `cvc5`, and `singular` [source/cargo-verus-toolchains/src/lib.rs:40-54](). `ToolchainList::parse_from_dir` reads these manifests [source/cargo-verus-toolchains/src/lib.rs:78-111](), while `versions.rs` queries Git state and version metadata [source/cargo-verus-toolchains/src/versions.rs:7-27]().

Sources: [source/cargo-verus-toolchains/src/lib.rs:40-111](), [source/cargo-verus-toolchains/src/versions.rs:7-27]()

---

# Page: CI/CD Pipeline

# CI/CD Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/README.md](.github/workflows/README.md)
- [.github/workflows/build.yml](.github/workflows/build.yml)
- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/coverage.yml](.github/workflows/coverage.yml)
- [.github/workflows/crate-updates.yml](.github/workflows/crate-updates.yml)
- [.github/workflows/nightly-verita.yml](.github/workflows/nightly-verita.yml)
- [.github/workflows/pages.yml](.github/workflows/pages.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [.github/workflows/rolling-release.yml](.github/workflows/rolling-release.yml)
- [rust-toolchain.toml](rust-toolchain.toml)
- [source/.gitignore](source/.gitignore)
- [source/docs/guide/.gitignore](source/docs/guide/.gitignore)
- [source/rust_verify/src/hir_hide_reveal_rewrite.rs](source/rust_verify/src/hir_hide_reveal_rewrite.rs)
- [source/tools/coverage.sh](source/tools/coverage.sh)
- [tools/vargo/.gitignore](tools/vargo/.gitignore)
- [tools/verita/.gitignore](tools/verita/.gitignore)
- [tools/verita/Cargo.toml](tools/verita/Cargo.toml)
- [tools/verita/README.md](tools/verita/README.md)
- [tools/verita/run_configuration_all.toml](tools/verita/run_configuration_all.toml)
- [tools/verita/scripts/analyze.py](tools/verita/scripts/analyze.py)
- [tools/verita/scripts/get-stderr.py](tools/verita/scripts/get-stderr.py)
- [tools/verita/scripts/summarize.py](tools/verita/scripts/summarize.py)
- [tools/verita/src/config.rs](tools/verita/src/config.rs)
- [tools/verita/src/dependencies.rs](tools/verita/src/dependencies.rs)
- [tools/verita/src/main.rs](tools/verita/src/main.rs)
- [tools/verita/src/output.rs](tools/verita/src/output.rs)

</details>



This document covers the GitHub Actions-based continuous integration and continuous deployment (CI/CD) system for Verus, along with the Verita external regression harness. The pipeline handles code formatting, linting, cross-platform testing, documentation deployment, crate publishing, and nightly regression testing across major verified downstream projects.

Sources: [.github/workflows/README.md:1-10](), [.github/workflows/ci.yml:1-25]()

## Pipeline Overview

The Verus CI/CD infrastructure is driven by multiple GitHub Actions workflows and external tools that automate validation, artifact generation, releases, and regression tracking.

| Workflow / Tool | File | Trigger | Purpose |
|-----------------|------|---------|---------|
| CI | `.github/workflows/ci.yml` | PRs, merge queue, manual | Code formatting, clippy, multi-platform testing |
| Rolling Release | `.github/workflows/rolling-release.yml` | Push to `main`, manual | Continuous pre-release binary distribution |
| Release Promotion | `.github/workflows/release.yml` | Weekly (Monday), manual | Promote rolling release to permanent versioned release |
| Documentation | `.github/workflows/pages.yml` | Push to `main`, manual | Build and deploy mdBook guides and rustdoc to GitHub Pages |
| Crate Updates | `.github/workflows/crate-updates.yml` | Weekly (Sunday), manual | Automated version bumping and crates.io publishing |
| Nightly Verita | `.github/workflows/nightly-verita.yml` | Schedule (08:00 UTC), manual | External regression test suite across verified downstream repos |

Sources: [.github/workflows/README.md:8-199](), [.github/workflows/nightly-verita.yml:1-15]()

### Workflow Architecture and Code Entity Mapping

The following diagram associates natural language workflow concepts with their concrete GitHub Actions configuration files and script entities in the codebase:

```mermaid
graph TD
    subgraph "Natural Language Space"
        PR["Pull Request / Merge Queue"]
        MAIN["Push to main"]
        WEEKLY_REL["Weekly Release Schedule"]
        WEEKLY_CRATE["Weekly Crate Update Schedule"]
        NIGHTLY["Nightly Regression Cron"]
    end

    subgraph "Code Entity Space"
        CI_YML["ci.yml"]
        ROLLING_YML["rolling-release.yml"]
        BUILD_YML["build.yml"]
        RELEASE_YML["release.yml"]
        CRATE_YML["crate-updates.yml"]
        NIGHTLY_YML["nightly-verita.yml"]
        VERITA_RS["tools/verita/src/main.rs"]
        CONFIG_TOML["tools/verita/run_configuration_all.toml"]
    end

    PR --> CI_YML
    MAIN --> CI_YML
    MAIN --> ROLLING_YML
    ROLLING_YML --> BUILD_YML
    WEEKLY_REL --> RELEASE_YML
    WEEKLY_CRATE --> CRATE_YML
    NIGHTLY --> NIGHTLY_YML
    NIGHTLY_YML --> VERITA_RS
    NIGHTLY_YML --> CONFIG_TOML
```

Sources: [.github/workflows/ci.yml:1-25](), [.github/workflows/rolling-release.yml:1-15](), [.github/workflows/build.yml:1-15](), [.github/workflows/release.yml:1-10](), [.github/workflows/crate-updates.yml:1-10](), [.github/workflows/nightly-verita.yml:1-15](), [tools/verita/src/main.rs:1-30](), [tools/verita/run_configuration_all.toml:1-15]()

---

## GitHub Actions Workflows

### CI Workflow (`ci.yml`)
The CI workflow ([.github/workflows/ci.yml:1-25]()) gates PR merges and push events. It contains jobs for formatting (`fmt`), linting (`clippy`), manifest smoke testing (`create-manifest-smoke-test`), changed file filtering (`change_filter`), conditional `cargo-verus` testing (`cargo-verus-test`), line count testing (`line-count-test`), full testing (`full-test`), and basic cross-platform testing (`basic-test`).

- **`fmt`**: Runs `cargo fmt -- --check` and `verusfmt --check` on `ubuntu-24.04` [.github/workflows/ci.yml:27-52]().
- **`clippy`**: Runs `cargo clippy -- -D warnings` on `ubuntu-24.04` [.github/workflows/ci.yml:54-73]().
- **`full-test`**: Executes on `macos-14` (ARM64), fetching Z3 and CVC5, building in release mode with debug assertions enabled, and running `cargo nextest run --release -p air` and `cargo nextest run --release -p rust_verify_test` [.github/workflows/ci.yml:160-206]().
- **`basic-test`**: A matrix job running basic test suites across `macos-15-intel`, `ubuntu-24.04`, and `windows-2022` [.github/workflows/ci.yml:208-223]().

Sources: [.github/workflows/ci.yml:1-223](), [.github/workflows/README.md:8-56]()

### Rolling Release & Build Workflows (`rolling-release.yml` & `build.yml`)
When commits land on `main`, `rolling-release.yml` invokes `build.yml` as a reusable workflow across four platform targets (`macos`, `macos-x86_64`, `linux`, and `windows`) [.github/workflows/rolling-release.yml:1-23](), [.github/workflows/build.yml:1-42]().
1. **`build`**: Checks out the requested ref, retrieves Z3, generates a temporary toolchain manifest via `cargo run -p cargo-verus-toolchains --bin create-manifest`, builds Verus and `vstd` in release mode, and packages binaries into zip archives (`verus-<arch>-<os>.zip`) [.github/workflows/build.yml:50-111]().
2. **`publish`**: Downloads artifacts, extracts version details from `version.json`, updates the rolling GitHub release (ID `163437062`) using `verus-lang/action-update-release@v0.2`, uploads platform zip archives, and publishes the release [.github/workflows/rolling-release.yml:25-110]().

Sources: [.github/workflows/rolling-release.yml:1-110](), [.github/workflows/build.yml:1-132]()

### Release Promotion Workflow (`release.yml`)
Runs weekly on Mondays at midnight UTC [.github/workflows/release.yml:1-6](). It fetches the release information for ID `163437062`, checks out the tagged commit, creates a permanent versioned release (e.g. `release/v0.23.1`), copies all assets from the rolling release, and commits an automated toolchain manifest update via a pull request [.github/workflows/release.yml:13-134]().

Sources: [.github/workflows/release.yml:1-134](), [.github/workflows/README.md:92-122]()

### Documentation Workflow (`pages.yml`)
Triggers on pushes to `main` [.github/workflows/pages.yml:1-6](). It builds `verusdoc`, compiles the user and state machine guides using `mdbook`, builds landing pages with Jekyll, downloads coverage reports, and deploys the resulting static site to GitHub Pages [.github/workflows/pages.yml:23-97]().

Sources: [.github/workflows/pages.yml:1-97](), [.github/workflows/README.md:161-192]()

### Crate Updates Workflow (`crate-updates.yml`)
Runs weekly on Sundays at midnight UTC [.github/workflows/crate-updates.yml:1-6](). It updates crate versions using `source/tools/bump_crate_versions`, commits changes, publishes updated crates to crates.io, updates `Cargo.lock` for builtin and macro crates, and opens an automated PR if updates occurred [.github/workflows/crate-updates.yml:13-79]().

Sources: [.github/workflows/crate-updates.yml:1-79](), [.github/workflows/README.md:195-204]()

Sources: [.github/workflows/ci.yml:1-223](), [.github/workflows/rolling-release.yml:1-110](), [.github/workflows/build.yml:1-132](), [.github/workflows/release.yml:1-134](), [.github/workflows/pages.yml:1-97](), [.github/workflows/crate-updates.yml:1-79](), [.github/workflows/README.md:1-204]()

---

## Verita External Regression Harness

Verita is Verus's external regression test harness located in `tools/verita`. It clones, patches, and runs verification on major downstream verified projects (such as `vstd`, `ironkv`, `node-replication`, `verified-storage`, `memory-allocator`, `vest`, `svsm`, `anvil`, etc.) to detect regressions in Verus compiler and solver updates.

### Verita Architecture and Control Flow

```mermaid
graph TD
    subgraph "Nightly Trigger"
        CRON["nightly-verita.yml<br/>0 8 * * *"]
    end

    subgraph "Verita CLI Engine"
        MAIN["tools/verita/src/main.rs<br/>fn main()"]
        CONFIG["tools/verita/run_configuration_all.toml<br/>RunConfiguration"]
        DEPS["tools/verita/dependencies.rs<br/>inject_verus_patches()"]
    end

    subgraph "Downstream Projects"
        PROJ["Downstream Repositories<br/>(ironkv, svsm, vest, etc.)"]
        VERUS_EXEC["Verus Binary & Z3/Singular"]
    end

    CRON --> MAIN
    MAIN --> CONFIG
    MAIN --> DEPS
    DEPS --> PROJ
    PROJ --> VER_EXEC["Verus Verification Run"]
    VER_EXEC --> OUTPUT["tools/verita/output/<timestamp>-nightly/"]
```

Sources: [.github/workflows/nightly-verita.yml:1-77](), [tools/verita/src/main.rs:1-201](), [tools/verita/run_configuration_all.toml:1-40]()

### Configuration (`run_configuration_all.toml`)
The configuration file `tools/verita/run_configuration_all.toml` specifies the global Verus git repository, refspec, extra arguments, and an array of `[[project]]` entries [tools/verita/run_configuration_all.toml:1-142](). Each project definition includes:
- `name`: Identifier for the project [tools/verita/run_configuration_all.toml:8]()
- `git_url`: Remote Git repository URL [tools/verita/run_configuration_all.toml:9]()
- `refspec`: Branch or commit tag to test [tools/verita/run_configuration_all.toml:10]()
- `crate_roots`: Paths to crate roots or packages to verify [tools/verita/run_configuration_all.toml:11]()
- `extra_verus_args` / `extra_cargo_args`: Custom command-line flags for Verus or Cargo [tools/verita/run_configuration_all.toml:12-17]()
- `prepare_script`: Optional shell or PowerShell setup commands required before building/verifying [tools/verita/run_configuration_all.toml:52-70]()

Sources: [tools/verita/run_configuration_all.toml:1-142]()

### Nightly Verita Workflow (`nightly-verita.yml`)
The workflow `.github/workflows/nightly-verita.yml` runs daily at 5:00 UTC (8:00 EST equivalent schedule) on `ubuntu-24.04` with a 120-minute timeout [.github/workflows/nightly-verita.yml:1-18](). It:
1. Installs Rust, Python, Z3, and Singular [nightly-verita.yml:23-44]()
2. Builds Verus in release mode with Singular support (`--features singular`) [nightly-verita.yml:45-51]()
3. Builds Verita (`cargo build --release` in `tools/verita`) [nightly-verita.yml:52-56]()
4. Downloads previous run artifacts for regression comparison [nightly-verita.yml:57-67]()
5. Executes `./target/release/verita` with `--fail-on-error` against `run_configuration_all.toml` [nightly-verita.yml:68-77]()
6. Summarizes results into GitHub step summaries and uploads the `verita-results` artifact [nightly-verita.yml:78-115]()

Sources: [.github/workflows/nightly-verita.yml:1-114](), [tools/verita/src/main.rs:1-53]()

Sources: [.github/workflows/nightly-verita.yml:1-114](), [tools/verita/src/main.rs:1-201](), [tools/verita/run_configuration_all.toml:1-142]()

---

# Page: Testing Infrastructure

# Testing Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [.vscode/settings.json.template](.vscode/settings.json.template)
- [examples/iterators/slice_iter_mut.rs](examples/iterators/slice_iter_mut.rs)
- [source/air/Cargo.toml](source/air/Cargo.toml)
- [source/air/src/messages.rs](source/air/src/messages.rs)
- [source/docs/internal/record-history.md](source/docs/internal/record-history.md)
- [source/rust_verify/Cargo.toml](source/rust_verify/Cargo.toml)
- [source/rust_verify_test/tests/basic.rs](source/rust_verify_test/tests/basic.rs)
- [source/rust_verify_test/tests/common/mod.rs](source/rust_verify_test/tests/common/mod.rs)
- [source/rust_verify_test/tests/examples.rs](source/rust_verify_test/tests/examples.rs)
- [source/rust_verify_test/tests/output_json.rs](source/rust_verify_test/tests/output_json.rs)
- [source/rust_verify_test_macros/Cargo.toml](source/rust_verify_test_macros/Cargo.toml)
- [source/rust_verify_test_macros/src/examples.rs](source/rust_verify_test_macros/src/examples.rs)
- [source/rust_verify_test_macros/src/lib.rs](source/rust_verify_test_macros/src/lib.rs)
- [source/verus/src/record_history.rs](source/verus/src/record_history.rs)
- [source/verusdoc/Cargo.toml](source/verusdoc/Cargo.toml)
- [source/vir/Cargo.toml](source/vir/Cargo.toml)
- [source/vir/src/messages.rs](source/vir/src/messages.rs)
- [source/vir_macros/Cargo.toml](source/vir_macros/Cargo.toml)
- [source/vstd/mut_ref.rs](source/vstd/mut_ref.rs)

</details>



## Purpose and Scope
This page documents the testing infrastructure for Ver centered around the `rust_verify_test` crate [source/rust_verify_test/tests/common/mod.rs:1-204](). It covers the underlying test harness architecture (`common/mod.rs`), test macros (`rust_verify_test_macros`), example-based regression testing (`examples.rs`), diagnostic capture (`TestErr`, `Diagnostic`), and workflows for authoring and executing formal verification tests [source/rust_verify_test/tests/examples.rs:1-163]().

---

## 1. Test Harness Architecture (`rust_verify_test`)

The `rust_verify_test` crate provides programmatic APIs to invoke Verus compiler passes on synthetic or file-based code inputs, capture structured diagnostics via JSON or stderr parsing, and assert expected verification outcomes (success, failure, warnings, or specific error messages).

The core orchestration function is `verify_files_vstd_all_diags`, which sets up thread-local state, establishes temporary build directories, writes test files, invokes the Verus verifier binary, parses diagnostic outputs, and manages cleanup [source/rust_verify_test/tests/common/mod.rs:81-185]().

### Diagnostic Data Structures
Verification output and errors are captured into strongly typed Rust structs mirroring compiler diagnostics [source/rust_verify_test/tests/common/mod.rs:13-55]().
- `Diagnostic`: Contains error/warning metadata, message strings, diagnostic level, rendered text, and code identifiers [source/rust_verify_test/tests/common/mod.rs:40-46]().
- `DiagnosticSpan`: Tracks precise file locations, line/column ranges, byte offsets, primary status, and child text blocks [source/rust_verify_test/tests/common/mod.rs:20-31]().
- `TestErr`: Bundles vectors of `errors`, `warnings`, `notes`, `expand_errors_notes` (from `--expand-errors`), and optional raw `json_output` [source/rust_verify_test/tests/common/mod.rs:48-55]().

### Test Isolation and Directory Management
For each executing test, the harness creates an isolated input directory under `target/test_inputs/{test_binary}-{test_name}` [source/rust_verify_test/tests/common/mod.rs:117-124](). 
- If `VERUS_KEEP_TEST_DIR` is set to a non-zero value, the temporary directory is preserved, and the harness prints a command line string allowing developers to rerun the exact test via `vargo` [source/rust_verify_test/tests/common/mod.rs:90-132]().
- If a test fails and directory retention isn't disabled, the directory is kept for inspection; otherwise, it is automatically cleaned up upon success [source/rust_verify_test/tests/common/mod.rs:172-178]().

```mermaid
title "Test Harness Data Flow and Execution Pipeline"
graph TD
    subcode["Code Entity Space"]
        VFV["verify_files_vstd_all_diags"]
        TL["THREAD_LOCAL_TEST_NAME"]
        RV["run_verus"]
        PD["parse_diags"]
        TE["TestErr"]
    end

    subgraph "Execution Pipeline"
        A["Test Macro Invocation"] -->|Sets Name| TL
        TL -->|Reads Name| VFV
        VFV -->|Creates Temp Dir & Writes Files| RV
        RV -->|Executes Verus Binary| STDOUT[Stderr / Stdout Output]
        STDOUT -->|Raw Strings| PD
        PD -->|Deserializes JSON Diags| TE
        TE -->|Asserts Success or Error Matches| B["Test Assertion Result"]
    end

    VFV --> TL
    VFV --> RV
    RV --> PD
    PD --> TE
```
Sources: [source/rust_verify_test/tests/common/mod.rs:67-185]()

---

## 2. Test Macros and Syntax Extensions

Unit-style verification tests are defined using macro wrappers provided by `rust_verify_test_macros` (re-exported via `common/mod.rs`) [source/rust_verify_test/tests/common/mod.rs:10]().

### Common Macros
- `test_verify_one_file!`: Defines an individual test case that runs verification on a single code block or file, matching its result against expected outcomes (`Ok(())` or `Err(err) => ...`) [source/rust_verify_test/tests/basic.rs:6-16]().
- `verus_code!`: Captures an inline Verus code token stream and formats it into string literals for compiler ingestion [source/rust_verify_test/tests/basic.rs:7-15]().
- `verus_code_str!`: Expands Verus syntax blocks into `&str` constants, enabling shared snippet reuse across multiple test cases [source/rust_verify_test/tests/basic.rs:118-127]().

### Example Usage in Unit Tests
```rust
test_verify_one_file! {
    #[test] test1 verus_code! {
        fn test1() {
            assert(true);
            assert(!false);
        }
    } => Ok(())
}
```
*(Reference: [source/rust_verify_test/tests/basic.rs:6-16]())*

```mermaid
title "Macro Expansion to Verification Request"
graph TD
    subcode["Code Entity Space"]
        VC["verus_code!"]
        TV1["test_verify_one_file!"]
        VF["verify_files"]
    end

    subgraph "Macro Expansion"
        M1["Verus Code Token Stream"] -->|Parsed by Macro| M2["String Literal Code Block"]
        M2 -->|Passed to| M3["test_verify_one_file! macro expansion"]
        M3 -->|Generates #[test] fn| M4["Rust Unit Test Function"]
        M4 -->|Invokes| VF
    end

    VC --> M1
    TV1 --> M3
    VF --> VFV_CODE["verify_files_vstd"]
```
Sources: [source/rust_verify_test/tests/common/mod.rs:57-64](), [source/rust_verify_test/tests/basic.rs:6-16]()

---

## 3. Example-Based Tests (`examples.rs`)

Verus maintains a comprehensive suite of examples under the `examples/` directory (including guides, resource models, state machines, and summer school exercises) [source/rust_verify_test/tests/examples.rs:17-27](). The `examples.rs` test driver uses the `examples_in_dir!` macro to automatically discover and execute verification checks on every `.rs` file found in these directories [source/rust_verify_test/tests/examples.rs:6]().

### Directive Parsing
The example test driver inspects the first line of each example source file to determine its expected behavior mode and command-line flags [source/rust_verify_test/tests/examples.rs:38-51]().

| First Line Command | Associated `Mode` / Action |
| :--- | :--- |
| `// ... expect-success` | `Mode::ExpectSuccess` — Verifies that verification succeeds with zero errors [source/rust_verify_test/tests/examples.rs:53]() |
| `// ... expect-errors` | `Mode::ExpectErrors` — Expects verification or compilation to abort with errors [source/rust_verify_test/tests/examples.rs:54]() |
| `// ... expect-failures` | `Mode::ExpectFailures` — Expects verification assertion failures (`failures > 0`) [source/rust_verify_test/tests/examples.rs:55]() |
| `// ... expect-warnings` | `Mode::ExpectWarnings` — Expects success along with emitted warnings [source/rust_verify_test/tests/examples.rs:56]() |
| `// ... expand-errors` | Sets mode to `ExpectFailures` and passes `--expand-errors` option [source/rust_verify_test/tests/examples.rs:57-60]() |
| `// ... ignore --- {reason}` | Skips the test entirely, requiring a visual separator `---` and a descriptive reason [source/rust_verify_test/tests/examples.rs:65-86]() |

Sources: [source/rust_verify_test/tests/examples.rs:31-92]()

---

## 4. Writing and Running Verification Tests

### Adding a New Unit Test
1. Open an existing test file in `source/rust_verify_test/tests/` (e.g., `basic.rs`) or create a new test module [source/rust_verify_test/tests/basic.rs:1-4]().
2. Use the `test_verify_one_file!` macro with `#[test]` [source/rust_verify_test/tests/basic.rs:6-16]().
3. Specify expected outcomes using `Ok(())` for valid proofs or `Err(err) => assert_one_fails(err)` for expected assertion failures [source/rust_verify_test/tests/basic.rs:15-26]().

### Debugging Failed Tests with `VERUS_KEEP_TEST_DIR`
When a test fails unexpectedly, run cargo with environment variable preservation enabled:
```bash
VERUS_KEEP_TEST_DIR=1 vargo test -p rust_verify_test --test basic test1_fails
```
The test harness outputs a ready-to-run `vargo run` command pointing directly to the generated source files inside `target/test_inputs/` [source/rust_verify_test/tests/common/mod.rs:90-103]().

Sources: [source/rust_verify_test/tests/common/mod.rs:90-132](), [source/rust_verify_test/tests/basic.rs:6-27]()

---

# Page: Documentation and Auxiliary Tools

# Documentation and Auxiliary Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dependencies/prettyplease/src/expr.rs](dependencies/prettyplease/src/expr.rs)
- [dependencies/prettyplease/src/lib.rs](dependencies/prettyplease/src/lib.rs)
- [dependencies/prettyplease/src/stmt.rs](dependencies/prettyplease/src/stmt.rs)
- [source/builtin_macros/src/rustdoc.rs](source/builtin_macros/src/rustdoc.rs)
- [source/docs/guide/src/SUMMARY.md](source/docs/guide/src/SUMMARY.md)
- [source/docs/guide/src/features.md](source/docs/guide/src/features.md)
- [source/docs/guide/src/forall.md](source/docs/guide/src/forall.md)
- [source/docs/guide/src/multitriggers.md](source/docs/guide/src/multitriggers.md)
- [source/docs/guide/src/quants.md](source/docs/guide/src/quants.md)
- [source/docs/guide/src/reference-decreases-to.md](source/docs/guide/src/reference-decreases-to.md)
- [source/docs/guide/src/reference-reveal-hide.md](source/docs/guide/src/reference-reveal-hide.md)
- [source/docs/guide/src/spec_closures.md](source/docs/guide/src/spec_closures.md)
- [source/docs/guide/src/static.md](source/docs/guide/src/static.md)
- [source/docs/guide/src/verus_macro_intro.md](source/docs/guide/src/verus_macro_intro.md)
- [source/docs/publications-and-projects/_projects/alpha-verus.md](source/docs/publications-and-projects/_projects/alpha-verus.md)
- [source/docs/publications-and-projects/_projects/atmosphere-kisv.md](source/docs/publications-and-projects/_projects/atmosphere-kisv.md)
- [source/docs/publications-and-projects/_projects/atmosphere-sosp.md](source/docs/publications-and-projects/_projects/atmosphere-sosp.md)
- [source/docs/publications-and-projects/_projects/auto-verus.md](source/docs/publications-and-projects/_projects/auto-verus.md)
- [source/docs/publications-and-projects/_projects/expert-proof-writing.md](source/docs/publications-and-projects/_projects/expert-proof-writing.md)
- [source/docs/publications-and-projects/_projects/llm-mainstream.md](source/docs/publications-and-projects/_projects/llm-mainstream.md)
- [source/docs/publications-and-projects/_projects/owlc.md](source/docs/publications-and-projects/_projects/owlc.md)
- [source/docs/publications-and-projects/_projects/safe-array.md](source/docs/publications-and-projects/_projects/safe-array.md)
- [source/docs/publications-and-projects/_projects/safe-verus.md](source/docs/publications-and-projects/_projects/safe-verus.md)
- [source/docs/publications-and-projects/_projects/verified-ostd.md](source/docs/publications-and-projects/_projects/verified-ostd.md)
- [source/docs/publications-and-projects/_projects/veristruct.md](source/docs/publications-and-projects/_projects/veristruct.md)
- [source/tools/docs.sh](source/tools/docs.sh)
- [source/tools/line_count/.cargo/config.toml](source/tools/line_count/.cargo/config.toml)
- [source/tools/line_count/.gitignore](source/tools/line_count/.gitignore)
- [source/tools/line_count/README.md](source/tools/line_count/README.md)
- [source/tools/line_count/src/main.rs](source/tools/line_count/src/main.rs)
- [source/verusdoc/src/main.rs](source/verusdoc/src/main.rs)

</details>



## Purpose and Scope
This page documents the auxiliary tooling, documentation generation pipelines, and metrics measurement systems used across the Verus codebase. This includes the `mdbook` user guides, the `verusdoc` documentation post-processor (`source/verusdoc/src/main.rs` [source/verusdoc/src/main.rs:1-53](), `source/builtin_macros/src/rustdoc.rs` [source/builtin_macros/src/rustdoc.rs:1-65]()), the documentation build orchestration script (`source/tools/docs.sh` [source/tools/docs.sh:1-63]()), and the `line_count` proof-metrics verification accounting utility (`source/tools/line_count/src/main.rs` [source/tools/line_count/src/main.rs:1-53](), `source/tools/line_count/README.md` [source/tools/line_count/README.md:1-40]()).

Sources: [source/docs/guide/src/SUMMARY.md:1-5](), [source/tools/docs.sh:1-63](), [source/verusdoc/src/main.rs:1-53](), [source/builtin_macros/src/rustdoc.rs:1-65](), [source/tools/line_count/src/main.rs:1-53](), [source/tools/line_count/README.md:1-40]()

## The mdbook Guides
The official user manual, tutorials, and reference guides are authored using `mdbook` and located under `source/docs/guide/`. The book structure is defined in `SUMMARY.md` [source/docs/guide/src/SUMMARY.md:1-40]() and covers:
- **Fundamentals**: Introduces the `verus!` macro (`source/docs/guide/src/verus_macro_intro.md` [source/docs/guide/src/verus_macro_intro.md:1-25]()), basic specifications, modes, recursion, loops, datatypes, closures, and quantifiers (`source/docs/guide/src/quants.md` [source/docs/guide/src/quants.md:1-30]()).
- **Proof Development**: Covers invariant design, SMT failures, profiling, opaque functions, `assert_by_compute`, and calculation proofs.
- **Verification and Rust**: Explores mutation, borrows, traits, higher-order functions, concurrency, and container verification (such as Binary Search Trees).
- **Reference Manual**: Provides quick reference tables for supported and unsupported Rust features (`source/docs/guide/src/features.md` [source/docs/guide/src/features.md:1-50]()), syntax interpretations, and grammar specifications (e.g. `decreases_to!` `source/docs/guide/src/reference-decreases-to.md` [source/docs/guide/src/reference-decreases-to.md:1-30]()).

Sources: [source/docs/guide/src/SUMMARY.md:1-40](), [source/docs/guide/src/verus_macro_intro.md:1-25](), [source/docs/guide/src/quants.md:1-30](), [source/docs/guide/src/features.md:1-50](), [source/docs/guide/src/reference-decreases-to.md:1-30]()

## Documentation Generation and Post-Processing (`verusdoc`)
Standard `rustdoc` does not inherently understand Verus-specific syntax extensions like function modes (`spec`, `proof`, `exec`), preconditions (`requires`), postconditions (`ensures`), recommends clauses, or broadcast groups. To provide rich documentation for `vstd` and user crates, Verus utilizes a two-phase documentation workflow:

1. **Attribute Injection**: During macro expansion when `VERUSDOC=1` is active, `verus_builtin_macros` appends custom documentation attributes into generated item structures (`source/builtin_macros/src/rustdoc.rs` [source/builtin_macros/src/rustdoc.rs:1-65]()). These are formatted as markdown code blocks tagged with `// verusdoc_special_attr` followed by attribute names (`modes`, `requires`, `ensures`, `recommends`, `returns`, `body`).
2. **HTML Post-Processing**: The `verusdoc` utility (`source/verusdoc/src/main.rs` [source/verusdoc/src/main.rs:1-53]()) traverses the generated `doc/` directory using `kuchikiki` and `html5ever`. It parses the embedded JSON signature metadata (`DocSigInfo`), strips out raw attribute tags, and injects syntax-highlighted specification blocks wrapped in custom CSS classes.

```mermaid
graph TD
    A["source/tools/docs.sh"] -->|"Sets VERUSDOC=1"| B["rustdoc"]
    B -->|"Outputs raw HTML with verusdoc_special_attr"| C["source/verusdoc/src/main.rs"]
    C -->|"Parses DOM via kuchikiki and injects CSS classes"| D["doc/vstd/index.html"]
    E["source/builtin_macros/src/rustdoc.rs"] -->|"Injects #[doc] attributes"| B

    subgraph "Code Entity Space"
      A["source/tools/docs.sh"]
      C["source/verusdoc/src/main.rs"]
      E["source/builtin_macros/src/rustdoc.rs"]
    end
```
Sources: [source/tools/docs.sh:1-63](), [source/builtin_macros/src/rustdoc.rs:1-65](), [source/verusdoc/src/main.rs:1-53]()

## Documentation Build Scripts
The documentation build script `source/tools/docs.sh` automates the complete `vstd` documentation build pipeline. It performs the following steps:
- Detects the host architecture (`x86_64` or `aarch64`) and dynamic library extension (`so` or `dylib`) [source/tools/docs.sh:1-30]().
- Activates the build environment and builds `verusdoc` alongside `vstd` without verification (`--vstd-no-verify`) [source/tools/docs.sh:31-33]().
- Invokes `rustdoc` with `RUSTC_BOOTSTRAP=1`, `VERUSDOC=1`, internal compiler flags, unstable features (`stmt_expr_attributes`, `register_tool`, etc.), and required extern crates (`verus_builtin`, `verus_builtin_macros`, `verus_state_machines_macros`) [source/tools/docs.sh:35-58]().
- Executes the compiled post-processor `./target/debug/verusdoc` to finalize the documentation HTML files [source/tools/docs.sh:60-63]().

Sources: [source/tools/docs.sh:1-63]()

## Line Count Proof-Metrics Tool (`line_count`)
The `line_count` tool (`source/tools/line_count/src/main.rs` [source/tools/line_count/src/main.rs:1-53](), `source/tools/line_count/README.md` [source/tools/line_count/README.md:1-40]()) measures the scale and composition of verification efforts in a Verus project. It categorizes code lines into distinct attribution categories (`CodeKind`):
- `Trusted`: System specifications and items marked with `#[verus::trusted]` that constitute the trusted computing base (TCB) requiring manual review.
- `Spec`: Specification functions and expressions.
- `Proof`: Proof blocks, lemmas, and assertions.
- `Exec`: Executable implementation code.
- `Comment` / `Layout`: Comments, whitespace, and formatting delimiters.

```mermaid
graph TD
    A["RunMode (DepsPath / Files)"] -->|"find_rust_files / get_dependencies"| B["process_file(config, path)"]
    B -->|"Analyzes lines and assigns CodeKind"| C["file_summaries (BTreeMap<Vec<CodeKind>, usize>)"]
    C -->|"Aggregates via Iterator::sum"| D["Summary total"]
    D -->|"Formats table or serializes JSON"| E["stdout / stderr"]

    subgraph "Code Entity Space"
      A["RunMode / line_count_lib::config::Config"]
      B["process_file"]
      C["Summary"]
    end
```
Sources: [source/tools/line_count/src/main.rs:1-53](), [source/tools/line_count/README.md:1-40]()

---

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.git-blame-ignore-revs](.git-blame-ignore-revs)
- [.github/pull_request_template.md](.github/pull_request_template.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [INSTALL.md](INSTALL.md)
- [README.md](README.md)
- [source/.envrc](source/.envrc)
- [tools/activate](tools/activate)
- [tools/activate.fish](tools/activate.fish)
- [tools/shell.nix](tools/shell.nix)

</details>



This page serves as a guide for new users and contributors entering the Verus project. Verus is a verification tool for Rust code that relies on powerful SMT solvers to statically check correctness without runtime overhead [README.md:5-14](). 

For detailed instructions and tutorials, explore the child pages below:
- **[Installation and Setup](#8.1)**: Installing prebuilt binaries, building from source, and setting up editors.
- **[Contributing to Verus](#8.2)**: Contributing code, running tests, formatting requirements, and PR guidelines.
- **[Tutorial Examples](#8.3)**: Exploring the `examples/` directory, guides, and exercises.

Sources: [README.md:5-33]()

---

## 8.1. Installation and Setup

Getting Verus running on your system depends on whether you are an end-user or a developer building from source. End-users can quickly download pre-built binary releases for major operating systems (macOS, Linux, and Windows) [INSTALL.md:1-16](). Developers who want to modify the verifier itself must build Verus from source using the `vargo` build wrapper [BUILD.md:1-30](), [tools/activate:1-25]().

Editor configuration—particularly for VS Code via `rust-analyzer`—ensures smooth development workflows with syntax highlighting and LSP integration [CONTRIBUTING.md:74-80](). For detailed instructions on installing toolchains, handling OS-specific requirements like macOS Gatekeeper, and configuring your environment, see [Installation and Setup](#8.1).

Diagram: Installation and Environment Architecture
```mermaid
graph TB
    subgraph "Installation Options"
        Binary["BinaryReleases"]
        Source["SourceBuild"]
    end
    
    subgraph "Environment Setup"
        Toolchain["RustupToolchain"]
        Z3["SMTSolverZ3"]
        Editor["EditorConfig"]
    end
    
    subgraph "Verification and Use"
        VerusCli["verusCommand"]
        VstdLib["vstdStandardLibrary"]
    end
    
    Binary --> Toolchain
    Source --> Toolchain
    Source --> Z3
    Toolchain --> Editor
    Editor --> VerusCli
    VerusCli --> VstdLib
```
Sources: [INSTALL.md:1-88](), [BUILD.md:1-80](), [CONTRIBUTING.md:74-80]()

---

## 8.2. Contributing to Verus

Verus welcomes open-source contributions, ranging from bug reports and documentation to new verifier features and standard library modules [CONTRIBUTING.md:1-5](). Because the verifier is complex and critical for correctness, contributions adhere to strict quality standards, human-written pull request descriptions, and disclosure rules for AI-assisted code [CONTRIBUTING.md:19-40]().

Before submitting code, contributors must ensure proper formatting using `verusfmt` and `rustfmt`, and run test suites via `vargo test` [CONTRIBUTING.md:45-73](), [CONTRIBUTING.md:124-141](). For complete guidelines on PR expectations, test execution, and internal code documentation, see [Contributing to Verus](#8.2).

Diagram: Contribution Workflow
```mermaid
graph LR
    subgraph "Contribution Workflow"
        Issue["IdentifyIssue"]
        Code["ImplementChanges"]
        Format["CheckAndFormat"]
        Test["RunTestSuite"]
        PR["SubmitPullRequest"]
    end
    
    Issue --> Code
    Code --> Format
    Format --> Test
    Test --> PR
```
Sources: [CONTRIBUTING.md:1-141]()

---

## 8.3. Tutorial Examples

To understand how to write verified Rust code, Verus provides a rich collection of examples spanning basic functions, data structures, loops, and advanced concurrent state machines [README.md:47-54](). Navigating the `examples/` directory and unit test files offers concrete demonstrations of specifications (`requires`, `ensures`), proof blocks, and the `vstd` library [README.md:47-54]().

For a structured tour of guide examples, state machine tutorials, iterators, integer rings, and summer school exercises, see [Tutorial Examples](#8.3).

Diagram: Example Categories and Resources
```mermaid
graph TB
    subgraph "Example Resources"
        ExDir["ExamplesDirectory"]
        Tests["RustVerifyTests"]
        Playground["VerusPlayground"]
    end
    
    subgraph "Verification Topics"
        Basic["BasicSpecs"]
        Collections["CollectionsSeqMap"]
        Concurrency["StateMachines"]
    end
    
    ExDir --> Basic
    ExDir --> Collections
    Tests --> Concurrency
    Playground --> Basic
```
Sources: [README.md:28-54]()

---

# Page: Installation and Setup

# Installation and Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.git-blame-ignore-revs](.git-blame-ignore-revs)
- [.github/pull_request_template.md](.github/pull_request_template.md)
- [BUILD.md](BUILD.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [INSTALL.md](INSTALL.md)
- [README.md](README.md)
- [examples/imo_1988_6.rs](examples/imo_1988_6.rs)
- [source/.envrc](source/.envrc)
- [source/docs/guide/src/profiling.md](source/docs/guide/src/profiling.md)
- [source/rust_verify_test/tests/operators.rs](source/rust_verify_test/tests/operators.rs)
- [source/tools/get-z3.ps1](source/tools/get-z3.ps1)
- [source/tools/get-z3.sh](source/tools/get-z3.sh)
- [source/vstd/std_specs/ops.rs](source/vstd/std_specs/ops.rs)
- [tools/activate](tools/activate)
- [tools/activate.fish](tools/activate.fish)
- [tools/shell.nix](tools/shell.nix)

</details>



This document provides instructions for installing Verus on your system, setting up the development environment, and configuring editors. There are two primary installation methods: installing from pre-built binary releases (recommended for most users) or building from source. For information about setting up a development environment to contribute to Verus, see [Contributing to Verus](#8.2). For details about the `vargo` build tool and `cargo-verus` CLI used after installation, see [vargo Build Tool](#7.2) and [cargo-verus CLI](#7.3).

Sources: [INSTALL.md:1-20](), [BUILD.md:1-8]()

## Installation Methods Overview

Verus can be installed through two main paths depending on your use case:

Title: Binary vs Source Installation Decision Architecture
```mermaid
graph TB
    Start["Install Verus"]
    Decision{"Installation Method"}
    Binary["Binary Release<br/>INSTALL.md"]
    Source["Build from Source<br/>BUILD.md"]
    
    BinaryPrereq["Prerequisites:<br/>• rustup<br/>• Rust toolchain per release"]
    SourcePrereq["Prerequisites:<br/>• rustup<br/>• rust-toolchain.toml<br/>• Z3 4.16.0<br/>• tools/get-z3.sh"]
    
    BinarySteps["Steps:<br/>1. Download from releases<br/>2. Unzip archive<br/>3. ./verus checks toolchain<br/>4. rustup install if needed"]
    SourceSteps["Steps:<br/>1. Clone repository<br/>2. source tools/activate<br/>3. tools/get-z3.sh<br/>4. vargo build --release"]
    
    BinaryOutput["Output:<br/>• verus executable<br/>• vstd.vir<br/>• libvstd.rlib<br/>• libbuiltin_macros.so/dll<br/>• libstate_machines_macros.so/dll"]
    SourceOutput["Output:<br/>• target-verus/release/verus<br/>• tools/vargo/target/release/vargo<br/>• vstd.vir (verified)<br/>• All .rlib libraries"]
    
    Start --> Decision
    Decision -->|"End user"| Binary
    Decision -->|"Developer or<br/>specific commit"| Source
    
    Binary --> BinaryPrereq
    Source --> SourcePrereq
    BinaryPrereq --> BinarySteps
    SourcePrereq --> SourceSteps
    BinarySteps --> BinaryOutput
    SourceSteps --> SourceOutput
```
Sources: [INSTALL.md:1-6](), [BUILD.md:1-6](), [README.md:28-35]()

## Platform Support

Verus provides first-tier support for recent OS distributions with pre-built release artifacts:

| Platform | Architecture | Notes |
|----------|-------------|-------|
| MacOS 14 | arm (Apple Silicon) | Pre-built binaries available [INSTALL.md:6]() |
| MacOS 15 | x86_64 | Pre-built binaries available [INSTALL.md:7]() |
| Windows 2022 | x86_64 | Pre-built binaries available [INSTALL.md:8]() |
| Ubuntu 24.04 | x86_64 | Pre-built binaries available [INSTALL.md:9]() |

The general rule is that Verus lags GitHub's releases by one version. For other platforms, you must build from source [INSTALL.md:3-11]().

Sources: [INSTALL.md:3-11]()

## Installing from Binary Releases

Title: Binary Installation Workflow
```mermaid
graph TB
    Download["Download Release<br/>github.com/verus-lang/verus/releases"]
    Unzip["Unzip Archive<br/>Extract to verus directory"]
    MacOS{"MacOS Platform?"}
    Gatekeeper["Run macos_allow_gatekeeper.sh<br/>Remove quarantine"]
    CheckRustup["Run ./verus<br/>Check for rustup"]
    RustupExists{"rustup available?"}
    InstallRustup["Install rustup<br/>curl https://sh.rustup.rs"]
    CheckToolchain["Run ./verus again<br/>Check for toolchain"]
    ToolchainExists{"Toolchain installed?"}
    InstallToolchain["rustup install <version>-<arch>"]
    Ready["Ready to Use<br/>./verus <file.rs>"]
    
    Download --> Unzip
    Unzip --> MacOS
    MacOS -->|Yes| Gatekeeper
    MacOS -->|No| CheckRustup
    Gatekeeper --> CheckRustup
    CheckRustup --> RustupExists
    RustupExists -->|No| InstallRustup
    RustupExists -->|Yes| CheckToolchain
    InstallRustup --> CheckToolchain
    CheckToolchain --> ToolchainExists
    ToolchainExists -->|No| InstallToolchain
    ToolchainExists -->|Yes| Ready
    InstallToolchain --> Ready
```
Sources: [INSTALL.md:19-88]()

### Step 1: Download Binary Release

Verus provides two types of binary releases:
1. **Weekly point releases** (recommended): Available at `https://github.com/verus-lang/verus/releases/latest` [INSTALL.md:23-25]()
2. **Rolling release**: Tracks the latest commit on `main`, marked "pre-release" on the release page [INSTALL.md:27-29]()

Download the appropriate asset for your platform from the release page [INSTALL.md:31]().

Sources: [INSTALL.md:21-31]()

### Step 2: Extract Archive

Extract the downloaded archive to a directory. For example [INSTALL.md:33-41]():

```bash
unzip verus-0.2025.06.24.77d5bbe-x86-macos.zip
mv verus-x86-macos verus
cd verus
```

The extracted directory contains the `verus` executable, `vstd.vir`, `libvstd.rlib`, supporting macro libraries, and the Z3 solver [INSTALL.md:33-44]().

Sources: [INSTALL.md:33-44]()

### Step 3: MacOS Gatekeeper Configuration

On MacOS only, binaries and libraries are quarantined by Gatekeeper [INSTALL.md:45-48](). Run the provided script to remove quarantine attributes [INSTALL.md:50-53]():

```bash
bash macos_allow_gatekeeper.sh
```

Sources: [INSTALL.md:45-53]()

### Step 4: Install Rust Toolchain

The `verus` binary requires a specific Rust toolchain version [INSTALL.md:55-58](). Run `./verus` to check and follow the instructions provided if `rustup` or the specific toolchain is missing [INSTALL.md:55-83]().

Sources: [INSTALL.md:55-83]()

### Step 5: Verify Installation

Once the toolchain is installed, verify your installation by running Verus on a sample file [INSTALL.md:85-88]().

Sources: [INSTALL.md:85-88]()

## Building from Source

### Prerequisites

Building Verus from source requires:
1. **Z3 SMT Solver** (version 4.16.0) [BUILD.md:28]
2. **Rust toolchain** (version specified in `rust-toolchain.toml`) [BUILD.md:66]
3. **Build tools**: `cargo`, `rustup` [BUILD.md:38-40]

Sources: [BUILD.md:1-40]()

Title: Source Build Pipeline and Code Entities
```mermaid
graph TB
    subgraph "Setup Phase"
        GetZ3Script["tools/get-z3.sh<br/>tools/get-z3.ps1"]
        Z3Binary["source/z3<br/>source/z3.exe"]
        SetZ3["Set VERUS_Z3_PATH"]
        
        GetZ3Script --> Z3Binary
        Z3Binary --> SetZ3
    end
    
    subgraph "Activation Phase: tools/activate"
        ActivateScript["source ../tools/activate<br/>source ../tools/activate.fish<br/>../tools/activate.bat<br/>../tools/activate.ps1"]
        CargoWrapper["cd tools/vargo<br/>cargo build --release"]
        VargoExe["tools/vargo/target/release/vargo"]
        ExportPath["export PATH=tools/vargo/target/release:$PATH"]
        
        ActivateScript --> CargoWrapper
        CargoWrapper --> VargoExe
        VargoExe --> ExportPath
    end
    
    subgraph "Build Phase: vargo build --release"
        VargoBuildCmd["vargo build --release"]
        
        RustVerifyBuild["source/rust_verify/src/main.rs<br/>→ cargo build"]
        VstdBuild["source/vstd/vstd.rs<br/>→ verus --is-vstd"]
        BuiltinBuild["source/builtin/src/lib.rs<br/>→ cargo build"]
        MacrosBuild["source/builtin_macros/src/lib.rs<br/>source/state_machines_macros/src/lib.rs<br/>→ cargo build"]
        
        VargoBuildCmd --> RustVerifyBuild
        VargoBuildCmd --> VstdBuild
        VargoBuildCmd --> BuiltinBuild
        VargoBuildCmd --> MacrosBuild
    end
    
    subgraph "Output: target-verus/release/"
        VerusBin["verus / verus.exe"]
        VstdVIR["vstd.vir"]
        VstdRlib["libvstd.rlib"]
        BuiltinRlib["libbuiltin.rlib"]
        MacrosSo["libbuiltin_macros.so/.dll<br/>libstate_machines_macros.so/.dll"]
        
        RustVerifyBuild --> VerusBin
        VstdBuild --> VstdVIR
        VstdBuild --> VstdRlib
        BuiltinBuild --> BuiltinRlib
        MacrosBuild --> MacrosSo
    end
    
    SetZ3 -.VERUS_Z3_PATH.-> VargoBuildCmd
    ExportPath -.vargo.-> VargoBuildCmd
```
Sources: [BUILD.md:1-79](), [tools/activate:1-25](), [source/tools/get-z3.sh:3]()

### Step 1: Setup Z3 Solver

Navigate to `source` and run the download script for Z3 4.16.0 [BUILD.md:21-36](), [source/tools/get-z3.sh:3]():

**Unix/macOS:**
```bash
cd source
./tools/get-z3.sh
```

**Windows:**
```powershell
cd source
.\tools\get-z3.ps1
```

Alternatively, download Z3 4.16.0 from GitHub and set `VERUS_Z3_PATH` [BUILD.md:25-36](), [source/tools/get-z3.sh:3]().

Sources: [BUILD.md:21-36](), [source/tools/get-z3.sh:1-43](), [source/tools/get-z3.ps1:1-9]()

### Step 2: Activate Development Environment

Activate the development environment using the shell activation scripts [BUILD.md:44-55](), [tools/activate:1-25]():

| Shell | Command | Script Path |
|-------|---------|-------------|
| Bash/Zsh | `source ../tools/activate` | [tools/activate:1-25]() |
| Fish | `source ../tools/activate.fish` | [tools/activate.fish:1-19]() |
| Windows CMD | `..\tools\activate.bat` | [BUILD.md:53]() |
| Windows PowerShell | `..\tools\activate.ps1` | [BUILD.md:54]() |

The activation script builds `vargo`, adds it to `PATH`, and sets up the cargo wrapper [tools/activate:13-25](). Direnv users can utilize [source/.envrc:1]() for automatic activation [BUILD.md:48, 162]().

Sources: [BUILD.md:44-63](), [tools/activate:1-25](), [source/.envrc:1]()

### Step 3: Build Verus

From the `source` directory, run [BUILD.md:46, 75]():

```bash
vargo build --release
```

This builds the `rust_verify` binary [source/rust_verify/src/main.rs](), foundational crates (`builtin`, `builtin_macros`, `state_machines_macros`), and verifies the standard library `vstd` [BUILD.md:80-86]().

Sources: [BUILD.md:46-87]()

## Running Verus After Installation

After building or installing, you can run Verus directly or via `vargo` [BUILD.md:103-127]().

```bash
vargo run -p rust_verify --release -- ../examples/vectors.rs
```

Or execute the binary directly [BUILD.md:118-125]():

```bash
./target-verus/release/verus ../examples/vectors.rs
```

Sources: [BUILD.md:103-127]()

## Installed Components Reference

Title: Installed File System Layout and Code Entities
```mermaid
graph TB
    subgraph "Binary Distribution"
        BinRoot["verus/ (installation directory)"]
        BinVerus["verus or verus.exe"]
        BinZ3["z3 or z3.exe<br/>(Z3 4.16.0)"]
        BinVstdVIR["vstd.vir"]
        BinVstdRlib["libvstd.rlib"]
        BinBuiltin["libbuiltin.rlib"]
        BinMacros["libbuiltin_macros.so/.dll<br/>libstate_machines_macros.so/.dll"]
        
        BinRoot --> BinVerus
        BinRoot --> BinZ3
        BinRoot --> BinVstdVIR
        BinRoot --> BinVstdRlib
        BinRoot --> BinBuiltin
        BinRoot --> BinMacros
    end
    
    subgraph "Source Build"
        SrcRoot["verus/ (repository root)"]
        SrcTools["tools/vargo/target/release/vargo"]
        SrcZ3["source/z3 or source/z3.exe"]
        SrcTarget["source/target-verus/release/"]
        SrcVerus["source/target-verus/release/verus"]
        SrcArtifacts["source/target-verus/release/<br/>vstd.vir, libvstd.rlib,<br/>libbuiltin.rlib, *.so/*.dll"]
        
        SrcRoot --> SrcTools
        SrcRoot --> SrcZ3
        SrcRoot --> SrcTarget
        SrcTarget --> SrcVerus
        SrcTarget --> SrcArtifacts
    end
```
Sources: [INSTALL.md:33-43](), [BUILD.md:74-79](), [source/tools/get-z3.sh:3]()

| Component | Binary Location | Source Build Location | Role | Source Crate |
|-----------|----------------|----------------------|------|--------------|
| `verus` / `verus.exe` | Installation root | `source/target-verus/release/` | Main verifier executable | [source/rust_verify/src/main.rs]() |
| `vstd.vir` | Installation root | `source/target-verus/release/` | Verified IR of standard library | [source/vstd/vstd.rs]() |
| `libvstd.rlib` | Installation root | `source/target-verus/release/` | Compiled standard library | [source/vstd/]() |
| `libbuiltin.rlib` | Installation root | `source/target-verus/release/` | Core types: `Ghost`, `Tracked`, `int`, `nat` | [source/builtin/src/lib.rs]() |
| `libbuiltin_macros.so`/`.dll` | Installation root | `source/target-verus/release/` | `verus!` macro implementation | [source/builtin_macros/src/lib.rs]() |
| `libstate_machines_macros.so`/`.dll` | Installation root | `source/target-verus/release/` | `state_machine!` macro | [source/state_machines_macros/src/lib.rs]() |
| `z3` / `z3.exe` | Installation root | `source/` | Z3 SMT solver (v4.16.0) | Downloaded via [source/tools/get-z3.sh:3]() |

Sources: [INSTALL.md:33-43](), [BUILD.md:74-79](), [source/tools/get-z3.sh:3]()

## Troubleshooting

- **Missing Rust toolchain**: Run `rustup install <version>` as requested by the verifier error message [INSTALL.md:55-83]().
- **Z3 not found**: Verify `VERUS_Z3_PATH` points correctly to Z3 4.16.0 or re-run `./tools/get-z3.sh` [BUILD.md:25-36](), [source/tools/get-z3.sh:3]().
- **MacOS Gatekeeper warnings**: Run `bash macos_allow_gatekeeper.sh` in the binary directory [INSTALL.md:45-53]().

Sources: [INSTALL.md:45-83](), [BUILD.md:25-36](), [source/tools/get-z3.sh:3]()

## Next Steps

- Explore the [Verus Tutorial and Reference](https://verus-lang.github.io/verus/guide/getting_started.html) [README.md:32-33]()
- Review [Contributing to Verus](#8.2) for development guidelines [CONTRIBUTING.md:1-40]()

Sources: [README.md:28-44](), [CONTRIBUTING.md:1-40]()

---

# Page: Contributing to Verus

# Contributing to Verus

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.git-blame-ignore-revs](.git-blame-ignore-revs)
- [.github/pull_request_template.md](.github/pull_request_template.md)
- [.github/workflows/README.md](.github/workflows/README.md)
- [.github/workflows/build.yml](.github/workflows/build.yml)
- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/coverage.yml](.github/workflows/coverage.yml)
- [.github/workflows/crate-updates.yml](.github/workflows/crate-updates.yml)
- [.github/workflows/nightly-verita.yml](.github/workflows/nightly-verita.yml)
- [.github/workflows/pages.yml](.github/workflows/pages.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [.github/workflows/rolling-release.yml](.github/workflows/rolling-release.yml)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [INSTALL.md](INSTALL.md)
- [README.md](README.md)
- [rust-toolchain.toml](rust-toolchain.toml)
- [source/.envrc](source/.envrc)
- [source/rust_verify/src/hir_hide_reveal_rewrite.rs](source/rust_verify/src/hir_hide_reveal_rewrite.rs)
- [tools/activate](tools/activate)
- [tools/activate.fish](tools/activate.fish)
- [tools/shell.nix](tools/shell.nix)
- [tools/verita/run_configuration_all.toml](tools/verita/run_configuration_all.toml)

</details>



## Purpose and Scope

This page provides guidelines for contributing code, tests, and documentation to the Verus project. It covers the development workflow, testing procedures, code formatting requirements, and contribution best practices.

For installation instructions, see [Installation and Setup](#8.1). For information about the build system infrastructure, see [Build System and Development Tools](#7).

---

## Contributing Workflow Overview

The following diagram illustrates the complete contribution workflow from issue reporting through pull request submission, associating conceptual stages with code entities and scripts such as `tools/activate` and `rust_verify_test`.

**Contribution Workflow**

```mermaid
graph TB
    subgraph "Issue Management"
        Bug["Bug Report<br/>(GitHub Issue)"]
        Feature["Feature Request<br/>(GitHub Discussion)"]
        Zulip["Zulip Chat<br/>verus-lang.zulipchat.com"]
    end
    
    subgraph "Bug Reporting"
        Record["--record flag<br/>Creates .zip archive"]
        Minimize["source/tools/minimizers/<br/>Optional reduction"]
    end
    
    subgraph "Development Setup"
        Clone["Clone repository"]
        Activate["tools/activate"]
        VargoBuild["vargo build --release"]
    end
    
    subgraph "Development"
        EditCode["Edit source code"]
        RunTests["vargo test -p rust_verify_test"]
        Format["vargo fmt"]
        BuildVstd["cargo build (vstd)"]
    end
    
    subgraph "Documentation"
        RustDoc["RUSTC_BOOTSTRAP=1<br/>cargo doc"]
        VerusDoc["tools/docs.sh"]
        MdBook["mdbook serve<br/>(source/docs/guide)"]
    end
    
    subgraph "Submission"
        CheckFormat["vargo fmt --check"]
        CI["GitHub Actions CI<br/>(.github/workflows/ci.yml)"]
        PR["Pull Request"]
    end
    
    Bug --> Record
    Record --> Minimize
    Feature --> Zulip
    Bug --> Zulip
    
    Zulip --> Clone
    Clone --> Activate
    Activate --> VargoBuild
    
    VargoBuild --> EditCode
    EditCode --> Format
    Format --> RunTests
    RunTests --> BuildVstd
    
    EditCode --> RustDoc
    EditCode --> VerusDoc
    EditCode --> MdBook
    
    BuildVstd --> CheckFormat
    CheckFormat --> PR
    PR --> CI
```

Sources: [CONTRIBUTING.md:1-248](), [README.md:55-66](), [.github/workflows/ci.yml:1-53]()

---

## Reporting Issues

### Bug Reports with Execution Recording

When reporting bugs, Verus provides a `--record` flag that captures execution runs along with all necessary source files. This creates a `.zip` archive that can be attached to GitHub issues.

**Bug Report Pipeline**

```mermaid
graph LR
    subgraph "Triggering Bug"
        Code["Verus code<br/>triggering issue"]
        Command["verus --record<br/>your_file.rs"]
    end
    
    subgraph "Recording"
        Zip[".zip archive<br/>(timestamped)"]
        Contents["Source code<br/>+ execution trace<br/>+ environment"]
    end
    
    subgraph "Optional Minimization"
        Minimizer["source/tools/minimizers/<br/>README.md"]
        Reduced["Smaller reproducer"]
    end
    
    subgraph "Issue Tracking"
        GitHubIssue["GitHub Issue<br/>(bugs)"]
        GitHubDiscussion["GitHub Discussion<br/>(features)"]
    end
    
    Code --> Command
    Command --> Zip
    Zip --> Contents
    Contents --> Minimizer
    Minimizer --> Reduced
    
    Reduced --> GitHubIssue
    Contents --> GitHubIssue
    GitHubIssue -.feature requests.-> GitHubDiscussion
```

Sources: [CONTRIBUTING.md:11-18](), [README.md:55-62]()

**Command example:**
```bash
verus --record path/to/failing_code.rs
```

This produces a timestamped `.zip` file containing the complete execution context.

### Issue vs Discussion Guidelines

| Type | Use When | Platform |
|------|----------|----------|
| **Bug Report** | Actionable issue with existing features | GitHub Issues |
| **Feature Request** | Open-ended conversation about new features | GitHub Discussions |
| **Help/Questions** | Real-time assistance needed | Zulip Chat |

Sources: [CONTRIBUTING.md:6-10](), [README.md:59-62]()

---

## Development Setup

### Environment Activation

Before building Verus, activate the development environment to set up `vargo` (the cargo wrapper):

**Activation Scripts by Shell**

| Shell | Command | Script Path |
|-------|---------|-------------|
| Bash/Zsh | `source ../tools/activate` | [tools/activate:1-25]() |
| Fish | `source ../tools/activate.fish` | [tools/activate.fish:1-19]() |
| Windows CMD | `..\tools\activate.bat` | N/A |
| PowerShell | `..\tools\activate.ps1` | N/A |

The activation script:
1. Builds `vargo` from source at [tools/vargo/]()
2. Adds `vargo` to `PATH`
3. Overrides `cargo` command to prevent direct cargo usage

Sources: [CONTRIBUTING.md:41-44](), [BUILD.md:45-53]()

### Building Verus

After activation, build Verus from the `source` directory:

```bash
vargo build --release
```

This builds:
- `rust_verify` binary (main verifier)
- `builtin`, `builtin_macros`, `state_machines_macros` libraries
- `vstd` standard library (verified during build)

Sources: [BUILD.md:66-78]()

---

## Code Formatting Requirements

All code must pass formatting checks before submission. Verus uses both `rustfmt` (for Rust code) and `verusfmt` (for code inside `verus! {}` blocks).

**Formatting Workflow**

```mermaid
graph TB
    subgraph "Source Code"
        VendorCode["Verus core<br/>+ vendored deps"]
        VstdCode["vstd library<br/>(source/vstd)"]
    end
    
    subgraph "Formatting Tools"
        RustFmt["rustfmt<br/>(standard Rust)"]
        VerusFmt["verusfmt<br/>(verus! blocks)"]
        Config["source/rustfmt.toml"]
    end
    
    subgraph "Commands"
        Check["vargo fmt -- --check<br/>(validate only)"]
        Apply["vargo fmt<br/>(auto-apply)"]
    end
    
    subgraph "Output"
        Pass["Exit code 0<br/>+ info messages"]
        Fail["Exit code non-zero<br/>+ suggestions"]
    end
    
    VendorCode --> RustFmt
    VstdCode --> VerusFmt
    Config --> RustFmt
    Config --> VerusFmt
    
    RustFmt --> Check
    VerusFmt --> Check
    RustFmt --> Apply
    VerusFmt --> Apply
    
    Check --> Pass
    Check --> Fail
    Apply --> Pass
```

Sources: [CONTRIBUTING.md:45-73](), [.github/workflows/ci.yml:27-52]()

### Checking Formatting

From the `source` directory:

```bash
vargo fmt -- --check
```

**Expected output when formatted correctly:**
- Lines like `vargo info [0]: formatting <item>`
- Exit code 0

**Output when formatting needed:**
- Formatting suggestions
- Non-zero exit code

Sources: [CONTRIBUTING.md:60-67]()

### Auto-Formatting Code

To automatically apply formatting changes:

```bash
vargo fmt
```

Sources: [CONTRIBUTING.md:68-72]()

### verusfmt for vstd

When contributing to `vstd`, ensure `verusfmt` is installed. The configuration is read from `source/rustfmt.toml`.

**Manual verusfmt usage:**

```sh
# To format a specific file
verusfmt <file>.rs

# To format all of vstd at once (on *nix)
find vstd -name \*.rs -print0 | xargs -0 -n1 verusfmt

# To format all of vstd at once (on Windows PowerShell)
Get-ChildItem -Path .\vstd -Filter *.rs -Recurse | ForEach-Object { verusfmt $_.FullName }
```

Sources: [CONTRIBUTING.md:81-96]()

### vstd-Specific Import Requirements

When building `vstd` as a standalone crate, specific imports must be marked with `#[cfg(verus_keep_ghost)]`:

```rust
#[cfg(verus_keep_ghost)]
use crate::arithmetic::internals::general_internals::is_le;
```

This prevents build errors when ghost code is erased.

Sources: [CONTRIBUTING.md:169-178]()

---

## Testing Infrastructure

**Testing Command Structure**

```mermaid
graph TB
    subgraph "Test Execution"
        VargoTest["vargo test<br/>-p rust_verify_test"]
        SingleFile["--test <test_file>"]
        SingleTest["<test_name>"]
        Nextest["vargo nextest run"]
    end
    
    subgraph "Environment Variables"
        ExtraArgs["VERUS_EXTRA_ARGS"]
        PrintErased["--print-erased-spec"]
        LogAll["--log-all"]
        VstdNoVerify["--vstd-no-verify"]
    end
    
    subgraph "Output Locations"
        LogDir["rust_verify_test/.verus-log/<br/>VIR/AIR/SMTLIB"]
        TestResults["Test pass/fail"]
    end
    
    subgraph "Additional Options"
        Nocapture["-- --nocapture"]
        Exact["-- --exact"]
    end
    
    VargoTest --> SingleFile
    SingleFile --> SingleTest
    VargoTest --> Nextest
    
    ExtraArgs --> PrintErased
    ExtraArgs --> LogAll
    VstdNoVerify --> VargoTest
    
    LogAll --> LogDir
    VargoTest --> TestResults
    
    SingleTest --> Nocapture
    SingleTest --> Exact
```

Sources: [CONTRIBUTING.md:124-141]()

### Running Tests

**Basic test execution:**

```bash
vargo test -p rust_verify_test
```

**Run specific test file and test:**

```bash
vargo test -p rust_verify_test --test <test_file> <test_name>
```

**Using nextest:**

```bash
vargo nextest run
```

Sources: [CONTRIBUTING.md:126-139]()

### Passing Extra Arguments to Verifier

Use the `VERUS_EXTRA_ARGS` environment variable to pass flags to the verifier during tests:

```bash
VERUS_EXTRA_ARGS="--print-erased-spec" vargo test -p rust_verify_test --test refs -- --nocapture test_ref_0
```

Sources: [CONTRIBUTING.md:120-125]()

### Inspecting Intermediate Representations

To log VIR, AIR, and SMTLIB output:

```bash
VERUS_EXTRA_ARGS="--log-all" vargo test -p rust_verify_test --test refs -- --nocapture --exact test_ref_0
```

**Output location:** `rust_verify_test/.verus-log/`

**Important:** Only run one test at a time with `--log-all` to prevent log file overwrites.

Sources: [CONTRIBUTING.md:127-135]()

### Skipping vstd Verification

During iterative development, skip `vstd` verification to speed up builds:

```bash
# Building
vargo build --vstd-no-verify

# Testing
vargo test --vstd-no-verify -p rust_verify_test --test <test_file> <test_name>
```

This skips the SMT verification step but still builds `vstd`.

Sources: [CONTRIBUTING.md:240-247]()

---

## Contributing to vstd

**vstd Contribution Decision Tree**

```mermaid
graph TB
    Contribution["New vstd<br/>contribution"]
    
    Question1{"Is it a minimal<br/>shared abstraction?"}
    Question2{"Needed for std specs?"}
    Question3{"Enables community<br/>proof techniques?"}
    
    VstdPR["Submit to vstd<br/>(this repo)"]
    CratesIO["Publish to<br/>crates.io"]
    
    Contribution --> Question1
    Question1 -->|Yes| VstdPR
    Question1 -->|No| Question2
    Question2 -->|Yes| VstdPR
    Question2 -->|No| Question3
    Question3 -->|Yes| VstdPR
    Question3 -->|No| CratesIO
```

Sources: [CONTRIBUTING.md:144-159]()

### What Belongs in vstd

Verus curates `vstd` similarly to how Rust curates `std`. Include in `vstd`:

- **Minimal shared abstractions** needed by the community
- **Specifications for Rust's std** to enable use of standard constructs
- **Foundational proof techniques** for the ecosystem

For specialized abstractions, consider publishing an independent package to [crates.io](https://crates.io).

Sources: [CONTRIBUTING.md:148-159]()

### Testing vstd

**Standalone vstd build:**

```bash
cd source/vstd
cargo build
```

This tests the executable-only (ghost code erased) version.

Sources: [CONTRIBUTING.md:163-168]()

**Manual verification outside vargo:**

```bash
cd source/vstd
../target-verus/release/verus --crate-type=lib --is-vstd vstd.rs --cfg 'feature="std"' --cfg 'feature="alloc"'
```

Sources: [CONTRIBUTING.md:180-187]()

### vstd Naming Conventions

| Convention | Usage | Example |
|------------|-------|---------|
| `lemma_` prefix | Proof functions | `lemma_remove_keys_len()` |
| Associated functions | When possible | `my_map.lemma_remove_keys_len(keys)` (preferred over `lemma_remove_keys_len(my_map, keys)`) |

Sources: [CONTRIBUTING.md:189-192]()

---

## Documentation

**Documentation Build Pipeline**

```mermaid
graph TB
    subgraph "Documentation Types"
        VstdDoc["vstd API docs<br/>(verusdoc)"]
        Guide["Tutorial guide<br/>(mdbook)"]
        InternalDoc["Internal code docs<br/>(rustdoc)"]
    end
    
    subgraph "Build Commands"
        DocsScript["./tools/docs.sh"]
        MdBookServe["mdbook serve"]
        CargoDoc["RUSTC_BOOTSTRAP=1<br/>cargo doc"]
    end
    
    subgraph "Output Locations"
        VstdHTML["HTML output<br/>(tools/docs.sh prints path)"]
        GuideHTML["source/docs/guide/<br/>local server"]
        InternalHTML["target/doc/<br/>rust_verify/index.html"]
    end
    
    subgraph "CI Publishing"
        CI["GitHub Actions (.github/workflows/pages.yml)"]
        Pages["GitHub Pages<br/>verus-lang.github.io"]
    end
    
    VstdDoc --> DocsScript
    Guide --> MdBookServe
    InternalDoc --> CargoDoc
    
    DocsScript --> VstdHTML
    MdBookServe --> GuideHTML
    CargoDoc --> InternalHTML
    
    VstdHTML --> CI
    GuideHTML --> CI
    CI --> Pages
```

Sources: [CONTRIBUTING.md:75-100](), [.github/workflows/pages.yml:1-97]()

### Building vstd Documentation

From the `source` directory:

```bash
./tools/docs.sh
```

The output indicates the HTML location.

Sources: [CONTRIBUTING.md:79-86]()

### Building Tutorial Guide

From `source/docs/guide/`:

```bash
mdbook serve
```

This starts a local web server rendering the guide.

Sources: [CONTRIBUTING.md:88]()

### Building Internal Documentation

From the `source` directory:

```bash
RUSTC_BOOTSTRAP=1 cargo doc
```

**Output:** `./target/doc/rust_verify/index.html`

Sources: [CONTRIBUTING.md:90-100]()

### Documenting Code

Use `///` comments for `rustdoc` extraction:

```rust
/// Computes the sum of two integers
/// 
/// # Arguments
/// * `a` - First integer
/// * `b` - Second integer
pub fn add(a: int, b: int) -> int {
    a + b
}
```

Sources: [CONTRIBUTING.md:92-94]()

---

## Pull Request Checklist

Before submitting a pull request, ensure:

| Requirement | Command | Expected Result |
|-------------|---------|-----------------|
| **Formatting** | `vargo fmt -- --check` | Exit code 0, only info messages |
| **Tests pass** | `vargo test -p rust_verify_test` | All tests pass |
| **vstd builds** | `cd source/vstd && cargo build` | Successful build (if modified) |
| **Documentation** | `RUSTC_BOOTSTRAP=1 cargo doc` | No warnings |

Sources: [CONTRIBUTING.md:23-50]()

### IDE Configuration for Development

To prevent build cache invalidation by IDEs, configure your editor properly. For VS Code:

1. Copy `.vscode/settings.json.template` to `.vscode/settings.json`
2. Customize paths (remove `[.exe]` on Unix, change to `.exe` on Windows)
3. Open VS Code at the repository root, not the `source` directory

Sources: [CONTRIBUTING.md:51-57](), [CONTRIBUTING.md:137-142]()

---

## Publishing to crates.io

For contributions that don't fit in `vstd`, publish independently to [crates.io](https://crates.io) following these best practices:

**Publishing Decision Matrix**

```mermaid
graph TB
    Crate["Your Verus crate"]
    
    Type1["Spec/proof only?"]
    Type2["Verified executable?"]
    Type3["Uses unsafe?"]
    
    Preamble1["Preamble: Formal specs<br/>for use with Verus"]
    Preamble2["Preamble: Verified features<br/>+ proven properties<br/>+ limitations"]
    SafeAPI["Run safe API checker"]
    
    Verusdoc["Apply verusdoc<br/>Host online"]
    CI["Add CI job<br/>Auto-update docs"]
    
    Publish["Publish to crates.io"]
    
    Crate --> Type1
    Crate --> Type2
    Crate --> Type3
    
    Type1 -->|Yes| Preamble1
    Type2 -->|Yes| Preamble2
    Type3 -->|Yes| SafeAPI
    
    Preamble1 --> Verusdoc
    Preamble2 --> Verusdoc
    SafeAPI --> Verusdoc
    
    Verusdoc --> CI
    CI --> Publish
```

Sources: [CONTRIBUTING.md:194-236]()

### Preamble Requirements

**For spec/proof-only crates:**

> "This crate contains formal specifications and proofs about Widgets, primarily for use with [Verus](https://github.com/verus-lang/verus), a tool for verifying the correctness of Rust code."

**For verified executable crates:**

> "This crate implements Widgets with the following features: [...]. The code has been formally verified using [Verus](https://github.com/verus-lang/verus), which means [proven properties]. Note: [limitations and assumptions]."

Sources: [CONTRIBUTING.md:200-214]()

### Safety Considerations

If your crate uses:
- Raw pointers
- PPtr (`vstd::simple_pptr::PPtr`)
- PCell (`vstd::cell::pcell::PCell`)
- Explicit `unsafe` blocks

**Run the safe API checker** to detect interfaces relying on Verus-checked preconditions. Unverified consumers are not subject to these checks, potentially causing undefined behavior.

Sources: [CONTRIBUTING.md:215-228]()

### verusdoc Publication

Apply `verusdoc` to generate HTML documentation including Verus specifications:

1. Generate documentation with `verusdoc`
2. Host online (e.g., GitHub Pages)
3. Link from crates.io preamble
4. Add CI job to auto-update on changes

Sources: [CONTRIBUTING.md:229-235]()

---

## Git Blame Configuration

The repository maintains a `.git-blame-ignore-revs` file listing commits to ignore in `git blame` (primarily mass formatting commits). Configure git to use it:

```bash
git config blame.ignoreRevsFile .git-blame-ignore-revs
```

Sources: [.git-blame-ignore-revs:1-11]()

---

# Page: Tutorial Examples

# Tutorial Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/assert_by_compute.rs](examples/assert_by_compute.rs)
- [examples/basic_lock1.rs](examples/basic_lock1.rs)
- [examples/basic_lock2.rs](examples/basic_lock2.rs)
- [examples/cells.rs](examples/cells.rs)
- [examples/even_cell.rs](examples/even_cell.rs)
- [examples/guide/bst_map.rs](examples/guide/bst_map.rs)
- [examples/guide/bst_map_generic.rs](examples/guide/bst_map_generic.rs)
- [examples/guide/bst_map_type_invariant.rs](examples/guide/bst_map_type_invariant.rs)
- [examples/guide/ext_equal.rs](examples/guide/ext_equal.rs)
- [examples/guide/interior_mutability.rs](examples/guide/interior_mutability.rs)
- [examples/guide/invariants.rs](examples/guide/invariants.rs)
- [examples/iterators/map_and_filter.rs](examples/iterators/map_and_filter.rs)
- [examples/iterators/skip.rs](examples/iterators/skip.rs)
- [examples/mergesort.rs](examples/mergesort.rs)
- [examples/nevd_script.rs](examples/nevd_script.rs)
- [examples/rw2022_script.rs](examples/rw2022_script.rs)
- [examples/set_from_vec.rs](examples/set_from_vec.rs)
- [examples/state_machines/tutorial/pcell_example.rs](examples/state_machines/tutorial/pcell_example.rs)
- [examples/state_machines/tutorial/rc.rs](examples/state_machines/tutorial/rc.rs)
- [examples/state_machines/tutorial/ref_cell.rs](examples/state_machines/tutorial/ref_cell.rs)
- [examples/statics.rs](examples/statics.rs)
- [source/docs/guide/src/assert_assume.md](source/docs/guide/src/assert_assume.md)
- [source/docs/guide/src/container_bst.md](source/docs/guide/src/container_bst.md)
- [source/docs/guide/src/container_bst_all_source.md](source/docs/guide/src/container_bst_all_source.md)
- [source/docs/guide/src/container_bst_first_draft.md](source/docs/guide/src/container_bst_first_draft.md)
- [source/docs/guide/src/container_bst_generic.md](source/docs/guide/src/container_bst_generic.md)
- [source/docs/guide/src/container_bst_mut_refs.md](source/docs/guide/src/container_bst_mut_refs.md)
- [source/docs/guide/src/container_bst_type_invariant.md](source/docs/guide/src/container_bst_type_invariant.md)
- [source/docs/guide/src/develop_proofs.md](source/docs/guide/src/develop_proofs.md)
- [source/docs/guide/src/equality.md](source/docs/guide/src/equality.md)
- [source/docs/guide/src/exec_lib.md](source/docs/guide/src/exec_lib.md)
- [source/docs/guide/src/extensional_equality.md](source/docs/guide/src/extensional_equality.md)
- [source/docs/guide/src/invariants.md](source/docs/guide/src/invariants.md)
- [source/docs/guide/src/mutable-references.md](source/docs/guide/src/mutable-references.md)
- [source/rust_verify_test/tests/marker_traits.rs](source/rust_verify_test/tests/marker_traits.rs)

</details>



## Purpose and Scope

This page provides a technical tour of the `examples/` directory in the Verus codebase. It explores how formal verification principles are applied across diverse domains, including inductive data structures, state machine protocols, prophetic iterators, and computational proofs. Each subsection examines representative example files, detailing their structural design, specifications, and verification mechanisms.

---

## 1. Guide Examples and Core Data Structures

The `examples/guide/` directory contains companion code for the Verus official user guide, demonstrating foundational data structures and proof techniques. A central example is the binary search tree map (`bst_map.rs`), which implements an unbalanced BST mapping `u64` keys to generic values `V` [examples/guide/bst_map.rs:7-16]().

### Binary Search Tree (`bst_map.rs`)

The data structure consists of a root container `TreeMap<V>` holding an optional boxed `Node<V>` [examples/guide/bst_map.rs:7-16](). Each node contains a `key`, `value`, and optional left and right child nodes [examples/guide/bst_map.rs:7-16](). 

Verification requires defining an abstract mathematical view via the `View` trait [examples/guide/bst_map.rs:47-53]() mapping the tree to a `Map<u64, V>` [examples/guide/bst_map.rs:20-37](), alongside a well-formedness predicate `well_formed` enforcing the BST ordering invariant [examples/guide/bst_map.rs:57-71]().

```mermaid
graph TD
    A["TreeMap"] -->|root| B["Option<Box<Node>>"]
    B -->|Some| C["Node"]
    C -->|left| D["Option<Box<Node>>"]
    C -->|right| E["Option<Box<Node>>"]
    C -->|as_map| F["Map<u64, V>"]
    C -->|well_formed| G["BST Order Predicate"]

    subsch "Code Entities"
        A
        C
        F
    end
```
*Sources: [examples/guide/bst_map.rs:7-80]()*

Key mutation functions such as `insert` [examples/guide/bst_map.rs:124-146]() and `delete_from_optional` [examples/guide/bst_map.rs:166-202]() utilize Rust's `Option::take()` pattern to temporarily gain ownership of node contents during recursive traversal.

### Inductive Invariants and Arithmetic (`invariants.rs`)

The `invariants.rs` file demonstrates numerical proofs and loop invariant design, such as verifying a recursive Fibonacci specification [examples/guide/invariants.rs:11-21]() and its iterative execution equivalent `fib_impl` [examples/guide/invariants.rs:100-130](). Termination is proven using `decreases` clauses [examples/guide/invariants.rs:12,118](), while safety against arithmetic overflow is established using `CheckedU64` wrappers [examples/guide/invariants.rs:133-160]().

```mermaid
graph TD
    NlsFib["Fibonacci Spec & Proof"] --> CodeFib["in_spec: fib() & proof: lemma_fib_is_monotonic()"]
    NlsLoop["Iterative Fib Loop"] --> CodeLoop["exec: fib_impl() with loop invariants"]
    NlsBank["Bank Sum Invariant"] --> CodeBankK["exec: non_negative() with operations@[..i]"]

    subCode "Code Entities"
        CodeFib
        CodeLoop
        CodeBankK
    end
```
*Sources: [examples/guide/invariants.rs:11-250]()*

---

## 2. State Machine Tutorials and Concurrency

The `examples/state_machines/tutorial/` directory houses case studies for tokenized state machines, low-level pointers, and interior mutability.

### Parallel Cells (`pcell_example.rs`)

The `pcell_example.rs` module demonstrates Verus's support for concurrent memory cells (`PCell`) and linear resource management via `Tracked` permissions [examples/state_machines/tutorial/pcell_example.rs:8-17]().

```mermaid
graph TD
    A["PCell::empty()"] -->|Returns| B["PCell<T> & Tracked Perm"]
    B -->|MemContents::Uninit| C["pcell.put()"]
    C -->|Updates Token| D["MemContents::Init(5)"]
    D -->|pcell.take()| E["Extract Value & Reset Uninit"]

    subEntities "Code Entities"
        A
        C
        D
        E
    end
```
*Sources: [examples/state_machines/tutorial/pcell_example.rs:15-40]()*

The example proves that writing to or taking from a `PCell` preserves memory safety without runtime locks by threading tracked permission tokens (`MemContents`) through ghost state transitions [examples/state_machines/tutorial/pcell_example.rs:15-40]().

---

## 3. Advanced Iterators and Prophetic Reasoning

The `examples/iterators/` directory contains sophisticated treatments of Rust iterators, including higher-order transformations (`map_and_filter.rs`) and skipping iterators (`skip.rs`).

### Prophetic Sequences in Iterators (`map_and_filter.rs`)

`map_and_filter.rs` implements `Iterator::map` using prophetic reasoning attributes (`#[verifier::prophetic]`) [examples/iterators/map_and_filter.rs:13-15](). It defines a prophetic sequence type `ProphSeq` [examples/iterators/map_and_filter.rs:17-25]() that tracks future values and resolution states across iterator advancements [examples/iterators/map_and_filter.rs:34-97]().

```mermaid
graph TD
    A["ProphSeq<T, Pred>"] -->|var| B["ProphecyGhost<spec_fn(int) -> T>"]
    A -->|resolved| C["Map<int, T>"]
    D["MapIterator<Item, Iter, F>"] -->|prophs| A
    D -->|iter| E["Iter"]
    D -->|f| F["FnMut Closure"]

    subStructs "Code Entities"
        A
        D
    end
```
*Sources: [examples/iterators/map_and_filter.rs:17-168]()*

### Skipping Iterators (`skip.rs`)

The `skip.rs` example implements `MySkip<I>`, an iterator wrapper that skips the first `n` elements of an underlying iterator `I` [examples/iterators/skip.rs:6-10](). It satisfies the `IteratorSpec` trait [examples/iterators/skip.rs:82-104]() and verifies next-element extraction via complex loop invariants over remaining sequence slices [examples/iterators/skip.rs:46-80]().

---

## 4. Computational Proofs and Miscellaneous Utilities

Additional files in the root `examples/` directory provide specialized verification patterns:
- **`mergesort.rs`**: Implements and formally verifies a merge sort algorithm over sequences, proving functional correctness and termination.
- **`assert_by_compute.rs`**: Demonstrates the use of `assert_by_compute` to execute symbolic evaluation within the verifier for decidable fragments.
- **`cells.rs`**: Explores single-threaded interior mutability and borrowing patterns with Verus tokens.

---

## Summary of Example Categories

| Directory / File Path | Core Domain | Key Verification Mechanisms |
|-----------------------|-------------|----------------------------|
| `examples/guide/bst_map.rs` | Inductive Data Structures | `View` trait, `well_formed` recursive predicates, `Option::take()` |
| `examples/guide/invariants.rs` | Numerical Algorithms | `decreases` clauses, loop invariants, `CheckedU64` arithmetic |
| `examples/state_machines/tutorial/pcell_example.rs` | Memory Cells & Resources | `PCell`, `Tracked` state tokens, `MemContents` transitions |
| `examples/iterators/map_and_filter.rs` | Higher-Order Iterators | `#[verifier::prophetic]`, `ProphSeq`, closure pre/postconditions |
| `examples/iterators/skip.rs` | Iterator Adaptors | `IteratorSpec`, sequence slicing invariants, termination proofs |

*Sources: [examples/guide/bst_map.rs:7-80](), [examples/guide/invariants.rs:11-130](), [examples/state_machines/tutorial/pcell_example.rs:15-40](), [examples/iterators/map_and_filter.rs:17-168](), [examples/iterators/skip.rs:6-104]*

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [source/air/src/ast.rs](source/air/src/ast.rs)
- [source/air/src/ast_util.rs](source/air/src/ast_util.rs)
- [source/air/src/block_to_assert.rs](source/air/src/block_to_assert.rs)
- [source/air/src/closure.rs](source/air/src/closure.rs)
- [source/air/src/context.rs](source/air/src/context.rs)
- [source/air/src/main.rs](source/air/src/main.rs)
- [source/air/src/model.rs](source/air/src/model.rs)
- [source/air/src/parser.rs](source/air/src/parser.rs)
- [source/air/src/printer.rs](source/air/src/printer.rs)
- [source/air/src/smt_verify.rs](source/air/src/smt_verify.rs)
- [source/air/src/tests.rs](source/air/src/tests.rs)
- [source/air/src/typecheck.rs](source/air/src/typecheck.rs)
- [source/air/src/var_to_const.rs](source/air/src/var_to_const.rs)
- [source/air/src/visitor.rs](source/air/src/visitor.rs)
- [source/rust_verify/src/rust_to_vir_expr.rs](source/rust_verify/src/rust_to_vir_expr.rs)
- [source/vir/src/ast.rs](source/vir/src/ast.rs)
- [source/vir/src/ast_simplify.rs](source/vir/src/ast_simplify.rs)
- [source/vir/src/ast_to_sst.rs](source/vir/src/ast_to_sst.rs)
- [source/vir/src/ast_util.rs](source/vir/src/ast_util.rs)
- [source/vir/src/ast_visitor.rs](source/vir/src/ast_visitor.rs)
- [source/vir/src/context.rs](source/vir/src/context.rs)
- [source/vir/src/datatype_to_air.rs](source/vir/src/datatype_to_air.rs)
- [source/vir/src/def.rs](source/vir/src/def.rs)
- [source/vir/src/lib.rs](source/vir/src/lib.rs)
- [source/vir/src/modes.rs](source/vir/src/modes.rs)
- [source/vir/src/poly.rs](source/vir/src/poly.rs)
- [source/vir/src/prelude.rs](source/vir/src/prelude.rs)
- [source/vir/src/recursion.rs](source/vir/src/recursion.rs)
- [source/vir/src/sst.rs](source/vir/src/sst.rs)
- [source/vir/src/sst_to_air.rs](source/vir/src/sst_to_air.rs)
- [source/vir/src/sst_vars.rs](source/vir/src/sst_vars.rs)
- [source/vir/src/sst_visitor.rs](source/vir/src/sst_visitor.rs)
- [source/vir/src/well_formed.rs](source/vir/src/well_formed.rs)

</details>



## Purpose and Scope

This wiki page defines codebase-specific terms, jargon, abbreviations, and domain concepts used throughout the Verus verification infrastructure. It serves as a technical reference linking high-level architectural concepts to their concrete implementations and data structures within the codebase (e.g., in `rust_verify`, `vir`, and `air`).

---

## 1. Architectural Representation Layers

Verus transforms Rust programs through several intermediate representations before querying an SMT solver (such as Z3 or CVC5). 

```mermaid
graph TD
    subclass["Code Entity Space"]
    RustSrc["source/rust_verify/src/rust_to_vir_expr.rs (HIR/THIR)"]
    VIR["source/vir/src/ast.rs (VIR-AST)"]
    SST["source/vir/src/ast_to_sst.rs (SST)"]
    AIR["source/air/src/sst_to_air.rs (AIR)"]
    
    RustSrc -->|rust_to_vir_expr| VIR
    VIR -->|ast_to_sst| SST
    SST -->|sst_to_air| AIR
```
*Title: Architectural Translation Pipeline*
*Sources: [source/rust_verify/src/rust_to_vir_expr.rs:1-54](), [source/vir/src/ast.rs:1-8](), [source/vir/src/ast_to_sst.rs:1-30](), [source/vir/src/sst_to_air.rs:1-45]()*

* **VIR (Verus Intermediate Representation):** An expression-oriented AST that abstracts over Rust's HIR and THIR while stripping away language complexities not needed for formal verification [source/vir/src/ast.rs:1-8](). Defined primarily in `vir::ast`.
* **SST (Statement Syntax Tree):** A statement-oriented intermediate representation resulting from lowering VIR [source/vir/src/ast_to_sst.rs:1-40](). SST introduces explicit control-flow sequencing, local variable declarations, and state updates, bridging functional expressions to imperative verification conditions.
* **AIR (Agnostic Intermediate Representation):** The lowest intermediate verification language managed by the `air` crate [source/vir/src/sst_to_air.rs:1-45](). AIR provides first-order logic constructs, basic blocks, variable bindings, triggers, and quantifiers, which are subsequently translated into SMT-LIB format.

---

## 2. Verification Engine Concepts and Jargon

Verus relies on several specialized rewriting passes, type system extensions, and SMT strategies to encode Rust semantics into first-order logic.

```mermaid
graph TD
    subclass["Code Entity Space"]
    Modes["source/vir/src/ast.rs (Mode: Spec/Proof/Exec)"]
    ModeCheck["source/vir/src/modes.rs (mode_le / mode_join)"]
    Poly["source/vir/src/poly.rs (MonoTyp / Box / Unbox)"]
    Fuel["source/vir/src/def.rs (Fuel / Succ / Zero)"]
    
    Modes --> ModeCheck
    Modes --> Poly
    Modes --> Fuel
```
*Title: Verification Control and Typing Mechanics*
*Sources: [source/vir/src/ast.rs:126-136](), [source/vir/src/modes.rs:21-40](), [source/vir/src/poly.rs:1-85](), [source/vir/src/def.rs:128-173]()*

* **Poly:** The universal SMT sort (`Poly`) used to encode polymorphism and generics [source/vir/src/poly.rs:1-15](). Because SMT solvers lack native polymorphism, Verus coerces expressions between native sorts (like `int`, `bool`) and `Poly` using explicit `Box` and `Unbox` operators [source/vir/src/poly.rs:55-80]().
* **Fuel:** An integer-based resource parameter used to control the unfolding depth of recursive functions and quantifier instantiations within the SMT solver [source/vir/src/sst_to_air.rs:13-21](). Fuel parameters [source/vir/src/def.rs:133]() and constructors (`zero` [source/vir/src/def.rs:131](), `succ` [source/vir/src/def.rs:132]()) are injected into function encodings to prevent non-terminating SMT matching loops.
* **Triggers:** Quantifier instantiation annotations (`#[trigger]`) that guide Z3 on when to instantiate quantified axioms [source/vir/src/poly.rs:71-85](). If terms matching a trigger appear in the SMT e-graph, the solver instantiates the corresponding quantified formula.
* **Modes (`Spec`, `Proof`, `Exec`):** Verus's three-mode system governing code execution and erasure [source/vir/src/ast.rs:126-136](). `Exec` code compiles to native Rust execution; `Proof` code contains ghost verification proofs that are erased at compile time; `Spec` code defines mathematical functions and specifications usable exclusively within assertions and specifications [source/vir/src/ast.rs:129-135](). Mode checking enforces that `Exec` code cannot depend on `Proof` or `Spec` state outside ghost blocks [source/vir/src/modes.rs:21-29]().
* **Ghost / Tracked:** Wrapper types distinguishing pure mathematical ghost data (`Ghost<T>`) from resource-carrying ghost data (`Tracked<T>`). `Tracked` values obey affine linear-type restrictions (must be used exactly once) to model concurrency tokens, permissions, and ownership.
* **Prophecy:** A mechanism enabling prophetic reasoning, where values or variables can depend on future states or unconstrained future resolutions [source/vir/src/modes.rs:53-85](). Prophetic values are heavily restricted by mode and usage checks (`Proph::check`) to prevent unsoundness in termination and execution logic [source/vir/src/modes.rs:141-185]().

---

## 3. Execution, Build Infrastructure, and Domain Terms

* **rlimit:** The resource limit (time/node limit) passed to the SMT solver (Z3/CVC5) to bound solver effort per verification query.
* **Bucket:** A logical unit of verification work used for parallel execution [source/rust_verify/]. Verus partitions verification tasks into buckets to enable concurrent processing across multiple CPU cores.
* **vstd:** The Verus Standard Library (`vstd`), containing verified collections (`Seq`, `Set`, `Map`), concurrency primitives (`PCell`, invariants), and mathematical theories.
* **vargo:** The custom build tool and cargo wrapper used in the Verus repository to manage toolchain dependencies, configure rustc forks, and build `vstd` [source/argo].
* **Decoration (`TypDecoration`):** Meta-information attached to types [source/vir/src/ast.rs:170-188]() (such as smart pointers, allocators, or boxes like `Box<T>`) that share the exact same underlying SMT sort as their base type but preserve structural distinctness for trait resolution [source/vir/src/ast.rs:175-188]().
* **ext_eq (Extensional Equality):** A trait and associated method in `vstd` providing extensional equality for maps, sets, sequences, and higher-order functions (stating that two functions or collections are equal if they yield identical outputs for all valid inputs).