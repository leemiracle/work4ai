<!-- source: DeepWiki mcp.deepwiki.com · repo pola-rs/polars · page 1 Overview · fetched 2026-11-19 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Cargo.lock](Cargo.lock)
- [Cargo.toml](Cargo.toml)
- [crates/polars-arrow/Cargo.toml](crates/polars-arrow/Cargo.toml)
- [crates/polars-core/Cargo.toml](crates/polars-core/Cargo.toml)
- [crates/polars-core/src/series/ops/mod.rs](crates/polars-core/src/series/ops/mod.rs)
- [crates/polars-io/Cargo.toml](crates/polars-io/Cargo.toml)
- [crates/polars-io/src/cloud/dns.rs](crates/polars-io/src/cloud/dns.rs)
- [crates/polars-lazy/Cargo.toml](crates/polars-lazy/Cargo.toml)
- [crates/polars-ops/Cargo.toml](crates/polars-ops/Cargo.toml)
- [crates/polars-ops/src/series/ops/mod.rs](crates/polars-ops/src/series/ops/mod.rs)
- [crates/polars-plan/Cargo.toml](crates/polars-plan/Cargo.toml)
- [crates/polars-python/Cargo.toml](crates/polars-python/Cargo.toml)
- [crates/polars-python/src/c_api/mod.rs](crates/polars-python/src/c_api/mod.rs)
- [crates/polars-python/src/lib.rs](crates/polars-python/src/lib.rs)
- [crates/polars-sql/tests/ops_distinct_on.rs](crates/polars-sql/tests/ops_distinct_on.rs)
- [crates/polars-time/Cargo.toml](crates/polars-time/Cargo.toml)
- [crates/polars/Cargo.toml](crates/polars/Cargo.toml)
- [crates/polars/src/docs/eager.rs](crates/polars/src/docs/eager.rs)
- [crates/polars/src/docs/lazy.rs](crates/polars/src/docs/lazy.rs)
- [crates/polars/src/lib.rs](crates/polars/src/lib.rs)
- [deny.toml](deny.toml)
- [py-polars/pyproject.toml](py-polars/pyproject.toml)
- [py-polars/requirements-dev.txt](py-polars/requirements-dev.txt)
- [py-polars/runtime/polars-runtime-32/Cargo.toml](py-polars/runtime/polars-runtime-32/Cargo.toml)
- [py-polars/runtime/polars-runtime-64/Cargo.toml](py-polars/runtime/polars-runtime-64/Cargo.toml)
- [py-polars/runtime/polars-runtime-compat/Cargo.toml](py-polars/runtime/polars-runtime-compat/Cargo.toml)
- [py-polars/runtime/template/Cargo.template.toml](py-polars/runtime/template/Cargo.template.toml)
- [py-polars/src/polars/_plr.py](py-polars/src/polars/_plr.py)

</details>



Polars is a high-performance analytical query engine and DataFrame library implemented primarily in Rust with a Python API layer [Cargo.toml:1-14](), [crates/polars/Cargo.toml:1-12](). Designed for speed, memory efficiency, and scalability, Polars provides both eager (immediate execution) and lazy (deferred execution with query optimization) evaluation modes [crates/polars-lazy/Cargo.toml:1-10](). It is built on top of the Apache Arrow columnar memory standard [crates/polars-arrow/Cargo.toml:1-14]().

