<!-- source: DeepWiki mcp.deepwiki.com · repo pathwaycom/pathway · page 6 Testing and Development · fetched 2026-11-19 -->

# Testing and Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [python/pathway/internals/reducers.py](python/pathway/internals/reducers.py)
- [python/pathway/reducers.py](python/pathway/reducers.py)
- [python/pathway/tests/test_persistence.py](python/pathway/tests/test_persistence.py)
- [python/pathway/tests/test_reducers.py](python/pathway/tests/test_reducers.py)
- [python/pathway/tests/utils.py](python/pathway/tests/utils.py)
- [src/engine/dataflow/persist.rs](src/engine/dataflow/persist.rs)
- [src/engine/reduce.rs](src/engine/reduce.rs)

</details>



This document covers the testing utilities, development workflows, and debugging capabilities available in Pathway. It focuses on the tools and patterns developers use to test data processing pipelines, validate streaming computations, and debug applications built with Pathway.

For information about deployment and configuration management, see [Deployment and Configuration](#7).

## Testing Infrastructure

Pathway provides a comprehensive testing infrastructure designed specifically for streaming data processing and real-time applications. The testing framework handles the unique challenges of testing differential dataflow computations, including time-based operations, stateful transformations, and persistence.

### Core Testing Utilities

The primary testing utilities are located in [`python/pathway/tests/utils.py`](python/pathway/tests/utils.py:1-979). This module provides essential functions for creating test data, running computations, and validating results.

#### Table Creation and Data Generation

The `T()` function serves as the primary utility for creating test tables from markdown or pandas DataFrames:

```python
# Create table from markdown
table = T("""
    colA | colB
    valA | -1
    valA |  1
    valB |  4
""")

# Create table from pandas
table = T(dataframe, format="pandas", id_from=["key_column"])
```

The underlying implementation uses `table_from_markdown()` and `table_from_pandas()` functions from the debug module, providing flexible test data creation with automatic schema inference.

#### Test Execution Framework

The `run_graph_and_validate_result()` function provides a wrapper for executing Pathway computations in test environments:

```mermaid
graph TB
    TestData["Test Data Creation"] --> GraphExecution["Graph Execution"]
    GraphExecution --> ResultValidation["Result Validation"]
    GraphExecution --> SchemaValidation["Schema Validation"]
    
    TestData --> TableFromMarkdown["table_from_markdown()"]
    TestData --> TableFromPandas["table_from_pandas()"]
    TestData --> MockDataSources["Mock Data Sources"]
    
    GraphExecution --> GraphRunner["GraphRunner.run_tables()"]
    GraphExecution --> ApplyDefaults["apply_defaults_for_run_kwargs()"]
    
    ResultValidation --> AssertTableEquality["assert_table_equality()"]
    ResultValidation --> AssertStreamEquality["assert_stream_equality()"]
    ResultValidation --> CustomVerifiers["Custom Verifiers"]
    
    SchemaValidation --> TypeChecking["Type Checking"]
    SchemaValidation --> ColumnValidation["Column Validation"]
```

Sources: [`python/pathway/tests/utils.py:546-603`]()

### Result Validation

Pathway provides multiple assertion functions for validating computation results, each designed for specific testing scenarios.

#### Table Equality Assertions

| Function | Purpose | Use Case |
|----------|---------|----------|
| `assert_table_equality` | Compare tables with exact schema and index matching | Standard table comparisons |
| `assert_table_equality_wo_index` | Compare tables ignoring index order | When row order is not deterministic |
| `assert_table_equality_wo_types` | Compare tables ignoring type differences | When testing type transformations |
| `assert_table_equality_wo_index_types` | Ignore both index and types | Flexible comparisons |

#### Stream Equality Assertions

Stream assertions handle the temporal aspects of streaming computations:

- `assert_stream_equality`: Validates complete stream history including timestamps and diffs
- `assert_stream_equality_wo_index`: Ignores row ordering in stream validation
- `assert_stream_split_into_groups`: Validates time-based grouping behavior

Sources: [`python/pathway/tests/utils.py:619-661`]()

### Advanced Testing Patterns

#### Multi-Process Testing

The `UniquePortDispenser` class manages port allocation for parallel test execution:

```mermaid
graph LR
    TestRunner["Test Runner"] --> PortDispenser["UniquePortDispenser"]
    PortDispenser --> WorkerRanges["Worker Port Ranges"]
    WorkerRanges --> TestProcess1["Test Process 1"]
    WorkerRanges --> TestProcess2["Test Process 2"]
    WorkerRanges --> TestProcessN["Test Process N"]
    
    TestProcess1 --> WebServer1["Web Server :12345"]
    TestProcess2 --> WebServer2["Web Server :13345"]
    TestProcessN --> WebServerN["Web Server :14345"]
```

The dispenser ensures that concurrent tests use distinct ports, preventing conflicts in parallel test execution environments.

Sources: [`python/pathway/tests/utils.py:120-166`]()

#### Asynchronous Testing

For testing asynchronous operations and streaming scenarios, Pathway provides specialized utilities:

- `wait_result_with_checker()`: Polls for expected results with timeout handling
- `ExceptionAwareThread`: Thread wrapper that propagates exceptions for testing
- File-based result checkers like `CsvLinesNumberChecker` and `FileLinesNumberChecker`

Sources: [`python/pathway/tests/utils.py:674-756`]()

## Development Workflows

### Debug Module Integration

The debug module provides essential development utilities for interactive development and testing:

```mermaid
graph TD
    DebugModule["pw.debug Module"] --> TableCreation["Table Creation"]
    DebugModule --> ResultVisualization["Result Visualization"]
    DebugModule --> ComputeAndPrint["compute_and_print()"]
    
    TableCreation --> MarkdownTables["table_from_markdown()"]
    TableCreation --> PandasTables["table_from_pandas()"]
    
    ResultVisualization --> IncludeId["include_id Parameter"]
    ResultVisualization --> UpdateStreams["update_stream Display"]
    
    ComputeAndPrint --> StaticMode["Static Mode Execution"]
    ComputeAndPrint --> ResultFormatting["Result Formatting"]
```

Sources: [`python/pathway/tests/utils.py:30`](), [`python/pathway/debug`]()

### Schema Validation Framework

The testing framework includes comprehensive schema validation to ensure type safety:

```mermaid
graph TB
    SchemaValidation["Schema Validation"] --> TableSchema["Table Schema Check"]
    SchemaValidation --> ColumnSchema["Column Schema Check"]
    SchemaValidation --> Subschema["Subschema Validation"]
    
    TableSchema --> TypeHints["schema.typehints()"]
    ColumnSchema --> SchemaFromColumns["schema_from_columns()"]
    Subschema --> IsSubschema["is_subschema()"]
    
    TypeHints --> RuntimeCheck["Runtime Type Check"]
    SchemaFromColumns --> ColumnValidation["Column Validation"]
    IsSubschema --> CompatibilityCheck["Compatibility Check"]
```

Sources: [`python/pathway/tests/utils.py:547-577`]()

### Test Data Serialization

For complex testing scenarios, Pathway provides a `SerializationTestHelper` class that creates tables with various data types for comprehensive serialization testing:

The helper creates test data covering all supported Pathway types including primitives, arrays, tuples, JSON, and composite types, with optional handling for nullable fields.

Sources: [`python/pathway/tests/utils.py:916-979`]()

## Persistence Testing

### Persistence Test Scenarios

Persistence testing in Pathway covers complex scenarios involving state management, recovery, and multi-process coordination. The persistence tests validate both `PERSISTING` and `OPERATOR_PERSISTING` modes.

```mermaid
graph TD
    PersistenceTest["Persistence Testing"] --> StaticRecovery["Static Recovery Tests"]
    PersistenceTest --> StreamingRecovery["Streaming Recovery Tests"]
    PersistenceTest --> MultiProcess["Multi-Process Tests"]
    
    StaticRecovery --> FileModification["File Modification Scenarios"]
    StaticRecovery --> StateReplay["State Replay Validation"]
    
    StreamingRecovery --> BufferTests["Buffer Operation Tests"]
    StreamingRecovery --> ForgetTests["Forget Operation Tests"]
    
    MultiProcess --> ProcessTermination["Process Termination"]
    MultiProcess --> StateHandoff["State Handoff"]
    MultiProcess --> ConcurrentAccess["Concurrent Access"]
    
    FileModification --> UpsertScenarios["Upsert(X) Commands"]
    FileModification --> DeleteScenarios["Delete(X) Commands"]
```

### Persistence Test Utilities

Key utilities for persistence testing include:

- **Scenario-based testing**: Complex file modification sequences with deterministic validation
- **Multi-mode testing**: Testing both persistence modes with conditional license key requirements
- **Process lifecycle management**: Controlled process termination and restart scenarios
- **State validation helpers**: Functions to verify persistent state correctness across restarts

Sources: [`python/pathway/tests/test_persistence.py:149-278`](), [`python/pathway/tests/test_persistence.py:280-352`]()

### Custom Reducer Testing

The reducer testing framework validates both built-in and custom reducers across various scenarios:

```mermaid
graph LR
    ReducerTesting["Reducer Testing"] --> BuiltinReducers["Built-in Reducers"]
    ReducerTesting --> CustomReducers["Custom Reducers"]
    ReducerTesting --> StatefulReducers["Stateful Reducers"]
    
    BuiltinReducers --> AggregationTests["sum, min, max, count"]
    BuiltinReducers --> ArgumentReducers["argmin, argmax"]
    BuiltinReducers --> CollectionReducers["tuple, sorted_tuple"]
    
    CustomReducers --> UDFReducers["udf_reducer()"]
    CustomReducers --> AccumulatorPattern["BaseCustomAccumulator"]
    
    StatefulReducers --> StatefulSingle["stateful_single()"]
    StatefulReducers --> StatefulMany["stateful_many()"]
```

Custom reducer testing covers:
- Accumulator-based reducers with optional retraction support
- Stateful reducers for complex aggregation logic
- Order-dependent operations with custom sorting
- Memory efficiency and numerical stability validation

Sources: [`python/pathway/tests/test_reducers.py:21-112`](), [`python/pathway/tests/test_reducers.py:270-331`]()

## Debugging Capabilities

### Error Handling and Diagnostics

Pathway provides comprehensive error handling utilities for development:

- **Exception propagation**: `ExceptionAwareThread` ensures exceptions from background threads are properly surfaced
- **ANSI code removal**: `remove_ansi_escape_codes()` cleans output for testing
- **Warning context management**: `warns_here()` and `deprecated_call_here()` for testing deprecation warnings

### Development Markers and Conditionals

The testing framework includes several pytest markers for conditional test execution:

| Marker | Purpose | Condition |
|--------|---------|-----------|
| `needs_multiprocessing_fork` | Requires fork-based multiprocessing | Linux platform only |
| `only_with_license_key` | Requires valid license | Enterprise features |
| `only_standard_build` | Standard build only | Non-enterprise builds |
| `xfail_on_multiple_threads` | Expected failure on multiple threads | Threading conflicts |

These markers enable selective test execution based on environment capabilities and licensing.

Sources: [`python/pathway/tests/utils.py:37-91`](), [`python/pathway/tests/utils.py:822-867`]()

### Mock Data Sources and Connectors

For testing data connectors and I/O operations, Pathway provides:

- `TestDataSource`: Abstract base class for creating mock data sources
- AWS S3 and MinIO settings helpers for integration testing
- CSV and file-based mock data generation utilities
- Airbyte connection configuration helpers

These utilities enable comprehensive testing of data pipeline components without requiring external dependencies.

Sources: [`python/pathway/tests/utils.py:530-540`](), [`python/pathway/tests/utils.py:784-800`]()

---

