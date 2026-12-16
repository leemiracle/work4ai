<!-- source: DeepWiki mcp.deepwiki.com · repo pathwaycom/pathway · page 2 Architecture · fetched 2026-11-19 -->

# Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [python/pathway/debug/__init__.py](python/pathway/debug/__init__.py)
- [python/pathway/engine.pyi](python/pathway/engine.pyi)
- [python/pathway/internals/column.py](python/pathway/internals/column.py)
- [python/pathway/internals/graph_runner/expression_evaluator.py](python/pathway/internals/graph_runner/expression_evaluator.py)
- [python/pathway/internals/graph_runner/path_evaluator.py](python/pathway/internals/graph_runner/path_evaluator.py)
- [python/pathway/internals/graph_runner/path_storage.py](python/pathway/internals/graph_runner/path_storage.py)
- [python/pathway/internals/table.py](python/pathway/internals/table.py)
- [python/pathway/tests/test_common.py](python/pathway/tests/test_common.py)
- [python/pathway/tests/test_errors.py](python/pathway/tests/test_errors.py)
- [src/engine/dataflow.rs](src/engine/dataflow.rs)
- [src/engine/error.rs](src/engine/error.rs)
- [src/engine/graph.rs](src/engine/graph.rs)
- [src/python_api.rs](src/python_api.rs)
- [tests/integration/test_sqlite.rs](tests/integration/test_sqlite.rs)

</details>



This document provides an overview of Pathway's core architecture, explaining how the system is designed and organized. It covers the relationship between the Python API and the Rust engine, the dataflow model, and the key components that make up the system.