As a parent page, this document introduces Polars at a high level. For detailed technical information, refer to the child pages:
- For the layered architecture and data flow, see [Architecture](#1.1)
- For Rust crate organization and dependency structures, see [Crate Organization](#1.2)
- For the Python package structure, runtime variant selection, and compilation options, see [Installation and Runtime Selection](#1.3)

Sources: [Cargo.toml:1-14](), [crates/polars/Cargo.toml:1-12](), [crates/polars-lazy/Cargo.toml:1-10](), [crates/polars-arrow/Cargo.toml:1-14]()

---

## Multi-Language Architecture

Polars follows a layered architecture where user-facing Python APIs delegate heavy computational workloads to a high-performance Rust core via the PyO3 Foreign Function Interface (FFI) integration layer [crates/polars-python/src/c_api/mod.rs:109-125]().

### System Architecture Overview
The following diagram maps high-level system components to their respective code entities across the Python and Rust boundaries.

```mermaid
graph TB
    subgraph "User Interface Layer (Python)"
        DataFrame["pl.DataFrame<br/>(Eager)"]
        Series["pl.Series<br/>(1D Column)"]
        LazyFrame["pl.LazyFrame<br/>(Deferred)"]
        Expr["pl.Expr<br/>(DSL)"]
    end
    
    subgraph "FFI Bridge (PyO3)"
        PyRuntime["_polars_runtime<br/>[crates/polars-python/src/c_api/mod.rs:109]"]
        PyDF["PyDataFrame<br/>[crates/polars-python/src/c_api/mod.rs:112]"]
        PySeries["PySeries<br/>[crates/polars-python/src/c_api/mod.rs:111]"]
    end
    
    subgraph "Rust Core Crates"
        PC["polars-core<br/>[crates/polars-core/Cargo.toml:2]"]
        PL["polars-lazy<br/>[crates/polars-lazy/Cargo.toml:2]"]
        PP["polars-plan<br/>[crates/polars-plan/Cargo.toml:2]"]
        PIO["polars-io<br/>[crates/polars-io/Cargo.toml:2]"]
    end
    
    subgraph "Foundation"
        PA["polars-arrow<br/>[crates/polars-arrow/Cargo.toml:2]"]
    end
    
    DataFrame --> PyDF
    Series --> PySeries
    LazyFrame --> PyRuntime
    
    PyDF --> PC
    LazyFrame --> PL
    PL --> PP
    PP --> PC
    PC --> PA
```

For a detailed breakdown of the execution flow and component layers, see [Architecture](#1.1).

Sources: [crates/polars-python/src/c_api/mod.rs:109-125](), [crates/polars-core/Cargo.toml:2-9](), [crates/polars-lazy/Cargo.toml:2-9](), [crates/polars-plan/Cargo.toml:2-9](), [crates/polars-io/Cargo.toml:2-9](), [crates/polars-arrow/Cargo.toml:2-13]()

---

## Crate Organization

The Rust core is partitioned into a modular workspace containing specialized crates with clear separation of concerns [Cargo.toml:1-15](). 

| Crate | Purpose | Key Responsibilities |
|-------|---------|---------------------|
| `polars-core` | Core data structures | Defines `DataFrame`, `Series`, and `ChunkedArray` [crates/polars-core/Cargo.toml:2-9]() |
| `polars-lazy` | Lazy evaluation | Entry point for `LazyFrame` and high-level lazy API [crates/polars-lazy/Cargo.toml:2-9]() |
| `polars-plan` | Query planning | Logical plan (IR) and optimization passes [crates/polars-plan/Cargo.toml:2-9]() |
| `polars-io` | Input/Output | Readers and writers for CSV, Parquet, JSON, and cloud storage [crates/polars-io/Cargo.toml:2-9]() |
| `polars-ops` | Extended Operations | Complex Series operations like rolling windows and joins [crates/polars-ops/Cargo.toml:2-9]() |
| `polars-stream` | Streaming Engine | Morsel-based streaming execution engine [Cargo.toml:145]() |
| `polars-arrow` | Arrow Implementation | Fork of arrow2 providing columnar memory layout [crates/polars-arrow/Cargo.toml:2-13]() |
| `polars-utils` | Utilities | Memory mapping, synchronization, and helper utilities [Cargo.toml:148]() |

For a complete map of crate dependencies and feature flags, see [Crate Organization](#1.2).

Sources: [Cargo.toml:1-148](), [crates/polars-core/Cargo.toml:2-9](), [crates/polars-lazy/Cargo.toml:2-9](), [crates/polars-plan/Cargo.toml:2-9](), [crates/polars-io/Cargo.toml:2-9](), [crates/polars-ops/Cargo.toml:2-9](), [crates/polars-arrow/Cargo.toml:2-13]()

---

## Expression System and Execution Modes

Polars uses a Domain-Specific Language (DSL) for expressing transformations symbolically. Expressions are parsed into an Intermediate Representation (IR), optimized, and lowered into physical execution graphs.

### Expression Lifecycle
This diagram maps abstract query expressions to their concrete Rust code entity representations.

```mermaid
graph LR
    subgraph "DSL Frontend"
        Expr["polars_plan::dsl::Expr<br/>(User DSL)"]
    end
    
    subgraph "Intermediate Representation"
        AExpr["polars_plan::plans::AExpr<br/>(Arena Expression)"]
    end
    
    subgraph "Physical Execution"
        PhysExpr["polars_expr::expressions::PhysicalExpr<br/>(Executable Operator)"]
    end
    
    subgraph "Data Layer"
        Series["polars_core::series::Series<br/>(Column Container)"]
    end
    
    Expr -- "to_aexpr()" --> AExpr
    AExpr -- "create_physical_expr()" --> PhysExpr
    PhysExpr -- "evaluate()" --> Series
```

Polars supports two execution modes:
1. **Eager Execution**: Immediate calculation on `DataFrame` and `Series` objects.
2. **Lazy Execution**: Deferred execution via `LazyFrame`, enabling query optimizations such as predicate pushdown and projection pruning [crates/polars-lazy/Cargo.toml:2-9]().

Sources: [crates/polars-plan/Cargo.toml:2-9](), [crates/polars-lazy/Cargo.toml:2-9](), [crates/polars-core/Cargo.toml:2-9]()

---

## Installation and Runtime Selection

Polars packages its Python distribution using modular runtime variants to accommodate different integer widths and CPU instruction sets [py-polars/pyproject.toml:35-49](). 

- **Runtime Variants**: Python wheels select between `polars-runtime-32`, `polars-runtime-64`, and `polars-runtime-compat` depending on platform requirements and index size limits [Cargo.toml:6-8](), [py-polars/pyproject.toml:46-48]().
- **CPU Optimization**: Built via Maturin with feature flags targeting SIMD instructions (such as AVX2 or AVX-512) [py-polars/requirements-dev.txt:9]().

For details on wheel building, CPU feature flags, and runtime configuration, see [Installation and Runtime Selection](#1.3).

Sources: [Cargo.toml:6-8](), [py-polars/pyproject.toml:35-49](), [py-polars/requirements-dev.txt:9]()

---

