<!-- source: DeepWiki mcp.deepwiki.com · repo duckdb/duckdb · page 5 Type System and Data Structures · fetched 2026-11-19 -->

# Type System and Data Structures

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/common/operator/cast_operators.cpp](src/common/operator/cast_operators.cpp)
- [src/common/types.cpp](src/common/types.cpp)
- [src/common/types/date.cpp](src/common/types/date.cpp)
- [src/common/types/time.cpp](src/common/types/time.cpp)
- [src/common/types/timestamp.cpp](src/common/types/timestamp.cpp)
- [src/common/types/value.cpp](src/common/types/value.cpp)
- [src/common/vector_operations/vector_cast.cpp](src/common/vector_operations/vector_cast.cpp)
- [src/include/duckdb/common/operator/cast_operators.hpp](src/include/duckdb/common/operator/cast_operators.hpp)
- [src/include/duckdb/common/types.hpp](src/include/duckdb/common/types.hpp)
- [src/include/duckdb/common/types/date.hpp](src/include/duckdb/common/types/date.hpp)
- [src/include/duckdb/common/types/time.hpp](src/include/duckdb/common/types/time.hpp)
- [src/include/duckdb/common/types/timestamp.hpp](src/include/duckdb/common/types/timestamp.hpp)
- [src/include/duckdb/common/types/value.hpp](src/include/duckdb/common/types/value.hpp)
- [src/include/duckdb/storage/serialization/types.json](src/include/duckdb/storage/serialization/types.json)
- [src/storage/serialization/serialize_types.cpp](src/storage/serialization/serialize_types.cpp)
- [test/common/test_cast.cpp](test/common/test_cast.cpp)
- [test/sql/types/timestamp/test_infinite_time.test](test/sql/types/timestamp/test_infinite_time.test)

</details>



## Purpose and scope

This page introduces DuckDB’s type system and the data structures used to represent values and organize columnar processing. It is a parent-page overview; detailed behavior is covered in the child pages below. The code distinguishes SQL-facing `LogicalTypeId` values from in-memory `PhysicalType` representations, and maps logical types to physical types in `TryGetBuiltinPhysicalType` and `TryGetPhysicalType` [src/include/duckdb/common/types.hpp:71-75](), [src/include/duckdb/common/types.hpp:197-239](), [src/common/types.cpp:41-185]().

