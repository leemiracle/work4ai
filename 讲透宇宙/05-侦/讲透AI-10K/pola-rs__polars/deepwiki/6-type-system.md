<!-- source: DeepWiki mcp.deepwiki.com · repo pola-rs/polars · page 6 Type System · fetched 2026-11-19 -->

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

