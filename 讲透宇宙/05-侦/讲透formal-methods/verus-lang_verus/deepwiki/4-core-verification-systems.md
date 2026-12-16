<!-- source: DeepWiki mcp.deepwiki.com · repo verus-lang/verus · page 4 Core Verification Systems · fetched 2026-11-19 -->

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