| Topic | Role in the broader system | Details |
|---|---|---|
| Logical and physical types | Describe SQL types and their underlying representations | [Type System](#5.1) |
| Vectors and chunks | Organize values for columnar processing | [Vector and DataChunk](#5.2) |
| Nested types | Represent recursive and composite values | [Nested Type Storage](#5.3) |
| Casting | Convert values between types | [Casting Engine](#5.4) |
| Variant and geometry | Cover specialized semi-structured and spatial types | [Variant and Geometry Types](#5.5) |
| Data collections | Provide intermediate row- and column-oriented formats | [Row and Column Data Collections](#5.6) |

**Sources:** [src/include/duckdb/common/types.hpp:71-75](), [src/include/duckdb/common/types.hpp:197-239](), [src/common/types.cpp:41-185]()

## Type System Overview

DuckDB’s logical type identifiers express SQL-level types, while `PhysicalType` describes representations such as `INT32`, `INT64`, `VARCHAR`, `STRUCT`, and `LIST`. Some logical types require additional type information: for example, the physical representation of `DECIMAL` depends on its width, and the representation of `ENUM` depends on its dictionary size [src/include/duckdb/common/types.hpp:74-191](), [src/common/types.cpp:152-185]().

**Natural-language concept to code entities: logical-to-physical type mapping**

```mermaid
flowchart LR
    SQL["SQL type"]
    Logical["LogicalTypeId"]
    Info["LogicalTypeInfo"]
    Mapping["TryGetPhysicalType"]
    Physical["PhysicalType"]
    Storage["In-memory representation"]

    SQL --> Logical
    Logical --> Info
    Logical --> Mapping
    Info --> Mapping
    Mapping --> Physical
    Physical --> Storage
```

*Figure 1: SQL type concepts connect to `LogicalTypeId`, optional `LogicalTypeInfo`, and the physical type selected by `TryGetPhysicalType`.*

**Sources:** [src/include/duckdb/common/types.hpp:74-75](), [src/include/duckdb/common/types.hpp:197-239](), [src/common/types.cpp:41-185]()

### Logical and Physical Types

`LogicalTypeId` includes scalar types, temporal types, and composite types. The physical mapping groups multiple logical types onto common representations—for example, date and integer types map to `INT32`, while several timestamp types map to `INT64`; `STRUCT`-like types map to `STRUCT`, and list-like types map to `LIST` [src/include/duckdb/common/types.hpp:197-239](), [src/common/types.cpp:41-149](). For details on the type hierarchy, `LogicalTypeInfo`, temporal values such as `date_t` and `timestamp_t`, and type-specific representations, see [Type System](#5.1).

**Sources:** [src/include/duckdb/common/types.hpp:197-239](), [src/common/types.cpp:41-149]()

## Core Data Structures

`Value` is the API-level representation of a single typed value. The `Value` interface exposes its `LogicalType`, null state, and constructors for scalar values; its implementation also stores strings and nested values using auxiliary value information [src/include/duckdb/common/types/value.hpp:34-49](), [src/common/types/value.cpp:49-50](), [src/common/types/value.cpp:107-129](), [src/common/types/value.cpp:134-187]().

Vectors and `DataChunk`s form the columnar-processing layer described by this page’s scope. Their detailed organization and execution behavior belong in the [Vector and DataChunk](#5.2) child page.

**Natural-language concept to code entities: typed values and columnar processing**

```mermaid
flowchart TB
    SQLValue["Typed value"]
    Value["Value"]
    Logical["LogicalType"]
    Column["Columnar processing"]
    Vector["Vector"]
    Chunk["DataChunk"]

    SQLValue --> Value
    Value --> Logical
    Column --> Vector
    Vector --> Chunk
```

*Figure 2: `Value` represents an individual typed value; `Vector` and `DataChunk` are the named entities to explore for columnar processing.*

**Sources:** [src/include/duckdb/common/types/value.hpp:34-49](), [src/common/types/value.cpp:134-187]()

### Value, Vector, and DataChunk

`Value` holds one value together with its type and null state [src/include/duckdb/common/types/value.hpp:34-49](). `Vector` and `DataChunk` are the central named concepts for columnar execution; consult [Vector and DataChunk](#5.2) for their organization, encodings, memory management, and processing details.

**Sources:** [src/include/duckdb/common/types/value.hpp:34-49]()

## Nested Types and Casting

### Nested Type Storage

The logical-to-physical mapping identifies `STRUCT`, `TUPLE`, `UNION`, and `VARIANT` with the `STRUCT` physical type, `LIST` and `MAP` with `LIST`, and `ARRAY` with `ARRAY` [src/common/types.cpp:108-120](). This establishes the relationship between composite SQL types and their underlying representation; the recursive child-vector architecture and storage details are covered in [Nested Type Storage](#5.3).

**Sources:** [src/common/types.cpp:108-120]()

### Casting Engine

`VectorOperations::TryCast` looks up a cast function using the source and result vector types, prepares cast parameters, and invokes the selected cast function. The default cast entry points use this path, while the lower-level `TryCast` interface provides conversion operations that can report whether a conversion succeeded [src/common/vector_operations/vector_cast.cpp:11-31](), [src/include/duckdb/common/operator/cast_operators.hpp:33-45](). For dispatch rules and cast-specific behavior, see [Casting Engine](#5.4).

**Sources:** [src/common/vector_operations/vector_cast.cpp:11-31](), [src/include/duckdb/common/operator/cast_operators.hpp:33-45]()

## Specialized and Intermediate Formats

### Variant and Geometry Types

The built-in mapping associates `VARIANT` with the `STRUCT` physical type and `GEOMETRY` and `GEOGRAPHY` with `VARCHAR` [src/common/types.cpp:95-113](). These mappings are an overview only; see [Variant and Geometry Types](#5.5) for their specialized representations and processing.

**Sources:** [src/common/types.cpp:95-113]()

### Row and Column Data Collections

Intermediate materialization formats are covered separately in [Row and Column Data Collections](#5.6). That child page documents the collection and allocator entities used for row- and column-oriented data handling.

**Sources:** [src/include/duckdb/common/types.hpp:53-66]()

---

