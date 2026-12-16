<!-- source: DeepWiki mcp.deepwiki.com · repo verus-lang/verus · page 2 Verification Pipeline · fetched 2026-11-19 -->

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

