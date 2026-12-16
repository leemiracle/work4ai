# Page: Overview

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

# Page: Architecture

# Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Cargo.lock](Cargo.lock)
- [Cargo.toml](Cargo.toml)
- [crates/polars-arrow/Cargo.toml](crates/polars-arrow/Cargo.toml)
- [crates/polars-compute/src/find_validity_mismatch.rs](crates/polars-compute/src/find_validity_mismatch.rs)
- [crates/polars-compute/src/propagate_nulls.rs](crates/polars-compute/src/propagate_nulls.rs)
- [crates/polars-core/src/chunked_array/array/mod.rs](crates/polars-core/src/chunked_array/array/mod.rs)
- [crates/polars-core/src/chunked_array/list/mod.rs](crates/polars-core/src/chunked_array/list/mod.rs)
- [crates/polars-core/src/chunked_array/ops/nesting_utils.rs](crates/polars-core/src/chunked_array/ops/nesting_utils.rs)
- [crates/polars-core/src/chunked_array/struct_/mod.rs](crates/polars-core/src/chunked_array/struct_/mod.rs)
- [crates/polars-core/src/datatypes/dtype.rs](crates/polars-core/src/datatypes/dtype.rs)
- [crates/polars-core/src/datatypes/field.rs](crates/polars-core/src/datatypes/field.rs)
- [crates/polars-core/src/frame/column/mod.rs](crates/polars-core/src/frame/column/mod.rs)
- [crates/polars-core/src/frame/mod.rs](crates/polars-core/src/frame/mod.rs)
- [crates/polars-core/src/series/from.rs](crates/polars-core/src/series/from.rs)
- [crates/polars-core/src/series/implementations/map.rs](crates/polars-core/src/series/implementations/map.rs)
- [crates/polars-core/src/series/mod.rs](crates/polars-core/src/series/mod.rs)
- [crates/polars-core/src/series/ops/canonicalize_maps.rs](crates/polars-core/src/series/ops/canonicalize_maps.rs)
- [crates/polars-core/src/utils/series.rs](crates/polars-core/src/utils/series.rs)
- [crates/polars-io/Cargo.toml](crates/polars-io/Cargo.toml)
- [crates/polars-io/src/cloud/dns.rs](crates/polars-io/src/cloud/dns.rs)
- [crates/polars-python/src/c_api/mod.rs](crates/polars-python/src/c_api/mod.rs)
- [crates/polars-python/src/lib.rs](crates/polars-python/src/lib.rs)
- [crates/polars-time/Cargo.toml](crates/polars-time/Cargo.toml)
- [deny.toml](deny.toml)
- [py-polars/pyproject.toml](py-polars/pyproject.toml)
- [py-polars/requirements-dev.txt](py-polars/requirements-dev.txt)
- [py-polars/runtime/polars-runtime-32/Cargo.toml](py-polars/runtime/polars-runtime-32/Cargo.toml)
- [py-polars/runtime/polars-runtime-64/Cargo.toml](py-polars/runtime/polars-runtime-64/Cargo.toml)
- [py-polars/runtime/polars-runtime-compat/Cargo.toml](py-polars/runtime/polars-runtime-compat/Cargo.toml)
- [py-polars/runtime/template/Cargo.template.toml](py-polars/runtime/template/Cargo.template.toml)
- [py-polars/src/polars/_plr.py](py-polars/src/polars/_plr.py)
- [py-polars/src/polars/convert/general.py](py-polars/src/polars/convert/general.py)
- [py-polars/tests/unit/constructors/test_constructors.py](py-polars/tests/unit/constructors/test_constructors.py)
- [py-polars/tests/unit/datatypes/test_array.py](py-polars/tests/unit/datatypes/test_array.py)
- [py-polars/tests/unit/interop/test_interop.py](py-polars/tests/unit/interop/test_interop.py)

</details>



## Purpose and Scope

This page describes the layered architecture of Polars: the Python API layer, PyO3 bindings, and Rust core with query planning and execution engines. It explains how these three layers interact and how data flows from user code through optimization to execution.

For Rust crate dependencies and feature flags, see page 1.2. For build system and wheel generation, see page 3.2.

Sources: [py-polars/pyproject.toml:5-15](), [crates/polars-python/src/c_api/mod.rs:43-125]()

## High-Level Architecture

Polars uses a three-layer architecture separating user-facing APIs from performance-critical execution:

**Diagram: Three-Layer Architecture with Code Entities**

```mermaid
graph TB
    subgraph "Layer_1_Python_API"
        DataFrame["DataFrame<br/>class in frame.py"]
        Series["Series<br/>class in series.py"]
        LazyFrame["LazyFrame<br/>class in lazyframe/frame.py"]
        Expr["Expr<br/>class in expr/expr.py"]
        IOFuncs["read_csv(), scan_parquet()<br/>in polars/io/"]
        SQLContext["SQLContext<br/>class in sql.py"]
    end
    
    subgraph "Layer_2_PyO3_FFI"
        RuntimeLoader["_plr.py<br/>Runtime selection module"]
        PyDataFrame["PyDataFrame<br/>#[pyclass] struct"]
        PySeries["PySeries<br/>#[pyclass] struct"]
        PyLazyFrame["PyLazyFrame<br/>#[pyclass] struct"]
        PyExpr["PyExpr<br/>#[pyclass] struct"]
    end
    
    subgraph "Layer_3_Rust_Core"
        subgraph "Query_Planning_Layer"
            DslPlan["DslPlan<br/>enum in plans/dsl.rs"]
            IR["IR<br/>enum in plans/ir/mod.rs"]
            AExpr["AExpr<br/>enum in dsl/aexpr.rs"]
            OptPlan["OptimizationPlan<br/>struct in plans/optimizer/"]
        end
        
        subgraph "Execution_Engines"
            MemEngine["execute_simple()<br/>polars-mem-engine crate"]
            StreamEngine["run_query()<br/>polars-stream crate"]
            PhysNode["PhysNode<br/>enum in nodes.rs"]
            ComputeNode["ComputeNode<br/>trait in compute_node.rs"]
        end
        
        subgraph "Core_Data_Structures"
            RustDF["DataFrame<br/>struct in polars-core"]
            RustSeries["Series<br/>struct in polars-core"]
            ChunkedArray["ChunkedArray<T><br/>struct in chunked_array/"]
            ArrowArray["Array<br/>trait in polars-arrow"]
        end
        
        subgraph "IO_Systems"
            CsvReader["CsvReader<br/>struct in csv/read/"]
            ParquetReader["ParquetReader<br/>struct in parquet/read/"]
            CloudStore["PolarsObjectStore<br/>struct in cloud/"]
        end
    end
    
    DataFrame -->|"self._df"| PyDataFrame
    Series -->|"self._s"| PySeries
    LazyFrame -->|"self._ldf"| PyLazyFrame
    Expr -->|"self._pyexpr"| PyExpr
    
    PyDataFrame -->|"pub df: DataFrame"| RustDF
    PySeries -->|"pub series: Series"| RustSeries
    PyLazyFrame -->|"pub ldf: LazyFrame"| DslPlan
    PyExpr -->|"converts to"| AExpr
    
    DslPlan -->|"to_ir()"| IR
    IR -->|"optimize()"| OptPlan
    OptPlan -->|"lower_to_physical()"| PhysNode
    PhysNode -->|"implements"| ComputeNode
    
    MemEngine -->|"executes on"| RustDF
    StreamEngine -->|"executes on"| RustDF
    
    RustDF -->|"columns: Vec<Column>"| RustSeries
    RustSeries -->|"contains"| ChunkedArray
    ChunkedArray -->|"chunks: Vec<ArrayRef>"| ArrowArray
    
    CsvReader -->|"produces"| RustDF
    ParquetReader -->|"produces"| RustDF
    CloudStore -->|"provides data to"| CsvReader
```

**Sources:** [py-polars/pyproject.toml:5-15](), [crates/polars-python/src/c_api/mod.rs:34-42](), [Cargo.toml:117-150](), [crates/polars-core/src/frame/mod.rs:88-91](), [crates/polars-core/src/series/mod.rs:149-152]()

### Layer Responsibilities

| Layer | Responsibilities | Key Types/Functions | Location |
|-------|------------------|---------------------|----------|
| **Python API** | User interface, type hints, docstrings, Python<->FFI marshaling | `DataFrame`, `Series`, `LazyFrame`, `Expr` classes | `py-polars/src/polars/` |
| **PyO3 FFI Bridge** | Type conversion, memory safety, runtime variant selection | `PyDataFrame`, `PySeries`, `PyLazyFrame`, `PyExpr` | [crates/polars-python/src/c_api/mod.rs:109-125]() |
| **Rust Core** | Query planning, optimization, execution, core data structures | `DslPlan`, `IR`, `AExpr`, `DataFrame`, `Series` | `crates/polars-plan/`, `crates/polars-core/` |

**Sources:** [crates/polars-python/src/c_api/mod.rs:108-125](), [Cargo.toml:117-150]()

## Python API Layer

The Python API layer provides the user-facing interface with primary data structures wrapping their FFI counterparts:

### Core Data Structures

```mermaid
graph LR
    subgraph "Python Data Structures"
        DF["DataFrame<br/>class DataFrame"]
        S["Series<br/>class Series"]
        LF["LazyFrame<br/>class LazyFrame"]
        E["Expr<br/>class Expr"]
    end
    
    subgraph "Internal State"
        DF_INTERNAL["_df: PyDataFrame"]
        S_INTERNAL["_s: PySeries"]
        LF_INTERNAL["_ldf: PyLazyFrame"]
        E_INTERNAL["_pyexpr: PyExpr"]
    end
    
    DF --> DF_INTERNAL
    S --> S_INTERNAL
    LF --> LF_INTERNAL
    E --> E_INTERNAL
```

**Sources:** [py-polars/pyproject.toml:5-15](), [crates/polars-python/src/c_api/mod.rs:109-120]()

## FFI Bridge Layer

The FFI bridge uses PyO3 to expose Rust functionality to Python. This layer handles type conversion, memory management, and runtime variant selection.

### PyO3 Bindings

**Diagram: PyO3 FFI Boundary - Mapping Python to Rust**

```mermaid
graph TB
    subgraph "Python_Space"
        PY_DF["polars.DataFrame<br/>self._df: PyDataFrame"]
        PY_S["polars.Series<br/>self._s: PySeries"]
        PY_LF["polars.LazyFrame<br/>self._ldf: PyLazyFrame"]
        PY_E["polars.Expr<br/>self._pyexpr: PyExpr"]
    end
    
    subgraph "FFI_Boundary_PyO3"
        PyDataFrame_C["PyDataFrame<br/>#[pyclass]"]
        PySeries_C["PySeries<br/>#[pyclass]"]
        PyLazyFrame_C["PyLazyFrame<br/>#[pyclass]"]
        PyExpr_C["PyExpr<br/>#[pyclass]"]
    end
    
    subgraph "Rust_Core_Space"
        RS_DF["polars_core::frame::DataFrame"]
        RS_S["polars_core::series::Series"]
        RS_LF["polars_lazy::frame::LazyFrame"]
        RS_E["polars_plan::dsl::Expr"]
    end
    
    PY_DF <--> PyDataFrame_C
    PY_S <--> PySeries_C
    PY_LF <--> PyLazyFrame_C
    PY_E <--> PyExpr_C
    
    PyDataFrame_C <--> RS_DF
    PySeries_C <--> RS_S
    PyLazyFrame_C <--> RS_LF
    PyExpr_C <--> RS_E
```

**Sources:** [crates/polars-python/src/c_api/mod.rs:29-41](), [crates/polars-python/src/c_api/mod.rs:109-120]()

The FFI classes are exposed through the `_polars_runtime` module. The PyO3 module registration uses the `#[pymodule]` macro to export all FFI classes:

```rust
// crates/polars-python/src/c_api/mod.rs
#[pymodule(gil_used = false)]
pub fn _polars_runtime(py: Python, m: &Bound<PyModule>) -> PyResult<()> {
    m.add_class::<PySeries>().unwrap();
    m.add_class::<PyDataFrame>().unwrap();
    m.add_class::<PyLazyFrame>().unwrap();
    m.add_class::<PyExpr>().unwrap();
    // ...
}
```

**Sources:** [crates/polars-python/src/c_api/mod.rs:108-125]()

### Runtime Selection

The `polars` package implements runtime selection between variants optimized for different CPU capabilities:

**Table: Runtime Variants**

| Runtime | Index Type | CPU Features | Module Name |
|---------|-----------|--------------|-------------|
| rt32 | 32-bit | AVX2/BMI/LZCNT | `_polars_runtime_32` |
| rt64 | 64-bit | AVX2/BMI/LZCNT | `_polars_runtime_64` |
| rtcompat | 32-bit | Generic/SSE | `_polars_runtime_compat` |

**Sources:** [crates/polars-python/src/c_api/mod.rs:6-17](), [py-polars/pyproject.toml:35-48]()

The runtime is selected at import time, with workspace package version defined in `Cargo.toml` (`0.55.1`) and Python version in `pyproject.toml` (`2.0.0rc2`).

Sources: [Cargo.toml:17-20](), [py-polars/pyproject.toml:13-36]()

## Rust Core Layer

The Rust core is organized into specialized crates, each with a focused responsibility:

### Query Planning and Execution Crates

**Diagram: Query Planning and Execution Architecture**

```mermaid
graph TB
    subgraph "API_Layer"
        PolarsLazy["polars-lazy<br/>LazyFrame struct"]
        PolarsPython["polars-python<br/>PyLazyFrame #[pyclass]"]
    end
    
    subgraph "Planning_Layer"
        PolarsPlan["polars-plan<br/>DslPlan, IR, AExpr"]
    end
    
    subgraph "Execution_Layer"
        MemEngine["polars-mem-engine<br/>execute_simple()"]
        StreamEngine["polars-stream<br/>run_query()"]
    end
    
    subgraph "Core_Layer"
        PolarsCore["polars-core<br/>DataFrame, Series"]
        PolarsCompute["polars-compute<br/>SIMD kernels"]
        PolarsArrow["polars-arrow<br/>Array implementations"]
    end
    
    PolarsPython --> PolarsLazy
    PolarsLazy --> PolarsPlan
    PolarsPlan --> MemEngine
    PolarsPlan --> StreamEngine
    
    MemEngine --> PolarsCore
    StreamEngine --> PolarsCore
    
    PolarsCore --> PolarsCompute
    PolarsCore --> PolarsArrow
```

**Sources:** [Cargo.toml:117-150]()

### Crate Responsibilities

**Table: Rust Crate Organization and Responsibilities**

| Crate | Primary Purpose | Key Features |
|-------|----------------|--------------|
| `polars-core` | Core data structures | `DataFrame`, `Series`, `ChunkedArray` [Cargo.toml:124]() |
| `polars-plan` | Logical planning | `IR`, `DslPlan`, `AExpr`, Optimizers [Cargo.toml:140]() |
| `polars-lazy` | Lazy API facade | `LazyFrame` orchestration [Cargo.toml:134]() |
| `polars-io` | I/O orchestration | CSV, Parquet, JSON readers [Cargo.toml:132]() |
| `polars-stream` | Streaming engine | Pipeline execution [Cargo.toml:145]() |
| `polars-mem-engine` | Memory engine | Eager execution [Cargo.toml:135]() |

**Sources:** [Cargo.toml:117-150]()

## Query Processing Pipeline

Polars transforms user queries through multiple stages:

1. **DSL Construction**: User creates a logical plan using `polars-lazy` or `polars-plan` [Cargo.toml:134,140]().
2. **Conversion to IR**: The plan is converted into an Intermediate Representation (`IR`) [crates/polars-python/src/c_api/mod.rs:44-65]().
3. **Optimization**: Optimization passes (Predicate Pushdown, Projection Pushdown, CSE) are applied to the `IR` [Cargo.toml:140]().
4. **Physical Planning**: The optimized `IR` is lowered to physical execution nodes [Cargo.toml:145]().
5. **Execution**: The query is executed by either `polars-mem-engine` or `polars-stream` [Cargo.toml:135,145]().

Sources: [Cargo.toml:134-145](), [crates/polars-python/src/c_api/mod.rs:44-65]()

---

# Page: Crate Organization

# Crate Organization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/polars-config/src/file_advice.rs](crates/polars-config/src/file_advice.rs)
- [crates/polars-config/src/lib.rs](crates/polars-config/src/lib.rs)
- [crates/polars-config/src/parse.rs](crates/polars-config/src/parse.rs)
- [crates/polars-core/Cargo.toml](crates/polars-core/Cargo.toml)
- [crates/polars-core/src/serde/df.rs](crates/polars-core/src/serde/df.rs)
- [crates/polars-core/src/series/ops/mod.rs](crates/polars-core/src/series/ops/mod.rs)
- [crates/polars-io/src/utils/byte_source/dio_align.rs](crates/polars-io/src/utils/byte_source/dio_align.rs)
- [crates/polars-io/src/utils/byte_source/direct_io.rs](crates/polars-io/src/utils/byte_source/direct_io.rs)
- [crates/polars-lazy/Cargo.toml](crates/polars-lazy/Cargo.toml)
- [crates/polars-ooc/Cargo.toml](crates/polars-ooc/Cargo.toml)
- [crates/polars-ooc/src/global_alloc.rs](crates/polars-ooc/src/global_alloc.rs)
- [crates/polars-ooc/src/lib.rs](crates/polars-ooc/src/lib.rs)
- [crates/polars-ooc/src/memory_manager.rs](crates/polars-ooc/src/memory_manager.rs)
- [crates/polars-ooc/src/spill_context/mod.rs](crates/polars-ooc/src/spill_context/mod.rs)
- [crates/polars-ooc/src/spill_context/stats.rs](crates/polars-ooc/src/spill_context/stats.rs)
- [crates/polars-ooc/src/spill_frame.rs](crates/polars-ooc/src/spill_frame.rs)
- [crates/polars-ooc/src/spill_token.rs](crates/polars-ooc/src/spill_token.rs)
- [crates/polars-ops/Cargo.toml](crates/polars-ops/Cargo.toml)
- [crates/polars-ops/src/series/ops/mod.rs](crates/polars-ops/src/series/ops/mod.rs)
- [crates/polars-plan/Cargo.toml](crates/polars-plan/Cargo.toml)
- [crates/polars-plan/src/dsl/arity.rs](crates/polars-plan/src/dsl/arity.rs)
- [crates/polars-plan/src/plans/python/predicate.rs](crates/polars-plan/src/plans/python/predicate.rs)
- [crates/polars-python/Cargo.toml](crates/polars-python/Cargo.toml)
- [crates/polars-python/src/dataframe/serde.rs](crates/polars-python/src/dataframe/serde.rs)
- [crates/polars-python/src/expr/serde.rs](crates/polars-python/src/expr/serde.rs)
- [crates/polars-python/src/functions/whenthen.rs](crates/polars-python/src/functions/whenthen.rs)
- [crates/polars-python/src/lazyframe/serde.rs](crates/polars-python/src/lazyframe/serde.rs)
- [crates/polars-utils/Cargo.toml](crates/polars-utils/Cargo.toml)
- [crates/polars-utils/src/lib.rs](crates/polars-utils/src/lib.rs)
- [crates/polars-utils/src/pl_path.rs](crates/polars-utils/src/pl_path.rs)
- [crates/polars-utils/src/pl_serialize.rs](crates/polars-utils/src/pl_serialize.rs)
- [crates/polars-utils/src/tick_counter.rs](crates/polars-utils/src/tick_counter.rs)
- [crates/polars/Cargo.toml](crates/polars/Cargo.toml)

</details>



This document details the Rust crate structure of Polars, describing the purpose, dependencies, responsibilities, and internal module organization of each major crate in the workspace. For information about the overall architecture and how these crates fit into the Python-to-Rust pipeline, see [Architecture](#1.1). For details on the Python package structure and runtime selection mechanism, see [Installation and Runtime Selection](#1.3).

Sources: [crates/polars/Cargo.toml:1-29]()

## Workspace Structure and Layering

The Polars repository is organized as a Cargo workspace with member crates located under the `crates/` directory (`[crates/polars/Cargo.toml:1-29]()`). Crates are separated into strict dependency layers to maintain modularity, minimize circular references, and isolate foundational data structures from query planning and execution engines.

```mermaid
graph TB
    subgraph "Layer0_Foundation"
        polars_error["polars-error"]
        polars_utils["crates/polars-utils/src/lib.rs"]
        polars_config["crates/polars-config/src/lib.rs"]
    end
    
    subgraph "Layer1_Primitives"
        polars_arrow["polars-arrow"]
        polars_dtype["polars-dtype"]
        polars_schema["polars-schema"]
    end
    
    subgraph "Layer2_Core"
        polars_core["crates/polars-core/Cargo.toml"]
        polars_ooc["crates/polars-ooc/src/memory_manager.rs"]
    end
    
    subgraph "Layer3_Operations_And_IO"
        polars_ops["crates/polars-ops/Cargo.toml"]
        polars_io["crates/polars-io/"]
    end
    
    subgraph "Layer4_Query_Engine"
        polars_plan["crates/polars-plan/Cargo.toml"]
        polars_expr["polars-expr"]
    end
    
    subgraph "Layer5_Execution"
        polars_lazy["crates/polars-lazy/Cargo.toml"]
        polars_stream["polars-stream"]
        polars_mem_engine["polars-mem-engine"]
    end
    
    polars_error --> polars_arrow
    polars_utils --> polars_arrow
    polars_arrow --> polars_core
    polars_config --> polars_plan
    polars_core --> polars_ops
    polars_core --> polars_ooc
    polars_ops --> polars_plan
    polars_plan --> polars_lazy
    polars_lazy --> polars_stream
```
*Diagram 1: Code-entity space mapping crate dependencies across foundational, core, and execution layers.*

Sources: [crates/polars/Cargo.toml:13-28](), [crates/polars-core/Cargo.toml:11-21](), [crates/polars-lazy/Cargo.toml:11-29]()

---

## Core Data and Utility Crates

### polars-core
`polars-core` implements the fundamental data structures of Polars: `DataFrame`, `Series`, and `ChunkedArray<T>`. It coordinates data layout, memory chunks, and scalar/vector typing.

- **Location:** `crates/polars-core/`
- **Key Types:** `DataFrame`, `Series`, `ChunkedArray` [crates/polars-core/Cargo.toml:1-10]()
- **Dependencies:** `polars-arrow`, `polars-buffer`, `polars-compute`, `polars-dtype`, `polars-error`, `polars-row`, `polars-schema`, `polars-utils` [crates/polars-core/Cargo.toml:11-21]()

Sources: [crates/polars-core/Cargo.toml:1-21]()

### polars-arrow
`polars-arrow` provides a customized, high-performance fork of Apache Arrow primitives optimized for columnar transformations, type casting, and computational kernels.

- **Location:** `crates/polars-arrow/`
- **Responsibilities:** Low-level array layout (`PrimitiveArray`, `Utf8Array`, `BinaryArray`, `ListArray`), SIMD kernels, and IPC-level serialization buffers.

Sources: [crates/polars-arrow/Cargo.toml:1-13]()

### polars-utils
`polars-utils` supplies internal foundational utilities, memory arenas, hashing functions, thread pool helpers, and architecture-specific CPU feature detection (`cpuid`).

- **Location:** `crates/polars-utils/` [crates/polars-utils/src/lib.rs:1-80]()
- **Key Modules:** `arena`, `cpuid`, `hashing`, `mmap`, `pl_str`, `total_ord` [crates/polars-utils/src/lib.rs:14-74]()

Sources: [crates/polars-utils/src/lib.rs:1-80](), [crates/polars-utils/Cargo.toml:1-46]()

---

## Configuration and Out-of-Core Crates

### polars-config
`polars-config` manages runtime configuration options, environment variable resolution (`POLARS_VERBOSE`, `POLARS_MAX_THREADS`, `POLARS_IDEAL_MORSEL_SIZE`), and execution tuning parameters.

- **Location:** `crates/polars-config/`
- **Key Structs/Enums:** `Engine`, `FileAdvice`, `ResolveMode`, `SpillFormat` [crates/polars-config/src/lib.rs:12-16]()
- **Key Constants:** `MAX_THREADS` [crates/polars-config/src/lib.rs:29](), `IDEAL_MORSEL_SIZE` [crates/polars-config/src/lib.rs:36](), `ENGINE_AFFINITY` [crates/polars-config/src/lib.rs:39]()

Sources: [crates/polars-config/src/lib.rs:1-150]()

### polars-ooc
`polars-ooc` implements out-of-core (OOC) memory management, spilling orchestration, and prefetch scheduling for memory-constrained streaming queries.

- **Location:** `crates/polars-ooc/`
- **Key Types:** `MemoryManager` [crates/polars-ooc/src/memory_manager.rs:31](), `SpillTokenInner` [crates/polars-ooc/src/spill_token.rs:51](), `DynSpillToken`
- **Key Functions:** `memory_manager()` [crates/polars-ooc/src/memory_manager.rs:27](), `MemoryManager::spill()` [crates/polars-ooc/src/memory_manager.rs:94](), `SpillTokenInner::try_pin()` [crates/polars-ooc/src/spill_token.rs:143]()

```mermaid
graph TB
    subgraph "Memory Management Entities"
        mm["MemoryManager<br/>crates/polars-ooc/src/memory_manager.rs"]
        sti["SpillTokenInner<br/>crates/polars-ooc/src/spill_token.rs"]
        vs["ValueSlot<br/>InMemory / Spilled / Dropped"]
        
        mm -->|"checks memory usage"| mm_should["MemoryManager::should_spill()"]
        mm -->|"spills active tokens"| sti
        sti -->|"manages states"| vs
    end
```
*Diagram 2: Code entity mapping for out-of-core memory management.*

Sources: [crates/polars-ooc/src/memory_manager.rs:24-67](), [crates/polars-ooc/src/spill_token.rs:26-54]()

---

## Query Planning and Execution Crates

### polars-plan
`polars-plan` contains the query planning infrastructure, translating user-facing DSL expressions into an intermediate representation (`IR`) and executing optimization passes.

- **Location:** `crates/polars-plan/`
- **Key Types:** `DslPlan`, `IR`, `AExpr`, `ExprIR` [crates/polars-plan/Cargo.toml:1-28]()
- **Responsibilities:** Predicate/projection/slice pushdown, common subexpression elimination (`cse`), and schema validation.

Sources: [crates/polars-plan/Cargo.toml:1-28]()

### polars-lazy
`polars-lazy` provides the `LazyFrame` and `LazyGroupBy` APIs, orchestrating deferred execution and coordinating optimization passes with physical execution engines.

- **Location:** `crates/polars-lazy/`
- **Key Types:** `LazyFrame`, `LazyGroupBy` [crates/polars-lazy/Cargo.toml:11-29]()
- **Dependencies:** `polars-core`, `polars-plan`, `polars-expr`, `polars-mem-engine`, `polars-stream` [crates/polars-lazy/Cargo.toml:11-29]()

Sources: [crates/polars-lazy/Cargo.toml:1-29]()

### polars-stream
`polars-stream` implements the high-performance streaming execution engine based on morsel-driven parallelism, pipelined node execution, and out-of-core spilling integration.

- **Location:** `crates/polars-stream/`
- **Key Concepts:** `PhysNode`, `ComputeNode`, morsel splitting, and streaming operators (joins, group-by, sinks).

Sources: [crates/polars-lazy/Cargo.toml:27-49]()

---

## Operations and I/O Crates

### polars-ops
`polars-ops` extends `polars-core` with higher-level vectorized operations, string utilities, temporal calculations, aggregations, and join variants.

- **Location:** `crates/polars-ops/` [crates/polars-ops/Cargo.toml:1-10]()
- **Key Modules:** `arg_min_max`, `rolling`, `strings`, `join`, `unique` [crates/polars-ops/src/series/ops/mod.rs:1-166]()
- **Dependencies:** `polars-core`, `polars-arrow`, `polars-compute`, `polars-utils` [crates/polars-ops/Cargo.toml:11-21]()

Sources: [crates/polars-ops/Cargo.toml:1-21](), [crates/polars-ops/src/series/ops/mod.rs:1-166]()

### polars-io
`polars-io` provides unified data ingestion and export interfaces across multiple file formats (CSV, Parquet, IPC, JSON, AVRO) with cloud storage integration (`object_store`).

- **Location:** `crates/polars-io/`
- **Responsibilities:** Scan source abstractions (`ScanSources`), multi-file parallel parsing, async cloud credential plumbing, and direct I/O buffers.

Sources: [crates/polars/Cargo.toml:21](), [crates/polars-plan/Cargo.toml:25]()

---
Sources: [crates/polars/Cargo.toml:13-28](), [crates/polars-core/Cargo.toml:11-21](), [crates/polars-lazy/Cargo.toml:11-29](), [crates/polars-plan/Cargo.toml:11-28](), [crates/polars-ops/Cargo.toml:1-21](), [crates/polars-utils/src/lib.rs:1-80](), [crates/polars-config/src/lib.rs:1-50](), [crates/polars-ooc/src/memory_manager.rs:24-67]()

---

# Page: Installation and Runtime Selection

# Installation and Runtime Selection

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Cargo.lock](Cargo.lock)
- [Cargo.toml](Cargo.toml)
- [crates/polars-arrow/Cargo.toml](crates/polars-arrow/Cargo.toml)
- [crates/polars-io/Cargo.toml](crates/polars-io/Cargo.toml)
- [crates/polars-io/src/cloud/dns.rs](crates/polars-io/src/cloud/dns.rs)
- [crates/polars-python/src/c_api/mod.rs](crates/polars-python/src/c_api/mod.rs)
- [crates/polars-python/src/lib.rs](crates/polars-python/src/lib.rs)
- [crates/polars-time/Cargo.toml](crates/polars-time/Cargo.toml)
- [deny.toml](deny.toml)
- [flake.lock](flake.lock)
- [flake.nix](flake.nix)
- [py-polars/docs/source/reference/expressions/col.rst](py-polars/docs/source/reference/expressions/col.rst)
- [py-polars/docs/source/reference/expressions/columns.rst](py-polars/docs/source/reference/expressions/columns.rst)
- [py-polars/pyproject.toml](py-polars/pyproject.toml)
- [py-polars/requirements-ci.txt](py-polars/requirements-ci.txt)
- [py-polars/requirements-dev.txt](py-polars/requirements-dev.txt)
- [py-polars/runtime/polars-runtime-32/Cargo.toml](py-polars/runtime/polars-runtime-32/Cargo.toml)
- [py-polars/runtime/polars-runtime-64/Cargo.toml](py-polars/runtime/polars-runtime-64/Cargo.toml)
- [py-polars/runtime/polars-runtime-compat/Cargo.toml](py-polars/runtime/polars-runtime-compat/Cargo.toml)
- [py-polars/runtime/template/Cargo.template.toml](py-polars/runtime/template/Cargo.template.toml)
- [py-polars/src/polars/_plr.py](py-polars/src/polars/_plr.py)
- [py-polars/src/polars/functions/col.py](py-polars/src/polars/functions/col.py)
- [py-polars/tests/unit/functions/test_col.py](py-polars/tests/unit/functions/test_col.py)
- [py-polars/tests/unit/io/conftest.py](py-polars/tests/unit/io/conftest.py)
- [py-polars/tests/unit/io/test_delta_deletion_vector.py](py-polars/tests/unit/io/test_delta_deletion_vector.py)

</details>



This page describes the installation of the Polars Python package and the technical implementation of its runtime variant selection mechanism. Polars utilizes a modular architecture where a single Python API layer dynamically loads one of several compiled Rust binaries (runtimes) based on CPU capabilities and environment configuration.

## Package Structure

The `polars` Python package is distributed as a base package that depends on a default runtime, with optional dependencies for optimized variants. The package structure separates the pure-Python API from the compiled shared objects.

### Distribution Components

| Package | Role | Instruction Set Targets |
|:---|:---|:---|
| `polars` | Main entry point & Python API | N/A (Pure Python) |
| `polars-runtime-32` | Default runtime (rt32) | SSE2 (x86), NEON (ARM) |
| `polars-runtime-64` | Optimized runtime (rt64) | AVX2 (x86), Advanced NEON (ARM) |
| `polars-runtime-compat` | Compatibility runtime (rtcompat) | Generic / No SIMD requirements |

**Sources:** [py-polars/pyproject.toml:5-37](), [py-polars/pyproject.toml:44-48](), [py-polars/src/polars/_plr.py:53-54]()

### Dependency Graph
The `pyproject.toml` defines the relationship between the main package and its runtimes. By default, `polars` requires `polars-runtime-32`. Users can opt into other runtimes via extras.

```mermaid
graph TD
    subgraph "PyPI Packages"
        polars["polars [Main]"]
        rt32_pkg["polars-runtime-32 [Default]"]
        rt64_pkg["polars-runtime-64 [Extra: rt64]"]
        rtcompat_pkg["polars-runtime-compat [Extra: rtcompat]"]
    end

    subgraph "Filesystem Layout"
        init_py["polars/__init__.py"]
        plr_py["polars/_plr.py (Loader)"]
        so_32["_polars_runtime_32/_polars_runtime.so"]
        so_64["_polars_runtime_64/_polars_runtime.so"]
        so_compat["_polars_runtime_compat/_polars_runtime.so"]
    end

    polars -- "dependencies" --> rt32_pkg
    polars -- "optional-dependencies" --> rt64_pkg
    polars -- "optional-dependencies" --> rtcompat_pkg

    init_py -- "imports" --> plr_py
    plr_py -- "rt_32()" --> so_32
    plr_py -- "rt_64()" --> so_64
    plr_py -- "rt_compat()" --> so_compat
```

**Sources:** [py-polars/pyproject.toml:36-48](), [py-polars/src/polars/_plr.py:14-41]()

## Runtime Variants and Compilation

Each runtime is a separate Rust crate compiled with specific feature flags. These crates wrap the `polars-python` crate, which contains the actual PyO3 bindings.

### Compilation Constants
The Rust layer defines constants to identify the variant at runtime. These are used by the Python loader to verify the loaded binary matches the expected version and architecture.

*   `PYPOLARS_VERSION`: A static string mirroring the Python package version [crates/polars-python/src/c_api/mod.rs:7]().
*   `RUNTIME_REPR`: A string identifying the variant ("rt32", "rt64", "rtcompat", or "unknown") based on enabled Cargo features [crates/polars-python/src/c_api/mod.rs:6-17]().

### Crate Configuration
Each runtime variant's `Cargo.toml` targets a specific feature in `polars-python`:

| Runtime Crate | `polars-python` Feature |
|:---|:---|
| `polars-runtime-32` | `rt32` [py-polars/runtime/polars-runtime-32/Cargo.toml:14]() |
| `polars-runtime-64` | `rt64` [py-polars/runtime/polars-runtime-64/Cargo.toml:14]() |
| `polars-runtime-compat` | `rtcompat` [py-polars/runtime/polars-runtime-compat/Cargo.toml:14]() |

**Sources:** [py-polars/runtime/template/Cargo.template.toml:10-14](), [crates/polars-python/src/c_api/mod.rs:1-18]()

## Runtime Selection Logic

When `polars` is imported, `polars._plr` executes a selection algorithm. It iterates through available runtimes, checks CPU compatibility, and verifies version parity.

### The Loader Algorithm (`_plr.py`)

1.  **Check Cache**: If `builtins.__POLARS_PLR` is defined, the loader skips detection and uses the cached module [py-polars/src/polars/_plr.py:44-45]().
2.  **Evaluate Environment**:
    *   `POLARS_FORCE_PKG`: If set, the loader only attempts to load the specified variant. If it fails, an error is raised [py-polars/src/polars/_plr.py:50-65]().
    *   `POLARS_PREFER_PKG`: If set, the specified variant is moved to the front of the preference list [py-polars/src/polars/_plr.py:51-73]().
3.  **Iteration**: The loader tries runtimes in the preference order (Default: `rt_compat` -> `rt_64` -> `rt_32`) [py-polars/src/polars/_plr.py:53-76]().
4.  **CPU Check**: For each runtime, it calls `check_cpu_flags(BUILD_FEATURE_FLAGS)`. This verifies that the host CPU supports the instruction sets the binary was compiled with [py-polars/src/polars/_plr.py:15-37]().
5.  **Version Validation**: The loader ensures `plr.__version__ == PKG_VERSION`. If they differ, it issues a warning and continues to the next variant [py-polars/src/polars/_plr.py:80-91]().

### Runtime Selection Flow

```mermaid
sequenceDiagram
    participant User as Python Import
    participant PLR as polars._plr
    participant CPU as polars._cpu_check
    participant Binary as _polars_runtime.so

    User->>PLR: Load polars
    PLR->>PLR: Get preference list [rt_compat, rt_64, rt_32]
    loop For each variant in preference
        PLR->>Binary: Import BUILD_FEATURE_FLAGS
        PLR->>CPU: check_cpu_flags(flags)
        alt CPU Compatible
            CPU-->>PLR: Success
            PLR->>Binary: Import _polars_runtime
            alt Version Match
                Binary-->>PLR: __version__ == 2.0.0-rc.2
                PLR->>PLR: sys.modules[__name__] = plr
                PLR-->>User: Load Complete
            else Version Mismatch
                PLR->>PLR: Continue loop
            end
        else CPU Incompatible
            CPU-->>PLR: Exception
            PLR->>PLR: Continue loop
        end
    end
    alt No runtime found
        PLR-->>User: ImportError
    end
```

**Sources:** [py-polars/src/polars/_plr.py:14-102]()

## Installation and Environment Control

### Installation Options
*   **Default**: `pip install polars` (Installs `rt32` dependency) [py-polars/pyproject.toml:36]().
*   **Optimized**: `pip install polars[rt64]` (Adds `rt64` support) [py-polars/pyproject.toml:47]().
*   **Compatibility**: `pip install polars[rtcompat]` (Adds `rtcompat` support) [py-polars/pyproject.toml:48]().
*   **All**: `pip install polars[all]` (Includes interop libraries like `numpy`, `pandas`, `pyarrow`) [py-polars/pyproject.toml:90-92]().

### Environment Variables
| Variable | Values | Effect |
|:---|:---|:---|
| `POLARS_FORCE_PKG` | `32`, `64`, `compat` | Skips all checks; fails if the specific package is missing or incompatible [py-polars/src/polars/_plr.py:50-65](). |
| `POLARS_PREFER_PKG` | `32`, `64`, `compat` | Prioritizes this variant in the search list [py-polars/src/polars/_plr.py:51-73](). |

**Sources:** [py-polars/src/polars/_plr.py:50-73](), [py-polars/pyproject.toml:36-92]()

## Technical Metadata

The following table summarizes the key code entities involved in the runtime lifecycle:

| Entity | Type | Location | Role |
|:---|:---|:---|:---|
| `_polars_runtime` | Rust Module | [crates/polars-python/src/c_api/mod.rs:109]() | The primary PyO3 module containing DataFrame/Series bindings. |
| `rt_64`, `rt_32`, `rt_compat` | Python Functions | [py-polars/src/polars/_plr.py:14,24,34]() | Internal functions that perform the dynamic import and CPU check. |
| `check_cpu_flags` | Python Function | [py-polars/src/polars/_plr.py:8]() | External utility to validate hardware instructions. |
| `PKG_VERSION` | Python Constant | [py-polars/src/polars/_plr.py:11]() | Hardcoded version string used for parity checks with Rust. |
| `RUNTIME_REPR` | Rust Constant | [crates/polars-python/src/c_api/mod.rs:7-11]() | Hardcoded runtime representation string in Rust core. |

**Sources:** [py-polars/src/polars/_plr.py:1-41](), [crates/polars-python/src/c_api/mod.rs:1-18](), [crates/polars-python/src/c_api/mod.rs:109-125]()

---

# Page: Core Data Structures

# Core Data Structures

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/polars-compute/src/find_validity_mismatch.rs](crates/polars-compute/src/find_validity_mismatch.rs)
- [crates/polars-compute/src/propagate_nulls.rs](crates/polars-compute/src/propagate_nulls.rs)
- [crates/polars-core/src/chunked_array/array/mod.rs](crates/polars-core/src/chunked_array/array/mod.rs)
- [crates/polars-core/src/chunked_array/from.rs](crates/polars-core/src/chunked_array/from.rs)
- [crates/polars-core/src/chunked_array/list/mod.rs](crates/polars-core/src/chunked_array/list/mod.rs)
- [crates/polars-core/src/chunked_array/mod.rs](crates/polars-core/src/chunked_array/mod.rs)
- [crates/polars-core/src/chunked_array/ops/append.rs](crates/polars-core/src/chunked_array/ops/append.rs)
- [crates/polars-core/src/chunked_array/ops/apply.rs](crates/polars-core/src/chunked_array/ops/apply.rs)
- [crates/polars-core/src/chunked_array/ops/arity.rs](crates/polars-core/src/chunked_array/ops/arity.rs)
- [crates/polars-core/src/chunked_array/ops/chunkops.rs](crates/polars-core/src/chunked_array/ops/chunkops.rs)
- [crates/polars-core/src/chunked_array/ops/downcast.rs](crates/polars-core/src/chunked_array/ops/downcast.rs)
- [crates/polars-core/src/chunked_array/ops/full.rs](crates/polars-core/src/chunked_array/ops/full.rs)
- [crates/polars-core/src/chunked_array/ops/nesting_utils.rs](crates/polars-core/src/chunked_array/ops/nesting_utils.rs)
- [crates/polars-core/src/chunked_array/struct_/mod.rs](crates/polars-core/src/chunked_array/struct_/mod.rs)
- [crates/polars-core/src/datatypes/dtype.rs](crates/polars-core/src/datatypes/dtype.rs)
- [crates/polars-core/src/datatypes/field.rs](crates/polars-core/src/datatypes/field.rs)
- [crates/polars-core/src/datatypes/mod.rs](crates/polars-core/src/datatypes/mod.rs)
- [crates/polars-core/src/frame/column/mod.rs](crates/polars-core/src/frame/column/mod.rs)
- [crates/polars-core/src/frame/mod.rs](crates/polars-core/src/frame/mod.rs)
- [crates/polars-core/src/series/from.rs](crates/polars-core/src/series/from.rs)
- [crates/polars-core/src/series/implementations/map.rs](crates/polars-core/src/series/implementations/map.rs)
- [crates/polars-core/src/series/mod.rs](crates/polars-core/src/series/mod.rs)
- [crates/polars-core/src/series/ops/canonicalize_maps.rs](crates/polars-core/src/series/ops/canonicalize_maps.rs)
- [crates/polars-core/src/utils/mod.rs](crates/polars-core/src/utils/mod.rs)
- [crates/polars-core/src/utils/series.rs](crates/polars-core/src/utils/series.rs)
- [crates/polars-expr/src/expressions/eval.rs](crates/polars-expr/src/expressions/eval.rs)
- [crates/polars-ops/src/series/ops/rank.rs](crates/polars-ops/src/series/ops/rank.rs)
- [py-polars/src/polars/convert/general.py](py-polars/src/polars/convert/general.py)
- [py-polars/tests/unit/constructors/test_constructors.py](py-polars/tests/unit/constructors/test_constructors.py)
- [py-polars/tests/unit/datatypes/test_array.py](py-polars/tests/unit/datatypes/test_array.py)
- [py-polars/tests/unit/interop/test_interop.py](py-polars/tests/unit/interop/test_interop.py)
- [py-polars/tests/unit/operations/namespaces/list/test_eval.py](py-polars/tests/unit/operations/namespaces/list/test_eval.py)

</details>



This page documents the foundational data structures of Polars: `DataFrame`, `Series`, `ChunkedArray`, `Column`, `LazyFrame`, and `Expr`. These structures define how data is represented, stored in memory, and transformed in both eager and lazy execution workflows. 

For detailed information, see the child pages:
- For DataFrame, Series, Column, AnyValue, and ChunkedArray implementations, see [DataFrame and Series](#2.1).
- For the Expression DSL and namespace accessors, see [Expressions](#2.2).
- For lazy evaluation and query planning, see [LazyFrame](#2.3).

---

## 2.1. DataFrame and Series

The eager execution model revolves around `DataFrame` (a tabular collection of columns) and `Series` (a single columnar array). In the Rust core, a `DataFrame` manages columns via a `Vec<Column>` [crates/polars-core/src/frame/mod.rs:89-91](), where each `Column` can be backed either by a materialized `Series` or a repeated `ScalarColumn` [crates/polars-core/src/frame/column/mod.rs:42-45]().

A `Series` wraps an `Arc<dyn SeriesTrait>` [crates/polars-core/src/series/mod.rs:149-151]() which dispatches operations to typed `ChunkedArray<T>` instances [crates/polars-core/src/chunked_array/mod.rs:139-148](). `ChunkedArray<T>` uses Apache Arrow memory layouts (`Vec<ArrayRef>`) [crates/polars-core/src/chunked_array/mod.rs:140-141]() to support zero-copy slicing and chunked appends without full-array reallocations [crates/polars-core/src/chunked_array/mod.rs:115-120]().

Title: "DataFrame to ChunkedArray Code Entity Architecture"
```mermaid
graph TB
    subsimilar["Natural Language Space"]
    subcode["Code Entity Space"]

    subgraph "Code Entity Space"
        DataFrame["DataFrame<br/>crates/polars-core/src/frame/mod.rs"]
        Column["Column<br/>crates/polars-core/src/frame/column/mod.rs"]
        Series["Series<br/>crates/polars-core/src/series/mod.rs"]
        ChunkedArray["ChunkedArray<T><br/>crates/polars-core/src/chunked_array/mod.rs"]
        ArrayRef["ArrayRef<br/>polars_arrow::array::Array"]
    end

    DataFrame -->|"columns: Vec<Column>"| Column
    Column -->|"Series(SeriesColumn)"| Series
    Series -->|"Arc<dyn SeriesTrait>"| ChunkedArray
    ChunkedArray -->|"chunks: Vec<ArrayRef>"| ArrayRef
```

For detailed APIs, construction methods, interop conversions, and internal validities, see [DataFrame and Series](#2.1).

Sources: [crates/polars-core/src/frame/mod.rs:87-111](), [crates/polars-core/src/frame/column/mod.rs:42-45](), [crates/polars-core/src/series/mod.rs:149-151](), [crates/polars-core/src/chunked_array/mod.rs:139-148]()

---

## 2.2. Expressions

Transformations in Polars are expressed using the Expression Domain Specific Language (`Expr`). Expressions represent computations as abstract syntax trees rather than executing immediately against concrete buffers.

Expressions support rich chaining, method calls, and specialized namespace accessors (such as `.str`, `.dt`, and `.list`) to manipulate data elements column-wise or row-wise. They are parsed and optimized by the query engine before evaluation.

Title: "Expression DSL to Physical Evaluation Flow"
```mermaid
graph TB
    subgraph "Code Entity Space"
        Expr["Expr<br/>polars-plan"]
        AExpr["AExpr (Arena Expr)<br/>polars-plan"]
        IR["DslPlan / IR<br/>polars-plan"]
        PhysNode["PhysNode<br/>polars-compute"]
    end

    Expr -->|"lowering"| AExpr
    AExpr -->|"query planning"| IR
    IR -->|"physical planning"| PhysNode
```

For details on expression construction, methods, and namespace accessors, see [Expressions](#2.2).

Sources: [crates/polars-plan/src/dsl/mod.rs:2-10]()

---

## 2.3. LazyFrame

A `LazyFrame` provides deferred execution for query workflows. Instead of performing computations immediately upon invocation, operations build a logical query plan consisting of nodes like projections, filters, and joins. 

This deferred model allows the optimizer to execute passes such as predicate pushdown, projection pushdown, and common subplan elimination before allocating memory or scanning files.

For details on lazy execution, optimizations, and the relationship between `DslPlan` and `IR`, see [LazyFrame](#2.3).

Sources: [crates/polars-plan/src/dsl/mod.rs:2-10]()

---

# Page: DataFrame and Series

# DataFrame and Series

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/polars-compute/src/find_validity_mismatch.rs](crates/polars-compute/src/find_validity_mismatch.rs)
- [crates/polars-compute/src/propagate_nulls.rs](crates/polars-compute/src/propagate_nulls.rs)
- [crates/polars-core/src/chunked_array/array/mod.rs](crates/polars-core/src/chunked_array/array/mod.rs)
- [crates/polars-core/src/chunked_array/list/mod.rs](crates/polars-core/src/chunked_array/list/mod.rs)
- [crates/polars-core/src/chunked_array/ops/nesting_utils.rs](crates/polars-core/src/chunked_array/ops/nesting_utils.rs)
- [crates/polars-core/src/chunked_array/struct_/mod.rs](crates/polars-core/src/chunked_array/struct_/mod.rs)
- [crates/polars-core/src/datatypes/any_value.rs](crates/polars-core/src/datatypes/any_value.rs)
- [crates/polars-core/src/datatypes/dtype.rs](crates/polars-core/src/datatypes/dtype.rs)
- [crates/polars-core/src/datatypes/field.rs](crates/polars-core/src/datatypes/field.rs)
- [crates/polars-core/src/frame/column/mod.rs](crates/polars-core/src/frame/column/mod.rs)
- [crates/polars-core/src/frame/mod.rs](crates/polars-core/src/frame/mod.rs)
- [crates/polars-core/src/scalar/mod.rs](crates/polars-core/src/scalar/mod.rs)
- [crates/polars-core/src/series/any_value.rs](crates/polars-core/src/series/any_value.rs)
- [crates/polars-core/src/series/from.rs](crates/polars-core/src/series/from.rs)
- [crates/polars-core/src/series/implementations/map.rs](crates/polars-core/src/series/implementations/map.rs)
- [crates/polars-core/src/series/mod.rs](crates/polars-core/src/series/mod.rs)
- [crates/polars-core/src/series/ops/canonicalize_maps.rs](crates/polars-core/src/series/ops/canonicalize_maps.rs)
- [crates/polars-core/src/series/ops/extend.rs](crates/polars-core/src/series/ops/extend.rs)
- [crates/polars-core/src/utils/series.rs](crates/polars-core/src/utils/series.rs)
- [crates/polars-ops/src/series/ops/log.rs](crates/polars-ops/src/series/ops/log.rs)
- [py-polars/src/polars/_utils/construction/dataframe.py](py-polars/src/polars/_utils/construction/dataframe.py)
- [py-polars/src/polars/_utils/construction/series.py](py-polars/src/polars/_utils/construction/series.py)
- [py-polars/src/polars/_utils/construction/utils.py](py-polars/src/polars/_utils/construction/utils.py)
- [py-polars/src/polars/_utils/deprecation.py](py-polars/src/polars/_utils/deprecation.py)
- [py-polars/src/polars/_utils/unstable.py](py-polars/src/polars/_utils/unstable.py)
- [py-polars/src/polars/_utils/various.py](py-polars/src/polars/_utils/various.py)
- [py-polars/src/polars/catalog/unity/client.py](py-polars/src/polars/catalog/unity/client.py)
- [py-polars/src/polars/convert/general.py](py-polars/src/polars/convert/general.py)
- [py-polars/src/polars/datatypes/constructor.py](py-polars/src/polars/datatypes/constructor.py)
- [py-polars/tests/unit/constructors/test_any_value_fallbacks.py](py-polars/tests/unit/constructors/test_any_value_fallbacks.py)
- [py-polars/tests/unit/constructors/test_constructors.py](py-polars/tests/unit/constructors/test_constructors.py)
- [py-polars/tests/unit/constructors/test_dataframe.py](py-polars/tests/unit/constructors/test_dataframe.py)
- [py-polars/tests/unit/constructors/test_series.py](py-polars/tests/unit/constructors/test_series.py)
- [py-polars/tests/unit/dataframe/test_df.py](py-polars/tests/unit/dataframe/test_df.py)
- [py-polars/tests/unit/datatypes/test_array.py](py-polars/tests/unit/datatypes/test_array.py)
- [py-polars/tests/unit/datatypes/test_temporal.py](py-polars/tests/unit/datatypes/test_temporal.py)
- [py-polars/tests/unit/expr/test_exprs.py](py-polars/tests/unit/expr/test_exprs.py)
- [py-polars/tests/unit/interop/numpy/__init__.py](py-polars/tests/unit/interop/numpy/__init__.py)
- [py-polars/tests/unit/interop/numpy/test_from_numpy_df.py](py-polars/tests/unit/interop/numpy/test_from_numpy_df.py)
- [py-polars/tests/unit/interop/numpy/test_from_numpy_series.py](py-polars/tests/unit/interop/numpy/test_from_numpy_series.py)
- [py-polars/tests/unit/interop/test_interop.py](py-polars/tests/unit/interop/test_interop.py)
- [py-polars/tests/unit/lazyframe/test_lazyframe.py](py-polars/tests/unit/lazyframe/test_lazyframe.py)
- [py-polars/tests/unit/series/test_series.py](py-polars/tests/unit/series/test_series.py)

</details>



## Purpose and Scope

This document describes the **DataFrame**, **Series**, **Column**, and **AnyValue** data structures, which form the foundation of Polars' in-memory data model. A Series represents a single typed columnar structure, a Column can represent either a Series or a repeated Scalar, and a DataFrame represents a two-dimensional table composed of multiple columns. This page details their construction, internal representation, conversion APIs, and ChunkedArray internals.

For lazy evaluation over these structures, see [LazyFrame](2.3). For the expression DSL used to manipulate them, see [Expressions](2.2).

---

## Core Concepts

### Definitions

- **`Series`**: A type-agnostic columnar data structure backed by a typed `ChunkedArray<T>` wrapped inside an `Arc<dyn SeriesTrait>` [crates/polars-core/src/series/mod.rs:149-151](). It has a name (`PlSmallStr`) [crates/polars-core/src/series/mod.rs:178-179](), a logical `DataType`, and one or more Arrow chunks (`ArrayRef`) [crates/polars-core/src/series/mod.rs:215-217]().
- **`Column`**: A column within a `DataFrame`, represented as an enum with variants `Column::Series(SeriesColumn)` and `Column::Scalar(ScalarColumn)` [crates/polars-core/src/frame/column/mod.rs:42-45](). It can be lazily materialized to a `Series` [crates/polars-core/src/frame/column/mod.rs:105-110]().
- **`DataFrame`**: A two-dimensional table structure composed of a vector of `Column` objects [crates/polars-core/src/frame/mod.rs:25-30](), ensuring uniform height across all columns [crates/polars-core/src/frame/mod.rs:165-166]() and maintaining a cached schema.
- **`AnyValue`**: A zero-copy (where possible) enum representing a single scalar value within Polars [crates/polars-core/src/datatypes/any_value.rs:34-120](), used for row access, python interop, and scalar evaluations.

Sources: [crates/polars-core/src/series/mod.rs:149-151](), [crates/polars-core/src/frame/column/mod.rs:42-45](), [crates/polars-core/src/datatypes/any_value.rs:34-120]()

### Structure Hierarchy Diagram

```mermaid
graph TB
    DataFrame["DataFrame"]
    VecCol["Vec&lt;Column&gt;"]
    ColSeries["Column::Series(SeriesColumn)"]
    ColScalar["Column::Scalar(ScalarColumn)"]
    Series["Series (Arc&lt;dyn SeriesTrait&gt;)"]
    ChunkedArray["ChunkedArray&lt;T&gt;"]
    ArrayRef["Vec&lt;ArrayRef&gt; (Arrow Chunks)"]

    DataFrame -->|"contains"| VecCol
    VecCol -->|"items"| ColSeries
    VecCol -->|"items"| ColScalar
    ColSeries -->|"materializes"| Series
    ColScalar -->|"materializes"| Series
    Series -->|"wraps"| ChunkedArray
    ChunkedArray -->|"contains"| ArrayRef

    style DataFrame stroke-width:2px
    style Series stroke-width:2px
    style ChunkedArray stroke-dasharray: 5 5
```

Sources: [crates/polars-core/src/frame/mod.rs:25-30](), [crates/polars-core/src/frame/column/mod.rs:42-45](), [crates/polars-core/src/series/mod.rs:149-151]()

---

## Construction and Conversions

### Series Construction API

Series can be created from raw buffers, iterators, Arrow arrays, or slices of `AnyValue` [crates/polars-core/src/series/any_value.rs:13-26]():
- `Series::from_any_values`: Infers the data type from the first non-null value (strict) or computes a common supertype (non-strict) [crates/polars-core/src/series/any_value.rs:41-87]().
- `Series::from_any_values_and_dtype`: Constructs a Series enforcing a specific `DataType` [crates/polars-core/src/series/any_value.rs:94-103]().
- `Series::new_empty`: Instantiates a zero-length Series of a given `DataType` [crates/polars-core/src/series/mod.rs:174-176]().
- `Series::full_null`: Instantiates a Series filled with nulls of a specified length [crates/polars-core/src/series/mod.rs:175-175]().

Sources: [crates/polars-core/src/series/any_value.rs:41-103](), [crates/polars-core/src/series/mod.rs:174-176]()

### DataFrame Construction API

- `DataFrame::_new_unchecked_impl`: Low-level constructor taking a height and `Vec<Column>` [crates/polars-core/src/frame/mod.rs:165-166]().
- `DataFrame::full_null`: Creates a full-null DataFrame matching a given `Schema` and height [crates/polars-core/src/frame/mod.rs:169-176]().
- `DataFrame::new_from_index`: Clones or repeats index entries to construct a new DataFrame [crates/polars-core/src/frame/mod.rs:163-167]().

Sources: [crates/polars-core/src/frame/mod.rs:163-176]()

### Construction Flow and Code Entity Mapping

```mermaid
graph LR
    subgraph "Python API Space"
        PyDataFrame["pl.DataFrame(...)"]
        PySeries["pl.Series(...)"]
    end

    subgraph "Rust FFI & Core Space"
        IterableToPyDF["iterable_to_pydf"]
        AnyValues["Series::from_any_values"]
        UncheckedImpl["DataFrame::_new_unchecked_impl"]
        ColumnEnum["Column::Series / Column::Scalar"]
    end

    PyDataFrame --> IterableToPyDF
    PySeries --> AnyValues
    AnyValues --> ColumnEnum
    ColumnEnum --> UncheckedImpl
    IterableToPyDF --> UncheckedImpl
```

Sources: [py-polars/src/polars/_utils/construction/dataframe.py](), [crates/polars-core/src/series/any_value.rs:41-45](), [crates/polars-core/src/frame/mod.rs:165-166]()

---

## Internal Data Model and ChunkedArray Internals

### ChunkedArray Internals

The core computational workhorse is `ChunkedArray<T>`, which holds a collection of Arrow arrays [crates/polars-core/src/chunked_array/mod.rs:138-147]():
- `field`: An `Arc<Field>` storing the column name and logical `DataType`.
- `chunks`: A `Vec<ArrayRef>` enabling append operations to be $O(1)$ (zero-copy append of an Arrow chunk).
- `length`: Cached total number of rows.
- `null_count`: Cached total null count.

When too many chunks accumulate due to repeated appends or filtering, calling `.rechunk()` consolidates the `Vec<ArrayRef>` into a single contiguous Arrow array via memory allocation and copy, accelerating subsequent vectorized compute kernels and SIMD operations.

Sources: [crates/polars-core/src/chunked_array/mod.rs:112-147]()

### Column Internals (`SeriesColumn` vs `ScalarColumn`)

A `Column` can represent materialized data or an implicit broadcasted scalar:
- `Column::Series(SeriesColumn)`: Backed by a full `Series` [crates/polars-core/src/frame/column/mod.rs:43]().
- `Column::Scalar(ScalarColumn)`: Backed by a single `Scalar` value repeated over a virtual length, preventing unnecessary memory allocation for scalar additions or constant columns [crates/polars-core/src/frame/column/mod.rs:38-44]().

Sources: [crates/polars-core/src/frame/column/mod.rs:30-45]()

---

## Type System and Operations

### Supported Logical Data Types

Polars uses a rich `DataType` enum covering primitive, temporal, nested, and specialized types [crates/polars-core/src/datatypes/dtype.rs:93-151]():

| Category | Representative Variants |
| :--- | :--- |
| **Primitives** | `Boolean`, `Int8`–`Int128`, `UInt8`–`UInt128`, `Float32`, `Float64` [crates/polars-core/src/datatypes/dtype.rs:94-107]() |
| **Strings & Binary** | `String`, `Binary`, `BinaryOffset` [crates/polars-core/src/datatypes/dtype.rs:114-116]() |
| **Temporal** | `Date`, `Datetime(TimeUnit, Option<TimeZone>)`, `Time`, `Duration(TimeUnit)` [crates/polars-core/src/datatypes/dtype.rs:118-126]() |
| **Nested** | `List(Box<DataType>)`, `Array(Box<DataType>, usize)`, `Struct(Vec<Field>)` [crates/polars-core/src/datatypes/dtype.rs:127-143]() |
| **Categorical** | `Categorical`, `Enum` [crates/polars-core/src/datatypes/dtype.rs:137-141]() |

Sources: [crates/polars-core/src/datatypes/dtype.rs:93-151]()

### Core Methods and Operations

- **Casting**: Series and DataFrames support `.cast(dtype, strict=...)`. In strict mode, unsupported conversions fail; otherwise, invalid casts result in nulls [crates/polars-core/src/series/mod.rs:46-50]().
- **Parallel Execution**: DataFrame methods like `try_apply_columns_par` and `apply_columns_par` leverage Rayon thread pools (`RAYON`) for thread-safe parallel processing across columns [crates/polars-core/src/frame/mod.rs:131-151]().
- **Estimated Size**: `DataFrame::estimated_size()` aggregates heap memory usage across all backing column buffers [crates/polars-core/src/frame/mod.rs:105-107]().

Sources: [crates/polars-core/src/frame/mod.rs:105-151](), [crates/polars-core/src/series/mod.rs:46-50]()

---

# Page: Expressions

# Expressions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/polars-expr/src/dispatch/misc.rs](crates/polars-expr/src/dispatch/misc.rs)
- [crates/polars-expr/src/dispatch/mod.rs](crates/polars-expr/src/dispatch/mod.rs)
- [crates/polars-plan/src/dsl/expr/mod.rs](crates/polars-plan/src/dsl/expr/mod.rs)
- [crates/polars-plan/src/dsl/format.rs](crates/polars-plan/src/dsl/format.rs)
- [crates/polars-plan/src/dsl/function_expr/mod.rs](crates/polars-plan/src/dsl/function_expr/mod.rs)
- [crates/polars-plan/src/dsl/mod.rs](crates/polars-plan/src/dsl/mod.rs)
- [crates/polars-plan/src/plans/aexpr/function_expr/mod.rs](crates/polars-plan/src/plans/aexpr/function_expr/mod.rs)
- [crates/polars-plan/src/plans/aexpr/function_expr/schema.rs](crates/polars-plan/src/plans/aexpr/function_expr/schema.rs)
- [crates/polars-plan/src/plans/conversion/dsl_to_ir/expr_expansion.rs](crates/polars-plan/src/plans/conversion/dsl_to_ir/expr_expansion.rs)
- [crates/polars-plan/src/plans/conversion/dsl_to_ir/expr_to_ir.rs](crates/polars-plan/src/plans/conversion/dsl_to_ir/expr_to_ir.rs)
- [crates/polars-plan/src/plans/conversion/dsl_to_ir/functions.rs](crates/polars-plan/src/plans/conversion/dsl_to_ir/functions.rs)
- [crates/polars-plan/src/plans/conversion/ir_to_dsl.rs](crates/polars-plan/src/plans/conversion/ir_to_dsl.rs)
- [crates/polars-plan/src/plans/iterator.rs](crates/polars-plan/src/plans/iterator.rs)
- [crates/polars-plan/src/plans/visitor/expr.rs](crates/polars-plan/src/plans/visitor/expr.rs)
- [crates/polars-python/src/expr/general.rs](crates/polars-python/src/expr/general.rs)
- [crates/polars-python/src/lazyframe/visitor/expr_nodes.rs](crates/polars-python/src/lazyframe/visitor/expr_nodes.rs)

</details>



Expressions are the foundational building blocks of Polars' DataFrame and LazyFrame APIs, providing a declarative Domain-Specific Language (DSL) for data transformations and computations. An expression represents an operation or series of operations to be applied to columns or data, without immediately executing them.

This page covers the Expression DSL (`Expr`), its operations, namespace accessors (`.str`, `.dt`, `.list`, etc.), and how expressions are constructed, converted, and evaluated.

## Expression Core Type

The `Expr` enum represents the primary expression type in the Polars DSL. It is defined in Rust and exposed to Python through PyO3 bindings.

Title: "Expression DSL to IR Arena Architecture"
```mermaid
graph TB
    subgraph "Natural Language Space"
        UserExpr["User Expression DSL<br/>pl.col('a') + pl.lit(1)"]
    end

    subgraph "Code Entity Space"
        ExprEnum["Expr Enum<br/>crates/polars-plan/src/dsl/expr/mod.rs"]
        Context["ExprToIRContext<br/>crates/polars-plan/src/plans/conversion/dsl_to_ir/expr_to_ir.rs"]
        Arena["Arena<AExpr><br/>crates/polars-utils/src/arena.rs"]
        AExprEnum["AExpr Enum<br/>crates/polars-plan/src/plans/aexpr/mod.rs"]
    end

    UserExpr -->|Constructs| ExprEnum
    ExprEnum -->|Processed by| Context
    Context -->|Allocates nodes in| Arena
    Arena -->|Stores nodes as| AExprEnum
```
Sources: [crates/polars-plan/src/dsl/expr/mod.rs:58-193](), [crates/polars-plan/src/plans/conversion/dsl_to_ir/expr_to_ir.rs:51-116]()

### Basic Expression Construction

Expressions are typically created using factory functions and then chained with methods:

| Factory Function | Purpose | Code Entity |
|-----------------|---------|---------------|
| `pl.col(name)` | Reference a column | `Expr::Column` |
| `pl.lit(value)` | Create literal value | `Expr::Literal` |
| `pl.element()` | Reference element in `eval` context | `Expr::Element` |
| `pl.len()` | Count rows | `Expr::Len` |

Sources: [crates/polars-plan/src/dsl/expr/mod.rs:67-193](), [crates/polars-plan/src/dsl/mod.rs:93-93]()

## Expression Operations

### Comparison and Logical Operations

Comparison methods in the DSL map directly to `Operator` variants used in `BinaryExpr`.

Title: "Logical and Comparison DSL Mapping"
```mermaid
graph LR
    subgraph "Comparison Methods"
        eq["Expr::eq()<br/>crates/polars-plan/src/dsl/mod.rs"]
        neq["Expr::neq()<br/>crates/polars-plan/src/dsl/mod.rs"]
        lt["Expr::lt()<br/>crates/polars-plan/src/dsl/mod.rs"]
        gt["Expr::gt()<br/>crates/polars-plan/src/dsl/mod.rs"]
    end
    
    subgraph "Binary Operators"
        OpEq["Operator::Eq"]
        OpNotEq["Operator::NotEq"]
        OpLt["Operator::Lt"]
        OpGt["Operator::Gt"]
    end
    
    eq --> OpEq
    neq --> OpNotEq
    lt --> OpLt
    gt --> OpGt
```
Sources: [crates/polars-plan/src/dsl/mod.rs:98-137](), [crates/polars-plan/src/dsl/expr/mod.rs:77-81]()

### Aggregation Operations

Aggregation expressions are represented by the `AggExpr` enum. These are specialized expressions that reduce a column to a single value within a group or context.

| Method | AggExpr Variant | Description |
|--------|----------------|-------------|
| `count()` | `AggExpr::Count` | Count values (optionally including nulls) |
| `sum()` | `AggExpr::Sum` | Sum of values |
| `mean()` | `AggExpr::Mean` | Average value |
| `min()` / `max()` | `AggExpr::Min` / `AggExpr::Max` | Minimum/maximum value |
| `first()` / `last()` | `AggExpr::First` / `AggExpr::Last` | First/last value in group |
| `n_unique()` | `AggExpr::NUnique` | Count unique values |
| `quantile()` | `AggExpr::Quantile` | Quantile value |
| `implode()` | `AggExpr::Implode` | Collect group into list |

Sources: [crates/polars-plan/src/dsl/expr/mod.rs:24-56](), [crates/polars-plan/src/dsl/mod.rs:175-216]()

### Transformation Operations

Title: "Transformation DSL Entities"
```mermaid
graph TB
    subgraph "Transformations"
        alias["Expr::alias()<br/>crates/polars-plan/src/dsl/mod.rs"]
        cast["Expr::Cast<br/>crates/polars-plan/src/dsl/expr/mod.rs"]
        slice["Expr::slice()<br/>crates/polars-plan/src/dsl/mod.rs"]
        explode["Expr::explode()<br/>crates/polars-plan/src/dsl/mod.rs"]
    end
```
Sources: [crates/polars-plan/src/dsl/mod.rs:145-234](), [crates/polars-plan/src/dsl/expr/mod.rs:82-86]()

## Namespace Accessors

Namespace accessors provide domain-specific operations. These are implemented via the `FunctionExpr` and `IRFunctionExpr` enums, which contain sub-enums for different namespaces.

Title: "Namespace Function Bridge to Execution"
```mermaid
graph TB
    subgraph "Natural Language Space"
        PyAccessor["Python .str.contains()<br/>crates/polars-python/src/lazyframe/visitor/expr_nodes.rs"]
    end

    subgraph "Code Entity Space"
        DSLFunc["FunctionExpr::StringExpr<br/>crates/polars-plan/src/dsl/function_expr/mod.rs"]
        IRFunc["IRFunctionExpr::StringExpr<br/>crates/polars-plan/src/plans/aexpr/function_expr/mod.rs"]
        UdfDisp["function_expr_to_udf()<br/>crates/polars-expr/src/dispatch/mod.rs"]
    end

    PyAccessor --> DSLFunc
    DSLFunc --> IRFunc
    IRFunc --> UdfDisp
```
Sources: [crates/polars-plan/src/dsl/function_expr/mod.rs:89-109](), [crates/polars-plan/src/plans/aexpr/function_expr/mod.rs:102-122](), [crates/polars-expr/src/dispatch/mod.rs:141-163]()

### Namespace Details

| Namespace | Accessor | Key Methods | Source |
|-----------|----------|-------------|--------|
| **String** | `.str` | `contains`, `replace`, `split`, `to_lowercase` | [crates/polars-plan/src/dsl/function_expr/strings.rs]() |
| **Temporal** | `.dt` | `year`, `month`, `day`, `hour`, `truncate` | [crates/polars-plan/src/dsl/function_expr/datetime.rs]() |
| **List** | `.list` | `get`, `lengths`, `sum`, `contains`, `join` | [crates/polars-plan/src/dsl/function_expr/list.rs]() |
| **Struct** | `.struct` | `field_by_name`, `rename_fields`, `unnest` | [crates/polars-plan/src/dsl/function_expr/struct_.rs]() |
| **Array** | `.arr` | `get`, `sum`, `min`, `max` | [crates/polars-plan/src/dsl/function_expr/array.rs]() |

Sources: [crates/polars-plan/src/dsl/function_expr/mod.rs:41-83]()

## Expression Internal Representation (IR)

When an `Expr` is ready for planning, it is converted into an `AExpr` (Arena Expression) via `to_aexpr_impl`. Conversely, `node_to_expr` reconstructs an `Expr` from an arena node.

### AExpr Variants and Conversion
The `AExpr` enum mirrors `Expr` but uses `Node` handles into an arena allocator, enabling high-performance traversals, type checking (`AExpr::to_field_impl`), and query optimizations.

Sources: [crates/polars-plan/src/plans/conversion/dsl_to_ir/expr_to_ir.rs:118-208](), [crates/polars-plan/src/plans/conversion/ir_to_dsl.rs:6-40]()

### Expression Schema Inference
Types are inferred and coerced during conversion using schema mapping utilities like `FieldsMapper` and `try_get_supertype`.

Sources: [crates/polars-plan/src/plans/aexpr/function_expr/schema.rs:15-53](), [crates/polars-plan/src/plans/conversion/dsl_to_ir/functions.rs:16-23]()

## Expression Expansion

Polars supports wildcard (`*`), regex (`^...$`), and selector expansion during plan creation.

1. **Context Initialization**: `ExprToIRContext` sets up column checks and scope.
2. **Expansion Logic**: Expressions involving selectors or wildcards are expanded into concrete column references against the input schema.

Sources: [crates/polars-plan/src/plans/conversion/dsl_to_ir/expr_to_ir.rs:51-116]()

---

# Page: LazyFrame

# LazyFrame

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/polars-lazy/src/frame/mod.rs](crates/polars-lazy/src/frame/mod.rs)
- [crates/polars-plan/dsl-schema-hashes.json](crates/polars-plan/dsl-schema-hashes.json)
- [crates/polars-plan/src/dsl/builder_dsl.rs](crates/polars-plan/src/dsl/builder_dsl.rs)
- [crates/polars-plan/src/dsl/join.rs](crates/polars-plan/src/dsl/join.rs)
- [crates/polars-plan/src/dsl/plan.rs](crates/polars-plan/src/dsl/plan.rs)
- [crates/polars-plan/src/dsl/serializable_plan.rs](crates/polars-plan/src/dsl/serializable_plan.rs)
- [crates/polars-plan/src/plans/conversion/dsl_to_ir/mod.rs](crates/polars-plan/src/plans/conversion/dsl_to_ir/mod.rs)
- [crates/polars-python/src/conversion/mod.rs](crates/polars-python/src/conversion/mod.rs)
- [crates/polars-python/src/lazyframe/general.rs](crates/polars-python/src/lazyframe/general.rs)
- [py-polars/src/polars/_plr.pyi](py-polars/src/polars/_plr.pyi)
- [py-polars/src/polars/_typing.py](py-polars/src/polars/_typing.py)
- [py-polars/src/polars/dataframe/frame.py](py-polars/src/polars/dataframe/frame.py)
- [py-polars/src/polars/expr/expr.py](py-polars/src/polars/expr/expr.py)
- [py-polars/src/polars/functions/lazy.py](py-polars/src/polars/functions/lazy.py)
- [py-polars/src/polars/lazyframe/frame.py](py-polars/src/polars/lazyframe/frame.py)
- [py-polars/src/polars/series/series.py](py-polars/src/polars/series/series.py)
- [py-polars/tests/unit/operations/test_drop.py](py-polars/tests/unit/operations/test_drop.py)

</details>



**Purpose**: This document describes `LazyFrame`, Polars' lazy evaluation API that defers query execution to enable whole-query optimization. It covers `LazyFrame` creation, the relationship between `DslPlan` and `IR`, optimization flags, and the execution flow from DSL to physical evaluation.

**Scope**: For information about eager `DataFrame` operations, see [DataFrame and Series](2.1). For details about the expression DSL, see [Expressions](2.2). For query planning internals, see [Query Planning and Optimization](5.1).

---

## Overview

`LazyFrame` is an abstraction over a logical plan. Instead of executing operations immediately, methods on this struct incrementally modify a `DslPlan` until the user requests output via `collect()` or `sink_*()` [crates/polars-lazy/src/frame/mod.rs:64-74](). This approach enables whole-query optimizations like predicate pushdown, projection pushdown, and common subexpression elimination (CSE) [crates/polars-lazy/src/frame/mod.rs:115-193]().

### LazyFrame Structure
The `LazyFrame` struct consists of three primary components:
1. **`logical_plan`**: A `DslPlan` representing the high-level user operations [crates/polars-lazy/src/frame/mod.rs:71]().
2. **`opt_state`**: A bitmask of `OptFlags` defining which optimizations are enabled (e.g., `PROJECTION_PUSHDOWN`, `PREDICATE_PUSHDOWN`) [crates/polars-lazy/src/frame/mod.rs:72]().
3. **`cached_arena`**: An optional cache for reuse of query plans [crates/polars-lazy/src/frame/mod.rs:73]().

```mermaid
graph TD
    subgraph "LazyFrameEntity"
        LF["LazyFrame"]
        LF --> DP["DslPlan"]
        LF --> OF["OptFlags"]
    end

    subgraph "DataFlow"
        DF["DataFrame"] -->|"lazy()"| LF
        SCAN["Scan"] --> LF
        LF -->|"collect()"| ALP["IR"]
        ALP -->|"PhysicalPlan"| OUT["DataFrame"]
    end
```
**Diagram: LazyFrame Entity and Data Flow**

Sources: [crates/polars-lazy/src/frame/mod.rs:64-74](), [crates/polars-lazy/src/frame/mod.rs:42-56]()

---

## Creation and Entry Points

### From Eager DataFrames
Any eager `DataFrame` can be converted to a `LazyFrame` using the `.lazy()` method. This creates a `DslPlan::DataFrameScan` node [crates/polars-lazy/src/frame/mod.rs:46-56]().

### From Scan Operations
Scans create a `LazyFrame` by referencing data sources without loading them into memory. These sources are managed via the `ScanSources` abstraction [crates/polars-plan/src/dsl/plan.rs:47-56]().
- **CSV**: Managed via `LazyCsvReader` [crates/polars-lazy/src/frame/mod.rs:15-16]()
- **Parquet**: Managed via `LazyParquetReader` [crates/polars-lazy/src/frame/mod.rs:22-23]()
- **NDJSON**: Managed via `LazyJsonLineReader` [crates/polars-lazy/src/frame/mod.rs:20-21]()

In the Python API, these are exposed via `PyLazyFrame` static methods like `new_from_csv` and `new_from_ndjson` [crates/polars-python/src/lazyframe/general.rs:94-160]().

Sources: [crates/polars-lazy/src/frame/mod.rs:42-56](), [crates/polars-python/src/lazyframe/general.rs:94-160](), [crates/polars-plan/src/dsl/plan.rs:47-56]()

---

## The Query Plan Pipeline: DSL to IR

Polars distinguishes between the high-level **DSL Plan** (`DslPlan`) and the Arena-based intermediate representation **IR** (`IR`).

### 1. DslPlan (Domain Specific Language)
The `DslPlan` is a recursive enum that tracks the sequence of methods called by the user (e.g., `Select`, `Filter`, `GroupBy`) [crates/polars-plan/src/dsl/plan.rs:32-196](). It references expressions via `Expr` [crates/polars-plan/src/dsl/plan.rs:37-41]().

### 2. IR (Intermediate Representation)
When `collect()` is invoked, the `DslPlan` is converted to an `IR` graph:
1. **Flattens recursion**: Moves expressions into an `Arena<AExpr>` and plan nodes into an `Arena<IR>` [crates/polars-plan/src/plans/conversion/dsl_to_ir/mod.rs:51-103]().
2. **Fetches Metadata**: Concurrently fetches file schemas and statistics [crates/polars-plan/src/plans/conversion/dsl_to_ir/mod.rs:114-178]().
3. **Applies Optimization**: Transforms the graph based on configured `OptFlags` [crates/polars-plan/src/plans/conversion/dsl_to_ir/mod.rs:51-67]().

```mermaid
graph LR
    subgraph "NaturalLanguageSpace"
        User["'Filter where A > 5'"]
    end

    subgraph "CodeEntitySpace"
        User -->|"pl.col('A') > 5"| E["Expr"]
        E -->|"lf.filter()"| DP["DslPlan::Filter"]
        DP -->|"to_alp()"| IRN["IR::Filter"]
        IRN -->|"ArenaIndex"| AE["AExpr"]
    end
    
    subgraph "Storage"
        AE --- ARENA["Arena<AExpr>"]
    end
```
**Diagram: Mapping User Intent to Code Entities**

Sources: [crates/polars-plan/src/plans/conversion/dsl_to_ir/mod.rs:51-103](), [crates/polars-plan/src/dsl/plan.rs:32-196]()

---

## Optimization Flags

`LazyFrame` allows fine-grained control over which optimizations are applied through the `OptFlags` bitmask [crates/polars-lazy/src/frame/mod.rs:115-210]().

| Flag | Function | Description |
| :--- | :--- | :--- |
| `PROJECTION_PUSHDOWN` | `with_projection_pushdown` | Only read columns that are actually used by downstream nodes. |
| `PREDICATE_PUSHDOWN` | `with_predicate_pushdown` | Move filters as close to the data source as possible. |
| `TYPE_COERCION` | `with_type_coercion` | Automatically insert explicit casts for compatible types. |
| `SIMPLIFY_EXPR` | `with_simplify_expr` | Simplify constant arithmetic and logic expressions. |
| `COMM_SUBPLAN_ELIM` | `with_comm_subplan_elim` | Identify and cache duplicate subplans (Common Subplan Elimination). |
| `SLICE_PUSHDOWN` | `with_slice_pushdown` | Push limit and slice operations down to scan sources. |

Sources: [crates/polars-lazy/src/frame/mod.rs:115-210](), [crates/polars-plan/src/frame/mod.rs:3]()

---

## Execution and Materialization

Execution is triggered by terminal operations.

### collect()
The `collect()` method materializes a `LazyFrame` into an eager `DataFrame`.
1. **Optimization**: Converts `DslPlan` to `IR` and runs optimization passes [crates/polars-lazy/src/frame/mod.rs:555-580]().
2. **Physical Planning**: Converts `IR` nodes to physical execution graphs via `create_physical_plan` [crates/polars-lazy/src/frame/mod.rs:38]().
3. **Engine Execution**: Runs the physical execution nodes using either the in-memory engine or streaming engine [crates/polars-lazy/src/frame/mod.rs:213-217]().

### sink_*()
Sink operations (e.g., `sink_parquet`, `sink_ipc`) bypass the creation of an in-memory `DataFrame` and stream results directly to disk or cloud storage [py-polars/src/polars/lazyframe/frame.py:106-112]().

| Method | Output | Memory Behavior |
| :--- | :--- | :--- |
| `collect()` | `DataFrame` | Materializes full result in RAM. |
| `sink_parquet()` | File on disk | Streams data in morsels; memory-efficient for large exports. |
| `fetch(n)` | `DataFrame` | Optimized for interactive inspection; limits scan row counts. |

Sources: [crates/polars-lazy/src/frame/mod.rs:38](), [crates/polars-lazy/src/frame/mod.rs:213-217](), [py-polars/src/polars/lazyframe/frame.py:106-112]()

---

## Python Interface

The Python `LazyFrame` class acts as a wrapper around the underlying Rust `PyLazyFrame` object [py-polars/src/polars/lazyframe/frame.py:117](). It exposes PyO3 bindings to interact with the `polars-lazy` core [py-polars/src/polars/lazyframe/frame.py:117]().

- **`PyLazyFrame`**: The PyO3 class exposed by the extension module [py-polars/src/polars/lazyframe/frame.py:117]().
- **`explain()`**: Returns a string representation of the logical or optimized query plan.
- **`profile()`**: Executes the query and returns performance timings for each physical operator node.

Sources: [py-polars/src/polars/lazyframe/frame.py:100-130](), [crates/polars-python/src/lazyframe/general.rs:85-110](), [py-polars/src/polars/_plr.pyi:1-110]()

---

# Page: Python-Rust Interface

# Python-Rust Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Cargo.lock](Cargo.lock)
- [Cargo.toml](Cargo.toml)
- [crates/polars-arrow/Cargo.toml](crates/polars-arrow/Cargo.toml)
- [crates/polars-io/Cargo.toml](crates/polars-io/Cargo.toml)
- [crates/polars-io/src/cloud/dns.rs](crates/polars-io/src/cloud/dns.rs)
- [crates/polars-python/src/c_api/mod.rs](crates/polars-python/src/c_api/mod.rs)
- [crates/polars-python/src/lib.rs](crates/polars-python/src/lib.rs)
- [crates/polars-time/Cargo.toml](crates/polars-time/Cargo.toml)
- [deny.toml](deny.toml)
- [py-polars/pyproject.toml](py-polars/pyproject.toml)
- [py-polars/requirements-dev.txt](py-polars/requirements-dev.txt)
- [py-polars/runtime/polars-runtime-32/Cargo.toml](py-polars/runtime/polars-runtime-32/Cargo.toml)
- [py-polars/runtime/polars-runtime-64/Cargo.toml](py-polars/runtime/polars-runtime-64/Cargo.toml)
- [py-polars/runtime/polars-runtime-compat/Cargo.toml](py-polars/runtime/polars-runtime-compat/Cargo.toml)
- [py-polars/runtime/template/Cargo.template.toml](py-polars/runtime/template/Cargo.template.toml)
- [py-polars/src/polars/_plr.py](py-polars/src/polars/_plr.py)

</details>



## Purpose and Scope

This page provides a high-level overview of the Python-Rust integration in Polars, explaining how the Python front-end interfaces with the high-performance Rust core engine. Polars relies on PyO3 to expose its data structures and execution engines to Python, while maintaining a modular runtime loading mechanism and an extensible plugin framework.

As this is a parent page, high-level concepts are summarized below. For deep technical implementation details, refer to the following child pages:
- For PyO3 bindings, wrappers (`PyDataFrame`, `PySeries`, `PyExpr`), data conversions, UDF dispatch, and Arrow/NumPy interop, see [PyO3 Bindings and FFI Layer](#3.1).
- For runtime variant compilation, CPU feature detection, Maturin build configuration, and wheel generation, see [Runtime Selection and Build System](#3.2).
- For the `pyo3-polars` plugin framework, expression derivation macros, function registration, and custom IO plugins, see [Plugin System (pyo3-polars)](#3.3).

Sources: [py-polars/src/polars/_plr.py:1-102](), [py-polars/pyproject.toml:1-50]()

---

## Architecture and Integration Overview

The Python-Rust interface bridges the Python process space with the compiled Rust core library (`crates/polars-python/`). At runtime, Polars dynamically loads a compiled extension module (`_polars_runtime`) that exposes core data structures and operators to Python wrapper classes [py-polars/src/polars/_plr.py:14-41]().

### System Architecture Diagram

Title: "PolarsPythonRustIntegrationArchitecture"
```mermaid
graph TB
    subgraph "PythonSpace [py-polars/src/polars/]"
        UserCode["UserPythonCode"]
        PyWrapper["PythonWrapperClasses<br/>polars.DataFrame<br/>polars.Series<br/>polars.Expr"]
        RuntimeLoader["_plr Module<br/>[py-polars/src/polars/_plr.py]"]
    end
    
    subgraph "PyO3ExtensionLayer [crates/polars-python/]"
        RuntimeModule["_polars_runtime Module<br/>[crates/polars-python/src/c_api/mod.rs]"]
        PyDataFrame["PyDataFrame<br/>[crates/polars-python/src/dataframe.rs]"]
        PySeries["PySeries<br/>[crates/polars-python/src/series.rs]"]
        PyExpr["PyExpr<br/>[crates/polars-python/src/expr/mod.rs]"]
    end
    
    subgraph "RustCoreLayer [crates/]"
        CoreDataFrame["DataFrame<br/>[crates/polars-core/]"]
        CoreSeries["Series<br/>[crates/polars-core/]"]
        CoreExpr["Expr<br/>[crates/polars-plan/]"]
    end
    
    UserCode --> PyWrapper
    PyWrapper --> RuntimeLoader
    RuntimeLoader --> RuntimeModule
    RuntimeModule --> PyDataFrame
    RuntimeModule --> PySeries
    RuntimeModule --> PyExpr
    PyDataFrame --> CoreDataFrame
    PySeries --> CoreSeries
    PyExpr --> CoreExpr
```

Sources: [py-polars/src/polars/_plr.py:1-102](), [crates/polars-python/src/c_api/mod.rs:108-125]()

---

## 3.1 PyO3 Bindings and FFI Layer

The PyO3 binding layer (`crates/polars-python/`) maps native Rust data types (`DataFrame`, `Series`, `Expr`, `LazyFrame`) onto Python-accessible classes (`PyDataFrame`, `PySeries`, `PyExpr`, `PyLazyFrame`) [crates/polars-python/src/c_api/mod.rs:110-123](). This layer handles zero-copy Arrow memory sharing via the Arrow C Data Interface, NumPy array interop, and user-defined function (UDF) dispatch.

For detailed information on PyO3 classes, memory conversion routines, and FFI integrations, see [PyO3 Bindings and FFI Layer](#3.1).

Sources: [crates/polars-python/src/c_api/mod.rs:108-125]()

---

## 3.2 Runtime Selection and Build System

Polars compiles its Rust extension into distinct runtime variants (`rt32`, `rt64`, and `rtcompat`) to accommodate different CPU architectures and pointer widths [py-polars/src/polars/_plr.py:53](). The Python loader (`_plr.py`) inspects environment variables (`POLARS_FORCE_PKG`, `POLARS_PREFER_PKG`), validates CPU instruction set flags, and dynamically imports the appropriate binary wheel [py-polars/src/polars/_plr.py:44-99]().

For details on Cargo workspace packaging, Maturin build configuration, CPU feature detection, and wheel generation, see [Runtime Selection and Build System](#3.2).

Sources: [py-polars/src/polars/_plr.py:1-102](), [py-polars/pyproject.toml:1-50]()

---

## 3.3 Plugin System (pyo3-polars)

The `pyo3-polars` crate provides a standalone framework for extending Polars with custom Rust expressions and IO sources without modifying the main codebase [Cargo.toml:149](). Using procedural macros like `polars_expr`, developers can define custom expression kernels and register them with Python via `register_plugin_function` [pyo3-polars/pyo3-polars-derive/]() [pyo3-polars/pyo3-polars/]().

For documentation on writing expression plugins, IO connectors, and custom Python datasets, see [Plugin System (pyo3-polars)](#3.3).

Sources: [Cargo.toml:149-150]()

---

# Page: PyO3 Bindings and FFI Layer

# PyO3 Bindings and FFI Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/polars-core/src/chunked_array/builder/mod.rs](crates/polars-core/src/chunked_array/builder/mod.rs)
- [crates/polars-core/src/chunked_array/ndarray.rs](crates/polars-core/src/chunked_array/ndarray.rs)
- [crates/polars-core/src/chunked_array/object/builder.rs](crates/polars-core/src/chunked_array/object/builder.rs)
- [crates/polars-core/src/chunked_array/object/extension/polars_extension.rs](crates/polars-core/src/chunked_array/object/extension/polars_extension.rs)
- [crates/polars-core/src/chunked_array/object/registry.rs](crates/polars-core/src/chunked_array/object/registry.rs)
- [crates/polars-core/src/datatypes/proptest.rs](crates/polars-core/src/datatypes/proptest.rs)
- [crates/polars-core/src/series/proptest.rs](crates/polars-core/src/series/proptest.rs)
- [crates/polars-dtype/src/categorical/mapping.rs](crates/polars-dtype/src/categorical/mapping.rs)
- [crates/polars-dtype/src/categorical/mod.rs](crates/polars-dtype/src/categorical/mod.rs)
- [crates/polars-expr/src/reduce/approx_n_unique.rs](crates/polars-expr/src/reduce/approx_n_unique.rs)
- [crates/polars-plan/src/callback.rs](crates/polars-plan/src/callback.rs)
- [crates/polars-plan/src/dsl/options/mod.rs](crates/polars-plan/src/dsl/options/mod.rs)
- [crates/polars-plan/src/dsl/options/sink.rs](crates/polars-plan/src/dsl/options/sink.rs)
- [crates/polars-python/src/conversion/any_value.rs](crates/polars-python/src/conversion/any_value.rs)
- [crates/polars-python/src/conversion/chunked_array.rs](crates/polars-python/src/conversion/chunked_array.rs)
- [crates/polars-python/src/conversion/datetime.rs](crates/polars-python/src/conversion/datetime.rs)
- [crates/polars-python/src/dataframe/construction.rs](crates/polars-python/src/dataframe/construction.rs)
- [crates/polars-python/src/dataframe/general.rs](crates/polars-python/src/dataframe/general.rs)
- [crates/polars-python/src/dataframe/map.rs](crates/polars-python/src/dataframe/map.rs)
- [crates/polars-python/src/interop/arrow/to_rust.rs](crates/polars-python/src/interop/arrow/to_rust.rs)
- [crates/polars-python/src/map/mod.rs](crates/polars-python/src/map/mod.rs)
- [crates/polars-python/src/map/series.rs](crates/polars-python/src/map/series.rs)
- [crates/polars-python/src/on_startup.rs](crates/polars-python/src/on_startup.rs)
- [crates/polars-python/src/series/construction.rs](crates/polars-python/src/series/construction.rs)
- [crates/polars-python/src/series/general.rs](crates/polars-python/src/series/general.rs)
- [crates/polars-python/src/series/map.rs](crates/polars-python/src/series/map.rs)
- [crates/polars-python/src/timeout.rs](crates/polars-python/src/timeout.rs)
- [crates/polars-python/src/utils.rs](crates/polars-python/src/utils.rs)
- [crates/polars-utils/src/python_convert_registry.rs](crates/polars-utils/src/python_convert_registry.rs)
- [py-polars/tests/unit/datatypes/test_object.py](py-polars/tests/unit/datatypes/test_object.py)
- [py-polars/tests/unit/expr/test_udfs.py](py-polars/tests/unit/expr/test_udfs.py)
- [py-polars/tests/unit/interop/numpy/test_numpy.py](py-polars/tests/unit/interop/numpy/test_numpy.py)
- [py-polars/tests/unit/interop/numpy/test_to_numpy_df.py](py-polars/tests/unit/interop/numpy/test_to_numpy_df.py)
- [py-polars/tests/unit/interop/numpy/test_to_numpy_series.py](py-polars/tests/unit/interop/numpy/test_to_numpy_series.py)
- [py-polars/tests/unit/operations/map/test_inefficient_map_warning.py](py-polars/tests/unit/operations/map/test_inefficient_map_warning.py)
- [py-polars/tests/unit/operations/map/test_map_elements.py](py-polars/tests/unit/operations/map/test_map_elements.py)

</details>



## Purpose and Scope

This document details the PyO3 binding layer and Foreign Function Interface (FFI) architecture that bridges Python code and Rust execution in Polars. This subsystem exposes high-performance Rust core data structures (`DataFrame`, `Series`, `Expr`, `LazyFrame`) to Python as compiled extension classes (`PyDataFrame`, `PySeries`, `PyExpr`, `PyLazyFrame`), manages runtime CPU feature variant selection (`rt32`, `rt64`, `rtcompat`), coordinates zero-copy Arrow/NumPy interoperation, and implements User Defined Function (UDF) / `map_elements` dispatch across the Python/Rust boundary.

For build processes and wheel generation, see [Runtime Selection and Build System](#3.2). For plugin frameworks and user-defined expression macros, see [Plugin System (pyo3-polars)](#3.3).

Sources: `[crates/polars-python/src/c_api/mod.rs:1-125]`, `[py-polars/src/polars/_plr.py:1-103]`

---

## Architecture Overview

The PyO3 bindings layer mediates between Python user APIs and the Rust core engines. Python classes wrap Rust structures behind `RwLock` synchronizations to permit safe multi-threaded concurrency or eager execution.

```mermaid
graph TB
    subgraph "Python Layer"
        PythonAPI["pl.DataFrame / pl.Series"]
        PLRModule["polars._plr loader"]
    end
    
    subgraph "PyO3 Extension Module"
        MainModule["_polars_runtime (_polars_runtime.so)"]
        PyDataFrame["PyDataFrame<br/>[crates/polars-python/src/dataframe/general.rs]"]
        PySeries["PySeries<br/>[crates/polars-python/src/series/general.rs]"]
        PyExpr["PyExpr"]
    end
    
    subgraph "Conversion & Interop Layer"
        AnyValueConv["any_value_into_py_object<br/>[crates/polars-python/src/conversion/any_value.rs]"]
        MapDispatch["ApplyLambdaGeneric<br/>[crates/polars-python/src/map/series.rs]"]
        ArrowInterop["Arrow FFI & NumPy View"]
    end
    
    subgraph "Rust Core Engines"
        DataFrame["polars_core::DataFrame"]
        Series["polars_core::Series"]
        Expr["polars_plan::Expr"]
    end
    
    PythonAPI --> PLRModule
    PLRModule --> MainModule
    MainModule --> PyDataFrame
    MainModule --> PySeries
    MainModule --> PyExpr
    
    PyDataFrame --> DataFrame
    PySeries --> Series
    PyExpr --> Expr
    
    PySeries --> AnyValueConv
    PySeries --> MapDispatch
    MapDispatch --> AnyValueConv
    PyDataFrame --> ArrowInterop
    PySeries --> ArrowInterop
```

Sources: `[crates/polars-python/src/c_api/mod.rs:1-125]`, `[py-polars/src/polars/_plr.py:1-103]`, `[crates/polars-python/src/conversion/any_value.rs:43-70]`, `[crates/polars-python/src/map/series.rs:11-26]`

---

## Runtime Variants and Selection Mechanism

Polars compiles three distinct runtime variants (`polars-runtime-32`, `polars-runtime-64`, `polars-runtime-compat`) to target differing CPU instruction sets (SSE2, AVX2+, legacy fallback) while utilizing a shared codebase.

```mermaid
graph TD
    Start["Import polars._plr"] --> CheckBuiltin{"__POLARS_PLR in builtins?"}
    CheckBuiltin -->|Yes| UseBuiltin["Use builtin PLR"]
    CheckBuiltin -->|No| CheckEnv["Check POLARS_FORCE_PKG / POLARS_PREFER_PKG"]
    CheckEnv --> BuildList["Build Candidate Variant List<br/>[compat, 64, 32]"]
    BuildList --> TryVariant["Try Loading Variant Module"]
    TryVariant --> CheckCPU["check_cpu_flags()<br/>Verify CPU Support"]
    CheckCPU --> Supported{"Supported?"}
    Supported -->|No| TryVariant
    Supported -->|Yes| ImportExt["Import _polars_runtime"]
    ImportExt --> VersionCheck{"Version matches PKG_VERSION?"}
    VersionCheck -->|No| VersionErr["Raise ImportError"]
    VersionCheck -->|Yes| BindModule["sys.modules[_plr] = plr"]
```

Sources: `[py-polars/src/polars/_plr.py:44-99]`, `[py-polars/pyproject.toml:36-48]`

---

## Python Extension Module Structure and Wrapper Classes

The main extension module `_polars_runtime` is initialized via PyO3 in `crates/polars-python/src/c_api/mod.rs`. It exposes core wrappers annotated with `#[pyclass]` that hold interior-mutable Rust handles.

| Python Wrapper Class | Rust Core Entity | Role / Description |
|----------------------|------------------|--------------------|
| `PyDataFrame` | `polars_core::frame::DataFrame` | 2D table structure protected by `RwLock<DataFrame>` [crates/polars-python/src/dataframe/general.rs:24-30]() |
| `PySeries` | `polars_core::series::Series` | 1D typed column array wrapper [crates/polars-python/src/series/general.rs:17-20]() |
| `PyLazyFrame` | `polars_plan::plans::LazyFrame` | Deferred logical query builder node |
| `PyExpr` | `polars_plan::dsl::Expr` | Expression DSL node wrapper |
| `PySQLContext` | `polars_sql::SQLContext` | SQL query parsing and execution context |

Sources: `[crates/polars-python/src/c_api/mod.rs:108-463]`, `[crates/polars-python/src/dataframe/general.rs:21-43]`, `[crates/polars-python/src/series/general.rs:16-30]`

---

## Conversions and FFI Layer

The conversion layer translates between Python dynamic types and Rust's strong types (`AnyValue`, `Series`, `DataFrame`, and Arrow buffers).

### AnyValue Mapping
`AnyValue` values are converted to and from Python objects via `IntoPyObject` and `FromPyObject` implementations in `crates/polars-python/src/conversion/any_value.rs`.
- Numeric primitives map directly to Python `int`/`float`/`bool`.
- Temporals map to `datetime.date`, `datetime.datetime`, `datetime.timedelta`, and `datetime.time`.
- Complex containers (`List`, `Struct`, `Map`) recursively convert their inner elements.

```mermaid
graph LR
    AnyVal["AnyValue<'a><br/>[polars_core::prelude::AnyValue]"] --> MatchType{"Match Variant"}
    MatchType -->|Int/Float/Bool| PyPrimitive["Python int / float / bool"]
    MatchType -->|String| PyStr["Python str"]
    MatchType -->|Date/Datetime| PyDt["datetime.date / datetime"]
    MatchType -->|List/Array| PyList["Python list via PySeries"]
    MatchType -->|Struct| PyDict["Python dict via struct_dict"]
    MatchType -->|Decimal| PyDecimal["Python Decimal via _py_decimal"]
```

Sources: `[crates/polars-python/src/conversion/any_value.rs:43-142]`, `[crates/polars-python/src/conversion/any_value.rs:144-174]`

### Arrow and NumPy Interoperability
- **NumPy Zero-Copy**: Contiguous numeric or temporal `Series` and `DataFrame` buffers can be exposed to NumPy via Python's buffer protocol or array interface (`__array_interface__`) without copying data (`allow_copy=False`) [py-polars/tests/unit/interop/numpy/test_to_numpy_series.py:26-38](), [py-polars/tests/unit/interop/numpy/test_to_numpy_df.py:22-30]().
- **Arrow FFI**: Dataframes and series export/import zero-copy Arrow data streams using `polars_ffi::version_0::SeriesExport` [crates/polars-python/src/on_startup.rs:14-15]().

Sources: `[py-polars/tests/unit/interop/numpy/test_to_numpy_series.py:1-65]`, `[py-polars/tests/unit/interop/numpy/test_to_numpy_df.py:1-49]`, `[crates/polars-python/src/on_startup.rs:14-73]`

---

## Map and UDF Dispatch

Polars supports Python user-defined functions through `map_elements` on `Series` and expressions. Because executing arbitrary Python code per element can be inefficient, Polars includes bytecode analysis warnings (`PolarsInefficientMapWarning`) [py-polars/tests/unit/operations/map/test_inefficient_map_warning.py:1-20]() and specialized dispatch traits.

```mermaid
graph TD
    PythonCall["pl.col('a').map_elements(lambda x: ...)"] --> ExprEval["Expression Evaluation Engine"]
    ExprEval --> RustDispatch["call_lambda_with_series / ApplyLambdaGeneric<br/>[crates/polars-python/src/map/series.rs]"]
    RustDispatch --> IterateCA["Iterate ChunkedArray chunks"]
    IterateCA --> PyWrap["Wrap row value into PyTuple / PyAny"]
    PyWrap --> GILAcquire["Acquire Python GIL via Python::attach"]
    GILAcquire --> PyEval["Execute Python UDF Lambda"]
    PyEval --> PyObjectToAnyVal["py_object_to_any_value()<br/>[crates/polars-python/src/conversion/any_value.rs]"]
    PyObjectToAnyVal --> CollectSeries["Collect into new Series / Column"]
```

Sources: `[crates/polars-python/src/map/series.rs:11-98]`, `[crates/polars-python/src/on_startup.rs:32-38]`, `[py-polars/tests/unit/operations/map/test_map_elements.py:1-55]`

### ApplyLambdaGeneric Trait
The `ApplyLambdaGeneric` trait defined in `crates/polars-python/src/map/series.rs` implements specialized downcasting over chunked array types (`BooleanChunked`, `ChunkedArray<T>`, `StringChunked`, `ListChunked`, etc.) to invoke user lambdas efficiently per element and collect results back into native Polars columns [crates/polars-python/src/map/series.rs:11-98]().

Sources: `[crates/polars-python/src/map/series.rs:11-196]`, `[py-polars/tests/unit/operations/map/test_map_elements.py:110-185]`

---

## Exception Hierarchy and Startup Initialization

Rust errors are caught at the FFI boundary and converted into Python exceptions mirroring the Polars exception hierarchy.

```mermaid
graph TB
    RustError["PolarsError (Rust)"] --> ConvertErr["PyPolarsErr::from()"]
    ConvertErr --> ExceptionMapping{Map Error Type}
    ExceptionMapping -->|ComputeError| PyCompute["polars.exceptions.ComputeError"]
    ExceptionMapping -->|SchemaError| PySchema["polars.exceptions.SchemaError"]
    ExceptionMapping -->|OutOfBounds| PyOOB["IndexError / OutOfBoundsError"]
    ExceptionMapping -->|Panic| PyPanic["PanicException"]
```

Sources: `[crates/polars-python/src/c_api/mod.rs:354-435]`, `[crates/polars-python/src/on_startup.rs:112-123]`

Startup initialization routines (`register_startup_deps`) configure global warning dispatchers (`WARN_FUNCTION`), panic handling mechanisms, and python object conversion registries [crates/polars-python/src/on_startup.rs:112-173]().

Sources: `[crates/polars-python/src/on_startup.rs:1-123]`

---

# Page: Runtime Selection and Build System

# Runtime Selection and Build System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/issue-labeler.yml](.github/issue-labeler.yml)
- [.github/pr-title-checker-config.json](.github/pr-title-checker-config.json)
- [.github/release-drafter-python.yml](.github/release-drafter-python.yml)
- [.github/release-drafter-rust.yml](.github/release-drafter-rust.yml)
- [.github/release-drafter.yml](.github/release-drafter.yml)
- [.github/workflows/issue-labeler.yml](.github/workflows/issue-labeler.yml)
- [.github/workflows/pr-labeler.yml](.github/workflows/pr-labeler.yml)
- [.github/workflows/release-drafter.yml](.github/workflows/release-drafter.yml)
- [.github/workflows/release-python.yml](.github/workflows/release-python.yml)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [Cargo.lock](Cargo.lock)
- [Cargo.toml](Cargo.toml)
- [crates/polars-arrow/Cargo.toml](crates/polars-arrow/Cargo.toml)
- [crates/polars-io/Cargo.toml](crates/polars-io/Cargo.toml)
- [crates/polars-io/src/cloud/dns.rs](crates/polars-io/src/cloud/dns.rs)
- [crates/polars-python/src/c_api/mod.rs](crates/polars-python/src/c_api/mod.rs)
- [crates/polars-python/src/lib.rs](crates/polars-python/src/lib.rs)
- [crates/polars-time/Cargo.toml](crates/polars-time/Cargo.toml)
- [deny.toml](deny.toml)
- [py-polars/pyproject.toml](py-polars/pyproject.toml)
- [py-polars/requirements-dev.txt](py-polars/requirements-dev.txt)
- [py-polars/runtime/polars-runtime-32/Cargo.toml](py-polars/runtime/polars-runtime-32/Cargo.toml)
- [py-polars/runtime/polars-runtime-64/Cargo.toml](py-polars/runtime/polars-runtime-64/Cargo.toml)
- [py-polars/runtime/polars-runtime-compat/Cargo.toml](py-polars/runtime/polars-runtime-compat/Cargo.toml)
- [py-polars/runtime/template/Cargo.template.toml](py-polars/runtime/template/Cargo.template.toml)
- [py-polars/src/polars/_plr.py](py-polars/src/polars/_plr.py)
- [py-polars/tests/unit/sql/test_functions.py](py-polars/tests/unit/sql/test_functions.py)

</details>



This document explains how Polars compiles and distributes three CPU-optimized runtime variants, how the build system generates platform-specific wheels, and how the correct runtime is selected automatically at import time based on CPU capabilities. For information about the PyO3 bindings layer that these runtimes expose, see [PyO3 Bindings and FFI Layer](#3.1).

## Overview

Polars distributes three separate Python extension modules to maximize performance across different CPU architectures while maintaining compatibility with older processors:

1.  **polars-runtime-32** - Default, widest compatibility (SSE3, SSE4, etc.) [py-polars/pyproject.toml:36-36]()
2.  **polars-runtime-64** - Optimized for modern CPUs (AVX, AVX2, FMA, etc.) [py-polars/pyproject.toml:47-47]()
3.  **polars-runtime-compat** - Maximum compatibility (minimal CPU requirements) [py-polars/pyproject.toml:48-48]()

The main `polars` package depends on `polars-runtime-32` by default [py-polars/pyproject.toml:36-36](), but users can install the optimized variants as optional dependencies via the `rt64` and `rtcompat` extras [py-polars/pyproject.toml:47-48](). At import time, Python code detects available CPU features and loads the most optimized compatible runtime [py-polars/src/polars/_plr.py:1-102]().

Sources: [py-polars/pyproject.toml:36-48](), [py-polars/src/polars/_plr.py:1-102]()

## Runtime Variants and CPU Features

The relationship between the base package, the runtime dependencies, and the underlying CPU requirements is managed through both `pyproject.toml` and GitHub Actions environment variables.

### Runtime Dependency Graph

```mermaid
graph TB
    subgraph "PyPI Packages"
        polars["polars<br/>(base package)"]
        rt32["polars-runtime-32<br/>(default dependency)"]
        rt64["polars-runtime-64<br/>(optional: rt64)"]
        rtcompat["polars-runtime-compat<br/>(optional: rtcompat)"]
    end
    
    subgraph "CPU Feature Requirements"
        compat_features["rtcompat:<br/>Minimal features<br/>System default allocator"]
        rt32_features["rt32:<br/>SSE3, SSSE3, SSE4.1,<br/>SSE4.2, POPCNT, CMPXCHG16B"]
        rt64_features["rt64:<br/>rt32 features +<br/>AVX, AVX2, FMA,<br/>BMI1, BMI2, LZCNT,<br/>PCLMULQDQ, MOVBE<br/>tune-cpu=skylake"]
    end
    
    subgraph "Rust Cargo Packages"
        cargo32["polars-runtime-32/Cargo.toml<br/>features: rt32"]
        cargo64["polars-runtime-64/Cargo.toml<br/>features: rt64"]
        cargocompat["polars-runtime-compat/Cargo.toml<br/>features: rtcompat"]
    end
    
    subgraph "Built Artifacts"
        wheel32["_polars_runtime_32.so/.pyd"]
        wheel64["_polars_runtime_64.so/.pyd"]
        wheelcompat["_polars_runtime_compat.so/.pyd"]
    end
    
    polars -->|depends on| rt32
    polars -.->|optional extra| rt64
    polars -.->|optional extra| rtcompat
    
    rt32 --> rt32_features
    rt64 --> rt64_features
    rtcompat --> compat_features
    
    rt32 --> cargo32
    rt64 --> cargo64
    rtcompat --> cargocompat
    
    cargo32 -->|maturin build| wheel32
    cargo64 -->|maturin build| wheel64
    cargocompat -->|maturin build| wheelcompat
```

Sources: [py-polars/pyproject.toml:36-48](), [.github/workflows/release-python.yml:27-33]()

### CPU Feature Set Configuration

The following table documents the CPU features enabled for each runtime variant as defined in the release workflow. These flags are passed to both the Rust compiler (via `RUSTFLAGS`) and the C compiler (via `CFLAGS`):

| Runtime Variant | RUSTFLAGS Target Features | CFLAGS Compiler Flags | Additional Optimization |
| :--- | :--- | :--- | :--- |
| **rtcompat** | None (system defaults) | None | Standard allocator [crates/polars-python/src/c_api/mod.rs:6-7]() |
| **rt32** (default) | `+sse3,+ssse3,+sse4.1,+sse4.2,+popcnt,+cmpxchg16b` | `-msse3 -mssse3 -msse4.1 -msse4.2 -mpopcnt -mcx16` | Standard allocator [crates/polars-python/src/c_api/mod.rs:8-9]() |
| **rt64** | `+sse3,+ssse3,+sse4.1,+sse4.2,+popcnt,+cmpxchg16b,+avx,+avx2,+fma,+bmi1,+bmi2,+lzcnt,+pclmulqdq,+movbe` | `-msse3 -mssse3 -msse4.1 -msse4.2 -mpopcnt -mcx16 -mavx -mavx2 -mfma -mbmi -mbmi2 -mlzcnt -mpclmul -mmovbe` | `NONCOMPAT_TUNE_CPU: 'skylake'` [.github/workflows/release-python.yml:32-32]() |

The `rt64` variant targets Intel Skylake and AMD Zen microarchitectures (circa 2015+), which represent modern CPUs with comprehensive SIMD support. The `rt32` variant provides broad compatibility with CPUs from approximately 2008 onwards.

Sources: [.github/workflows/release-python.yml:27-35](), [crates/polars-python/src/c_api/mod.rs:6-17]()

## Build System Architecture

Polars uses `Maturin` as the primary build backend to bridge Rust and Python. The build process is orchestrated through GitHub Actions for releases and a Makefile for local development.

### Build Toolchain Diagram

```mermaid
graph TB
    subgraph "Source Structure"
        template["runtime/template/<br/>Cargo.template.toml"]
        rt32_cargo["runtime/polars-runtime-32/<br/>Cargo.toml"]
        rt64_cargo["runtime/polars-runtime-64/<br/>Cargo.toml"]
        rtcompat_cargo["runtime/polars-runtime-compat/<br/>Cargo.toml"]
        pyproject["pyproject.toml"]
    end
    
    subgraph "Build Tools"
        maturin["Maturin<br/>(PyO3 bridge builder)"]
        cargo["Cargo<br/>(Rust compiler)"]
        uv["uv<br/>(Python package manager)"]
    end
    
    subgraph "Build Profiles"
        release["release profile<br/>(optimized + debug)"]
        nodebug["nodebug-release<br/>(optimized, no debug)"]
    end
    
    subgraph "Output Artifacts"
        sdist["Source distributions<br/>(*.tar.gz)"]
        wheels["Platform wheels<br/>(*.whl)"]
    end
    
    rt32_cargo --> maturin
    rt64_cargo --> maturin
    rtcompat_cargo --> maturin
    
    maturin --> cargo
    maturin --> release
    maturin --> nodebug
    
    pyproject --> uv
    cargo --> wheels
    uv --> sdist
    
    wheels --> PyPI["PyPI Distribution"]
    sdist --> PyPI
```

Sources: [.github/workflows/release-python.yml:84-87](), [py-polars/pyproject.toml:1-3()
]

### Maturin Build Process

Maturin bridges Rust and Python by:

1.  **Compiling Rust code** via Cargo with specified features and optimization profiles.
2.  **Generating CPython extension modules** using PyO3's `abi3` stable ABI (targeting Python 3.10+) [.github/workflows/release-python.yml:21-21]().
3.  **Creating platform wheels** with proper metadata and dependencies.

The build process is invoked in CI using `uv build` for the base package [.github/workflows/release-python.yml:86-86]() and `maturin build` or `maturin sdist` for the runtime variants [.github/workflows/release-python.yml:130-137]().

Sources: [.github/workflows/release-python.yml:81-148](), [py-polars/pyproject.toml:1-3]()

## Runtime Selection Mechanism

The runtime selection logic resides in `polars/_plr.py`. It determines which of the three compiled runtimes (`_polars_runtime_32`, `_polars_runtime_64`, or `_polars_runtime_compat`) to load into the `polars._plr` namespace.

### Import Logic Flow

```mermaid
graph TB
    start["Python import polars"]
    
    import_plr["Import polars._plr module"]
    
    check_builtin["Check if __POLARS_PLR<br/>already set in builtins"]
    
    check_force["Check POLARS_FORCE_PKG<br/>environment variable"]
    
    check_prefer["Check POLARS_PREFER_PKG<br/>environment variable"]
    
    default_order["Default preference order:<br/>1. rtcompat<br/>2. rt64<br/>3. rt32"]
    
    try_import["Try importing runtime:<br/>from _polars_runtime_X import<br/>BUILD_FEATURE_FLAGS"]
    
    cpu_check["check_cpu_flags()<br/>Verify CPU supports features"]
    
    version_check["Verify __version__ ==<br/>PKG_VERSION"]
    
    load_plr["Import _polars_runtime<br/>module from runtime package"]
    
    replace_module["Replace sys.modules[__name__]<br/>with loaded PLR"]
    
    success["Successfully loaded runtime"]
    fail["ImportError: could not<br/>find Polars Rust module"]
    
    start --> import_plr
    import_plr --> check_builtin
    
    check_builtin -->|exists| success
    check_builtin -->|not exists| check_force
    
    check_force -->|set| try_import
    check_force -->|not set| check_prefer
    
    check_prefer -->|set| try_import
    check_prefer -->|not set| default_order
    
    default_order --> try_import
    
    try_import --> cpu_check
    cpu_check -->|passes| version_check
    cpu_check -->|fails| try_import
    
    version_check -->|matches| load_plr
    version_check -->|mismatch| try_import
    
    load_plr --> replace_module
    replace_module --> success
    
    try_import -->|all failed| fail
```

Sources: [py-polars/src/polars/_plr.py:1-102]()

### Runtime Selection Logic

The runtime selection follows this priority:

1.  **Pre-loaded Runtime**: If `builtins.__POLARS_PLR` exists, use that module directly (allows testing/debugging).
2.  **Forced Runtime**: If `POLARS_FORCE_PKG` environment variable is set to `"compat"`, `"64"`, or `"32"`, attempt to load only that runtime. Fails if unavailable or version mismatch.
3.  **Preferred Runtime**: If `POLARS_PREFER_PKG` is set, try that runtime first, then fall back to default order.
4.  **Default Preference Order**: Try in order: `rtcompat`, `rt64`, `rt32`.

For each candidate runtime, the system verifies CPU compatibility and version consistency using the variant representation defined in [crates/polars-python/src/c_api/mod.rs:6-17](). If checks pass, `sys.modules["polars._plr"]` is replaced with the actual `_polars_runtime` module.

Sources: [py-polars/src/polars/_plr.py:1-102](), [crates/polars-python/src/c_api/mod.rs:6-17]()

## CI/CD Build Pipeline

The release pipeline builds wheels for 24 platform-runtime combinations across various operating systems and architectures.

### Release Pipeline Flow

```mermaid
graph TB
    subgraph "Trigger Events"
        dispatch["workflow_dispatch<br/>(manual trigger)"]
        inputs["Inputs: sha, dry-run"]
    end
    
    subgraph "Base Package Job"
        checkout["Checkout code"]
        version_check["Verify runtime versions<br/>match pyproject.toml"]
        build_base["uv build py-polars<br/>(pure Python wheel)"]
        upload_base["Upload base artifact"]
    end
    
    subgraph "Source Distribution Jobs"
        download_base["Download base package"]
        build_sdist["maturin sdist for each:<br/>rt32, rt64, rtcompat"]
        test_sdist["pip install sdist<br/>polars.show_versions()"]
        upload_sdist["Upload sdist artifacts"]
    end
    
    subgraph "Wheel Building Matrix"
        matrix_os["8 OS/arch combinations:<br/>- linux-x64<br/>- linux-arm64<br/>- linux-musl-x64<br/>- linux-musl-arm64<br/>- macos-x64<br/>- macos-arm64<br/>- win-x64<br/>- win-arm64"]
        
        matrix_runtime["3 runtime variants:<br/>- rt32<br/>- rt64<br/>- rtcompat"]
        
        matrix_total["= 24 wheel builds"]
    end
    
    subgraph "Wheel Build Steps"
        setup_env["Setup build environment<br/>(Rust, Python, compilers)"]
        set_features["Set RUSTFLAGS/CFLAGS<br/>based on runtime variant"]
        maturin_build["maturin build<br/>--profile dist-release<br/>--target <platform>"]
        test_wheel["pip install wheel<br/>polars.show_versions()"]
        upload_wheel["Upload wheel artifacts"]
    end
    
    dispatch --> inputs
    inputs --> checkout
    checkout --> version_check
    version_check --> build_base
    build_base --> upload_base
    
    upload_base --> download_base
    download_base --> build_sdist
    build_sdist --> test_sdist
    test_sdist --> upload_sdist
    
    upload_base --> matrix_os
    matrix_os --> matrix_runtime
    matrix_runtime --> matrix_total
    matrix_total --> setup_env
    
    setup_env --> set_features
    set_features --> maturin_build
    maturin_build --> test_wheel
    test_wheel --> upload_wheel
```

Sources: [.github/workflows/release-python.yml:1-193]()

### Build Matrix Dimensions

The release pipeline builds wheels for 24 platform-runtime combinations:

| Dimension | Values | Count |
| :--- | :--- | :--- |
| **Operating System** | Linux (glibc), Linux (musl), macOS, Windows | 4 |
| **Architecture** | x86-64, aarch64 (ARM64) | 2 |
| **Runtime Variant** | rt32, rt64, rtcompat | 3 |
| **Total Combinations** | | **24** |

Sources: [.github/workflows/release-python.yml:150-190]()

### Version Synchronization

The release process enforces version consistency across all packages. The `Check runtime versions` step verifies that `pyproject.toml` versions match the `Cargo.toml` versions for all three runtimes [.github/workflows/release-python.yml:59-80]().

```bash
# Example verification logic from release-python.yml
VERSION=$(tomlq '.project.version' "$POLARS_PYPROJECT_TOML")
CARGO_32_VERSION=$(tomlq '.package.version' py-polars/runtime/polars-runtime-32/Cargo.toml)
# ... checks must match
```

Sources: [.github/workflows/release-python.yml:59-80](), [py-polars/pyproject.toml:13-13](), [crates/polars-python/src/c_api/mod.rs:6-17]()

## Development and Testing

### Local Development Build

For local development, the `maturin develop` command is used to install the Rust extension directly into the virtual environment using the respective runtime Cargo manifests [py-polars/runtime/polars-runtime-32/Cargo.toml:1-12]().

```bash
maturin develop --manifest-path py-polars/runtime/polars-runtime-32/Cargo.toml
```

Sources: [py-polars/runtime/polars-runtime-32/Cargo.toml:1-12]()

---

# Page: Plugin System (pyo3-polars)

# Plugin System (pyo3-polars)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/polars-lazy/src/frame/python.rs](crates/polars-lazy/src/frame/python.rs)
- [crates/polars-mem-engine/src/executors/scan/python_scan.rs](crates/polars-mem-engine/src/executors/scan/python_scan.rs)
- [crates/polars-plan/src/dsl/dsl_resolver/mod.rs](crates/polars-plan/src/dsl/dsl_resolver/mod.rs)
- [crates/polars-plan/src/dsl/dsl_resolver/python.rs](crates/polars-plan/src/dsl/dsl_resolver/python.rs)
- [crates/polars-plan/src/dsl/python_dsl/source.rs](crates/polars-plan/src/dsl/python_dsl/source.rs)
- [crates/polars-plan/src/plans/optimizer/call_dsl_resolvers.rs](crates/polars-plan/src/plans/optimizer/call_dsl_resolvers.rs)
- [crates/polars-plan/src/plans/python/arrow_predicate.rs](crates/polars-plan/src/plans/python/arrow_predicate.rs)
- [crates/polars-plan/src/plans/python/mod.rs](crates/polars-plan/src/plans/python/mod.rs)
- [crates/polars-plan/src/plans/python/pyarrow.rs](crates/polars-plan/src/plans/python/pyarrow.rs)
- [crates/polars-plan/src/plans/python/source.rs](crates/polars-plan/src/plans/python/source.rs)
- [docs/source/user-guide/plugins/expr_plugins.md](docs/source/user-guide/plugins/expr_plugins.md)
- [docs/source/user-guide/plugins/index.md](docs/source/user-guide/plugins/index.md)
- [docs/source/user-guide/plugins/io_plugins.md](docs/source/user-guide/plugins/io_plugins.md)
- [py-polars/docs/source/reference/plugins.rst](py-polars/docs/source/reference/plugins.rst)
- [py-polars/src/polars/io/plugins.py](py-polars/src/polars/io/plugins.py)
- [py-polars/src/polars/io/pyarrow_dataset/anonymous_scan.py](py-polars/src/polars/io/pyarrow_dataset/anonymous_scan.py)
- [py-polars/tests/unit/io/test_io_plugin.py](py-polars/tests/unit/io/test_io_plugin.py)
- [py-polars/tests/unit/io/test_pyarrow_dataset.py](py-polars/tests/unit/io/test_pyarrow_dataset.py)
- [py-polars/tests/unit/io/test_python_dataset.py](py-polars/tests/unit/io/test_python_dataset.py)
- [py-polars/tests/unit/operations/map/test_map_batches.py](py-polars/tests/unit/operations/map/test_map_batches.py)

</details>



The Polars plugin framework, built around the `pyo3-polars` crate and Python plugin utilities, enables developers to extend Polars with high-performance custom expression plugins and IO plugins [py-polars/docs/source/reference/plugins.rst:1-33](), [docs/source/user-guide/plugins/io_plugins.md:1-15](). By integrating directly with Polars' internal Arrow memory layout and bypassing the Python Global Interpreter Lock (GIL) during computation [py-polars/docs/source/reference/plugins.rst:9-16](), extensions achieve near-native execution speeds.

---

## Overview and Architecture

Polars supports two primary extension mechanisms:
1. **Expression Plugins**: Custom Rust functions compiled into shared libraries (`.so` / `.pyd`) and registered via `register_plugin_function` [py-polars/docs/source/reference/plugins.rst:9-24](). They execute directly on memory chunks without Python/GIL overhead [py-polars/docs/source/reference/plugins.rst:12-16]().
2. **IO Plugins**: Custom generators registered via `register_io_source` that ingest unsupported file formats or data sources while fully participating in query optimization (projection pushdown, predicate pushdown, and streaming execution) [docs/source/user-guide/plugins/io_plugins.md:1-16]().

Sources: [py-polars/docs/source/reference/plugins.rst:1-33](), [docs/source/user-guide/plugins/io_plugins.md:1-16]()

---

## IO Plugins and Custom Scans

IO plugins allow custom Python or hybrid functions to act as data sources for Polars `LazyFrame` objects [docs/source/user-guide/plugins/io_plugins.md:1-10](). 

### Registration and Execution Flow

The user-facing entry point `register_io_source` wraps a source generator function into an `IOSourceScanFunction` protocol and constructs a `LazyFrame` via internal python scan methods [py-polars/src/polars/io/plugins.py:62-163]().

```mermaid
graph TD
    subgraph "Python Interface"
        API["register_io_source()"] --> WRAP["IOSourceScanFunction wrap()"]
    end

    subgraph "Logical & Physical Plan"
        WRAP --> LDF["LazyFrame._scan_python_function()"]
        LDF --> EXEC["PythonScanExec::execute()"]
    end

    subgraph "Execution Engine"
        EXEC --> CALL["Python generator.__next__()"]
        CALL --> RUST["python_df_to_rust()"]
        RUST --> FILTER["PythonScanExec::finish_df()"]
    end

    classDef default font-family:monospace;
    class API,WRAP,LDF,EXEC,CALL,RUST,FILTER default;
```
*Diagram 1: Code entity data flow for IO plugin registration and physical execution.*

### Implementation Details

During execution, `PythonScanExec` manages the invocation of the Python generator, handles batch chunking (defaulting to `100_000` rows when predicates are present to control memory pressure), validates output schemas, and applies post-execution predicates if the source does not natively parse them [crates/polars-mem-engine/src/executors/scan/python_scan.rs:10-154]().

The configuration options for these scans are held in `PythonOptions`, which tracks the scan function, schema, projected columns (`with_columns`), and predicate type (`PythonPredicate::PyArrow`, `PythonPredicate::Polars`, or `PythonPredicate::None`) [crates/polars-plan/src/plans/python/source.rs:12-38]().

Sources: [py-polars/src/polars/io/plugins.py:62-163](), [crates/polars-mem-engine/src/executors/scan/python_scan.rs:10-154](), [crates/polars-plan/src/plans/python/source.rs:12-38]()

---

## PyArrow and Python Dataset Integration

PyArrow datasets and anonymous python sources integrate through similar scan mechanisms [py-polars/src/polars/io/pyarrow_dataset/anonymous_scan.py:15-49]().

### Anonymous Dataset Scanning

The function `_scan_pyarrow_dataset` partially applies `_scan_pyarrow_dataset_impl` over a PyArrow dataset object `ds`, passing projected column names, batch size constraints, and predicate expressions [py-polars/src/polars/io/pyarrow_dataset/anonymous_scan.py:15-60]().

```mermaid
classDiagram
    class _scan_pyarrow_dataset {
        +Dataset ds
        +bool allow_pyarrow_filter
        +int batch_size
        +LazyFrame _scan_python_function()
    }
    class _scan_pyarrow_dataset_impl {
        +dict common_params
        +Iterator[DataFrame] frames()
        +bool applies_predicate_in_this_function
    }
    class PythonScanExec {
        +PythonOptions options
        +execute(ExecutionState state) DataFrame
        +finish_df(Python py, Bound PyAny df) DataFrame
    }

    _scan_pyarrow_dataset --> _scan_pyarrow_dataset_impl : "partials applied"
    _scan_pyarrow_dataset_impl --> PythonScanExec : "invokes engine scan node"
```
*Diagram 2: Code entity relationships between PyArrow dataset scanning functions and execution nodes.*

When `allow_pyarrow_filter` is enabled, compatible predicates are lowered to PyArrow compute expressions directly at the source, while unhandled or residual filters are post-applied by Polars [py-polars/src/polars/io/pyarrow_dataset/anonymous_scan.py:51-121]().

Sources: [py-polars/src/polars/io/pyarrow_dataset/anonymous_scan.py:15-121]()

---

## Expression Plugins and the `polars_expr` Macro

Expression plugins are authored in Rust using the `pyo3-polars` framework [py-polars/docs/source/reference/plugins.rst:9-16](). 

### Function Signature and Registration

Rust functions exported as expressions use the `#[polars_expr]` procedural macro provided by `pyo3-polars-derive`. They receive a slice of `Series` objects and return a `PolarsResult<Series>` [pyo3-polars/docs/source/reference/plugins.rst:9-16](). On the Python side, `register_plugin_function` dynamically links the compiled shared object symbol into a Polars expression [py-polars/docs/source/reference/plugins.rst:20-24]().

Key capabilities:
- **Zero-Copy Buffers**: Access underlying Arrow arrays directly without copying data across FFI boundaries [docs/source/user-guide/plugins/io_plugins.md:4-10]().
- **Dynamic Schema Inference**: Support for `output_type` or `output_type_func` attributes to compute return types dynamically based on input schemas [py-polars/docs/source/reference/plugins.rst:1-49]().

Sources: [py-polars/docs/source/reference/plugins.rst:1-49](), [docs/source/user-guide/plugins/io_plugins.md:1-10]()

---

# Page: Expression Evaluation System

# Expression Evaluation System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/polars-expr/src/dispatch/misc.rs](crates/polars-expr/src/dispatch/misc.rs)
- [crates/polars-expr/src/dispatch/mod.rs](crates/polars-expr/src/dispatch/mod.rs)
- [crates/polars-plan/src/dsl/function_expr/mod.rs](crates/polars-plan/src/dsl/function_expr/mod.rs)
- [crates/polars-plan/src/dsl/mod.rs](crates/polars-plan/src/dsl/mod.rs)
- [crates/polars-plan/src/plans/aexpr/function_expr/mod.rs](crates/polars-plan/src/plans/aexpr/function_expr/mod.rs)
- [crates/polars-plan/src/plans/aexpr/function_expr/schema.rs](crates/polars-plan/src/plans/aexpr/function_expr/schema.rs)
- [crates/polars-plan/src/plans/conversion/dsl_to_ir/functions.rs](crates/polars-plan/src/plans/conversion/dsl_to_ir/functions.rs)
- [crates/polars-plan/src/plans/conversion/ir_to_dsl.rs](crates/polars-plan/src/plans/conversion/ir_to_dsl.rs)
- [crates/polars-python/src/expr/general.rs](crates/polars-python/src/expr/general.rs)
- [crates/polars-python/src/lazyframe/visitor/expr_nodes.rs](crates/polars-python/src/lazyframe/visitor/expr_nodes.rs)

</details>



## Purpose and Scope

This document provides a high-level overview of the expression evaluation system in Polars, tracking how user-facing computations (such as `pl.col("a") + 1` or `pl.col("b").sum()`) are constructed in the Domain-Specific Language (DSL), lowered into an Intermediate Representation (IR), analyzed for schema and type safety, and ultimately compiled into physical execution operators.

As a parent page, this section introduces the core concepts and architecture. For deep technical details, see the child pages:
- [Expression DSL and IR](#4.1) — Explain `Expr` (DSL) to `AExpr` to IR conversion, expression arenas, expansion, traversal
- [Schema Inference and Type Checking](#4.2) — Detail `AExpr::to_field_impl`, schema inference, type coercion, supertypes, arithmetic type rules
- [Physical Plan Construction](#4.3) — Explain IR to `PhysNode` graph lowering and `PhysNode` to `ComputeNode` graph, plus physical expression executors and reductions

---

## Expression Lifecycle Overview

The expression evaluation system transforms user expressions through successive architectural layers, moving from flexible high-level Python/Rust bindings down to high-performance vectorized physical execution.

```mermaid
graph TB
    User["User Code<br/>pl.col('a') + 1"]
    DSL["DSL Layer<br/>Expr enum"]
    IR["IR Layer<br/>AExpr in Arena"]
    ExprIR["ExprIR<br/>Node + OutputName"]
    Physical["Physical Layer<br/>PhysicalExpr / StreamExpr"]
    Exec["Execution<br/>evaluate() on DataFrame"]
    
    User --> DSL
    DSL --> IR
    IR --> ExprIR
    ExprIR --> Physical
    Physical --> Exec
```

**Diagram: Expression transformation pipeline from DSL to execution**

Sources: [crates/polars-plan/src/dsl/mod.rs:98-234](), [crates/polars-plan/src/plans/expr_ir.rs:1-20]()

---

## DSL Layer: Expr

At the user-facing API level, expressions are represented by the `Expr` enum (`[crates/polars-plan/src/dsl/mod.rs]()`). Users build complex query logic using method chains, operators, and namespace accessors (such as `.str`, `.dt`, and `.list`).

### Expr Enum Structure

`Expr` provides variants for column references, literals, binary operations, type casts, sorting, selections, and window functions. 

| Variant / Method Group | Description | Code Entity |
|------------------------|-------------|-------------|
| Column Reference | Selects a column by name | `Expr::Column` |
| Literal | Constant values | `Expr::Literal` |
| Binary Operations | Arithmetic and comparison | `Expr::BinaryExpr` |
| Aggregations | Reductions over groups or whole series | `AggExpr` |
| Function Expressions | Built-in operations and namespaces | `FunctionExpr` |

Sources: [crates/polars-plan/src/dsl/mod.rs:98-234](), [crates/polars-plan/src/dsl/function_expr/mod.rs:86-245]()

---

## IR Layer: AExpr and ExprIR

When the lazy query planner processes expressions, it transitions them into an Intermediate Representation (IR) stored in an arena structure (`Arena<AExpr>`).

### Arena Allocation and Metadata

Instead of utilizing scattered heap pointers (`Arc<Expr>`), `AExpr` uses integer indices (`Node`) referencing an arena. This ensures cache locality and ultra-fast recursive traversal during query optimization and rewriting. `ExprIR` wraps an `AExpr` node alongside its resolved output name.

For details on arenas, expansion, and traversal, see [Expression DSL and IR](#4.1).

Sources: [crates/polars-plan/src/plans/conversion/ir_to_dsl.rs:1-202]()

---

## Schema Inference and Type Checking

Before execution, every expression node must statically resolve its output data type and field name against an input schema. This is handled via schema inference routines (`[crates/polars-plan/src/plans/aexpr/function_expr/schema.rs]()`).

```mermaid
graph TB
    AExpr["AExpr node"]
    ToField["to_field_impl"]
    Context["ToFieldContext<br/>(Arena + Schema)"]
    
    AExpr --> ToField
    Context --> ToField
    
    ToField --> Column["Column -> schema.get_field"]
    ToField --> Binary["BinaryExpr -> get_arithmetic_field"]
    ToField --> Cast["Cast -> target dtype"]
```

**Diagram: Type inference mapping AExpr to Schema fields**

Sources: [crates/polars-plan/src/plans/aexpr/function_expr/schema.rs:15-151]()

For details on type coercion rules, supertypes, and arithmetic rules, see [Schema Inference and Type Checking](#4.2).

---

## Physical Plan Construction and Execution

During the final planning phase, logical IR nodes and their associated expressions are lowered into physical execution structures—either implementations of `PhysicalExpr` for the memory engine or `StreamExpr` for the streaming engine (`[crates/polars-expr/src/dispatch/mod.rs]()`).

```mermaid
graph LR
    ExprIR["ExprIR"]
    Planner["Physical Expression Planner"]
    PhysExpr["PhysicalExpr / StreamExpr"]
    Exec["Vectorized Kernels"]
    
    ExprIR --> Planner
    Planner --> PhysExpr
    PhysExpr --> Exec
```

**Diagram: Lowering ExprIR to Physical Expression Executors**

Sources: [crates/polars-expr/src/dispatch/mod.rs:141-223]()

For details on `PhysNode` lowering, compute graphs, and physical expression executors, see [Physical Plan Construction](#4.3).

---

## Detail Pages

For more in-depth technical details, see the following child pages:
- [Expression DSL and IR](#4.1) — Explain `Expr` (DSL) to `AExpr` to IR conversion, expression arenas, expansion, traversal
- [Schema Inference and Type Checking](#4.2) — Detail `AExpr::to_field_impl`, schema inference, type coercion, supertypes, arithmetic type rules
- [Physical Plan Construction](#4.3) — Explain IR to `PhysNode` graph lowering and `PhysNode` to `ComputeNode` graph, plus physical expression executors and reductions

---

# Page: Expression DSL and IR

# Expression DSL and IR

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/polars-expr/src/dispatch/misc.rs](crates/polars-expr/src/dispatch/misc.rs)
- [crates/polars-expr/src/dispatch/mod.rs](crates/polars-expr/src/dispatch/mod.rs)
- [crates/polars-plan/src/dsl/expr/mod.rs](crates/polars-plan/src/dsl/expr/mod.rs)
- [crates/polars-plan/src/dsl/format.rs](crates/polars-plan/src/dsl/format.rs)
- [crates/polars-plan/src/dsl/function_expr/mod.rs](crates/polars-plan/src/dsl/function_expr/mod.rs)
- [crates/polars-plan/src/dsl/mod.rs](crates/polars-plan/src/dsl/mod.rs)
- [crates/polars-plan/src/plans/aexpr/function_expr/mod.rs](crates/polars-plan/src/plans/aexpr/function_expr/mod.rs)
- [crates/polars-plan/src/plans/aexpr/function_expr/schema.rs](crates/polars-plan/src/plans/aexpr/function_expr/schema.rs)
- [crates/polars-plan/src/plans/conversion/dsl_to_ir/expr_expansion.rs](crates/polars-plan/src/plans/conversion/dsl_to_ir/expr_expansion.rs)
- [crates/polars-plan/src/plans/conversion/dsl_to_ir/expr_to_ir.rs](crates/polars-plan/src/plans/conversion/dsl_to_ir/expr_to_ir.rs)
- [crates/polars-plan/src/plans/conversion/dsl_to_ir/functions.rs](crates/polars-plan/src/plans/conversion/dsl_to_ir/functions.rs)
- [crates/polars-plan/src/plans/conversion/ir_to_dsl.rs](crates/polars-plan/src/plans/conversion/ir_to_dsl.rs)
- [crates/polars-plan/src/plans/iterator.rs](crates/polars-plan/src/plans/iterator.rs)
- [crates/polars-plan/src/plans/visitor/expr.rs](crates/polars-plan/src/plans/visitor/expr.rs)
- [crates/polars-python/src/expr/general.rs](crates/polars-python/src/expr/general.rs)
- [crates/polars-python/src/lazyframe/visitor/expr_nodes.rs](crates/polars-python/src/lazyframe/visitor/expr_nodes.rs)

</details>



This document describes the Expression Domain Specific Language (DSL) and Intermediate Representation (IR) in Polars. The expression system is the core abstraction that allows users to describe computations on DataFrame columns in both Python and Rust, which are then converted into an optimized intermediate representation for execution.

For information about how expressions are evaluated during query execution, see [Expression Evaluation System](#4). For details on query planning and optimization, see [Query Planning and Optimization](#5.1).

## Overview

The expression system in Polars consists of three primary layers:

1.  `Expr` (DSL) - The user-facing domain specific language for building expressions (`crates/polars-plan/src/dsl/expr/mod.rs`) [crates/polars-plan/src/dsl/expr/mod.rs:58-193]().
2.  `AExpr` (Arena Expression) - Memory-efficient intermediate representation stored in arenas (`crates/polars-plan/src/plans/aexpr/mod.rs`) [crates/polars-plan/src/plans/aexpr/mod.rs:1-50]().
3.  `ExprIR` - Expression IR with additional context like output names and simplified nodes (`crates/polars-plan/src/plans/conversion/dsl_to_ir/expr_to_ir.rs`) [crates/polars-plan/src/plans/conversion/dsl_to_ir/expr_to_ir.rs:7-10]().

The conversion from DSL to IR happens during query planning, transforming user-friendly expression trees into a compact, optimized representation suitable for analysis and execution.

Title: Expression System Architecture Mapping Code Entities
```mermaid
graph TB
    subgraph "Python Layer"
        PyExpr["PyExpr<br/>(crates/polars-python/src/expr/mod.rs)"]
        UserCode["User Code<br/>df.select(col('a') + 1)"]
    end
    
    subgraph "DSL Layer"
        Expr["Expr<br/>(crates/polars-plan/src/dsl/expr/mod.rs)"]
        ExprVariants["Expr Variants<br/>Column, Literal, BinaryExpr,<br/>Function, Agg, etc."]
    end
    
    subgraph "IR Layer"
        AExpr["AExpr<br/>(crates/polars-plan/src/plans/aexpr/mod.rs)"]
        ExprIR["ExprIR<br/>(crates/polars-plan/src/plans/conversion/dsl_to_ir/expr_to_ir.rs)"]
        ExprArena["Arena&lt;AExpr&gt;<br/>(polars-utils/src/arena.rs)"]
    end
    
    subgraph "Conversion"
        ToExprIR["to_expr_ir()<br/>(crates/polars-plan/src/plans/conversion/dsl_to_ir/expr_to_ir.rs)"]
        ExprContext["ExprToIRContext<br/>(crates/polars-plan/src/plans/conversion/dsl_to_ir/expr_to_ir.rs)"]
    end
    
    UserCode --> PyExpr
    PyExpr --> Expr
    Expr --> ExprVariants
    Expr --> ToExprIR
    ToExprIR --> ExprContext
    ExprContext --> ExprArena
    ToExprIR --> AExpr
    ToExprIR --> ExprIR
    AExpr --> ExprArena
    ExprIR --> ExprArena
```
Sources: [crates/polars-plan/src/dsl/expr/mod.rs:58-193](), [crates/polars-plan/src/plans/conversion/dsl_to_ir/expr_to_ir.rs:51-116]()

## The Expression DSL (Expr)

The `Expr` enum is the user-facing expression DSL defined in the `polars-plan` crate (`crates/polars-plan/src/dsl/expr/mod.rs`). It represents a computation on DataFrame columns in a composable, tree-like structure. Python users interact with `PyExpr` (via PyO3 bindings), which wraps the Rust `Expr`.

### Expr Variants

The `Expr` enum contains numerous variants representing different expression types:

| Variant Category | Examples | Description |
| :--- | :--- | :--- |
| **Basic** | `Column`, `Literal` | Column references and literal values |
| **Binary Operations** | `BinaryExpr` | Arithmetic, comparison, logical operations |
| **Functions** | `Function` | Built-in and user-defined functions |
| **Aggregations** | `Agg` | Sum, mean, min, max, etc. |
| **Transformations** | `Cast`, `Sort`, `Filter` | Type casting and data manipulation |
| **Window** | `Window` | Window function expressions |
| **Structural** | `Alias`, `Explode` | Column renaming and structural operations |

Title: Expr Enum Variants Structure
```mermaid
graph TB
    Expr["Expr (enum)"]
    
    Expr --> Column["Column<br/>PlSmallStr"]
    Expr --> Literal["Literal<br/>LiteralValue"]
    Expr --> BinaryExpr["BinaryExpr<br/>left, op, right"]
    Expr --> Cast["Cast<br/>expr, dtype, options"]
    Expr --> Sort["Sort<br/>expr, options"]
    Expr --> Agg["Agg<br/>AggExpr"]
    Expr --> Function["Function<br/>FunctionExpr"]
    Expr --> Window["Over<br/>function, partition_by, order_by"]
    Expr --> Alias["Alias<br/>expr, name"]
    Expr --> Filter["Filter<br/>input, by"]
    Expr --> Ternary["Ternary<br/>predicate, truthy, falsy"]
    Expr --> Explode["Explode<br/>input, options"]
    
    BinaryExpr --> Operator["Operator<br/>Eq, NotEq, Lt, Gt,<br/>Plus, Minus, etc."]
```
Sources: [crates/polars-plan/src/dsl/expr/mod.rs:67-193](), [crates/polars-python/src/expr/general.rs:28-100]()

### Expression Construction

Expressions are built using chainable methods (`crates/polars-plan/src/dsl/mod.rs`). In Python, these are mapped to Rust via `PyExpr` methods (`crates/polars-python/src/expr/general.rs`). For example, `col("a").alias("b")` uses the `alias` method to wrap an existing expression.

Sources: [crates/polars-plan/src/dsl/mod.rs:145-152](), [crates/polars-python/src/expr/general.rs:98-100]()

## Arena-Based IR (AExpr)

`AExpr` is the arena-based intermediate representation of expressions. Unlike `Expr` which uses recursive pointers (`Box<Expr>` or `Arc<Expr>`), `AExpr` uses arena-allocated `Node` indices. This design is central to Polars' performance, enabling memory-efficient storage and fast optimization passes.

### AExpr Structure

Title: Expr to AExpr Arena Transformation
```mermaid
graph LR
    subgraph "Expr (DSL)"
        ExprTree["Expr::BinaryExpr {<br/>left: Arc&lt;Expr&gt;,<br/>op: Operator,<br/>right: Arc&lt;Expr&gt;<br/>}"]
    end
    
    subgraph "AExpr (Arena IR)"
        AExprNode["AExpr::BinaryExpr {<br/>left: Node,<br/>op: Operator,<br/>right: Node<br/>}"]
    end
    
    subgraph "Arena Memory"
        Arena["Arena&lt;AExpr&gt;"]
        Node0["[0]: AExpr::Column"]
        Node1["[1]: AExpr::Literal"]
        Node2["[2]: AExpr::BinaryExpr<br/>{left: 0, right: 1}"]
    end
    
    ExprTree -->|"to_expr_ir()"| AExprNode
    AExprNode --> Arena
    Arena --> Node0
    Arena --> Node1
    Arena --> Node2
    Node2 -.->|"references"| Node0
    Node2 -.->|"references"| Node1
```
Sources: [crates/polars-plan/src/plans/conversion/dsl_to_ir/expr_to_ir.rs:120-177]()

### Arena Allocation

The `Arena<AExpr>` is a contiguous memory pool. Child expressions are referenced by their `Node` index.
*   **Memory Efficiency**: Avoids individual heap allocations for every node.
*   **Traversal**: Optimization passes can iterate through the arena or use recursion without pointer chasing.

Sources: [crates/polars-plan/src/plans/conversion/dsl_to_ir/expr_to_ir.rs:118-124]()

## ExprIR - Expression IR with Context

`ExprIR` wraps a `Node` (pointing to an `AExpr`) with additional context needed during planning (`crates/polars-plan/src/plans/conversion/dsl_to_ir/expr_to_ir.rs`):

```rust
pub struct ExprIR {
    node: Node,
    output_name: OutputName,
}
```

The `output_name` tracks the intended column name (e.g., from an `Alias` or the original `Column` name).

Sources: [crates/polars-plan/src/plans/conversion/dsl_to_ir/expr_to_ir.rs:7-10]()

## Expression Conversion Pipeline

The conversion from `Expr` to `ExprIR` is handled by `to_expr_ir` (`crates/polars-plan/src/plans/conversion/dsl_to_ir/expr_to_ir.rs`).

Title: Expr to ExprIR Conversion Pipeline with Code Entities
```mermaid
graph TB
    subgraph "Input"
        ExprDSL["Expr<br/>(crates/polars-plan/src/dsl/expr/mod.rs)"]
    end
    
    subgraph "Conversion Context"
        Context["ExprToIRContext {<br/>arena: &mut Arena&lt;AExpr&gt;,<br/>schema: &Schema,<br/>...<br/>}"]
    end
    
    subgraph "Conversion Process"
        ToExprIR["to_expr_ir()"]
        RecursiveConvert["to_aexpr_impl()<br/>Recursive conversion"]
        AllocateNode["arena.add(aexpr)<br/>Allocate in arena"]
    end
    
    subgraph "Output"
        ExprIRResult["ExprIR {<br/>node: Node,<br/>output_name: OutputName<br/>}"]
    end
    
    ExprDSL --> ToExprIR
    Context --> ToExprIR
    ToExprIR --> RecursiveConvert
    RecursiveConvert --> AllocateNode
    AllocateNode --> ExprIRResult
```
Sources: [crates/polars-plan/src/plans/conversion/dsl_to_ir/expr_to_ir.rs:7-116]()

### Conversion Process

The conversion follows a recursive pattern in `to_aexpr_impl`:
1.  **Match on Expr variant**: e.g., `Expr::BinaryExpr` [crates/polars-plan/src/plans/conversion/dsl_to_ir/expr_to_ir.rs:166-176]().
2.  **Convert children**: Call `to_expr_ir` or `recurse_arc!` on `left` and `right` [crates/polars-plan/src/plans/conversion/dsl_to_ir/expr_to_ir.rs:167-168]().
3.  **Allocate AExpr**: Create `AExpr::BinaryExpr` using the returned `Node` indices [crates/polars-plan/src/plans/conversion/dsl_to_ir/expr_to_ir.rs:169-174]().
4.  **Add to arena**: Managed via `ExprToIRContext` [crates/polars-plan/src/plans/conversion/dsl_to_ir/expr_to_ir.rs:51-116]().

Sources: [crates/polars-plan/src/plans/conversion/dsl_to_ir/expr_to_ir.rs:120-208]()

## Function Expressions

Complex operations (like string manipulation or temporal logic) are encapsulated in `FunctionExpr` in the DSL (`crates/polars-plan/src/dsl/function_expr/mod.rs`) and `IRFunctionExpr` in the IR (`crates/polars-plan/src/plans/aexpr/function_expr/mod.rs`).

### Function Mapping

In the DSL, these are represented by the `Expr::Function` variant. During conversion (`crates/polars-plan/src/plans/conversion/dsl_to_ir/functions.rs`), they are lowered to `AExpr::Function` containing `IRFunctionExpr`. Schema and field resolution are handled via `get_field` implementations (`crates/polars-plan/src/plans/aexpr/function_expr/schema.rs`).

Sources: [crates/polars-plan/src/dsl/function_expr/mod.rs:89-109](), [crates/polars-plan/src/plans/aexpr/function_expr/mod.rs:102-122](), [crates/polars-plan/src/plans/conversion/dsl_to_ir/functions.rs:16-30](), [crates/polars-plan/src/plans/aexpr/function_expr/schema.rs:15-40]()

## Expression Arenas and Schema Inference

The `LazyFrame` holds logical plans (`DslPlan`), which are lowered to IR containing `Arena<AExpr>`. Schema inference determines the `DataType` of an expression's output using `AExpr::to_field_impl` or `IRFunctionExpr::get_field` against a schema context.

| Expression Type | Inference Rule |
| :--- | :--- |
| `Column` | Look up name in input `Schema` |
| `Literal` | Use the type of the `LiteralValue` |
| `BinaryExpr` | Compute supertype of left and right (e.g., `i32 + f64 -> f64`) |
| `Agg` | Same as input, or `List` of input type for `implode` |

Sources: [crates/polars-plan/src/plans/aexpr/function_expr/schema.rs:15-55](), [crates/polars-plan/src/plans/conversion/dsl_to_ir/expr_to_ir.rs:51-70]()

---

# Page: Schema Inference and Type Checking

# Schema Inference and Type Checking

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/polars-core/src/chunked_array/arithmetic/decimal.rs](crates/polars-core/src/chunked_array/arithmetic/decimal.rs)
- [crates/polars-core/src/chunked_array/arithmetic/mod.rs](crates/polars-core/src/chunked_array/arithmetic/mod.rs)
- [crates/polars-core/src/chunked_array/bitwise.rs](crates/polars-core/src/chunked_array/bitwise.rs)
- [crates/polars-core/src/chunked_array/ops/filter.rs](crates/polars-core/src/chunked_array/ops/filter.rs)
- [crates/polars-core/src/series/arithmetic/borrowed.rs](crates/polars-core/src/series/arithmetic/borrowed.rs)
- [crates/polars-core/src/series/arithmetic/mod.rs](crates/polars-core/src/series/arithmetic/mod.rs)
- [crates/polars-core/src/utils/supertype.rs](crates/polars-core/src/utils/supertype.rs)
- [crates/polars-ops/src/series/ops/floor_divide.rs](crates/polars-ops/src/series/ops/floor_divide.rs)
- [crates/polars-plan/src/dsl/function_expr/pow.rs](crates/polars-plan/src/dsl/function_expr/pow.rs)
- [crates/polars-plan/src/dsl/function_expr/trigonometry.rs](crates/polars-plan/src/dsl/function_expr/trigonometry.rs)
- [crates/polars-plan/src/plans/aexpr/equality.rs](crates/polars-plan/src/plans/aexpr/equality.rs)
- [crates/polars-plan/src/plans/aexpr/mod.rs](crates/polars-plan/src/plans/aexpr/mod.rs)
- [crates/polars-plan/src/plans/aexpr/schema.rs](crates/polars-plan/src/plans/aexpr/schema.rs)
- [crates/polars-plan/src/plans/aexpr/traverse.rs](crates/polars-plan/src/plans/aexpr/traverse.rs)
- [crates/polars-plan/src/plans/conversion/type_coercion/binary.rs](crates/polars-plan/src/plans/conversion/type_coercion/binary.rs)
- [crates/polars-plan/src/plans/conversion/type_coercion/mod.rs](crates/polars-plan/src/plans/conversion/type_coercion/mod.rs)
- [crates/polars-plan/src/plans/lit.rs](crates/polars-plan/src/plans/lit.rs)
- [crates/polars-plan/src/plans/optimizer/fused.rs](crates/polars-plan/src/plans/optimizer/fused.rs)
- [crates/polars-plan/src/plans/optimizer/simplify_expr/mod.rs](crates/polars-plan/src/plans/optimizer/simplify_expr/mod.rs)
- [crates/polars-plan/src/plans/optimizer/simplify_expr/simplify_functions.rs](crates/polars-plan/src/plans/optimizer/simplify_expr/simplify_functions.rs)
- [py-polars/tests/unit/datatypes/test_datatypes.py](py-polars/tests/unit/datatypes/test_datatypes.py)
- [py-polars/tests/unit/operations/arithmetic/test_arithmetic.py](py-polars/tests/unit/operations/arithmetic/test_arithmetic.py)
- [py-polars/tests/unit/operations/arithmetic/test_array.py](py-polars/tests/unit/operations/arithmetic/test_array.py)
- [py-polars/tests/unit/operations/arithmetic/test_list.py](py-polars/tests/unit/operations/arithmetic/test_list.py)
- [py-polars/tests/unit/series/test_all_any.py](py-polars/tests/unit/series/test_all_any.py)
- [py-polars/tests/unit/test_schema.py](py-polars/tests/unit/test_schema.py)

</details>



## Purpose and Scope

Schema inference and type checking in Polars determine the output data types of expressions **before query execution**. This system analyzes expression trees during the query planning phase, validates type compatibility between operations, applies type coercion rules, and reports type errors early. The result is both optimization opportunities and improved developer experience through early error detection.

For information about the expression IR structure itself, see [Expression DSL and IR](4.1). For the optimization passes that use schema information, see [Query Planning and Optimization](5.1).

Sources: [crates/polars-plan/src/plans/aexpr/schema.rs:30-47]()

## Core Architecture

Schema inference is implemented through the `to_field_impl()` method on `AExpr` nodes, which recursively determines the output `Field` (name and data type) for each expression based on an input schema.

### Key Components

```mermaid
graph TB
    subgraph "Type Inference System"
        ToFieldContext["ToFieldContext<br/>arena: Arena&lt;AExpr&gt;<br/>schema: Schema"]
        AExpr["AExpr Node"]
        Field["Field<br/>name: PlSmallStr<br/>dtype: DataType"]
    end
    
    subgraph "Supporting Systems"
        TypeRules["Type Rules<br/>try_get_supertype()<br/>get_arithmetic_field()<br/>get_truediv_field()"]
        FieldsMapper["FieldsMapper<br/>moment_dtype()<br/>var_dtype()"]
    end
    
    Input["Input Schema"] --> ToFieldContext
    AExpr --> ToFieldContext
    ToFieldContext --> Field
    TypeRules --> Field
    FieldsMapper --> Field
    
    Field --> Output["Output Schema"]
```

**Diagram: Core schema inference components**

Sources: [crates/polars-plan/src/plans/aexpr/schema.rs:18-28](), [crates/polars-plan/src/plans/aexpr/schema.rs:30-47]()

### ToFieldContext Structure

The `ToFieldContext` struct provides the execution context for type inference:

| Field | Type | Purpose |
|-------|------|---------|
| `arena` | `&Arena<AExpr>` | Arena storage for expression nodes |
| `schema` | `&Schema` | Input schema with column names and types |

This context is passed through recursive `to_field_impl()` calls, allowing child expressions to look up column types and traverse the expression tree efficiently.

Sources: [crates/polars-plan/src/plans/aexpr/schema.rs:18-28]()

### Main Entry Points

```mermaid
graph LR
    User["User Code"]
    
    subgraph "Public API"
        to_field["AExpr::to_field()"]
        to_dtype["AExpr::to_dtype()"]
    end
    
    subgraph "Implementation"
        to_field_impl["AExpr::to_field_impl()"]
    end
    
    User --> to_field
    User --> to_dtype
    to_field --> to_field_impl
    to_dtype --> to_field_impl
    
    to_field_impl --> Field["Field"]
    to_dtype --> DataType["DataType"]
```

**Diagram: Entry points for schema inference**

- `to_field()` - Returns complete `Field` with name and dtype [crates/polars-plan/src/plans/aexpr/schema.rs:37-39]()
- `to_dtype()` - Returns only the `DataType` [crates/polars-plan/src/plans/aexpr/schema.rs:31-33]()
- `to_field_impl()` - Internal recursive implementation marked with helper methods [crates/polars-plan/src/plans/aexpr/schema.rs:45-65]()

Sources: [crates/polars-plan/src/plans/aexpr/schema.rs:30-65]()

## Type Inference Process

The type inference algorithm performs a recursive descent through the expression tree, computing output types bottom-up from leaf nodes (columns, literals) to complex operations.

### Recursive Descent Algorithm

```mermaid
graph TD
    Start["Expression Root"] --> Check{AExpr Variant?}
    
    Check -->|Column| LookupSchema["Look up in input schema"]
    Check -->|Literal| ExtractType["Extract type from value"]
    Check -->|BinaryExpr| RecurseChildren["Recurse on left & right"]
    Check -->|Function| RecurseInputs["Recurse on all inputs"]
    Check -->|Agg| RecurseAgg["Recurse & apply agg rules"]
    Check -->|Cast| ApplyCast["Recurse & apply cast dtype"]
    
    LookupSchema --> Return["Return Field"]
    ExtractType --> Return
    RecurseChildren --> ApplyTypeRules["Apply type coercion rules"]
    RecurseInputs --> ApplyFuncRules["Apply function type rules"]
    RecurseAgg --> ApplyAggRules["Apply aggregation rules"]
    ApplyCast --> Return
    
    ApplyTypeRules --> Return
    ApplyFuncRules --> Return
    ApplyAggRules --> Return
```

**Diagram: Type inference algorithm flow**

Sources: [crates/polars-plan/src/plans/aexpr/schema.rs:68-175]()

### Expression Type Resolution

The `to_field_impl()` method handles each `AExpr` variant differently:

| Expression Type | Type Resolution Strategy |
|----------------|-------------------------|
| `Column(name)` | Look up name in `ctx.schema` [crates/polars-plan/src/plans/aexpr/schema.rs:121-124]() |
| `Literal(sv)` | Extract dtype from `LiteralValue` or `Series` [crates/polars-plan/src/plans/aexpr/schema.rs:146-149]() |
| `BinaryExpr` | Recurse on operands, apply operator-specific rules [crates/polars-plan/src/plans/aexpr/schema.rs:150-175]() |
| `Cast` | Return target dtype, validate source compatibility |
| `Explode` | Recurse and unwrap `List` or `Array` inner type [crates/polars-plan/src/plans/aexpr/schema.rs:110-120]() |

Sources: [crates/polars-plan/src/plans/aexpr/schema.rs:68-175]()

## Type Coercion Rules

Type coercion rules define how types interact in binary operations and determine the output type when operands have different types.

### Supertype Computation

The `get_supertype` and `try_get_supertype` functions in `polars-core` are the foundation of type coercion. They find a common type that two different types can be safely cast to.

```mermaid
graph TD
    ST["get_supertype(L, R)"]
    ST --> Same{L == R?}
    Same -->|Yes| ReturnL[Return L]
    Same -->|No| Match{Match L, R}
    
    Match --> Numeric["Numeric upcasting (e.g., i8, i32 -> i32)"]
    Match --> Float["Float upcasting (e.g., f32, f64 -> f64)"]
    Match --> Mixed["Int + Float -> Float"]
    Match --> Temporal["Temporal coercion"]
    Match --> List["List coercion (coerces inner types)"]
```

**Diagram: Supertype resolution logic**

Sources: [crates/polars-core/src/utils/supertype.rs:13-17](), [crates/polars-core/src/utils/supertype.rs:143-161]()

### Arithmetic Type Inference

The arithmetic field resolution methods used by `AExpr::to_field_impl` implement type coercion for arithmetic operators.

Key patterns in arithmetic type coercion:
1. **Numeric supertype**: Integer + Float → Float.
2. **Temporal arithmetic**: Date/Time ± Duration → Date/Time.
3. **Temporal subtraction**: Datetime - Datetime → Duration.
4. **List operations**: List op Scalar broadcasts scalar to list elements.

Sources: [crates/polars-plan/src/plans/aexpr/schema.rs:150-175]()

### True Division Type Inference

True division (`/` operator) always produces floating-point results or adjusted Decimals depending on input types.

Sources: [crates/polars-plan/src/plans/aexpr/schema.rs:171-172]()

## Aggregation Type Transformations

Aggregation expressions transform types based on the aggregation function:

| Aggregation | Input Type | Output Type |
|-------------|-----------|-------------|
| `Sum` | Numeric / Boolean | Upcast or integer/float result |
| `Mean`, `Median`, `Std` | Numeric | `Float64` |
| `Count`, `NUnique` | Any | `IDX_DTYPE` |
| `Implode` | `T` | `List<T>` |

Sources: [crates/polars-plan/src/plans/aexpr/schema.rs:68-175]()

## Type Coercion Optimization Rule

The `TypeCoercionRule` is an optimization pass that modifies the expression tree to insert explicit `Cast` nodes where necessary, or prune redundant ones.

```mermaid
graph TD
    Rule["TypeCoercionRule::optimize_expr"]
    Rule --> CastCheck{Is Cast?}
    CastCheck -->|Yes| Inline["Prune or update cast"]
    CastCheck -->|No| BinaryCheck{Is BinaryExpr?}
    
    BinaryCheck -->|Yes| ProcessBinary["process_binary()"]
```

**Diagram: Type Coercion Optimization Flow**

Sources: [crates/polars-plan/src/plans/conversion/type_coercion/mod.rs:114-130](), [crates/polars-plan/src/plans/conversion/type_coercion/mod.rs:131-190]()

### Binary Expression Processing

In binary expression optimization, the system determines if operands need casting to a supertype to ensure physical compatibility during execution.

1. Get types of left and right nodes using `to_dtype`.
2. Compute `get_supertype(left, right)`.
3. If types differ from supertype, wrap nodes in `AExpr::Cast`.

Sources: [crates/polars-plan/src/plans/conversion/type_coercion/mod.rs:88-105]()

## Schema Inference for Complex Expressions

### Struct Field Access

When accessing a field within a struct (`StructField`), the system looks up the `POLARS_STRUCTFIELDS` placeholder in the schema and searches the `DataType::Struct(fields)` vector for the matching field name.

Sources: [crates/polars-plan/src/plans/aexpr/schema.rs:125-145]()

## Error Handling and Validation

The `validate_expr` helper ensures that child nodes are valid before proceeding with parent inference. If `to_field_impl` fails on a child, the error propagates up.

Common errors caught:
- `ColumnNotFound`: Reference to a name not in the input schema [crates/polars-plan/src/plans/aexpr/schema.rs:121-124]().
- `InvalidOperation`: e.g., unexpected data types for operations.
- `SchemaMismatch`: Failure to find a common supertype for binary operations [crates/polars-core/src/utils/supertype.rs:13-17]().

Sources: [crates/polars-plan/src/plans/aexpr/schema.rs:14-16](), [crates/polars-core/src/utils/supertype.rs:13-17]()

---

# Page: Physical Plan Construction

# Physical Plan Construction

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/polars-expr/src/expressions/aggregation.rs](crates/polars-expr/src/expressions/aggregation.rs)
- [crates/polars-expr/src/expressions/alias.rs](crates/polars-expr/src/expressions/alias.rs)
- [crates/polars-expr/src/expressions/apply.rs](crates/polars-expr/src/expressions/apply.rs)
- [crates/polars-expr/src/expressions/binary.rs](crates/polars-expr/src/expressions/binary.rs)
- [crates/polars-expr/src/expressions/cast.rs](crates/polars-expr/src/expressions/cast.rs)
- [crates/polars-expr/src/expressions/column.rs](crates/polars-expr/src/expressions/column.rs)
- [crates/polars-expr/src/expressions/count.rs](crates/polars-expr/src/expressions/count.rs)
- [crates/polars-expr/src/expressions/filter.rs](crates/polars-expr/src/expressions/filter.rs)
- [crates/polars-expr/src/expressions/gather.rs](crates/polars-expr/src/expressions/gather.rs)
- [crates/polars-expr/src/expressions/group_iter.rs](crates/polars-expr/src/expressions/group_iter.rs)
- [crates/polars-expr/src/expressions/literal.rs](crates/polars-expr/src/expressions/literal.rs)
- [crates/polars-expr/src/expressions/mod.rs](crates/polars-expr/src/expressions/mod.rs)
- [crates/polars-expr/src/expressions/slice.rs](crates/polars-expr/src/expressions/slice.rs)
- [crates/polars-expr/src/expressions/ternary.rs](crates/polars-expr/src/expressions/ternary.rs)
- [crates/polars-expr/src/planner.rs](crates/polars-expr/src/planner.rs)
- [crates/polars-expr/src/reduce/any_all.rs](crates/polars-expr/src/reduce/any_all.rs)
- [crates/polars-expr/src/reduce/bitwise.rs](crates/polars-expr/src/reduce/bitwise.rs)
- [crates/polars-expr/src/reduce/convert.rs](crates/polars-expr/src/reduce/convert.rs)
- [crates/polars-expr/src/reduce/count.rs](crates/polars-expr/src/reduce/count.rs)
- [crates/polars-expr/src/reduce/first_last.rs](crates/polars-expr/src/reduce/first_last.rs)
- [crates/polars-expr/src/reduce/first_last_nonnull.rs](crates/polars-expr/src/reduce/first_last_nonnull.rs)
- [crates/polars-expr/src/reduce/mean.rs](crates/polars-expr/src/reduce/mean.rs)
- [crates/polars-expr/src/reduce/min_max.rs](crates/polars-expr/src/reduce/min_max.rs)
- [crates/polars-expr/src/reduce/mod.rs](crates/polars-expr/src/reduce/mod.rs)
- [crates/polars-expr/src/reduce/sum.rs](crates/polars-expr/src/reduce/sum.rs)
- [crates/polars-expr/src/reduce/var_std.rs](crates/polars-expr/src/reduce/var_std.rs)
- [crates/polars-ops/src/chunked_array/list/get.rs](crates/polars-ops/src/chunked_array/list/get.rs)
- [crates/polars-ops/src/series/ops/index.rs](crates/polars-ops/src/series/ops/index.rs)
- [crates/polars-stream/Cargo.toml](crates/polars-stream/Cargo.toml)
- [crates/polars-stream/src/nodes/mod.rs](crates/polars-stream/src/nodes/mod.rs)
- [crates/polars-stream/src/nodes/reduce.rs](crates/polars-stream/src/nodes/reduce.rs)
- [crates/polars-stream/src/physical_plan/fmt.rs](crates/polars-stream/src/physical_plan/fmt.rs)
- [crates/polars-stream/src/physical_plan/lower_expr.rs](crates/polars-stream/src/physical_plan/lower_expr.rs)
- [crates/polars-stream/src/physical_plan/lower_group_by.rs](crates/polars-stream/src/physical_plan/lower_group_by.rs)
- [crates/polars-stream/src/physical_plan/lower_ir.rs](crates/polars-stream/src/physical_plan/lower_ir.rs)
- [crates/polars-stream/src/physical_plan/mod.rs](crates/polars-stream/src/physical_plan/mod.rs)
- [crates/polars-stream/src/physical_plan/to_graph.rs](crates/polars-stream/src/physical_plan/to_graph.rs)
- [py-polars/tests/unit/operations/aggregation/test_aggregations.py](py-polars/tests/unit/operations/aggregation/test_aggregations.py)
- [py-polars/tests/unit/operations/aggregation/test_implode.py](py-polars/tests/unit/operations/aggregation/test_implode.py)
- [py-polars/tests/unit/operations/map/test_map_groups.py](py-polars/tests/unit/operations/map/test_map_groups.py)
- [py-polars/tests/unit/operations/test_gather.py](py-polars/tests/unit/operations/test_gather.py)

</details>



Physical plan construction is the process of converting the optimized Intermediate Representation (IR) into an executable physical plan for the streaming engine or the memory engine. This page focuses primarily on the streaming execution engine's physical planning, detailing how IR nodes are lowered into a `PhysNode` graph, transformed into a `ComputeNode` execution graph, and how physical expressions and reductions are constructed and executed.

For information about the IR and optimization passes that precede physical plan construction, see [Query Planning and Optimization](#5.1). For information about how the resulting `ComputeNode` graph is executed, see [Streaming Engine](#5.2).

## Physical Plan Representation

The physical plan uses core types defined in `polars-stream` to represent the computation graph as a directed acyclic graph (DAG) of operations:

- **`PhysNode`**: A node in the physical plan containing output schemas (`UnitVec<Arc<Schema>>`) and a `PhysNodeKind` variant specifying the operation. [crates/polars-stream/src/physical_plan/mod.rs:77-89]()
- **`PhysNodeKind`**: An enum representing different physical operations such as `Filter`, `Select`, `GroupBy`, `EquiJoin`, `InMemorySource`, etc. [crates/polars-stream/src/physical_plan/mod.rs:165-232]()
- **`PhysStream`**: A handle to a stream of data flowing through the physical plan, consisting of a `PhysNodeKey` and a port index. [crates/polars-stream/src/physical_plan/mod.rs:118-123]()
- **`PhysNodeKey`**: A type-safe key into a `SlotMap<PhysNodeKey, PhysNode>` that stores all physical nodes. [crates/polars-stream/src/physical_plan/mod.rs:62-65]()

### Physical Plan Storage Structure

Title: "Physical Plan Storage Structure"
```mermaid
graph TB
    subgraph "Code Entity Space"
        SlotMap["SlotMap<PhysNodeKey, PhysNode>"]
        PhysNode1["PhysNode\noutput_schemas: UnitVec<Arc<Schema>>\nkind: PhysNodeKind"]
        PhysNode2["PhysNode\noutput_schemas: UnitVec<Arc<Schema>>\nkind: PhysNodeKind"]
        PhysNodeKind["PhysNodeKind enum:\nFilter, Select, GroupBy,\nEquiJoin, InMemorySource, etc."]
        PhysStream1["PhysStream\nnode: PhysNodeKey\nport: usize"]
        PhysStream2["PhysStream\nnode: PhysNodeKey\nport: usize"]
    end
    
    SlotMap --> PhysNode1
    SlotMap --> PhysNode2
    PhysNode1 --> PhysNodeKind
    PhysNode2 --> PhysNodeKind
    PhysStream1 -.-> PhysNode1
    PhysStream2 -.-> PhysNode2
    PhysNodeKind --> PhysStream1
    PhysNodeKind --> PhysStream2
```
Sources: [crates/polars-stream/src/physical_plan/mod.rs:62-145]()

## IR to PhysNode Conversion

The entry point for lowering an IR tree into a physical plan is `lower_ir`, which recursively traverses the IR arena and constructs `PhysNode` entries in a `SlotMap`. [crates/polars-stream/src/physical_plan/lower_ir.rs:165-188]()

### Lowering Logic Flow

Title: "IR Lowering Flow"
```mermaid
graph LR
    subgraph "Code Entity Space"
        IR["IR Node Arena\n(Arena<IR>)"]
        LowerIR["lower_ir()\nRecursive Lowering"]
        ExprCache["ExprCache\nMemoized Properties"]
        SlotMap["SlotMap<PhysNodeKey, PhysNode>\nPhysical Plan Graph"]
    end
    
    IR --> LowerIR
    ExprCache --> LowerIR
    LowerIR --> SlotMap
```
Sources: [crates/polars-stream/src/physical_plan/lower_ir.rs:165-188](), [crates/polars-stream/src/physical_plan/lower_expr.rs:40-54]()

### Main Lowering Mechanisms

- **Recursive Processing**: Utilizes a helper macro inside `lower_ir` to recursively lower child nodes while managing the `disable_morsel_split` flag across the execution graph. [crates/polars-stream/src/physical_plan/lower_ir.rs:177-187]()
- **Schema Caching**: Uses a schema cache (`PlHashMap<Node, Arc<Schema>>`) to avoid redundant schema computations during lowering. [crates/polars-stream/src/physical_plan/lower_ir.rs:170]()
- **Expression Properties Analysis**: Evaluates expression traits such as elementwise compliance (`is_elementwise_rec_cached`), input independence (`is_input_independent_rec`), and length preservation via `ExprCache`. [crates/polars-stream/src/physical_plan/lower_expr.rs:40-141]()

Sources: [crates/polars-stream/src/physical_plan/lower_ir.rs:165-188](), [crates/polars-stream/src/physical_plan/lower_expr.rs:40-141]()

## PhysNode to ComputeNode Conversion

Once the `PhysNode` graph is constructed, `physical_plan_to_graph` converts it into an executable graph of `ComputeNode` instances (`Graph`) used by the streaming engine. [crates/polars-stream/src/physical_plan/to_graph.rs:79-97]()

### Conversion Pipeline

Title: "Physical Plan to Graph Conversion"
```mermaid
graph LR
    subgraph "Code Entity Space"
        PhysNodeGraph["SlotMap<PhysNodeKey, PhysNode>"]
        Ctx["GraphConversionContext\nexpr_arena, graph, phys_to_graph"]
        ToGraphRec["to_graph_rec()\nRecursive Mapping"]
        ComputeGraph["Graph<Box<dyn ComputeNode>>\nExecutable Streaming Graph"]
    end
    
    PhysNodeGraph --> Ctx
    Ctx --> ToGraphRec
    ToGraphRec --> ComputeGraph
```
Sources: [crates/polars-stream/src/physical_plan/to_graph.rs:70-97]()

## Physical Expression Executors and Reductions

During graph lowering and conversion, expressions (`ExprIR` or expression `Node` references) are converted into concrete executable physical expressions (`PhysicalExpr`) using expression planners.

### Physical Expression Creation

The core function for creating physical expressions from IR is `create_physical_expr` in `polars-expr/src/planner.rs`. It evaluates an `ExprIR`, handles aliases via `AliasExpr`, and recursively lowers inner `AExpr` nodes (`create_physical_expr_inner`). [crates/polars-expr/src/planner.rs:129-146]()

- **State Management**: `ExpressionConversionState` tracks execution settings such as threading allowances and window functions across expressions. [crates/polars-expr/src/planner.rs:90-127]()
- **Expression Types**: Supports physical expression implementations for binary operations, casts, literals, columns, window functions (`RollingExpr`, window frames), applies (`ApplyExpr`), and aggregations. [crates/polars-expr/src/expressions/mod.rs:1-26](), [crates/polars-expr/src/planner.rs:149-215]()

### Reductions and Group-By Aggregations

Reductions are handled via specialized structures in `polars-expr`, such as `GroupedReduction` and reduction converters (`into_reduction`), which map aggregate expressions to optimized execution kernels over chunks and groups. [crates/polars-expr/src/reduce/mod.rs](), [crates/polars-stream/src/physical_plan/to_graph.rs:11]()

- **Aggregation Context**: `AggregationContext` manages the state of aggregations (e.g., `AggregatedList`, `AggregatedScalar`, `NotAggregated`) along with group index mappings (`GroupPositions`) and lazy update strategies (`UpdateGroups`). [crates/polars-expr/src/expressions/mod.rs:64-156]()
- **Group-By Lowering**: Group-by operations in `build_group_by_stream` resolve into sorted group-bys, streaming hash group-bys, or in-memory fallback mechanisms (`build_group_by_fallback`) depending on node characteristics and data distribution. [crates/polars-stream/src/physical_plan/lower_group_by.rs:57-103]()

Sources: [crates/polars-expr/src/planner.rs:129-215](), [crates/polars-expr/src/expressions/mod.rs:64-156](), [crates/polars-stream/src/physical_plan/lower_group_by.rs:57-103]()

## ComputeNode Interface

All executable nodes in the streaming engine implement the `ComputeNode` trait, defining lifecycle and execution hooks:

| Method | Purpose | Source |
|--------|---------|--------|
| `name()` | Returns the node name for diagnostics and visualization. | [crates/polars-stream/src/nodes/mod.rs:77-79]() |
| `update_state()` | Resolves port states across input and output streams. | [crates/polars-stream/src/nodes/mod.rs:81-97]() |
| `is_memory_intensive_pipeline_blocker()` | Indicates if the node buffers significant state (e.g., joins, group-by). | [crates/polars-stream/src/nodes/mod.rs:99-103]() |
| `spawn()` | Spawns asynchronous tasks to process morsels through the node. | [crates/polars-stream/src/nodes/mod.rs:107-114]() |

Sources: [crates/polars-stream/src/nodes/mod.rs:77-123]()

## Physical Plan Visualization

Physical plans can be inspected and visualized as GraphViz diagrams via `visualize_plan` and `NodeStyle` styling rules:
- **`InMemoryFallback`**: Highlights operations falling back to the in-memory engine. [crates/polars-stream/src/physical_plan/fmt.rs:21-36]()
- **`MemoryIntensive`**: Highlights heavy pipeline blockers that buffer data. [crates/polars-stream/src/physical_plan/fmt.rs:22-47]()

Sources: [crates/polars-stream/src/physical_plan/fmt.rs:20-79]()

---

# Page: Query Engine

# Query Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/polars-plan/src/frame/opt_state.rs](crates/polars-plan/src/frame/opt_state.rs)
- [crates/polars-plan/src/plans/expr_ir.rs](crates/polars-plan/src/plans/expr_ir.rs)
- [crates/polars-plan/src/plans/optimizer/mod.rs](crates/polars-plan/src/plans/optimizer/mod.rs)
- [crates/polars-plan/src/plans/optimizer/predicate_pushdown/mod.rs](crates/polars-plan/src/plans/optimizer/predicate_pushdown/mod.rs)
- [crates/polars-plan/src/plans/optimizer/predicate_pushdown/utils.rs](crates/polars-plan/src/plans/optimizer/predicate_pushdown/utils.rs)
- [crates/polars-plan/src/plans/optimizer/projection_pushdown/mod.rs](crates/polars-plan/src/plans/optimizer/projection_pushdown/mod.rs)
- [crates/polars-plan/src/plans/optimizer/slice_pushdown_expr.rs](crates/polars-plan/src/plans/optimizer/slice_pushdown_expr.rs)
- [crates/polars-plan/src/plans/optimizer/slice_pushdown_lp.rs](crates/polars-plan/src/plans/optimizer/slice_pushdown_lp.rs)
- [crates/polars-python/src/lazyframe/optflags.rs](crates/polars-python/src/lazyframe/optflags.rs)
- [crates/polars-stream/src/nodes/multiplexer.rs](crates/polars-stream/src/nodes/multiplexer.rs)
- [crates/polars-stream/src/nodes/negative_slice.rs](crates/polars-stream/src/nodes/negative_slice.rs)
- [py-polars/src/polars/lazyframe/opt_flags.py](py-polars/src/polars/lazyframe/opt_flags.py)
- [py-polars/tests/unit/lazyframe/test_optimizations.py](py-polars/tests/unit/lazyframe/test_optimizations.py)
- [py-polars/tests/unit/lazyframe/test_projections.py](py-polars/tests/unit/lazyframe/test_projections.py)
- [py-polars/tests/unit/operations/test_slice.py](py-polars/tests/unit/operations/test_slice.py)

</details>



The query engine is responsible for planning, optimizing, and executing queries in Polars. It transforms user-facing logical plans (`DslPlan`) into optimized intermediate representations (`IR`), generates physical execution plans, and dispatches execution to either the in-memory or streaming engine.

Sources: [crates/polars-plan/src/plans/optimizer/mod.rs:101-112]()

---

## 5.1. Query Planning and Optimization

Query planning and optimization involve converting high-level user queries into optimized execution graphs. The optimization framework operates on the Intermediate Representation (`IR`) via a `StackOptimizer` driven by `OptFlags` [crates/polars-plan/src/plans/optimizer/mod.rs:104-117, crates/polars-plan/src/frame/opt_state.rs:14-57](). Core passes include predicate pushdown, projection pushdown, slice pushdown, common subplan and subexpression elimination (CSE/CSPE), and join reordering [crates/polars-plan/src/plans/optimizer/mod.rs:13-24, crates/polars-plan/src/frame/opt_state.rs:14-57]().

For details on DslPlan to IR conversion, optimization passes, and optimization flags, see [Query Planning and Optimization](#5.1).

```mermaid
graph TD
    subgraph "Optimization Passes [crates/polars-plan/src/plans/optimizer/mod.rs]"
        Opt["optimize() [crates/polars-plan/src/plans/optimizer/mod.rs:104]"] --> PP["PredicatePushDown [crates/polars-plan/src/plans/optimizer/predicate_pushdown/mod.rs:23]"]
        PP --> PrP["ProjectionPushDown [crates/polars-plan/src/plans/optimizer/projection_pushdown/mod.rs:40]"]
        PrP --> SP["SlicePushDown [crates/polars-plan/src/plans/optimizer/slice_pushdown_lp.rs:12]"]
        SP --> CSE["CommonSubExprOptimizer [crates/polars-plan/src/plans/optimizer/cse/]"]
    end
```
Sources: [crates/polars-plan/src/plans/optimizer/mod.rs:104-117](), [crates/polars-plan/src/plans/optimizer/predicate_pushdown/mod.rs:23-39](), [crates/polars-plan/src/plans/optimizer/projection_pushdown/mod.rs:40-42](), [crates/polars-plan/src/plans/optimizer/slice_pushdown_lp.rs:12-20](), [crates/polars-frame/src/opt_state.rs:14-57]()

---

## 5.2. Streaming Engine

The streaming execution engine provides morsel-based, out-of-core processing designed to handle datasets that exceed available RAM [crates/polars-stream/src/nodes/multiplexer.rs:4-13](). It constructs a dataflow graph of `ComputeNode` instances connected by typed channels, managing concurrency via `TaskScope` and supporting spilling intermediate states to disk [crates/polars-stream/src/nodes/multiplexer.rs:101-108]().

For details on morsel-based processing, streaming nodes, and out-of-core spilling, see [Streaming Engine](#5.2).

```mermaid
graph TD
    subgraph "Streaming Architecture [crates/polars-stream/src/]"
        Multiplexer["MultiplexerNode [crates/polars-stream/src/nodes/multiplexer.rs:24]"] --> Compute["ComputeNode [crates/polars-stream/src/nodes/multiplexer.rs:36]"]
        Compute --> Spill["SpillFrame [crates/polars-stream/src/nodes/multiplexer.rs:4]"]
    end
```
Sources: [crates/polars-stream/src/nodes/multiplexer.rs:4-40](), [crates/polars-stream/src/nodes/multiplexer.rs:101-108]()

---

## 5.3. Memory Engine

The in-memory execution engine materializes entire query results within RAM, offering simpler scheduling and lower overhead for datasets that fit comfortably in memory. It lowers the optimized `IR` plan into physical executors and node visitors, executing operations directly on `ChunkedArray`, `Series`, and `DataFrame` structures.

For details on the in-memory IR planner, executors, node visitors, and engine fallback mechanics, see [Memory Engine](#5.3).

```mermaid
graph TD
    subgraph "Memory Engine Pipeline"
        IRNode["Optimized IR"] --> Planner["IR Planner"]
        Planner --> Executors["Physical Executors"]
        Executors --> Materialize["DataFrame Result"]
    end
```
Sources: [crates/polars-plan/src/plans/optimizer/mod.rs:101-112]()

---

# Page: Query Planning and Optimization

# Query Planning and Optimization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/polars-lazy/src/tests/cse.rs](crates/polars-lazy/src/tests/cse.rs)
- [crates/polars-lazy/src/tests/optimization_checks.rs](crates/polars-lazy/src/tests/optimization_checks.rs)
- [crates/polars-lazy/src/tests/predicate_queries.rs](crates/polars-lazy/src/tests/predicate_queries.rs)
- [crates/polars-lazy/src/tests/projection_queries.rs](crates/polars-lazy/src/tests/projection_queries.rs)
- [crates/polars-ops/src/series/ops/is_in.rs](crates/polars-ops/src/series/ops/is_in.rs)
- [crates/polars-plan/src/frame/opt_state.rs](crates/polars-plan/src/frame/opt_state.rs)
- [crates/polars-plan/src/plans/aexpr/canonical.rs](crates/polars-plan/src/plans/aexpr/canonical.rs)
- [crates/polars-plan/src/plans/aexpr/evaluate.rs](crates/polars-plan/src/plans/aexpr/evaluate.rs)
- [crates/polars-plan/src/plans/aexpr/hash.rs](crates/polars-plan/src/plans/aexpr/hash.rs)
- [crates/polars-plan/src/plans/aexpr/or_factoring.rs](crates/polars-plan/src/plans/aexpr/or_factoring.rs)
- [crates/polars-plan/src/plans/aexpr/predicates/column_expr.rs](crates/polars-plan/src/plans/aexpr/predicates/column_expr.rs)
- [crates/polars-plan/src/plans/aexpr/predicates/mod.rs](crates/polars-plan/src/plans/aexpr/predicates/mod.rs)
- [crates/polars-plan/src/plans/aexpr/predicates/skip_batches.rs](crates/polars-plan/src/plans/aexpr/predicates/skip_batches.rs)
- [crates/polars-plan/src/plans/aexpr/properties/general.rs](crates/polars-plan/src/plans/aexpr/properties/general.rs)
- [crates/polars-plan/src/plans/conversion/dsl_to_ir/concat.rs](crates/polars-plan/src/plans/conversion/dsl_to_ir/concat.rs)
- [crates/polars-plan/src/plans/conversion/dsl_to_ir/utils.rs](crates/polars-plan/src/plans/conversion/dsl_to_ir/utils.rs)
- [crates/polars-plan/src/plans/conversion/type_coercion/is_in.rs](crates/polars-plan/src/plans/conversion/type_coercion/is_in.rs)
- [crates/polars-plan/src/plans/expr_ir.rs](crates/polars-plan/src/plans/expr_ir.rs)
- [crates/polars-plan/src/plans/ir/canonical.rs](crates/polars-plan/src/plans/ir/canonical.rs)
- [crates/polars-plan/src/plans/optimizer/collect_members.rs](crates/polars-plan/src/plans/optimizer/collect_members.rs)
- [crates/polars-plan/src/plans/optimizer/cse/cache_states.rs](crates/polars-plan/src/plans/optimizer/cse/cache_states.rs)
- [crates/polars-plan/src/plans/optimizer/cse/csee.rs](crates/polars-plan/src/plans/optimizer/cse/csee.rs)
- [crates/polars-plan/src/plans/optimizer/cse/cspe.rs](crates/polars-plan/src/plans/optimizer/cse/cspe.rs)
- [crates/polars-plan/src/plans/optimizer/cse/mod.rs](crates/polars-plan/src/plans/optimizer/cse/mod.rs)
- [crates/polars-plan/src/plans/optimizer/cse/split_select.rs](crates/polars-plan/src/plans/optimizer/cse/split_select.rs)
- [crates/polars-plan/src/plans/optimizer/deep_copy.rs](crates/polars-plan/src/plans/optimizer/deep_copy.rs)
- [crates/polars-plan/src/plans/optimizer/join_order/cluster.rs](crates/polars-plan/src/plans/optimizer/join_order/cluster.rs)
- [crates/polars-plan/src/plans/optimizer/join_order/enumerate.rs](crates/polars-plan/src/plans/optimizer/join_order/enumerate.rs)
- [crates/polars-plan/src/plans/optimizer/join_order/mod.rs](crates/polars-plan/src/plans/optimizer/join_order/mod.rs)
- [crates/polars-plan/src/plans/optimizer/join_order/rebuild.rs](crates/polars-plan/src/plans/optimizer/join_order/rebuild.rs)
- [crates/polars-plan/src/plans/optimizer/join_pushthrough.rs](crates/polars-plan/src/plans/optimizer/join_pushthrough.rs)
- [crates/polars-plan/src/plans/optimizer/join_utils.rs](crates/polars-plan/src/plans/optimizer/join_utils.rs)
- [crates/polars-plan/src/plans/optimizer/mod.rs](crates/polars-plan/src/plans/optimizer/mod.rs)
- [crates/polars-plan/src/plans/optimizer/predicate_pushdown/mod.rs](crates/polars-plan/src/plans/optimizer/predicate_pushdown/mod.rs)
- [crates/polars-plan/src/plans/optimizer/predicate_pushdown/utils.rs](crates/polars-plan/src/plans/optimizer/predicate_pushdown/utils.rs)
- [crates/polars-plan/src/plans/optimizer/projection_pushdown/mod.rs](crates/polars-plan/src/plans/optimizer/projection_pushdown/mod.rs)
- [crates/polars-plan/src/plans/optimizer/slice_pushdown_expr.rs](crates/polars-plan/src/plans/optimizer/slice_pushdown_expr.rs)
- [crates/polars-plan/src/plans/optimizer/slice_pushdown_lp.rs](crates/polars-plan/src/plans/optimizer/slice_pushdown_lp.rs)
- [crates/polars-plan/src/plans/options.rs](crates/polars-plan/src/plans/options.rs)
- [crates/polars-plan/src/plans/prune.rs](crates/polars-plan/src/plans/prune.rs)
- [crates/polars-plan/src/plans/stats/mod.rs](crates/polars-plan/src/plans/stats/mod.rs)
- [crates/polars-plan/src/plans/stats/node.rs](crates/polars-plan/src/plans/stats/node.rs)
- [crates/polars-plan/src/plans/visitor/mod.rs](crates/polars-plan/src/plans/visitor/mod.rs)
- [crates/polars-plan/src/utils.rs](crates/polars-plan/src/utils.rs)
- [crates/polars-python/src/lazyframe/optflags.rs](crates/polars-python/src/lazyframe/optflags.rs)
- [crates/polars-stream/src/nodes/multiplexer.rs](crates/polars-stream/src/nodes/multiplexer.rs)
- [crates/polars-stream/src/nodes/negative_slice.rs](crates/polars-stream/src/nodes/negative_slice.rs)
- [crates/polars-utils/src/unique_id.rs](crates/polars-utils/src/unique_id.rs)
- [crates/polars/tests/it/core/joins.rs](crates/polars/tests/it/core/joins.rs)
- [crates/polars/tests/it/lazy/expressions/apply.rs](crates/polars/tests/it/lazy/expressions/apply.rs)
- [crates/polars/tests/it/lazy/expressions/arity.rs](crates/polars/tests/it/lazy/expressions/arity.rs)
- [crates/polars/tests/it/lazy/expressions/window.rs](crates/polars/tests/it/lazy/expressions/window.rs)
- [crates/polars/tests/it/lazy/predicate_queries.rs](crates/polars/tests/it/lazy/predicate_queries.rs)
- [crates/polars/tests/it/lazy/projection_queries.rs](crates/polars/tests/it/lazy/projection_queries.rs)
- [crates/polars/tests/it/lazy/queries.rs](crates/polars/tests/it/lazy/queries.rs)
- [docs/source/src/rust/user-guide/expressions/structs.rs](docs/source/src/rust/user-guide/expressions/structs.rs)
- [docs/source/src/rust/user-guide/expressions/window.rs](docs/source/src/rust/user-guide/expressions/window.rs)
- [py-polars/src/polars/lazyframe/opt_flags.py](py-polars/src/polars/lazyframe/opt_flags.py)
- [py-polars/tests/unit/io/test_skip_batch_predicate.py](py-polars/tests/unit/io/test_skip_batch_predicate.py)
- [py-polars/tests/unit/lazyframe/test_cse.py](py-polars/tests/unit/lazyframe/test_cse.py)
- [py-polars/tests/unit/lazyframe/test_join_order.py](py-polars/tests/unit/lazyframe/test_join_order.py)
- [py-polars/tests/unit/lazyframe/test_join_pushthrough.py](py-polars/tests/unit/lazyframe/test_join_pushthrough.py)
- [py-polars/tests/unit/lazyframe/test_optimizations.py](py-polars/tests/unit/lazyframe/test_optimizations.py)
- [py-polars/tests/unit/lazyframe/test_predicates.py](py-polars/tests/unit/lazyframe/test_predicates.py)
- [py-polars/tests/unit/lazyframe/test_projections.py](py-polars/tests/unit/lazyframe/test_projections.py)
- [py-polars/tests/unit/operations/test_index_of.py](py-polars/tests/unit/operations/test_index_of.py)
- [py-polars/tests/unit/operations/test_is_in.py](py-polars/tests/unit/operations/test_is_in.py)
- [py-polars/tests/unit/operations/test_slice.py](py-polars/tests/unit/operations/test_slice.py)

</details>



## Purpose and Scope

This document describes the query planning and optimization system in Polars, which transforms high-level query expressions (`DslPlan`) into optimized intermediate representations (`IR`) ready for execution. This system sits between query construction (see [LazyFrame](#2.3)) and physical execution (see [Physical Plan Construction](#4.3), [Streaming Engine](#5.2)).

The optimization phase applies transformations such as projection pushdown, predicate pushdown, type coercion, and common subexpression elimination to minimize computation and data movement during query execution.

---

## Overview

Query optimization in Polars operates on two main representations:

| Representation | Purpose | Arena Storage |
|---------------|---------|---------------|
| **DslPlan** | User-facing logical plan with high-level operations | Not arena-based |
| **IR** | Optimized intermediate representation for execution | Stored in `Arena<IR>` and `Arena<AExpr>` |

The optimization process converts `DslPlan` to `IR` while applying optimization passes controlled by `OptFlags`. The core conversion function is `to_alp` (DSL to ALP/IR), which stands for "to Arena Logical Plan".

**Query Optimization Flow**

```mermaid
flowchart TB
    DslPlan["DslPlan"]
    OptFlags["OptFlags"]
    to_alp["to_alp()"]
    ConversionOptimizer["ConversionOptimizer"]
    IRPlan["IR Plan"]
    Optimizer["optimize()"]
    OptimizedIR["Optimized IR"]
    ScanPredicateCallback["apply_scan_predicate_to_scan_ir"]
    
    DslPlan --> to_alp
    OptFlags --> to_alp
    OptFlags --> Optimizer
    to_alp --> ConversionOptimizer
    ConversionOptimizer --> IRPlan
    IRPlan --> Optimizer
    ScanPredicateCallback --> Optimizer
    Optimizer --> OptimizedIR
    
    Optimizer -.-> ProjectionPushdown["ProjectionPushDown"]
    Optimizer -.-> PredicatePushdown["PredicatePushDown"]
    Optimizer -.-> TypeCoercion["TypeCoercionRule"]
    Optimizer -.-> CSE["CommonSubExprOptimizer"]
    Optimizer -.-> SlicePushdown["SlicePushDown"]
```

Sources: [crates/polars-plan/src/plans/optimizer/mod.rs:103-111](), [crates/polars-plan/src/plans/optimizer/mod.rs:125-129]()

---

## DSL to IR Conversion (`to_alp`)

The `to_alp` function is the primary entry point for converting `DslPlan` to `IR`. It performs the initial conversion along with expression-level optimizations.

**Conversion Architecture**

```mermaid
flowchart TB
    DslPlan["DslPlan"]
    to_alp["to_alp()"]
    DslConversionContext["DslConversionContext"]
    to_alp_impl["to_alp_impl()"]
    ConversionOptimizer["ConversionOptimizer"]
    IRPlan["IRPlan"]
    
    DslPlan --> to_alp
    to_alp --> to_alp_impl
    to_alp_impl --> ConversionOptimizer
    ConversionOptimizer --> IRPlan
```

Sources: [crates/polars-plan/src/plans/optimizer/mod.rs:125-129]()

---

## OptFlags: Controlling Optimizations

The `OptFlags` bitflags structure controls which optimizations are applied during query planning [crates/polars-plan/src/frame/opt_state.rs]().

**Available Optimization Flags**

| Flag | Purpose |
|------|---------|
| `PROJECTION_PUSHDOWN` | Push column selections down to data sources |
| `PREDICATE_PUSHDOWN` | Push filters down to data sources |
| `TYPE_COERCION` | Automatically coerce types for operations |
| `SIMPLIFY_EXPR` | Simplify constant expressions |
| `SLICE_PUSHDOWN` | Push limit/offset operations down |
| `COMM_SUBPLAN_ELIM` | Eliminate duplicate subplans (CSPE) |
| `COMM_SUBEXPR_ELIM` | Eliminate duplicate subexpressions (CSEE) |
| `CLUSTER_WITH_COLUMNS` | Cluster with_columns operations |

Sources: [crates/polars-plan/src/plans/optimizer/mod.rs:62-62](), [crates/polars-plan/src/plans/optimizer/mod.rs:125-129]()

---

## Optimization Passes

After DSL to IR conversion, the `optimize()` function applies plan-level optimizations [crates/polars-plan/src/plans/optimizer/mod.rs:103](). These transformations restructure the IR to minimize computation and data movement.

**Main Optimization Pass Orchestration**

The `optimize()` function in `crates/polars-plan/src/plans/optimizer/mod.rs` orchestrates passes in a specific order:

| Pass | Logic / Struct | Flag |
|------|--------------|-----------|
| Common Subplan Elimination | `CommonSubPlanOptimizer` | `COMM_SUBPLAN_ELIM` |
| Slice Pushdown (Plan) | `SlicePushDown` | `SLICE_PUSHDOWN` |
| Predicate Pushdown | `PredicatePushDown` | `PREDICATE_PUSHDOWN` |
| Projection Pushdown | `ProjectionPushDown` | `PROJECTION_PUSHDOWN` |
| Common Subexpression Elim | `CommonSubExprOptimizer` | `COMM_SUBEXPR_ELIM` |

Sources: [crates/polars-plan/src/plans/optimizer/mod.rs:103-111](), [crates/polars-plan/src/plans/optimizer/mod.rs:157-175](), [crates/polars-plan/src/plans/optimizer/mod.rs:180-197](), [crates/polars-plan/src/plans/optimizer/mod.rs:62-62]()

### Projection Pushdown

The `ProjectionPushDown` optimizer pushes column selection operations as close to data sources as possible [crates/polars-plan/src/plans/optimizer/projection_pushdown/mod.rs:40](). It tracks required columns through the plan tree using `ProjectionPushdownVisitor` and updates `Scan` nodes to read only necessary fields.

**Implementation Details**
- **Context**: Maintained via `ProjectionPushdownVisitor` interacting with `Arena<IR>` and `Arena<AExpr>` [crates/polars-plan/src/plans/optimizer/projection_pushdown/mod.rs:109-124]().
- **Scan Optimization**: Extracts required columns per scan node.
- **Cache Handling**: Ensures cache inputs point to optimized input nodes [crates/polars-plan/src/plans/optimizer/projection_pushdown/mod.rs:93-107]().

Sources: [crates/polars-plan/src/plans/optimizer/projection_pushdown/mod.rs:40-107](), [crates/polars-plan/src/plans/optimizer/projection_pushdown/mod.rs:109-124]()

### Predicate Pushdown

The `PredicatePushDown` optimizer pushes `Filter` nodes down the IR graph [crates/polars-plan/src/plans/optimizer/predicate_pushdown/mod.rs:23]().

**Key Logic:**
- **Pushdown Eligibility**: Determines via `pushdown_eligibility` whether a predicate can pass through a node [crates/polars-plan/src/plans/optimizer/predicate_pushdown/mod.rs:115-124]().
- **Alias Renaming**: Updates column references in predicates when passed past alias or rename boundaries [crates/polars-plan/src/plans/optimizer/predicate_pushdown/mod.rs:139-143]().
- **Blocking**: Controlled by `caches_pass_allowance` and `maintain_errors` flags [crates/polars-plan/src/plans/optimizer/predicate_pushdown/mod.rs:23-39]().

Sources: [crates/polars-plan/src/plans/optimizer/predicate_pushdown/mod.rs:23-59](), [crates/polars-plan/src/plans/optimizer/predicate_pushdown/mod.rs:115-149]()

### Slice Pushdown

`SlicePushDown` pushes limit and offset operations down [crates/polars-plan/src/plans/optimizer/slice_pushdown_lp.rs:12]().

**Rules for Pushdown:**
- **Projections**: Evaluated via `can_pushdown_slice_past_projections` to verify elementwise constraints and column dependencies [crates/polars-plan/src/plans/optimizer/slice_pushdown_lp.rs:95-151]().
- **Combining**: Multiple nested slices are combined into a single state using `combine_outer_inner_slice` [crates/polars-plan/src/plans/optimizer/slice_pushdown_lp.rs:56-87]().

Sources: [crates/polars-plan/src/plans/optimizer/slice_pushdown_lp.rs:12-38](), [crates/polars-plan/src/plans/optimizer/slice_pushdown_lp.rs:56-87](), [crates/polars-plan/src/plans/optimizer/slice_pushdown_lp.rs:95-151]()

### Common Subexpression Elimination (CSE)

CSE deduplicates computations. It is split into:
1. **Common Subplan Elimination (CSPE)**: Finds duplicate `Scan` nodes via `common_subplan_elimination` and replaces them with a `Cache` node [crates/polars-plan/src/plans/optimizer/mod.rs:168-174]().
2. **Common Subexpression Elimination (CSEE)**: Finds identical `AExpr` trees within a single node and computes them once [crates/polars-plan/src/plans/optimizer/mod.rs:128-131]().

Sources: [crates/polars-plan/src/plans/optimizer/mod.rs:128-131](), [crates/polars-plan/src/plans/optimizer/mod.rs:168-174]()

---

## StackOptimizer and OptimizationRule

The `StackOptimizer` applies expression-level optimizations using a fixed-point iteration loop [crates/polars-plan/src/plans/optimizer/mod.rs:57]().

**Architecture**

```mermaid
classDiagram
    class StackOptimizer {
        +optimize_loop()
    }
    
    class OptimizationRule {
        <<trait>>
        +optimize_expr()
    }
    
    class SimplifyExprRule {
        +optimize_expr()
    }
    
    class SimplifyBooleanRule {
        +optimize_expr()
    }
    
    StackOptimizer --> OptimizationRule: executes
    SimplifyExprRule ..|> OptimizationRule
    SimplifyBooleanRule ..|> OptimizationRule
```

Sources: [crates/polars-plan/src/plans/optimizer/mod.rs:52-57]()

---

## Key Code Entities

| Entity | Role | Location |
|--------|------|----------|
| `optimize` | Main orchestration function for all IR optimizations | [crates/polars-plan/src/plans/optimizer/mod.rs:103-111]() |
| `ProjectionPushDown` | Logic for pushing column selection to sources | [crates/polars-plan/src/plans/optimizer/projection_pushdown/mod.rs:40-107]() |
| `PredicatePushDown` | Logic for pushing filters to sources | [crates/polars-plan/src/plans/optimizer/predicate_pushdown/mod.rs:23-59]() |
| `SlicePushDown` | Logic for pushing limits/offsets | [crates/polars-plan/src/plans/optimizer/slice_pushdown_lp.rs:12-38]() |
| `StackOptimizer` | Driver for expression-level `OptimizationRule`s | [crates/polars-plan/src/plans/optimizer/stack_opt.rs]() |
| `OptFlags` | Bitflags defining enabled optimizations | [crates/polars-plan/src/frame/opt_state.rs]() |

Sources: [crates/polars-plan/src/plans/optimizer/mod.rs:103-111](), [crates/polars-plan/src/plans/optimizer/projection_pushdown/mod.rs:40-107](), [crates/polars-plan/src/plans/optimizer/predicate_pushdown/mod.rs:23-59](), [crates/polars-plan/src/plans/optimizer/slice_pushdown_lp.rs:12-38]()

---

# Page: Streaming Engine

# Streaming Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/polars-config/src/file_advice.rs](crates/polars-config/src/file_advice.rs)
- [crates/polars-config/src/lib.rs](crates/polars-config/src/lib.rs)
- [crates/polars-config/src/parse.rs](crates/polars-config/src/parse.rs)
- [crates/polars-expr/src/groups/binview.rs](crates/polars-expr/src/groups/binview.rs)
- [crates/polars-expr/src/groups/mod.rs](crates/polars-expr/src/groups/mod.rs)
- [crates/polars-expr/src/groups/row_encoded.rs](crates/polars-expr/src/groups/row_encoded.rs)
- [crates/polars-expr/src/groups/single_key.rs](crates/polars-expr/src/groups/single_key.rs)
- [crates/polars-expr/src/hash_keys.rs](crates/polars-expr/src/hash_keys.rs)
- [crates/polars-expr/src/hot_groups/binview.rs](crates/polars-expr/src/hot_groups/binview.rs)
- [crates/polars-expr/src/hot_groups/fixed_index_table.rs](crates/polars-expr/src/hot_groups/fixed_index_table.rs)
- [crates/polars-expr/src/hot_groups/mod.rs](crates/polars-expr/src/hot_groups/mod.rs)
- [crates/polars-expr/src/hot_groups/row_encoded.rs](crates/polars-expr/src/hot_groups/row_encoded.rs)
- [crates/polars-expr/src/hot_groups/single_key.rs](crates/polars-expr/src/hot_groups/single_key.rs)
- [crates/polars-expr/src/idx_table/binview.rs](crates/polars-expr/src/idx_table/binview.rs)
- [crates/polars-expr/src/idx_table/mod.rs](crates/polars-expr/src/idx_table/mod.rs)
- [crates/polars-expr/src/idx_table/row_encoded.rs](crates/polars-expr/src/idx_table/row_encoded.rs)
- [crates/polars-expr/src/lib.rs](crates/polars-expr/src/lib.rs)
- [crates/polars-io/src/utils/byte_source/dio_align.rs](crates/polars-io/src/utils/byte_source/dio_align.rs)
- [crates/polars-io/src/utils/byte_source/direct_io.rs](crates/polars-io/src/utils/byte_source/direct_io.rs)
- [crates/polars-ooc/Cargo.toml](crates/polars-ooc/Cargo.toml)
- [crates/polars-ooc/src/global_alloc.rs](crates/polars-ooc/src/global_alloc.rs)
- [crates/polars-ooc/src/lib.rs](crates/polars-ooc/src/lib.rs)
- [crates/polars-ooc/src/memory_manager.rs](crates/polars-ooc/src/memory_manager.rs)
- [crates/polars-ooc/src/spill_context/mod.rs](crates/polars-ooc/src/spill_context/mod.rs)
- [crates/polars-ooc/src/spill_context/stats.rs](crates/polars-ooc/src/spill_context/stats.rs)
- [crates/polars-ooc/src/spill_frame.rs](crates/polars-ooc/src/spill_frame.rs)
- [crates/polars-ooc/src/spill_token.rs](crates/polars-ooc/src/spill_token.rs)
- [crates/polars-ops/src/frame/join/merge_sorted.rs](crates/polars-ops/src/frame/join/merge_sorted.rs)
- [crates/polars-plan/src/plans/aexpr/builder.rs](crates/polars-plan/src/plans/aexpr/builder.rs)
- [crates/polars-plan/src/plans/optimizer/join_runtime_filter.rs](crates/polars-plan/src/plans/optimizer/join_runtime_filter.rs)
- [crates/polars-plan/src/plans/optimizer/predicate_pushdown/dynamic.rs](crates/polars-plan/src/plans/optimizer/predicate_pushdown/dynamic.rs)
- [crates/polars-plan/src/plans/optimizer/sortedness.rs](crates/polars-plan/src/plans/optimizer/sortedness.rs)
- [crates/polars-stream/src/execute.rs](crates/polars-stream/src/execute.rs)
- [crates/polars-stream/src/graph.rs](crates/polars-stream/src/graph.rs)
- [crates/polars-stream/src/lib.rs](crates/polars-stream/src/lib.rs)
- [crates/polars-stream/src/morsel.rs](crates/polars-stream/src/morsel.rs)
- [crates/polars-stream/src/nodes/dynamic_group_by.rs](crates/polars-stream/src/nodes/dynamic_group_by.rs)
- [crates/polars-stream/src/nodes/filter.rs](crates/polars-stream/src/nodes/filter.rs)
- [crates/polars-stream/src/nodes/forward_fill.rs](crates/polars-stream/src/nodes/forward_fill.rs)
- [crates/polars-stream/src/nodes/gather_every.rs](crates/polars-stream/src/nodes/gather_every.rs)
- [crates/polars-stream/src/nodes/group_by.rs](crates/polars-stream/src/nodes/group_by.rs)
- [crates/polars-stream/src/nodes/in_memory_map.rs](crates/polars-stream/src/nodes/in_memory_map.rs)
- [crates/polars-stream/src/nodes/in_memory_sink.rs](crates/polars-stream/src/nodes/in_memory_sink.rs)
- [crates/polars-stream/src/nodes/in_memory_source.rs](crates/polars-stream/src/nodes/in_memory_source.rs)
- [crates/polars-stream/src/nodes/joins/asof_join.rs](crates/polars-stream/src/nodes/joins/asof_join.rs)
- [crates/polars-stream/src/nodes/joins/equi_join.rs](crates/polars-stream/src/nodes/joins/equi_join.rs)
- [crates/polars-stream/src/nodes/joins/merge_join.rs](crates/polars-stream/src/nodes/joins/merge_join.rs)
- [crates/polars-stream/src/nodes/joins/runtime_filter.rs](crates/polars-stream/src/nodes/joins/runtime_filter.rs)
- [crates/polars-stream/src/nodes/joins/semi_anti_join.rs](crates/polars-stream/src/nodes/joins/semi_anti_join.rs)
- [crates/polars-stream/src/nodes/joins/utils.rs](crates/polars-stream/src/nodes/joins/utils.rs)
- [crates/polars-stream/src/nodes/map.rs](crates/polars-stream/src/nodes/map.rs)
- [crates/polars-stream/src/nodes/merge_sorted.rs](crates/polars-stream/src/nodes/merge_sorted.rs)
- [crates/polars-stream/src/nodes/ordered_union.rs](crates/polars-stream/src/nodes/ordered_union.rs)
- [crates/polars-stream/src/nodes/rolling_group_by.rs](crates/polars-stream/src/nodes/rolling_group_by.rs)
- [crates/polars-stream/src/nodes/select.rs](crates/polars-stream/src/nodes/select.rs)
- [crates/polars-stream/src/nodes/simple_projection.rs](crates/polars-stream/src/nodes/simple_projection.rs)
- [crates/polars-stream/src/nodes/sorted_group_by.rs](crates/polars-stream/src/nodes/sorted_group_by.rs)
- [crates/polars-stream/src/nodes/sorted_unique.rs](crates/polars-stream/src/nodes/sorted_unique.rs)
- [crates/polars-stream/src/nodes/with_row_index.rs](crates/polars-stream/src/nodes/with_row_index.rs)
- [crates/polars-stream/src/pipe.rs](crates/polars-stream/src/pipe.rs)
- [crates/polars-stream/src/skeleton.rs](crates/polars-stream/src/skeleton.rs)
- [crates/polars-stream/src/utils/in_memory_linearize.rs](crates/polars-stream/src/utils/in_memory_linearize.rs)
- [crates/polars-stream/src/utils/mod.rs](crates/polars-stream/src/utils/mod.rs)
- [crates/polars-stream/src/utils/morsel_distributor.rs](crates/polars-stream/src/utils/morsel_distributor.rs)
- [crates/polars-utils/src/hashing.rs](crates/polars-utils/src/hashing.rs)
- [crates/polars-utils/src/idx_map/bytes_idx_map.rs](crates/polars-utils/src/idx_map/bytes_idx_map.rs)
- [crates/polars-utils/src/tick_counter.rs](crates/polars-utils/src/tick_counter.rs)
- [py-polars/src/polars/_utils/parse/__init__.py](py-polars/src/polars/_utils/parse/__init__.py)
- [py-polars/src/polars/_utils/parse/expr.py](py-polars/src/polars/_utils/parse/expr.py)
- [py-polars/tests/conftest.py](py-polars/tests/conftest.py)
- [py-polars/tests/unit/lazyframe/test_sort_collapse.py](py-polars/tests/unit/lazyframe/test_sort_collapse.py)
- [py-polars/tests/unit/meta/test_config.py](py-polars/tests/unit/meta/test_config.py)
- [py-polars/tests/unit/operations/test_merge_sorted.py](py-polars/tests/unit/operations/test_merge_sorted.py)
- [py-polars/tests/unit/streaming/__init__.py](py-polars/tests/unit/streaming/__init__.py)
- [py-polars/tests/unit/streaming/test_join_runtime_filter.py](py-polars/tests/unit/streaming/test_join_runtime_filter.py)
- [py-polars/tests/unit/streaming/test_streaming.py](py-polars/tests/unit/streaming/test_streaming.py)
- [py-polars/tests/unit/streaming/test_streaming_cse.py](py-polars/tests/unit/streaming/test_streaming_cse.py)
- [py-polars/tests/unit/streaming/test_streaming_group_by.py](py-polars/tests/unit/streaming/test_streaming_group_by.py)
- [py-polars/tests/unit/streaming/test_streaming_io.py](py-polars/tests/unit/streaming/test_streaming_io.py)
- [py-polars/tests/unit/streaming/test_streaming_join.py](py-polars/tests/unit/streaming/test_streaming_join.py)
- [py-polars/tests/unit/streaming/test_streaming_sort.py](py-polars/tests/unit/streaming/test_streaming_sort.py)
- [py-polars/tests/unit/streaming/test_streaming_unique.py](py-polars/tests/unit/streaming/test_streaming_unique.py)

</details>



## Purpose and Scope

The Streaming Engine (`polars-stream`) is Polars' execution engine for large-scale data processing that cannot fit entirely in memory. It processes data in batches (called "morsels") through a pipeline of operations, enabling out-of-core computation with controlled memory usage and parallelism.

This page covers the streaming engine's architecture, compilation pipeline, execution model, morsel-based data structures, and specialized streaming operators (such as joins and group-bys). For query planning and optimization that occurs before streaming execution, see [Query Planning and Optimization](#5.1). For the alternative in-memory execution engine, see [Memory Engine](#5.3).

Sources: `[crates/polars-stream/src/skeleton.rs:32-38]`, `[crates/polars-stream/src/skeleton.rs:101-188]()`

---

## Architecture Overview

The streaming engine transforms optimized query plans into executable compute graphs through a multi-stage compilation pipeline, lowering Intermediate Representation (IR) trees into physical nodes, then to logical graph pipes and execute tasks.

```mermaid
graph TD
    IR["IR Node"] -->|"lower_ir()"| PhysNode["PhysNode Graph (phys_sm)"]
    PhysNode -->|"physical_plan_to_graph()"| ComputeNode["ComputeGraph & ComputeNode"]
    ComputeNode -->|"StreamingExecutionState::execute()"| Execution["Morsel-Based Execution & run_subgraph()"]
```

Sources: `[crates/polars-stream/src/skeleton.rs:130-188]`, `[crates/polars-stream/src/execute.rs:145-177]()`

---

## Compilation Pipeline

### Stage 1: IR to PhysNode Lowering

The compilation begins by building a physical plan from the IR tree using `StreamingLowerIRContext`. 

**Key Function:** `StreamingQuery::build`

Located at `[crates/polars-stream/src/skeleton.rs:129-188]()`.

**Process:**
1. Resolves sortedness properties using `IRPlanSorted::resolve`.
2. Builds the physical plan via `crate::physical_plan::build_physical_plan`, populating a `SlotMap<PhysNodeKey, PhysNode>`.
3. Lowers physical nodes into a logical graph of `ComputeNode` instances via `physical_plan_to_graph`.

```mermaid
graph LR
    Node["Node (IR)"] -->|"IRPlanSorted::resolve"| Sorted["Sortedness Context"]
    Sorted -->|"build_physical_plan()"| PhysSM["SlotMap<PhysNodeKey, PhysNode>"]
    PhysSM -->|"physical_plan_to_graph()"| Graph["Graph & PhysToGraph"]
```

Sources: `[crates/polars-stream/src/skeleton.rs:144-165]()`

### Stage 2: Graph Execution and Subgraph Scheduling

Once the query graph is constructed, `StreamingQuery::execute` coordinates execution by scheduling runnable subgraphs. The scheduler inspects pipeline blockers and memory-intensive nodes.

**Key Functions:** `find_runnable_subgraph`, `run_subgraph`, `find_runnable_pipeline_blockers`

Located at `[crates/polars-stream/src/execute.rs:51-177]()`.

- **Pipeline Blockers (`find_runnable_pipeline_blockers`)**: Identifies nodes where output ports are blocked (`PortState::Blocked`) and at least one input port is ready.
- **Subgraph Expansion (`expand_ready_subgraph`)**: Recursively gathers input nodes connected by ready pipes.
- **Subgraph Execution (`run_subgraph`)**: Constructs `PhysicalPipe` elements and spawns topological tasks starting from sinks backwards.

```mermaid
graph TD
    Graph["Graph"] -->|"find_runnable_pipeline_blockers()"| Blockers["Pipeline Blockers"]
    Blockers -->|"find_runnable_subgraph()"| Expensive["Partition Expensive vs Cheap"]
    Expensive -->|"expand_ready_subgraph()"| Subgraph["Runnable Subgraph (Nodes & Pipes)"]
    Subgraph -->|"run_subgraph()"| Execution["Physical Pipes & Topological Task Spawning"]
```

Sources: `[crates/polars-stream/src/execute.rs:51-165]()`

---

## Morsel-Based Execution Model

Data flows through execution pipelines in discrete units called morsels (`Morsel`), governed by sequence tokens (`MorselSeq`) and source tokens (`SourceToken`).

### Core Data Structures

- **`Morsel`**: Wraps a `SpillFrame` (which manages in-memory data or spilled disk buffers), a `MorselSeq` sequence number, a `SourceToken` for cancellation or backpressure, and an optional `WaitToken`.
  Defined at `[crates/polars-stream/src/morsel.rs:83-96]()`.
- **`MorselSeq`**: Monotonically non-decreasing sequence counter ensuring ordered streams and chunk identification.
  Defined at `[crates/polars-stream/src/morsel.rs:21-50]()`.
- **`SourceToken`**: Tracks upstream source state, allowing propagation of stop signals across nodes.
  Defined at `[crates/polars-stream/src/morsel.rs:55-80]()`.
- **Ideal Morsel Size**: Configured via environment variable `POLARS_IDEAL_MORSEL_SIZE` (default: `100,000` rows).
  Defined at `[crates/polars-config/src/lib.rs:36-37]`, `[crates/polars-stream/src/morsel.rs:12-14]()`.

```mermaid
graph LR
    Morsel["Morsel"] --> SF["SpillFrame (Data / Spill)"]
    Morsel --> Seq["MorselSeq (Sequence Order)"]
    Morsel --> Token["SourceToken (Stop/Backpressure)"]
    Morsel --> Wait["Option<WaitToken>"]
```

Sources: `[crates/polars-stream/src/morsel.rs:83-119]()`

---

## Key Streaming Operators

### Equi-Join Node

The streaming equi-join operator (`EquiJoin`) supports inner, left, and full outer joins with out-of-core spilling and fused predicates (`FusedPredicate`).

- **`FusedPredicate`**: Evaluates match conditions directly on gathered morsel payloads during probe execution.
  Defined at `[crates/polars-stream/src/nodes/joins/equi_join.rs:45-50]()`.
- **`retain_matches()`**: Compacts candidate pairs accepted by the predicate to the front of match slices in batches bounded by the ideal morsel size.
  Located at `[crates/polars-stream/src/nodes/joins/equi_join.rs:90-170]()`.
- **`rechunk_once()`**: Automatically rechunks payload data frames the first time rows are gathered.
  Located at `[crates/polars-stream/src/nodes/joins/equi_join.rs:173-179]()`.

```mermaid
graph TD
    Probe["Probe Morsel & Build Table"] --> Match["Candidate Key Matches"]
    Match --> Fused["FusedPredicate::retain_matches()"]
    Fused -->|Batch Evaluation| Mask["Boolean Mask Calculation"]
    Mask --> Filtered["Compacted Match Slices"]
```

Sources: `[crates/polars-stream/src/nodes/joins/equi_join.rs:45-179]()`

### Group-By Node

The streaming group-by node aggregates data incrementally using hot hash groupers (`HotGrouper`) and partitions overflow keys for out-of-core spilling.

- **`LocalGroupBySinkState`**: Manages hot hash groupers per input, cardinality sketches (`CardinalitySketch`), cold morsels, and pre-aggregated partitions (`PreAgg`).
  Defined at `[crates/polars-stream/src/nodes/group_by.rs:38-58]()`.
- **`InputPayload`**: Defines stored columns, gathered columns, elementwise `fused_selectors`, and direct/fused reductions.
  Defined at `[crates/polars-stream/src/nodes/group_by.rs:127-143]()`.
- **`materialize_fused()`**: Evaluates elementwise expressions inside the node for rows being reduced without polluting cold spilled morsels.
  Located at `[crates/polars-stream/src/nodes/group_by.rs:146-175]()`.

```mermaid
graph TD
    Input["Input Morsel"] --> HotGrouper["HotGrouper (In-Memory Hash Table)"]
    HotGrouper -->|Eviction / Capacity Full| Flush["flush_evictions()"]
    Flush --> PreAgg["PreAgg / Cardinality Sketch"]
    PreAgg --> Spill["Cold Morsels / SpillFrame"]
```

Sources: `[crates/polars-stream/src/nodes/group_by.rs:32-175]()`

---

## Query Execution and Visualization

Queries are executed via `run_query`, which builds a `StreamingQuery` instance containing the physical graph and performance metrics.

- **`run_query()`**: Entry point that builds the streaming query, sets up observers, and triggers execution.
  Defined at `[crates/polars-stream/src/skeleton.rs:36-60]()`.
- **`visualize_physical_plan()`**: Generates dot graph representations of physical streaming plans for debugging and analysis.
  Defined at `[crates/polars-stream/src/skeleton.rs:81-99]()`.

Sources: `[crates/polars-stream/src/skeleton.rs:36-99]`, `[crates/polars-stream/src/skeleton.rs:129-194]()`

---

# Page: Memory Engine

# Memory Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/polars-mem-engine/src/planner/lp.rs](crates/polars-mem-engine/src/planner/lp.rs)
- [crates/polars-plan/src/plans/ir/dot.rs](crates/polars-plan/src/plans/ir/dot.rs)
- [crates/polars-plan/src/plans/ir/format.rs](crates/polars-plan/src/plans/ir/format.rs)
- [crates/polars-plan/src/plans/ir/inputs.rs](crates/polars-plan/src/plans/ir/inputs.rs)
- [crates/polars-plan/src/plans/ir/mod.rs](crates/polars-plan/src/plans/ir/mod.rs)
- [crates/polars-plan/src/plans/ir/schema.rs](crates/polars-plan/src/plans/ir/schema.rs)
- [crates/polars-plan/src/plans/ir/tree_format.rs](crates/polars-plan/src/plans/ir/tree_format.rs)
- [crates/polars-python/src/lazyframe/visit.rs](crates/polars-python/src/lazyframe/visit.rs)
- [crates/polars-python/src/lazyframe/visitor/nodes.rs](crates/polars-python/src/lazyframe/visitor/nodes.rs)
- [crates/polars-python/src/polars_cloud_observer.rs](crates/polars-python/src/polars_cloud_observer.rs)
- [py-polars/docs/source/reference/config.rst](py-polars/docs/source/reference/config.rst)
- [py-polars/src/polars/_utils/monitoring.py](py-polars/src/polars/_utils/monitoring.py)
- [py-polars/src/polars/config.py](py-polars/src/polars/config.py)
- [py-polars/src/polars/lazyframe/engine.py](py-polars/src/polars/lazyframe/engine.py)
- [py-polars/src/polars/lazyframe/engine_config.py](py-polars/src/polars/lazyframe/engine_config.py)
- [py-polars/src/polars/lazyframe/engine_remote.py](py-polars/src/polars/lazyframe/engine_remote.py)
- [py-polars/src/polars/lazyframe/sink_plan.py](py-polars/src/polars/lazyframe/sink_plan.py)
- [py-polars/src/polars/sql/context.py](py-polars/src/polars/sql/context.py)
- [py-polars/tests/unit/cloud/test_remote_engine.py](py-polars/tests/unit/cloud/test_remote_engine.py)
- [py-polars/tests/unit/lazyframe/cuda/test_node_visitor.py](py-polars/tests/unit/lazyframe/cuda/test_node_visitor.py)
- [py-polars/tests/unit/lazyframe/test_engine.py](py-polars/tests/unit/lazyframe/test_engine.py)
- [py-polars/tests/unit/lazyframe/test_query_monitoring.py](py-polars/tests/unit/lazyframe/test_query_monitoring.py)

</details>



## Purpose and Scope

The Memory Engine (`polars-mem-engine`) is Polars' in-memory execution engine that processes queries by materializing intermediate `DataFrame`s in memory. It serves as the default execution backend for eager operations and acts as a comprehensive fallback for the [Streaming Engine](5.2) when operations cannot be processed in a pipeline-parallel fashion.

Unlike the streaming engine, which processes data in "morsels," the memory engine typically operates on entire `ChunkedArray` structures and `DataFrame` objects, leveraging the `polars-core` and `polars-ops` crates for physical execution.

**Sources:** [crates/polars-mem-engine/src/planner/lp.rs:75-100](), [crates/polars-plan/src/plans/ir/mod.rs:166-186]()

---

## Architecture and Data Flow

The memory engine transforms a Logical Plan (represented as an `IR` tree inside an `Arena`) into a physical plan consisting of `Executor` traits.

### Execution Pipeline

The core entry point for generating an executable plan is `create_physical_plan`.

Diagram: Physical Plan Construction Pipeline
```mermaid
graph TD
    subgraph "Logical Space"
        IR["IR (Logical Plan Node)"]
        LPArena["Arena&lt;IR&gt;"]
        ExprArena["Arena&lt;AExpr&gt;"]
    end

    subgraph "Planning Phase"
        Planner["lp::create_physical_plan()"]
        State["ConversionState"]
    end

    subgraph "Physical Space"
        Exec["Box&lt;dyn Executor&gt;"]
        CachePre["CachePrefiller"]
        DF["DataFrame"]
    end

    IR --> Planner
    LPArena --> Planner
    ExprArena --> Planner
    Planner --> State
    State --> Exec
    Exec -->|"execute(ExecutionState)"| DF
    CachePre -->|"prefills"| Exec
```
**Sources:** [crates/polars-mem-engine/src/planner/lp.rs:75-100](), [crates/polars-mem-engine/src/planner/lp.rs:137-178]()

### Key Components

| Entity | Code Symbol | Role |
| :--- | :--- | :--- |
| **Executor** | `Executor` | Trait defining the `execute` method which returns a `PolarsResult<DataFrame>`. |
| **Planner** | `create_physical_plan` | Recursively walks the `IR` tree to build a tree of `Executor` objects. |
| **State** | `ExecutionState` | Carries thread-local state, branch indices, and schema information during execution. |
| **Cache** | `CachePrefiller` | Handles `IR::Cache` nodes by ensuring common subplans are executed only once. |

**Sources:** [crates/polars-mem-engine/src/planner/lp.rs:13-17](), [crates/polars-mem-engine/src/planner/lp.rs:102-135]()

---

## When the Memory Engine is Used

Polars dynamically selects the memory engine based on the execution mode and the nature of the query.

### 1. Eager Mode
All operations on a `DataFrame` (e.g., `df.select()`, `df.filter()`) bypass the lazy `IR` phase and call into the memory engine's physical implementations directly.

### 2. Lazy Collection (`.collect()`)
When a `LazyFrame` is collected without the `streaming=True` flag, the `IR` is lowered into a physical plan via `create_physical_plan`.

### 3. Streaming Fallback
If `streaming=True` is enabled, the streaming engine may still encounter nodes it cannot handle (e.g., complex Python UDFs or specific join types). In these cases, it wraps a sub-tree and executes it using the memory engine.

Diagram: Engine Selection and Fallback Workflow
```mermaid
graph LR
    subgraph "Engine Selection"
        Collect["Engine::collect()"]
        StreamFlag{"Streaming=True?"}
        Fallback{"Supported by<br/>Stream Engine?"}
    end

    subgraph "Execution"
        MemEng["Memory Engine"]
        StrEng["Streaming Engine"]
    end

    Collect --> StreamFlag
    StreamFlag -->|No| MemEng
    StreamFlag -->|Yes| Fallback
    Fallback -->|Yes| StrEng
    Fallback -->|No| MemEng
```
**Sources:** [crates/polars-mem-engine/src/planner/lp.rs:75-90](), [crates/polars-plan/src/plans/ir/mod.rs:176-186](), [py-polars/src/polars/lazyframe/engine.py:105-127]()

---

## Physical Plan Construction

The transformation from `IR` to `Executor` is handled in `crates/polars-mem-engine/src/planner/lp.rs`.

### Cache Handling and Parallelism
The memory engine supports executing multiple physical plans in parallel, which is essential for `Union` operations or queries with multiple sinks. The `MultiplePhysicalPlans` struct manages this orchestration.

Diagram: Parallel Plan Execution Strategy
```mermaid
graph TB
    subgraph "MultiplePhysicalPlans::execute()"
        Pool["RAYON.install()"]
        Chunks["chunks_mut()"]
        ParIter["into_par_iter()"]
        Branch["state.split()"]
    end

    Pool --> Chunks
    Chunks --> ParIter
    ParIter --> Branch
    Branch -->|"Executor::execute()"| Result["DataFrame"]
```
**Sources:** [crates/polars-mem-engine/src/planner/lp.rs:102-135](), [crates/polars-mem-engine/src/planner/lp.rs:137-178]()

### GroupBy Partitioning
The memory engine includes specialized logic to determine if a `GroupBy` operation can be partitioned (`partitionable_gb`). It checks if keys are simple column references and if aggregations can be pre-computed to reduce memory pressure.

**Criteria for Partitionable GroupBy:**
1. Fewer than 3 keys. [crates/polars-mem-engine/src/planner/lp.rs:32-32]()
2. Keys are simple `AExpr::Column` or scalar literals. [crates/polars-mem-engine/src/planner/lp.rs:35-44]()
3. Aggregations are "pre-aggregatable" (e.g., `sum`, `min`, `max`). [crates/polars-mem-engine/src/planner/lp.rs:46-46]()

**Sources:** [crates/polars-mem-engine/src/planner/lp.rs:19-50]()

---

## Fallback Mechanisms from Streaming

The integration between the streaming engine and the memory engine is critical for feature parity. When the streaming engine encounters an unsupported node, it performs the following:

1. **Sinks the Stream:** It collects all "morsels" from the streaming pipeline into a single in-memory `DataFrame`.
2. **Creates a Sub-Plan:** It builds a temporary `IR` node (often a `DataFrameScan`).
3. **Executes via Memory Engine:** It calls `create_physical_plan` on this sub-tree.
4. **Resumes Streaming (Optional):** The result is converted back into a stream of morsels if the query continues.

### Example: Python Scan Fallback
Python-based scans often require the memory engine because they involve the Python GIL and non-thread-safe operations. The memory engine provides `python_scan_predicate` to handle predicate pushdown for these sources.

**Sources:** [crates/polars-mem-engine/src/planner/lp.rs:182-210](), [crates/polars-plan/src/plans/ir/mod.rs:42-45]()

---

## Visualizing the Plan

The memory engine leverages the formatting utilities in `polars-plan` to describe the execution tree.

| Format | Utility | File Path |
| :--- | :--- | :--- |
| **Textual** | `IRDisplay` | [crates/polars-plan/src/plans/ir/format.rs:19-21]() |
| **Dot (Graphviz)** | `IRDotDisplay` | [crates/polars-plan/src/plans/ir/dot.rs:15-17]() |
| **Tree** | `TreeFmtVisitor` | [crates/polars-plan/src/plans/ir/tree_format.rs:16-22]() |

**Sources:** [crates/polars-plan/src/plans/ir/mod.rs:200-215](), [crates/polars-plan/src/plans/ir/format.rs:19-21](), [crates/polars-plan/src/plans/ir/dot.rs:15-17](), [crates/polars-plan/src/plans/ir/tree_format.rs:16-22]()

---

# Page: Type System

# Type System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/polars-compute/src/cast/binary_to.rs](crates/polars-compute/src/cast/binary_to.rs)
- [crates/polars-compute/src/cast/binview_to.rs](crates/polars-compute/src/cast/binview_to.rs)
- [crates/polars-compute/src/cast/mod.rs](crates/polars-compute/src/cast/mod.rs)
- [crates/polars-compute/src/cast/temporal.rs](crates/polars-compute/src/cast/temporal.rs)
- [crates/polars-compute/src/cast/utf8_to.rs](crates/polars-compute/src/cast/utf8_to.rs)
- [crates/polars-core/src/chunked_array/cast.rs](crates/polars-core/src/chunked_array/cast.rs)
- [crates/polars-time/src/replace.rs](crates/polars-time/src/replace.rs)
- [py-polars/src/polars/datatypes/classes.py](py-polars/src/polars/datatypes/classes.py)
- [py-polars/tests/unit/datatypes/test_enum.py](py-polars/tests/unit/datatypes/test_enum.py)
- [py-polars/tests/unit/operations/namespaces/temporal/test_replace.py](py-polars/tests/unit/operations/namespaces/temporal/test_replace.py)
- [py-polars/tests/unit/operations/test_cast.py](py-polars/tests/unit/operations/test_cast.py)

</details>



## Purpose and Scope

This document provides a high-level overview of Polars' type system, which manages data types, schema definitions, type inference, coercion rules, and specialized type handlers across expressions and physical execution. The type system enforces type safety during query planning and dictates physical layout and memory representations via Apache Arrow integration.

For detailed technical dives into specific areas, consult the child pages:
- **[Data Types and Type Coercion](#6.1)** — DataType enum internals, `Field`/`Schema` mappings, casting options, and row encoding.
- **[Temporal Operations](#6.2)** — Date, Datetime, Time, and Duration handling, timezones, and the `.dt` namespace.
- **[String Operations](#6.3)** — String and binary views, regex parsing, JSON paths, and `.str` namespace operations.
- **[Complex Types](#6.4)** — Nested `List`, `Array`, and `Struct` architectures, explosion, and validity handling.

Sources: [crates/polars-core/src/datatypes/dtype.rs:1-145](), [py-polars/src/polars/datatypes/classes.py:1-240]()

## Type Representation

Polars structures types hierarchically through the Python API (`DataType`, `DataTypeClass`) and the Rust core (`DataType` enum, `Field`, `Schema`). The `DataType` enum covers primitive, temporal, nested, and special categories, allowing precise memory management and compile-time or plan-time type checking.

### Core Type Classes and Rust Enums

The Python frontend uses `DataTypeClass` metaclasses to expose types like `pl.Int32`, `pl.Datetime`, and `pl.Struct` [py-polars/src/polars/datatypes/classes.py:63-134](). In the Rust core, the `DataType` enum exhaustively lists variants including numeric primitives (`Int8` through `Float64`), temporal types, and nested containers (`List`, `Array`, `Struct`) [crates/polars-core/src/datatypes/dtype.rs:90-145]().

**Diagram: Type Representation Mapping ("Code Entity Space")**
```mermaid
graph TB
    subgraph "Python Entity Space"
        DTClass["DataTypeClass<br/>py-polars/src/polars/datatypes/classes.py"]
        DTBase["DataType<br/>py-polars/src/polars/datatypes/classes.py"]
    end

    subgraph "Rust Entity Space"
        DataTypeEnum["DataType enum<br/>crates/polars-core/src/datatypes/dtype.rs"]
        FieldStruct["Field struct<br/>crates/polars-core/src/datatypes/dtype.rs"]
        SchemaType["Schema struct<br/>crates/polars-core/src/frame/mod.rs"]
    end

    DTClass -->|"metaclass for"| DTBase
    DTBase -.->|"ffi / binding bridge"| DataTypeEnum
    SchemaType -->|"contains"| FieldStruct
    FieldStruct -->|"has"| DataTypeEnum
```
Sources: [py-polars/src/polars/datatypes/classes.py:63-140](), [crates/polars-core/src/datatypes/dtype.rs:90-145]()

---

## Type Coercion and Casting Mechanics

Type coercion ensures binary operations and multi-argument expressions receive compatible inputs. Polars implements rigorous casting rules controlled by `CastOptions` in the Rust core [crates/polars-core/src/chunked_array/cast.rs:15-27]() and `CastOptionsImpl` in computing kernels [crates/polars-compute/src/cast/mod.rs:36-46]().

### Cast Options and Execution

Casting execution is handled via `cast_chunks` and `cast_impl` [crates/polars-core/src/chunked_array/cast.rs:48-133](), supporting strict enforcement, non-strict error swallowing, and wrapping overflows.

**Diagram: Casting Control Flow ("Code Entity Space")**
```mermaid
graph TB
    subgraph "Cast Interface"
        CO["CastOptions enum<br/>crates/polars-core/src/chunked_array/cast.rs"]
        COImpl["CastOptionsImpl struct<br/>crates/polars-compute/src/cast/mod.rs"]
    end

    subgraph "Execution Routines"
        CC["cast_chunks<br/>crates/polars-core/src/chunked_array/cast.rs"]
        CI["cast_impl_inner<br/>crates/polars-core/src/chunked_array/cast.rs"]
        ComputeCast["polars_compute::cast::cast<br/>crates/polars-compute/src/cast/mod.rs"]
    end

    CO -->|"converted via From"| COImpl
    CO -->|"governs strictness"| CC
    CC -->|"calls"| ComputeCast
    CI -->|"dispatches"| CC
```
Sources: [crates/polars-core/src/chunked_array/cast.rs:15-124](), [crates/polars-compute/src/cast/mod.rs:36-55]()

---

## Specialized Type Handlers

Polars utilizes specialized handlers for scalar materialization, view conversions, and time manipulation. `AnyValue` bridges Python objects and low-level series construction [crates/polars-core/src/series/any_value.rs:41-45](), while binary-view kernels (`binview_to_primitive`, `utf8_to_utf8view`) optimize string and binary manipulations [crates/polars-compute/src/cast/binview_to.rs:118-138](), [crates/polars-compute/src/cast/utf8_to.rs:148-150]().

Sources: [crates/polars-core/src/series/any_value.rs:13-102](), [crates/polars-compute/src/cast/binview_to.rs:1-160](), [crates/polars-compute/src/cast/utf8_to.rs:1-150]()

---

## Child Pages

For granular implementation details, refer to the following sub-topics:

- **[Data Types and Type Coercion](#6.1)**: Explores the `DataType` enum variants, schema handling, coercion algorithms, and casting options.
- **[Temporal Operations](#6.2)**: Covers date/time types, temporal arithmetic, string parsing (`strptime`), and timezone resolution.
- **[String Operations](#6.3)**: Documents string views, regex handling, JSON parsing, and `.str` namespace kernels.
- **[Complex Types](#6.4)**: Details nested `List`, `Array`, and `Struct` architectures, flattening operations, and structural validity masks.

Sources: [crates/polars-core/src/datatypes/dtype.rs:1-145]()

---

# Page: Data Types and Type Coercion

# Data Types and Type Coercion

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/polars-compute/src/cast/binary_to.rs](crates/polars-compute/src/cast/binary_to.rs)
- [crates/polars-compute/src/cast/binview_to.rs](crates/polars-compute/src/cast/binview_to.rs)
- [crates/polars-compute/src/cast/mod.rs](crates/polars-compute/src/cast/mod.rs)
- [crates/polars-compute/src/cast/temporal.rs](crates/polars-compute/src/cast/temporal.rs)
- [crates/polars-compute/src/cast/utf8_to.rs](crates/polars-compute/src/cast/utf8_to.rs)
- [crates/polars-core/src/chunked_array/cast.rs](crates/polars-core/src/chunked_array/cast.rs)
- [crates/polars-core/src/chunked_array/ops/row_encode.rs](crates/polars-core/src/chunked_array/ops/row_encode.rs)
- [crates/polars-core/src/series/implementations/array.rs](crates/polars-core/src/series/implementations/array.rs)
- [crates/polars-core/src/series/implementations/binary.rs](crates/polars-core/src/series/implementations/binary.rs)
- [crates/polars-core/src/series/implementations/boolean.rs](crates/polars-core/src/series/implementations/boolean.rs)
- [crates/polars-core/src/series/implementations/categorical.rs](crates/polars-core/src/series/implementations/categorical.rs)
- [crates/polars-core/src/series/implementations/date.rs](crates/polars-core/src/series/implementations/date.rs)
- [crates/polars-core/src/series/implementations/datetime.rs](crates/polars-core/src/series/implementations/datetime.rs)
- [crates/polars-core/src/series/implementations/decimal.rs](crates/polars-core/src/series/implementations/decimal.rs)
- [crates/polars-core/src/series/implementations/duration.rs](crates/polars-core/src/series/implementations/duration.rs)
- [crates/polars-core/src/series/implementations/floats.rs](crates/polars-core/src/series/implementations/floats.rs)
- [crates/polars-core/src/series/implementations/list.rs](crates/polars-core/src/series/implementations/list.rs)
- [crates/polars-core/src/series/implementations/mod.rs](crates/polars-core/src/series/implementations/mod.rs)
- [crates/polars-core/src/series/implementations/null.rs](crates/polars-core/src/series/implementations/null.rs)
- [crates/polars-core/src/series/implementations/string.rs](crates/polars-core/src/series/implementations/string.rs)
- [crates/polars-core/src/series/implementations/struct_.rs](crates/polars-core/src/series/implementations/struct_.rs)
- [crates/polars-core/src/series/implementations/time.rs](crates/polars-core/src/series/implementations/time.rs)
- [crates/polars-core/src/series/series_trait.rs](crates/polars-core/src/series/series_trait.rs)
- [crates/polars-expr/src/dispatch/cat.rs](crates/polars-expr/src/dispatch/cat.rs)
- [crates/polars-plan/src/dsl/cat.rs](crates/polars-plan/src/dsl/cat.rs)
- [crates/polars-plan/src/dsl/function_expr/cat.rs](crates/polars-plan/src/dsl/function_expr/cat.rs)
- [crates/polars-plan/src/plans/aexpr/function_expr/cat.rs](crates/polars-plan/src/plans/aexpr/function_expr/cat.rs)
- [crates/polars-python/src/expr/categorical.rs](crates/polars-python/src/expr/categorical.rs)
- [crates/polars-row/Cargo.toml](crates/polars-row/Cargo.toml)
- [crates/polars-row/src/decode.rs](crates/polars-row/src/decode.rs)
- [crates/polars-row/src/encode.rs](crates/polars-row/src/encode.rs)
- [crates/polars-row/src/fixed/decimal.rs](crates/polars-row/src/fixed/decimal.rs)
- [crates/polars-row/src/fixed/mod.rs](crates/polars-row/src/fixed/mod.rs)
- [crates/polars-row/src/lib.rs](crates/polars-row/src/lib.rs)
- [crates/polars-row/src/row.rs](crates/polars-row/src/row.rs)
- [crates/polars-row/src/utils.rs](crates/polars-row/src/utils.rs)
- [crates/polars-row/src/variable/no_order.rs](crates/polars-row/src/variable/no_order.rs)
- [crates/polars-row/src/variable/utf8.rs](crates/polars-row/src/variable/utf8.rs)
- [crates/polars-time/src/replace.rs](crates/polars-time/src/replace.rs)
- [py-polars/docs/source/reference/expressions/categories.rst](py-polars/docs/source/reference/expressions/categories.rst)
- [py-polars/docs/source/reference/series/categories.rst](py-polars/docs/source/reference/series/categories.rst)
- [py-polars/src/polars/datatypes/classes.py](py-polars/src/polars/datatypes/classes.py)
- [py-polars/src/polars/expr/categorical.py](py-polars/src/polars/expr/categorical.py)
- [py-polars/src/polars/series/categorical.py](py-polars/src/polars/series/categorical.py)
- [py-polars/tests/unit/datatypes/test_categorical.py](py-polars/tests/unit/datatypes/test_categorical.py)
- [py-polars/tests/unit/datatypes/test_decimal.py](py-polars/tests/unit/datatypes/test_decimal.py)
- [py-polars/tests/unit/datatypes/test_enum.py](py-polars/tests/unit/datatypes/test_enum.py)
- [py-polars/tests/unit/operations/namespaces/temporal/test_replace.py](py-polars/tests/unit/operations/namespaces/temporal/test_replace.py)
- [py-polars/tests/unit/operations/namespaces/test_categorical.py](py-polars/tests/unit/operations/namespaces/test_categorical.py)
- [py-polars/tests/unit/operations/test_cast.py](py-polars/tests/unit/operations/test_cast.py)

</details>



## Purpose and Scope

This page documents Polars' comprehensive type system, including the hierarchy of supported data types, the feature-flag architecture that controls type availability, the mechanisms for type inference and coercion, casting (`ChunkCast`), specialized `Series` implementations (Decimal, Categorical/Enum, Null), and serialization/row encoding.

For temporal-specific operations, see [Temporal Operations (6.2)](). For string operations, see [String Operations (6.3)](). For nested types (List, Array, Struct), see [Complex Types (6.4)]().

## DataType Classification

Polars organizes data types into several categories, each with distinct characteristics and use cases. The primary Rust definition is found in `DataType`.

### DataType Categories

| Category | Types | Feature Flags |
|----------|-------|---------------|
| **Numeric - Signed Integer** | `Int8`, `Int16`, `Int32`, `Int64`, `Int128` | `dtype-i8`, `dtype-i16`, `dtype-i128` |
| **Numeric - Unsigned Integer** | `UInt8`, `UInt16`, `UInt32`, `UInt64`, `UInt128` | `dtype-u8`, `dtype-u16`, `dtype-u128` |
| **Numeric - Float** | `Float16`, `Float32`, `Float64` | `dtype-f16` |
| **Numeric - Decimal** | `Decimal(precision, scale)` | `dtype-decimal` |
| **Temporal** | `Date`, `Datetime`, `Duration`, `Time` | `dtype-date`, `dtype-datetime`, `dtype-duration`, `dtype-time` |
| **String/Binary** | `String`, `Binary`, `BinaryOffset` | (always available) |
| **Boolean** | `Boolean` | (always available) |
| **Nested** | `List(inner)`, `Array(inner, width)`, `Struct(fields)` | `dtype-array`, `dtype-struct` |
| **Categorical** | `Categorical`, `Enum` | `dtype-categorical` |
| **Special** | `Null`, `Unknown`, `Object`, `Extension` | `dtype-extension`, `object` |

Sources: [crates/polars-core/src/datatypes/dtype.rs:90-145]()

## Feature-Gated Type System

Polars uses Cargo feature flags to make most data types optional, allowing users to minimize binary size. This modular design is implemented across the crate hierarchy using conditional compilation.

```mermaid
graph TB
    subgraph "UserFeatureSelection"
        [slim] --> [polars_crate]
        [full] --> [polars_crate]
    end
    
    subgraph "CodeEntitySpace"
        [polars_crate] -- "propagates to" --> [polars_core]
        [polars_core] -- "defines" --> [DataType_Enum]
        
        [DataType_Enum] -- "contains" --> [cfg_i128]
        [DataType_Enum] -- "contains" --> [cfg_decimal]
        [DataType_Enum] -- "contains" --> [cfg_categorical]
        
        [cfg_i128] ["#[cfg(feature = 'dtype-i128')] Int128"]
        [cfg_decimal] ["#[cfg(feature = 'dtype-decimal')] Decimal(usize, usize)"]
        [cfg_categorical] ["#[cfg(feature = 'dtype-categorical')] Categorical(...)"]
    end
```

**Diagram: Type Feature Flag Propagation**

Sources: [crates/polars-core/src/datatypes/dtype.rs:101-142]()

## Field and Schema

Polars columns are structured with metadata describing their names and types:
- `Field`: Combines a name (`PlSmallStr`) and a `DataType`.
- `Schema`: An ordered mapping of column names to `Field` objects.
- Python side classes (`DataType`, `DataTypeClass`) provide metaclass bindings in `py-polars/src/polars/datatypes/classes.py`.

Sources: [py-polars/src/polars/datatypes/classes.py:63-136]()

## Casting Operations

Casting converts data between types, managed by the `ChunkCast` trait and the `cast` method on `Series` and `ChunkedArray`.

### Cast Options

Polars provides `CastOptions` in `crates/polars-core/src/chunked_array/cast.rs` to control failure behaviors:
- `Strict`: Raises an error if conversion fails (e.g., overflow).
- `NonStrict`: Replaces failed values with `null`.
- `Overflowing`: Allows wrapping overflow for numeric types.

Sources: [crates/polars-core/src/chunked_array/cast.rs:15-27]()

### Physical Casting Implementation

The `cast_chunks` function coordinates Arrow-level casts via `polars-compute`.

```rust
pub(crate) fn cast_chunks(
    chunks: &[ArrayRef],
    dtype: &DataType,
    options: CastOptions,
) -> PolarsResult<Vec<ArrayRef>> {
    let check_nulls = matches!(options, CastOptions::Strict);
    let options = options.into();
    let arrow_dtype = dtype.try_to_arrow(CompatLevel::newest())?;
    chunks.iter().map(|arr| {
        let out = polars_compute::cast::cast(arr.as_ref(), &arrow_dtype, options);
        // ... validity check for Strict mode ...
    }).collect()
}
```

Sources: [crates/polars-core/src/chunked_array/cast.rs:48-73]()

## Specialized Series Implementations

Certain data types require specialized `Series` wrappers (`SeriesWrap<T>`) to handle specific semantics, aggregations, and physical representations.

### Decimal Chunked
`DecimalChunked` wraps an underlying `Int128Chunked` physical representation along with precision and scale attributes. Arithmetic operations (`add_to`, `subtract`) and custom aggregations are dispatched through `SeriesWrap<DecimalChunked>`.

Sources: [crates/polars-core/src/series/implementations/decimal.rs:1-93]()

### Categorical and Enum
Categorical types map string values to integer keys using global or local dictionaries (`PyCategories`). Enums enforce a strict, predefined set of categories validated at construction time [py-polars/tests/unit/datatypes/test_enum.py:36-50]().

Sources: [py-polars/tests/unit/datatypes/test_categorical.py:1-74](), [py-polars/tests/unit/datatypes/test_enum.py:36-122]()

### Null Chunked
`NullChunked` represents arrays consisting entirely of null values (`DataType::Null`), optimizing memory layout by avoiding allocations for data vectors while maintaining chunk structures.

Sources: [crates/polars-core/src/series/implementations/null.rs:18-50]()

```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        [Series_Dispatch] -- "routes to" --> [SeriesWrap_Enum]
    end
    
    subgraph "CodeEntitySpace"
        [SeriesWrap_Enum] -- "wraps" --> [DecimalChunked]
        [SeriesWrap_Enum] -- "wraps" --> [NullChunked]
        [SeriesWrap_Enum] -- "wraps" --> [ChunkedArray_T]
        
        [DecimalChunked] ["DecimalChunked (Int128 physical)"]
        [NullChunked] ["NullChunked (DataType::Null)"]
        [ChunkedArray_T] ["ChunkedArray<T> (Generic Physical Type)"]
    end
```

**Diagram: Specialized Series Wrappers and Dispatch**

Sources: [crates/polars-core/src/series/implementations/mod.rs:43-66](), [crates/polars-core/src/series/implementations/decimal.rs:7-11](), [crates/polars-core/src/series/implementations/null.rs:18-25]()

## Row Encoding

Polars supports row-based encoding for sorting and partitioning operations via `crates/polars-row/src/encode.rs`. The encoder transforms column-oriented Arrow arrays into comparable byte sequences (`RowsEncoded`).

- `convert_columns`: Main entry point initializing amortization buffers.
- `convert_columns_amortized`: Iterates through row tiles (`ENCODE_ROW_TILE = 1024`), calculates `RowWidths`, and serializes fixed-width and variable-width types into a contiguous byte vector.

Sources: [crates/polars-row/src/encode.rs:23-145]()

---

# Page: Temporal Operations

# Temporal Operations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/polars-expr/src/dispatch/strings.rs](crates/polars-expr/src/dispatch/strings.rs)
- [crates/polars-plan/src/dsl/dt.rs](crates/polars-plan/src/dsl/dt.rs)
- [crates/polars-plan/src/dsl/function_expr/datetime.rs](crates/polars-plan/src/dsl/function_expr/datetime.rs)
- [crates/polars-plan/src/plans/aexpr/function_expr/datetime.rs](crates/polars-plan/src/plans/aexpr/function_expr/datetime.rs)
- [crates/polars-python/src/expr/datetime.rs](crates/polars-python/src/expr/datetime.rs)
- [crates/polars-sql/src/types.rs](crates/polars-sql/src/types.rs)
- [crates/polars-stream/src/nodes/strptime_infer.rs](crates/polars-stream/src/nodes/strptime_infer.rs)
- [crates/polars-time/src/date_range.rs](crates/polars-time/src/date_range.rs)
- [crates/polars-time/src/month_start.rs](crates/polars-time/src/month_start.rs)
- [crates/polars-time/src/offset_by.rs](crates/polars-time/src/offset_by.rs)
- [crates/polars-time/src/round.rs](crates/polars-time/src/round.rs)
- [crates/polars-time/src/truncate.rs](crates/polars-time/src/truncate.rs)
- [crates/polars-time/src/upsample.rs](crates/polars-time/src/upsample.rs)
- [crates/polars-time/src/utils.rs](crates/polars-time/src/utils.rs)
- [crates/polars-time/src/windows/bounds.rs](crates/polars-time/src/windows/bounds.rs)
- [crates/polars-time/src/windows/test.rs](crates/polars-time/src/windows/test.rs)
- [crates/polars-utils/src/cache.rs](crates/polars-utils/src/cache.rs)
- [py-polars/tests/unit/dataframe/test_upsample.py](py-polars/tests/unit/dataframe/test_upsample.py)
- [py-polars/tests/unit/functions/range/test_date_range.py](py-polars/tests/unit/functions/range/test_date_range.py)
- [py-polars/tests/unit/functions/range/test_datetime_range.py](py-polars/tests/unit/functions/range/test_datetime_range.py)
- [py-polars/tests/unit/functions/range/test_int_range.py](py-polars/tests/unit/functions/range/test_int_range.py)
- [py-polars/tests/unit/functions/range/test_time_range.py](py-polars/tests/unit/functions/range/test_time_range.py)
- [py-polars/tests/unit/operations/namespaces/temporal/test_datetime.py](py-polars/tests/unit/operations/namespaces/temporal/test_datetime.py)
- [py-polars/tests/unit/operations/namespaces/temporal/test_offset_by.py](py-polars/tests/unit/operations/namespaces/temporal/test_offset_by.py)
- [py-polars/tests/unit/operations/namespaces/temporal/test_to_datetime.py](py-polars/tests/unit/operations/namespaces/temporal/test_to_datetime.py)
- [py-polars/tests/unit/operations/namespaces/temporal/test_truncate.py](py-polars/tests/unit/operations/namespaces/temporal/test_truncate.py)
- [py-polars/tests/unit/operations/namespaces/test_strptime.py](py-polars/tests/unit/operations/namespaces/test_strptime.py)
- [py-polars/tests/unit/sql/test_cast.py](py-polars/tests/unit/sql/test_cast.py)
- [py-polars/tests/unit/sql/test_conditional.py](py-polars/tests/unit/sql/test_conditional.py)
- [py-polars/tests/unit/sql/test_regex.py](py-polars/tests/unit/sql/test_regex.py)

</details>



This page documents Polars' temporal operations for Date, Datetime, Duration, and Time data types. These operations are accessible through the `.dt` namespace on both Series and Expressions.

For underlying temporal data types and type coercion, see page 6.1. For string operations, see page 6.3. For complex nested types, see page 6.4.

## Overview

Polars provides temporal operations through the `.dt` accessor namespace. The system supports:
- **Date**: Calendar dates without time components. Represented as `i32` days since epoch [crates/polars-time/src/truncate.rs:129]().
- **Datetime**: Date and time with millisecond, microsecond, or nanosecond precision and optional timezone [crates/polars-plan/src/dsl/function_expr/datetime.rs:78-81](). Represented internally as `i64` [crates/polars-time/src/truncate.rs:40-41]().
- **Duration**: Time intervals for arithmetic operations, supporting units from nanoseconds up to calendar months/years [crates/polars-time/src/upsample.rs:28-39]().
- **Time**: Time of day without date information. Represented as nanoseconds since midnight [py-polars/tests/unit/operations/namespaces/test_strptime.py:38]().

### Architecture Components

| Component | Location | Purpose |
|-----------|----------|---------|
| `DateLikeNameSpace` | [crates/polars-plan/src/dsl/dt.rs:4]() | Rust expression builder for temporal operations via `.dt`. |
| `TemporalFunction` | [crates/polars-plan/src/dsl/function_expr/datetime.rs:6-82]() | Enum defining all temporal function variants. |
| `PolarsTruncate` | [crates/polars-time/src/truncate.rs:10-14]() | Trait implementing timestamp and date truncation. |
| `PolarsRound` | [crates/polars-time/src/round.rs:16-20]() | Trait implementing timestamp and date rounding. |
| `PolarsUpsample` | [crates/polars-time/src/upsample.rs:16-53]() | Trait for regular frequency upsampling of DataFrames. |

Sources: [crates/polars-plan/src/dsl/dt.rs:1-359](), [crates/polars-plan/src/dsl/function_expr/datetime.rs:1-149](), [crates/polars-time/src/truncate.rs:1-161](), [crates/polars-time/src/round.rs:1-159](), [crates/polars-time/src/upsample.rs:1-121]()

## Temporal Data Types

Polars supports four temporal data types with distinct characteristics:

| Data Type | Description | Time Units | Timezone Support | Internal Representation |
|-----------|-------------|------------|------------------|------------------------|
| `Date` | Calendar dates | N/A | No | Days since Unix epoch (`i32`) [crates/polars-time/src/truncate.rs:129]() |
| `Datetime` | Date and time | `ms`, `us`, `ns` | Yes (`TimeZone`) | Integer epoch offset (`i64`) [crates/polars-time/src/truncate.rs:40-41]() |
| `Duration` | Time intervals | `ms`, `us`, `ns` | No | Signed delta (`i64`) |
| `Time` | Time of day | N/A | No | Nanoseconds since midnight (`i64`) [py-polars/tests/unit/operations/namespaces/test_strptime.py:38]() |

Sources: [crates/polars-time/src/truncate.rs:40-129](), [py-polars/tests/unit/operations/namespaces/test_strptime.py:38]()

## Expression System Integration

Diagram: Temporal Expression Evaluation Flow (Natural Language to Code Entity)

```mermaid
graph TD
    UserPy["User Python API: pl.col('d').dt.year()"] --> ExprDT["Expr::dt() Accessor"]
    ExprDT --> DLNS["DateLikeNameSpace::year() in crates/polars-plan/src/dsl/dt.rs"]
    DLNS --> MapUnary["Expr::map_unary()"]
    MapUnary --> TF["TemporalFunction::Year in crates/polars-plan/src/dsl/function_expr/datetime.rs"]
    TF --> PhysExec["Physical Execution Kernel"]
```

Temporal operations follow a structured call flow from the Python API down to the expression engine and execution kernels:
1. **Python API**: User invokes methods on the `.dt` accessor.
2. **Expression Builder**: `DateLikeNameSpace` [crates/polars-plan/src/dsl/dt.rs:4]() wraps expressions using `map_unary`, `map_binary`, or `map_ternary`.
3. **Function Variant**: Operations are mapped to variants of the `TemporalFunction` enum [crates/polars-plan/src/dsl/function_expr/datetime.rs:6-82]().
4. **Execution**: The query plan lowers the expression into physical execution nodes.

Sources: [crates/polars-plan/src/dsl/dt.rs:4-73](), [crates/polars-plan/src/dsl/function_expr/datetime.rs:6-82]()

## Component Extraction

Component extraction methods retrieve individual temporal fields as integer or boolean Series. These are defined via `TemporalFunction` variants [crates/polars-plan/src/dsl/function_expr/datetime.rs:6-29]() and exposed through `DateLikeNameSpace` [crates/polars-plan/src/dsl/dt.rs:57-193]().

| Method | Return Type | Range / Description | TemporalFunction Variant |
|--------|-------------|---------------------|-------------------------|
| `millennium()` | `Int32` | Millennium number [py-polars/tests/unit/operations/namespaces/temporal/test_datetime.py:48]() | `Millennium` [crates/polars-plan/src/dsl/function_expr/datetime.rs:7]() |
| `century()` | `Int32` | Century number [py-polars/tests/unit/operations/namespaces/temporal/test_datetime.py:49]() | `Century` [crates/polars-plan/src/dsl/function_expr/datetime.rs:8]() |
| `year()` | `Int32` | Calendar year [py-polars/tests/unit/operations/namespaces/temporal/test_datetime.py:50]() | `Year` [crates/polars-plan/src/dsl/function_expr/datetime.rs:9]() |
| `is_leap_year()` | `Boolean` | True if leap year | `IsLeapYear` [crates/polars-plan/src/dsl/function_expr/datetime.rs:10]() |
| `iso_year()` | `Int32` | ISO week-numbering year [py-polars/tests/unit/operations/namespaces/temporal/test_datetime.py:51]() | `IsoYear` [crates/polars-plan/src/dsl/function_expr/datetime.rs:11]() |
| `quarter()` | `Int8` | Quarter (1-4) [py-polars/tests/unit/operations/namespaces/temporal/test_datetime.py:52]() | `Quarter` [crates/polars-plan/src/dsl/function_expr/datetime.rs:12]() |
| `month()` | `Int8` | Month (1-12) [py-polars/tests/unit/operations/namespaces/temporal/test_datetime.py:53]() | `Month` [crates/polars-plan/src/dsl/function_expr/datetime.rs:13]() |
| `days_in_month()` | `Int8` | Days in month (28-31) | `DaysInMonth` [crates/polars-plan/src/dsl/function_expr/datetime.rs:14]() |
| `week()` | `Int8` | ISO week number (1-53) [py-polars/tests/unit/operations/namespaces/temporal/test_datetime.py:54]() | `Week` [crates/polars-plan/src/dsl/function_expr/datetime.rs:15]() |
| `weekday()` | `Int8` | Weekday (1=Mon, 7=Sun) [py-polars/tests/unit/operations/namespaces/temporal/test_datetime.py:56]() | `WeekDay` [crates/polars-plan/src/dsl/function_expr/datetime.rs:16]() |
| `day()` | `Int8` | Day of month (1-31) [py-polars/tests/unit/operations/namespaces/temporal/test_datetime.py:55]() | `Day` [crates/polars-plan/src/dsl/function_expr/datetime.rs:17]() |
| `ordinal_day()` | `Int16` | Day of year (1-366) [py-polars/tests/unit/operations/namespaces/temporal/test_datetime.py:57]() | `OrdinalDay` [crates/polars-plan/src/dsl/function_expr/datetime.rs:18]() |
| `hour()` | `Int8` | Hour (0-23) [py-polars/tests/unit/operations/namespaces/temporal/test_datetime.py:80]() | `Hour` [crates/polars-plan/src/dsl/function_expr/datetime.rs:23]() |
| `minute()` | `Int8` | Minute (0-59) [py-polars/tests/unit/operations/namespaces/temporal/test_datetime.py:81]() | `Minute` [crates/polars-plan/src/dsl/function_expr/datetime.rs:24]() |
| `second()` | `Int8` | Second (0-59) [py-polars/tests/unit/operations/namespaces/temporal/test_datetime.py:82]() | `Second` [crates/polars-plan/src/dsl/function_expr/datetime.rs:25]() |
| `millisecond()` | `Int32` | Millisecond part [py-polars/tests/unit/operations/namespaces/temporal/test_datetime.py:83]() | `Millisecond` [crates/polars-plan/src/dsl/function_expr/datetime.rs:26]() |
| `microsecond()` | `Int32` | Microsecond part [py-polars/tests/unit/operations/namespaces/temporal/test_datetime.py:84]() | `Microsecond` [crates/polars-plan/src/dsl/function_expr/datetime.rs:27]() |
| `nanosecond()` | `Int32` | Nanosecond part [py-polars/tests/unit/operations/namespaces/temporal/test_datetime.py:85]() | `Nanosecond` [crates/polars-plan/src/dsl/function_expr/datetime.rs:28]() |

Sources: [py-polars/tests/unit/operations/namespaces/temporal/test_datetime.py:45-87](), [crates/polars-plan/src/dsl/dt.rs:57-193](), [crates/polars-plan/src/dsl/function_expr/datetime.rs:6-29]()

## Timezone and Precision Operations

- **Precision Casting**: `cast_time_unit(tu)` updates the underlying temporal representation (`ms`, `us`, `ns`) and rescales the values accordingly [crates/polars-plan/src/dsl/dt.rs:41-47]().
- **Timezone Conversion**: `convert_time_zone(time_zone)` converts an instant to a different timezone without changing the underlying physical absolute time [crates/polars-plan/src/dsl/dt.rs:49-55]().
- **Timezone Replacement**: `replace_time_zone(time_zone, non_existent)` reinterprets local times under a new timezone, handling ambiguous or non-existent clock times during DST transitions [crates/polars-plan/src/dsl/function_expr/datetime.rs:74-76]().

Sources: [crates/polars-plan/src/dsl/dt.rs:41-55](), [crates/polars-plan/src/dsl/function_expr/datetime.rs:74-76]()

## Truncation, Rounding, and Upsampling

Diagram: Truncation and Rounding Dispatch Flow (Natural Language to Code Entity)

```mermaid
graph TD
    InputCall["DataFrame / Series .dt.truncate() or .dt.round()"] --> TraitCheck{"Is DatetimeChunked or DateChunked?"}
    TraitCheck -->|DatetimeChunked| TruncImpl["PolarsTruncate / PolarsRound impl in crates/polars-time/src/truncate.rs & round.rs"]
    TruncImpl --> FastPathCheck{"Single every duration & UTC / No TZ & No months/weeks?"}
    FastPathCheck -->|Yes| FastMath["fast_truncate() / fast_round() arithmetic"]
    FastPathCheck -->|No| WindowEval["Window struct evaluation (Window::truncate_ms / Window::round_ms)"]
```

### Truncation and Rounding
Timestamps can be discretized into buckets using `truncate` and `round` methods.
- **Fast Path**: When interval strings have length 1, contain no calendar months/weeks, and operate on UTC or naive datetimes, Polars bypasses calendar lookup tables and uses integer arithmetic via `fast_truncate` [crates/polars-time/src/truncate.rs:35-57]() and `fast_round` [crates/polars-time/src/round.rs:12-47]().
- **General Path**: Complex intervals (e.g., months, weeks, or non-UTC timezones) instantiate a `Window` struct to compute boundaries accurately [crates/polars-time/src/truncate.rs:58-70](), [crates/polars-time/src/round.rs:49-61]().

### Upsampling
The `upsample` operation expands a DataFrame to a regular frequency [crates/polars-time/src/upsample.rs:16-53](). It supports grouping by categorical or identifier keys (`by`) and casting temporal/integer columns to ensure uniform range creation [crates/polars-time/src/upsample.rs:104-158]().

Sources: [crates/polars-time/src/truncate.rs:10-108](), [crates/polars-time/src/round.rs:16-104](), [crates/polars-time/src/upsample.rs:16-159]()

## Ranges (`date_range`, `datetime_range`, `int_range`)

Polars provides eager and lazy range generators for temporal and numeric types:
- `pl.date_range()` / `pl.date_ranges()`: Generates sequences of `Date` objects given `start`, `end`, and `interval` [py-polars/tests/unit/functions/range/test_date_range.py:15-39]().
- `pl.datetime_range()` / `pl.datetime_ranges()`: Generates sequences of `Datetime` objects with configurable precision (`time_unit`) and optional timezones [py-polars/tests/unit/functions/range/test_datetime_range.py:20-42]().
- `pl.int_range()` (aliased as `pl.arange`) [py-polars/tests/unit/functions/range/test_int_range.py:24](): Generates integer sequences [py-polars/tests/unit/functions/range/test_int_range.py:18]().

Sources: [py-polars/tests/unit/functions/range/test_date_range.py:13-140](), [py-polars/tests/unit/functions/range/test_datetime_range.py:20-72](), [py-polars/tests/unit/functions/range/test_int_range.py:17-45]()

## Temporal Arithmetic

Polars supports arithmetic operations between temporal types and durations or Web/Python offsets.
- Subtracting two `Datetime` Series yields a `Duration` Series.
- Adding or subtracting a `Duration` Series to/from a `Datetime` or `Date` yields a shifted temporal Series.

Sources: [py-polars/tests/unit/operations/namespaces/temporal/test_datetime.py:1-40]()

## String Parsing (`strptime`)

The `.str.strptime()` method (and helper methods like `.str.to_date()` and `.str.to_datetime()`) converts string columns into temporal types [py-polars/tests/unit/operations/namespaces/test_strptime.py:26-40]().

- **Inference**: If no format string is specified, Polars attempts automatic pattern matching for standard date and timestamp formats [py-polars/tests/unit/operations/namespaces/test_strptime.py:143-176]().
- **Exactness**: `exact=False` allows partial matches and ignores surrounding noise in strings [py-polars/tests/unit/operations/namespaces/test_strptime.py:124-137]().
- **Precision and Timezones**: Supports fractional seconds up to nanosecond precision via specifiers like `%.f` [py-polars/tests/unit/operations/namespaces/test_strptime.py:81](), as well as timezone offsets via `%z` [py-polars/tests/unit/operations/namespaces/test_strptime.py:103]().

Sources: [py-polars/tests/unit/operations/namespaces/test_strptime.py:26-121](), [py-polars/tests/unit/operations/namespaces/temporal/test_to_datetime.py:55-73]()

---

# Page: String Operations

# String Operations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/polars-arrow/src/array/binview/ffi.rs](crates/polars-arrow/src/array/binview/ffi.rs)
- [crates/polars-arrow/src/array/binview/mod.rs](crates/polars-arrow/src/array/binview/mod.rs)
- [crates/polars-arrow/src/array/binview/mutable.rs](crates/polars-arrow/src/array/binview/mutable.rs)
- [crates/polars-arrow/src/array/binview/view.rs](crates/polars-arrow/src/array/binview/view.rs)
- [crates/polars-arrow/src/array/mod.rs](crates/polars-arrow/src/array/mod.rs)
- [crates/polars-compute/src/binview_index_map.rs](crates/polars-compute/src/binview_index_map.rs)
- [crates/polars-compute/src/if_then_else/mod.rs](crates/polars-compute/src/if_then_else/mod.rs)
- [crates/polars-compute/src/if_then_else/scalar.rs](crates/polars-compute/src/if_then_else/scalar.rs)
- [crates/polars-compute/src/if_then_else/view.rs](crates/polars-compute/src/if_then_else/view.rs)
- [crates/polars-core/src/series/arithmetic/owned.rs](crates/polars-core/src/series/arithmetic/owned.rs)
- [crates/polars-json/src/json/deserialize.rs](crates/polars-json/src/json/deserialize.rs)
- [crates/polars-json/src/ndjson/deserialize.rs](crates/polars-json/src/ndjson/deserialize.rs)
- [crates/polars-ops/src/chunked_array/strings/json_path.rs](crates/polars-ops/src/chunked_array/strings/json_path.rs)
- [crates/polars-ops/src/chunked_array/strings/mod.rs](crates/polars-ops/src/chunked_array/strings/mod.rs)
- [crates/polars-ops/src/chunked_array/strings/namespace.rs](crates/polars-ops/src/chunked_array/strings/namespace.rs)
- [crates/polars-plan/src/dsl/function_expr/strings.rs](crates/polars-plan/src/dsl/function_expr/strings.rs)
- [crates/polars-plan/src/dsl/functions/mod.rs](crates/polars-plan/src/dsl/functions/mod.rs)
- [crates/polars-plan/src/dsl/functions/temporal.rs](crates/polars-plan/src/dsl/functions/temporal.rs)
- [crates/polars-plan/src/dsl/string.rs](crates/polars-plan/src/dsl/string.rs)
- [crates/polars-plan/src/plans/aexpr/function_expr/strings.rs](crates/polars-plan/src/plans/aexpr/function_expr/strings.rs)
- [crates/polars-python/src/expr/string.rs](crates/polars-python/src/expr/string.rs)
- [py-polars/docs/source/reference/expressions/string.rst](py-polars/docs/source/reference/expressions/string.rst)
- [py-polars/docs/source/reference/series/descriptive.rst](py-polars/docs/source/reference/series/descriptive.rst)
- [py-polars/docs/source/reference/series/string.rst](py-polars/docs/source/reference/series/string.rst)
- [py-polars/src/polars/expr/datetime.py](py-polars/src/polars/expr/datetime.py)
- [py-polars/src/polars/expr/string.py](py-polars/src/polars/expr/string.py)
- [py-polars/src/polars/functions/as_datatype.py](py-polars/src/polars/functions/as_datatype.py)
- [py-polars/src/polars/series/datetime.py](py-polars/src/polars/series/datetime.py)
- [py-polars/src/polars/series/string.py](py-polars/src/polars/series/string.py)
- [py-polars/tests/unit/functions/as_datatype/test_datetime.py](py-polars/tests/unit/functions/as_datatype/test_datetime.py)
- [py-polars/tests/unit/functions/as_datatype/test_duration.py](py-polars/tests/unit/functions/as_datatype/test_duration.py)
- [py-polars/tests/unit/operations/namespaces/string/test_string.py](py-polars/tests/unit/operations/namespaces/string/test_string.py)

</details>



## Purpose and Scope

String Operations provides a comprehensive set of functions for manipulating and analyzing string data in Polars. This functionality is primarily accessed through the `.str` namespace accessor in Python (`ExprStringNameSpace` in `py-polars/src/polars/expr/string.py`) and the `StringNameSpace` in Rust (`crates/polars-plan/src/dsl/string.rs`). String operations support text processing, pattern matching, transformation, extraction, and Zero-Copy variable-length view layouts (`Utf8ViewArray`) on `DataType::String` and `DataType::Binary` data types.

For temporal string parsing (e.g., `strptime`), see [Temporal Operations](6.2). For general expression operations, see [Expressions](2.2). For complex nested data containing strings, see [Complex Types](6.4).

Sources:
- [py-polars/src/polars/expr/string.py:43-46]()
- [crates/polars-plan/src/dsl/string.rs:3-5]()

---

## Architecture Overview

String operations in Polars follow a layered architecture that bridges the Python user API down to vectorized Rust compute kernels and zero-copy Arrow memory layouts.

```mermaid
graph TB
    subgraph "Natural Language Space"
        PyStr["Python .str Namespace<br/>Series.str / Expr.str"]
    end
    
    subgraph "Code Entity Space"
        StrNS["StringNameSpace<br/>crates/polars-plan/src/dsl/string.rs"]
        StrFunc["StringFunction Enum<br/>crates/polars-plan/src/dsl/function_expr/strings.rs"]
        IRStrFunc["IRStringFunction Enum<br/>crates/polars-plan/src/plans/aexpr/function_expr/strings.rs"]
        StringNameSpaceImpl["StringNameSpaceImpl Trait<br/>crates/polars-ops/src/chunked_array/strings/namespace.rs"]
        Utf8View["Utf8ViewArray / View<br/>crates/polars-arrow/src/array/binview/mod.rs"]
    end
    
    PyStr --> StrNS
    StrNS --> StrFunc
    StrFunc --> IRStrFunc
    IRStrFunc --> StringNameSpaceImpl
    StringNameSpaceImpl --> Utf8View
```

Sources:
- [py-polars/src/polars/expr/string.py:43-46]()
- [crates/polars-plan/src/dsl/string.rs:3-5]()
- [crates/polars-plan/src/dsl/function_expr/strings.rs:9-140]()
- [crates/polars-plan/src/plans/aexpr/function_expr/strings.rs:15-147]()
- [crates/polars-ops/src/chunked_array/strings/namespace.rs:105-172]()
- [crates/polars-arrow/src/array/binview/mod.rs:40-44]()

---

## The `.str` Namespace Accessor & Rust DSL

The Python `.str` methods are bound to Rust implementations in `crates/polars-python/src/expr/string.rs`. These methods wrap the underlying `Expr` and delegate to the Rust `StringNameSpace` (`crates/polars-plan/src/dsl/string.rs`).

```rust
pub struct StringNameSpace(pub(crate) Expr);

impl StringNameSpace {
    pub fn contains(self, pat: Expr, strict: bool) -> Expr {
        self.0.map_binary(
            StringFunction::Contains { literal: false, strict },
            pat,
        )
    }
}
```

Sources:
- [crates/polars-plan/src/dsl/string.rs:3-29]()

---

## StringFunction and IR Representation

During query planning, expressions are translated from high-level DSL nodes (`StringFunction`) into intermediate representation nodes (`IRStringFunction`).

### Schema Inference
The `IRStringFunction::get_field` method calculates output schemas [crates/polars-plan/src/plans/aexpr/function_expr/strings.rs:150-215]():
- **Booleans**: `Contains`, `StartsWith`, `EndsWith` return `DataType::Boolean`.
- **Unsigned Integers**: `LenBytes`, `LenChars`, `CountMatches`, `Find` return `DataType::UInt32`.
- **Lists / Structs**: `ExtractAll`, `Split` return `DataType::List(Box::new(DataType::String))`; `ExtractGroups` returns a `DataType::Struct`.
- **Decimals / Integers**: `ToInteger` maps to specified integer types [crates/polars-plan/src/plans/aexpr/function_expr/strings.rs:164-165]().

Sources:
- [crates/polars-plan/src/dsl/function_expr/strings.rs:9-140]()
- [crates/polars-plan/src/plans/aexpr/function_expr/strings.rs:15-215]()

---

## Arrow Utf8View Arrays and Binview Internals

Polars implements modern variable-length string arrays via `Utf8ViewArray` (aliased from `BinaryViewArrayGeneric<str>`), offering O(1) slicing, cloning, and fast inline optimizations.

```mermaid
graph TB
    subgraph "Code Entity Space"
        ViewStruct["View Struct<br/>crates/polars-arrow/src/array/binview/view.rs"]
        Utf8ViewArray["Utf8ViewArray<br/>crates/polars-arrow/src/array/binview/mod.rs"]
        MutableArr["MutableBinaryViewArray<br/>crates/polars-arrow/src/array/binview/mutable.rs"]
    end
    
    MutableArr -->|"finish()"| Utf8ViewArray
    Utf8ViewArray -->|"contains Views"| ViewStruct
```

### The `View` Layout
A `View` is a 16-byte structure representing a string or binary slice:
- **`length` (`u32`)**: Total length of the string/bytes. If `length <= 12`, the content is **inlined** directly inside the remaining 12 bytes (`prefix`, `buffer_idx`, `offset`).
- **`prefix` (`u32`)**: First 4 bytes of the string for fast filtering/comparison without dereferencing buffers.
- **`buffer_idx` (`u32`)**: Index pointing to the backing `Buffer<u8>` vector.
- **`offset` (`u32`)**: Byte offset within the referenced buffer.

Sources:
- [crates/polars-arrow/src/array/binview/mod.rs:40-44]()
- [crates/polars-arrow/src/array/binview/view.rs:18-29]()
- [crates/polars-arrow/src/array/binview/mutable.rs:26-39]()

---

## Core Implementations (`polars-ops`)

Physical string kernels reside in `crates/polars-ops/src/chunked_array/strings/`. 

- **Pattern Matching**: Powered by the `regex` crate or multi-pattern `aho-corasick` (`contains_any`, `replace_many`, `find_many`) [crates/polars-ops/src/chunked_array/strings/namespace.rs:38-121]().
- **JSON Processing**: `json_decode` deserializes strings into structured types, while `json_path_match` extracts path queries using `jsonpath_lib` [crates/polars-ops/src/chunked_array/strings/json_path.rs:45-135]().
- **Integer Parsing**: `to_integer` uses radix parsers via `num_traits::Num::from_str_radix` with strict error reporting [crates/polars-ops/src/chunked_array/strings/namespace.rs:29-103]().

Sources:
- [crates/polars-ops/src/chunked_array/strings/namespace.rs:29-172]()
- [crates/polars-ops/src/chunked_array/strings/json_path.rs:45-135]()

---

## Data Flow: String to Integer Conversion

```mermaid
graph LR
    subgraph "Code Entity Space"
        Input["StringChunked<br/>crates/polars-core"]
        Bases["UInt32Chunked<br/>crates/polars-core"]
        ParseInt["parse_integer&lt;T&gt;<br/>crates/polars-ops/src/chunked_array/strings/namespace.rs"]
        ElemWise["broadcast_try_binary_elementwise"]
        NativeParse["T::Native::from_str_radix"]
        Result["Series (Integer)"]
    end
    
    Input --> ElemWise
    Bases --> ElemWise
    ElemWise --> NativeParse
    NativeParse --> ParseInt
    ParseInt --> Result
```

Sources:
- [crates/polars-ops/src/chunked_array/strings/namespace.rs:29-103]()

---

## Feature Flags and Modules

String operations are modularized behind cargo feature flags to minimize compilation overhead:
- `regex`: Regular expression matching (`contains`, `find`, `replace`) [crates/polars-plan/src/dsl/function_expr/strings.rs:24-28]()
- `find_many`: Aho-Corasick multi-pattern search (`contains_any`, `replace_many`) [crates/polars-plan/src/dsl/function_expr/strings.rs:117-137]()
- `extract_jsonpath`: JSON path and decoding support [crates/polars-plan/src/dsl/function_expr/strings.rs:51-54]()
- `string_encoding` / `binary_encoding`: Base64 and hex encoding/decoding [crates/polars-plan/src/dsl/function_expr/strings.rs:79-86]()

Sources:
- [crates/polars-plan/src/dsl/function_expr/strings.rs:24-140]()

---

## Testing and Validation

Comprehensive test suites validate string operations in both Python and Rust:
- **Slicing & Codepoints**: Validates multibyte UTF-8 boundary handling (e.g., `你好世界`) and negative indexing [py-polars/tests/unit/operations/namespaces/string/test_string.py:22-116]().
- **Expression Evaluation**: Tests dynamic expression lengths and null propagation [py-polars/tests/unit/operations/namespaces/string/test_string.py:28-60]().

Sources:
- [py-polars/tests/unit/operations/namespaces/string/test_string.py:22-116]()

---

# Page: Complex Types

# Complex Types

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/polars-compute/src/comparisons/dictionary.rs](crates/polars-compute/src/comparisons/dictionary.rs)
- [crates/polars-compute/src/comparisons/mod.rs](crates/polars-compute/src/comparisons/mod.rs)
- [crates/polars-compute/src/comparisons/null.rs](crates/polars-compute/src/comparisons/null.rs)
- [crates/polars-compute/src/comparisons/scalar.rs](crates/polars-compute/src/comparisons/scalar.rs)
- [crates/polars-compute/src/comparisons/struct_.rs](crates/polars-compute/src/comparisons/struct_.rs)
- [crates/polars-compute/src/comparisons/view.rs](crates/polars-compute/src/comparisons/view.rs)
- [crates/polars-core/src/chunked_array/array/iterator.rs](crates/polars-core/src/chunked_array/array/iterator.rs)
- [crates/polars-core/src/chunked_array/binary_offset.rs](crates/polars-core/src/chunked_array/binary_offset.rs)
- [crates/polars-core/src/chunked_array/builder/list/anonymous.rs](crates/polars-core/src/chunked_array/builder/list/anonymous.rs)
- [crates/polars-core/src/chunked_array/comparison/categorical.rs](crates/polars-core/src/chunked_array/comparison/categorical.rs)
- [crates/polars-core/src/chunked_array/comparison/mod.rs](crates/polars-core/src/chunked_array/comparison/mod.rs)
- [crates/polars-core/src/chunked_array/comparison/scalar.rs](crates/polars-core/src/chunked_array/comparison/scalar.rs)
- [crates/polars-core/src/chunked_array/iterator/mod.rs](crates/polars-core/src/chunked_array/iterator/mod.rs)
- [crates/polars-core/src/chunked_array/list/iterator.rs](crates/polars-core/src/chunked_array/list/iterator.rs)
- [crates/polars-core/src/chunked_array/ops/bit_repr.rs](crates/polars-core/src/chunked_array/ops/bit_repr.rs)
- [crates/polars-core/src/chunked_array/ops/explode.rs](crates/polars-core/src/chunked_array/ops/explode.rs)
- [crates/polars-core/src/chunked_array/ops/explode_and_offsets.rs](crates/polars-core/src/chunked_array/ops/explode_and_offsets.rs)
- [crates/polars-core/src/chunked_array/ops/shift.rs](crates/polars-core/src/chunked_array/ops/shift.rs)
- [crates/polars-core/src/datatypes/schema.rs](crates/polars-core/src/datatypes/schema.rs)
- [crates/polars-core/src/frame/group_by/hashing.rs](crates/polars-core/src/frame/group_by/hashing.rs)
- [crates/polars-core/src/frame/group_by/into_groups.rs](crates/polars-core/src/frame/group_by/into_groups.rs)
- [crates/polars-core/src/frame/group_by/mod.rs](crates/polars-core/src/frame/group_by/mod.rs)
- [crates/polars-core/src/hashing/vector_hasher.rs](crates/polars-core/src/hashing/vector_hasher.rs)
- [crates/polars-core/src/series/amortized_iter.rs](crates/polars-core/src/series/amortized_iter.rs)
- [crates/polars-core/src/series/comparison.rs](crates/polars-core/src/series/comparison.rs)
- [crates/polars-expr/src/dispatch/shift_and_fill.rs](crates/polars-expr/src/dispatch/shift_and_fill.rs)
- [crates/polars-expr/src/dispatch/struct_.rs](crates/polars-expr/src/dispatch/struct_.rs)
- [crates/polars-ops/src/chunked_array/array/dot.rs](crates/polars-ops/src/chunked_array/array/dot.rs)
- [crates/polars-ops/src/chunked_array/array/mod.rs](crates/polars-ops/src/chunked_array/array/mod.rs)
- [crates/polars-ops/src/chunked_array/array/namespace.rs](crates/polars-ops/src/chunked_array/array/namespace.rs)
- [crates/polars-ops/src/chunked_array/list/namespace.rs](crates/polars-ops/src/chunked_array/list/namespace.rs)
- [crates/polars-ops/src/chunked_array/list/sets.rs](crates/polars-ops/src/chunked_array/list/sets.rs)
- [crates/polars-ops/src/chunked_array/peaks.rs](crates/polars-ops/src/chunked_array/peaks.rs)
- [crates/polars-ops/src/frame/join/hash_join/single_keys_dispatch.rs](crates/polars-ops/src/frame/join/hash_join/single_keys_dispatch.rs)
- [crates/polars-plan/src/dsl/array.rs](crates/polars-plan/src/dsl/array.rs)
- [crates/polars-plan/src/dsl/function_expr/array.rs](crates/polars-plan/src/dsl/function_expr/array.rs)
- [crates/polars-plan/src/dsl/function_expr/list.rs](crates/polars-plan/src/dsl/function_expr/list.rs)
- [crates/polars-plan/src/dsl/function_expr/struct_.rs](crates/polars-plan/src/dsl/function_expr/struct_.rs)
- [crates/polars-plan/src/dsl/list.rs](crates/polars-plan/src/dsl/list.rs)
- [crates/polars-plan/src/dsl/name.rs](crates/polars-plan/src/dsl/name.rs)
- [crates/polars-plan/src/dsl/struct_.rs](crates/polars-plan/src/dsl/struct_.rs)
- [crates/polars-plan/src/plans/aexpr/function_expr/struct_.rs](crates/polars-plan/src/plans/aexpr/function_expr/struct_.rs)
- [crates/polars-python/src/expr/array.rs](crates/polars-python/src/expr/array.rs)
- [crates/polars-python/src/expr/name.rs](crates/polars-python/src/expr/name.rs)
- [crates/polars-python/src/expr/struct.rs](crates/polars-python/src/expr/struct.rs)
- [crates/polars-stream/src/nodes/peak_minmax.rs](crates/polars-stream/src/nodes/peak_minmax.rs)
- [crates/polars-stream/src/nodes/shift.rs](crates/polars-stream/src/nodes/shift.rs)
- [crates/polars-utils/src/total_ord.rs](crates/polars-utils/src/total_ord.rs)
- [py-polars/docs/source/reference/expressions/array.rst](py-polars/docs/source/reference/expressions/array.rst)
- [py-polars/docs/source/reference/expressions/name.rst](py-polars/docs/source/reference/expressions/name.rst)
- [py-polars/docs/source/reference/expressions/struct.rst](py-polars/docs/source/reference/expressions/struct.rst)
- [py-polars/docs/source/reference/series/array.rst](py-polars/docs/source/reference/series/array.rst)
- [py-polars/docs/source/reference/series/struct.rst](py-polars/docs/source/reference/series/struct.rst)
- [py-polars/src/polars/expr/array.py](py-polars/src/polars/expr/array.py)
- [py-polars/src/polars/expr/list.py](py-polars/src/polars/expr/list.py)
- [py-polars/src/polars/expr/name.py](py-polars/src/polars/expr/name.py)
- [py-polars/src/polars/expr/struct.py](py-polars/src/polars/expr/struct.py)
- [py-polars/src/polars/series/array.py](py-polars/src/polars/series/array.py)
- [py-polars/src/polars/series/list.py](py-polars/src/polars/series/list.py)
- [py-polars/src/polars/series/struct.py](py-polars/src/polars/series/struct.py)
- [py-polars/tests/unit/datatypes/test_list.py](py-polars/tests/unit/datatypes/test_list.py)
- [py-polars/tests/unit/datatypes/test_struct.py](py-polars/tests/unit/datatypes/test_struct.py)
- [py-polars/tests/unit/operations/namespaces/array/test_array.py](py-polars/tests/unit/operations/namespaces/array/test_array.py)
- [py-polars/tests/unit/operations/namespaces/list/test_list.py](py-polars/tests/unit/operations/namespaces/list/test_list.py)
- [py-polars/tests/unit/operations/namespaces/list/test_set_operations.py](py-polars/tests/unit/operations/namespaces/list/test_set_operations.py)
- [py-polars/tests/unit/operations/namespaces/test_name.py](py-polars/tests/unit/operations/namespaces/test_name.py)
- [py-polars/tests/unit/operations/namespaces/test_struct.py](py-polars/tests/unit/operations/namespaces/test_struct.py)
- [py-polars/tests/unit/operations/test_comparison.py](py-polars/tests/unit/operations/test_comparison.py)
- [py-polars/tests/unit/operations/test_explode.py](py-polars/tests/unit/operations/test_explode.py)
- [py-polars/tests/unit/operations/test_sets.py](py-polars/tests/unit/operations/test_sets.py)
- [py-polars/tests/unit/operations/test_shift.py](py-polars/tests/unit/operations/test_shift.py)

</details>



## Purpose and Scope

This document describes Polars' complex (nested) types: **List**, **Array**, and **Struct**. These types allow storing collections and composite data within individual cells. For information about basic data types and coercion rules, see [Data Types and Type Coercion](#6.1). For type-specific operations on temporal and string types, see [Temporal Operations](#6.2) and [String Operations](#6.3).

Complex types enable:
- Storing variable-length collections (`List`) [py-polars/tests/unit/datatypes/test_list.py:21-25]()
- Storing fixed-size collections (`Array`) [py-polars/tests/unit/datatypes/test_array.py:17-22]()
- Storing composite records with named fields (`Struct`) [py-polars/tests/unit/datatypes/test_struct.py:24-30]()
- Nesting of complex types within each other (e.g., `List(Struct)`, `Struct(List)`) [py-polars/tests/unit/datatypes/test_struct.py:169-181]()

Sources: [py-polars/tests/unit/datatypes/test_list.py:21-25](), [py-polars/tests/unit/datatypes/test_array.py:17-22](), [py-polars/tests/unit/datatypes/test_struct.py:24-30](), [py-polars/tests/unit/datatypes/test_struct.py:169-181]()

---

## Complex Type Hierarchy

The following diagram shows the three complex types and their relationships to the underlying `Series` and `ChunkedArray` structures, bridging the natural language representation to Rust and Arrow code entities.

**Nested Type Architecture**
```mermaid
graph TB
    subgraph "Natural Language Space"
        ListType["'List of items'"]
        ArrayType["'Fixed-size array'"]
        StructType["'Record/Row object'"]
    end

    subgraph "Code Entity Space"
        DataTypeEnum["DataType Enum"]
        ListVariant["DataType::List(Box&lt;DataType&gt;)"]
        ArrayVariant["DataType::Array(Box&lt;DataType&gt;, usize)"]
        StructVariant["DataType::Struct(Vec&lt;Field&gt;)"]
        
        ListChunked["ListChunked (ChunkedArray&lt;ListType&gt;)"]
        ArrayChunked["ArrayChunked (ChunkedArray&lt;FixedSizeListType&gt;)"]
        StructChunked["StructChunked (ChunkedArray&lt;StructType&gt;)"]
    end
    
    ListType --> ListVariant
    ArrayType --> ArrayVariant
    StructType --> StructVariant
    
    ListVariant --> ListChunked
    ArrayVariant --> ArrayChunked
    StructVariant --> StructChunked
    
    ListChunked --> LargeListArray["arrow::array::LargeListArray"]
    ArrayChunked --> FixedSizeListArray["arrow::array::FixedSizeListArray"]
    StructChunked --> StructArray["arrow::array::StructArray"]
```
Sources: [crates/polars-plan/src/dsl/function_expr/list.rs:6-60](), [crates/polars-core/src/series/comparison.rs:101-105]()

---

## List Type

### Structure and Inner Type

The `List` type represents variable-length sequences of elements. Each row in a `List` column can have a different number of elements, or be null.

| Property | Description | Code Reference |
|----------|-------------|----------------|
| Physical Representation | `LargeListArray` (i64 offsets) | [crates/polars-core/src/series/comparison.rs:101]() |
| Inner Type Access | `.dtype.inner` | [py-polars/tests/unit/datatypes/test_list.py:23]() |
| Logical Overlays | Supports Categorical, Datetime, etc. | [py-polars/tests/unit/datatypes/test_list.py:89-91]() |

**List Memory Layout**
```mermaid
graph LR
    subgraph "ListChunked"
        Offsets["Offsets: [0, 2, 5, 5]"]
        Values["Values Series: [1, 2, 3, 4, 5]"]
        Validity["Validity: [v, v, v, null]"]
    end
    
    subgraph "Logical Interpretation"
        Row0["Row 0: [1, 2]"]
        Row1["Row 1: [3, 4, 5]"]
        Row2["Row 2: [] (Empty)"]
        Row3["Row 3: null"]
    end

    Offsets --> Row0
    Offsets --> Row1
    Offsets --> Row2
    Validity --> Row3
```
Sources: [py-polars/tests/unit/datatypes/test_list.py:21-45](), [crates/polars-core/src/chunked_array/list/iterator.rs:136-152]()

### List Operations and Arithmetic

Polars provides a dedicated `.list` namespace for element-wise operations on sublists, implemented via `ListNameSpace` [crates/polars-plan/src/dsl/list.rs:10]() and evaluated using `ListFunction` [crates/polars-plan/src/dsl/function_expr/list.rs:6-55](). Set operations (Intersection, Union, Difference, SymmetricDifference) are implemented using `PlIndexSet` in `crates/polars-ops/src/chunked_array/list/sets.rs:50-100`().

| Category | Functions | Implementation |
|----------|-----------|----------------|
| **Selection** | `get`, `gather`, `first`, `last`, `slice` | [crates/polars-plan/src/dsl/list.rs:107-188]() |
| **Statistics** | `sum`, `mean`, `min`, `max`, `std`, `var` | [crates/polars-ops/src/chunked_array/list/namespace.rs:166-186]() |
| **Transformation**| `sort`, `reverse`, `unique`, `shift` | [crates/polars-plan/src/dsl/list.rs:101-182]() |
| **Search & Sets** | `contains`, `count_matches`, `set_operation` | [crates/polars-plan/src/dsl/function_expr/list.rs:9-48](), [crates/polars-ops/src/chunked_array/list/sets.rs:50-100]() |

#### Amortized Iteration
To avoid expensive allocations when processing nested lists, Polars uses `AmortizedListIter`. This iterator reuses a single `Series` container, updating its internal `ArrayRef` pointer as it traverses chunks.
Sources: [crates/polars-core/src/chunked_array/list/iterator.rs:9-37](), [crates/polars-core/src/chunked_array/list/iterator.rs:123-164]()

---

## Array Type

### Fixed-Size Constraint
The `Array` type enforces a uniform width across all rows. Unlike `List`, it does not store offsets, resulting in more compact memory for regular data.

**Array Construction and Validation**
```python
# Valid: all elements match width 2
s = pl.Series([[1, 2], [8, 9]], dtype=pl.Array(pl.Int32, 2)) 

# Invalid: width mismatch raises ComputeError
s.cast(pl.Array(pl.Int64, 3)) 
```
Sources: [py-polars/tests/unit/datatypes/test_array.py:13-28](), [py-polars/tests/unit/datatypes/test_array.py:128-140]()

### Array Namespace (`.arr`)
Arrays support many of the same operations as lists but often with optimized kernels that exploit the fixed width, defined in `ArrayNameSpace` [crates/polars-plan/src/dsl/array.rs:7]().

| Method | Role | Source |
|--------|------|--------|
| `arr.var()` | Variance across the array width | [py-polars/tests/unit/datatypes/test_array.py:202-214]() |
| `arr.to_list()` | Cast Array to variable-length List | [crates/polars-plan/src/dsl/array.rs:71-74]() |
| `arr.dot()` | Row-wise dot product | [crates/polars-plan/src/dsl/array.rs:41-44]() |

Sources: [crates/polars-plan/src/dsl/array.rs:7-188](), [py-polars/tests/unit/datatypes/test_array.py:202-214]()

---

## Struct Type

### Named Fields
A `Struct` column is a collection of `Series` (fields) of the same length. Internally, it is a `StructChunked` wrapping an Arrow `StructArray`.

**Struct Entity Mapping**
```mermaid
graph TB
    subgraph "Python API"
        PySeries["pl.Series([{'a': 1, 'b': 'x'}])"]
        UnnestCall["s.struct.unnest()"]
    end

    subgraph "Rust Core"
        StructChunked["StructChunked"]
        GetField["StructChunked::field_by_name()"]
        RenameFields["StructChunked::rename_fields()"]
    end

    subgraph "Arrow"
        ArrowStruct["arrow::array::StructArray"]
        FieldSeries["Vec&lt;Series&gt;"]
    end

    PySeries --> StructChunked
    StructChunked --> ArrowStruct
    ArrowStruct --> FieldSeries
    UnnestCall --> GetField
```
Sources: [py-polars/tests/unit/datatypes/test_struct.py:153-168](), [py-polars/tests/unit/datatypes/test_struct.py:212-223]()

### Key Struct Operations

- **Unnesting**: Converts a struct column into multiple top-level columns. This can be done eagerly on a DataFrame or as a lazy expression [py-polars/tests/unit/datatypes/test_struct.py:33-52](), [py-polars/tests/unit/datatypes/test_struct.py:123-138]().
- **Field Access**: Accessing a specific field returns a new `Series` [py-polars/tests/unit/datatypes/test_struct.py:215-223]().
- **Equality**: Structs support `equal`, `not_equal`, and `equal_missing`. Comparison is performed field-by-field [py-polars/tests/unit/datatypes/test_struct.py:55-73](), [py-polars/tests/unit/operations/test_comparison.py:166-188]().

Sources: [py-polars/tests/unit/datatypes/test_struct.py:33-73](), [py-polars/tests/unit/datatypes/test_struct.py:123-138](), [py-polars/tests/unit/operations/test_comparison.py:166-188]()

---

## Validity and Comparison Handling

Complex types follow specific rules for null handling and comparisons:

1. **Null Propagation**: In standard equality (`==`), if either complex element is null, the result is null [py-polars/tests/unit/operations/test_comparison.py:167-172]().
2. **Missing Equality**: `eq_missing` treats two null complex types (e.g., two null structs) as equal [py-polars/tests/unit/operations/test_comparison.py:180-182]().
3. **Broadcasting**: Comparisons support broadcasting a single complex value against a column of complex values via `ChunkCompareEq` [crates/polars-core/src/chunked_array/comparison/mod.rs:17-48]().
4. **Inner Validity**: For `List` and `Array`, the validity of the container is separate from the validity of the inner elements, verified via functions like `has_inner_nulls` [crates/polars-ops/src/chunked_array/list/namespace.rs:18-25]().

Sources: [crates/polars-core/src/chunked_array/comparison/mod.rs:17-48](), [crates/polars-ops/src/chunked_array/list/namespace.rs:18-25](), [py-polars/tests/unit/operations/test_comparison.py:166-188]()

---

# Page: I/O System

# I/O System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/polars-core/src/frame/horizontal.rs](crates/polars-core/src/frame/horizontal.rs)
- [crates/polars-core/src/functions.rs](crates/polars-core/src/functions.rs)
- [crates/polars-mem-engine/src/executors/hconcat.rs](crates/polars-mem-engine/src/executors/hconcat.rs)
- [crates/polars-ops/src/chunked_array/strings/concat.rs](crates/polars-ops/src/chunked_array/strings/concat.rs)
- [crates/polars-stream/src/nodes/streaming_slice.rs](crates/polars-stream/src/nodes/streaming_slice.rs)
- [crates/polars-stream/src/nodes/zip.rs](crates/polars-stream/src/nodes/zip.rs)
- [docs/source/src/python/user-guide/transformations/concatenation.py](docs/source/src/python/user-guide/transformations/concatenation.py)
- [docs/source/src/rust/user-guide/transformations/concatenation.rs](docs/source/src/rust/user-guide/transformations/concatenation.rs)
- [py-polars/docs/source/reference/io.rst](py-polars/docs/source/reference/io.rst)
- [py-polars/src/polars/__init__.py](py-polars/src/polars/__init__.py)
- [py-polars/src/polars/_utils/reduce_balanced.py](py-polars/src/polars/_utils/reduce_balanced.py)
- [py-polars/src/polars/exceptions.py](py-polars/src/polars/exceptions.py)
- [py-polars/src/polars/functions/__init__.py](py-polars/src/polars/functions/__init__.py)
- [py-polars/src/polars/functions/eager.py](py-polars/src/polars/functions/eager.py)
- [py-polars/src/polars/io/__init__.py](py-polars/src/polars/io/__init__.py)
- [py-polars/src/polars/io/csv/__init__.py](py-polars/src/polars/io/csv/__init__.py)
- [py-polars/tests/unit/functions/test_concat.py](py-polars/tests/unit/functions/test_concat.py)
- [py-polars/tests/unit/functions/test_union.py](py-polars/tests/unit/functions/test_union.py)
- [py-polars/tests/unit/utils/test_utils.py](py-polars/tests/unit/utils/test_utils.py)

</details>



## Purpose and Scope

The I/O System provides high-performance interfaces for data ingestion and export across a wide range of file formats, databases, and cloud storage providers [py-polars/docs/source/reference/io.rst:1-164](). It connects external storage with Polars' in-memory structures (`DataFrame`, `Series`, `ChunkedArray`), offering both **eager** loading (`read_*`) and **lazy** scanning (`scan_*`) execution models [py-polars/src/polars/io/__init__.py:1-60]().

As a parent page, this document outlines the high-level organization of Polars' I/O subsystems. Detailed technical documentation is available in the respective child pages:
- **[I/O Architecture](#7.1)** — `ScanSources` abstraction, scan option plumbing, cloud storage and credential providers, async runtime, file utils, sinks and multiscan.
- **[CSV and NDJSON I/O](#7.2)** — CSV/NDJSON/JSON reading and writing, schema inference, parallel parsing, streaming line sources.
- **[Parquet I/O and Hive Partitioning](#7.3)** — Parquet reading/writing, row group decode, predicate pushdown, statistics, Hive partitions.
- **[SQL Interface](#7.4)** — `SQLContext`, SQL execution, table registration, SQL functions, subqueries, SQL-to-Expr conversion.
- **[Other Formats and Database I/O](#7.5)** — Spreadsheets, IPC/Arrow, Delta Lake, Iceberg, database connectors, PyArrow datasets.

Sources: [py-polars/docs/source/reference/io.rst:1-164](), [py-polars/src/polars/io/__init__.py:1-60]()

---

## 7.1 I/O Architecture

The I/O architecture is built around the `polars-io` and `polars-plan` crates, which decouple format-specific parsing from physical path resolution and cloud transport [py-polars/src/polars/io/__init__.py:1-60](). Data sources are abstracted uniformly via `ScanSources`, which can represent file paths, file handles, or in-memory byte buffers [crates/polars-plan/src/dsl/scan_sources.rs:33-54](). Cloud object storage is integrated using the `object_store` ecosystem, wrapped by `PolarsObjectStore` and configured via `CloudOptions` [crates/polars-io/src/cloud/options.rs:58-76]().

```mermaid
graph TB
    subgraph "Python API Layer"
        ReadAPI["read_csv()<br/>read_parquet()"]
        ScanAPI["scan_csv()<br/>scan_parquet()"]
    end
    
    subgraph "polars-plan"
        DSLToIR["dsl_to_ir()"]
        ScanSources["ScanSources<br/>(Paths, Files, Buffers)"]
    end
    
    subgraph "polars-io"
        FormatReaders["CsvReader<br/>ParquetReader<br/>IpcReader"]
        CloudStore["PolarsObjectStore<br/>CloudOptions"]
    end
    
    ReadAPI --> FormatReaders
    ScanAPI --> DSLToIR
    DSLToIR --> ScanSources
    ScanSources --> FormatReaders
    FormatReaders --> CloudStore
```
**Diagram: I/O Architecture and Code Entities**

For detailed information on scan option plumbing, credential providers (`CredentialProviderAWS`, `CredentialProviderAzure`, `CredentialProviderGCP`), path utilities, and multi-file scanning pipelines, see **[I/O Architecture](#7.1)** [py-polars/docs/source/reference/io.rst:145-164]().

Sources: [py-polars/src/polars/io/__init__.py:1-60](), [crates/polars-plan/src/dsl/scan_sources.rs:33-54](), [py-polars/docs/source/reference/io.rst:145-164]()

---

## 7.2 CSV and NDJSON I/O

Polars provides heavily optimized parsers for text-based formats such as CSV, Newline-Delimited JSON (NDJSON), and standard JSON [py-polars/src/polars/io/__init__.py:1-15](). These formats support both eager materialization (`read_csv`, `read_ndjson`) and lazy scanning (`scan_csv`, `scan_ndjson`), leveraging multithreaded chunked parsing and automated schema inference [py-polars/src/polars/io/__init__.py:1-15]().

```mermaid
graph LR
    subgraph "Text I/O Subsystem"
        ReadCSV["read_csv() / scan_csv()"]
        ReadJSON["read_ndjson() / scan_ndjson()"]
        CsvReader["CsvReader / CsvReadOptions"]
        JsonReader["JsonReader / NdJsonReader"]
    end
    
    ReadCSV --> CsvReader
    ReadJSON --> JsonReader
```
**Diagram: CSV and NDJSON Code Entities**

For comprehensive details on parallel line splitting, streaming chunk allocation, custom type casting during text parsing, and sink operations (`LazyFrame.sink_csv`), see **[CSV and NDJSON I/O](#7.2)** [py-polars/docs/source/reference/io.rst:22-31]().

Sources: [py-polars/src/polars/io/__init__.py:1-15](), [py-polars/docs/source/reference/io.rst:22-31]()

---

## 7.3 Parquet I/O and Hive Partitioning

Parquet is a core columnar format in Polars, supported via `read_parquet` and `scan_parquet` [py-polars/src/polars/io/__init__.py:14-19](). The Parquet reader decodes individual row groups selectively, applying predicate pushdown (filtering rows at the storage layer) and projection pushdown (reading only required columns) [py-polars/docs/source/reference/io.rst:123-134]().

```mermaid
graph TB
    subgraph "Parquet Subsystem"
        ScanParquet["scan_parquet()"]
        ParquetReader["ParquetReader"]
        RowGroup["Row Group Decode"]
        Hive["Hive Partition Resolver"]
    end
    
    ScanParquet --> Hive
    Hive --> ParquetReader
    ParquetReader --> RowGroup
```
**Diagram: Parquet and Hive Partitioning Code Entities**

Polars also supports native **Hive partitioning**, automatically discovering partition keys from directory structures (e.g., `column=value`) during scans [py-polars/docs/source/reference/io.rst:105-134](). For details on statistics utilization, dictionary encoding, and row group filtering, see **[Parquet I/O and Hive Partitioning](#7.3)** [py-polars/docs/source/reference/io.rst:123-134]().

Sources: [py-polars/src/polars/io/__init__.py:14-19](), [py-polars/docs/source/reference/io.rst:123-134]()

---

## 7.4 SQL Interface

Polars features an embedded SQL interface anchored by `SQLContext`, which registers `DataFrame` and `LazyFrame` instances as virtual tables and executes standard SQL queries against them [py-polars/src/polars/__init__.py:272-272](). 

```mermaid
graph LR
    subgraph "SQL Subsystem"
        SQLContext["SQLContext"]
        Register["register / execute()"]
        ExprConverter["SQL-to-Expr Conversion"]
        LazyFrame["LazyFrame Engine"]
    end
    
    SQLContext --> Register
    Register --> ExprConverter
    ExprConverter --> LazyFrame
```
**Diagram: SQL Interface Code Entities**

The SQL engine translates SQL ASTs into Polars expressions (`Expr`) and logical plans (`IR`), enabling full query optimization including pushdowns across joins and aggregations [py-polars/src/polars/__init__.py:272-272](). For information on supported SQL functions, table catalogs, subqueries, and error handling (`SQLInterfaceError`), see **[SQL Interface](#7.4)** [py-polars/src/polars/exceptions.py:108-112]().

Sources: [py-polars/src/polars/__init__.py:272-272](), [py-polars/src/polars/exceptions.py:108-112]()

---

## 7.5 Other Formats and Database I/O

In addition to CSV and Parquet, Polars supports a rich ecosystem of file formats and external databases [py-polars/docs/source/reference/io.rst:1-164](). This includes spreadsheet formats (Excel via `read_excel`, ODS via `read_ods`), Apache Arrow IPC/Feather streams (`read_ipc`, `scan_ipc`), modern table formats like Delta Lake (`read_delta`, `scan_delta`) and Apache Iceberg (`scan_iceberg`), as well as database connectors (`read_database`) and PyArrow datasets (`scan_pyarrow_dataset`) [py-polars/src/polars/io/__init__.py:1-27]().

```mermaid
graph TB
    subgraph "Extended I/O Subsystem"
        Spreadsheet["read_excel() / read_ods()"]
        IPC["read_ipc() / scan_ipc()"]
        DeltaIceberg["scan_delta() / scan_iceberg()"]
        Database["read_database()"]
        ArrowDataset["scan_pyarrow_dataset()"]
    end
```
**Diagram: Other Formats and Database I/O Entities**

For deep dives into Arrow C-stream integration, spreadsheet sheet parsing, database cursor streaming, and table format metadata handling, see **[Other Formats and Database I/O](#7.5)** [py-polars/src/polars/io/__init__.py:1-27]().

Sources: [py-polars/src/polars/io/__init__.py:1-27](), [py-polars/docs/source/reference/io.rst:1-164]()

---

# Page: I/O Architecture

# I/O Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/polars-arrow/src/compute/decimal.rs](crates/polars-arrow/src/compute/decimal.rs)
- [crates/polars-compute/src/cast/decimal_to.rs](crates/polars-compute/src/cast/decimal_to.rs)
- [crates/polars-core/src/config.rs](crates/polars-core/src/config.rs)
- [crates/polars-core/src/fmt.rs](crates/polars-core/src/fmt.rs)
- [crates/polars-io/src/cloud/cloud_writer/bufferer.rs](crates/polars-io/src/cloud/cloud_writer/bufferer.rs)
- [crates/polars-io/src/cloud/cloud_writer/io_trait_wrap.rs](crates/polars-io/src/cloud/cloud_writer/io_trait_wrap.rs)
- [crates/polars-io/src/cloud/cloud_writer/writer.rs](crates/polars-io/src/cloud/cloud_writer/writer.rs)
- [crates/polars-io/src/cloud/credential_provider.rs](crates/polars-io/src/cloud/credential_provider.rs)
- [crates/polars-io/src/cloud/glob.rs](crates/polars-io/src/cloud/glob.rs)
- [crates/polars-io/src/cloud/mod.rs](crates/polars-io/src/cloud/mod.rs)
- [crates/polars-io/src/cloud/object_store_setup.rs](crates/polars-io/src/cloud/object_store_setup.rs)
- [crates/polars-io/src/cloud/options.rs](crates/polars-io/src/cloud/options.rs)
- [crates/polars-io/src/cloud/polars_object_store.rs](crates/polars-io/src/cloud/polars_object_store.rs)
- [crates/polars-io/src/configs.rs](crates/polars-io/src/configs.rs)
- [crates/polars-io/src/csv/write/mod.rs](crates/polars-io/src/csv/write/mod.rs)
- [crates/polars-io/src/csv/write/options.rs](crates/polars-io/src/csv/write/options.rs)
- [crates/polars-io/src/csv/write/write_impl.rs](crates/polars-io/src/csv/write/write_impl.rs)
- [crates/polars-io/src/csv/write/write_impl/serializer.rs](crates/polars-io/src/csv/write/write_impl/serializer.rs)
- [crates/polars-io/src/csv/write/writer.rs](crates/polars-io/src/csv/write/writer.rs)
- [crates/polars-io/src/file_cache/utils.rs](crates/polars-io/src/file_cache/utils.rs)
- [crates/polars-io/src/ipc/ipc_file.rs](crates/polars-io/src/ipc/ipc_file.rs)
- [crates/polars-io/src/ipc/ipc_reader_async.rs](crates/polars-io/src/ipc/ipc_reader_async.rs)
- [crates/polars-io/src/ipc/mmap.rs](crates/polars-io/src/ipc/mmap.rs)
- [crates/polars-io/src/ipc/pl_ipc_metadata.rs](crates/polars-io/src/ipc/pl_ipc_metadata.rs)
- [crates/polars-io/src/lib.rs](crates/polars-io/src/lib.rs)
- [crates/polars-io/src/mmap.rs](crates/polars-io/src/mmap.rs)
- [crates/polars-io/src/parquet/read/async_impl.rs](crates/polars-io/src/parquet/read/async_impl.rs)
- [crates/polars-io/src/path_utils/hugging_face.rs](crates/polars-io/src/path_utils/hugging_face.rs)
- [crates/polars-io/src/path_utils/mod.rs](crates/polars-io/src/path_utils/mod.rs)
- [crates/polars-io/src/pl_async.rs](crates/polars-io/src/pl_async.rs)
- [crates/polars-io/src/scan_lines.rs](crates/polars-io/src/scan_lines.rs)
- [crates/polars-io/src/utils/byte_source.rs](crates/polars-io/src/utils/byte_source.rs)
- [crates/polars-io/src/utils/bytes_bufferer.rs](crates/polars-io/src/utils/bytes_bufferer.rs)
- [crates/polars-io/src/utils/file.rs](crates/polars-io/src/utils/file.rs)
- [crates/polars-io/src/utils/mkdir.rs](crates/polars-io/src/utils/mkdir.rs)
- [crates/polars-io/src/utils/mod.rs](crates/polars-io/src/utils/mod.rs)
- [crates/polars-io/src/utils/other.rs](crates/polars-io/src/utils/other.rs)
- [crates/polars-lazy/src/scan/anonymous_scan.rs](crates/polars-lazy/src/scan/anonymous_scan.rs)
- [crates/polars-lazy/src/scan/csv.rs](crates/polars-lazy/src/scan/csv.rs)
- [crates/polars-lazy/src/scan/file_list_reader.rs](crates/polars-lazy/src/scan/file_list_reader.rs)
- [crates/polars-lazy/src/scan/ipc.rs](crates/polars-lazy/src/scan/ipc.rs)
- [crates/polars-lazy/src/scan/ndjson.rs](crates/polars-lazy/src/scan/ndjson.rs)
- [crates/polars-lazy/src/scan/parquet.rs](crates/polars-lazy/src/scan/parquet.rs)
- [crates/polars-lazy/src/tests/io.rs](crates/polars-lazy/src/tests/io.rs)
- [crates/polars-plan/src/dsl/file_scan/mod.rs](crates/polars-plan/src/dsl/file_scan/mod.rs)
- [crates/polars-plan/src/dsl/scan_sources.rs](crates/polars-plan/src/dsl/scan_sources.rs)
- [crates/polars-plan/src/plans/conversion/dsl_to_ir/scans.rs](crates/polars-plan/src/plans/conversion/dsl_to_ir/scans.rs)
- [crates/polars-plan/src/plans/optimizer/expand_datasets.rs](crates/polars-plan/src/plans/optimizer/expand_datasets.rs)
- [crates/polars-python/src/dataframe/io.rs](crates/polars-python/src/dataframe/io.rs)
- [crates/polars-python/src/file.rs](crates/polars-python/src/file.rs)
- [crates/polars-python/src/io/cloud_options.rs](crates/polars-python/src/io/cloud_options.rs)
- [crates/polars-stream/src/nodes/io_sinks/components/file_provider.rs](crates/polars-stream/src/nodes/io_sinks/components/file_provider.rs)
- [crates/polars-stream/src/nodes/io_sinks/config.rs](crates/polars-stream/src/nodes/io_sinks/config.rs)
- [crates/polars-stream/src/nodes/io_sinks/pipeline_initialization/partition_by.rs](crates/polars-stream/src/nodes/io_sinks/pipeline_initialization/partition_by.rs)
- [crates/polars-stream/src/nodes/io_sinks/pipeline_initialization/single_file.rs](crates/polars-stream/src/nodes/io_sinks/pipeline_initialization/single_file.rs)
- [crates/polars-stream/src/nodes/io_sinks/writers/csv/io_writer.rs](crates/polars-stream/src/nodes/io_sinks/writers/csv/io_writer.rs)
- [crates/polars-stream/src/nodes/io_sinks/writers/interface.rs](crates/polars-stream/src/nodes/io_sinks/writers/interface.rs)
- [crates/polars-stream/src/nodes/io_sinks/writers/ipc/io_writer.rs](crates/polars-stream/src/nodes/io_sinks/writers/ipc/io_writer.rs)
- [crates/polars-stream/src/nodes/io_sinks/writers/ndjson/io_writer.rs](crates/polars-stream/src/nodes/io_sinks/writers/ndjson/io_writer.rs)
- [crates/polars-stream/src/nodes/io_sources/lines.rs](crates/polars-stream/src/nodes/io_sources/lines.rs)
- [crates/polars-stream/src/nodes/io_sources/mod.rs](crates/polars-stream/src/nodes/io_sources/mod.rs)
- [crates/polars-stream/src/nodes/io_sources/multi_scan/components/row_deletions.rs](crates/polars-stream/src/nodes/io_sources/multi_scan/components/row_deletions.rs)
- [crates/polars-stream/src/nodes/io_sources/multi_scan/functions/mod.rs](crates/polars-stream/src/nodes/io_sources/multi_scan/functions/mod.rs)
- [crates/polars-stream/src/nodes/io_sources/ndjson/builder.rs](crates/polars-stream/src/nodes/io_sources/ndjson/builder.rs)
- [crates/polars-stream/src/nodes/io_sources/ndjson/chunk_reader.rs](crates/polars-stream/src/nodes/io_sources/ndjson/chunk_reader.rs)
- [crates/polars-stream/src/nodes/io_sources/ndjson/line_batch_distributor.rs](crates/polars-stream/src/nodes/io_sources/ndjson/line_batch_distributor.rs)
- [crates/polars-stream/src/nodes/io_sources/ndjson/line_batch_processor.rs](crates/polars-stream/src/nodes/io_sources/ndjson/line_batch_processor.rs)
- [crates/polars-stream/src/nodes/io_sources/ndjson/mod.rs](crates/polars-stream/src/nodes/io_sources/ndjson/mod.rs)
- [crates/polars-stream/src/nodes/io_sources/ndjson/negative_slice_pass.rs](crates/polars-stream/src/nodes/io_sources/ndjson/negative_slice_pass.rs)
- [crates/polars-stream/src/nodes/io_sources/ndjson/row_index_limit_pass.rs](crates/polars-stream/src/nodes/io_sources/ndjson/row_index_limit_pass.rs)
- [crates/polars-stream/src/nodes/io_sources/parquet/builder.rs](crates/polars-stream/src/nodes/io_sources/parquet/builder.rs)
- [crates/polars-stream/src/nodes/io_sources/parquet/metadata_utils.rs](crates/polars-stream/src/nodes/io_sources/parquet/metadata_utils.rs)
- [crates/polars-stream/src/nodes/io_sources/parquet/mod.rs](crates/polars-stream/src/nodes/io_sources/parquet/mod.rs)
- [crates/polars-stream/src/nodes/io_sources/parquet/row_group_data_fetch.rs](crates/polars-stream/src/nodes/io_sources/parquet/row_group_data_fetch.rs)
- [crates/polars-utils/src/io.rs](crates/polars-utils/src/io.rs)
- [crates/polars-utils/src/mem.rs](crates/polars-utils/src/mem.rs)
- [crates/polars-utils/src/mmap.rs](crates/polars-utils/src/mmap.rs)
- [crates/polars-utils/src/python_function.rs](crates/polars-utils/src/python_function.rs)
- [crates/polars/tests/it/io/parquet/mod.rs](crates/polars/tests/it/io/parquet/mod.rs)
- [py-polars/src/polars/io/lines.py](py-polars/src/polars/io/lines.py)
- [py-polars/tests/unit/io/cloud/test_cloud.py](py-polars/tests/unit/io/cloud/test_cloud.py)
- [py-polars/tests/unit/io/cloud/test_credential_provider.py](py-polars/tests/unit/io/cloud/test_credential_provider.py)
- [py-polars/tests/unit/io/cloud/test_metadata_prefetch.py](py-polars/tests/unit/io/cloud/test_metadata_prefetch.py)
- [py-polars/tests/unit/io/test_multiscan.py](py-polars/tests/unit/io/test_multiscan.py)
- [py-polars/tests/unit/io/test_other.py](py-polars/tests/unit/io/test_other.py)
- [py-polars/tests/unit/io/test_scan.py](py-polars/tests/unit/io/test_scan.py)
- [py-polars/tests/unit/io/test_scan_lines.py](py-polars/tests/unit/io/test_scan_lines.py)
- [py-polars/tests/unit/io/test_sink.py](py-polars/tests/unit/io/test_sink.py)

</details>



## Purpose and Scope

This document details the architecture of Polars' I/O subsystem, which handles data ingestion, export, path expansion, cloud storage integration, async resource management, and multi-file scanning (`multiscan`). The I/O layer abstracts local files, cloud storage (via the `object_store` integration layer), in-memory buffers, and streaming sinks. For format-specific details, refer to [CSV and NDJSON I/O]() and [Parquet I/O and Hive Partitioning]().

---

## ScanSources Abstraction and Path Handling

Polars decouples the logical description of data locations from physical execution via the `ScanSources` abstraction and path utilities. Sources can be explicit local file paths, glob patterns, cloud URIs (`s3://`, `gs://`, `az://`, `http://`), or in-memory binary buffers (`Buffer<u8>`).

```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        LocalFile[""Local Files & Globs""]
        CloudStore[""Cloud Object Stores""]
        MemBuffer[""In-Memory Buffers""]
    end

    subgraph "CodeEntitySpace"
        PathUtils[""polars_io::path_utils::expand_paths"""]
        ScanSourcesEnum[""polars_plan::dsl::ScanSources""]
        DslToIr[""polars_plan::plans::conversion::dsl_to_ir::scans::dsl_to_ir""]
    end

    LocalFile --> PathUtils
    CloudStore --> PathUtils
    MemBuffer --> ScanSourcesEnum
    PathUtils --> ScanSourcesEnum
    ScanSourcesEnum --> DslToIr
```
**Diagram 1: Natural Language Space to Code Entity Space for Scan Sources**

Sources: [crates/polars-io/src/path_utils/mod.rs:157-179](), [crates/polars-plan/src/plans/conversion/dsl_to_ir/scans.rs:25-102]()

The path resolution pipeline executes as follows:
- **URI Decoding**: `decode_file_uri_paths` inspects `file://` URIs for percent-escapes and decodes them safely while managing glob character escaping [crates/polars-io/src/path_utils/mod.rs:157-179]().
- **Path Expansion**: Glob patterns are expanded asynchronously or synchronously prior to metadata extraction [crates/polars-plan/src/plans/conversion/dsl_to_ir/scans.rs:65-102]().
- **Source Verification**: Once expanded, `ScanSources` guarantees that source sizes match the expected file inventory [crates/polars-plan/src/plans/conversion/dsl_to_ir/scans.rs:104-112]().

Sources: [crates/polars-io/src/path_utils/mod.rs:157-179](), [crates/polars-plan/src/plans/conversion/dsl_to_ir/scans.rs:25-112]()

---

## Scan Option Plumbing and UnifiedScanArgs

During logical plan conversion (`dsl_to_ir`), scan parameters across diverse formats (Parquet, CSV, IPC, NDJSON) are normalized into `UnifiedScanArgs`. This guarantees uniform handling of row indices, hive partitioning options, projections, and cloud configurations.

- **Reader Options Configuration**: Readers like `LazyCsvReader` configure parsing parameters via `CsvReadOptions` and `CsvParseOptions` before translating to logical IR [crates/polars-lazy/src/scan/csv.rs:21-58]().
- **Unified Arguments**: `UnifiedScanArgs` manages row index placement, pre-slices (limits), include-file paths, and hive-partitioning state [crates/polars-plan/src/plans/conversion/dsl_to_ir/scans.rs:45-60]().
- **Dataset Expansion**: The optimizer pass `expand_datasets` processes dataset providers and specialized file scan IR nodes [crates/polars-plan/src/plans/optimizer/expand_datasets.rs:36-70]().

Sources: [crates/polars-lazy/src/scan/csv.rs:21-58](), [crates/polars-plan/src/plans/conversion/dsl_to_ir/scans.rs:45-60](), [crates/polars-plan/src/plans/optimizer/expand_datasets.rs:36-70]()

---

## Cloud Storage and Credential Providers

Polars integrates with cloud storage using a global object store cache and customizable builders.

```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        CloudQuery[""Cloud Storage Query (S3/Azure/GCP)""]
        CredRefresh[""Credential Expiration & Refresh""]
    end

    subgraph "CodeEntitySpace"
        ObjStoreCache[""polars_io::cloud::object_store_setup::OBJECT_STORE_CACHE""]
        CacheKeyGen[""polars_io::cloud::object_store_setup::path_and_creds_to_key""]
        ExtBuilder[""polars_io::cloud::object_store_setup::ExtObjectStoreBuilder""]
        CloudOpts[""polars_io::cloud::options::CloudOptions""]
    end

    CloudQuery --> CacheKeyGen
    CredRefresh --> CacheKeyGen
    CacheKeyGen --> ObjStoreCache
    CloudOpts --> CacheKeyGen
    ExtBuilder --> ObjStoreCache
```
**Diagram 2: Cloud Storage Caching and Credential Architecture**

Sources: [crates/polars-io/src/cloud/object_store_setup.rs:23-44](), [crates/polars-io/src/cloud/object_store_setup.rs:118-154](), [crates/polars-io/src/cloud/options.rs:103-115]()

- **Object Store Cache**: `OBJECT_STORE_CACHE` stores initialized `PolarsObjectStore` instances mapped by a serialized byte key containing the URL authority, cloud options, and credential provider state [crates/polars-io/src/cloud/object_store_setup.rs:23-24](), [crates/polars-io/src/cloud/object_store_setup.rs:118-168]().
- **External Builders**: `ExtObjectStoreBuilder` enables registering third-party object store handlers (such as HDFS or custom file systems) for non-native storage schemes [crates/polars-io/src/cloud/object_store_setup.rs:27-44]().
- **Retry and Rate Limiting**: `CloudRetryConfig` and `CloudRateLimitConfig` configure backoff strategies, maximum retries, and pacing budgets for HTTP requests [crates/polars-io/src/cloud/options.rs:103-148]().

Sources: [crates/polars-io/src/cloud/object_store_setup.rs:23-44](), [crates/polars-io/src/cloud/object_store_setup.rs:118-168](), [crates/polars-io/src/cloud/options.rs:103-148]()

---

## Async Runtime and Concurrency Budget

Polars manages asynchronous workloads and network concurrency across multi-threaded Rayon worker pools and Tokio runtimes via `polars_io::pl_async`.

- **Concurrency Budget**: `get_semaphore()` allocates a global concurrency budget bounded by the environment variable `POLARS_CONCURRENCY_BUDGET` or defaults to the number of Rayon threads [crates/polars-io/src/pl_async.rs:144-155]().
- **Dynamic Tuning**: `tune_with_concurrency_budget` monitors download speeds over time and dynamically scales semaphore permits up or down using a `SemaphoreTuner` state machine [crates/polars-io/src/pl_async.rs:60-138](), [crates/polars-io/src/pl_async.rs:161-215]().
- **Budget Enforced Execution**: `with_concurrency_budget` acquires permits before launching asynchronous file fetches or cloud block downloads [crates/polars-io/src/pl_async.rs:217-226]().

Sources: [crates/polars-io/src/pl_async.rs:60-138](), [crates/polars-io/src/pl_async.rs:144-226]()

---

## File Utils and Path Expansion

The `polars_io::path_utils` module provides robust filesystem helpers and secure temporary directory management.

- **Temp Directory Initialization**: `POLARS_TEMP_DIR_BASE_PATH` resolves scratch directories from `POLARS_TEMP_DIR` or falls back to system temp paths secured with owner-only permissions (`0o700` on Unix systems) [crates/polars-io/src/path_utils/mod.rs:19-77]().
- **Home Directory Expansion**: `resolve_homedir` expands leading `~` segments to user profile directories while maintaining safety across targets [crates/polars-io/src/path_utils/mod.rs:113-127]().

Sources: [crates/polars-io/src/path_utils/mod.rs:19-77](), [crates/polars-io/src/path_utils/mod.rs:113-127]()

---

## Sinks and Multiscan

Polars supports high-performance data export (sinks) and multi-file processing (`multiscan`).

- **Lazy Sinks**: Operations like `sink_parquet`, `sink_ipc`, `sink_csv`, and `sink_ndjson` allow streaming data directly from a `LazyFrame` to disk or in-memory buffers [py-polars/tests/unit/io/test_sink.py:28-33](), [py-polars/tests/unit/io/test_sink.py:157-169]().
- **Directory Creation and Permissions**: Sinks support `mkdir=True` configuration and properly bubble up operating system permissions errors (e.g. `PermissionError`) when directories are unreachable [py-polars/tests/unit/io/test_sink.py:39-53](), [py-polars/tests/unit/io/test_sink.py:93-125]().
- **Multiscan and Projections**: Multi-file scans correctly handle schema alignment, missing columns policies (`missing_columns="insert"` vs `"raise"`), row indices, file path inclusion (`include_file_paths`), and hive-partitioned predicates [py-polars/tests/unit/io/test_multiscan.py:35-52](), [py-polars/tests/unit/io/test_multiscan.py:70-144]().

Sources: [py-polars/tests/unit/io/test_sink.py:28-169](), [py-polars/tests/unit/io/test_multiscan.py:35-144]()

---

# Page: CSV and NDJSON I/O

# CSV and NDJSON I/O

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/polars-io/src/csv/read/mod.rs](crates/polars-io/src/csv/read/mod.rs)
- [crates/polars-io/src/csv/read/options.rs](crates/polars-io/src/csv/read/options.rs)
- [crates/polars-io/src/csv/read/parser.rs](crates/polars-io/src/csv/read/parser.rs)
- [crates/polars-io/src/csv/read/read_impl.rs](crates/polars-io/src/csv/read/read_impl.rs)
- [crates/polars-io/src/csv/read/reader.rs](crates/polars-io/src/csv/read/reader.rs)
- [crates/polars-io/src/csv/read/schema_inference.rs](crates/polars-io/src/csv/read/schema_inference.rs)
- [crates/polars-io/src/csv/read/streaming.rs](crates/polars-io/src/csv/read/streaming.rs)
- [crates/polars-io/src/csv/read/utils.rs](crates/polars-io/src/csv/read/utils.rs)
- [crates/polars-io/src/ipc/write.rs](crates/polars-io/src/ipc/write.rs)
- [crates/polars-io/src/json/infer.rs](crates/polars-io/src/json/infer.rs)
- [crates/polars-io/src/json/mod.rs](crates/polars-io/src/json/mod.rs)
- [crates/polars-io/src/ndjson/buffer.rs](crates/polars-io/src/ndjson/buffer.rs)
- [crates/polars-io/src/ndjson/core.rs](crates/polars-io/src/ndjson/core.rs)
- [crates/polars-io/src/ndjson/mod.rs](crates/polars-io/src/ndjson/mod.rs)
- [crates/polars-io/src/prelude.rs](crates/polars-io/src/prelude.rs)
- [crates/polars-io/src/utils/compression.rs](crates/polars-io/src/utils/compression.rs)
- [crates/polars-json/Cargo.toml](crates/polars-json/Cargo.toml)
- [crates/polars-json/src/json/infer_schema.rs](crates/polars-json/src/json/infer_schema.rs)
- [crates/polars-json/src/json/mod.rs](crates/polars-json/src/json/mod.rs)
- [crates/polars-json/src/json/write/serialize.rs](crates/polars-json/src/json/write/serialize.rs)
- [crates/polars-json/src/ndjson/file.rs](crates/polars-json/src/ndjson/file.rs)
- [crates/polars-json/src/ndjson/mod.rs](crates/polars-json/src/ndjson/mod.rs)
- [crates/polars/tests/it/io/csv.rs](crates/polars/tests/it/io/csv.rs)
- [crates/polars/tests/it/io/json.rs](crates/polars/tests/it/io/json.rs)
- [py-polars/src/polars/io/spreadsheet/functions.py](py-polars/src/polars/io/spreadsheet/functions.py)
- [py-polars/tests/unit/io/test_csv.py](py-polars/tests/unit/io/test_csv.py)
- [py-polars/tests/unit/io/test_json.py](py-polars/tests/unit/io/test_json.py)
- [py-polars/tests/unit/io/test_lazy_count_star.py](py-polars/tests/unit/io/test_lazy_count_star.py)
- [py-polars/tests/unit/io/test_lazy_json.py](py-polars/tests/unit/io/test_lazy_json.py)
- [py-polars/tests/unit/io/test_spreadsheet.py](py-polars/tests/unit/io/test_spreadsheet.py)

</details>



This page documents CSV and NDJSON (newline-delimited JSON) file format reading and writing in Polars. CSV I/O includes eager reading (`pl.read_csv()`), lazy scanning (`pl.scan_csv()`), batched reading (`pl.read_csv_batched()`), and writing via `CsvWriter` with support for parallel processing and streaming line parsing. NDJSON I/O provides efficient line-by-line JSON parsing using `simd-json` via `CoreJsonReader` [crates/polars-io/src/ndjson/core.rs:19-31](). Both formats support automatic compression detection and schema inference. For the overall I/O architecture, see [7.1](). For Parquet and Hive partitioning, see [7.3]().

---

## CSV I/O Overview

Polars provides multiple CSV I/O functions backed by a high-performance Rust execution core:

| Function | Description | Return Type |
|----------|-------------|-------------|
| `pl.read_csv()` | Eager reading - loads entire CSV into memory | `DataFrame` |
| `pl.scan_csv()` | Lazy reading - defers execution for optimization | `LazyFrame` |
| `pl.read_csv_batched()` | Batched reading - processes CSV in chunks | `BatchedCsvReader` |
| `df.write_csv()` | Write DataFrame to CSV | `str` or `None` |
| `lf.sink_csv()` | Lazy write - streams results to CSV | `DataFrame` |

**CSV and NDJSON I/O Architecture**

```mermaid
graph TB
    subgraph "Python API Layer"
        ReadCSV["pl.read_csv()"]
        ScanCSV["pl.scan_csv()"]
        BatchedCSV["pl.read_csv_batched()"]
        ReadNDJSON["pl.read_ndjson()"]
        ScanNDJSON["pl.scan_ndjson()"]
    end
    
    subgraph "Rust Core - CSV"
        CsvReader["CsvReader"]
        CoreReader["CoreReader"]
        CsvReadOptions["CsvReadOptions"]
        CsvParseOptions["CsvParseOptions"]
        CompressedReader["CompressedReader"]
    end
    
    subgraph "Rust Core - NDJSON"
        CoreJsonReader["CoreJsonReader"]
        ParseNDJSON["parse_ndjson()"]
    end
    
    subgraph "Processing Features"
        SchemaInfer["infer_file_schema_impl()"]
        ParallelParse["Parallel Chunk Parsing"]
        CountRows["count_rows()"]
    end
    
    subgraph "Output"
        DataFrame["DataFrame"]
        LazyFrame["LazyFrame"]
    end
    
    ReadCSV --> CsvReader
    ScanCSV --> CsvReader
    BatchedCSV --> CsvReader
    
    CsvReader --> CoreReader
    CoreReader --> CsvReadOptions
    CoreReader --> CsvParseOptions
    CoreReader --> CompressedReader
    CoreReader --> SchemaInfer
    CoreReader --> ParallelParse
    CoreReader --> CountRows
    
    ReadNDJSON --> CoreJsonReader
    ScanNDJSON --> CoreJsonReader
    CoreJsonReader --> ParseNDJSON
    
    CoreReader --> DataFrame
    CsvReader --> LazyFrame
    CoreJsonReader --> DataFrame
```

Sources: [crates/polars-io/src/csv/read/read_impl.rs:105-122](), [crates/polars-io/src/csv/read/parser.rs:25-61](), [crates/polars-io/src/ndjson/core.rs:19-31]()

---

## Reading CSV Files

### Basic CSV Reading

The `pl.read_csv()` function reads a CSV file into a DataFrame, accepting file paths, bytes, or file-like objects:

```python
# From file path
df = pl.read_csv("data.csv")

# From bytes with compression
df = pl.read_csv(compressed_bytes)

# From BytesIO
df = pl.read_csv(io.BytesIO(csv_bytes))
```

Key parameters:
- `has_header`: Whether the first row contains column names (default: `True`)
- `columns`: Select specific columns by name or index
- `separator`: Field delimiter (default: `","`)
- `quote_char`: Quote character for escaping (default: `"`)
- `n_rows`: Maximum number of rows to read
- `skip_rows`: Skip rows at the start of the file

Sources: [py-polars/tests/unit/io/test_csv.py:68-85](), [py-polars/tests/unit/io/test_csv.py:148-168]()

### Lazy CSV Scanning

`pl.scan_csv()` returns a `LazyFrame` that defers execution, enabling query optimization such as projection and predicate pushdown:

```python
lf = pl.scan_csv("large_file.csv")
result = lf.filter(pl.col("value") > 100).select(["id", "value"]).collect()
```

Sources: [py-polars/tests/unit/io/test_lazy_csv.py:26-29](), [py-polars/tests/unit/io/test_lazy_csv.py:196-209]()

---

## Schema Inference and Type Handling

### Automatic Schema Inference

By default, Polars infers column types by sampling rows. Schema inference is implemented in `infer_file_schema_impl` [crates/polars-io/src/csv/read/schema_inference.rs:25-34]().

```python
df = pl.read_csv("data.csv", infer_schema=False)
```

Schema inference detects numeric types, booleans, and temporal types (when `try_parse_dates=True`).

Sources: [crates/polars-io/src/csv/read/schema_inference.rs:25-34](), [py-polars/tests/unit/io/test_csv.py:142-152]()

### Schema Overrides and Casting

The `schema_overrides` parameter forces specific column types, while column casting and failure handling are managed by `cast_columns` [crates/polars-io/src/csv/read/read_impl.rs:27-92]().

```python
df = pl.read_csv(
    "data.csv",
    schema_overrides={"col": pl.Datetime},
)
```

Sources: [py-polars/tests/unit/io/test_csv.py:74-92](), [crates/polars-io/src/csv/read/read_impl.rs:27-92]()

---

## Null Value Handling

Polars provides robust null value detection via `NullValuesCompiled` and `NullValues` configurations:

```python
# Single or multiple null value strings
df = pl.read_csv(f, null_values=["na", "n/a"])

# Column-specific null values
df = pl.read_csv(f, null_values={"a": "na", "b": r"\N"})
```

Sources: [py-polars/tests/unit/io/test_csv.py:154-202]()

---

## Writing CSV Files

The `CsvWriter` struct handles writing DataFrames to CSV streams with customizable options [crates/polars/tests/it/io/csv.rs:11-39]().

```python
let mut buf: Vec<u8> = Vec::new();
CsvWriter::new(&mut buf)
    .include_header(true)
    .with_batch_size(NonZeroUsize::new(1).unwrap())
    .finish(&mut df)
    .expect("csv written");
```

Sources: [crates/polars/tests/it/io/csv.rs:11-39]()

---

## CSV Options Architecture

Options are governed by `CsvReadOptions` [crates/polars-io/src/csv/read/options.rs]() and `CsvParseOptions` [crates/polars-io/src/csv/read/options.rs:47-61](), which configure separators, quote characters, and end-of-line markers.

**CsvReadOptions and CoreReader Mapping**

```mermaid
classDiagram
    class CsvReadOptions {
        +bool has_header
        +usize skip_rows
        +usize skip_lines
        +Option~usize~ n_rows
        +bool raise_if_empty
        +Arc~CsvParseOptions~ parse_options
    }
    class CoreReader {
        +SchemaRef schema
        +CsvParseOptions parse_options
        +Option~Vec~usize~~ projection
        +Option~usize~ n_rows
        +Option~NullValuesCompiled~ null_values
    }
    CsvReadOptions ..> CoreReader : "configures"
```

Sources: [crates/polars-io/src/csv/read/read_impl.rs:105-122]()

---

## CoreReader Implementation

The `CoreReader` struct in [crates/polars-io/src/csv/read/read_impl.rs:105-122]() coordinates decompression, schema preparation, parallel chunk parsing, and column casting.

**CoreReader Internal Processing Flow**

```mermaid
graph TB
    Init["CoreReader::new()"]
    Decompress["decompress()"]
    ParallelParse["RAYON.install()"]
    ParseLines["parse_lines()"]
    Cast["cast_columns()"]
    
    Init --> Decompress
    Decompress --> ParallelParse
    ParallelParse --> ParseLines
    ParseLines --> Cast
```

Sources: [crates/polars-io/src/csv/read/read_impl.rs:136-200](), [crates/polars-io/src/csv/read/read_impl.rs:27-92]()

---

## NDJSON I/O

### NDJSON Reading & Writing

NDJSON files are read via `CoreJsonReader` [crates/polars-io/src/ndjson/core.rs:19-31]() and written via `JsonWriter` with `JsonFormat::JsonLines` [crates/polars-io/src/json/mod.rs:104-183]().

```python
df = pl.read_ndjson(f)
lf = pl.scan_ndjson("file.ndjson")
out = df.write_ndjson()
```

Sources: [py-polars/tests/unit/io/test_lazy_json.py:23-44](), [crates/polars-io/src/json/mod.rs:104-183](), [crates/polars-io/src/ndjson/core.rs:19-31]()

---

## Fast Count Optimization

`count_rows` [crates/polars-io/src/csv/read/parser.rs:25-61]() and `count_rows_from_reader_par` [crates/polars-io/src/csv/read/parser.rs:67-78]() optimize `COUNT(*)` queries on CSV files by scanning newlines directly without fully parsing columns.

**Fast Count Logic**

```mermaid
graph TB
    CountRows["count_rows()"]
    MMap["MMapSemaphore"]
    CountPar["count_rows_from_slice_par()"]
    Analyze["CountLines::analyze_chunk()"]
    
    CountRows --> MMap
    MMap --> CountPar
    CountPar --> Analyze
```

Sources: [crates/polars-io/src/csv/read/parser.rs:25-61](), [crates/polars-io/src/csv/read/parser.rs:67-78]()

---

# Page: Parquet I/O and Hive Partitioning

# Parquet I/O and Hive Partitioning

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/polars-io/src/hive.rs](crates/polars-io/src/hive.rs)
- [crates/polars-io/src/parquet/read/mod.rs](crates/polars-io/src/parquet/read/mod.rs)
- [crates/polars-io/src/parquet/read/read_impl.rs](crates/polars-io/src/parquet/read/read_impl.rs)
- [crates/polars-io/src/parquet/read/reader.rs](crates/polars-io/src/parquet/read/reader.rs)
- [crates/polars-io/src/parquet/read/utils.rs](crates/polars-io/src/parquet/read/utils.rs)
- [crates/polars-io/src/predicates.rs](crates/polars-io/src/predicates.rs)
- [crates/polars-mem-engine/src/scan_predicate/functions.rs](crates/polars-mem-engine/src/scan_predicate/functions.rs)
- [crates/polars-mem-engine/src/scan_predicate/mod.rs](crates/polars-mem-engine/src/scan_predicate/mod.rs)
- [crates/polars-mem-engine/src/scan_predicate/table_statistics.rs](crates/polars-mem-engine/src/scan_predicate/table_statistics.rs)
- [crates/polars-parquet/src/arrow/read/deserialize/boolean.rs](crates/polars-parquet/src/arrow/read/deserialize/boolean.rs)
- [crates/polars-parquet/src/arrow/read/deserialize/fixed_size_binary.rs](crates/polars-parquet/src/arrow/read/deserialize/fixed_size_binary.rs)
- [crates/polars-parquet/src/arrow/read/deserialize/nested.rs](crates/polars-parquet/src/arrow/read/deserialize/nested.rs)
- [crates/polars-parquet/src/arrow/read/deserialize/nested_utils.rs](crates/polars-parquet/src/arrow/read/deserialize/nested_utils.rs)
- [crates/polars-parquet/src/arrow/read/deserialize/null.rs](crates/polars-parquet/src/arrow/read/deserialize/null.rs)
- [crates/polars-parquet/src/arrow/read/deserialize/primitive/float.rs](crates/polars-parquet/src/arrow/read/deserialize/primitive/float.rs)
- [crates/polars-parquet/src/arrow/read/deserialize/primitive/integer.rs](crates/polars-parquet/src/arrow/read/deserialize/primitive/integer.rs)
- [crates/polars-parquet/src/arrow/read/deserialize/primitive/mod.rs](crates/polars-parquet/src/arrow/read/deserialize/primitive/mod.rs)
- [crates/polars-parquet/src/arrow/read/deserialize/simple.rs](crates/polars-parquet/src/arrow/read/deserialize/simple.rs)
- [crates/polars-parquet/src/arrow/read/deserialize/utils/filter.rs](crates/polars-parquet/src/arrow/read/deserialize/utils/filter.rs)
- [crates/polars-parquet/src/arrow/read/deserialize/utils/mod.rs](crates/polars-parquet/src/arrow/read/deserialize/utils/mod.rs)
- [crates/polars-parquet/src/arrow/read/schema/metadata.rs](crates/polars-parquet/src/arrow/read/schema/metadata.rs)
- [crates/polars-parquet/src/arrow/write/binary/basic.rs](crates/polars-parquet/src/arrow/write/binary/basic.rs)
- [crates/polars-parquet/src/arrow/write/binview/basic.rs](crates/polars-parquet/src/arrow/write/binview/basic.rs)
- [crates/polars-parquet/src/arrow/write/dictionary.rs](crates/polars-parquet/src/arrow/write/dictionary.rs)
- [crates/polars-parquet/src/arrow/write/mod.rs](crates/polars-parquet/src/arrow/write/mod.rs)
- [crates/polars-parquet/src/arrow/write/pages.rs](crates/polars-parquet/src/arrow/write/pages.rs)
- [crates/polars-parquet/src/arrow/write/primitive/nested.rs](crates/polars-parquet/src/arrow/write/primitive/nested.rs)
- [crates/polars-parquet/src/arrow/write/utils.rs](crates/polars-parquet/src/arrow/write/utils.rs)
- [crates/polars-parquet/src/parquet/encoding/hybrid_rle/mod.rs](crates/polars-parquet/src/parquet/encoding/hybrid_rle/mod.rs)
- [crates/polars-parquet/src/parquet/page/mod.rs](crates/polars-parquet/src/parquet/page/mod.rs)
- [crates/polars-parquet/src/parquet/read/compression.rs](crates/polars-parquet/src/parquet/read/compression.rs)
- [crates/polars-plan/src/plans/hive.rs](crates/polars-plan/src/plans/hive.rs)
- [crates/polars-stream/src/nodes/io_sources/multi_scan/pipeline/tasks/reader_starter.rs](crates/polars-stream/src/nodes/io_sources/multi_scan/pipeline/tasks/reader_starter.rs)
- [crates/polars-stream/src/nodes/io_sources/parquet/init.rs](crates/polars-stream/src/nodes/io_sources/parquet/init.rs)
- [crates/polars-stream/src/nodes/io_sources/parquet/row_group_decode.rs](crates/polars-stream/src/nodes/io_sources/parquet/row_group_decode.rs)
- [crates/polars/tests/it/io/parquet/write/binary.rs](crates/polars/tests/it/io/parquet/write/binary.rs)
- [crates/polars/tests/it/io/parquet/write/primitive.rs](crates/polars/tests/it/io/parquet/write/primitive.rs)
- [py-polars/tests/unit/io/files/empty_datapage_v2.snappy.parquet](py-polars/tests/unit/io/files/empty_datapage_v2.snappy.parquet)
- [py-polars/tests/unit/io/test_hive.py](py-polars/tests/unit/io/test_hive.py)
- [py-polars/tests/unit/io/test_lazy_parquet.py](py-polars/tests/unit/io/test_lazy_parquet.py)
- [py-polars/tests/unit/io/test_parquet.py](py-polars/tests/unit/io/test_parquet.py)
- [py-polars/tests/unit/io/test_partition.py](py-polars/tests/unit/io/test_partition.py)

</details>



This page documents Polars' high-performance Parquet I/O system, covering both eager and lazy reading/writing, row group processing, predicate and projection pushdown optimizations, and native Hive partitioning support.

## Overview

Polars implements a specialized Parquet engine designed for maximum throughput and memory efficiency. The system integrates deeply with the Polars query engine to push filters and projections directly into the file scanning process.

Key capabilities include:
- **Predicate Pushdown**: Using row group and page-level statistics to skip irrelevant data. [crates/polars-io/src/predicates.rs:18-84]()
- **Projection Pushdown**: Reading only the specific column chunks required for a query. [crates/polars-io/src/parquet/read/read_impl.rs:133-154]()
- **Parallel Reading**: Configurable strategies for concurrent processing of row groups or columns. [crates/polars-io/src/parquet/read/read_impl.rs:156-185]()
- **Hive Partitioning**: Automatic discovery and parsing of directory-based partitions. [crates/polars-plan/src/plans/hive.rs:62-74]()
- **Memory Mapping**: Zero-copy access to file data where possible. [crates/polars-io/src/parquet/read/read_impl.rs:15-15]()

Sources: [py-polars/tests/unit/io/test_parquet.py:49-63](), [crates/polars-io/src/parquet/read/read_impl.rs:1-24]()

## Parquet Reader Architecture

The Parquet reader manages the lifecycle of a read operation, from metadata parsing to final DataFrame construction via the internal reader pipeline and `RowGroupDecoder`.

```mermaid
graph TB
    subgraph "Entry Points"
        ReadPq["pl.read_parquet()"]
        ScanPq["pl.scan_parquet()"]
    end

    subgraph "Core Reader Entity"
        PqReader["ParquetReadImpl"]
        Metadata["FileMetadataRef<br/>(Thrift Footer)"]
        Options["ParquetOptions:<br/>- parallel: ParallelStrategy<br/>- low_memory: bool<br/>- hive_partitioning: bool"]
    end

    subgraph "Data Flow"
        Mmap["MmapBytesReader"]
        Decode["RowGroupDecoder::row_group_data_to_df()"]
        ChunkedArray["ChunkedArray/Series"]
        DF["DataFrame"]
    end

    ReadPq --> PqReader
    ScanPq --> PqReader
    PqReader --> Metadata
    PqReader --> Options
    Mmap --> PqReader
    PqReader --> Decode
    Decode --> ChunkedArray
    ChunkedArray --> DF

    style PqReader fill:#f9f9f9
    style Decode fill:#f9f9f9
```

**Key Components:**
- **`MmapBytesReader`**: Provides the underlying byte stream, often backed by a memory map for efficient random access. [crates/polars-io/src/mmap.rs:1-40]()
- **`FileMetadata`**: Contains the Parquet file schema, row group metadata, and column statistics. [crates/polars-io/src/parquet/read/read_impl.rs:21-21]()
- **`ParallelStrategy`**: Determines how Rayon or async executors are utilized across row groups or columns. [crates/polars-io/src/parquet/read/read_impl.rs:132-184]()

Sources: [crates/polars-stream/src/nodes/io_sources/parquet/init.rs:24-62](), [crates/polars-io/src/parquet/read/read_impl.rs:123-185]()

## Parallel Reading Strategies

Polars supports different parallelization modes to optimize for file structure and available CPU cores.

| Strategy | Function | Behavior |
| :--- | :--- | :--- |
| `RowGroups` | `rg_to_dfs_par_over_rg` | Parallelizes over row groups. Best for files with many row groups. [crates/polars-io/src/parquet/read/read_impl.rs:172-184]() |
| `Columns` | `rg_to_dfs_optionally_par_over_columns` | Parallelizes over columns within a row group. Best for "wide" files with few row groups. [crates/polars-io/src/parquet/read/read_impl.rs:189-201]() |
| `None` | - | Sequential processing of row groups and columns. [crates/polars-io/src/parquet/read/read_impl.rs:159-159]() |
| `Auto` | - | Automatically selects `RowGroups` or `Columns` based on file metadata. [crates/polars-io/src/parquet/read/read_impl.rs:158-185]() |

Sources: [crates/polars-io/src/parquet/read/read_impl.rs:156-185]()

## Pushdown Optimizations

### Predicate Pushdown (Statistics Filtering)
Polars uses min/max statistics stored in the Parquet footer to skip row groups and batches entirely before reading data.

1. **Statistic Extraction**: `ColumnStats` and metadata are retrieved via row group metadata evaluation. [crates/polars-mem-engine/src/scan_predicate/functions.rs:34-179]()
2. **Evaluation**: Skip masks are calculated using `calculate_row_group_pred_pushdown_skip_mask` to evaluate whether row groups can be bypassed. [crates/polars-stream/src/nodes/io_sources/parquet/init.rs:152-161]()
3. **Filtering**: If a row group's statistics prove no row can match the predicate, the group is skipped entirely. [crates/polars-stream/src/nodes/io_sources/parquet/init.rs:152-161]()

### Specialized Column Predicates
Common filters are optimized into `SpecializedColumnPredicate` and `SpecializedParquetColumnExpr` for page-level skipping:
- `Equal(Scalar)`
- `Between(Scalar, Scalar)`
- `EqualOneOf(Box<[Scalar]>`
- `StartsWith(Box<[u8]>`)
- `EndsWith(Box<[u8]>`)
- `RegexMatch(regex::bytes::Regex)`

Sources: [crates/polars-io/src/predicates.rs:18-84](), [crates/polars-stream/src/nodes/io_sources/parquet/init.rs:20-20]()

## Hive Partitioning Support

Hive partitioning allows Polars to treat directory structures as virtual columns during scanning.

```mermaid
graph LR
    subgraph "Directory Structure"
        Dir["root/year=2023/month=01/data.parquet"]
    end

    subgraph "Hive Parsing"
        PathParser["hive_partitions_from_paths()"]
        SchemaInference["Infer Partition Types<br/>(Int/Float/String/Temporal)"]
    end

    subgraph "Data Integration"
        Materialize["materialize_hive_partitions()"]
        Broadcast["Build Hive Partitions DataFrame"]
        FinalDF["DataFrame + Partition Columns"]
    end

    Dir --> PathParser
    PathParser --> SchemaInference
    SchemaInference --> Materialize
    Materialize --> Broadcast
    Broadcast --> FinalDF

    style PathParser fill:#f9f9f9
    style Materialize fill:#f9f9f9
```

**Implementation Details:**
- **Discovery**: Polars parses path components via `get_hive_parts_iter` to extract `key=value` patterns. [crates/polars-plan/src/plans/hive.rs:62-74]()
- **Inference & Materialization**: `hive_partitions_from_paths` infers types (such as dates or numeric types) and builds the corresponding partition columns. [crates/polars-plan/src/plans/hive.rs:80-197]()
- **Predicate Integration**: Hive columns participate fully in predicate pushdown, enabling file skipping based on partition constraints before any Parquet files are opened. [py-polars/tests/unit/io/test_hive.py:113-145]()

Sources: [crates/polars-plan/src/plans/hive.rs:62-197](), [py-polars/tests/unit/io/test_hive.py:113-145]()

## Writing Parquet Files

The writing process converts Polars DataFrames back into Parquet row groups and column chunks using `FileWriter`.

**Key Parameters:**
- **Compression**: Supports `lz4`, `uncompressed`, `snappy`, `gzip`, `brotli`, and `zstd`. [py-polars/tests/unit/io/test_parquet.py:65-72]()
- **Statistics**: Configurable via `StatisticsOptions` to write min/max, distinct counts, and null counts at the row group level. [crates/polars-parquet/src/arrow/write/mod.rs:57-81]()
- **Row Group Size**: Controls rows per group, impacting parallel read performance. [py-polars/tests/unit/io/test_parquet.py:101-101]()

Sources: [crates/polars-parquet/src/arrow/write/mod.rs:57-113](), [py-polars/tests/unit/io/test_parquet.py:65-106]()

## Deserialization and Type Handling

Polars maps Parquet physical types to Arrow and Polars data types during deserialization via `to_deserializer` and page decoding modules.

- **Validity and Filters**: Page validity bitmaps are combined with range or mask filters using `unspecialized_decode` to avoid unnecessary materialization of dropped rows. [crates/polars-parquet/src/arrow/read/deserialize/utils/mod.rs:121-182]()
- **Sortedness**: Polars attempts to preserve sorting maps via `try_set_sorted_flag` using Parquet `sorting_columns` metadata. [crates/polars-io/src/parquet/read/read_impl.rs:63-98]()

Sources: [crates/polars-io/src/parquet/read/read_impl.rs:63-120](), [crates/polars-parquet/src/arrow/read/deserialize/utils/mod.rs:121-182]()

---

# Page: SQL Interface

# SQL Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/polars-compute/src/approx_quantile.rs](crates/polars-compute/src/approx_quantile.rs)
- [crates/polars-sql/Cargo.toml](crates/polars-sql/Cargo.toml)
- [crates/polars-sql/src/context.rs](crates/polars-sql/src/context.rs)
- [crates/polars-sql/src/functions.rs](crates/polars-sql/src/functions.rs)
- [crates/polars-sql/src/sql_expr.rs](crates/polars-sql/src/sql_expr.rs)
- [crates/polars-sql/src/sql_visitors.rs](crates/polars-sql/src/sql_visitors.rs)
- [crates/polars-sql/src/subquery.rs](crates/polars-sql/src/subquery.rs)
- [crates/polars-sql/tests/functions_string.rs](crates/polars-sql/tests/functions_string.rs)
- [crates/polars-sql/tests/simple_exprs.rs](crates/polars-sql/tests/simple_exprs.rs)
- [crates/polars-sql/tests/statements.rs](crates/polars-sql/tests/statements.rs)
- [examples/datasets/.gitignore](examples/datasets/.gitignore)
- [py-polars/docs/source/reference/sql/functions/aggregate.rst](py-polars/docs/source/reference/sql/functions/aggregate.rst)
- [py-polars/tests/unit/sql/test_array.py](py-polars/tests/unit/sql/test_array.py)
- [py-polars/tests/unit/sql/test_correlated_subqueries.py](py-polars/tests/unit/sql/test_correlated_subqueries.py)
- [py-polars/tests/unit/sql/test_exists_subqueries.py](py-polars/tests/unit/sql/test_exists_subqueries.py)
- [py-polars/tests/unit/sql/test_filter_clause.py](py-polars/tests/unit/sql/test_filter_clause.py)
- [py-polars/tests/unit/sql/test_group_by.py](py-polars/tests/unit/sql/test_group_by.py)
- [py-polars/tests/unit/sql/test_joins.py](py-polars/tests/unit/sql/test_joins.py)
- [py-polars/tests/unit/sql/test_literals.py](py-polars/tests/unit/sql/test_literals.py)
- [py-polars/tests/unit/sql/test_miscellaneous.py](py-polars/tests/unit/sql/test_miscellaneous.py)
- [py-polars/tests/unit/sql/test_numeric.py](py-polars/tests/unit/sql/test_numeric.py)
- [py-polars/tests/unit/sql/test_operators.py](py-polars/tests/unit/sql/test_operators.py)
- [py-polars/tests/unit/sql/test_order_by.py](py-polars/tests/unit/sql/test_order_by.py)
- [py-polars/tests/unit/sql/test_set_ops.py](py-polars/tests/unit/sql/test_set_ops.py)
- [py-polars/tests/unit/sql/test_strings.py](py-polars/tests/unit/sql/test_strings.py)
- [py-polars/tests/unit/sql/test_structs.py](py-polars/tests/unit/sql/test_structs.py)
- [py-polars/tests/unit/sql/test_subqueries.py](py-polars/tests/unit/sql/test_subqueries.py)
- [py-polars/tests/unit/sql/test_table_operations.py](py-polars/tests/unit/sql/test_table_operations.py)
- [py-polars/tests/unit/sql/test_temporal.py](py-polars/tests/unit/sql/test_temporal.py)
- [py-polars/tests/unit/sql/test_wildcard_opts.py](py-polars/tests/unit/sql/test_wildcard_opts.py)
- [py-polars/tests/unit/sql/test_window_functions.py](py-polars/tests/unit/sql/test_window_functions.py)

</details>



## Purpose and Scope

This page documents Polars' SQL interface and database I/O capabilities. It covers:

- **SQL Interface**: The `SQLContext` system that translates SQL queries into Polars logical plans [crates/polars-sql/src/context.rs:47-53]().
- **Table Functions**: SQL functions for reading files (CSV, Parquet, JSON, IPC) directly within queries [crates/polars-sql/src/table_functions.rs:22-157]().
- **SQL-to-Expression Conversion**: The internal `SQLExprVisitor` pattern that maps SQL AST nodes to Polars `Expr` nodes [crates/polars-sql/src/sql_expr.rs:109-113]().
- **Subquery Rewrites**: Decorrelation and join-lowering logic for `EXISTS`, `IN`, and scalar subqueries [crates/polars-sql/src/subquery.rs:1-40]().

For general I/O architecture and format handlers, see [I/O Architecture](#7.1). For CSV/Parquet-specific features, see [CSV and NDJSON I/O](#7.2) and [Parquet I/O and Hive Partitioning](#7.3).

Sources: `[crates/polars-sql/src/context.rs:47-53]`, `[crates/polars-sql/src/sql_expr.rs:109-113]`, `[crates/polars-sql/src/subquery.rs:1-40]`, `[crates/polars-sql/src/table_functions.rs:22-192]`

---

## 1. SQL Interface Architecture

The SQL interface is implemented in the `crates/polars-sql` crate [crates/polars-sql/Cargo.toml:1-10](). It acts as a transpiler that converts SQL strings into Polars' lazy evaluation IR (Intermediate Representation), allowing SQL queries to benefit from Polars' query optimizer and execution engine.

### SQLContext Structure

The `SQLContext` struct is the central state manager for SQL execution. It tracks registered tables, Common Table Expressions (CTEs), and function registries [crates/polars-sql/src/context.rs:47-53]().

Title: "SQLContext Code Entity Map"
```mermaid
graph TB
    subgraph "Python Layer"
        PySQL["pl.sql()<br/>pl.SQLContext"]
    end
    
    subgraph "Rust SQLContext Space"
        SQLContext["SQLContext"]
        TableMap["table_map<br/>Arc<RwLock<PlHashMap<String, LazyFrame>>>"]
        FunctionReg["function_registry<br/>Arc<dyn FunctionRegistry>"]
        Arenas["lp_arena: Arena<IR><br/>expr_arena: Arena<AExpr>"]
        CTEMap["cte_map<br/>PlHashMap<String, LazyFrame>"]
    end
    
    subgraph "SQL Parser Integration"
        SQLParser["sqlparser::Parser"]
        Dialect["GenericDialect"]
    end
    
    PySQL --> SQLContext
    SQLContext --> TableMap
    SQLContext --> FunctionReg
    SQLContext --> Arenas
    SQLContext --> CTEMap
    SQLContext --> SQLParser
    SQLParser --> Dialect
```

**SQLContext Core Components**

| Component | Type | Purpose |
|-----------|------|---------|
| `table_map` | `Arc<RwLock<PlHashMap<String, LazyFrame>>>` | Globally registered tables available for querying [crates/polars-sql/src/context.rs:146](). |
| `function_registry` | `Arc<dyn FunctionRegistry>` | Registry for mapping SQL function names to Polars expressions [crates/polars-sql/src/context.rs:147](). |
| `lp_arena` | `Arena<IR>` | Arena for storing the logical plan nodes [crates/polars-sql/src/context.rs:148](). |
| `expr_arena` | `Arena<AExpr>` | Arena for storing expression nodes [crates/polars-sql/src/context.rs:149](). |
| `cte_map` | `PlHashMap<String, LazyFrame>` | Scoped Common Table Expressions for the current query [crates/polars-sql/src/context.rs:151](). |

Sources: `[crates/polars-sql/Cargo.toml:1-10]`, `[crates/polars-sql/src/context.rs:47-53]`, `[crates/polars-sql/src/context.rs:146-155]`

### Query Execution Flow

Execution follows a pipeline from raw string parsing to a finalized `LazyFrame` [crates/polars-sql/src/context.rs:244-300]().

Title: "Query Execution Flow Diagram"
```mermaid
graph TD
    SQLQuery["SQLQueryString"]
    Parse["Parser::parse_sql()"]
    AST["Statement::Query"]
    
    ExecStmt["execute_statement()"]
    
    subgraph "Statement Routing"
        Select["execute_query()"]
        CreateTable["execute_create_table()"]
    end
    
    subgraph "Query Internal Processing"
        SetExpr["process_set_expr()"]
        SelectLogic["execute_select()"]
    end
    
    Result["LazyFrame"]
    
    SQLQuery --> Parse
    Parse --> AST
    AST --> ExecStmt
    ExecStmt --> Select
    ExecStmt --> CreateTable
    Select --> SetExpr
    SetExpr --> SelectLogic
    SelectLogic --> Result
```

**Key Execution Stages**:
1. **Parsing**: Uses `sqlparser` with `GenericDialect` [crates/polars-sql/src/context.rs:25-26]().
2. **Statement Handling**: `execute_statement` dispatches the AST node to specific logic (e.g., `execute_query` for SELECT) [crates/polars-sql/src/context.rs:244-300]().
3. **Projection Disambiguation**: The system handles qualified wildcards (e.g., `tbl.*`) and resolves potential column name conflicts using `disambiguate_projection_cols` [crates/polars-sql/src/context.rs:78-101]().

Sources: `[crates/polars-sql/src/context.rs:25-26]`, `[crates/polars-sql/src/context.rs:78-101]`, `[crates/polars-sql/src/context.rs:244-300]`

---

## 2. SQL Expression Translation

SQL expressions are converted to Polars `Expr` nodes via the `SQLExprVisitor` [crates/polars-sql/src/sql_expr.rs:109-113]().

### Expression Visitor Logic

Title: "SQLExprVisitor Code Entity Map"
```mermaid
graph LR
    subgraph "SQL AST Space"
        SQLExpr["sqlparser::ast::Expr"]
        BinaryOp["BinaryOp"]
        Func["Function"]
        Ident["Ident"]
    end
    
    subgraph "Visitor Implementation"
        Visitor["SQLExprVisitor"]
        Visit["visit_expr()"]
    end
    
    subgraph "Polars Expr Space"
        PExpr["polars_lazy::dsl::Expr"]
        PCol["col()"]
        PLit["lit()"]
        PBin["Binary Expression"]
    end
    
    SQLExpr --> Visitor
    Visitor --> Visit
    Visit --> PExpr
    BinaryOp --> Visit
    Ident --> Visit
    Visit --> PCol
    Visit --> PLit
    Visit --> PBin
```

**Translation Rules**:
- **Identifiers**: Resolved to column references via `col(name)` [crates/polars-sql/src/sql_expr.rs:333](). Compound identifiers (e.g., `schema.table.column`) are resolved using `resolve_compound_identifier` [crates/polars-sql/src/sql_expr.rs:338]().
- **Literals**: Converted to Polars literals (`lit`). String literals may be implicitly cast to Dates or Datetimes if compared against temporal columns [crates/polars-sql/src/sql_expr.rs:116-132]().
- **Membership**: Three-valued logic for `IN` expressions is handled by `sql_in_membership` [crates/polars-sql/src/sql_expr.rs:87-92]().

Sources: `[crates/polars-sql/src/sql_expr.rs:87-92]`, `[crates/polars-sql/src/sql_expr.rs:109-132]`, `[crates/polars-sql/src/sql_expr.rs:333-350]`

---

## 3. Subquery Rewrites and Join Lowering

The `polars-sql` crate implements advanced subquery rewriting capabilities [crates/polars-sql/src/subquery.rs:1-4](). It transforms `[NOT] EXISTS` and `[NOT] IN (subquery)` predicates into semi or anti joins, decorrelating equi-correlation predicates into join keys [crates/polars-sql/src/subquery.rs:1-3]().

- **Conjunction Rewrites**: `rewrite_subquery_conjuncts` evaluates WHERE clause conjuncts to extract subquery predicates and route them to join-lowering routines [crates/polars-sql/src/subquery.rs:40-47]().
- **Uncorrelated Subqueries**: `try_rewrite_uncorrelated_subquery_conjunct` maps scalar and multi-row subqueries to explicit semi/anti joins or scalar expression evaluations [crates/polars-sql/src/subquery.rs:157-166]().

Sources: `[crates/polars-sql/src/subquery.rs:1-47]`, `[crates/polars-sql/src/subquery.rs:157-166]`

---

## 4. SQL Function Support

Functions in SQL are categorized and handled by the `SQLFunctionVisitor` [crates/polars-sql/src/functions.rs:38-43]().

### Supported Function Categories

| Category | Enum Variant | Examples |
|----------|-------------|----------|
| **Bitwise** | `BitAnd`, `BitOr`, `BitXor` [crates/polars-sql/src/functions.rs:52-80]() | `BIT_AND(a, b)`, `BIT_OR(a, b)` |
| **Math** | `Abs`, `Ceil`, `Floor`, `Round` [crates/polars-sql/src/functions.rs:85-182]() | `ABS(x)`, `ROUND(x, 2)` |
| **Trig** | `Sin`, `Cos`, `Tan` [crates/polars-sql/src/functions.rs:199-221]() | `SIN(x)`, `COS(x)` |
| **Aggregate**| `Sum`, `Avg`, `Count`, `StdDev` [py-polars/tests/unit/sql/test_group_by.py:33-40]() | `COUNT(DISTINCT x)`, `STDDEV(v1)` |
| **Window**| WindowSpec / Over clauses [py-polars/tests/unit/sql/test_miscellaneous.py:158]() | `ROW_NUMBER() OVER (ORDER BY x)` |

**Function Argument Handling**:
The visitor processes `FunctionArg` nodes [crates/polars-sql/src/functions.rs:22-29](). It handles distinct specifiers (e.g., `COUNT(DISTINCT x)`) and expression parameters [py-polars/tests/unit/sql/test_group_by.py:68]() [py-polars/tests/unit/sql/test_miscellaneous.py:108]().

Sources: `[crates/polars-sql/src/functions.rs:22-221]`, `[py-polars/tests/unit/sql/test_group_by.py:33-68]`, `[py-polars/tests/unit/sql/test_miscellaneous.py:108-158]`

---

## 5. Table Functions and Database I/O

Table functions allow Polars to scan files directly within a SQL `FROM` clause [crates/polars-sql/src/table_functions.rs:22-157]().

**Supported Table Functions**:
- `read_csv('path.csv')`: Maps to `LazyCsvReader` [crates/polars-sql/src/table_functions.rs:125]().
- `read_parquet('path.parquet')`: Maps to `scan_parquet` [crates/polars-sql/src/table_functions.rs:142]().
- `read_ipc('path.ipc')`: Maps to `scan_ipc` [crates/polars-sql/src/table_functions.rs:157]().
- `read_json('path.json')`: Maps to `LazyJsonLineReader` [crates/polars-sql/src/table_functions.rs:157]().

Sources: `[crates/polars-sql/src/table_functions.rs:22-192]`

---

## 6. SQL Dialect and Parser Configuration

Polars utilizes the `sqlparser` crate with `GenericDialect` to parse standard SQL queries combined with Polars-specific operators [crates/polars-sql/src/context.rs:25-26]().

| Feature | Implementation |
|---------|----------------|
| **Dialect** | `GenericDialect` [crates/polars-sql/src/context.rs:25-26](). |
| **Wildcard Options** | Supports `EXCLUDE`, `ILIKE`, `RENAME`, and `REPLACE` on `SELECT *` [crates/polars-sql/src/context.rs:58-63](). |
| **Join Types** | Supports `INNER`, `LEFT`, `RIGHT`, `FULL`, `CROSS`, `SEMI`, and `ANTI` joins [py-polars/tests/unit/sql/test_joins.py:30-68](). |
| **Set Operations** | Supports `UNION`, `EXCEPT`, and `INTERSECT` [py-polars/tests/unit/sql/test_set_ops.py:11-71](). |

Sources: `[crates/polars-sql/src/context.rs:25-63]`, `[py-polars/tests/unit/sql/test_joins.py:30-68]`, `[py-polars/tests/unit/sql/test_set_ops.py:11-71]`

---

# Page: Other Formats and Database I/O

# Other Formats and Database I/O

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/polars-arrow/src/io/ipc/read/common.rs](crates/polars-arrow/src/io/ipc/read/common.rs)
- [crates/polars-arrow/src/io/ipc/read/file.rs](crates/polars-arrow/src/io/ipc/read/file.rs)
- [crates/polars-arrow/src/io/ipc/read/flight.rs](crates/polars-arrow/src/io/ipc/read/flight.rs)
- [crates/polars-arrow/src/io/ipc/read/mod.rs](crates/polars-arrow/src/io/ipc/read/mod.rs)
- [crates/polars-arrow/src/io/ipc/read/reader.rs](crates/polars-arrow/src/io/ipc/read/reader.rs)
- [crates/polars-arrow/src/io/ipc/read/stream.rs](crates/polars-arrow/src/io/ipc/read/stream.rs)
- [crates/polars-arrow/src/io/ipc/write/stream.rs](crates/polars-arrow/src/io/ipc/write/stream.rs)
- [crates/polars-arrow/src/record_batch.rs](crates/polars-arrow/src/record_batch.rs)
- [crates/polars-core/src/frame/chunks.rs](crates/polars-core/src/frame/chunks.rs)
- [crates/polars-core/src/frame/upstream_traits.rs](crates/polars-core/src/frame/upstream_traits.rs)
- [crates/polars-core/src/scalar/from.rs](crates/polars-core/src/scalar/from.rs)
- [crates/polars-io/src/ipc/mod.rs](crates/polars-io/src/ipc/mod.rs)
- [crates/polars-ops/src/frame/join/merge_join.rs](crates/polars-ops/src/frame/join/merge_join.rs)
- [crates/polars-plan/src/dsl/options/iceberg_sink_state.rs](crates/polars-plan/src/dsl/options/iceberg_sink_state.rs)
- [crates/polars-python/src/io/scan_options.rs](crates/polars-python/src/io/scan_options.rs)
- [crates/polars-stream/src/nodes/io_sources/ipc/builder.rs](crates/polars-stream/src/nodes/io_sources/ipc/builder.rs)
- [crates/polars-stream/src/nodes/io_sources/ipc/mod.rs](crates/polars-stream/src/nodes/io_sources/ipc/mod.rs)
- [crates/polars-stream/src/nodes/io_sources/ipc/record_batch_data_fetch.rs](crates/polars-stream/src/nodes/io_sources/ipc/record_batch_data_fetch.rs)
- [crates/polars-stream/src/nodes/io_sources/ipc/record_batch_decode.rs](crates/polars-stream/src/nodes/io_sources/ipc/record_batch_decode.rs)
- [docs/source/_build/scripts/macro.py](docs/source/_build/scripts/macro.py)
- [py-polars/src/polars/io/_utils.py](py-polars/src/polars/io/_utils.py)
- [py-polars/src/polars/io/csv/functions.py](py-polars/src/polars/io/csv/functions.py)
- [py-polars/src/polars/io/database/_arrow_registry.py](py-polars/src/polars/io/database/_arrow_registry.py)
- [py-polars/src/polars/io/database/_cursor_proxies.py](py-polars/src/polars/io/database/_cursor_proxies.py)
- [py-polars/src/polars/io/database/_executor.py](py-polars/src/polars/io/database/_executor.py)
- [py-polars/src/polars/io/database/_inference.py](py-polars/src/polars/io/database/_inference.py)
- [py-polars/src/polars/io/database/_utils.py](py-polars/src/polars/io/database/_utils.py)
- [py-polars/src/polars/io/database/functions.py](py-polars/src/polars/io/database/functions.py)
- [py-polars/src/polars/io/delta/_dataset.py](py-polars/src/polars/io/delta/_dataset.py)
- [py-polars/src/polars/io/delta/_utils.py](py-polars/src/polars/io/delta/_utils.py)
- [py-polars/src/polars/io/delta/functions.py](py-polars/src/polars/io/delta/functions.py)
- [py-polars/src/polars/io/iceberg/_dataset.py](py-polars/src/polars/io/iceberg/_dataset.py)
- [py-polars/src/polars/io/iceberg/_sink.py](py-polars/src/polars/io/iceberg/_sink.py)
- [py-polars/src/polars/io/iceberg/_utils.py](py-polars/src/polars/io/iceberg/_utils.py)
- [py-polars/src/polars/io/iceberg/functions.py](py-polars/src/polars/io/iceberg/functions.py)
- [py-polars/src/polars/io/ipc/functions.py](py-polars/src/polars/io/ipc/functions.py)
- [py-polars/src/polars/io/ndjson.py](py-polars/src/polars/io/ndjson.py)
- [py-polars/src/polars/io/parquet/functions.py](py-polars/src/polars/io/parquet/functions.py)
- [py-polars/src/polars/io/scan_options/_options.py](py-polars/src/polars/io/scan_options/_options.py)
- [py-polars/tests/unit/io/database/conftest.py](py-polars/tests/unit/io/database/conftest.py)
- [py-polars/tests/unit/io/database/test_async.py](py-polars/tests/unit/io/database/test_async.py)
- [py-polars/tests/unit/io/database/test_read.py](py-polars/tests/unit/io/database/test_read.py)
- [py-polars/tests/unit/io/database/test_write.py](py-polars/tests/unit/io/database/test_write.py)
- [py-polars/tests/unit/io/test_delta.py](py-polars/tests/unit/io/test_delta.py)
- [py-polars/tests/unit/io/test_iceberg.py](py-polars/tests/unit/io/test_iceberg.py)
- [py-polars/tests/unit/io/test_ipc.py](py-polars/tests/unit/io/test_ipc.py)
- [py-polars/tests/unit/io/test_lazy_csv.py](py-polars/tests/unit/io/test_lazy_csv.py)
- [py-polars/tests/unit/io/test_lazy_ipc.py](py-polars/tests/unit/io/test_lazy_ipc.py)

</details>



This page documents Polars' integration with specialized storage formats (Spreadsheets, Avro, IPC/Arrow), modern table formats (Delta Lake, Iceberg), and external database connectivity. It covers the implementation details of how Polars bridges the gap between these diverse data sources and its internal memory representation.

## Spreadsheet Support (Excel/ODS)

Polars supports reading Excel (`.xlsx`, `.xls`, `.xlsb`) and OpenDocument (`.ods`) files through several engines. The primary Rust-backed engine is `calamine`, which offers high performance without external dependencies.

### Implementation and Engines
Spreadsheet reading is implemented via `read_excel` and `read_ods` functions. For Excel, users can select between different engines depending on the file type and performance requirements:
*   **calamine**: A pure Rust engine supporting most Excel formats.
*   **openpyxl**: A Python-based engine for `.xlsx` files.
*   **xlsx2csv**: Converts Excel to CSV before ingestion.

Sources: [py-polars/tests/unit/io/test_spreadsheet.py:100-114](), [py-polars/src/polars/io/spreadsheet/functions.py:1-50]()

---

## IPC and Arrow Integration

The Inter-Process Communication (IPC) format, based on Apache Arrow, is Polars' "native" serialization format. It allows for zero-order or near-zero-copy data transfer.

### Data Flow for IPC I/O
Polars provides both file-based (`read_ipc`, `write_ipc`) [py-polars/src/polars/io/ipc/functions.py:57-66]() and stream-based (`read_ipc_stream`, `write_ipc_stream`) [py-polars/tests/unit/io/test_ipc.py:28-40]() interfaces.

| Feature | Description |
| :--- | :--- |
| **Compression** | Supports `uncompressed`, `lz4`, and `zstd`. |
| **Projection** | Column selection is pushed down to the reader via `parse_columns_arg` to avoid loading unnecessary data [py-polars/src/polars/io/ipc/functions.py:126-126](). |
| **Memory Mapping** | `read_ipc` can memory-map files for efficient access to large datasets. |

### IPC Architecture & Code Mapping
```mermaid
graph TD
    subgraph "Code Entity Space"
        DF["pl.DataFrame"]
        ReadIpc["pl.read_ipc() / pl.scan_ipc()"]
        WriteIpc["DataFrame.write_ipc()"]
        PyIpc["pyarrow.ipc"]
    end
    subgraph "Natural Language Space"
        User["User Application"]
        IPCFile["Arrow IPC / Feather v2 File"]
    end
    
    User --> ReadIpc
    User --> WriteIpc
    ReadIpc --> PyIpc
    WriteIpc --> DF
    PyIpc --> IPCFile
    IPCFile --> ReadIpc
```
Sources: [py-polars/src/polars/io/ipc/functions.py:57-126](), [py-polars/tests/unit/io/test_ipc.py:27-40]()

---

## Database I/O

Polars interacts with relational databases using two primary execution strategies: URI-based reading (via `connectorx` or `adbc`) and connection-based reading (standard Python DBAPI2).

### Implementation: `read_database`
The `read_database` function detects the provided connection type and selects the appropriate internal handler via `ConnectionExecutor` or arrow registry helpers.

1.  **ConnectorX**: A high-performance Rust-based library that Polars uses for URI-based parallel ingestion.
2.  **ADBC (Arrow Database Connectivity)**: Uses Arrow-native drivers for databases like SQLite and PostgreSQL to minimize serialization overhead.
3.  **DBAPI2**: Fallback for standard Python connections (e.g., `sqlite3`, `psycopg2`).

### Database Connectivity Architecture
```mermaid
graph LR
    subgraph "Code Entity Space"
        ReadDB["pl.read_database()"]
        ReadDBUri["pl.read_database_uri()"]
        Exec["ConnectionExecutor"]
        Registry["ARROW_DRIVER_REGISTRY"]
    end
    
    User["User Code"] --> ReadDB
    User --> ReadDBUri
    ReadDB --> Exec
    ReadDBUri --> Registry
    Exec --> DBAPI["DBAPI2 Cursor"]
    Registry --> ConnectorX["connectorx / adbc"]
```
Sources: [py-polars/tests/unit/io/database/test_read.py:133-143](), [py-polars/src/polars/io/database/_executor.py:1-50]()

---

## Table Formats: Delta Lake and Iceberg

Polars provides native-like support for modern table formats through `scan_delta` and `scan_iceberg` interfaces, which integrate with `deltalake` and `pyiceberg` Python packages.

### Delta Lake
Implementation relies on `DeltaDataset` to resolve table versions, time travel parameters, and cloud storage options [py-polars/tests/unit/io/test_delta.py:62-73]().
*   **Version Travel**: Supports loading specific table versions using `version` or `datetime` timestamps [py-polars/tests/unit/io/test_delta.py:82-115]().
*   **Predicate Pushdown**: Predicates are converted and pushed down to the underlying Parquet files where possible.

### Iceberg
The Iceberg implementation uses `IcebergScanResolver` and `IcebergTableWrap` to manage metadata, storage properties, and snapshot resolution [py-polars/tests/unit/io/test_iceberg.py:166-187](), [py-polars/src/polars/io/iceberg/_dataset.py:35-62]().
*   **Snapshot Resolution**: Users can specify a `snapshot_id` or incremental append scans via `_new_pyiceberg_scan` [py-polars/src/polars/io/iceberg/_utils.py:56-77]().
*   **Metadata Statistics**: Polars leverages Iceberg data file statistics to prune files before materializing arrow record batches.

Sources: [py-polars/tests/unit/io/test_delta.py:62-73](), [py-polars/src/polars/io/iceberg/_dataset.py:35-62](), [py-polars/src/polars/io/iceberg/_utils.py:56-77](), [py-polars/tests/unit/io/test_iceberg.py:166-187]()

---

## PyArrow Dataset Integration

For formats not natively supported by Polars' scanner (or for complex Hive-partitioned datasets), Polars can wrap a `pyarrow.dataset`.

### `scan_pyarrow_dataset`
This function registers an `AnonymousScan` or Python dataset IR within the Polars query planner.
*   **Predicate Pushdown**: Polars attempts to convert its internal `Expr` filters into PyArrow `compute.Expression` filters via conversion utils.
*   **Data Flow**: The PyArrow dataset yields record batches which are converted into Polars dataframes via zero-copy FFI (`from_arrow`).

**Dataset Expansion Logic**
The `expand_datasets` optimizer pass handles the conversion of Python dataset representations into concrete scan operations.

```mermaid
graph TD
    subgraph "Query Planning"
        DS_IR["FileScanIR::PythonDataset"]
        Opt["expand_datasets()"]
    end
    subgraph "Python/Rust FFI"
        PA_DS["pyarrow.dataset"]
        Conv["try_convert_pyarrow_predicate()"]
    end
    DS_IR --> Opt
    Opt --> Conv
    Conv --> PA_DS
    PA_DS -- "RecordBatches" --> DF["Polars DataFrame"]
```
Sources: [py-polars/src/polars/io/iceberg/_utils.py:174-198](), [crates/polars-plan/src/plans/optimizer/expand_datasets.rs:1-50]()

---

## Avro Support

Avro support is provided via the `polars-io` crate and is exposed through `read_avro`.
*   **Compression**: Supports standard Avro compressions like `snappy` and `deflate`.
*   **Implementation**: Leverages underlying schema mapping logic within the Rust core to map Avro records directly into Polars `ChunkedArray` columns.

Sources: [crates/polars-python/Cargo.toml:140-160]()

---

# Page: Core API and Functions

# Core API and Functions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [py-polars/docs/source/reference/dataframe/descriptive.rst](py-polars/docs/source/reference/dataframe/descriptive.rst)
- [py-polars/docs/source/reference/dataframe/modify_select.rst](py-polars/docs/source/reference/dataframe/modify_select.rst)
- [py-polars/docs/source/reference/expressions/modify_select.rst](py-polars/docs/source/reference/expressions/modify_select.rst)
- [py-polars/docs/source/reference/lazyframe/modify_select.rst](py-polars/docs/source/reference/lazyframe/modify_select.rst)
- [py-polars/docs/source/reference/series/modify_select.rst](py-polars/docs/source/reference/series/modify_select.rst)

</details>



This page provides an overview of common DataFrame and Series operations in Polars, forming the backbone of user-facing data manipulation tasks. As a parent page, it introduces the primary operation categories and links to detailed child pages for in-depth coverage.

For underlying data structures, see [Core Data Structures](#2). For expression evaluation internals, see [Expression Evaluation System](#4).

## Overview of Operation Categories

Polars organizes its core API into three primary functional domains: individual DataFrame/Series transformations, multi-dataset combinations, and aggregations/groupings.

```mermaid
graph TB
    CoreAPI["Core API and Functions"]
    
    DFOps["DataFrame Operations<br/>(8.1)"]
    CombFunc["Data Combination Functions<br/>(8.2)"]
    AggGroupBy["Aggregation and GroupBy<br/>(8.3)"]
    
    CoreAPI --> DFOps
    CoreAPI --> CombFunc
    CoreAPI --> AggGroupBy
```
Sources: [py-polars/docs/source/reference/dataframe/modify_select.rst:1-80](), [py-polars/docs/source/reference/series/modify_select.rst:1-70]()

---

## 8.1 DataFrame Operations

DataFrame and Series operations cover single-table transformations such as column selection, filtering, sorting, reshaping (pivot, unpivot, transpose), sampling, top-k selection, gathering, and conditional value assignments. These are exposed through Python APIs on `DataFrame`, `LazyFrame`, `Series`, and via the Expression DSL (`Expr`).

For detailed coverage of selection, filtering, transformation, reshaping, and conditional methods, see [DataFrame Operations](#8.1).

Sources: [py-polars/docs/source/reference/dataframe/modify_select.rst:1-80](), [py-polars/docs/source/reference/lazyframe/modify_select.rst:1-56]()

---

## 8.2 Data Combination Functions

Data combination operations merge, concatenate, or join multiple data structures together. This includes vertical, horizontal, and diagonal concatenation, as well as complex join variants (equi, asof, cross, semi, anti, and inequality joins), set unions, and horizontal row-wise functions.

For detailed coverage of joining algorithms, concatenation strategies, and horizontal functions, see [Data Combination Functions](#8.2).

Sources: [py-polars/docs/source/reference/dataframe/modify_select.rst:39-41](), [py-polars/docs/source/reference/lazyframe/modify_select.rst:29-31]()

---

## 8.3 Aggregation and GroupBy

Aggregation and grouping mechanisms allow reducing data across partitions or rolling time windows. This encompasses standard `group_by`, statistical summaries, unique counting, rolling/dynamic group-by operations, window functions (`over`), and distinct element extractions.

For detailed coverage of group-by execution, window functions, descriptive statistics, and rolling calculations, see [Aggregation and GroupBy](#8.3).

Sources: [py-polars/docs/source/reference/dataframe/descriptive.rst:1-19](), [py-polars/docs/source/reference/dataframe/modify_select.rst:29-30]()

---

# Page: DataFrame Operations

# DataFrame Operations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/polars-arrow/src/array/primitive/mod.rs](crates/polars-arrow/src/array/primitive/mod.rs)
- [crates/polars-arrow/src/array/primitive/mutable.rs](crates/polars-arrow/src/array/primitive/mutable.rs)
- [crates/polars-arrow/src/legacy/bit_util.rs](crates/polars-arrow/src/legacy/bit_util.rs)
- [crates/polars-arrow/src/legacy/kernels/mod.rs](crates/polars-arrow/src/legacy/kernels/mod.rs)
- [crates/polars-arrow/src/legacy/kernels/time.rs](crates/polars-arrow/src/legacy/kernels/time.rs)
- [crates/polars-arrow/src/legacy/trusted_len/boolean.rs](crates/polars-arrow/src/legacy/trusted_len/boolean.rs)
- [crates/polars-arrow/src/legacy/utils.rs](crates/polars-arrow/src/legacy/utils.rs)
- [crates/polars-arrow/src/trusted_len.rs](crates/polars-arrow/src/trusted_len.rs)
- [crates/polars-arrow/src/types/bit_chunk.rs](crates/polars-arrow/src/types/bit_chunk.rs)
- [crates/polars-arrow/src/types/mod.rs](crates/polars-arrow/src/types/mod.rs)
- [crates/polars-compute/src/gather/binview.rs](crates/polars-compute/src/gather/binview.rs)
- [crates/polars-compute/src/gather/mod.rs](crates/polars-compute/src/gather/mod.rs)
- [crates/polars-core/src/chunked_array/arg_min_max.rs](crates/polars-core/src/chunked_array/arg_min_max.rs)
- [crates/polars-core/src/chunked_array/logical/categorical.rs](crates/polars-core/src/chunked_array/logical/categorical.rs)
- [crates/polars-core/src/chunked_array/ops/any_value.rs](crates/polars-core/src/chunked_array/ops/any_value.rs)
- [crates/polars-core/src/chunked_array/ops/bits.rs](crates/polars-core/src/chunked_array/ops/bits.rs)
- [crates/polars-core/src/chunked_array/ops/compare_inner.rs](crates/polars-core/src/chunked_array/ops/compare_inner.rs)
- [crates/polars-core/src/chunked_array/ops/fill_null.rs](crates/polars-core/src/chunked_array/ops/fill_null.rs)
- [crates/polars-core/src/chunked_array/ops/float_sorted_arg_max.rs](crates/polars-core/src/chunked_array/ops/float_sorted_arg_max.rs)
- [crates/polars-core/src/chunked_array/ops/gather.rs](crates/polars-core/src/chunked_array/ops/gather.rs)
- [crates/polars-core/src/chunked_array/ops/search_sorted.rs](crates/polars-core/src/chunked_array/ops/search_sorted.rs)
- [crates/polars-core/src/chunked_array/ops/sort/arg_bottom_k.rs](crates/polars-core/src/chunked_array/ops/sort/arg_bottom_k.rs)
- [crates/polars-core/src/chunked_array/ops/sort/arg_sort.rs](crates/polars-core/src/chunked_array/ops/sort/arg_sort.rs)
- [crates/polars-core/src/chunked_array/ops/sort/arg_sort_multiple.rs](crates/polars-core/src/chunked_array/ops/sort/arg_sort_multiple.rs)
- [crates/polars-core/src/chunked_array/ops/sort/categorical.rs](crates/polars-core/src/chunked_array/ops/sort/categorical.rs)
- [crates/polars-core/src/chunked_array/ops/sort/mod.rs](crates/polars-core/src/chunked_array/ops/sort/mod.rs)
- [crates/polars-core/src/chunked_array/ops/sort/options.rs](crates/polars-core/src/chunked_array/ops/sort/options.rs)
- [crates/polars-core/src/chunked_array/ops/zip.rs](crates/polars-core/src/chunked_array/ops/zip.rs)
- [crates/polars-core/src/frame/explode.rs](crates/polars-core/src/frame/explode.rs)
- [crates/polars-core/src/frame/group_by/aggregations/agg_list.rs](crates/polars-core/src/frame/group_by/aggregations/agg_list.rs)
- [crates/polars-core/src/frame/row/av_buffer.rs](crates/polars-core/src/frame/row/av_buffer.rs)
- [crates/polars-core/src/frame/row/dataframe.rs](crates/polars-core/src/frame/row/dataframe.rs)
- [crates/polars-core/src/frame/row/mod.rs](crates/polars-core/src/frame/row/mod.rs)
- [crates/polars-core/src/frame/row/transpose.rs](crates/polars-core/src/frame/row/transpose.rs)
- [crates/polars-core/src/series/iterator.rs](crates/polars-core/src/series/iterator.rs)
- [crates/polars-core/src/utils/schema.rs](crates/polars-core/src/utils/schema.rs)
- [crates/polars-expr/src/expressions/sort.rs](crates/polars-expr/src/expressions/sort.rs)
- [crates/polars-expr/src/expressions/sortby.rs](crates/polars-expr/src/expressions/sortby.rs)
- [crates/polars-expr/src/reduce/min_max_by.rs](crates/polars-expr/src/reduce/min_max_by.rs)
- [crates/polars-ops/src/chunked_array/gather/chunked.rs](crates/polars-ops/src/chunked_array/gather/chunked.rs)
- [crates/polars-ops/src/chunked_array/top_k.rs](crates/polars-ops/src/chunked_array/top_k.rs)
- [crates/polars-ops/src/frame/join/dispatch_left_right.rs](crates/polars-ops/src/frame/join/dispatch_left_right.rs)
- [crates/polars-ops/src/frame/join/general.rs](crates/polars-ops/src/frame/join/general.rs)
- [crates/polars-ops/src/frame/join/hash_join/mod.rs](crates/polars-ops/src/frame/join/hash_join/mod.rs)
- [crates/polars-ops/src/series/ops/arg_min_max.rs](crates/polars-ops/src/series/ops/arg_min_max.rs)
- [crates/polars-ops/src/series/ops/cum_agg.rs](crates/polars-ops/src/series/ops/cum_agg.rs)
- [crates/polars-ops/src/series/ops/index_of.rs](crates/polars-ops/src/series/ops/index_of.rs)
- [crates/polars-ops/src/series/ops/pct_change.rs](crates/polars-ops/src/series/ops/pct_change.rs)
- [crates/polars-ops/src/series/ops/replace.rs](crates/polars-ops/src/series/ops/replace.rs)
- [crates/polars-ops/src/series/ops/rolling.rs](crates/polars-ops/src/series/ops/rolling.rs)
- [crates/polars-ops/src/series/ops/search_sorted.rs](crates/polars-ops/src/series/ops/search_sorted.rs)
- [crates/polars-ops/src/series/ops/various.rs](crates/polars-ops/src/series/ops/various.rs)
- [crates/polars-plan/src/plans/functions/dsl.rs](crates/polars-plan/src/plans/functions/dsl.rs)
- [crates/polars-plan/src/plans/functions/mod.rs](crates/polars-plan/src/plans/functions/mod.rs)
- [crates/polars-plan/src/plans/functions/schema.rs](crates/polars-plan/src/plans/functions/schema.rs)
- [crates/polars-utils/src/index.rs](crates/polars-utils/src/index.rs)
- [crates/polars/tests/it/schema.rs](crates/polars/tests/it/schema.rs)
- [py-polars/docs/source/reference/expressions/aggregation.rst](py-polars/docs/source/reference/expressions/aggregation.rst)
- [py-polars/docs/source/reference/expressions/computation.rst](py-polars/docs/source/reference/expressions/computation.rst)
- [py-polars/docs/source/reference/series/computation.rst](py-polars/docs/source/reference/series/computation.rst)
- [py-polars/tests/unit/datatypes/test_categories.py](py-polars/tests/unit/datatypes/test_categories.py)
- [py-polars/tests/unit/functions/test_cum_count.py](py-polars/tests/unit/functions/test_cum_count.py)
- [py-polars/tests/unit/functions/test_when_then.py](py-polars/tests/unit/functions/test_when_then.py)
- [py-polars/tests/unit/operations/test_chunks.py](py-polars/tests/unit/operations/test_chunks.py)
- [py-polars/tests/unit/operations/test_filter.py](py-polars/tests/unit/operations/test_filter.py)
- [py-polars/tests/unit/operations/test_is_sorted.py](py-polars/tests/unit/operations/test_is_sorted.py)
- [py-polars/tests/unit/operations/test_join_right.py](py-polars/tests/unit/operations/test_join_right.py)
- [py-polars/tests/unit/operations/test_pivot.py](py-polars/tests/unit/operations/test_pivot.py)
- [py-polars/tests/unit/operations/test_replace.py](py-polars/tests/unit/operations/test_replace.py)
- [py-polars/tests/unit/operations/test_replace_strict.py](py-polars/tests/unit/operations/test_replace_strict.py)
- [py-polars/tests/unit/operations/test_search_sorted.py](py-polars/tests/unit/operations/test_search_sorted.py)
- [py-polars/tests/unit/operations/test_select.py](py-polars/tests/unit/operations/test_select.py)
- [py-polars/tests/unit/operations/test_sort.py](py-polars/tests/unit/operations/test_sort.py)
- [py-polars/tests/unit/operations/test_top_k.py](py-polars/tests/unit/operations/test_top_k.py)
- [py-polars/tests/unit/operations/test_transpose.py](py-polars/tests/unit/operations/test_transpose.py)
- [py-polars/tests/unit/operations/test_unpivot.py](py-polars/tests/unit/operations/test_unpivot.py)
- [py-polars/tests/unit/operations/test_value_counts.py](py-polars/tests/unit/operations/test_value_counts.py)
- [py-polars/tests/unit/operations/test_with_columns.py](py-polars/tests/unit/operations/test_with_columns.py)
- [py-polars/tests/unit/operations/unique/test_unique_counts.py](py-polars/tests/unit/operations/unique/test_unique_counts.py)

</details>



## Purpose and Scope

This page documents the core DataFrame operations that enable data manipulation in Polars. It covers the fundamental methods available on `DataFrame` and `LazyFrame` objects, including row/column selection, filtering, transformation, aggregation, pivoting, joining, and sorting operations. For information about the underlying expression system that powers these operations, see [Expressions](2.2). For details about query optimization and execution strategies, see [Query Engine](5).

---

## Overview of DataFrame Operations

DataFrame operations in Polars fall into two execution modes:

- **Eager operations**: Execute immediately on `DataFrame`, returning results directly.
- **Lazy operations**: Build an execution plan on `LazyFrame`, enabling query optimization before execution.

Both modes use the same expression DSL but differ in when and how they execute.

### Eager vs Lazy Execution Flow

```mermaid
graph TD
    subgraph "Natural_Language_Space"
        NL1["'Select column A and multiply by 2'"]
        NL2["'Filter where B is greater than 10'"]
    end

    subgraph "Code_Entity_Space"
        DF["DataFrame (Eager)"]
        LF["LazyFrame (Lazy)"]
        Expr["Expr (DSL)"]
        IR["IR (Logical Plan)"]
        Phys["PhysNode (Physical Plan)"]
        Exec["Executor"]
        
        NL1 --> Expr
        NL2 --> Expr
        
        DF -- "Immediate" --> Exec
        LF -- "df.lazy()" --> IR
        IR -- "Optimization" --> Phys
        Phys -- "df.collect()" --> Exec
    end
```
Sources: [py-polars/tests/unit/dataframe/test_df.py:1-100](), [crates/polars-plan/src/dsl/mod.rs:1-50]()

---

## Core Selection and Projection Operations

### select

The `select` method projects columns using expressions. It accepts column names, expressions, or selectors and returns a new DataFrame with only the specified columns.

| Method Signature | Mode | Returns |
|-----------------|------|---------|
| `DataFrame.select(*exprs)` | Eager | `DataFrame` |
| `LazyFrame.select(*exprs)` | Lazy | `LazyFrame` |

**Common patterns:**
- Column selection: `df.select("a", "b")` [py-polars/tests/unit/dataframe/test_df.py:150-156]()
- Expression evaluation: `df.select(pl.col("a") * 2)`
- Mixed inputs: `df.select(["a", pl.col("b"), pl.lit("c")])` [py-polars/tests/unit/dataframe/test_df.py:171-175]()
- Selector usage: `df.select(cs.numeric())`

Sources: [py-polars/tests/unit/dataframe/test_df.py:150-175](), [py-polars/docs/source/reference/dataframe/modify_select.rst:58-58]()

### filter

The `filter` method selects rows based on boolean expressions, similar to SQL `WHERE` clauses.

| Method Signature | Mode | Returns |
|-----------------|------|---------|
| `DataFrame.filter(predicate)` | Eager | `DataFrame` |
| `LazyFrame.filter(predicate)` | Lazy | `LazyFrame` |

**Optimization notes:**
- Lazy mode enables **predicate pushdown** — filters are moved as close to data source nodes as possible [py-polars/tests/unit/operations/test_filter.py:17-25]().
- Multiple filters can be combined with `&` (AND) or `|` (OR) operators [py-polars/tests/unit/operations/test_filter.py:17-25]().

Sources: [py-polars/tests/unit/operations/test_filter.py:17-25](), [py-polars/docs/source/reference/dataframe/modify_select.rst:23-23]()

### with_columns

The `with_columns` method adds or replaces columns without affecting others. This is the primary method for column transformations.

| Method Signature | Mode | Returns |
|-----------------|------|---------|
| `DataFrame.with_columns(*exprs)` | Eager | `DataFrame` |
| `LazyFrame.with_columns(*exprs)` | Lazy | `LazyFrame` |

**Key behaviors:**
- Column order preserved: existing columns maintain their position.
- Overwrite semantics: using an existing column name replaces that column.
- Parallel evaluation: all expressions are evaluated in parallel on the same input state.

Sources: [py-polars/docs/source/reference/dataframe/modify_select.rst:78-78]()

---

## Row Manipulation Operations

### slice and head/tail

Row slicing operations extract subsets of rows by position.

| Method | Description | Signature |
|--------|-------------|-----------|
| `slice(offset, length)` | Extract rows from offset with given length | `slice(offset: int, length: int)` |
| `head(n)` | First n rows | `head(n: int = 5)` |
| `tail(n)` | Last n rows | `tail(n: int = 5)` |

**Implementation:** These use the `Expr::Slice` operation internally in the expression DSL.

Sources: [crates/polars-plan/src/dsl/mod.rs:246-252](), [py-polars/docs/source/reference/dataframe/modify_select.rst:63-66]()

### explode

The `explode` operation expands list or string columns into multiple rows. In the query plan, this is represented by `FunctionIR::Explode` and `DslFunction::Explode` [crates/polars-plan/src/plans/functions/mod.rs:50-55](), [crates/polars-plan/src/plans/functions/dsl.rs:34-38]().

**Behavior:**
- Exploded columns must have matching element counts if multiple columns are exploded simultaneously.
- Can handle empty lists and nulls via `ExplodeOptions` [crates/polars-plan/src/plans/functions/mod.rs:50-55]().

Sources: [crates/polars-plan/src/plans/functions/mod.rs:50-55](), [crates/polars-plan/src/plans/functions/dsl.rs:34-38]()

---

## Sorting Operations

### sort

The `sort` method orders rows by one or more columns with configurable options using `SortByExpr` and `arg_sort` [crates/polars-core/src/chunked_array/ops/sort/mod.rs:1-25](), [crates/polars-expr/src/expressions/sortby.rs:15-20]().

**Sort options (`SortOptions`):**
- `descending`: Sort in descending order (default: `False`).
- `nulls_last`: Place nulls at the end (default: `False`).
- `multithreaded`: Enable parallel sorting [crates/polars-core/src/chunked_array/ops/sort/mod.rs:89-105]().

### Sorting Logic Mapping

```mermaid
graph LR
    subgraph "Python_API"
        PySort["df.sort(by, descending)"]
    end

    subgraph "Rust_Core_Implementation"
        SortNode["SortByExpr"]
        ArgSort["arg_sort"]
        ArgSortMult["arg_sort_multiple"]
        NumericSort["sort_with_numeric"]
        
        PySort --> SortNode
        SortNode --> ArgSort
        SortNode --> ArgSortMult
        ArgSort --> NumericSort
    end
```
Sources: [crates/polars-core/src/chunked_array/ops/sort/mod.rs:187-190](), [crates/polars-expr/src/expressions/sortby.rs:13-18](), [py-polars/tests/unit/operations/test_sort.py:50-76]()

### top_k and bottom_k

These methods return the top or bottom `k` elements. They are more efficient than a full sort followed by a slice:
- `top_k(k)` is equivalent to sorting descending and taking the first `k` rows [py-polars/tests/unit/operations/test_top_k.py:15-20]().
- Supports multi-column criteria via `by` [py-polars/tests/unit/operations/test_top_k.py:82-86]().

Sources: [py-polars/tests/unit/operations/test_top_k.py:15-86](), [crates/polars-plan/src/dsl/function_expr/mod.rs:187-194]()

---

## Aggregation, GroupBy, and Pivoting Operations

### group_by

The `group_by` method groups rows by column values, enabling per-group aggregations.

**Aggregations in GroupBy:**
- `sum()`, `mean()`, `min()`, `max()`, `count()` - statistical aggregations.
- `first()`, `last()` - positional aggregations [crates/polars-plan/src/dsl/mod.rs:171-189]().
- `n_unique()` - unique count [crates/polars-plan/src/dsl/mod.rs:167-169]().
- `implode()` - collect group values into a list [crates/polars-plan/src/dsl/mod.rs:201-207]().

Sources: [crates/polars-plan/src/dsl/mod.rs:167-219](), [py-polars/docs/source/reference/dataframe/modify_select.rst:28-29]()

### pivot and unpivot

The `pivot` operation creates a spreadsheet-style pivot table [py-polars/tests/unit/operations/test_pivot.py:17-25](), while `unpivot` flattens wide DataFrames into long format, mapped to `FunctionIR::Unpivot` and `DslFunction::Unpivot` [crates/polars-plan/src/plans/functions/mod.rs:56-61](), [crates/polars-plan/src/plans/functions/dsl.rs:39-42]().
- `index`: Columns to use as row identifiers.
- `on`: Column to use as new column headers.
- `values`: Column to aggregate into cells.
- `aggregate_function`: Function to apply (e.g., `"sum"`, `"mean"`, `"len"`, or an expression) [py-polars/tests/unit/operations/test_pivot.py:108-119](), [py-polars/tests/unit/operations/test_pivot.py:181-190]().

Sources: [crates/polars-plan/src/plans/functions/dsl.rs:39-42](), [crates/polars-plan/src/plans/functions/mod.rs:56-61](), [py-polars/tests/unit/operations/test_pivot.py:17-131]()

---

## Conditionals and Transformations

### Conditional Evaluation (when-then-otherwise)

Polars provides ternary and conditional expressions via `pl.when()`, `.then()`, and `.otherwise()`, allowing vectorized conditional value assignment [py-polars/tests/unit/functions/test_when_then.py:16-32](). Chained conditions are also supported [py-polars/tests/unit/functions/test_when_then.py:35-57]().

Sources: [py-polars/tests/unit/functions/test_when_then.py:16-57]()

### fill_null

Replaces `None` values using strategies such as forward fill, backward fill, statistical values, or fixed literals via `Series::fill_null` [crates/polars-core/src/chunked_array/ops/fill_null.rs:58-74]().

Sources: [crates/polars-core/src/chunked_array/ops/fill_null.rs:58-74]()

### Pivot/Unpivot Transformation Flow

```mermaid
graph TD
    subgraph "Natural_Language_Space"
        NL3["'Pivot table on column bar with values N'"]
        NL4["'Unpivot wide columns into long attribute-value pairs'"]
    end

    subgraph "Code_Entity_Space"
        DSL["DslFunction::Unpivot"]
        IR["FunctionIR::Unpivot"]
        UnpivotArgs["UnpivotArgsIR"]
        Exec["Query Executor"]
        
        NL3 --> DSL
        NL4 --> DSL
        DSL --> IR
        IR --> UnpivotArgs
        UnpivotArgs --> Exec
    end
```
Sources: [crates/polars-plan/src/plans/functions/dsl.rs:39-42](), [crates/polars-plan/src/plans/functions/mod.rs:56-61]()

---

## Performance and Implementation

### Internal Data Flow (Rust Core)

When a `DataFrame` operation is invoked, it delegates to underlying `ChunkedArray` or `Series` operators through traits like `TakeChunked` [crates/polars-ops/src/chunked_array/gather/chunked.rs:18-40]().

| Operation | Rust Entity | Implementation File |
|-----------|-------------|---------------------|
| `sort` | `arg_sort` / `SortByExpr` | [crates/polars-core/src/chunked_array/ops/sort/mod.rs]() |
| `gather` | `TakeChunked` | [crates/polars-ops/src/chunked_array/gather/chunked.rs]() |
| `fill_null` | `Series::fill_null` | [crates/polars-core/src/chunked_array/ops/fill_null.rs]() |
| `unpivot` | `FunctionIR::Unpivot` | [crates/polars-plan/src/plans/functions/mod.rs]() |

### Memory Management
- **Fast Path Sorting:** Polars checks whether a `ChunkedArray` is already sorted using flags like `is_sorted_ascending_flag` to bypass redundant sorting computations [crates/polars-core/src/chunked_array/ops/sort/mod.rs:129-160]().
- **Rechunking:** Complex operations like `sort_by` trigger `rechunk()` phases to ensure memory contiguity and optimize indexing performance [crates/polars-expr/src/expressions/sortby.rs:68-83]().

Sources: [crates/polars-core/src/chunked_array/ops/sort/mod.rs:129-160](), [crates/polars-expr/src/expressions/sortby.rs:68-83](), [crates/polars-ops/src/chunked_array/gather/chunked.rs:18-40]()

---

# Page: Data Combination Functions

# Data Combination Functions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/polars-mem-engine/src/executors/join.rs](crates/polars-mem-engine/src/executors/join.rs)
- [crates/polars-ops/src/frame/join/args.rs](crates/polars-ops/src/frame/join/args.rs)
- [crates/polars-ops/src/frame/join/asof/default.rs](crates/polars-ops/src/frame/join/asof/default.rs)
- [crates/polars-ops/src/frame/join/asof/groups.rs](crates/polars-ops/src/frame/join/asof/groups.rs)
- [crates/polars-ops/src/frame/join/asof/mod.rs](crates/polars-ops/src/frame/join/asof/mod.rs)
- [crates/polars-ops/src/frame/join/cross_join.rs](crates/polars-ops/src/frame/join/cross_join.rs)
- [crates/polars-ops/src/frame/join/hash_join/single_keys.rs](crates/polars-ops/src/frame/join/hash_join/single_keys.rs)
- [crates/polars-ops/src/frame/join/hash_join/single_keys_inner.rs](crates/polars-ops/src/frame/join/hash_join/single_keys_inner.rs)
- [crates/polars-ops/src/frame/join/hash_join/single_keys_left.rs](crates/polars-ops/src/frame/join/hash_join/single_keys_left.rs)
- [crates/polars-ops/src/frame/join/hash_join/single_keys_outer.rs](crates/polars-ops/src/frame/join/hash_join/single_keys_outer.rs)
- [crates/polars-ops/src/frame/join/hash_join/single_keys_semi_anti.rs](crates/polars-ops/src/frame/join/hash_join/single_keys_semi_anti.rs)
- [crates/polars-ops/src/frame/join/hash_join/sort_merge.rs](crates/polars-ops/src/frame/join/hash_join/sort_merge.rs)
- [crates/polars-ops/src/frame/join/mod.rs](crates/polars-ops/src/frame/join/mod.rs)
- [crates/polars-ops/src/series/ops/horizontal.rs](crates/polars-ops/src/series/ops/horizontal.rs)
- [crates/polars-plan/src/dsl/function_expr/boolean.rs](crates/polars-plan/src/dsl/function_expr/boolean.rs)
- [crates/polars-plan/src/dsl/functions/concat.rs](crates/polars-plan/src/dsl/functions/concat.rs)
- [crates/polars-plan/src/dsl/functions/correlation.rs](crates/polars-plan/src/dsl/functions/correlation.rs)
- [crates/polars-plan/src/dsl/functions/horizontal.rs](crates/polars-plan/src/dsl/functions/horizontal.rs)
- [crates/polars-plan/src/dsl/functions/range.rs](crates/polars-plan/src/dsl/functions/range.rs)
- [crates/polars-plan/src/plans/builder_ir.rs](crates/polars-plan/src/plans/builder_ir.rs)
- [crates/polars-plan/src/plans/conversion/dsl_to_ir/join.rs](crates/polars-plan/src/plans/conversion/dsl_to_ir/join.rs)
- [crates/polars-plan/src/plans/conversion/stack_opt.rs](crates/polars-plan/src/plans/conversion/stack_opt.rs)
- [crates/polars-plan/src/plans/optimizer/predicate_pushdown/join/mod.rs](crates/polars-plan/src/plans/optimizer/predicate_pushdown/join/mod.rs)
- [crates/polars-plan/src/plans/optimizer/predicate_pushdown/join/predicate_pruning.rs](crates/polars-plan/src/plans/optimizer/predicate_pushdown/join/predicate_pruning.rs)
- [crates/polars-plan/src/plans/optimizer/stack_opt.rs](crates/polars-plan/src/plans/optimizer/stack_opt.rs)
- [crates/polars-plan/src/plans/schema.rs](crates/polars-plan/src/plans/schema.rs)
- [crates/polars-python/src/functions/misc.rs](crates/polars-python/src/functions/misc.rs)
- [py-polars/tests/unit/functions/test_functions.py](py-polars/tests/unit/functions/test_functions.py)
- [py-polars/tests/unit/operations/aggregation/test_horizontal.py](py-polars/tests/unit/operations/aggregation/test_horizontal.py)
- [py-polars/tests/unit/operations/test_inequality_join.py](py-polars/tests/unit/operations/test_inequality_join.py)
- [py-polars/tests/unit/operations/test_join.py](py-polars/tests/unit/operations/test_join.py)
- [py-polars/tests/unit/operations/test_join_asof.py](py-polars/tests/unit/operations/test_join_asof.py)

</details>



## Purpose and Scope

This document describes the data combination functions in Polars that merge, stack, or join multiple DataFrames or Series together. These operations enable combining data from different sources or splitting operations across multiple tables.

**Covered in this document:**
- Concatenation operations (`vertical`, `diagonal`, `horizontal`, `align`)
- Join variants (Equi-joins, Asof-joins, Cross-joins, Semi/Anti joins, and Inequality/Where joins via `IEJoin`)
- Horizontal DataFrame functions (`min_horizontal`, `max_horizontal`, `sum_horizontal`, `mean_horizontal`)
- Implementation details of the Join and Concat engines, including conversion to Intermediate Representation (`IR`)

**Related topics:**
- For DataFrame transformation operations (select, filter, with_columns), see [DataFrame Operations (8.1)]()
- For aggregation and grouping operations, see [Aggregation and GroupBy (8.3)]()
- For I/O operations that combine files, see [I/O System (7)]()

---

## Overview of Data Combination Operations

Data combination functions operate at the DataFrame level and enable merging data from multiple sources. These operations fall into three main categories: vertical/diagonal stacking, horizontal concatenation/functions, and relational joins.

### Natural Language to Code Entity Mapping (Joins and Concatenation)

This diagram maps common join and combination terminology to internal Rust implementation structures.

```mermaid
graph TD
    subgraph "Natural Language Space"
        Exact["Exact Match Join"]
        TimeMatch["Time-Series / Nearest Match"]
        InequalityMatch["Range / Condition Join"]
        StackRows["Vertical Stacking / Concat"]
        HorizontalFold["Horizontal Row-wise Operations"]
    end

    subgraph "Code Entity Space"
        HashJoin["crates/polars-ops/src/frame/join/hash_join.rs / JoinType"]
        AsofJoin["crates/polars-ops/src/frame/join/asof.rs / JoinType::AsOf"]
        IEJoin["crates/polars-ops/src/frame/join/iejoin.rs / JoinType::IEJoin"]
        ConcatFn["crates/polars-plan/src/dsl/functions/concat.rs / concat"]
        HorizontalOps["crates/polars-ops/src/series/ops/horizontal.rs / min_horizontal"]
    end

    Exact --> HashJoin
    TimeMatch --> AsofJoin
    InequalityMatch --> IEJoin
    StackRows --> ConcatFn
    HorizontalFold --> HorizontalOps
```
Sources: [crates/polars-ops/src/frame/join/mod.rs:1-13](), [crates/polars-ops/src/series/ops/horizontal.rs:13-50]()

---

## Concatenation Functions

Polars provides flexible concatenation utilities under `pl.concat` and DataFrame methods.

### Vertical and Diagonal Concatenation

- **Vertical**: Stacks DataFrames with identical schemas vertically [py-polars/tests/unit/functions/test_functions.py:208-212]().
- **Diagonal / Diagonal Relaxed**: Combines DataFrames with differing schemas by aligning columns and filling missing positions with `null`s, optionally relaxing integer/categorical widths [py-polars/tests/unit/functions/test_functions.py:82-105]().
- **Align**: Aligns frames by shared column names using strategies such as `align_full`, `align_left`, `align_right`, or `align_inner` [py-polars/tests/unit/functions/test_functions.py:17-65]().

Sources: [py-polars/tests/unit/functions/test_functions.py:17-136]()

---

## Join Operations and Variants

Polars supports extensive join mechanisms implemented in `crates/polars-ops/src/frame/join/` [crates/polars-ops/src/frame/join/mod.rs:1-14]().

### Equi-Joins

Equi-joins match rows where specified keys are equal. The high-level API `DataFrame::join` parses columns and dispatches to `_join_impl` [crates/polars-ops/src/frame/join/mod.rs:95-125]().

```mermaid
graph TB
    subgraph "API & Planning"
        DataFrameJoin["DataFrameJoinOps::join()"]
        ResolveJoin["resolve_join() (dsl_to_ir/join.rs)"]
        JoinIR["IR::Join"]
    end

    subgraph "Execution Engine (polars-ops)"
        HashJoinMod["hash_join.rs"]
        BuildPhase["Build Hash Table (Right DataFrame)"]
        ProbePhase["Probe Phase (Left DataFrame)"]
        Coalesce["Coalesce Keys (JoinCoalesce)"]
    end

    DataFrameJoin --> ResolveJoin
    ResolveJoin --> JoinIR
    JoinIR --> HashJoinMod
    HashJoinMod --> BuildPhase
    BuildPhase --> ProbePhase
    ProbePhase --> Coalesce
```
Sources: [crates/polars-ops/src/frame/join/mod.rs:58-125](), [crates/polars-plan/src/plans/conversion/dsl_to_ir/join.rs:55-76]()

### Asof Joins

Asof joins handle temporal or ordered numeric data where exact keys may not align [py-polars/tests/unit/operations/test_join_asof.py:28-36](). Grouped asof joins (`asof_join_by_numeric` and `asof_join_by_binary`) partition keys into hash tables and maintain state iterators per group [crates/polars-ops/src/frame/join/asof/groups.rs:75-183]().

### Semi and Anti Joins

Filtering joins check existence without adding right-hand columns [py-polars/tests/unit/operations/test_join.py:35-47]():
- **Semi Join (`JoinType::Semi`)**: Retains left rows that have a match in the right table.
- **Anti Join (`JoinType::Anti`)**: Retains left rows that have no match in the right table.

### Inequality Joins (`join_where`)

Inequality and range joins (`IR::Join` with `NonEqui` conditions) are handled via `IEJoin` when enabled by the `iejoin` feature flag [py-polars/tests/unit/operations/test_inequality_join.py:59-96](). These support arbitrary predicate expressions such as ranges or comparisons (`<`, `>`, `is_between`) [py-polars/tests/unit/operations/test_inequality_join.py:190-203]().

Sources: [crates/polars-ops/src/frame/join/mod.rs:1-14](), [crates/polars-ops/src/frame/join/asof/groups.rs:38-183](), [py-polars/tests/unit/operations/test_inequality_join.py:59-96]()

---

## Horizontal Functions

Horizontal functions compute row-wise aggregations across multiple columns or expressions.

### Key Horizontal Operations

- **`min_horizontal` / `max_horizontal`**: Computes row-wise minimum or maximum across a collection of columns or Series, handling nulls according to propagation or ignore rules [crates/polars-ops/src/series/ops/horizontal.rs:13-50]().
- **`sum_horizontal` / `mean_horizontal`**: Aggregates numeric values horizontally with configurable `NullStrategy` (`Ignore` or `Propagate`) [crates/polars-ops/src/series/ops/horizontal.rs:35-50]().
- **`any_horizontal` / `all_horizontal`**: Boolean row-wise reductions.

### Natural Language to Code Entity Mapping (Horizontal Aggregations)

This diagram maps horizontal aggregation functions to their Rust source implementations.

```mermaid
graph TD
    subgraph "Natural Language Concepts"
        RowMinMax["Row-wise Minimum / Maximum"]
        RowSumMean["Row-wise Sum / Mean"]
        RowLogical["Row-wise Any / All Booleans"]
    end

    subgraph "Code Entity Space"
        MinMaxTrait["MinMaxHorizontal (horizontal.rs)"]
        SumMeanTrait["SumMeanHorizontal (horizontal.rs)"]
        BoolHoriz["boolean.rs / any_horizontal"]
    end

    RowMinMax --> MinMaxTrait
    RowSumMean --> SumMeanTrait
    RowLogical --> BoolHoriz
```
Sources: [crates/polars-ops/src/series/ops/horizontal.rs:13-50]()

---

## Query Planning and Schema Resolution for Joins

When combining dataframes lazily, `resolve_join` validates join keys, checks for alias usage restrictions, and computes output schemas [crates/polars-plan/src/plans/conversion/dsl_to_ir/join.rs:16-76]() via `det_join_schema` [crates/polars-plan/src/plans/schema.rs:99-185]().

If join keys are non-column expressions, key coalescing is automatically disabled with a warning [crates/polars-plan/src/plans/conversion/dsl_to_ir/join.rs:132-143]().

Sources: [crates/polars-plan/src/plans/conversion/dsl_to_ir/join.rs:16-177](), [crates/polars-plan/src/plans/schema.rs:99-185]()

---

# Page: Aggregation and GroupBy

# Aggregation and GroupBy

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/polars-arrow/src/compute/mod.rs](crates/polars-arrow/src/compute/mod.rs)
- [crates/polars-arrow/src/legacy/kernels/take_agg/boolean.rs](crates/polars-arrow/src/legacy/kernels/take_agg/boolean.rs)
- [crates/polars-compute/Cargo.toml](crates/polars-compute/Cargo.toml)
- [crates/polars-compute/src/cast/primitive_to.rs](crates/polars-compute/src/cast/primitive_to.rs)
- [crates/polars-compute/src/lib.rs](crates/polars-compute/src/lib.rs)
- [crates/polars-compute/src/moment.rs](crates/polars-compute/src/moment.rs)
- [crates/polars-compute/src/rolling/mean.rs](crates/polars-compute/src/rolling/mean.rs)
- [crates/polars-compute/src/rolling/min_max.rs](crates/polars-compute/src/rolling/min_max.rs)
- [crates/polars-compute/src/rolling/mod.rs](crates/polars-compute/src/rolling/mod.rs)
- [crates/polars-compute/src/rolling/moment.rs](crates/polars-compute/src/rolling/moment.rs)
- [crates/polars-compute/src/rolling/no_nulls/mod.rs](crates/polars-compute/src/rolling/no_nulls/mod.rs)
- [crates/polars-compute/src/rolling/no_nulls/quantile.rs](crates/polars-compute/src/rolling/no_nulls/quantile.rs)
- [crates/polars-compute/src/rolling/nulls/mod.rs](crates/polars-compute/src/rolling/nulls/mod.rs)
- [crates/polars-compute/src/rolling/nulls/quantile.rs](crates/polars-compute/src/rolling/nulls/quantile.rs)
- [crates/polars-compute/src/rolling/nulls/rank.rs](crates/polars-compute/src/rolling/nulls/rank.rs)
- [crates/polars-compute/src/rolling/quantile_filter.rs](crates/polars-compute/src/rolling/quantile_filter.rs)
- [crates/polars-compute/src/rolling/sum.rs](crates/polars-compute/src/rolling/sum.rs)
- [crates/polars-compute/src/rolling/window.rs](crates/polars-compute/src/rolling/window.rs)
- [crates/polars-core/src/chunked_array/logical/date.rs](crates/polars-core/src/chunked_array/logical/date.rs)
- [crates/polars-core/src/chunked_array/logical/datetime.rs](crates/polars-core/src/chunked_array/logical/datetime.rs)
- [crates/polars-core/src/chunked_array/logical/decimal.rs](crates/polars-core/src/chunked_array/logical/decimal.rs)
- [crates/polars-core/src/chunked_array/logical/duration.rs](crates/polars-core/src/chunked_array/logical/duration.rs)
- [crates/polars-core/src/chunked_array/logical/mod.rs](crates/polars-core/src/chunked_array/logical/mod.rs)
- [crates/polars-core/src/chunked_array/logical/time.rs](crates/polars-core/src/chunked_array/logical/time.rs)
- [crates/polars-core/src/chunked_array/ops/aggregate/mod.rs](crates/polars-core/src/chunked_array/ops/aggregate/mod.rs)
- [crates/polars-core/src/datatypes/temporal/time_unit.rs](crates/polars-core/src/datatypes/temporal/time_unit.rs)
- [crates/polars-core/src/frame/group_by/aggregations/boolean.rs](crates/polars-core/src/frame/group_by/aggregations/boolean.rs)
- [crates/polars-core/src/frame/group_by/aggregations/dispatch.rs](crates/polars-core/src/frame/group_by/aggregations/dispatch.rs)
- [crates/polars-core/src/frame/group_by/aggregations/mod.rs](crates/polars-core/src/frame/group_by/aggregations/mod.rs)
- [crates/polars-core/src/frame/group_by/aggregations/string.rs](crates/polars-core/src/frame/group_by/aggregations/string.rs)
- [crates/polars-core/src/frame/group_by/position.rs](crates/polars-core/src/frame/group_by/position.rs)
- [crates/polars-core/src/series/ops/null.rs](crates/polars-core/src/series/ops/null.rs)
- [crates/polars-expr/src/dispatch/rolling.rs](crates/polars-expr/src/dispatch/rolling.rs)
- [crates/polars-expr/src/dispatch/rolling_by.rs](crates/polars-expr/src/dispatch/rolling_by.rs)
- [crates/polars-expr/src/expressions/rolling.rs](crates/polars-expr/src/expressions/rolling.rs)
- [crates/polars-expr/src/expressions/window.rs](crates/polars-expr/src/expressions/window.rs)
- [crates/polars-expr/src/reduce/cov.rs](crates/polars-expr/src/reduce/cov.rs)
- [crates/polars-expr/src/state/execution_state.rs](crates/polars-expr/src/state/execution_state.rs)
- [crates/polars-lazy/src/tests/arity.rs](crates/polars-lazy/src/tests/arity.rs)
- [crates/polars-lazy/src/tests/mod.rs](crates/polars-lazy/src/tests/mod.rs)
- [crates/polars-lazy/src/tests/pdsh.rs](crates/polars-lazy/src/tests/pdsh.rs)
- [crates/polars-mem-engine/src/executors/projection_utils.rs](crates/polars-mem-engine/src/executors/projection_utils.rs)
- [crates/polars-ops/src/chunked_array/cov.rs](crates/polars-ops/src/chunked_array/cov.rs)
- [crates/polars-ops/src/chunked_array/hist.rs](crates/polars-ops/src/chunked_array/hist.rs)
- [crates/polars-ops/src/series/ops/cut.rs](crates/polars-ops/src/series/ops/cut.rs)
- [crates/polars-ops/src/series/ops/duration.rs](crates/polars-ops/src/series/ops/duration.rs)
- [crates/polars-plan/src/dsl/function_expr/correlation.rs](crates/polars-plan/src/dsl/function_expr/correlation.rs)
- [crates/polars-plan/src/dsl/function_expr/rolling.rs](crates/polars-plan/src/dsl/function_expr/rolling.rs)
- [crates/polars-time/src/chunkedarray/rolling_window/dispatch.rs](crates/polars-time/src/chunkedarray/rolling_window/dispatch.rs)
- [crates/polars-time/src/chunkedarray/rolling_window/mod.rs](crates/polars-time/src/chunkedarray/rolling_window/mod.rs)
- [crates/polars-time/src/chunkedarray/rolling_window/rolling_kernels/shared.rs](crates/polars-time/src/chunkedarray/rolling_window/rolling_kernels/shared.rs)
- [crates/polars-time/src/group_by/dynamic.rs](crates/polars-time/src/group_by/dynamic.rs)
- [crates/polars-time/src/windows/group_by.rs](crates/polars-time/src/windows/group_by.rs)
- [crates/polars-time/src/windows/window.rs](crates/polars-time/src/windows/window.rs)
- [crates/polars/tests/it/arrow/compute/mod.rs](crates/polars/tests/it/arrow/compute/mod.rs)
- [docs/source/releases/upgrade/1.md](docs/source/releases/upgrade/1.md)
- [docs/source/releases/upgrade/2.md](docs/source/releases/upgrade/2.md)
- [py-polars/src/polars/_utils/expired.py](py-polars/src/polars/_utils/expired.py)
- [py-polars/src/polars/series/utils.py](py-polars/src/polars/series/utils.py)
- [py-polars/tests/unit/datatypes/test_duration.py](py-polars/tests/unit/datatypes/test_duration.py)
- [py-polars/tests/unit/meta/test_errors.py](py-polars/tests/unit/meta/test_errors.py)
- [py-polars/tests/unit/operations/rolling/test_rolling.py](py-polars/tests/unit/operations/rolling/test_rolling.py)
- [py-polars/tests/unit/operations/test_bitwise.py](py-polars/tests/unit/operations/test_bitwise.py)
- [py-polars/tests/unit/operations/test_cut.py](py-polars/tests/unit/operations/test_cut.py)
- [py-polars/tests/unit/operations/test_group_by.py](py-polars/tests/unit/operations/test_group_by.py)
- [py-polars/tests/unit/operations/test_group_by_dynamic.py](py-polars/tests/unit/operations/test_group_by_dynamic.py)
- [py-polars/tests/unit/operations/test_hist.py](py-polars/tests/unit/operations/test_hist.py)
- [py-polars/tests/unit/operations/test_over.py](py-polars/tests/unit/operations/test_over.py)
- [py-polars/tests/unit/operations/test_qcut.py](py-polars/tests/unit/operations/test_qcut.py)
- [py-polars/tests/unit/operations/test_rolling.py](py-polars/tests/unit/operations/test_rolling.py)
- [py-polars/tests/unit/operations/test_statistics.py](py-polars/tests/unit/operations/test_statistics.py)
- [py-polars/tests/unit/operations/test_window.py](py-polars/tests/unit/operations/test_window.py)
- [py-polars/tests/unit/operations/unique/test_n_unique.py](py-polars/tests/unit/operations/unique/test_n_unique.py)
- [py-polars/tests/unit/operations/unique/test_unique.py](py-polars/tests/unit/operations/unique/test_unique.py)
- [py-polars/tests/unit/series/test_rolling.py](py-polars/tests/unit/series/test_rolling.py)

</details>



## Purpose and Scope

This page documents aggregation operations, GroupBy mechanics, rolling/dynamic group-by, window functions, statistical calculations, and uniqueness operations in Polars. Aggregations reduce data to summary statistics (sum, mean, count, min, max, quantiles) and are fundamental to data analysis workflows. This covers both column-level reductions and grouped aggregations where operations are performed within subsets of data, alongside advanced temporal and windowed grouping architectures.

Sources: [py-polars/tests/unit/operations/test_group_by.py:33-73]()

---

## 1. Aggregation Expression Types and Architecture

Polars represents aggregations internally via expression builders and physical expression executors. In the core engine, aggregations are evaluated by specialized reduction kernels and aggregation contexts that track whether data is flat, collected into lists, or reduced to scalars.

```mermaid
graph TB
    subgraph "Natural Language Space"
        NL_GroupBy["Grouped Reduction"]
        NL_Rolling["Rolling Window Agg"]
        NL_Window["Window Function over()"]
    end

    subgraph "Code Entity Space"
        AggExpr["polars_plan::dsl::AggExpr"]
        WindowExpr["polars_expr::expressions::window::WindowExpr"]
        ChunkAgg["polars_core::chunked_array::ChunkAgg"]
        AggregationContext["AggregationContext"]
    end

    NL_GroupBy --> AggExpr
    NL_Rolling --> ChunkAgg
    NL_Window --> WindowExpr
    AggExpr --> AggregationContext
```
Sources: [crates/polars-core/src/frame/group_by/aggregations/mod.rs:54-70](), [crates/polars-expr/src/expressions/window.rs:27-41]()

---

## 2. GroupBy Mechanics and Group Positions

GroupBy operations partition data into groups based on key columns and apply aggregations within each partition.

### Execution Flow

```mermaid
graph TB
    DataFrame["DataFrame"] --> GroupBy["GroupBy Operation"]
    GroupBy --> Groups["GroupsType (Idx / Slice)"]
    Groups --> Agg["agg(exprs) / AggregationContext"]
    Agg --> Result["Aggregated Column / DataFrame"]
```
Sources: [py-polars/tests/unit/operations/test_group_by.py:53-93](), [crates/polars-core/src/frame/group_by/aggregations/mod.rs:54-70]()

---

## 3. Rolling and Dynamic GroupBy

Polars provides specialized GroupBy operations for temporal or ordered data where groups are defined by sliding windows rather than discrete keys.

### Dynamic GroupBy and Window Boundaries
`group_by_dynamic` allows grouping by a time index with intervals defined by `every`, `period`, and `offset`. The Rust backend computes overlapping bounds using `group_by_windows`:

```mermaid
graph LR
    subgraph "Dynamic Time Grouping"
        TimeArr["time: &[i64]"]
        Window["polars_time::Window"]
        BoundsIter["BoundsIter"]
        GroupWindows["group_by_windows()"]
    end

    TimeArr --> GroupWindows
    Window --> BoundsIter
    BoundsIter --> GroupWindows
```
Sources: [crates/polars-time/src/windows/group_by.rs:109-184](), [py-polars/tests/unit/operations/test_group_by_dynamic.py:60-70]()

### Rolling Kernels and Optimizations
When rolling windows overlap and data is monotonic, Polars leverages stateful rolling kernels (e.g., `rolling_numeric_minmax_by` and `_rolling_apply_agg_window_nulls`) to avoid naive $O(N \cdot W)$ traversals.

```mermaid
graph TB
    subgraph "Rolling Execution Pipeline"
        InputSeries["ChunkedArray<T>"]
        CheckKernel["_use_rolling_kernels()"]
        StatefulAgg["RollingAggWindowNulls / NoNulls"]
        RollingApply["rolling_agg_by()"]
    end

    InputSeries --> CheckKernel
    CheckKernel -->|Overlapping & Monotonic| StatefulAgg
    StatefulAgg --> RollingApply
```
Sources: [crates/polars-core/src/frame/group_by/aggregations/mod.rs:60-104](), [crates/polars-time/src/chunkedarray/rolling_window/dispatch.rs:72-130]()

---

## 4. Window Functions and Mapping Strategies

Window functions apply aggregations over partitioned windows using `.over()`. Unlike standard GroupBy, window functions return results with the same length as the input by broadcasting the aggregate back to original row positions.

### `WindowExpr` Structure
Managed by `WindowExpr` in `polars-expr`, window functions coordinate group extraction, aggregation application, and mapping back to row space via argument sorting or joining (`map_by_arg_sort`, `map_list_agg_by_arg_sort`).

```mermaid
graph TB
    subgraph "Window Mapping Execution"
        Expr["WindowExpr"]
        GroupByCols["group_by: Vec<PhysicalExpr>"]
        PhysFunc["phys_function: PhysicalExpr"]
        Mapping["WindowMapping (GroupsToRows / Join / Explode)"]
        ArgSort["map_by_arg_sort()"]
    end

    Expr --> GroupByCols
    Expr --> PhysFunc
    Expr --> Mapping
    Mapping --> ArgSort
```
Sources: [crates/polars-expr/src/expressions/window.rs:27-124](), [py-polars/tests/unit/operations/test_window.py:18-40]()

---

## 5. Statistical Operations and Reductions

Column-level statistical reductions are implemented via the `ChunkAgg` trait across numeric chunked arrays.

### Supported Statistics and Optimizations
- **Sum**: Implemented with Kahan summation or wrapping summation (`sum_arr_as_f64`, `wrapping_sum_arr`).
- **Min / Max**: Optimized with $O(1)$ short-circuiting when `IsSorted::Ascending` or `IsSorted::Descending` flags are set on the `ChunkedArray`.
- **Quantile / Median**: Supports multiple interpolation methods (`Nearest`, `Lower`, `Higher`, `Linear`, `Midpoint`).

Sources: [crates/polars-core/src/chunked_array/ops/aggregate/mod.rs:86-192](), [py-polars/tests/unit/operations/test_statistics.py:99-120]()

---

## 6. Uniqueness Operations

Uniqueness methods (`unique`, `n_unique`, `arg_unique`) identify distinct rows or elements across `DataFrame` and `Series`.

- **`unique`**: Supports subset selection, order maintenance (`maintain_order`), and strategies for handling duplicate retention (`keep="first"`, `"last"`, `"any"`, `"none"`).
- **`n_unique` / `arg_unique`**: Provide distinct counts and index mappings for unique entries, fully compatible with nested types like `List`, `Array`, and `Struct`.

Sources: [py-polars/tests/unit/operations/unique/test_unique.py:33-96]()

---

## 7. Performance and Optimization

1. **Sorted Flag Shortcuts**: `min()` and `max()` inspect `IsSorted` flags to retrieve extrema in $O(1)$ time without scanning payloads.
2. **Stateful Rolling Windows**: Monotonic overlapping window aggregations utilize $O(N)$ deque and rolling window state machines instead of re-evaluating window ranges from scratch.
3. **Parallel Collection**: Group-by aggregations parallelize group reductions across chunks using Rayon thread pools (`RAYON.install`).

Sources: [crates/polars-core/src/frame/group_by/aggregations/mod.rs:54-70](), [crates/polars-core/src/chunked_array/ops/aggregate/mod.rs:146-192]()

---

# Page: Development and Contribution

# Development and Contribution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/pull_request_template.md](.github/pull_request_template.md)
- [AI_POLICY.md](AI_POLICY.md)
- [crates/polars-arrow/src/ffi/mmap.rs](crates/polars-arrow/src/ffi/mmap.rs)
- [crates/polars-arrow/src/mmap/array.rs](crates/polars-arrow/src/mmap/array.rs)
- [crates/polars-arrow/src/mmap/mod.rs](crates/polars-arrow/src/mmap/mod.rs)
- [docs/mlc-config.json](docs/mlc-config.json)
- [docs/source/development/contributing/index.md](docs/source/development/contributing/index.md)
- [docs/source/development/contributing/test.md](docs/source/development/contributing/test.md)
- [docs/source/requirements.txt](docs/source/requirements.txt)
- [docs/source/src/python/user-guide/misc/visualization.py](docs/source/src/python/user-guide/misc/visualization.py)
- [docs/source/user-guide/ecosystem.md](docs/source/user-guide/ecosystem.md)
- [docs/source/user-guide/io/parquet.md](docs/source/user-guide/io/parquet.md)
- [docs/source/user-guide/misc/visualization.md](docs/source/user-guide/misc/visualization.md)
- [docs/source/user-guide/sql/intro.md](docs/source/user-guide/sql/intro.md)
- [py-polars/tests/unit/operations/namespaces/test_plot.py](py-polars/tests/unit/operations/namespaces/test_plot.py)

</details>



## Overview and Purpose

Polars welcomes community contributions ranging from bug fixes and documentation updates to new features and performance enhancements [docs/source/development/contributing/index.md:7-10](). Because Polars bridges a high-performance Rust core with a Python API layer via PyO3, development requires coordinating multiple toolchains and adhering to strict contribution standards, testing protocols, and AI usage policies [AI_POLICY.md:1-10](), [.github/pull_request_template.md:1-22]().

This page serves as a high-level parent overview of the development, testing, CI/CD, error handling, and documentation workflows. 

Sources: `docs/source/development/contributing/index.md:5-10]`, `AI_POLICY.md:1-10]`, `.github/pull_request_template.md:1-22]()

---

## Contributing Guidelines and Local Environment Setup

Contributing to Polars requires forking the repository, configuring Git, and installing prerequisites including Rust (with nightly and Miri toolchains), Python (via pyenv), and `dprint` [docs/source/development/contributing/index.md:71-111](). Development is managed via a hierarchical Makefile system that handles virtual environment creation, dependency installation through `uv`, and linting tasks [docs/source/development/contributing/index.md:115-152](). 

Additionally, the project enforces an explicit AI usage policy which requires full disclosure of AI tools, mandates human-in-the-loop verification, and prohibits AI-generated code on "good first issues" to preserve learning opportunities for new contributors [AI_POLICY.md:1-24]().

```mermaid
graph TD
    Fork["Fork and Clone Polars"] --> Toolchains["Install Rust, Python, & dprint"]
    Toolchains --> VEnv["Create .venv & Install Dependencies"]
    VEnv --> Test["Run py-polars make test & make pre-commit"]
```
*(Diagram 1: Local Development Onboarding Workflow)*

Sources: `docs/source/development/contributing/index.md:57-152]`, `AI_POLICY.md:1-24]()`

---

## Building and Testing

Local development builds compile the Rust core libraries and link them into the Python virtual environment using `maturin` [Makefile:103-107](). Developers execute tests across both ecosystems, running `pytest` for the Python API and `cargo test` / `nextest` for the Rust core crates.

For detailed information on local environment setup, Makefile targets, test suites, assertion utilities, and benchmarks, see [Building and Testing](#9.1).

Sources: `docs/source/development/contributing/index.md:115-131]`, `Makefile:103-107]()`

---

## CI/CD and Release Process

Continuous integration workflows automatically enforce code formatting and linting (`ruff`, `mypy`, `clippy`, `rustfmt`) and validate compilation matrices across platforms and CPU feature flags. Releases involve building wheels for various platform targets and runtime variants, followed by automated publishing to PyPI.

For detailed information on GitHub Actions workflows, wheel building matrices, PyPI publishing, and release drafting, see [CI/CD and Release Process](#9.2).

Sources: `docs/source/development/contributing/index.md:144-152]()`

---

## Error Handling

Polars uses a structured error handling architecture built around `PolarsResult` and the `PolarsError` enum in Rust. Errors are propagated across the FFI boundary and mapped to appropriate Python exceptions to provide clear diagnostic messages for compute, I/O, and schema validation failures.

For detailed information on error types, exception hierarchies, warnings, propagation rules, and validation, see [Error Handling](#9.3).

Sources: `crates/polars-arrow/src/mmap/array.rs:16-30]()`

---

## Documentation Site and User Guide

The documentation ecosystem consists of an MkDocs-based user guide [docs/source/requirements.txt:15-19](), a Sphinx Python API reference, and executable code examples embedded directly from `docs/source/src/` [docs/source/user-guide/misc/visualization.md:10-12]() to ensure code snippets remain synchronized with functionality.

For detailed information on building docs, configuring MkDocs and Sphinx, and contributing documentation, see [Documentation Site and User Guide](#9.4).

Sources: `docs/source/requirements.txt:15-19]`, `docs/source/user-guide/misc/visualization.md:1-12]()`

---

# Page: Building and Testing

# Building and Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/benchmark-remote.yml](.github/workflows/benchmark-remote.yml)
- [.github/workflows/benchmark.yml](.github/workflows/benchmark.yml)
- [.github/workflows/changes-dsl-labeler.yml](.github/workflows/changes-dsl-labeler.yml)
- [.github/workflows/clear-caches.yml](.github/workflows/clear-caches.yml)
- [.github/workflows/docs-global.yml](.github/workflows/docs-global.yml)
- [.github/workflows/docs-python.yml](.github/workflows/docs-python.yml)
- [.github/workflows/docs-rust.yml](.github/workflows/docs-rust.yml)
- [.github/workflows/lint-global.yml](.github/workflows/lint-global.yml)
- [.github/workflows/lint-python.yml](.github/workflows/lint-python.yml)
- [.github/workflows/lint-rust.yml](.github/workflows/lint-rust.yml)
- [.github/workflows/release-rust.yml](.github/workflows/release-rust.yml)
- [.github/workflows/test-bytecode-parser.yml](.github/workflows/test-bytecode-parser.yml)
- [.github/workflows/test-coverage.yml](.github/workflows/test-coverage.yml)
- [.github/workflows/test-python.yml](.github/workflows/test-python.yml)
- [.github/workflows/test-rust.yml](.github/workflows/test-rust.yml)
- [.typos.toml](.typos.toml)
- [Makefile](Makefile)
- [README.md](README.md)
- [crates/Makefile](crates/Makefile)
- [crates/polars-lazy/src/tests/aggregations.rs](crates/polars-lazy/src/tests/aggregations.rs)
- [crates/polars-lazy/src/tests/queries.rs](crates/polars-lazy/src/tests/queries.rs)
- [crates/polars-ops/src/series/ops/is_close.rs](crates/polars-ops/src/series/ops/is_close.rs)
- [crates/polars-python/src/functions/eager.rs](crates/polars-python/src/functions/eager.rs)
- [crates/polars-python/src/testing/frame.rs](crates/polars-python/src/testing/frame.rs)
- [crates/polars-python/src/testing/series.rs](crates/polars-python/src/testing/series.rs)
- [crates/polars-testing/src/asserts/frame.rs](crates/polars-testing/src/asserts/frame.rs)
- [crates/polars-testing/src/asserts/mod.rs](crates/polars-testing/src/asserts/mod.rs)
- [crates/polars-testing/src/asserts/series.rs](crates/polars-testing/src/asserts/series.rs)
- [crates/polars-testing/src/asserts/utils.rs](crates/polars-testing/src/asserts/utils.rs)
- [py-polars/Makefile](py-polars/Makefile)
- [py-polars/requirements-lint.txt](py-polars/requirements-lint.txt)
- [py-polars/src/polars/testing/__init__.py](py-polars/src/polars/testing/__init__.py)
- [py-polars/src/polars/testing/asserts/__init__.py](py-polars/src/polars/testing/asserts/__init__.py)
- [py-polars/src/polars/testing/asserts/schema.py](py-polars/src/polars/testing/asserts/schema.py)
- [py-polars/tests/unit/operations/test_join_fused_predicate.py](py-polars/tests/unit/operations/test_join_fused_predicate.py)
- [py-polars/tests/unit/testing/test_assert_frame_equal.py](py-polars/tests/unit/testing/test_assert_frame_equal.py)
- [py-polars/tests/unit/testing/test_assert_series_equal.py](py-polars/tests/unit/testing/test_assert_series_equal.py)

</details>



This page documents the build system, testing infrastructure, and development workflows for Polars. It covers local development setup, Makefile build targets, Rust and Python test suites, assertion utilities, benchmarking, and quality checks.

---

## Local Development Setup

### Prerequisites and Virtual Environment

Polars uses a Python virtual environment managed via `uv` for development dependencies [Makefile:87-100](). The root and `py-polars` Makefiles provide unified targets to bootstrap the environment:

```bash
make .venv          # Create virtual environment and install base requirements
make requirements   # Install development, linting, and docs dependencies
make requirements-all # Install all dependencies including CI requirements
```

The virtual environment creation and dependency installation are handled by `Makefile:76-100]()` and `py-polars/Makefile:15-25]()`. Dependencies are declared across several files:
- `py-polars/requirements-dev.txt`: Core development tools (maturin, pytest, numpy, pandas).
- `py-polars/requirements-lint.txt`: Linting tools including `mypy`, `pyrefly`, `ruff`, and `typos` [py-polars/requirements-lint.txt:1-4]().
- `py-polars/requirements-ci.txt`: Additional tools required for full CI coverage [Makefile:103]().

**Diagram: Development Environment Setup and Dependency Flow**

```mermaid
graph TD
    subgraph "Makefile Targets"
        VenvTarget["make .venv"]
        ReqsTarget["make requirements"]
        ReqsAllTarget["make requirements-all"]
    end

    subgraph "Python Tooling"
        Venv["Python venv .venv"]
        UV["uv package manager"]
        Maturin["maturin develop"]
    end

    subgraph "Dependency Manifests"
        ReqDev["py-polars/requirements-dev.txt"]
        ReqLint["py-polars/requirements-lint.txt"]
        ReqCI["py-polars/requirements-ci.txt"]
    end

    VenvTarget --> Venv
    Venv --> UV
    ReqsTarget --> UV
    ReqsAllTarget --> UV
    UV --> ReqDev
    UV --> ReqLint
    UV --> ReqCI
    Venv --> Maturin
```

Sources: [Makefile:76-103](), [py-polars/Makefile:15-25](), [py-polars/requirements-lint.txt:1-4]()

### CPU Architecture and Feature Detection

Polars compiles performance-critical code with CPU-specific vectorization flags [Makefile:17-70](). The build system detects the host architecture (`amd64`, `x86`, `arm64`) and configures `RUSTFLAGS` and `CFLAGS` accordingly [Makefile:17-69]().

| Architecture | `LTS_CPU=0` (Default - Modern CPU) | `LTS_CPU=1` (Compatibility Mode) |
|--------------|------------------------------------|-----------------------------------|
| x86-64 (`amd64`) | `-C target-feature=+avx,+avx2,+fma,+bmi1,+bmi2,+lzcnt,+pclmulqdq,+movbe` [Makefile:63]() | `-C target-feature=+sse3,+ssse3,+sse4.1,+sse4.2,+popcnt,+cmpxchg16b` [Makefile:60]() |
| ARM (`arm64`) | Default compiler settings | Default compiler settings |

Sources: [Makefile:17-70]()

---

## Build System Architecture

### Maturin and Runtime Variants

Polars bridges its high-performance Rust core [README.md:47]() with Python using **Maturin** [README.md:119](). Development installations compile the project via `maturin develop` targeting the runtime manifest located at `py-polars/runtime/polars-runtime-32/Cargo.toml` [Makefile:9]().

**Diagram: Build Profiles and Maturin Compilation Pipeline**

```mermaid
graph TB
    subgraph "Build Commands"
        BuildMindebug["make build-mindebug"]
        BuildRelease["make build-release"]
        BuildNodebug["make build-nodebug-release"]
    end

    subgraph "Build System"
        UpdateEnv["tools/update-cargo-env.py"]
        Maturin["maturin develop --manifest-path runtime/polars-runtime-32/Cargo.toml"]
    end

    subgraph "Output Artifacts"
        Extension["polars.abi3.so / Extension Module"]
    end

    BuildMindebug --> UpdateEnv
    BuildRelease --> UpdateEnv
    BuildNodebug --> UpdateEnv
    UpdateEnv --> Maturin
    Maturin --> Extension
```

Sources: [Makefile:108-137](), [Makefile:110]()

### Build Profiles and Optimization Levels

The root and `py-polars` Makefiles provide multiple build targets matching distinct development and distribution requirements:

| Makefile Target | Cargo Profile | Debug Symbols | Optimization | Primary Use Case |
|----------------|---------------|---------------|--------------|------------------|
| `make build` / `make build-mindebug` | `mindebug-dev` | Minimal | Standard | Fast iteration and local debugging [Makefile:121-125]() |
| `make build-debug` | `debug-dev` | Full | Standard | Deep C++ / Rust stack trace analysis [Makefile:115-119]() |
| `make build-release` | `release` | Minimal | High | Local performance benchmarking [Makefile:127-131]() |
| `make build-nodebug-release` | `nodebug-release` | None | High | Fastest release compilation without symbols [Makefile:133-137]() |
| `make build-fast-release` | `fast-release` | Minimal | High (No LTO) | Rapid release builds [Makefile:139-143]() |
| `make build-dist-release` | `dist-release` | None | Maximum (LTO) | Production wheel distribution [Makefile:151-155]() |

Sources: [Makefile:112-156](), [py-polars/Makefile:27-53]()

---

## Testing Infrastructure

### Python Test Suite

Python tests are executed using `pytest` via `py-polars/Makefile` [py-polars/Makefile:79-96]() or GitHub Actions workflows [ .github/workflows/test-python.yml:37-167]().

```bash
make test            # Run fast unittests with pytest -n auto [py-polars/Makefile:79-82]()
make test-in-memory  # Run unit tests with POLARS_ENGINE_AFFINITY=in-memory [py-polars/Makefile:83-85]()
make test-all        # Run all tests including slow markers [py-polars/Makefile:87-90]()
make doctest         # Execute user guide and doc tests [py-polars/Makefile:92-95]()
```

Advanced runtime configurations can be passed via environment variables during testing:
- `POLARS_ENGINE_AFFINITY=in-memory`: Forces execution via the in-memory engine implementation [.github/workflows/test-python.yml:144-150]().
- `POLARS_IDEAL_MORSEL_SIZE`: Configures chunk sizing for streaming evaluation [.github/workflows/test-python.yml:40]().
- `POLARS_FORCE_ASYNC=1`: Forces asynchronous readers for I/O unit tests [.github/workflows/test-python.yml:153-156]().

Sources: [py-polars/Makefile:79-96](), [.github/workflows/test-python.yml:37-167]()

### Rust Test Suite

Rust core crates are tested via `cargo test` and `cargo nextest` [crates/Makefile:46-79](). 

```bash
make test            # Run tests across core crates with thread limits [crates/Makefile:46-62]()
make nextest         # Run tests using cargo-nextest [crates/Makefile:64-79]()
make integration-tests # Run integration tests (cargo test --test it) [crates/Makefile:80-82]()
make test-doc        # Validate doc code snippets [crates/Makefile:84-91]()
make miri            # Run Miri for undefined behavior detection in unsafe blocks [crates/Makefile:34-44]()
```

Sources: [crates/Makefile:34-91]()

### Assertion Utilities

Polars provides robust assertion functions for validating DataFrames and Series within tests:
- `assert_frame_equal`: Compares two `DataFrame` instances for schema and content equality.
- `assert_series_equal`: Compares two `Series` instances [py-polars/src/polars/testing/__init__.py]().
- `crates/polars-testing`: Rust crate providing structural assertion helpers and tolerances (`rel_tol`, `abs_tol`) for floating-point comparisons [crates/polars-testing/src/asserts/utils.rs:1-47]().

Sources: [py-polars/src/polars/testing/__init__.py](), [crates/polars-testing/src/asserts/utils.rs:1-47]()

---

## Code Coverage and Benchmarking

### Test Coverage

Code coverage for both Rust and Python components is tracked using `cargo-llvm-cov` [.github/workflows/test-coverage.yml:54-55](). Workflows clear instrumentation counters, execute workspace unit tests with profile flags (`-C instrument-coverage`), and output lcov/XML reports [.github/workflows/test-coverage.yml:64-97]().

Sources: [.github/workflows/test-coverage.yml:26-97]()

### Benchmarks

Performance regression is monitored via automated workflows [.github/workflows/benchmark.yml:1-143]() that build optimized release profiles with native CPU targeting [ .github/workflows/benchmark.yml:82]() and measure binary footprint [ .github/workflows/benchmark.yml:88-92](). Rust benchmarks can also be saved and compared locally:
```bash
make bench-save SAVE=baseline_name BENCH=my_benchmark [crates/Makefile:93-95]()
make bench-cmp FEAT=new_feature BASE=baseline_name BENCH=my_benchmark [crates/Makefile:97-100]()
```

Sources: [.github/workflows/benchmark.yml:1-143](), [crates/Makefile:93-100]()

---

## Linting and Code Quality

Code style, safety, and formatting are strictly enforced across the repository via `make lint`, `make fmt`, and `make clippy` [py-polars/Makefile:59-78]().

- **Python Linting & Formatting**: Checked via `ruff check`, `mypy`, `pyrefly` [py-polars/Makefile:61-63]() and formatted via `ruff format` [py-polars/Makefile:68](). Required linting dependencies are listed in `py-polars/requirements-lint.txt` [py-polars/requirements-lint.txt:1-4]().
- **Rust Formatting & Lints**: Enforced using `cargo fmt --all` [py-polars/Makefile:69]() and `cargo clippy` with strict warning-as-error policies via `tools/cargo-fail-warning.py` [Makefile:163](), [py-polars/Makefile:72-74]().
- **Spell Checking**: Monitored via `typos` across documentation and source code [py-polars/Makefile:64]().

Sources: [Makefile:161-166](), [py-polars/Makefile:59-78](), [py-polars/requirements-lint.txt:1-4]()

---

# Page: CI/CD and Release Process

# CI/CD and Release Process

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/issue-labeler.yml](.github/issue-labeler.yml)
- [.github/pr-title-checker-config.json](.github/pr-title-checker-config.json)
- [.github/release-drafter-python.yml](.github/release-drafter-python.yml)
- [.github/release-drafter-rust.yml](.github/release-drafter-rust.yml)
- [.github/release-drafter.yml](.github/release-drafter.yml)
- [.github/workflows/benchmark-remote.yml](.github/workflows/benchmark-remote.yml)
- [.github/workflows/benchmark.yml](.github/workflows/benchmark.yml)
- [.github/workflows/changes-dsl-labeler.yml](.github/workflows/changes-dsl-labeler.yml)
- [.github/workflows/clear-caches.yml](.github/workflows/clear-caches.yml)
- [.github/workflows/docs-global.yml](.github/workflows/docs-global.yml)
- [.github/workflows/docs-python.yml](.github/workflows/docs-python.yml)
- [.github/workflows/docs-rust.yml](.github/workflows/docs-rust.yml)
- [.github/workflows/issue-labeler.yml](.github/workflows/issue-labeler.yml)
- [.github/workflows/lint-global.yml](.github/workflows/lint-global.yml)
- [.github/workflows/lint-python.yml](.github/workflows/lint-python.yml)
- [.github/workflows/lint-rust.yml](.github/workflows/lint-rust.yml)
- [.github/workflows/pr-labeler.yml](.github/workflows/pr-labeler.yml)
- [.github/workflows/release-drafter.yml](.github/workflows/release-drafter.yml)
- [.github/workflows/release-python.yml](.github/workflows/release-python.yml)
- [.github/workflows/release-rust.yml](.github/workflows/release-rust.yml)
- [.github/workflows/test-bytecode-parser.yml](.github/workflows/test-bytecode-parser.yml)
- [.github/workflows/test-coverage.yml](.github/workflows/test-coverage.yml)
- [.github/workflows/test-python.yml](.github/workflows/test-python.yml)
- [.github/workflows/test-rust.yml](.github/workflows/test-rust.yml)
- [.typos.toml](.typos.toml)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [Makefile](Makefile)
- [README.md](README.md)
- [crates/Makefile](crates/Makefile)
- [py-polars/Makefile](py-polars/Makefile)
- [py-polars/requirements-lint.txt](py-polars/requirements-lint.txt)
- [py-polars/tests/unit/sql/test_functions.py](py-polars/tests/unit/sql/test_functions.py)

</details>



This document details the continuous integration, continuous deployment, and release automation systems for Polars. It covers the GitHub Actions workflow configurations, the Makefile-based build system, wheel building across multiple platforms and runtime variants, code coverage, documentation pipelines, and the automated PyPI publishing process.

For information about building and testing during local development, see [Building and Testing](9.1). For details about the Python-Rust build system architecture, see [Runtime Selection and Build System](3.2).

---

## Development Build System

### Makefile Structure

Polars uses a hierarchical Makefile system with three primary entry points:
- Root Makefile: `[Makefile:1-200]()` coordinates project-wide tasks, formatting, and environment initialization.
- Python Makefile: `[py-polars/Makefile:1-127]()` defines Python-specific targets such as `test`, `lint`, `fmt`, and `build`.
- Crate Makefile: `[crates/Makefile:1-202]()` provides Rust-specific compilation, cargo clippy, miri execution, and crate publishing targets.

**Build Profiles and Targets:**

| Target | Profile | Debug Symbols | Optimization | Use Case | Sources |
|--------|---------|---------------|--------------|----------|---------|
| `build` / `build-mindebug` | `mindebug-dev` / `dev` | Minimal | Fast compile | Local development iteration | `[Makefile:112-126]()`, `[py-polars/Makefile:27-34]()` |
| `build-release` | `release` | Minimal | Full | Testing release performance | `[Makefile:127-132]()`, `[py-polars/Makefile:35-37]()` |
| `build-nodebug-release` | `nodebug-release` | None | Full | Faster release builds | `[Makefile:133-138]()`, `[py-polars/Makefile:39-41]()` |
| `build-fast-release` | `fast-release` | Minimal | Full (no LTO) | Faster compilation with release profile | `[Makefile:139-144]()`, `[py-polars/Makefile:43-45]()` |
| `build-debug-release` | `debug-release` | Full | Full | Profiling release binaries | `[Makefile:145-150]()`, `[py-polars/Makefile:47-49]()` |
| `build-dist-release` | `dist-release` | Minimal | Maximum | Distribution wheel packaging | `[Makefile:151-156]()`, `[py-polars/Makefile:51-53]()` |

Sources: `[Makefile:112-156]()`, `[py-polars/Makefile:27-53]()`

### Maturin Integration and CPU Features

All Python extension building relies on Maturin via commands such as `maturin develop` or `maturin build`. The Makefile detects architecture targets (`[Makefile:17-45]()`) and applies target features:

```mermaid
graph TD
    subcode["Makefile Build Execution"]
    DetectArch["Detect Architecture<br/>[Makefile:17-45]()"]
    TuneCPU["Configure RUSTFLAGS & CFLAGS<br/>[Makefile:56-70]()"]
    MaturinExec["Execute maturin develop / build<br/>[Makefile:118-155]()"]
    
    DetectArch --> TuneCPU --> MaturinExec
```

Sources: `[Makefile:17-70]()`, `[Makefile:112-155]()`, `[py-polars/Makefile:27-53]()`

---

## CI/CD Workflows

### Test Workflows

Python testing is orchestrated via `[.github/workflows/test-python.yml]()`. The matrix executes unit tests, doctests, and integration suites across multiple operating systems, Python versions (including free-threaded `3.14t`), and execution flags.

```mermaid
graph TB
    Workflow["Test Python Workflow<br/>[.github/workflows/test-python.yml]()"]
    Matrix["Matrix Strategy<br/>[ .github/workflows/test-python.yml:38-67 ]()"]
    
    Workflow --> Matrix
    Matrix --> StdTest["Standard pytest<br/>[ .github/workflows/test-python.yml:138-142 ]()"]
    Matrix --> EngineAffinity["In-Memory Engine Affinity<br/>[ .github/workflows/test-python.yml:144-150 ]()"]
    Matrix --> AsyncReader["Force Async I/O<br/>[ .github/workflows/test-python.yml:151-157 ]()"]
    Matrix --> Multiscan["Empty Capabilities & Multiscan<br/>[ .github/workflows/test-python.yml:158-167 ]()"]
    Matrix --> ImportCheck["Optional Dependency Check<br/>[ .github/workflows/test-python.yml:168-185 ]()"]
```

Sources: `[.github/workflows/test-python.yml:1-185]()`

### Linting and Code Quality

Lint checks are defined in multiple workflows and configuration files:
- Python Linting: Uses Ruff (`py-polars/requirements-lint.txt`), MyPy, and Pyrefly (`[py-polars/Makefile:59-65]()`).
- Global Linting: `[.github/workflows/lint-global.yml]()` runs `dprint` for Markdown/TOML formatting, `typos` for spell-checking, and a custom Makefile target for FIXME comment detection (`[.github/workflows/lint-global.yml:11-22]()`).

Sources: `[py-polars/requirements-lint.txt:1-5]`, `[py-polars/Makefile:59-65]()`, `[.github/workflows/lint-global.yml:1-22]()`

### Benchmarks and Wheel Size Tracking

The benchmark workflow `[.github/workflows/benchmark.yml]()` compiles Polars with release profile optimizations (`nodebug-release`), calculates the uncompressed library wheel size, and posts or updates a tracking comment on the pull request via GitHub Actions scripting (`[.github/workflows/benchmark.yml:88-136]()`).

Sources: `[.github/workflows/benchmark.yml:1-143]()`

### Code Coverage

Code coverage runs via `[.github/workflows/test-coverage.yml]()`, utilizing `cargo-llvm-cov` for Rust and pytest-cov for Python (`[.github/workflows/test-coverage.yml:54-167]()`). Coverage artifacts are collected and uploaded for both environments.

Sources: `[.github/workflows/test-coverage.yml:1-235]()`

---

## Documentation Pipelines

Documentation is built through distinct workflows for Python API references and general guides:

```mermaid
graph LR
    subdocs["Documentation Workflows"]
    PythonDocs["Build Python Sphinx Docs<br/>[.github/workflows/docs-python.yml]()"]
    GlobalDocs["Build Global MkDocs Site<br/>[.github/workflows/docs-global.yml]()"]
    
    PythonDocs -->|Deploy| Pages1["GitHub Pages: api/python/"]
    GlobalDocs -->|Deploy| Pages2["GitHub Pages: Root / Site"]
```

Sources: `[.github/workflows/docs-python.yml:1-122]()`, `[.github/workflows/docs-global.yml:1-127]()`

---

## Release Process and Wheel Building

The release automation pipeline is defined in `[.github/workflows/release-python.yml]()`. It triggers manually via `workflow_dispatch` and manages version checks, sdist creation, and multi-platform wheel compilation.

```mermaid
graph TB
    Dispatch["workflow_dispatch<br/>[.github/workflows/release-python.yml:4-15]()"]
    Base["base-package Job<br/>[.github/workflows/release-python.yml:41-93]()"]
    VersionCheck["Version Consistency Validation<br/>[.github/workflows/release-python.yml:60-81]()"]
    SDist["create-sdist Job<br/>[.github/workflows/release-python.yml:94-149]()"]
    Wheels["build-wheels Job<br/>[.github/workflows/release-python.yml:150-191]()"]
    Publish["PyPI & GitHub Release Publishing"]
    
    Dispatch --> Base
    Base --> VersionCheck
    VersionCheck --> SDist
    Base --> Wheels
    SDist --> Publish
    Wheels --> Publish
```

Sources: `[.github/workflows/release-python.yml:1-248]()`

### Version Consistency and Runtime Matrix

The release process validates version synchronization between `py-polars/pyproject.toml` and individual cargo manifest versions for runtime packages (`polars-runtime-32`, `polars-runtime-64`, `polars-runtime-compat`) (`[.github/workflows/release-python.yml:60-81]()`).

The wheel matrix covers Linux (GNU and musl), macOS (Intel and Apple Silicon), and Windows (x64 and ARM64) (`[.github/workflows/release-python.yml:150-190]()`).

Sources: `[.github/workflows/release-python.yml:60-190]()`

---

## Key Environment Variables

| Variable | Purpose | Sources |
|----------|---------|---------|
| `CARGO_INCREMENTAL=0` | Disables incremental compilation for reliable release builds. | `[.github/workflows/release-python.yml:24]()` |
| `POLARS_TIMEOUT_MS=60000` | Sets test timeout to prevent hanging test suites in CI. | `[.github/workflows/test-python.yml:141]()` |
| `POLARS_AUTO_NEW_STREAMING=1` | Enables the streaming engine execution paths during validation. | `[.github/workflows/test-python.yml:1-185]()` |
| `POLARS_FORCE_ASYNC=1` | Forces asynchronous reader paths during I/O test runs. | `[.github/workflows/test-python.yml:154]()` |
| `RUSTFLAGS` | Configures target-cpu optimizations and feature flags. | `[.github/workflows/release-python.yml:27-34]()`, `[Makefile:56-69]()` |

Sources: `[.github/workflows/release-python.yml:20-35]()`, `[.github/workflows/test-python.yml:26-30]()`, `[Makefile:56-69]()`

---

# Page: Error Handling

# Error Handling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/polars-error/src/lib.rs](crates/polars-error/src/lib.rs)
- [crates/polars-error/src/warning.rs](crates/polars-error/src/warning.rs)
- [crates/polars-python/src/error.rs](crates/polars-python/src/error.rs)
- [crates/polars-python/src/exceptions.rs](crates/polars-python/src/exceptions.rs)

</details>



## Overview

This page documents Polars' error handling mechanisms across both the Rust core (`polars-error`) and Python interface (`polars-python`). It covers error type definitions, warning systems, exception hierarchies, propagation patterns, and the mapping between Rust errors and Python exceptions.

**Sources:** [crates/polars-error/src/lib.rs:1-114](), [crates/polars-python/src/error.rs:1-47]()

## Error Type Hierarchy

Polars uses a layered error system that provides detailed, actionable error messages while maintaining type safety across the Rust-Python boundary.

### Rust Error Types

The core error structure is the `PolarsError` enum, which categorizes failures into specific domains like I/O, Schema, or Computation [crates/polars-error/src/lib.rs:83-114]().

```mermaid
graph TB
    subgraph "polars-error crate"
    PolarsError["PolarsError"]
    AssertionError["AssertionError"]
    ColumnNotFound["ColumnNotFound"]
    ComputeError["ComputeError"]
    Duplicate["Duplicate"]
    InvalidOperation["InvalidOperation"]
    IO["IO"]
    NoData["NoData"]
    OutOfBounds["OutOfBounds"]
    SchemaFieldNotFound["SchemaFieldNotFound"]
    SchemaMismatch["SchemaMismatch"]
    ShapeMismatch["ShapeMismatch"]
    SQLInterface["SQLInterface"]
    SQLSyntax["SQLSyntax"]
    StringCacheMismatch["StringCacheMismatch"]
    StructFieldNotFound["StructFieldNotFound"]
    Context["Context"]
    ExprContext["ExprContext"]
    Python["Python"]

    PolarsError --> AssertionError
    PolarsError --> ColumnNotFound
    PolarsError --> ComputeError
    PolarsError --> Duplicate
    PolarsError --> InvalidOperation
    PolarsError --> IO
    PolarsError --> NoData
    PolarsError --> OutOfBounds
    PolarsError --> SchemaFieldNotFound
    PolarsError --> SchemaMismatch
    PolarsError --> ShapeMismatch
    PolarsError --> SQLInterface
    PolarsError --> SQLSyntax
    PolarsError --> StringCacheMismatch
    PolarsError --> StructFieldNotFound
    PolarsError --> Context
    PolarsError --> ExprContext
    PolarsError --> Python
    end
```

**Sources:** [crates/polars-error/src/lib.rs:83-114]()

### Python Exception Types

Python exceptions are mapped from Rust error variants through the PyO3 bindings layer in `crates/polars-python/src/error.rs` [crates/polars-python/src/error.rs:67-128]() and defined in `crates/polars-python/src/exceptions.rs` [crates/polars-python/src/exceptions.rs:1-34]().

```mermaid
graph TB
    subgraph "Python Space (polars.exceptions)"
    PyException["PyException"]
    PolarsError_Py["PolarsError"]
    ColumnNotFoundError["ColumnNotFoundError"]
    ComputeError["ComputeError"]
    DuplicateError["DuplicateError"]
    InvalidOperationError["InvalidOperationError"]
    NoDataError["NoDataError"]
    OutOfBoundsError["OutOfBoundsError"]
    SQLInterfaceError["SQLInterfaceError"]
    SQLSyntaxError["SQLSyntaxError"]
    SchemaError["SchemaError"]
    SchemaFieldNotFoundError["SchemaFieldNotFoundError"]
    ShapeError["ShapeError"]
    StringCacheMismatchError["StringCacheMismatchError"]
    StructFieldNotFoundError["StructFieldNotFoundError"]

    PyException --> PolarsError_Py
    PolarsError_Py --> ColumnNotFoundError
    PolarsError_Py --> ComputeError
    PolarsError_Py --> DuplicateError
    PolarsError_Py --> InvalidOperationError
    PolarsError_Py --> NoDataError
    PolarsError_Py --> OutOfBoundsError
    PolarsError_Py --> SQLInterfaceError
    PolarsError_Py --> SQLSyntaxError
    PolarsError_Py --> SchemaError
    PolarsError_Py --> SchemaFieldNotFoundError
    PolarsError_Py --> ShapeError
    PolarsError_Py --> StringCacheMismatchError
    PolarsError_Py --> StructFieldNotFoundError
    end
```

**Sources:** [crates/polars-python/src/error.rs:67-128](), [crates/polars-python/src/exceptions.rs:1-34]()

## Error Construction and Warnings

### Error String Management (`ErrString`)

Polars uses `ErrString` (a wrapper around `Cow<'static, str>`) to manage error messages efficiently [crates/polars-error/src/lib.rs:35-42](). Behavior is dictated by `ERROR_STRATEGY` [crates/polars-error/src/lib.rs:25-33]():
- `POLARS_PANIC_ON_ERR=1`: Panics immediately upon error creation [crates/polars-error/src/lib.rs:26-27]().
- `POLARS_BACKTRACE_IN_ERR=1`: Appends a Rust backtrace to the message [crates/polars-error/src/lib.rs:28-30]().

**Sources:** [crates/polars-error/src/lib.rs:19-60]()

### Warning System

Warnings are managed via `PolarsWarning` and the `polars_warn!` macro [crates/polars-error/src/warning.rs:21-43](). Warning dispatch can be customized using `set_warning_function` [crates/polars-error/src/warning.rs:10-14]().

**Sources:** [crates/polars-error/src/warning.rs:1-43]()

## Python Integration and Exception Mapping

The PyO3 integration layer implements conversions from `PolarsError` to PyO3 `PyErr` [crates/polars-python/src/error.rs:67-128]() and maps `PolarsWarning` to corresponding Python warning classes [crates/polars-python/src/error.rs:149-166]().

**Sources:** [crates/polars-python/src/error.rs:67-166]()

---

# Page: Documentation Site and User Guide

# Documentation Site and User Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/pull_request_template.md](.github/pull_request_template.md)
- [AI_POLICY.md](AI_POLICY.md)
- [crates/polars-arrow/src/ffi/mmap.rs](crates/polars-arrow/src/ffi/mmap.rs)
- [crates/polars-arrow/src/mmap/array.rs](crates/polars-arrow/src/mmap/array.rs)
- [crates/polars-arrow/src/mmap/mod.rs](crates/polars-arrow/src/mmap/mod.rs)
- [docs/mlc-config.json](docs/mlc-config.json)
- [docs/source/_build/js/posthog-init.js](docs/source/_build/js/posthog-init.js)
- [docs/source/development/contributing/index.md](docs/source/development/contributing/index.md)
- [docs/source/development/contributing/test.md](docs/source/development/contributing/test.md)
- [docs/source/requirements.txt](docs/source/requirements.txt)
- [docs/source/robots.txt](docs/source/robots.txt)
- [docs/source/src/python/user-guide/concepts/streaming.py](docs/source/src/python/user-guide/concepts/streaming.py)
- [docs/source/src/python/user-guide/misc/visualization.py](docs/source/src/python/user-guide/misc/visualization.py)
- [docs/source/user-guide/concepts/streaming.md](docs/source/user-guide/concepts/streaming.md)
- [docs/source/user-guide/ecosystem.md](docs/source/user-guide/ecosystem.md)
- [docs/source/user-guide/io/parquet.md](docs/source/user-guide/io/parquet.md)
- [docs/source/user-guide/misc/monitoring.md](docs/source/user-guide/misc/monitoring.md)
- [docs/source/user-guide/misc/visualization.md](docs/source/user-guide/misc/visualization.md)
- [docs/source/user-guide/sql/intro.md](docs/source/user-guide/sql/intro.md)
- [mkdocs.yml](mkdocs.yml)
- [py-polars/docs/requirements-docs.txt](py-polars/docs/requirements-docs.txt)
- [py-polars/docs/source/_ext/engine_support.py](py-polars/docs/source/_ext/engine_support.py)
- [py-polars/docs/source/_static/css/custom.css](py-polars/docs/source/_static/css/custom.css)
- [py-polars/docs/source/_static/js/posthog-init.js](py-polars/docs/source/_static/js/posthog-init.js)
- [py-polars/docs/source/_static/version_switcher.json](py-polars/docs/source/_static/version_switcher.json)
- [py-polars/docs/source/_templates/layout.html](py-polars/docs/source/_templates/layout.html)
- [py-polars/docs/source/conf.py](py-polars/docs/source/conf.py)
- [py-polars/docs/source/reference/dataframe/descriptive.rst](py-polars/docs/source/reference/dataframe/descriptive.rst)
- [py-polars/docs/source/reference/dataframe/modify_select.rst](py-polars/docs/source/reference/dataframe/modify_select.rst)
- [py-polars/docs/source/reference/expressions/modify_select.rst](py-polars/docs/source/reference/expressions/modify_select.rst)
- [py-polars/docs/source/reference/lazyframe/modify_select.rst](py-polars/docs/source/reference/lazyframe/modify_select.rst)
- [py-polars/docs/source/reference/series/modify_select.rst](py-polars/docs/source/reference/series/modify_select.rst)
- [py-polars/src/polars/expr/ext.py](py-polars/src/polars/expr/ext.py)
- [py-polars/tests/unit/operations/namespaces/test_plot.py](py-polars/tests/unit/operations/namespaces/test_plot.py)

</details>



This page details the architecture, build systems, and organization of the Polars documentation ecosystem. Polars maintains a dual-documentation system consisting of an MkDocs-powered User Guide and a Sphinx-powered Python API Reference, complemented by a centralized code snippet repository (`docs/source/src/`) and formal contribution guidelines.

---

## 1. Documentation Architecture and Dual-System Layout

Polars splits its documentation into two distinct web applications hosted under `docs.pola.rs`:
1. **The User Guide (`docs/source`)**: Built using `MkDocs` with the `material` theme, targeting concepts, tutorials, expression building, lazy APIs, I/O, plugins, and SQL [mkdocs.yml:4-10]().
2. **The Python API Reference (`py-polars/docs/source`)**: Built using `Sphinx` with the `pydata-sphinx-theme`, focusing on precise class, method, and function signatures derived from Python docstrings and type annotations [py-polars/docs/source/conf.py:36-108]().

```mermaid
graph TD
    subgraph "MkDocs Engine"
        A["mkdocs.yml"] --> B["docs/source/*.md"]
        C["pymdownx.snippets"] --> D["docs/source/src/"]
        B --> E["Material Theme Build"]
        D --> B
        E --> F["User Guide HTML"]
    end

    subgraph "Sphinx Engine"
        G["py-polars/docs/source/conf.py"] --> H["py-polars/src/polars/**/*.py"]
        H --> I["autodoc & numpydoc"]
        I --> J["pydata-sphinx-theme Build"]
        J --> K["API Reference HTML"]
    end

    Sources: mkdocs.yml:1-190, py-polars/docs/source/conf.py:36-115
```

Sources: `mkdocs.yml:1-190`, `py-polars/docs/source/conf.py:36-115`

---

## 2. MkDocs User Guide Configuration and Pipeline

The User Guide configuration is managed through `mkdocs.yml`. It defines the site metadata, navigation structure, markdown extensions, and plugins [mkdocs.yml:1-204]().

### Key Configuration Aspects
* **Docs Directory**: Set to `docs/source` [mkdocs.yml:9]().
* **Navigation Hierarchy**: Organizes pages into categories such as *Getting Started*, *Concepts*, *Expressions*, *Transformations*, *Lazy API*, *IO*, *Plugins*, *SQL*, *Migration*, and *Development* [mkdocs.yml:12-107]().
* **Markdown Extensions**: 
  * `pymdownx.snippets`: Configured with `base_path: [".", "docs/source/src/"]` to allow embedding shared code examples directly into documentation pages [mkdocs.yml:185-188]().
  * `markdown-exec`: Executes code blocks inside markdown files during the build if needed.
  * `pymdownx.arithmatex` with MathJax integration for mathematical formulas [mkdocs.yml:159-161, 190]().
* **Plugins**: Includes `search`, `markdown-exec`, `material-plausible`, `macros` (pointing to `docs/source/_build/scripts/macro`), and `redirects` [mkdocs.yml:196-204]().

```mermaid
graph TD
    MkDocsConfig["mkdocs.yml"] --> Nav["nav: Navigation Tree"]
    MkDocsConfig --> Ext["markdown_extensions"]
    Ext --> Snippets["pymdownx.snippets"]
    Ext --> Macros["mkdocs-macros-plugin"]
    Snippets --> SourceFiles["docs/source/src/"]
    Nav --> BuildOutput["MkDocs Static Site Output"]

    Sources: mkdocs.yml:1-204
```

Sources: `mkdocs.yml:1-204`

---

## 3. Sphinx Python API Reference

The Python API reference is generated via Sphinx from within `py-polars/docs/source/conf.py`. It integrates docstrings from Python modules and C-extension bindings [py-polars/docs/source/conf.py:1-320]().

### Sphinx Configuration Highlights
* **Extensions**: Uses `sphinx.ext.autodoc`, `sphinx.ext.autosummary`, `numpydoc`, `sphinx_autosummary_accessors`, `sphinx_copybutton`, and `sphinx_toolbox.more_autodoc.overloads` [py-polars/docs/source/conf.py:36-55]().
* **Intersphinx Mapping**: Connects reference links to `numpy`, `pandas`, `pyarrow`, and Python's standard library [py-polars/docs/source/conf.py:83-88]().
* **Version Switcher**: Dynamically controls version dropdowns using `_static/version_switcher.json` and environmental variables (`POLARS_VERSION`) [py-polars/docs/source/conf.py:124-194]().
* **Theme**: Uses `pydata_sphinx_theme` with custom CSS bindings and `kapa.ai` widget integration in `_templates/layout.html` [py-polars/docs/source/conf.py:108](), [py-polars/docs/source/_templates/layout.html:1-16]().

```mermaid
graph TD
    SphinxConf["py-polars/docs/source/conf.py"] --> Exts["Extensions List"]
    Exts --> AutoDoc["sphinx.ext.autodoc"]
    Exts --> NumPyDoc["numpydoc (Parser)"]
    Exts --> Accessors["sphinx_autosummary_accessors"]
    AutoDoc --> PythonSource["py-polars/src/polars/"]
    NumPyDoc --> RenderedDocs["API HTML Output"]
    Accessors --> NamespaceDocs["Series.str / LazyFrame Accessors"]

    Sources: py-polars/docs/source/conf.py:36-66
```

Sources: `py-polars/docs/source/conf.py:1-321`, `py-polars/docs/source/_templates/layout.html:1-16`

---

## 4. Code Snippet Pipeline (`docs/source/src/`)

To guarantee that code examples in the user guide are syntactically correct and executable, Polars stores code snippets externally in `docs/source/src/` and injects them into Markdown files using snippet inclusion directives.

```mermaid
graph TD
    CodeEntity["Python Code Example: docs/source/src/python/..."] --> SnippetDirective["Markdown Snippet Directive: --8<--"]
    SnippetDirective --> MkDocsBuild["MkDocs Build Pipeline"]
    MkDocsBuild --> RenderedUserGuide["User Guide Page with Live Code"]

    Sources: mkdocs.yml:185-188
```

Sources: `mkdocs.yml:185-188`

---

## 5. Contributing Documentation and Development Setup

Contributing to Polars documentation and codebase requires setting up local dependencies, using Makefiles, and adhering to code quality checks [docs/source/development/contributing/index.md:1-157]().

### Contribution Workflow
1. **Forking and Cloning**: Clone the repository and optionally add the upstream remote [docs/source/development/contributing/index.md:71-87]().
2. **Environment Setup**:
   * Install Rust using `rustup` with the nightly toolchain and Miri component [docs/source/development/contributing/index.md:94-99]().
   * Install Python 3.13 via `pyenv` [docs/source/development/contributing/index.md:101-103]().
   * Install documentation dependencies listed in `py-polars/docs/requirements-docs.txt` and `docs/source/requirements.txt` [py-polars/docs/requirements-docs.txt:1-20](), [docs/source/requirements.txt:1-20]().
3. **Running Checks and Lints**:
   * Run `make pre-commit` inside `py-polars` to execute `ruff`, `mypy`, `rustfmt`, `clippy`, and `dprint` [docs/source/development/contributing/index.md:141-152]().

```mermaid
graph TD
    LocalDev["Local Dev Environment Setup"] --> InstallRust["rustup toolchain install nightly"]
    LocalDev --> InstallPython["Python 3.13 + venv (.venv)"]
    LocalDev --> InstallDeps["pip / uv install requirements-docs.txt"]
    InstallDeps --> BuildDocs["Build Sphinx / MkDocs Locally"]
    BuildDocs --> RunLints["make pre-commit (ruff, mypy, clippy)"]

    Sources: docs/source/development/contributing/index.md:90-153, py-polars/docs/requirements-docs.txt:1-21, docs/source/requirements.txt:1-21
```

Sources: `docs/source/development/contributing/index.md:1-157`, `py-polars/docs/requirements-docs.txt:1-21`, `docs/source/requirements.txt:1-21`

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/polars-compute/src/find_validity_mismatch.rs](crates/polars-compute/src/find_validity_mismatch.rs)
- [crates/polars-compute/src/propagate_nulls.rs](crates/polars-compute/src/propagate_nulls.rs)
- [crates/polars-core/src/chunked_array/array/mod.rs](crates/polars-core/src/chunked_array/array/mod.rs)
- [crates/polars-core/src/chunked_array/list/mod.rs](crates/polars-core/src/chunked_array/list/mod.rs)
- [crates/polars-core/src/chunked_array/ops/nesting_utils.rs](crates/polars-core/src/chunked_array/ops/nesting_utils.rs)
- [crates/polars-core/src/chunked_array/struct_/mod.rs](crates/polars-core/src/chunked_array/struct_/mod.rs)
- [crates/polars-core/src/datatypes/dtype.rs](crates/polars-core/src/datatypes/dtype.rs)
- [crates/polars-core/src/datatypes/field.rs](crates/polars-core/src/datatypes/field.rs)
- [crates/polars-core/src/frame/column/mod.rs](crates/polars-core/src/frame/column/mod.rs)
- [crates/polars-core/src/frame/mod.rs](crates/polars-core/src/frame/mod.rs)
- [crates/polars-core/src/series/from.rs](crates/polars-core/src/series/from.rs)
- [crates/polars-core/src/series/implementations/map.rs](crates/polars-core/src/series/implementations/map.rs)
- [crates/polars-core/src/series/mod.rs](crates/polars-core/src/series/mod.rs)
- [crates/polars-core/src/series/ops/canonicalize_maps.rs](crates/polars-core/src/series/ops/canonicalize_maps.rs)
- [crates/polars-core/src/utils/series.rs](crates/polars-core/src/utils/series.rs)
- [crates/polars-lazy/src/frame/mod.rs](crates/polars-lazy/src/frame/mod.rs)
- [crates/polars-plan/dsl-schema-hashes.json](crates/polars-plan/dsl-schema-hashes.json)
- [crates/polars-plan/src/dsl/builder_dsl.rs](crates/polars-plan/src/dsl/builder_dsl.rs)
- [crates/polars-plan/src/dsl/join.rs](crates/polars-plan/src/dsl/join.rs)
- [crates/polars-plan/src/dsl/plan.rs](crates/polars-plan/src/dsl/plan.rs)
- [crates/polars-plan/src/dsl/serializable_plan.rs](crates/polars-plan/src/dsl/serializable_plan.rs)
- [crates/polars-plan/src/plans/conversion/dsl_to_ir/mod.rs](crates/polars-plan/src/plans/conversion/dsl_to_ir/mod.rs)
- [crates/polars-python/src/conversion/mod.rs](crates/polars-python/src/conversion/mod.rs)
- [crates/polars-python/src/lazyframe/general.rs](crates/polars-python/src/lazyframe/general.rs)
- [crates/polars-stream/Cargo.toml](crates/polars-stream/Cargo.toml)
- [crates/polars-stream/src/nodes/mod.rs](crates/polars-stream/src/nodes/mod.rs)
- [crates/polars-stream/src/physical_plan/fmt.rs](crates/polars-stream/src/physical_plan/fmt.rs)
- [crates/polars-stream/src/physical_plan/lower_expr.rs](crates/polars-stream/src/physical_plan/lower_expr.rs)
- [crates/polars-stream/src/physical_plan/lower_group_by.rs](crates/polars-stream/src/physical_plan/lower_group_by.rs)
- [crates/polars-stream/src/physical_plan/lower_ir.rs](crates/polars-stream/src/physical_plan/lower_ir.rs)
- [crates/polars-stream/src/physical_plan/mod.rs](crates/polars-stream/src/physical_plan/mod.rs)
- [crates/polars-stream/src/physical_plan/to_graph.rs](crates/polars-stream/src/physical_plan/to_graph.rs)
- [py-polars/src/polars/_plr.pyi](py-polars/src/polars/_plr.pyi)
- [py-polars/src/polars/_typing.py](py-polars/src/polars/_typing.py)
- [py-polars/src/polars/convert/general.py](py-polars/src/polars/convert/general.py)
- [py-polars/src/polars/dataframe/frame.py](py-polars/src/polars/dataframe/frame.py)
- [py-polars/src/polars/expr/expr.py](py-polars/src/polars/expr/expr.py)
- [py-polars/src/polars/functions/lazy.py](py-polars/src/polars/functions/lazy.py)
- [py-polars/src/polars/lazyframe/frame.py](py-polars/src/polars/lazyframe/frame.py)
- [py-polars/src/polars/series/series.py](py-polars/src/polars/series/series.py)
- [py-polars/tests/unit/constructors/test_constructors.py](py-polars/tests/unit/constructors/test_constructors.py)
- [py-polars/tests/unit/datatypes/test_array.py](py-polars/tests/unit/datatypes/test_array.py)
- [py-polars/tests/unit/interop/test_interop.py](py-polars/tests/unit/interop/test_interop.py)
- [py-polars/tests/unit/operations/test_drop.py](py-polars/tests/unit/operations/test_drop.py)

</details>



## Purpose and Scope

This glossary defines fundamental terms, abbreviations, jargon, and domain-specific concepts used across the Polars codebase. It serves as a technical reference to bridge high-level architectural concepts with their concrete implementations in Rust (`polars-core`, `polars-plan`, `polars-stream`, `polars-lazy`) and Python bindings (`py-polars`).

---

## Core Data Structures

The foundational data layout elements in Polars range from user-facing tables down to zero-copy memory buffers.

| Term | Definition | Code Pointer |
| :--- | :--- | :--- |
| **DataFrame** | A two-dimensional tabular data structure consisting of named columns (`Column`/`Series`). | [crates/polars-core/src/frame/dataframe.rs:1-1]() |
| **Series** | A type-agnostic one-column data structure wrapping a `ChunkedArray` via `SeriesTrait`. | [crates/polars-core/src/series/mod.rs:149-152]() |
| **ChunkedArray** | The underlying typed storage for a `Series`, composed of one or more Arrow arrays ("chunks") to enable efficient zero-copy concatenations and appends. | [crates/polars-core/src/chunked_array/mod.rs:1-1]() |
| **AnyValue** | A zero-copy dynamic enum representing a single scalar value of any Polars-supported type. | [crates/polars-core/src/datatypes/any_value.rs:1-1]() |
| **Schema** | An ordered mapping of column names (`PlSmallStr`) to their respective `DataType`. | [crates/polars-core/src/schema/mod.rs:1-1]() |

### Data Structure Hierarchy Diagram

This diagram illustrates how a `DataFrame` is composed of columns, series, chunked arrays, and Arrow memory buffers.

**Title: "DataEntityHierarchy"**
```mermaid
graph TD
    DF["DataFrame"] -->|"columns: Vec<Column>"| COL["Column"]
    COL -->|"as_materialized_series()"| S["Series"]
    S -->|"Arc<dyn SeriesTrait>"| ST["SeriesTrait"]
    ST -->|"ChunkedArray<T>"| CA["ChunkedArray"]
    CA -->|"chunks: Vec<ArrayRef>"| AR["ArrayRef(Arrow)"]
```
Sources: [crates/polars-core/src/frame/dataframe.rs:1-1](), [crates/polars-core/src/series/mod.rs:149-152]()

---

## Query Engine and Planning Terminology

Polars transforms declarative lazy queries through multiple compilation and optimization phases.

### Plan Types and Representations
*   **DslPlan (Logical Plan):** The initial unoptimized logical plan representation generated directly from the user's Lazy API method calls. [crates/polars-plan/src/dsl/plan.rs:1-1]()
*   **IR (Intermediate Representation):** An optimized logical plan structure where nodes are stored inside an `Arena` to ensure efficient traversal, deduplication, and optimization passes. Also historically referred to as ALP (Arena Logical Plan). [crates/polars-plan/src/plans/mod.rs:1-1]()
*   **PhysNode (Physical Plan Node):** A node in the physical execution graph, specifying concrete algorithms (e.g., `HashJoin` vs `MergeJoin`) for execution engines. [crates/polars-stream/src/physical_plan/mod.rs:73-81]()

### Optimization and Execution Concepts
*   **OptFlags:** Bitflags representing enabled/disabled query optimizations (e.g., projection pushdown, predicate pushdown, common subplan elimination). [crates/polars-lazy/src/frame/mod.rs:40-40]()
*   **Pushdown:** An optimization strategy that moves filters (`Predicate Pushdown`) or column selections (`Projection Pushdown`) down the execution tree closer to the data source to minimize memory footprint. [crates/polars-lazy/src/frame/mod.rs:150-174]()
*   **Arena:** An arena memory allocator (`Arena<T>`) used to store syntax trees, expressions (`AExpr`), and logical IR nodes compactly, avoiding pointer chasing and stack overflow. [polars-utils/src/arena.rs:1-1]()
*   **Morsel:** A small, fixed-size batch of rows (typically around 10k rows) processed as the fundamental unit of work across the streaming engine's thread pool. [crates/polars-stream/src/morsel.rs:34-34]()
*   **Hive Partitioning:** A directory-based dataset partitioning scheme where directory path key-values (e.g., `/year=2024/month=05/`) are automatically extracted and injected as columns during scans. [crates/polars-plan/src/plans/hive.rs:1-1]()

### Query Compilation Flow Diagram

This diagram maps natural language query building to internal Rust query compilation entities.

**Title: "QueryCompilationFlow"**
```mermaid
graph LR
    User["LazyFrame"] -->|"lazy()"| DSL["DslPlan"]
    DSL -->|"to_alp()"| IR["IR(Arena-based)"]
    IR -->|"OptimizationPasses"| OIR["OptimizedIR"]
    OIR -->|"lower_ir()"| PN["PhysNode"]
    PN -->|"physical_plan_to_graph()"| G["Graph(Executable)"]
```
Sources: [crates/polars-lazy/src/frame/mod.rs:52-61](), [crates/polars-stream/src/physical_plan/lower_ir.rs:165-175](), [crates/polars-stream/src/physical_plan/to_graph.rs:79-83]()

---

## Expression System

The Expression DSL allows users to construct composable column transformations.

*   **Expr:** The user-facing expression enum representing operations like `col("a").sum()`. [crates/polars-plan/src/dsl/expr.rs:1-1]()
*   **AExpr (Arena Expression):** The internal, arena-allocated representation of an expression used during planning and optimization. [crates/polars-plan/src/plans/aexpr/mod.rs:1-1]()
*   **Elementwise:** An expression or operation that can be executed independently on each row without requiring context from neighboring rows (e.g., `abs`, `cast`). [crates/polars-stream/src/physical_plan/lower_expr.rs:105-141]()
*   **Type Coercion:** The automatic casting of operands to a common supertype during expression evaluation (e.g., combining `Int32` and `Float64` yields `Float64`). [crates/polars-core/src/utils/supertype.rs:1-1]()

---

## Type System

| Term | Definition | Code Pointer |
| :--- | :--- | :--- |
| **DataType** | The central enum defining all supported Polars data types (Primitives, Temporal, Nested, Categorical, etc.). | [crates/polars-core/src/datatypes/dtype.rs:92-151]() |
| **Field** | A metadata record binding a column name (`PlSmallStr`) to a `DataType`. | [crates/polars-core/src/datatypes/field.rs:1-1]() |
| **Supertype** | The narrowest common data type to which two distinct types can be safely cast without loss of general representation. | [crates/polars-core/src/utils/supertype.rs:1-1]() |
| **Logical Type** | High-level types that share a primitive physical layout in memory (e.g., `Date` is physically stored as an `Int32` number of days since epoch). | [crates/polars-core/src/datatypes/dtype.rs:117-126]() |

Sources: [crates/polars-core/src/datatypes/dtype.rs:92-151](), [crates/polars-core/src/datatypes/field.rs:1-1]()

---

## Internal Abbreviations and Jargon

*   **ALP:** Arena Logical Plan (synonymous with `IR`). [crates/polars-lazy/src/frame/mod.rs:214-214]()
*   **CSE:** Common Subexpression Elimination (an optimization pass that identifies and deduplicates identical sub-expressions or subplans). [crates/polars-lazy/src/frame/mod.rs:193-205]()
*   **FFI:** Foreign Function Interface, used for zero-copy data interchange via the Arrow PyCapsule protocol between Python, Rust, and external libraries. [crates/polars-ffi/src/lib.rs:1-1]()
*   **UDF:** User-Defined Function, allowing custom Python or Rust code to be executed on Series or DataFrames. [crates/polars-plan/src/plans/mod.rs:18-18]()
*   **IDX_DTYPE:** The default integer data type used for internal indexing and grouping (configured as either `UInt32` or `UInt64` depending on compilation features like `bigidx`). [crates/polars-core/src/datatypes/dtype.rs:1-1]()

Sources: [crates/polars-lazy/src/frame/mod.rs:193-205](), [crates/polars-core/src/datatypes/dtype.rs:1-1]()