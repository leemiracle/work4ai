<!-- source: DeepWiki mcp.deepwiki.com · repo ClickHouse/ClickHouse · page 5 SQL Functions and Extensions · fetched 2026-11-19 -->

# SQL Functions and Extensions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/reference/functions/regular-functions/other-functions.mdx](docs/reference/functions/regular-functions/other-functions.mdx)
- [src/Analyzer/LambdaNode.cpp](src/Analyzer/LambdaNode.cpp)
- [src/Analyzer/LambdaNode.h](src/Analyzer/LambdaNode.h)
- [src/Columns/ColumnCompressed.cpp](src/Columns/ColumnCompressed.cpp)
- [src/Columns/ColumnCompressed.h](src/Columns/ColumnCompressed.h)
- [src/Columns/ColumnDynamic.cpp](src/Columns/ColumnDynamic.cpp)
- [src/Columns/ColumnFixedString.cpp](src/Columns/ColumnFixedString.cpp)
- [src/Columns/ColumnFixedString.h](src/Columns/ColumnFixedString.h)
- [src/Columns/ColumnLazy.h](src/Columns/ColumnLazy.h)
- [src/Columns/ColumnMap.h](src/Columns/ColumnMap.h)
- [src/Columns/ColumnObject.cpp](src/Columns/ColumnObject.cpp)
- [src/Columns/ColumnObject.h](src/Columns/ColumnObject.h)
- [src/Columns/ColumnQBit.cpp](src/Columns/ColumnQBit.cpp)
- [src/Columns/ColumnQBit.h](src/Columns/ColumnQBit.h)
- [src/Columns/ColumnString.h](src/Columns/ColumnString.h)
- [src/Columns/ColumnTuple.cpp](src/Columns/ColumnTuple.cpp)
- [src/Columns/ColumnTuple.h](src/Columns/ColumnTuple.h)
- [src/Columns/ColumnVariant.cpp](src/Columns/ColumnVariant.cpp)
- [src/Columns/ColumnVariant.h](src/Columns/ColumnVariant.h)
- [src/Core/PlainRanges.cpp](src/Core/PlainRanges.cpp)
- [src/Core/PlainRanges.h](src/Core/PlainRanges.h)
- [src/Core/Range.h](src/Core/Range.h)
- [src/Disks/IStoragePolicy.cpp](src/Disks/IStoragePolicy.cpp)
- [src/Disks/IStoragePolicy.h](src/Disks/IStoragePolicy.h)
- [src/Disks/StoragePolicy.cpp](src/Disks/StoragePolicy.cpp)
- [src/Disks/StoragePolicy.h](src/Disks/StoragePolicy.h)
- [src/Functions/FunctionNaiveBayesClassifier.cpp](src/Functions/FunctionNaiveBayesClassifier.cpp)
- [src/Functions/FunctionsNumericIndexedVector.cpp](src/Functions/FunctionsNumericIndexedVector.cpp)
- [src/Functions/IFunctionAdaptors.h](src/Functions/IFunctionAdaptors.h)
- [src/Functions/TimeSeries/timeSeriesIdToTags.cpp](src/Functions/TimeSeries/timeSeriesIdToTags.cpp)
- [src/Functions/array/arrayIntersect.cpp](src/Functions/array/arrayIntersect.cpp)
- [src/Functions/array/arrayLevenshtein.cpp](src/Functions/array/arrayLevenshtein.cpp)
- [src/Functions/polygonConvexHull.cpp](src/Functions/polygonConvexHull.cpp)
- [src/Interpreters/ConcurrentHashJoin.h](src/Interpreters/ConcurrentHashJoin.h)
- [src/Interpreters/PartLog.cpp](src/Interpreters/PartLog.cpp)
- [src/Interpreters/PartLog.h](src/Interpreters/PartLog.h)
- [src/Interpreters/QueryOracleChecker.h](src/Interpreters/QueryOracleChecker.h)
- [src/Parsers/ASTBackupQuery.h](src/Parsers/ASTBackupQuery.h)
- [src/Parsers/ASTIdentifier.cpp](src/Parsers/ASTIdentifier.cpp)
- [src/Parsers/ASTIdentifier.h](src/Parsers/ASTIdentifier.h)
- [src/Parsers/ASTLiteral.h](src/Parsers/ASTLiteral.h)
- [src/Parsers/ASTSnapshotQuery.cpp](src/Parsers/ASTSnapshotQuery.cpp)
- [src/Parsers/ASTSnapshotQuery.h](src/Parsers/ASTSnapshotQuery.h)
- [src/Parsers/LiteralTokenInfo.h](src/Parsers/LiteralTokenInfo.h)
- [src/Parsers/ParserBackupQuery.cpp](src/Parsers/ParserBackupQuery.cpp)
- [src/Parsers/ParserBackupQuery.h](src/Parsers/ParserBackupQuery.h)
- [src/Parsers/ParserSnapshotQuery.cpp](src/Parsers/ParserSnapshotQuery.cpp)
- [src/Parsers/ParserSnapshotQuery.h](src/Parsers/ParserSnapshotQuery.h)
- [src/Processors/Formats/Impl/ConstantExpressionTemplate.cpp](src/Processors/Formats/Impl/ConstantExpressionTemplate.cpp)
- [src/Server/PostgreSQLHandler.h](src/Server/PostgreSQLHandler.h)
- [src/Storages/MergeTree/RPNBuilder.cpp](src/Storages/MergeTree/RPNBuilder.cpp)
- [src/Storages/MergeTree/RPNBuilder.h](src/Storages/MergeTree/RPNBuilder.h)
- [tests/queries/0_stateless/04119_parser_snapshot_query_ast_format.reference](tests/queries/0_stateless/04119_parser_snapshot_query_ast_format.reference)
- [tests/queries/0_stateless/04119_parser_snapshot_query_ast_format.sql](tests/queries/0_stateless/04119_parser_snapshot_query_ast_format.sql)

