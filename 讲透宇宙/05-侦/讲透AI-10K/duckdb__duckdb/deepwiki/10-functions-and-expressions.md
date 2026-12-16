<!-- source: DeepWiki mcp.deepwiki.com · repo duckdb/duckdb · page 10 Functions and Expressions · fetched 2026-11-19 -->

# Functions and Expressions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [benchmark/micro/aggregate/sparse_case_sums.benchmark](benchmark/micro/aggregate/sparse_case_sums.benchmark)
- [extension/core_functions/aggregate/CMakeLists.txt](extension/core_functions/aggregate/CMakeLists.txt)
- [extension/core_functions/aggregate/algebraic/avg.cpp](extension/core_functions/aggregate/algebraic/avg.cpp)
- [extension/core_functions/aggregate/distributive/arg_min_max.cpp](extension/core_functions/aggregate/distributive/arg_min_max.cpp)
- [extension/core_functions/aggregate/distributive/bitagg.cpp](extension/core_functions/aggregate/distributive/bitagg.cpp)
- [extension/core_functions/aggregate/distributive/bool.cpp](extension/core_functions/aggregate/distributive/bool.cpp)
- [extension/core_functions/aggregate/distributive/product.cpp](extension/core_functions/aggregate/distributive/product.cpp)
- [extension/core_functions/aggregate/distributive/sum.cpp](extension/core_functions/aggregate/distributive/sum.cpp)
- [extension/core_functions/include/core_functions/aggregate/sum_helpers.hpp](extension/core_functions/include/core_functions/aggregate/sum_helpers.hpp)
- [src/common/clustered_aggregate.cpp](src/common/clustered_aggregate.cpp)
- [src/function/aggregate/CMakeLists.txt](src/function/aggregate/CMakeLists.txt)
- [src/function/aggregate/distributive/CMakeLists.txt](src/function/aggregate/distributive/CMakeLists.txt)
- [src/function/aggregate/distributive/count.cpp](src/function/aggregate/distributive/count.cpp)
- [src/function/aggregate/distributive/first_last_any.cpp](src/function/aggregate/distributive/first_last_any.cpp)
- [src/function/aggregate/distributive/functions.json](src/function/aggregate/distributive/functions.json)
- [src/function/aggregate/distributive/minmax.cpp](src/function/aggregate/distributive/minmax.cpp)
- [src/function/aggregate/sorted_aggregate_function.cpp](src/function/aggregate/sorted_aggregate_function.cpp)
- [src/function/aggregate_function.cpp](src/function/aggregate_function.cpp)
- [src/function/function.cpp](src/function/function.cpp)
- [src/function/function_binder.cpp](src/function/function_binder.cpp)
- [src/function/scalar/CMakeLists.txt](src/function/scalar/CMakeLists.txt)
- [src/function/scalar/system/aggregate_export.cpp](src/function/scalar/system/aggregate_export.cpp)
- [src/function/scalar_function.cpp](src/function/scalar_function.cpp)
- [src/include/duckdb/common/clustered_aggregate.hpp](src/include/duckdb/common/clustered_aggregate.hpp)
- [src/include/duckdb/common/vector_operations/aggregate_executor.hpp](src/include/duckdb/common/vector_operations/aggregate_executor.hpp)
- [src/include/duckdb/function/aggregate/distributive_function_utils.hpp](src/include/duckdb/function/aggregate/distributive_function_utils.hpp)
- [src/include/duckdb/function/aggregate/distributive_functions.hpp](src/include/duckdb/function/aggregate/distributive_functions.hpp)
- [src/include/duckdb/function/aggregate/minmax_n_helpers.hpp](src/include/duckdb/function/aggregate/minmax_n_helpers.hpp)
- [src/include/duckdb/function/aggregate_function.hpp](src/include/duckdb/function/aggregate_function.hpp)
- [src/include/duckdb/function/aggregate_state.hpp](src/include/duckdb/function/aggregate_state.hpp)
- [src/include/duckdb/function/aggregate_state_layout.hpp](src/include/duckdb/function/aggregate_state_layout.hpp)
- [src/include/duckdb/function/built_in_functions.hpp](src/include/duckdb/function/built_in_functions.hpp)
- [src/include/duckdb/function/function.hpp](src/include/duckdb/function/function.hpp)
- [src/include/duckdb/function/function_binder.hpp](src/include/duckdb/function/function_binder.hpp)
- [src/include/duckdb/function/function_serialization.hpp](src/include/duckdb/function/function_serialization.hpp)
- [src/include/duckdb/function/scalar_function.hpp](src/include/duckdb/function/scalar_function.hpp)
- [src/planner/binder/statement/bind_pragma.cpp](src/planner/binder/statement/bind_pragma.cpp)
- [test/issues/general/test_21431.test](test/issues/general/test_21431.test)
- [test/sql/aggregate/aggregates/arg_min_max_nulls_last_all_types.test_slow](test/sql/aggregate/aggregates/arg_min_max_nulls_last_all_types.test_slow)
- [test/sql/aggregate/aggregates/test_decimal_aggregate_named_argument.test](test/sql/aggregate/aggregates/test_decimal_aggregate_named_argument.test)
- [test/sql/aggregate/aggregates/test_sum_fastpath.test](test/sql/aggregate/aggregates/test_sum_fastpath.test)
- [test/sql/aggregate/sparse_clustered_aggregation.test](test/sql/aggregate/sparse_clustered_aggregation.test)
- [test/sql/aggregate/sparse_clustered_aggregation.test_slow](test/sql/aggregate/sparse_clustered_aggregation.test_slow)
- [test/sql/optimizer/sum_aggregate_stats_propagation.test](test/sql/optimizer/sum_aggregate_stats_propagation.test)
- [test/sql/types/bit/bit_sort_key_order.test](test/sql/types/bit/bit_sort_key_order.test)
- [test/sql/types/decimal/wide_decimal_aggregates.test](test/sql/types/decimal/wide_decimal_aggregates.test)
- [test/sql/types/decimal/wide_decimal_long_arithmetic.test](test/sql/types/decimal/wide_decimal_long_arithmetic.test)