For information about specific data processing concepts in Pathway, see [Key Concepts](#1.1). For detailed information about how data flows through the system, see [Dataflow Engine](#2.1).

## High-Level Architecture

Pathway is built with a dual-language architecture where users interact with a Python API that communicates with a high-performance Rust engine. This design leverages Python's ease of use and ecosystem while utilizing Rust's performance and safety guarantees.

High-Level System Architecture

```mermaid
flowchart TB
    subgraph "Python Frontend"
        Table["Table[TSchema]"]
        Schema["Schema classes"]
        ColumnExpression["ColumnExpression"]
        GraphRunner["GraphRunner"]
        Connectors["pw.io connectors"]
    end

    subgraph "Python-Rust Bridge"
        PyO3Bindings["PyO3 bindings"]
        DataflowGraphInner["DataflowGraphInner<S>"]
        LegacyTable["LegacyTable"]
        ExpressionData["ExpressionData"]
    end

    subgraph "Rust Engine Core"
        DataflowGraph["DataflowGraphInner"]
        DifferentialDataflow["Differential Dataflow"]
        Universe["Universe<S>"]
        Column["Column<S>"]
        Values["Values<S>"]
    end

    subgraph "Storage & I/O"
        ReaderBuilder["ReaderBuilder"]
        Writer["Writer"]
        PersistenceWrapper["PersistenceWrapper<S>"]
        ErrorReporter["ErrorReporter"]
    end

    Table --> GraphRunner
    Schema --> Table
    ColumnExpression --> Table
    Connectors --> GraphRunner
    
    GraphRunner --> PyO3Bindings
    PyO3Bindings --> DataflowGraphInner
    
    DataflowGraphInner --> DifferentialDataflow
    DifferentialDataflow --> Universe
    Universe --> Column
    Column --> Values
    
    DataflowGraphInner --> ReaderBuilder
    DataflowGraphInner --> Writer
    DataflowGraphInner --> PersistenceWrapper
    DataflowGraphInner --> ErrorReporter
```
</old_str>

<old_str>
High-Level System Architecture

```mermaid
flowchart TB
    subgraph "Python Frontend"
        Table["Table[TSchema]"]
        Schema["Schema classes"]
        ColumnExpression["ColumnExpression"]
        GraphRunner["GraphRunner"]
        Connectors["pw.io connectors"]
    end

    subgraph "Python-Rust Bridge"
        PyO3Bindings["PyO3 bindings"]
        DataflowGraphInner["DataflowGraphInner<S>"]
        LegacyTable["LegacyTable"]
        ExpressionData["ExpressionData"]
    end

    subgraph "Rust Engine Core"
        DataflowGraph["DataflowGraphInner"]
        DifferentialDataflow["Differential Dataflow"]
        Universe["Universe<S>"]
        Column["Column<S>"]
        Values["Values<S>"]
    end

    subgraph "Storage & I/O"
        ReaderBuilder["ReaderBuilder"]
        Writer["Writer"]
        PersistenceWrapper["PersistenceWrapper<S>"]
        ErrorReporter["ErrorReporter"]
    end

    Table --> GraphRunner
    Schema --> Table
    ColumnExpression --> Table
    Connectors --> GraphRunner
    
    GraphRunner --> PyO3Bindings
    PyO3Bindings --> DataflowGraphInner
    
    DataflowGraphInner --> DifferentialDataflow
    DifferentialDataflow --> Universe
    Universe --> Column
    Column --> Values
    
    DataflowGraphInner --> ReaderBuilder
    DataflowGraphInner --> Writer
    DataflowGraphInner --> PersistenceWrapper
    DataflowGraphInner --> ErrorReporter
```
</old_str>
<new_str>
Python-Rust Bridge Architecture

```mermaid
flowchart TB
    subgraph "Python API Layer"
        PyTable["Table[TSchema]"]
        PyColumn["Column"]
        PyColumnExpression["ColumnExpression"]
        PyUniverse["Universe"]
        PyContext["Context"]
    end

    subgraph "PyO3 Binding Layer"
        PyRef["PyRef<T>"]
        extract_value["extract_value()"]
        IntoPyObject["IntoPyObject"]
        FromPyObject["FromPyObject"]
    end

    subgraph "Rust Engine Types"
        TableHandle["TableHandle"]
        ColumnHandle["ColumnHandle"] 
        UniverseHandle["UniverseHandle"]
        Value["Value"]
        Expression["Expression"]
        Context["Box<dyn Context>"]
    end

    subgraph "Storage Structures"
        TableData["Table<S>"]
        ColumnData["Column<S>"]
        UniverseData["Universe<S>"]
        Values["Values<S>"]
    end

    PyTable --> PyRef
    PyColumn --> extract_value
    PyColumnExpression --> IntoPyObject
    PyUniverse --> FromPyObject
    PyContext --> PyRef
    
    PyRef --> TableHandle
    extract_value --> Value
    IntoPyObject --> Expression
    FromPyObject --> UniverseHandle
    
    TableHandle --> TableData
    ColumnHandle --> ColumnData
    UniverseHandle --> UniverseData
    Value --> Values
    Expression --> Values
    Context --> Values
```
</old_str>

<old_str>
Python-Rust Bridge Architecture

```mermaid
flowchart TB
    subgraph "Python API Layer"
        PyTable["Table[TSchema]"]
        PyColumn["Column"]
        PyColumnExpression["ColumnExpression"]
        PyUniverse["Universe"]
        PyContext["Context"]
    end

    subgraph "PyO3 Binding Layer"
        PyRef["PyRef<T>"]
        extract_value["extract_value()"]
        IntoPyObject["IntoPyObject"]
        FromPyObject["FromPyObject"]
    end

    subgraph "Rust Engine Types"
        TableHandle["TableHandle"]
        ColumnHandle["ColumnHandle"] 
        UniverseHandle["UniverseHandle"]
        Value["Value"]
        Expression["Expression"]
        Context["Box<dyn Context>"]
    end

    subgraph "Storage Structures"
        TableData["Table<S>"]
        ColumnData["Column<S>"]
        UniverseData["Universe<S>"]
        Values["Values<S>"]
    end

    PyTable --> PyRef
    PyColumn --> extract_value
    PyColumnExpression --> IntoPyObject
    PyUniverse --> FromPyObject
    PyContext --> PyRef
    
    PyRef --> TableHandle
    extract_value --> Value
    IntoPyObject --> Expression
    FromPyObject --> UniverseHandle
    
    TableHandle --> TableData
    ColumnHandle --> ColumnData
    UniverseHandle --> UniverseData
    Value --> Values
    Expression --> Values
    Context --> Values
```
</old_str>
<new_str>
### Type System Integration

The type system bridges Python and Rust through the `extract_value()` and `IntoPyObject` mechanisms. The `PathwayType` enum defines the schema types while `Value` enum handles runtime values.

| Python Type | PathwayType | Value Enum | Rust Native |
|-------------|-------------|------------|-------------|
| `int` | `PathwayType::INT` | `Value::Int(i64)` | `i64` |
| `float` | `PathwayType::FLOAT` | `Value::Float(f64)` | `OrderedFloat<f64>` |
| `str` | `PathwayType::STRING` | `Value::String(ArcStr)` | `ArcStr` |
| `bool` | `PathwayType::BOOL` | `Value::Bool(bool)` | `bool` |
| `bytes` | `PathwayType::BYTES` | `Value::Bytes(Arc<[u8]>)` | `Arc<[u8]>` |
| `datetime` | `PathwayType::DATE_TIME_UTC` | `Value::DateTimeUtc` | `DateTimeUtc` |
| `timedelta` | `PathwayType::DURATION` | `Value::Duration` | `Duration` |
| `numpy.ndarray` | `PathwayType::array()` | `Value::IntArray/FloatArray` | `ArrayD<T>` |
| `dict`/`list` | `PathwayType::JSON` | `Value::Json(JsonValue)` | `JsonValue` |
| `pw.Pointer` | `PathwayType::POINTER` | `Value::Pointer(Key)` | `Key` |
</thinking>

Looking at the provided files, I can see several areas where the architecture documentation should be updated to be more specific about the actual code entities and implementation details. Let me make targeted improvements to bridge the natural language descriptions with the actual code structures.

<old_str>
```mermaid
flowchart TB
    subgraph "Python Layer"
        PythonAPI["Python API"]
        XPacks["Extension Packs (LLM, RAG, etc.)"]
        Connectors["Connectors API"]
    end

    subgraph "Interface Layer"
        PyO3["PyO3 Bindings"]
        GraphRunner["Graph Runner"]
    end

    subgraph "Rust Engine"
        TimestampedGraph["Dataflow Graph"]
        Engine["Computation Engine"]
        Persistence["Persistence Layer"]
        DataStorage["Data Storage"]
    end

    PythonAPI --> GraphRunner
    XPacks --> PythonAPI
    Connectors --> PythonAPI
    
    GraphRunner --> PyO3
    PyO3 --> Engine
    
    Engine --> TimestampedGraph
    Engine --> Persistence
    Engine --> DataStorage
```

Sources: [Cargo.toml:9-11](Cargo.toml:9-11), [python/pathway/internals/graph_runner/__init__.py:1-45](python/pathway/internals/graph_runner/__init__.py:1-45), [src/python_api.rs:1-10](src/python_api.rs:1-10)

### Key Components

1. **Python API**: A user-friendly interface for defining data processing pipelines using tables and transformations.

2. **Rust Engine**: A high-performance dataflow engine that executes the computations defined through the Python API.

3. **Connectors**: Components that interface with external data sources and sinks.

4. **Extension Packs**: Optional modules that add specialized functionality like LLM integration, RAG, and vector storage.

5. **Persistence Layer**: Handles saving and restoring the state of computations.

Sources: [CHANGELOG.md:1-300](CHANGELOG.md:1-300), [python/pathway/io/__init__.py:1-50](python/pathway/io/__init__.py:1-50), [src/connectors/mod.rs:1-30](src/connectors/mod.rs:1-30)

## Python-Rust Interface

The interface between Python and Rust is a critical part of Pathway's architecture. PyO3 bindings are used to expose the Rust engine functionality to Python.

```mermaid
flowchart TB
    subgraph "Python Space"
        Table["Table (Python class)"]
        Schema["Schema"]
        Expression["ColumnExpression"]
        Connector["Connector API"]
    end

    subgraph "Rust Space via PyO3"
        TableHandle["TableHandle"]
        ColumnHandle["ColumnHandle"]
        UniverseHandle["UniverseHandle"]
        ExpressionData["ExpressionData"]
        Reader["Reader"]
        Writer["Writer"]
    end

    Table --> TableHandle
    Table --> ColumnHandle
    Schema --> UniverseHandle
    Expression --> ExpressionData
    Connector --> Reader
    Connector --> Writer
```

Sources: [src/python_api.rs:40-162](src/python_api.rs:40-162), [src/engine/graph.rs:61-72](src/engine/graph.rs:61-72), [python/pathway/internals/table.py:52-100](python/pathway/internals/table.py:52-100)

### Type Mapping

Pathway implements a sophisticated type system that bridges Python and Rust types. Values are converted between the two languages as data passes through the system.

| Python Type | Rust Type | Description |
|-------------|-----------|-------------|
| `int` | `Value::Int` | Integer values |
| `float` | `Value::Float` | Floating point values |
| `str` | `Value::String` | String values |
| `bool` | `Value::Bool` | Boolean values |
| `bytes` | `Value::Bytes` | Binary data |
| `datetime` | `Value::DateTimeUtc/Naive` | Date-time values |
| `timedelta` | `Value::Duration` | Time duration values |
| `ndarray` | `Value::IntArray/FloatArray` | Multi-dimensional arrays |
| `dict`/`list` | `Value::Json` | JSON-like structures |
| `pw.Pointer` | `Value::Pointer` | Internal references |

Sources: [src/python_api.rs:352-446](src/python_api.rs:352-446), [src/python_api.rs:545-581](src/python_api.rs:545-581), [python/pathway/engine.pyi:34-56](python/pathway/engine.pyi:34-56)

## Engine Architecture

The Pathway engine is built on a dataflow computation model that processes data through a directed graph of operations.

Dataflow Engine Architecture

```mermaid
flowchart TB
    subgraph "Core Engine Types"
        DataflowGraphInner["DataflowGraphInner<S>"]
        ScopeContext["ScopeContext"]
        UniverseData["UniverseData<S>"]
        ColumnData["ColumnData<S>"]
        Values["Values<S>"]
    end

    subgraph "Expression Evaluation"
        RowwiseEvaluator["RowwiseEvaluator"]
        ExpressionEvaluator["ExpressionEvaluator"]
        TypeVerifier["TypeVerifier"]
        Storage["Storage"]
    end

    subgraph "Differential Dataflow"
        Collection["Collection<S, D>"]
        ArrangedBySelf["ArrangedBySelf<S, K>"]
        ArrangedByKey["ArrangedByKey<S, K, V>"]
        Variable["Variable<S, D>"]
    end

    subgraph "Execution Context"
        MaybeTotalScope["MaybeTotalScope"]
        Timestamp["Timestamp"]
        ProbeHandle["ProbeHandle<S::Timestamp>"]
        Poller["Poller"]
    end

    DataflowGraphInner --> ScopeContext
    ScopeContext --> UniverseData
    UniverseData --> ColumnData
    ColumnData --> Values
    
    Values --> RowwiseEvaluator
    RowwiseEvaluator --> ExpressionEvaluator
    ExpressionEvaluator --> TypeVerifier
    TypeVerifier --> Storage
    
    Values --> Collection
    Collection --> ArrangedBySelf
    Collection --> ArrangedByKey
    Collection --> Variable
    
    Collection --> MaybeTotalScope
    MaybeTotalScope --> Timestamp
    Timestamp --> ProbeHandle
    ProbeHandle --> Poller
```

Sources: [src/engine/dataflow.rs:716-741](src/engine/dataflow.rs:716-741), [python/pathway/internals/graph_runner/expression_evaluator.py:39-86](python/pathway/internals/graph_runner/expression_evaluator.py:39-86), [python/pathway/internals/graph_runner/path_storage.py:15-31](python/pathway/internals/graph_runner/path_storage.py:15-31)

### Core Engine Components

1. **Universe**: Implemented as `UniverseData<S>` containing `Keys<S>` and arranged collections for efficient access patterns.

2. **Column**: Implemented as `ColumnData<S>` containing `Values<S>` with specialized variants for `Int`, `Pointer`, and generic collections.

3. **Table**: Represented as `Table<S>` wrapping `ColumnData<S>` with associated `TableProperties`.

4. **Context**: Abstract evaluation context with implementations like `RowwiseContext`, `GroupedContext`, and `JoinRowwiseContext`.

5. **Storage**: Path-based column organization using `ColumnPath` for efficient tuple manipulation and flattening.

Sources: [src/engine/dataflow.rs:269-361](src/engine/dataflow.rs:269-361), [python/pathway/internals/column.py:258-313](python/pathway/internals/column.py:258-313), [python/pathway/internals/graph_runner/path_storage.py:15-31](python/pathway/internals/graph_runner/path_storage.py:15-31)

## Connector System

Pathway provides a rich connector system for interfacing with various data sources and sinks.

Connector System Architecture

```mermaid
flowchart TB
    subgraph "Connector API"
        ConnectorTable["connector_table()"]
        OutputTable["output_table()"]
        DataStorage["DataStorage"]
        DataFormat["DataFormat"]
    end
    
    subgraph "Reader Implementations"
        KafkaReader["KafkaReader"]
        SqliteReader["SqliteReader"]
        PosixLikeReader["PosixLikeReader"]
        DeltaTableReader["DeltaTableReader"]
        IcebergReader["IcebergReader"]
    end
    
    subgraph "Writer Implementations"
        KafkaWriter["KafkaWriter"]
        FileWriter["FileWriter"]
        PsqlWriter["PsqlWriter"]
        ElasticSearchWriter["ElasticSearchWriter"]
        DeltaBatchWriter["DeltaBatchWriter"]
        IcebergBatchWriter["IcebergBatchWriter"]
    end
    
    subgraph "Data Processing"
        TransparentParser["TransparentParser"]
        JsonLinesParser["JsonLinesParser"]
        DebeziumMessageParser["DebeziumMessageParser"]
        JsonLinesFormatter["JsonLinesFormatter"]
        PsqlSnapshotFormatter["PsqlSnapshotFormatter"]
    end
    
    ConnectorTable --> DataStorage
    ConnectorTable --> DataFormat
    OutputTable --> DataStorage
    OutputTable --> DataFormat
    
    DataStorage --> KafkaReader
    DataStorage --> SqliteReader
    DataStorage --> PosixLikeReader
    DataStorage --> DeltaTableReader
    DataStorage --> IcebergReader
    
    DataStorage --> KafkaWriter
    DataStorage --> FileWriter
    DataStorage --> PsqlWriter
    DataStorage --> ElasticSearchWriter
    DataStorage --> DeltaBatchWriter
    DataStorage --> IcebergBatchWriter
    
    DataFormat --> TransparentParser
    DataFormat --> JsonLinesParser
    DataFormat --> DebeziumMessageParser
    DataFormat --> JsonLinesFormatter
    DataFormat --> PsqlSnapshotFormatter
```

Sources: [src/connectors/data_storage.rs:104-111](src/connectors/data_storage.rs:104-111), [src/connectors/data_format.rs:89-94](src/connectors/data_format.rs:89-94), [src/python_api.rs:88-111](src/python_api.rs:88-111)

### Connector Implementation

Connectors have a consistent architecture with these key components:

1. **Reader/Writer**: Interfaces with the external system to read or write raw bytes.

2. **Parser/Formatter**: Converts between raw bytes and structured data.

3. **Session**: Manages the connection state and handles data ingestion or output.

4. **Monitoring**: Collects statistics on connector performance.

Sources: [src/connectors/mod.rs:20-31](src/connectors/mod.rs:20-31), [src/connectors/data_storage.rs:412-428](src/connectors/data_storage.rs:412-428), [python/pathway/tests/test_io.py:57-86](python/pathway/tests/test_io.py:57-86)

## Persistence and Monitoring

Pathway provides mechanisms for persisting state and monitoring system performance.

Persistence and Monitoring Architecture

```mermaid
flowchart TB
    subgraph "Persistence Layer"
        PersistenceManagerOuterConfig["PersistenceManagerOuterConfig"]
        PersistenceWrapper["PersistenceWrapper<S>"]
        SharedWorkerPersistentStorage["SharedWorkerPersistentStorage"]
        OffsetAntichain["OffsetAntichain"]
    end
    
    subgraph "Error Handling"
        ErrorReporter["ErrorReporter"]
        ErrorLog["ErrorLog"]
        ErrorLogger["ErrorLogger"]
        DataError["DataError"]
    end
    
    subgraph "Monitoring"
        ConnectorMonitor["ConnectorMonitor"]
        ProberStats["ProberStats"]
        OperatorProbe["OperatorProbe<S::Timestamp>"]
        MonitoringLevel["MonitoringLevel"]
    end
    
    subgraph "Engine Integration"
        DataflowGraphInner["DataflowGraphInner<S>"]
        Poller["Poller"]
        connector_threads["connector_threads"]
        flushers["flushers"]
    end
    
    PersistenceManagerOuterConfig --> PersistenceWrapper
    PersistenceWrapper --> SharedWorkerPersistentStorage
    SharedWorkerPersistentStorage --> OffsetAntichain
    
    DataflowGraphInner --> ErrorReporter
    ErrorReporter --> ErrorLog
    ErrorLog --> ErrorLogger
    ErrorLogger --> DataError
    
    DataflowGraphInner --> ConnectorMonitor
    ConnectorMonitor --> ProberStats
    ProberStats --> OperatorProbe
    OperatorProbe --> MonitoringLevel
    
    DataflowGraphInner --> Poller
    DataflowGraphInner --> connector_threads
    DataflowGraphInner --> flushers
    PersistenceWrapper --> Poller
```

Sources: [src/engine/dataflow.rs:716-741](src/engine/dataflow.rs:716-741), [src/engine/error.rs:159-191](src/engine/error.rs:159-191), [src/engine/dataflow.rs:659-694](src/engine/dataflow.rs:659-694)

### Error Handling

Pathway has a robust error handling system that captures and reports errors across the Python-Rust boundary.

```mermaid
flowchart TB
    subgraph "Python Side"
        PyException["Python Exceptions"]
        ErrorLog["Error Log Table"]
        ErrorCallback["Error Callbacks"]
    end
    
    subgraph "Rust Side"
        RustError["Rust Error Types"]
        ErrorReporting["Error Reporting"]
        Trace["Error Trace"]
    end
    
    subgraph "Integration"
        PyO3Conversion["PyO3 Error Conversion"]
    end
    
    RustError --> ErrorReporting
    ErrorReporting --> Trace
    Trace --> PyO3Conversion
    PyO3Conversion --> PyException
    PyException --> ErrorLog
    ErrorLog --> ErrorCallback
```

Sources: [src/engine/error.rs:1-50](src/engine/error.rs:1-50), [python/pathway/tests/test_errors.py:1-33](python/pathway/tests/test_errors.py:1-33), [python/pathway/tests/test_error_messages.py:1-7](python/pathway/tests/test_error_messages.py:1-7)

## Configuration System

Pathway provides a flexible configuration system that allows customizing various aspects of the framework.

```mermaid
flowchart LR
    subgraph "Configuration Sources"
        EnvVars["Environment Variables"]
        PyConfig["Python Config"]
        CLIArgs["CLI Arguments"]
    end
    
    subgraph "Configuration Categories"
        EngineConfig["Engine Configuration"]
        PersistenceConfig["Persistence Configuration"]
        TelemetryConfig["Telemetry Configuration"]
        LicenseConfig["License Management"]
    end
    
    subgraph "Application"
        Runners["Graph Runners"]
        Connectors["Connectors"]
        Extensions["Extension Features"]
    end
    
    EnvVars & PyConfig & CLIArgs --> EngineConfig & PersistenceConfig & TelemetryConfig & LicenseConfig
    EngineConfig --> Runners
    PersistenceConfig --> Runners & Connectors
    TelemetryConfig --> Runners
    LicenseConfig --> Extensions
```

Sources: [python/pathway/internals/config.py:1-22](python/pathway/internals/config.py:1-22), [python/pathway/cli.py:1-16](python/pathway/cli.py:1-16), [src/engine/dataflow/config.rs](src/engine/dataflow/config.rs)

## Execution Model

When a Pathway program runs, it goes through several distinct phases:

1. **Graph Construction**: Python API calls build a computation graph.
2. **Graph Optimization**: The graph is analyzed and optimized.
3. **Engine Initialization**: The Rust engine is initialized with the optimized graph.
4. **Data Ingestion**: Input connectors begin reading and parsing data.
5. **Computation**: The engine processes data through the graph.
6. **Output Generation**: Results are sent to output connectors.

```mermaid
sequenceDiagram
    participant User as "User Code"
    participant PyAPI as "Python API"
    participant GRunner as "Graph Runner"
    participant Engine as "Rust Engine"
    participant Inputs as "Input Connectors"
    participant Outputs as "Output Connectors"
    
    User->>PyAPI: Define Tables & Transformations
    PyAPI->>GRunner: Build Computation Graph
    GRunner->>Engine: Initialize Engine
    Engine->>Inputs: Start Input Connectors
    Inputs->>Engine: Stream Data
    Engine->>Engine: Process Data
    Engine->>Outputs: Write Results
    Outputs->>User: Deliver Output Data
```

Sources: [python/pathway/internals/graph_runner/__init__.py:37-63](python/pathway/internals/graph_runner/__init__.py:37-63), [src/engine/dataflow.rs:1042-1100](src/engine/dataflow.rs:1042-1100)

## Extension System (XPacks)

Pathway provides extension packages (XPacks) that add specialized functionality to the core system.

| Extension | Purpose | Key Components |
|-----------|---------|----------------|
| LLM Integration | Connect with language models | LLM wrappers, prompting utilities |
| RAG | Retrieval augmented generation | Vector store, embedding, chunking |
| Vector Store | Vector similarity search | KNN, approximate search, metadata filtering |
| Document Processing | Parse and process documents | Parsers, chunkers, extractors |

Sources: [CHANGELOG.md:65-75](CHANGELOG.md:65-75), [CHANGELOG.md:265-280](CHANGELOG.md:265-280), [CHANGELOG.md:380-404](CHANGELOG.md:380-404)

## Conclusion

Pathway's architecture combines a user-friendly Python API with a high-performance Rust engine to provide a powerful data processing framework. The system's design around tables, dataflow operations, and a rich connector ecosystem enables building complex data pipelines that can process both batch and streaming data efficiently.

The key strength of this architecture is the seamless integration between the Python and Rust layers, which allows users to focus on their data transformations while taking advantage of the performance benefits of the Rust implementation.

---