</details>



This page presents a high-level overview of the ClickHouse SQL functions ecosystem, data types, compression codecs, and specialized query language extensions. ClickHouse's modular architecture in these domains facilitates efficient execution, easy extensibility, and rich functionality.

For implementation specifics and detailed documentation, refer to the following child pages:  
- [Function System and Documentation](#5.1) — Covers the `IFunction` interface, `FunctionFactory` registration, function documentation metadata, implementations of array/bitmap/string/datetime/conversion/comparison functions, and AI functions with provider integrations.  
- [Data Types and Compression](#5.2) — Documents the complete `DataType` hierarchy, serialization framework, and the wide variety of compression codecs supported via the `CompressionFactory`.  
- [MergeTree Indexes and Statistics](#5.3) — Explains skip indexes including text/full-text, bloom filters, set, minmax, and vector similarity (ANN), column statistics collections, and PREWHERE query optimization.  
- [Workload Scheduling and Resource Management](#5.4) — Details workload schedulers, resource managers, CPU/I/O scheduling, and query resource tracking and cancellation via `ProcessList`.  
- [Query Language Extensions](#5.5) — Covers alternative query languages (KQL, PRQL), PromQL support for TimeSeries storage, WebAssembly UDFs with WasmEdge and WasmTime runtimes, shell-executable UDFs, and WASM SQL parser for browser usage.

---

## Function System Architecture

At the core of ClickHouse's extensible function system lies the `IFunction` interface, modeling stateless SQL functions that support type validation, result type inference, and vectorized execution. These functions are registered and managed globally by the singleton `FunctionFactory` [src/Functions/FunctionFactory.h:20-40]().

This design supports diverse execution methods such as just-in-time (JIT) compilation, constant folding, and runtime adaptation via classes like `FunctionToExecutableFunctionAdaptor` [src/Functions/IFunctionAdaptors.h:10-40](). Aggregate functions with stateful computation are separately registered in `AggregateFunctionFactory` [src/AggregateFunctions/AggregateFunctionFactory.cpp:39-57]().

### Overview Diagram of Function System Entities

```mermaid
graph TD
    subgraph "Function Logic Space"
        IFunction["IFunction"]
        ExecFunc["IExecutableFunction"]
        BaseFunc["IFunctionBase"]
        Adaptors["FunctionToOverloadResolverAdaptor"]
    end

    subgraph "Function Registration & Metadata"
        FuncFactory["FunctionFactory"]
        AggFuncFactory["AggregateFunctionFactory"]
        FuncDoc["FunctionDocumentation"]
    end

    subgraph "Execution Context"
        DataBlock["Block / Columns"]
        Context["Context (Global / Query)"]
    end

    FuncFactory -->|"creates"| IFunction
    AggFuncFactory -->|"creates"| AggFunc["IAggregateFunction"]
    IFunction -->|"provides docs"| FuncDoc
    IFunction -->|"executes on"| DataBlock
    Adaptors -->|"wraps"| IFunction
    Context -->|"passes settings to"| FuncFactory
```

**Key Components:**
- `IFunction`: Interface defining stateless SQL functions supporting validation and vectorized execution [src/Functions/IFunctionAdaptors.h:10-40]().
- `IExecutableFunction`: Interface for executing functions on columnar data; supports preparation and repeated calls [src/Functions/IFunctionAdaptors.h:10-22]().
- `FunctionFactory`: Central registry and factory for all functions, aiding function creation and lookup [src/Functions/FunctionFactory.h:20-40]().
- `AggregateFunctionFactory`: Specialized factory for aggregate functions, including combinators (`-If`, `-Array`, `-Map`).
- `FunctionDocumentation`: Embedded metadata describing syntax, arguments, and usage examples, auto-extracted for documentation generation.

Sources: [src/Functions/IFunctionAdaptors.h:1-128](), [src/Functions/FunctionFactory.h:1-50](), [src/AggregateFunctions/AggregateFunctionFactory.h:61-137](), [src/Common/FunctionDocumentation.h:44-172]()

---

## Data Types and Conversion Framework

ClickHouse offers an extensive and performant type system, ranging from scalars to complex nested and dynamic types. Types are implemented in a hierarchy rooted at `IDataType`, with rich support for numeric, string, temporal, variant, tuple/map, and JSON/object types [src/Functions/FunctionsConversion.h:1-152]().

A concise overview of major type categories:

| Category               | Representative Classes                         | Description                                                      |
|------------------------|-----------------------------------------------|------------------------------------------------------------------|
| Numeric Types          | `DataTypeNumber`, `DataTypeDecimal`           | Efficient integer, floating-point, and decimal types              |
| Date and Time Types    | `DataTypeDateTime`, `DataTypeDateTime64`, `DataTypeDate32` | Various date/time precisions and time zones                       |
| Complex Compound Types | `DataTypeTuple`, `DataTypeMap`, `DataTypeArray` | Nested and collection types supporting arbitrary structures       |
| Dynamic Types          | `DataTypeVariant`, `DataTypeDynamic`           | Support for heterogeneous and semi-structured data                |
| Specialized Types      | `DataTypeIPv4`, `DataTypeUUID`, `DataTypeQBit` | Optimized network and quantum types                               |

Type casting and conversion support is implemented with precision and safety checks. The system supports `accurateCastOrNull` semantics to emit nullable results when conversions fail gracefully, integrating with `FunctionsConversion` [src/Functions/FunctionsConversion.cpp:59-110]().

Sources: [src/Functions/FunctionsConversion.h:1-152](), [src/Functions/FunctionsConversion.cpp:59-110](), [src/Interpreters/convertFieldToType.cpp:60-95]()

---

## Compression Codecs and Framework

ClickHouse employs a flexible compression framework that allows per-column selection of compression codecs, tailored to data characteristics for optimal storage efficiency.

Key codecs include:  
- **LZ4 and ZSTD:** Widely used for fast and balanced compression.  
- **Delta and DoubleDelta:** Optimized for integer sequences exhibiting monotony or small increments.  
- **Gorilla:** Specialized for time-series floating-point values.  
- **ALP, GCD, SZ3:** Advanced codecs for compressing floating-point and numeric patterns by leveraging arithmetic or common divisor techniques.  
- **T64:** A codec targeting integer compression with fast decompression.  

These codecs are integrated within the serialization framework and invoked dynamically by the engine depending on storage settings and column types.

For details, see [Data Types and Compression](#5.2).

Sources: [src/Columns/ColumnCompressed.h:1-50](), [src/Columns/ColumnFixedString.h:1-60]()

---

## Specialized Extensions and Integrations

### WebAssembly User-Defined Functions (Wasm UDFs)

ClickHouse supports SQL user-defined functions implemented as WebAssembly modules. Users provide Wasm binaries through the `CREATE FUNCTION` syntax. The runtime environments `WasmTime` or `WasmEdge` execute these UDFs securely and efficiently [src/Storages/System/StorageSystemFunctions.cpp:10-20]().

#### Wasm UDF System Flow Diagram

```mermaid
graph LR
    subgraph "Source Code Space"
        SrcCode["Rust / C++ Source Files"]
        WasmBin["Compiled .wasm Binary"]
    end

    subgraph "Query & Runtime Space"
        ASTCreateWasm["ASTCreateWasmFunctionQuery"]
        UDFObj["UserDefinedWebAssembly"]
        Runtime["WasmTime / WasmEdge Runtime"]
    end

    SrcCode -->|"compile"| WasmBin
    WasmBin -->|"loaded by"| ASTCreateWasm
    ASTCreateWasm -->|"creates"| UDFObj
    UDFObj -->|"executes in"| Runtime
```

This mechanism enables extending ClickHouse with complex logic in any language that can compile to Wasm, providing flexibility and sandboxing.

For details, see [Query Language Extensions](#5.5).

Sources: [src/Storages/System/StorageSystemFunctions.cpp:10-170]()

---

## Function Documentation and Introspection

The function system automatically produces rich documentation metadata embedded in source code, exposed through the `system.functions` system table. This metadata comprises:  
- Function names and aliases  
- Determinism flags  
- Origins (system, SQL UDF, executable UDF, Wasm UDF)  
- Descriptive information including argument types and examples

This table serves as the central contract for introspection (e.g., CLI `SHOW FUNCTIONS`) and user-facing reference documentation generation [src/Storages/System/StorageSystemFunctions.cpp:130-170]().

### Sample `system.functions` Table Structure

| Column          | Description                                          |
|-----------------|------------------------------------------------------|
| `name`          | Function identifier                                 |
| `deterministic` | Boolean flag if function produces consistent results |
| `origin`        | Category (System, SQLUserDefined, ExecutableUserDefined, WasmUserDefined) |
| `description`   | Human-readable summary or notes                      |

For details, see [Function System and Documentation](#5.1).

Sources: [src/Storages/System/StorageSystemFunctions.cpp:30-170](), [docs/reference/functions/regular-functions/other-functions.mdx:1-50]()

---

## Summary

The SQL Functions and Extensions subsystem of ClickHouse is a carefully engineered infrastructure combining a unified function interface, a rich data type and compression ecosystem, and powerful extensions. These include advanced integration functions, alternative query languages (such as KQL and PRQL), Prometheus query language (PromQL) support for time series, and WebAssembly-based UDFs.

Users and developers looking for in-depth technical details should consult the respective child pages:  
- [Function System and Documentation](#5.1)  
- [Data Types and Compression](#5.2)  
- [MergeTree Indexes and Statistics](#5.3)  
- [Workload Scheduling and Resource Management](#5.4)  
- [Query Language Extensions](#5.5)

---

Sources:  
- [src/Functions/IFunctionAdaptors.h:1-128]()  
- [src/Functions/FunctionFactory.h:1-50]()  
- [src/AggregateFunctions/AggregateFunctionFactory.cpp:39-57]()  
- [src/Common/FunctionDocumentation.h:44-172]()  
- [src/Functions/FunctionsConversion.h:1-152]()  
- [src/Functions/FunctionsConversion.cpp:59-110]()  
- [src/Storages/System/StorageSystemFunctions.cpp:10-170]()  
- [docs/reference/functions/regular-functions/other-functions.mdx:1-50]()

---