</details>



## Purpose and scope

DuckDB’s function system connects SQL calls to typed function definitions and bound expressions. Function kinds include scalar, aggregate, table, and window functions; macros are another function family. This page introduces how these families fit together and how calls are bound. For implementation details, see [Function Framework](#10.1); for selected built-in scalar families, see [String, Date, and Core Scalar Functions](#10.2). [src/include/duckdb/function/function.hpp:32-45]()

Sources: [src/include/duckdb/function/function.hpp:32-45]()

---

## 10.1 Function System Architecture and Taxonomy

Function definitions share common concepts such as names, properties, and function data, while different function kinds have their own execution interfaces. Scalar functions evaluate expressions, aggregate functions maintain state across input rows, and table functions produce rows for a query. Window functions apply function behavior over a window partition or frame; macros provide an expression-level function family. [src/include/duckdb/function/function.hpp:32-45](), [src/include/duckdb/function/function.hpp:77-110](), [src/include/duckdb/function/scalar_function.hpp:154-163](), [src/include/duckdb/function/aggregate_function.hpp:90-120]()

The declarations below associate familiar function categories with code entities that are useful starting points for navigating the implementation. The shared header declares function families and sets; specialized headers expose interfaces such as scalar callbacks and aggregate state operations. [src/include/duckdb/function/function.hpp:32-45](), [src/include/duckdb/function/scalar_function.hpp:154-163](), [src/include/duckdb/function/aggregate_function.hpp:90-120]()

**Function families and code entities**

```mermaid
graph TD
    Calls["SQL function calls"] --> Scalar["ScalarFunction"]
    Calls --> Aggregate["AggregateFunction"]
    Calls --> Table["TableFunction"]
    Calls --> Window["WindowFunction"]
    Calls --> Macro["Macro functions"]

    Scalar --> ScalarHeader["scalar_function.hpp"]
    Aggregate --> AggregateHeader["aggregate_function.hpp"]
    Table --> SharedHeader["function.hpp"]
    Window --> SharedHeader
    Macro --> SharedHeader

    Scalar --> ScalarSet["ScalarFunctionSet"]
    Aggregate --> AggregateSet["AggregateFunctionSet"]
    Table --> TableSet["TableFunctionSet"]
    Window --> WindowSet["WindowFunctionSet"]
```

Sources: [src/include/duckdb/function/function.hpp:32-45](), [src/include/duckdb/function/scalar_function.hpp:154-163](), [src/include/duckdb/function/aggregate_function.hpp:90-120]()

---

## 10.2 Function Binding and Overload Resolution

`FunctionBinder` receives argument types and distinguishes positional from named arguments. It uses implicit-cast rules and template type inference as part of matching a call to a function signature. This binding stage connects parsed calls to typed function implementations; its details and overload-resolution behavior are covered in [Function Framework](#10.1). [src/function/function_binder.cpp:39-62](), [src/function/function_binder.cpp:102-125](), [src/function/function_binder.cpp:127-151]()

**From a call to type matching**

```mermaid
graph TD
    SQLCall["SQL function call"] --> Arguments["FunctionCallArguments"]
    Arguments --> PositionalNamed["Positional and named argument types"]
    PositionalNamed --> Binder["FunctionBinder"]
    Binder --> CastCost["ImplicitCastCost"]
    Binder --> Templates["InferTemplateType"]
    CastCost --> Match["Candidate signature matching"]
    Templates --> Match
    Match --> Bound["Bound function expression"]
```

Sources: [src/function/function_binder.cpp:39-62](), [src/function/function_binder.cpp:90-125](), [src/function/function_binder.cpp:127-151]()

---

## 10.3 Function Serialization and Function Families

`FunctionSerializer` records a function’s arguments and qualified name, and can invoke serialization callbacks for function-specific data. It also handles named arguments for supported function types. This serialization support complements binding: a call is matched and bound for execution, while serialization preserves function identity and relevant invocation data. [src/include/duckdb/function/function_serialization.hpp:78-108](), [src/include/duckdb/function/function_serialization.hpp:137-154]()

The function families form a shared API surface, but their implementations and catalog or extension registration paths vary. For details on function interfaces, overload resolution, serialization, macros, and `functions.json`-driven registration and code generation, see [Function Framework](#10.1). For examples of string, date/time, sequence, hashing, and core scalar functions, see [String, Date, and Core Scalar Functions](#10.2). [src/include/duckdb/function/function.hpp:32-45]()

**Binding and serialization roles**

```mermaid
graph LR
    Call["Function call"] --> Binder["FunctionBinder"]
    Binder --> BoundCall["Bound function"]
    BoundCall --> Serializer["FunctionSerializer"]
    Binder --> Types["Logical argument types"]
    Serializer --> Name["Qualified function name"]
    Serializer --> Args["Serialized arguments"]
    Serializer --> Data["Callback-serialized function data"]
```

Sources: [src/function/function_binder.cpp:90-125](), [src/include/duckdb/function/function_serialization.hpp:78-108]()

---

