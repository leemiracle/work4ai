# Page: Pathway Overview

# Pathway Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/notebooks/showcases/live-data-jupyter.ipynb](examples/notebooks/showcases/live-data-jupyter.ipynb)
- [examples/notebooks/tutorials/asof_join.ipynb](examples/notebooks/tutorials/asof_join.ipynb)
- [examples/notebooks/tutorials/asynctransformer.ipynb](examples/notebooks/tutorials/asynctransformer.ipynb)
- [examples/notebooks/tutorials/basic_datatypes.ipynb](examples/notebooks/tutorials/basic_datatypes.ipynb)
- [examples/notebooks/tutorials/consistency.ipynb](examples/notebooks/tutorials/consistency.ipynb)
- [examples/notebooks/tutorials/custom_reducers.ipynb](examples/notebooks/tutorials/custom_reducers.ipynb)
- [examples/notebooks/tutorials/from_pandas.ipynb](examples/notebooks/tutorials/from_pandas.ipynb)
- [examples/notebooks/tutorials/fs_connector.ipynb](examples/notebooks/tutorials/fs_connector.ipynb)
- [examples/notebooks/tutorials/gaussian-filtering-python.ipynb](examples/notebooks/tutorials/gaussian-filtering-python.ipynb)
- [examples/notebooks/tutorials/groupby_reduce_manual.ipynb](examples/notebooks/tutorials/groupby_reduce_manual.ipynb)
- [examples/notebooks/tutorials/iterate.ipynb](examples/notebooks/tutorials/iterate.ipynb)
- [examples/notebooks/tutorials/join_manual.ipynb](examples/notebooks/tutorials/join_manual.ipynb)
- [examples/notebooks/tutorials/option-greeks.ipynb](examples/notebooks/tutorials/option-greeks.ipynb)
- [examples/notebooks/tutorials/udf.ipynb](examples/notebooks/tutorials/udf.ipynb)
- [examples/notebooks/tutorials/upsampling.ipynb](examples/notebooks/tutorials/upsampling.ipynb)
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



Pathway is a high-performance real-time data processing framework that unifies streaming and batch processing through a single Python API backed by a Rust engine. It enables developers to write data pipelines that handle both static datasets and live data streams using the same codebase, while providing specialized extensions for AI/ML applications including vector search and retrieval-augmented generation (RAG).

The framework is built on differential dataflow principles, ensuring consistent results and efficient incremental computation. Pathway combines the ease of Python development with the performance of Rust execution, making it suitable for production-scale real-time analytics, signal processing, and AI-powered applications.

## Key Concepts

### Tables and Schemas

The central abstraction in Pathway is the `pw.Table`, which represents a collection of data with a defined schema. Tables can process both static datasets and streaming data using identical operations:

```python
# Define data structure
class InputSchema(pw.Schema):
    user_id: int
    message: str
    timestamp: pw.DateTimeUtc

# Create table from connector
table = pw.io.kafka.read(topic="events", schema=InputSchema)

# Apply transformations  
result = table.filter(table.user_id > 100).select(
    table.user_id,
    processed_message=table.message.str.upper()
)
```

### User-Defined Functions (UDFs)

UDFs allow custom Python logic to be applied to table data with automatic optimization and caching:

```python
@pw.udf
def complex_calculation(value: float) -> float:
    return some_external_library.process(value)

enriched_table = table.select(
    table.value,
    result=complex_calculation(table.value)
)
```

### AsyncTransformer

For advanced asynchronous processing, `AsyncTransformer` operates on entire tables and supports concurrent execution:

```python
class MyAsyncTransformer(pw.AsyncTransformer, output_schema=OutputSchema):
    async def invoke(self, input_value: str) -> dict:
        result = await external_api_call(input_value)
        return {"processed": result}

transformer = MyAsyncTransformer(input_table=source_table)
successful_results = transformer.successful
failed_results = transformer.failed
```

Sources:
- [examples/notebooks/tutorials/udf.ipynb:62-86]()
- [examples/notebooks/tutorials/asynctransformer.ipynb:56-98]()
- [examples/notebooks/tutorials/basic_datatypes.ipynb:93-99]()

## Architecture

### Python Frontend and Rust Engine Integration

```mermaid
graph TD
    subgraph "Python API Layer"
        UserCode["User Python Code"]
        PwTable["pw.Table"]
        PwSchema["pw.Schema"] 
        PwUDF["pw.udf decorators"]
        AsyncTransformer["AsyncTransformer"]
        PwIO["pw.io connectors"]
    end

    subgraph "Python-Rust Bridge"
        PyO3["PyO3 Bindings"]
        PythonAPI["python_api.rs"]
        ValueConversion["extract_value() / into_pyobject()"]
        TypeSystem["PathwayType enum"]
    end

    subgraph "Rust Engine Core"
        DataflowGraph["DataflowGraphInner"]
        DifferentialDataflow["Differential Dataflow"]
        TableHandle["TableHandle"]
        UniverseHandle["UniverseHandle"] 
        ColumnHandle["ColumnHandle"]
        ExpressionEngine["Expression evaluation"]
    end

    subgraph "Execution Runtime"
        GraphRunner["GraphRunner"]
        Workers["Worker threads"]
        Persistence["PersistenceWrapper"]
        Telemetry["TelemetryConfig"]
    end

    UserCode --> PwTable
    UserCode --> PwSchema
    UserCode --> PwUDF  
    UserCode --> AsyncTransformer
    UserCode --> PwIO

    PwTable --> PyO3
    PwSchema --> PyO3
    PwUDF --> PyO3
    AsyncTransformer --> PyO3
    PwIO --> PyO3

    PyO3 --> PythonAPI
    PythonAPI --> ValueConversion
    ValueConversion --> TypeSystem

    TypeSystem --> DataflowGraph
    DataflowGraph --> DifferentialDataflow
    DataflowGraph --> TableHandle
    TableHandle --> UniverseHandle
    TableHandle --> ColumnHandle
    ColumnHandle --> ExpressionEngine

    DataflowGraph --> GraphRunner
    GraphRunner --> Workers
    GraphRunner --> Persistence
    GraphRunner --> Telemetry
```

Sources:
- [src/python_api.rs:152-190]()
- [src/engine/dataflow.rs:103-149]()
- [python/pathway/engine.pyi:28-165]()

### Data Processing Pipeline Architecture  

```mermaid
flowchart LR
    subgraph "Input Connectors"
        KafkaReader["KafkaReader"]
        FileReader["PosixLikeReader"] 
        S3Reader["S3Scanner"]
        DatabaseReader["SqliteReader / PsqlReader"]
        PythonReader["PythonReaderBuilder"]
    end

    subgraph "Data Format Processing"
        CsvParser["CsvTokenizer"]
        JsonParser["JsonLinesParser"] 
        BinaryParser["TransparentParser"]
        DebeziumParser["DebeziumMessageParser"]
    end

    subgraph "Core Table Operations"
        PwTable["pw.Table instances"]
        SelectOp["select()"]
        FilterOp["filter()"] 
        JoinOp["join() / join_left()"]
        GroupByOp["groupby().reduce()"]
        WindowByOp["windowby()"]
        UDFOp["pw.udf functions"]
        AsyncTransformOp["AsyncTransformer.invoke()"]
    end

    subgraph "Output Processing"  
        CsvFormatter["CsvFormatter"]
        JsonFormatter["JsonLinesFormatter"]
        NullFormatter["NullFormatter"]
        BsonFormatter["BsonFormatter"]
    end

    subgraph "Output Connectors"
        KafkaWriter["KafkaWriter"]
        FileWriter["FileWriter"]
        ElasticWriter["ElasticSearchWriter"] 
        DatabaseWriter["PsqlWriter / MongoWriter"]
        PythonWriter["Python ConnectorObserver"]
    end

    KafkaReader --> CsvParser
    FileReader --> JsonParser
    S3Reader --> BinaryParser  
    DatabaseReader --> DebeziumParser
    PythonReader --> CsvParser

    CsvParser --> PwTable
    JsonParser --> PwTable
    BinaryParser --> PwTable
    DebeziumParser --> PwTable

    PwTable --> SelectOp
    PwTable --> FilterOp
    PwTable --> JoinOp
    PwTable --> GroupByOp
    PwTable --> WindowByOp
    PwTable --> UDFOp
    PwTable --> AsyncTransformOp

    SelectOp --> PwTable
    FilterOp --> PwTable
    JoinOp --> PwTable
    GroupByOp --> PwTable
    WindowByOp --> PwTable
    UDFOp --> PwTable
    AsyncTransformOp --> PwTable

    PwTable --> CsvFormatter
    PwTable --> JsonFormatter
    PwTable --> NullFormatter
    PwTable --> BsonFormatter

    CsvFormatter --> KafkaWriter
    JsonFormatter --> FileWriter
    NullFormatter --> ElasticWriter
    BsonFormatter --> DatabaseWriter
    CsvFormatter --> PythonWriter
```

Sources:
- [src/connectors/data_storage.rs:105-111]()
- [src/connectors/data_tokenize.rs:112-113]()
- [src/connectors/data_format.rs:89-94]()
- [python/pathway/internals/table.py:111-127]()

## Data Processing Capabilities

### Core Table Operations

Pathway provides a comprehensive set of table operations that work identically on streaming and static data:

| Operation Category | Methods | Description |
|-------------------|---------|-------------|
| **Selection & Filtering** | `select()`, `filter()`, `with_columns()` | Column selection and row filtering |
| **Joins** | `join()`, `join_left()`, `join_outer()` | Combining tables on matching keys |
| **Aggregation** | `groupby().reduce()`, `windowby()` | Grouping and aggregation operations |
| **Temporal Operations** | `asof_join()`, `interval_join()` | Time-based joins and windows |
| **Advanced Processing** | `UDFs`, `AsyncTransformer` | Custom Python logic integration |

### Streaming vs Static Processing Modes

Tables can operate in two modes controlled by the `mode` parameter in connectors:

```python
# Static mode - processes all data at once
static_table = pw.io.csv.read("data.csv", mode="static")

# Streaming mode - processes data as it arrives  
streaming_table = pw.io.kafka.read(
    topic="events", 
    mode="streaming",
    schema=MySchema
)

# Same operations work on both
result = table.groupby(table.category).reduce(
    category=table.category,
    count=pw.reducers.count()
)
```

### Consistency and Time Handling

Pathway ensures consistency by explicitly reasoning about time. Each output message specifies exactly for which input times it was computed, ensuring deterministic results even with out-of-order data:

```mermaid
graph LR
    subgraph "Input Events"
        Event1["Event @ T1"]
        Event2["Event @ T2"] 
        Event3["Event @ T3"]
        LateEvent["Late Event @ T1.5"]
    end

    subgraph "Pathway Processing"
        TimeManager["Timestamp tracking"]
        Consistency["Consistency guarantees"]
        DifferentialUpdate["Incremental updates"]
    end

    subgraph "Output Results"
        Result1["Result for T1"]
        Result2["Result for T2"]
        UpdatedResult["Updated Result for T1"]
        Result3["Result for T3"]
    end

    Event1 --> TimeManager
    Event2 --> TimeManager  
    Event3 --> TimeManager
    LateEvent --> TimeManager

    TimeManager --> Consistency
    Consistency --> DifferentialUpdate

    DifferentialUpdate --> Result1
    DifferentialUpdate --> Result2
    DifferentialUpdate --> UpdatedResult
    DifferentialUpdate --> Result3
```

Sources:
- [examples/notebooks/tutorials/consistency.ipynb:56-83]()
- [examples/notebooks/tutorials/fs_connector.ipynb:67-68]()
- [python/pathway/internals/table.py:53-72]()

## Data Processing Components

### Advanced Processing Features

#### User-Defined Functions (UDFs)

UDFs enable custom Python logic with automatic optimization:

```python
@pw.udf(deterministic=True, cache_strategy=pw.udfs.DiskCache())
def ml_prediction(features: list[float]) -> float:
    return model.predict([features])[0]

# Applied to streaming data
predictions = sensor_data.select(
    sensor_data.timestamp,
    prediction=ml_prediction(sensor_data.features)
)
```

#### AsyncTransformer for Complex Operations

For operations requiring external API calls or complex async processing:

```python
class ApiEnrichment(pw.AsyncTransformer, output_schema=EnrichedSchema):
    async def invoke(self, user_id: int, message: str) -> dict:
        user_data = await external_api.get_user(user_id)
        sentiment = await nlp_service.analyze(message)
        return {
            "user_id": user_id,
            "message": message, 
            "user_category": user_data.category,
            "sentiment": sentiment.score
        }

transformer = ApiEnrichment(input_table=messages)
enriched_messages = transformer.successful
failed_enrichments = transformer.failed
```

Sources:
- [examples/notebooks/tutorials/udf.ipynb:83-85]()
- [examples/notebooks/tutorials/udf.ipynb:705-708]()
- [examples/notebooks/tutorials/asynctransformer.ipynb:95-98]()

### AI/ML Extensions (xpacks.llm)

Pathway provides comprehensive AI/ML capabilities through the `xpacks.llm` package for building RAG systems and vector-based applications:

#### Document Processing and Vector Storage

```mermaid
graph TD
    subgraph "Document Input"
        RawDocs["Raw Documents"]
        PDFs["PDF files"]
        Images["Image files"] 
        TextFiles["Text files"]
    end

    subgraph "Document Processing Pipeline"
        DoclingParser["DoclingParser"]
        ImageParser["ImageParser"] 
        UnstructuredParser["UnstructuredParser"]
        TextSplitter["Text splitters"]
        OpenAIEmbedder["OpenAIEmbedder"]
        SentenceTransformer["SentenceTransformer"]
    end

    subgraph "Vector Storage & Indexing"
        VectorStoreServer["VectorStoreServer"]
        BruteForceKnn["BruteForceKnn"]
        USearchKnn["USearchKnn"] 
        LshKnn["LshKnn"]
        TantivyBM25["TantivyBM25"]
        HybridIndex["HybridIndex"]
    end

    subgraph "Query Processing"
        UserQuery["User Query"]
        QueryEmbedding["Query embedding"]
        VectorSearch["Vector similarity search"]
        Rerankers["CrossEncoderReranker / LLMReranker"]
        ContextAssembly["Context assembly"]
    end

    subgraph "LLM Integration"
        OpenAIChat["OpenAIChat"]
        LiteLLMChat["LiteLLMChat"] 
        CohereChat["CohereChat"]
        RAGQuestionAnswerer["BaseRAGQuestionAnswerer"]
        AdaptiveRAG["AdaptiveRAGQuestionAnswerer"]
    end

    RawDocs --> DoclingParser
    PDFs --> DoclingParser
    Images --> ImageParser
    TextFiles --> UnstructuredParser

    DoclingParser --> TextSplitter
    ImageParser --> TextSplitter
    UnstructuredParser --> TextSplitter

    TextSplitter --> OpenAIEmbedder
    TextSplitter --> SentenceTransformer

    OpenAIEmbedder --> VectorStoreServer
    SentenceTransformer --> VectorStoreServer

    VectorStoreServer --> BruteForceKnn
    VectorStoreServer --> USearchKnn
    VectorStoreServer --> LshKnn
    VectorStoreServer --> TantivyBM25
    VectorStoreServer --> HybridIndex

    UserQuery --> QueryEmbedding
    QueryEmbedding --> VectorSearch
    BruteForceKnn --> VectorSearch
    USearchKnn --> VectorSearch
    HybridIndex --> VectorSearch

    VectorSearch --> Rerankers
    Rerankers --> ContextAssembly

    ContextAssembly --> RAGQuestionAnswerer
    RAGQuestionAnswerer --> AdaptiveRAG

    RAGQuestionAnswerer --> OpenAIChat
    RAGQuestionAnswerer --> LiteLLMChat
    RAGQuestionAnswerer --> CohereChat
```

#### Real-Time RAG Implementation

```python
# Document processing pipeline
parsed_docs = pw.io.fs.read("documents/", format="binary")
chunks = parsed_docs.select(
    text=DoclingParser(parsed_docs.data)
).flatten(pw.this.text).select(
    chunk=TextSplitter(pw.this.text)
)

# Vector indexing
embeddings = chunks.select(
    chunk=pw.this.chunk,
    vector=OpenAIEmbedder(pw.this.chunk)
)

vector_server = VectorStoreServer(
    embeddings, 
    index_factory=USearchKnn(dimensions=1536)
)

# Question answering
query_table = pw.io.http.read(schema=QuerySchema)
qa_results = BaseRAGQuestionAnswerer(
    llm=OpenAIChat(model="gpt-4"),
    indexer=vector_server,
    search_topk=5
)(query_table)
```

Sources:
- [examples/notebooks/tutorials/asynctransformer.ipynb:56-71]()
- [examples/notebooks/tutorials/udf.ipynb:408-410]()

## Persistence and Monitoring

Pathway includes robust systems for persistence, allowing pipelines to restart after updates or crashes, and telemetry for monitoring performance:

```mermaid
graph TD
    subgraph "Persistence System"
        Config["PersistenceConfig"]
        StorageBackend["Storage Backends"]
        Frontier["Frontier Tracking"]
        Snapshots["Input Snapshots"]
        OpState["Operator State"]
    end

    subgraph "Telemetry System"
        Metrics["OpenTelemetry Metrics"]
        ProcessMetrics["Process Metrics"]
        LatencyMetrics["Latency Metrics"]
        Dashboard["Monitoring Dashboard"]
    end

    Pipeline["Pathway Pipeline"] --> Config
    Config --> StorageBackend
    StorageBackend --> Frontier & Snapshots & OpState
    Frontier & Snapshots & OpState --> Pipeline
    
    Pipeline --> Metrics
    Metrics --> ProcessMetrics & LatencyMetrics
    ProcessMetrics & LatencyMetrics --> Dashboard
```

Sources:
- [src/engine/telemetry.rs:1-76]()
- [src/persistence/config.rs]()

## LLM and Vector Processing Extensions

For LLM applications and RAG systems, Pathway offers extensive capabilities:

```mermaid
graph TD
    subgraph "Document Processing"
        Docs["Documents"]
        Parsers["Document Parsers"]
        Splitters["Text Splitters"]
        Embedders["Embedding Models"]
    end

    subgraph "Vector Storage & Retrieval"
        VectorStore["Vector Store"]
        KNNIndex["KNN Index"]
        HybridIndex["Hybrid Search"]
        BM25Index["Full-Text Index"]
    end

    subgraph "RAG Components"
        Query["User Query"]
        Retrieval["Document Retrieval"]
        ContextAssembly["Context Assembly"]
        LLMService["LLM Integration"]
        Response["Generated Response"]
    end

    Docs --> Parsers --> Splitters --> Embedders --> VectorStore
    VectorStore --> KNNIndex & HybridIndex & BM25Index
    
    Query --> Embedders
    Query & Embedders --> Retrieval
    KNNIndex & HybridIndex & BM25Index --> Retrieval
    Retrieval --> ContextAssembly
    ContextAssembly & Query --> LLMService
    LLMService --> Response
```

Sources:
- [README.md:79-89]()
- [CHANGELOG.md:267-404]()

## Deployment Options

Pathway applications can be deployed in various environments:

| Deployment Method | Description |
|-------------------|-------------|
| **Local Python** | Run directly using `pw.run()` for development and testing |
| **Docker Container** | Use the official Pathway Docker image for containerized deployment |
| **Kubernetes** | Deploy on Kubernetes for cloud-based scaling |
| **Serverless** | Deploy using services like Render for serverless operation |

Sources:
- [README.md:149-246]()
- [.github/workflows/release.yml:1-55]()

Pathway's architecture enables the same code to be used in both development and production environments, handling both batch and streaming workloads with the same codebase.

---

# Page: Key Concepts

# Key Concepts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/notebooks/showcases/live-data-jupyter.ipynb](examples/notebooks/showcases/live-data-jupyter.ipynb)
- [examples/notebooks/tutorials/asof_join.ipynb](examples/notebooks/tutorials/asof_join.ipynb)
- [examples/notebooks/tutorials/asynctransformer.ipynb](examples/notebooks/tutorials/asynctransformer.ipynb)
- [examples/notebooks/tutorials/basic_datatypes.ipynb](examples/notebooks/tutorials/basic_datatypes.ipynb)
- [examples/notebooks/tutorials/consistency.ipynb](examples/notebooks/tutorials/consistency.ipynb)
- [examples/notebooks/tutorials/custom_reducers.ipynb](examples/notebooks/tutorials/custom_reducers.ipynb)
- [examples/notebooks/tutorials/from_pandas.ipynb](examples/notebooks/tutorials/from_pandas.ipynb)
- [examples/notebooks/tutorials/fs_connector.ipynb](examples/notebooks/tutorials/fs_connector.ipynb)
- [examples/notebooks/tutorials/gaussian-filtering-python.ipynb](examples/notebooks/tutorials/gaussian-filtering-python.ipynb)
- [examples/notebooks/tutorials/groupby_reduce_manual.ipynb](examples/notebooks/tutorials/groupby_reduce_manual.ipynb)
- [examples/notebooks/tutorials/iterate.ipynb](examples/notebooks/tutorials/iterate.ipynb)
- [examples/notebooks/tutorials/join_manual.ipynb](examples/notebooks/tutorials/join_manual.ipynb)
- [examples/notebooks/tutorials/option-greeks.ipynb](examples/notebooks/tutorials/option-greeks.ipynb)
- [examples/notebooks/tutorials/udf.ipynb](examples/notebooks/tutorials/udf.ipynb)
- [examples/notebooks/tutorials/upsampling.ipynb](examples/notebooks/tutorials/upsampling.ipynb)
- [python/pathway/internals/datetime_types.py](python/pathway/internals/datetime_types.py)
- [python/pathway/internals/expression.py](python/pathway/internals/expression.py)
- [python/pathway/internals/expression_visitor.py](python/pathway/internals/expression_visitor.py)
- [python/pathway/internals/expressions/date_time.py](python/pathway/internals/expressions/date_time.py)
- [python/pathway/internals/json.py](python/pathway/internals/json.py)
- [python/pathway/tests/expressions/test_datetimes.py](python/pathway/tests/expressions/test_datetimes.py)
- [python/pathway/tests/test_json.py](python/pathway/tests/test_json.py)
- [src/engine/expression.rs](src/engine/expression.rs)
- [src/engine/time.rs](src/engine/time.rs)
- [src/engine/value.rs](src/engine/value.rs)

</details>



This document covers the fundamental concepts required to understand and work with Pathway's data processing framework. It introduces the core abstractions, data model, and architectural principles that underpin Pathway's unified approach to static and streaming data processing.

For information about specific data connectors and I/O operations, see [Data Connectors](#3). For advanced processing capabilities like indexing and time-series operations, see [Advanced Data Processing](#4).

## Core Data Abstractions

### Tables

The `pw.Table` is Pathway's primary data abstraction, representing a collection of rows with typed columns. Tables in Pathway are immutable - operations on tables return new tables rather than modifying existing ones. This functional approach enables Pathway's incremental computation model.

```mermaid
graph TB
    subgraph "Table Operations"
        TABLE["pw.Table"]
        SELECT["table.select()"]
        FILTER["table.filter()"]
        GROUPBY["table.groupby()"]
        JOIN["table.join()"]
        WITH_COLUMNS["table.with_columns()"]
    end
    
    subgraph "Table Sources"
        CSV["pw.io.csv.read()"]
        JSON["pw.io.fs.read()"]
        DEBUG["pw.debug.table_from_markdown()"]
        STREAM["pw.demo.replay_csv()"]
    end
    
    subgraph "Table Outputs"
        COMPUTE["pw.debug.compute_and_print()"]
        WRITE["pw.io.fs.write()"]
        SUBSCRIBE["pw.io.subscribe()"]
    end
    
    CSV --> TABLE
    JSON --> TABLE
    DEBUG --> TABLE
    STREAM --> TABLE
    
    TABLE --> SELECT
    TABLE --> FILTER
    TABLE --> GROUPBY
    TABLE --> JOIN
    TABLE --> WITH_COLUMNS
    
    SELECT --> TABLE
    FILTER --> TABLE
    GROUPBY --> TABLE
    JOIN --> TABLE
    WITH_COLUMNS --> TABLE
    
    TABLE --> COMPUTE
    TABLE --> WRITE
    TABLE --> SUBSCRIBE
```

**Table Creation and Manipulation**

Sources: [examples/notebooks/tutorials/fs_connector.ipynb:113-127](), [examples/notebooks/tutorials/join_manual.ipynb:128-145]()

### Schemas

Schemas define the structure and types of table columns using the `pw.Schema` class. Each schema specifies column names and their corresponding Python types, which Pathway maps to its internal type system.

```mermaid
graph LR
    subgraph "Schema Definition"
        SCHEMA_CLASS["class MySchema(pw.Schema)"]
        COL_DEFS["column_name: type"]
        PYTHON_TYPES["int, str, float, bool, bytes, datetime"]
    end
    
    subgraph "Internal Type System"
        VALUE_TYPES["Value Types in Rust"]
        TYPE_MAPPING["Python → Rust Type Mapping"]
        EXPR_TYPES["Expression Type Inference"]
    end
    
    subgraph "Usage"
        TABLE_CREATION["pw.io.csv.read(schema=MySchema)"]
        TYPE_CHECKING["Column Type Validation"]
        EXPR_EVALUATION["Expression Type Safety"]
    end
    
    SCHEMA_CLASS --> COL_DEFS
    COL_DEFS --> PYTHON_TYPES
    PYTHON_TYPES --> TYPE_MAPPING
    TYPE_MAPPING --> VALUE_TYPES
    VALUE_TYPES --> EXPR_TYPES
    
    SCHEMA_CLASS --> TABLE_CREATION
    TYPE_MAPPING --> TYPE_CHECKING
    EXPR_TYPES --> EXPR_EVALUATION
```

**Schema Examples**

Sources: [examples/notebooks/tutorials/basic_datatypes.ipynb:93-106](), [examples/notebooks/tutorials/fs_connector.ipynb:315-321]()

### Expressions

Expressions represent computations on table columns and are the building blocks of data transformations. The expression system provides type safety and enables Pathway's incremental computation engine.

**Expression Types and Evaluation**

```mermaid
graph TB
    subgraph "Expression Hierarchy"
        COLUMN_EXPR["ColumnExpression"]
        COLUMN_REF["ColumnReference"]
        BINARY_OP["ColumnBinaryOpExpression"]
        UNARY_OP["ColumnUnaryOpExpression"]
        APPLY_EXPR["ApplyExpression"]
        REDUCE_EXPR["ReduceExpression"]
    end
    
    subgraph "Expression Namespaces"
        STR_NS["StringNamespace (pw.this.col.str)"]
        DT_NS["DateTimeNamespace (pw.this.col.dt)"]
        NUM_NS["NumericalNamespace"]
    end
    
    subgraph "Expression Evaluation"
        RUST_ENGINE["Rust Expression Engine"]
        TYPE_INFERENCE["Type Inference"]
        VALUE_COMPUTATION["Value Computation"]
    end
    
    COLUMN_EXPR --> COLUMN_REF
    COLUMN_EXPR --> BINARY_OP
    COLUMN_EXPR --> UNARY_OP
    COLUMN_EXPR --> APPLY_EXPR
    COLUMN_EXPR --> REDUCE_EXPR
    
    COLUMN_REF --> STR_NS
    COLUMN_REF --> DT_NS
    COLUMN_REF --> NUM_NS
    
    COLUMN_EXPR --> TYPE_INFERENCE
    TYPE_INFERENCE --> VALUE_COMPUTATION
    VALUE_COMPUTATION --> RUST_ENGINE
```

Sources: [python/pathway/internals/expression.py:28-59](), [src/engine/expression.rs:26-37](), [python/pathway/internals/expressions/date_time.py:19-29]()

## Data Types and Value System

### Core Value Types

Pathway's type system bridges Python and Rust, providing efficient storage and computation while maintaining Python's ease of use. The core value types are defined in the Rust engine and exposed through Python.

**Value Type Hierarchy**

```mermaid
graph TB
    subgraph "Python Types"
        PY_BOOL["bool"]
        PY_INT["int"]
        PY_FLOAT["float"]
        PY_STR["str"]
        PY_BYTES["bytes"]
        PY_DATETIME["datetime.datetime"]
        PY_TIMEDELTA["datetime.timedelta"]
    end
    
    subgraph "Pathway Internal Types"
        VALUE["Value (Rust enum)"]
        BOOL_VAL["Bool"]
        INT_VAL["Int"]
        FLOAT_VAL["Float"]
        STRING_VAL["String"]
        BYTES_VAL["Bytes"]
        DATETIME_VAL["DateTimeNaive/DateTimeUtc"]
        DURATION_VAL["Duration"]
        JSON_VAL["Json"]
        POINTER_VAL["Pointer"]
        TUPLE_VAL["Tuple"]
        ARRAY_VAL["Array"]
    end
    
    subgraph "Special Types"
        KEY["Key (u128/u64/u32)"]
        NONE_VAL["None"]
        ERROR_VAL["Error"]
    end
    
    PY_BOOL --> BOOL_VAL
    PY_INT --> INT_VAL
    PY_FLOAT --> FLOAT_VAL
    PY_STR --> STRING_VAL
    PY_BYTES --> BYTES_VAL
    PY_DATETIME --> DATETIME_VAL
    PY_TIMEDELTA --> DURATION_VAL
    
    BOOL_VAL --> VALUE
    INT_VAL --> VALUE
    FLOAT_VAL --> VALUE
    STRING_VAL --> VALUE
    BYTES_VAL --> VALUE
    DATETIME_VAL --> VALUE
    DURATION_VAL --> VALUE
    JSON_VAL --> VALUE
    POINTER_VAL --> VALUE
    TUPLE_VAL --> VALUE
    ARRAY_VAL --> VALUE
    
    KEY --> POINTER_VAL
    NONE_VAL --> VALUE
    ERROR_VAL --> VALUE
```

Sources: [src/engine/value.rs:40-78](), [examples/notebooks/tutorials/basic_datatypes.ipynb:93-136](), [src/engine/time.rs:18-55]()

### Key and Identifier System

Pathway uses a sophisticated key system for row identification and data sharding. Keys are generated using hash functions and can be configured for different deployment scenarios.

Sources: [src/engine/value.rs:40-78](), [src/engine/value.rs:43-77]()

## Processing Modes

### Streaming vs Static Processing

Pathway provides a unified API that works identically for both static (batch) and streaming data processing. The processing mode is determined by the data source configuration, not the computation logic.

**Mode Comparison**

```mermaid
graph LR
    subgraph "Static Mode"
        STATIC_SOURCE["pw.io.csv.read(mode='static')"]
        STATIC_COMPUTE["pw.debug.compute_and_print()"]
        BATCH_PROCESSING["Complete Dataset Processing"]
    end
    
    subgraph "Streaming Mode"
        STREAM_SOURCE["pw.demo.replay_csv()"]
        STREAM_RUN["pw.run()"]
        INCREMENTAL["Incremental Updates"]
    end
    
    subgraph "Unified Computation Graph"
        SAME_CODE["Identical Transformation Code"]
        TABLE_OPS["table.select(), .filter(), .join()"]
        EXPR_EVAL["Expression Evaluation"]
    end
    
    STATIC_SOURCE --> SAME_CODE
    STREAM_SOURCE --> SAME_CODE
    SAME_CODE --> TABLE_OPS
    TABLE_OPS --> EXPR_EVAL
    
    EXPR_EVAL --> STATIC_COMPUTE
    EXPR_EVAL --> STREAM_RUN
    
    STATIC_COMPUTE --> BATCH_PROCESSING
    STREAM_RUN --> INCREMENTAL
```

Sources: [examples/notebooks/showcases/live-data-jupyter.ipynb:163-177](), [examples/notebooks/tutorials/consistency.ipynb:56-83]()

### Consistency Model

Pathway ensures strong consistency guarantees in streaming mode by reasoning explicitly about time. Every input message has a timestamp, and outputs specify exactly which input times were used in computation.

Sources: [examples/notebooks/tutorials/consistency.ipynb:56-83](), [examples/notebooks/tutorials/consistency.ipynb:108-264]()

## User-Defined Functions

### UDFs (User-Defined Functions)

UDFs allow custom Python logic to be applied to table columns while maintaining Pathway's type safety and incremental computation benefits.

**UDF Architecture**

```mermaid
graph TB
    subgraph "UDF Definition"
        UDF_DECORATOR["@pw.udf"]
        PYTHON_FUNC["def my_function(arg: type) -> return_type"]
        TYPE_ANNOTATIONS["Type Annotations"]
    end
    
    subgraph "UDF Configuration"
        DETERMINISTIC["deterministic=True/False"]
        CACHE_STRATEGY["cache_strategy=pw.udfs.InMemoryCache()"]
        PROPAGATE_NONE["propagate_none=True/False"]
        RETRY_STRATEGY["retry_strategy"]
    end
    
    subgraph "UDF Execution"
        PYTHON_RUNTIME["Python Function Call"]
        RESULT_CACHING["Result Memoization"]
        TYPE_CONVERSION["Python ↔ Rust Value Conversion"]
    end
    
    UDF_DECORATOR --> PYTHON_FUNC
    PYTHON_FUNC --> TYPE_ANNOTATIONS
    
    UDF_DECORATOR --> DETERMINISTIC
    UDF_DECORATOR --> CACHE_STRATEGY
    UDF_DECORATOR --> PROPAGATE_NONE
    UDF_DECORATOR --> RETRY_STRATEGY
    
    PYTHON_FUNC --> PYTHON_RUNTIME
    DETERMINISTIC --> RESULT_CACHING
    CACHE_STRATEGY --> RESULT_CACHING
    PYTHON_RUNTIME --> TYPE_CONVERSION
```

Sources: [examples/notebooks/tutorials/udf.ipynb:83-86](), [examples/notebooks/tutorials/udf.ipynb:459-499](), [examples/notebooks/tutorials/udf.ipynb:751-758]()

### AsyncTransformers

AsyncTransformers provide more flexibility than UDFs by operating on entire tables asynchronously and supporting multiple output columns.

**AsyncTransformer vs UDF Comparison**

```mermaid
graph TB
    subgraph "UDF Characteristics"
        UDF_ROW["Row-by-Row Processing"]
        UDF_SINGLE["Single Column Output"]
        UDF_SYNC["Synchronous Within Batch"]
        UDF_SIMPLE["Simple Function Decorator"]
    end
    
    subgraph "AsyncTransformer Characteristics"
        ASYNC_TABLE["Table-Level Processing"]
        ASYNC_MULTI["Multiple Column Output"]
        ASYNC_FULL["Fully Asynchronous"]
        ASYNC_CLASS["Class-Based Implementation"]
    end
    
    subgraph "AsyncTransformer Implementation"
        BASE_CLASS["pw.AsyncTransformer"]
        INVOKE_METHOD["async def invoke()"]
        OUTPUT_SCHEMA["output_schema parameter"]
        INSTANCE_PARAM["instance parameter for consistency"]
    end
    
    subgraph "Results"
        SUCCESSFUL["transformer.successful"]
        FAILED["transformer.failed"]
        CONSISTENCY["Configurable Consistency Levels"]
    end
    
    BASE_CLASS --> INVOKE_METHOD
    BASE_CLASS --> OUTPUT_SCHEMA
    BASE_CLASS --> INSTANCE_PARAM
    
    INVOKE_METHOD --> SUCCESSFUL
    INVOKE_METHOD --> FAILED
    INSTANCE_PARAM --> CONSISTENCY
```

Sources: [examples/notebooks/tutorials/asynctransformer.ipynb:95-98](), [examples/notebooks/tutorials/asynctransformer.ipynb:556-557](), [examples/notebooks/tutorials/asynctransformer.ipynb:429-432]()

## Python-Rust Architecture

### Computational Graph and Engine

Pathway builds a computational graph in Python that gets executed by the Rust engine, enabling high-performance incremental computation.

**Architecture Bridge**

```mermaid
graph TB
    subgraph "Python Frontend"
        USER_CODE["User Python Code"]
        PW_TABLE["pw.Table operations"]
        GRAPH_BUILDER["Computational Graph Builder"]
        PYO3_BRIDGE["PyO3 FFI Bridge"]
    end
    
    subgraph "Rust Engine"
        DATAFLOW_GRAPH["DataflowGraphInner"]
        DIFFERENTIAL_DF["Differential Dataflow"]
        EXPRESSION_ENGINE["Expression::eval()"]
        VALUE_SYSTEM["Value enum processing"]
    end
    
    subgraph "Execution Flow"
        GRAPH_CONSTRUCTION["Graph Construction Phase"]
        GRAPH_EXECUTION["Graph Execution Phase"]
        INCREMENTAL_UPDATES["Incremental Update Processing"]
    end
    
    USER_CODE --> PW_TABLE
    PW_TABLE --> GRAPH_BUILDER
    GRAPH_BUILDER --> PYO3_BRIDGE
    PYO3_BRIDGE --> DATAFLOW_GRAPH
    
    DATAFLOW_GRAPH --> DIFFERENTIAL_DF
    DIFFERENTIAL_DF --> EXPRESSION_ENGINE
    EXPRESSION_ENGINE --> VALUE_SYSTEM
    
    GRAPH_BUILDER --> GRAPH_CONSTRUCTION
    DATAFLOW_GRAPH --> GRAPH_EXECUTION
    DIFFERENTIAL_DF --> INCREMENTAL_UPDATES
```

Sources: [python/pathway/internals/expression.py:28-59](), [src/engine/expression.rs:26-37](), [python/pathway/internals/expression_visitor.py:15-29]()

### Type System Integration

The Python-Rust bridge maintains type safety through careful mapping between Python types and Rust's `Value` enum, ensuring efficient computation while preserving Python's usability.

Sources: [src/engine/value.rs:87-200](), [python/pathway/internals/json.py:17-40](), [python/pathway/tests/expressions/test_datetimes.py:24-47]()

---

# Page: Architecture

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

# Page: Dataflow Engine

# Dataflow Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/notebooks/showcases/live-data-jupyter.ipynb](examples/notebooks/showcases/live-data-jupyter.ipynb)
- [examples/notebooks/tutorials/asof_join.ipynb](examples/notebooks/tutorials/asof_join.ipynb)
- [examples/notebooks/tutorials/asynctransformer.ipynb](examples/notebooks/tutorials/asynctransformer.ipynb)
- [examples/notebooks/tutorials/basic_datatypes.ipynb](examples/notebooks/tutorials/basic_datatypes.ipynb)
- [examples/notebooks/tutorials/consistency.ipynb](examples/notebooks/tutorials/consistency.ipynb)
- [examples/notebooks/tutorials/custom_reducers.ipynb](examples/notebooks/tutorials/custom_reducers.ipynb)
- [examples/notebooks/tutorials/from_pandas.ipynb](examples/notebooks/tutorials/from_pandas.ipynb)
- [examples/notebooks/tutorials/fs_connector.ipynb](examples/notebooks/tutorials/fs_connector.ipynb)
- [examples/notebooks/tutorials/gaussian-filtering-python.ipynb](examples/notebooks/tutorials/gaussian-filtering-python.ipynb)
- [examples/notebooks/tutorials/groupby_reduce_manual.ipynb](examples/notebooks/tutorials/groupby_reduce_manual.ipynb)
- [examples/notebooks/tutorials/iterate.ipynb](examples/notebooks/tutorials/iterate.ipynb)
- [examples/notebooks/tutorials/join_manual.ipynb](examples/notebooks/tutorials/join_manual.ipynb)
- [examples/notebooks/tutorials/option-greeks.ipynb](examples/notebooks/tutorials/option-greeks.ipynb)
- [examples/notebooks/tutorials/udf.ipynb](examples/notebooks/tutorials/udf.ipynb)
- [examples/notebooks/tutorials/upsampling.ipynb](examples/notebooks/tutorials/upsampling.ipynb)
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



This document explains Pathway's Rust-based dataflow engine, which implements differential dataflow principles for incremental computation. The engine serves as the core computational backend that processes streaming data transformations and maintains consistency across data updates.

For information about the Python API that interfaces with this engine, see [Architecture](#2). For details about table operations and transformations, see [Table Operations](#2.3).

## Core Architecture

The dataflow engine is implemented in Rust and built on top of the [Timely Dataflow](https://github.com/TimelyDataflow/timely-dataflow) and [Differential Dataflow](https://github.com/TimelyDataflow/differential-dataflow) frameworks. It provides incremental computation capabilities that automatically propagate changes through complex data transformation pipelines.

### Engine Architecture Overview

```mermaid
graph TB
    subgraph "Python Layer"
        PyAPI["Python API"]
        GraphBuilder["Graph Builder"]
        GraphRunner["GraphRunner"]
    end
    
    subgraph "Rust Engine Core"
        DataflowGraph["DataflowGraph"]
        DifferentialEngine["Differential Dataflow Engine"]
        TimelyEngine["Timely Dataflow Engine"]
    end
    
    subgraph "Core Data Structures"
        Collections["Collections"]
        Arrangements["Arrangements"]
        Variables["Variables"]
        Universes["Universes"]
    end
    
    subgraph "Operators"
        MapOps["Map/Filter/Select"]
        JoinOps["Join Operations"]
        ReduceOps["Reduce/GroupBy"]
        WindowOps["Windowing Operations"]
    end
    
    PyAPI --> GraphBuilder
    GraphBuilder --> GraphRunner
    GraphRunner --> DataflowGraph
    DataflowGraph --> DifferentialEngine
    DifferentialEngine --> TimelyEngine
    
    DifferentialEngine --> Collections
    DifferentialEngine --> Arrangements
    DifferentialEngine --> Variables
    DifferentialEngine --> Universes
    
    Collections --> MapOps
    Collections --> JoinOps
    Collections --> ReduceOps
    Collections --> WindowOps
```

Sources: [src/engine/dataflow.rs:1-300](), [src/engine/graph.rs:1-100](), [src/python_api.rs:1-200]()

## Differential Dataflow Concepts

The engine implements differential dataflow, which maintains collections as multisets of `(data, time, difference)` tuples. This enables efficient incremental computation by tracking only changes rather than recomputing entire datasets.

### Core Data Flow Model

```mermaid
graph LR
    subgraph "Input"
        InputData["(Key, Value, Time, Diff)"]
    end
    
    subgraph "Collection Types"
        Keys["Keys<S>"]
        Values["Values<S>"]
        Generic["Collection<S, (Key, Value)>"]
    end
    
    subgraph "Arrangements"
        KeysArranged["ArrangedBySelf<S, Key>"]
        ValuesArranged["ArrangedByKey<S, Key, Value>"]
    end
    
    subgraph "Operations"
        Map["Map Operations"]
        Filter["Filter Operations"]
        Join["Join Operations"]
        Reduce["Reduce Operations"]
    end
    
    InputData --> Keys
    InputData --> Values
    Keys --> Generic
    Values --> Generic
    
    Keys --> KeysArranged
    Values --> ValuesArranged
    
    Generic --> Map
    Generic --> Filter
    KeysArranged --> Join
    ValuesArranged --> Join
    ValuesArranged --> Reduce
```

Sources: [src/engine/dataflow.rs:180-300](), [src/engine/dataflow.rs:360-500]()

## Graph Construction and Execution

The dataflow engine constructs computation graphs that represent the entire data transformation pipeline. The `DataflowGraphInner` manages the execution of these graphs using differential dataflow operators.

### Key Components

- **`DataflowGraphInner`**: Main coordination structure that manages the dataflow computation
- **`Scope`**: Execution context for operations within the dataflow
- **`MaybeTotalScope`**: Wrapper that handles both total and partial order timestamps
- **`GraphRunner`**: Orchestrates graph execution and manages worker threads

```mermaid
graph TD
    subgraph "Graph Execution Flow"
        GraphConstruction["Graph Construction"]
        OperatorCreation["Operator Creation"]
        DataflowExecution["Dataflow Execution"]
        ResultMaterialization["Result Materialization"]
    end
    
    subgraph "Core Types"
        UniverseHandle["UniverseHandle"]
        ColumnHandle["ColumnHandle"]  
        TableHandle["TableHandle"]
        ErrorLogHandle["ErrorLogHandle"]
    end
    
    subgraph "Execution Context"
        ScopedContext["ScopedContext"]
        TimestampHandler["Timestamp Handler"]
        ProgressTracker["Progress Tracker"]
    end
    
    GraphConstruction --> OperatorCreation
    OperatorCreation --> DataflowExecution
    DataflowExecution --> ResultMaterialization
    
    UniverseHandle --> ScopedContext
    ColumnHandle --> ScopedContext
    TableHandle --> ScopedContext
    ErrorLogHandle --> ScopedContext
    
    ScopedContext --> TimestampHandler
    ScopedContext --> ProgressTracker
```

Sources: [src/engine/graph.rs:70-200](), [src/engine/dataflow.rs:500-800]()

## Incremental Computation

The engine supports incremental computation through differential dataflow's change propagation mechanism. When input data changes, only the affected portions of the computation graph are re-executed.

### Change Propagation Model

The differential dataflow model uses three key concepts:

1. **Differences**: Each record has an associated difference (typically +1 for insertion, -1 for deletion)
2. **Timestamps**: Records are associated with logical timestamps that define ordering
3. **Frontiers**: Track progress through the computation to ensure consistency

```mermaid
graph TB
    subgraph "Input Changes"
        Insert["Insert (Diff: +1)"]
        Delete["Delete (Diff: -1)"]
        Update["Update (Delete + Insert)"]
    end
    
    subgraph "Change Processing"
        DiffTracking["Difference Tracking"]
        TimestampOrdering["Timestamp Ordering"]
        FrontierManagement["Frontier Management"]
    end
    
    subgraph "Incremental Updates"
        AffectedOperators["Affected Operators"]
        PropagatedChanges["Propagated Changes"]
        ConsistentResults["Consistent Results"]
    end
    
    Insert --> DiffTracking
    Delete --> DiffTracking
    Update --> DiffTracking
    
    DiffTracking --> TimestampOrdering
    TimestampOrdering --> FrontierManagement
    
    FrontierManagement --> AffectedOperators
    AffectedOperators --> PropagatedChanges
    PropagatedChanges --> ConsistentResults
```

Sources: [src/engine/dataflow.rs:150-180](), [examples/notebooks/tutorials/consistency.ipynb:55-85]()

## Collections and Arrangements

The engine uses specialized data structures to efficiently represent and operate on streaming data:

### Collection Types

- **`Keys<S>`**: Collection of keys only
- **`Values<S>`**: Collection of key-value pairs with optimized representations for specific types
- **`ArrangedBySelf<S, K>`**: Indexed collection arranged by key
- **`ArrangedByKey<S, K, V>`**: Indexed collection arranged by key-value pairs

### Value Type Optimizations

The `Values<S>` enum provides optimized storage for common data types:

```mermaid
graph LR
    subgraph "Values Enum"
        IntValues["Int Collection<S, (Key, i64)>"]
        PointerValues["Pointer Collection<S, (Key, Key)>"]
        GenericValues["Generic Collection<S, (Key, Value)>"]
    end
    
    subgraph "Lazy Conversion"
        IntGeneric["OnceCell<Collection<S, (Key, Value)>>"]
        PointerGeneric["OnceCell<Collection<S, (Key, Value)>>"]
    end
    
    IntValues --> IntGeneric
    PointerValues --> PointerGeneric
    GenericValues --> GenericValues
    
    IntGeneric --> GenericAPI["Generic API Access"]
    PointerGeneric --> GenericAPI
```

Sources: [src/engine/dataflow.rs:195-270](), [src/engine/dataflow.rs:360-450]()

## Operators and Transformations

The dataflow engine implements a rich set of operators for data transformation:

### Core Operator Categories

- **Selection and Projection**: `map`, `select`, `filter`
- **Aggregation**: `reduce`, `groupby` operations with various reducers
- **Joins**: `join`, `join_left`, `join_outer`, temporal joins
- **Windowing**: Time-based and count-based windows
- **Complex Operations**: `flatten`, `concat`, async transformations

### Operator Implementation

Each operator is implemented as a differential dataflow operator that maintains incrementally:

```mermaid
graph TD
    subgraph "Operator Types"
        UnaryOps["Unary Operators"]
        BinaryOps["Binary Operators"] 
        ReduceOps["Reduce Operators"]
        AsyncOps["Async Operators"]
    end
    
    subgraph "Implementation Patterns"
        MapWrapped["MapWrapped"]
        ArrangeWithTypes["ArrangeWithTypes"]
        StatefulReduce["StatefulReduce"]
        AsyncTransformer["AsyncTransformer"]
    end
    
    subgraph "State Management"
        StatefulState["Stateful State"]
        PersistentState["Persistent State"]
        ErrorHandling["Error Handling"]
    end
    
    UnaryOps --> MapWrapped
    BinaryOps --> ArrangeWithTypes
    ReduceOps --> StatefulReduce
    AsyncOps --> AsyncTransformer
    
    StatefulReduce --> StatefulState
    StatefulState --> PersistentState
    AsyncTransformer --> ErrorHandling
```

Sources: [src/engine/dataflow.rs:800-1200](), [src/engine/dataflow/operators/](), [examples/notebooks/tutorials/asynctransformer.ipynb:50-100]()

## Persistence and State Management

The engine supports persistent state management for fault tolerance and recovery:

### Persistence Architecture

- **`PersistenceWrapper`**: Interface for different persistence backends
- **`TimestampBasedPersistenceWrapper`**: Timestamp-aware persistence
- **State Snapshotting**: Periodic snapshots of operator state
- **Recovery Mechanisms**: Restore from snapshots and replay logs

```mermaid
graph TB
    subgraph "Persistence Layers"
        PersistenceInterface["PersistenceWrapper Interface"]
        BackendImplementations["Storage Backends"]
        StateSnapshotting["State Snapshotting"]
    end
    
    subgraph "State Types"
        OperatorState["Operator State"]
        ReducerState["Reducer State"]
        ArrangementState["Arrangement State"]
    end
    
    subgraph "Recovery Process"
        SnapshotRestore["Snapshot Restore"]
        LogReplay["Log Replay"]
        StateReconstruction["State Reconstruction"]
    end
    
    PersistenceInterface --> BackendImplementations
    BackendImplementations --> StateSnapshotting
    
    OperatorState --> PersistenceInterface
    ReducerState --> PersistenceInterface
    ArrangementState --> PersistenceInterface
    
    StateSnapshotting --> SnapshotRestore
    SnapshotRestore --> LogReplay
    LogReplay --> StateReconstruction
```

Sources: [src/engine/dataflow/persist.rs](), [src/engine/dataflow.rs:420-500](), [src/persistence/]()

---

# Page: Schema and Type System

# Schema and Type System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [python/pathway/internals/datetime_types.py](python/pathway/internals/datetime_types.py)
- [python/pathway/internals/expression.py](python/pathway/internals/expression.py)
- [python/pathway/internals/expression_visitor.py](python/pathway/internals/expression_visitor.py)
- [python/pathway/internals/expressions/date_time.py](python/pathway/internals/expressions/date_time.py)
- [python/pathway/internals/json.py](python/pathway/internals/json.py)
- [python/pathway/tests/expressions/test_datetimes.py](python/pathway/tests/expressions/test_datetimes.py)
- [python/pathway/tests/test_json.py](python/pathway/tests/test_json.py)
- [src/engine/expression.rs](src/engine/expression.rs)
- [src/engine/time.rs](src/engine/time.rs)
- [src/engine/value.rs](src/engine/value.rs)

</details>



This document covers Pathway's type system and schema definitions, including the core value types, expression evaluation system, and type conversion mechanisms. This system bridges the Python frontend with the Rust backend, providing a unified type model for data processing operations.

For information about table operations that use these types, see [Table Operations](#2.3). For details about the underlying dataflow engine, see [Dataflow Engine](#2.1).

## Core Value System

Pathway's type system is built around a unified `Value` enum in Rust that represents all possible data values in the system. This enum serves as the fundamental data representation across the Python-Rust boundary.

### Value Types

The core value types are defined in the `Value` enum, supporting both primitive and complex data structures:

```mermaid
graph TB
    subgraph "Primitive Types"
        V1["Value::None"]
        V2["Value::Bool(bool)"]
        V3["Value::Int(i64)"]
        V4["Value::Float(OrderedFloat<f64>)"]
        V5["Value::String(ArcStr)"]
        V6["Value::Bytes(Arc<[u8]>)"]
    end
    
    subgraph "Structured Types"
        V7["Value::Tuple(Arc<[Value]>)"]
        V8["Value::IntArray(Handle<ArrayD<i64>>)"]
        V9["Value::FloatArray(Handle<ArrayD<f64>>)"]
        V10["Value::Json(Handle<JsonValue>)"]
    end
    
    subgraph "Temporal Types"
        V11["Value::DateTimeNaive(DateTimeNaive)"]
        V12["Value::DateTimeUtc(DateTimeUtc)"]
        V13["Value::Duration(Duration)"]
    end
    
    subgraph "System Types"
        V14["Value::Pointer(Key)"]
        V15["Value::PyObjectWrapper(Handle<PyObjectWrapper>)"]
        V16["Value::Error"]
        V17["Value::Pending"]
    end
```

**Sources:** [src/engine/value.rs:206-229]()

### Key Generation and Identity

The `Key` type provides entity identification with configurable size based on compile-time features:

```mermaid
graph LR
    K1["Key(KeyImpl)"] --> K2["KeyImpl"]
    K2 --> K3["u32 (yolo-id32)"]
    K2 --> K4["u64 (yolo-id64)"]
    K2 --> K5["u128 (default)"]
    
    K1 --> K6["for_value()"]
    K1 --> K7["for_values()"]
    K1 --> K8["random()"]
    
    K6 --> K9["Hasher::digest128()"]
    K7 --> K9
```

**Sources:** [src/engine/value.rs:28-78]()

### Type System Hierarchy

The `Type` enum provides static type information for compile-time and runtime type checking:

```mermaid
graph TB
    subgraph "Type System"
        T1["Type::Any"]
        T2["Type::Bool"]
        T3["Type::Int"] 
        T4["Type::Float"]
        T5["Type::String"]
        T6["Type::Bytes"]
        T7["Type::Pointer"]
        T8["Type::Json"]
        T9["Type::DateTimeNaive"]
        T10["Type::DateTimeUtc"]
        T11["Type::Duration"]
        T12["Type::Array(dim, inner_type)"]
        T13["Type::Tuple(element_types)"]
        T14["Type::List(element_type)"]
        T15["Type::Optional(inner_type)"]
        T16["Type::Future(inner_type)"]
        T17["Type::PyObjectWrapper"]
    end
    
    T15 --> T2
    T15 --> T3
    T15 --> T4
    T12 --> T3
    T12 --> T4
    T13 --> T1
    T14 --> T1
```

**Sources:** [src/engine/value.rs:509-528]()

## Expression System

The expression system provides a bridge between Python column operations and Rust value manipulation. Expressions are built in Python and evaluated in the Rust engine.

### Python Expression Hierarchy

```mermaid
graph TB
    subgraph "Base Expression Types"
        E1["ColumnExpression (abstract)"]
        E1 --> E2["ColumnReference"]
        E1 --> E3["ColumnConstExpression"]
        E1 --> E4["ColumnBinaryOpExpression"]
        E1 --> E5["ColumnUnaryOpExpression"]
    end
    
    subgraph "Complex Expressions"
        E1 --> E6["ApplyExpression"]
        E1 --> E7["AsyncApplyExpression"]
        E1 --> E8["ReducerExpression"]
        E1 --> E9["CastExpression"]
        E1 --> E10["ConvertExpression"]
        E1 --> E11["MethodCallExpression"]
    end
    
    subgraph "Conditional & Access"
        E1 --> E12["IfElseExpression"]
        E1 --> E13["GetExpression"]
        E1 --> E14["MakeTupleExpression"]
        E1 --> E15["IsNoneExpression"]
        E1 --> E16["IsNotNoneExpression"]
    end
```

**Sources:** [python/pathway/internals/expression.py:88-118]()

### Rust Expression Evaluation

The Rust engine provides type-specific expression evaluators:

```mermaid
graph LR
    subgraph "Expression Evaluation"
        RE1["Expression enum"]
        RE1 --> RE2["BoolExpression"]
        RE1 --> RE3["IntExpression"] 
        RE1 --> RE4["FloatExpression"]
        RE1 --> RE5["StringExpression"]
        RE1 --> RE6["PointerExpression"]
        RE1 --> RE7["DateTimeNaiveExpression"]
        RE1 --> RE8["DateTimeUtcExpression"]
        RE1 --> RE9["DurationExpression"]
        RE1 --> RE10["AnyExpression"]
    end
    
    RE2 --> RE11["Type-specific operations"]
    RE3 --> RE11
    RE4 --> RE11
```

**Sources:** [src/engine/expression.rs:336-348]()

## Type Conversion and Casting

Pathway provides multiple mechanisms for type conversion between different value types.

### Conversion Methods

The system supports both safe conversions with error handling and unsafe casts:

```mermaid
graph TB
    subgraph "Type Conversion Flow"
        TC1["Python Expression"] --> TC2["ConvertExpression"]
        TC2 --> TC3["Rust Conversion Logic"]
        TC3 --> TC4["Result<Value>"]
        
        TC5["CastExpression"] --> TC6["Direct Type Cast"]
        TC6 --> TC7["Value with New Type"]
    end
    
    subgraph "Conversion Methods"
        CM1["as_int()"] --> CM2["ConvertExpression(INT)"]
        CM3["as_float()"] --> CM4["ConvertExpression(FLOAT)"]
        CM5["as_str()"] --> CM6["ConvertExpression(STR)"]
        CM7["as_bool()"] --> CM8["ConvertExpression(BOOL)"]
    end
```

**Sources:** [python/pathway/internals/expression.py:461-583]()

### JSON Type Conversion

JSON values support dynamic type conversion with runtime type checking:

```mermaid
graph LR
    subgraph "JSON Conversion"
        J1["Json Value"] --> J2["as_int()"]
        J1 --> J3["as_float()"]
        J1 --> J4["as_str()"]
        J1 --> J5["as_bool()"]
        J1 --> J6["as_list()"]
        J1 --> J7["as_dict()"]
        
        J2 --> J8["Runtime Type Check"]
        J3 --> J8
        J4 --> J8
        J5 --> J8
        J6 --> J8
        J7 --> J8
    end
```

**Sources:** [python/pathway/internals/json.py:101-239]()

## DateTime and Duration Types

Pathway provides specialized types for temporal data with timezone-aware and timezone-naive variants.

### DateTime Type System

```mermaid
graph TB
    subgraph "DateTime Types"
        DT1["DateTimeNaive"] --> DT3["timestamp: i64 (nanoseconds)"]
        DT2["DateTimeUtc"] --> DT3
        
        DT4["Duration"] --> DT5["duration: i64 (nanoseconds)"]
    end
    
    subgraph "DateTime Operations"
        DTO1["strptime()"] --> DT1
        DTO1 --> DT2
        DTO2["strftime()"] --> DTO3["String"]
        DTO4["to_utc()"] --> DT2
        DTO5["to_naive()"] --> DT1
    end
    
    subgraph "Extraction Methods"
        EX1["year()"] --> EX6["i64"]
        EX2["month()"] --> EX6
        EX3["day()"] --> EX6
        EX4["hour()"] --> EX6
        EX5["nanosecond()"] --> EX6
    end
```

**Sources:** [src/engine/time.rs:142-585](), [python/pathway/internals/expressions/date_time.py:19-34]()

## Schema Definition and Validation

Schemas define the structure and types of data tables, providing compile-time type checking and runtime validation.

### Schema Components

```mermaid
graph TB
    subgraph "Schema System"
        S1["pw.Schema"] --> S2["Column Definitions"]
        S2 --> S3["column_definition()"]
        S3 --> S4["dtype: Type"]
        S3 --> S5["primary_key: bool"]
        S3 --> S6["default_value: Value"]
    end
    
    subgraph "Type Definitions"
        TD1["pw.column_definition"] --> TD2["DType wrapper"]
        TD2 --> TD3["Python type"] 
        TD2 --> TD4["Pathway type"]
        TD3 --> TD5["int → INT"]
        TD3 --> TD6["str → STR"] 
        TD3 --> TD7["float → FLOAT"]
        TD4 --> TD8["pw.Json → JSON"]
        TD4 --> TD9["pw.DateTimeNaive → DATE_TIME_NAIVE"]
    end
```

**Sources:** [python/pathway/tests/test_json.py:38-45]()

## Type Safety and Error Handling

The type system provides multiple layers of error handling and type safety checks.

### Error Handling Flow

```mermaid
graph LR
    subgraph "Type Error Handling"
        E1["Type Mismatch"] --> E2["DataError::TypeMismatch"]
        E3["Conversion Error"] --> E4["DataError::ValueError"] 
        E5["Parse Error"] --> E6["DataError::ParseError"]
        
        E2 --> E7["DynError"]
        E4 --> E7
        E6 --> E7
        
        E7 --> E8["Value::Error"]
    end
    
    subgraph "Safety Mechanisms"
        S1["Optional Types"] --> S2["Type::Optional(inner)"]
        S3["Runtime Checks"] --> S4["Value::kind()"]
        S5["Compile Checks"] --> S6["Expression typing"]
    end
```

**Sources:** [src/engine/value.rs:244-345]()

This type system provides the foundation for all data operations in Pathway, ensuring type safety while supporting the flexibility needed for real-time data processing across the Python-Rust boundary.

---

# Page: Table Operations

# Table Operations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/notebooks/showcases/fuzzy_join_part1.ipynb](examples/notebooks/showcases/fuzzy_join_part1.ipynb)
- [examples/notebooks/showcases/fuzzy_join_part2.ipynb](examples/notebooks/showcases/fuzzy_join_part2.ipynb)
- [examples/notebooks/showcases/live-data-jupyter.ipynb](examples/notebooks/showcases/live-data-jupyter.ipynb)
- [examples/notebooks/tutorials/asof_join.ipynb](examples/notebooks/tutorials/asof_join.ipynb)
- [examples/notebooks/tutorials/asynctransformer.ipynb](examples/notebooks/tutorials/asynctransformer.ipynb)
- [examples/notebooks/tutorials/basic_datatypes.ipynb](examples/notebooks/tutorials/basic_datatypes.ipynb)
- [examples/notebooks/tutorials/combining-time-series.ipynb](examples/notebooks/tutorials/combining-time-series.ipynb)
- [examples/notebooks/tutorials/consistency.ipynb](examples/notebooks/tutorials/consistency.ipynb)
- [examples/notebooks/tutorials/custom_reducers.ipynb](examples/notebooks/tutorials/custom_reducers.ipynb)
- [examples/notebooks/tutorials/from_pandas.ipynb](examples/notebooks/tutorials/from_pandas.ipynb)
- [examples/notebooks/tutorials/fs_connector.ipynb](examples/notebooks/tutorials/fs_connector.ipynb)
- [examples/notebooks/tutorials/gaussian-filtering-python.ipynb](examples/notebooks/tutorials/gaussian-filtering-python.ipynb)
- [examples/notebooks/tutorials/groupby_reduce_manual.ipynb](examples/notebooks/tutorials/groupby_reduce_manual.ipynb)
- [examples/notebooks/tutorials/indexes.ipynb](examples/notebooks/tutorials/indexes.ipynb)
- [examples/notebooks/tutorials/iterate.ipynb](examples/notebooks/tutorials/iterate.ipynb)
- [examples/notebooks/tutorials/join_manual.ipynb](examples/notebooks/tutorials/join_manual.ipynb)
- [examples/notebooks/tutorials/option-greeks.ipynb](examples/notebooks/tutorials/option-greeks.ipynb)
- [examples/notebooks/tutorials/udf.ipynb](examples/notebooks/tutorials/udf.ipynb)
- [examples/notebooks/tutorials/upsampling.ipynb](examples/notebooks/tutorials/upsampling.ipynb)
- [examples/notebooks/tutorials/windowby_manual.ipynb](examples/notebooks/tutorials/windowby_manual.ipynb)

</details>



This page covers table operations, transformations, joins, and windowing operations in Pathway. Table operations form the core of Pathway's data manipulation capabilities, implemented through the `Table` class and its associated methods. All operations produce new immutable `Table` instances while preserving temporal consistency in streaming contexts.

For information about the schema and type system that underlies tables, see [Schema and Type System](2.2). For advanced data processing techniques like User-Defined Functions and Asynchronous Transformations, see [Advanced Data Processing](4).
</thinking>

## Core Table Architecture

The `Table` class serves as the fundamental data structure in Pathway, representing immutable collections of typed data organized into columns and rows.

```mermaid
flowchart TD
    subgraph "pathway.Table Class Structure"
        Table["Table"] --> Methods["Core Methods"]
        Table --> Schema["Schema"]
        Table --> Universe["Universe"]
        
        Methods --> select["select()"]
        Methods --> with_columns["with_columns()"]
        Methods --> filter["filter()"]
        Methods --> join["join()"]
        Methods --> groupby["groupby()"]
        Methods --> windowby["windowby()"]
        Methods --> reduce["reduce()"]
        
        Schema --> Types["Column Types"]
        Universe --> Scope["Data Scope"]
    end
```

Sources: [examples/notebooks/tutorials/basic_datatypes.ipynb](examples/notebooks/tutorials/basic_datatypes.ipynb), [examples/notebooks/tutorials/join_manual.ipynb](examples/notebooks/tutorials/join_manual.ipynb)

## Core Table Concepts

Tables in Pathway are immutable data structures that organize data into rows and columns. Every table operation produces a new table rather than modifying the existing one. This immutability ensures data consistency, especially in streaming contexts.

```mermaid
graph TD
    subgraph "Table Structure"
        Table["Pathway Table"] --> Columns["Columns (Named)"]
        Table --> Rows["Rows (Identified by pointer)"]
        Table --> Schema["Schema (Column types)"]
        Table --> Universe["Universe (Scope of data)"]
    end
```

Sources: [examples/notebooks/tutorials/basic_datatypes.ipynb], [python/pathway/debug/__init__.py]

## Basic Table Operations

### Table Creation

Tables can be created from various sources including CSV files, JSON, Python data structures, and more.

```mermaid
flowchart LR
    subgraph "Table Creation Methods"
        CSV["CSV Files"] --> TableCreation["Table Creation"]
        JSON["JSON Data"] --> TableCreation
        Pandas["Pandas DataFrames"] --> TableCreation
        Markdown["Markdown Strings"] --> TableCreation
        Python["Python Objects"] --> TableCreation
    end
    
    TableCreation --> Table["Pathway Table"]
```

Sources: [examples/notebooks/tutorials/fs_connector.ipynb], [python/pathway/debug/__init__.py]

### Column Selection and Transformation

The `select` and `with_columns` methods provide column-level operations on `Table` instances.

| Method | Purpose | Returns |
|--------|---------|---------|
| `select()` | Project specific columns | New `Table` with selected columns |
| `with_columns()` | Add computed columns | New `Table` with additional columns |
| `without()` | Remove columns | New `Table` excluding specified columns |
| `rename()` | Rename columns | New `Table` with renamed columns |

```python
# Select specific columns
result = table.select(table.column_a, table.column_b)

# Create computed columns
result = table.with_columns(sum=table.a + table.b)

# Chain operations
result = table.select(
    table.a, 
    table.b,
    sum=table.a + table.b,
    product=table.a * table.b
)
```

Sources: [examples/notebooks/tutorials/basic_datatypes.ipynb:168-177](examples/notebooks/tutorials/basic_datatypes.ipynb:168-177), [examples/notebooks/tutorials/udf.ipynb:126-127](examples/notebooks/tutorials/udf.ipynb:126-127)

### Filtering Rows

The `filter` method allows you to select rows based on a condition.

```python
# Keep only rows where column_a is greater than 10
filtered_table = table.filter(table.column_a > 10)

# Complex conditions are supported
result = table.filter((table.a > 5) & (table.b < 10))
```

Sources: [python/pathway/tests/test_common.py]

### Column Removal and Renaming

```python
# Remove columns
result = table.without(table.column_to_remove)

# Rename columns
result = table.rename(new_name=table.old_name)
```

Sources: [docs/2.developers/4.user-guide/30.data-transformation/10.table-operations.md]

## Data Flow in Table Operations

Table operations in Pathway can be chained to create complex data transformations. Each operation produces a new table that can be used as input for the next operation.

```mermaid
flowchart LR
    subgraph "Table Operation Pipeline"
        Input["Input Table"] --> Select["select()"]
        Select --> Filter["filter()"]
        Filter --> Transform["with_columns()"]
        Transform --> GroupBy["groupby()"]
        GroupBy --> Reduce["reduce()"]
        Reduce --> Join["join()"]
        Join --> Output["Output Table"]
    end
```

Sources: [examples/notebooks/tutorials/join_manual.ipynb], [examples/notebooks/showcases/live-data-jupyter.ipynb]

## Grouping and Aggregation

### GroupBy Operation

The `groupby` method groups rows by specified columns, preparing the data for aggregation.

```python
# Group by a single column
grouped = table.groupby(table.category)

# Group by multiple columns
grouped = table.groupby(table.category, table.subcategory)
```

### Reducers

After grouping, the `reduce` method applies aggregation functions to the grouped data.

```python
# Count rows in each group
result = table.groupby(table.category).reduce(
    table.category, 
    count=pw.reducers.count()
)

# Multiple aggregations
result = table.groupby(table.category).reduce(
    table.category,
    count=pw.reducers.count(),
    total=pw.reducers.sum(table.value),
    average=pw.reducers.avg(table.value),
    maximum=pw.reducers.max(table.value)
)
```

```mermaid
flowchart TD
    subgraph "GroupBy and Reduce Process"
        Table["Input Table"] --> GroupBy["groupby()"]
        GroupBy --> Groups["Grouped Data"]
        Groups --> Reduce["reduce()"]
        Reduce --> Result["Aggregated Result"]
        
        subgraph "Reducers"
            Count["count()"]
            Sum["sum()"] 
            Avg["avg()"]
            Max["max()"]
            Min["min()"]
            Custom["Custom Reducers"]
        end
        
        Reduce --> Reducers
    end
```

Sources: [examples/notebooks/tutorials/custom_reducers.ipynb], [python/pathway/tests/test_common.py]

## Join Operations

Pathway implements multiple join algorithms through `Table` methods for combining data from multiple sources.

### Basic Join Methods

| Method | Type | Behavior |
|--------|------|----------|
| `join()` | Inner | Returns matching rows from both tables |
| `join_left()` | Left Outer | Returns all left rows, matching right rows |
| `join_right()` | Right Outer | Returns all right rows, matching left rows |
| `join_outer()` | Full Outer | Returns all rows from both tables |

```python
# Basic inner join
result = left_table.join(
    right_table, 
    left_table.key == right_table.key
)

# Multiple join conditions
result = left_table.join(
    right_table,
    (left_table.key1 == right_table.key1) & 
    (left_table.key2 == right_table.key2)
)
```

### Temporal Join Operations

Pathway provides specialized joins for time-series data processing.

```mermaid
flowchart TD
    subgraph "Temporal Join Architecture"
        Table1["Table A"] --> JoinOp["Join Operation"]
        Table2["Table B"] --> JoinOp
        
        JoinOp --> AsofJoin["asof_join()"]
        JoinOp --> IntervalJoin["interval_join()"]
        JoinOp --> WindowJoin["window_join()"]
        
        AsofJoin --> AsofResult["Closest Time Match"]
        IntervalJoin --> IntervalResult["Time Range Match"] 
        WindowJoin --> WindowResult["Window-based Match"]
    end
```

| Join Type | Method | Use Case |
|-----------|--------|----------|
| ASOF | `asof_join()` | Point-in-time lookups |
| Interval | `interval_join()` | Time range matching |
| Window | `window_join()` | Sliding window operations |

Sources: [examples/notebooks/tutorials/join_manual.ipynb:284-287](examples/notebooks/tutorials/join_manual.ipynb:284-287), [examples/notebooks/tutorials/asof_join.ipynb:441-485](examples/notebooks/tutorials/asof_join.ipynb:441-485), [examples/notebooks/tutorials/gaussian-filtering-python.ipynb:84-103](examples/notebooks/tutorials/gaussian-filtering-python.ipynb:84-103)

## Advanced Table Operations

### Iteration

The `iterate` method allows for iterative computation on tables until convergence or a maximum number of iterations.

```python
# Perform iterative computation
result = pw.iterate(
    initial_table,
    iteration_step_function,
    max_iterations=10
)
```

Sources: [examples/notebooks/tutorials/iterate.ipynb]

## Window Operations

Pathway implements windowing through the `windowby()` method combined with window specifications from `pw.temporal` module.

### Window Types

Window operations in Pathway support three distinct windowing patterns:

```mermaid
flowchart LR
    subgraph "pw.temporal Window Types"
        WindowBy["table.windowby()"] --> Session["session()"]
        WindowBy --> Sliding["sliding()"]
        WindowBy --> Tumbling["tumbling()"]
        WindowBy --> IntervalOver["intervals_over()"]
        
        Session --> SessionResult["Activity-based grouping"]
        Sliding --> SlidingResult["Overlapping time windows"]
        Tumbling --> TumblingResult["Non-overlapping windows"]
        IntervalOver --> IntervalResult["Custom interval windows"]
    end
```

| Window Type | Function | Parameters | Use Case |
|-------------|----------|------------|----------|
| Session | `pw.temporal.session()` | `predicate`, `max_gap` | Activity-based grouping |
| Sliding | `pw.temporal.sliding()` | `hop`, `duration` | Moving averages, continuous metrics |
| Tumbling | `pw.temporal.tumbling()` | `duration` | Periodic aggregations |
| Intervals | `pw.temporal.intervals_over()` | `at`, `lower_bound`, `upper_bound` | Custom time ranges |

### Window Implementation Examples

```python
# Sliding window for time series analysis
result = table.windowby(
    table.timestamp,
    window=pw.temporal.sliding(
        hop=datetime.timedelta(minutes=1),
        duration=datetime.timedelta(minutes=5)
    )
).reduce(
    timestamp=pw.this._pw_window_location,
    avg_value=pw.reducers.avg(pw.this.value)
)

# Session-based windowing for user activity
sessions = table.windowby(
    table.timestamp,
    window=pw.temporal.session(predicate=pw.this.user_id)
).reduce(
    user_id=pw.this.user_id,
    session_duration=pw.reducers.max(pw.this.timestamp) - pw.reducers.min(pw.this.timestamp)
)
```

Sources: [examples/notebooks/tutorials/windowby_manual.ipynb:54-70](examples/notebooks/tutorials/windowby_manual.ipynb:54-70), [examples/notebooks/showcases/live-data-jupyter.ipynb:180-199](examples/notebooks/showcases/live-data-jupyter.ipynb:180-199), [examples/notebooks/tutorials/upsampling.ipynb:136-149](examples/notebooks/tutorials/upsampling.ipynb:136-149)

## Asynchronous Table Transformations

The `AsyncTransformer` class enables asynchronous processing at the table level, complementing row-level UDFs for I/O-bound operations.

### AsyncTransformer Architecture

```mermaid
flowchart TD
    subgraph "AsyncTransformer Processing"
        InputTable["Input Table"] --> AsyncTransformer["AsyncTransformer"]
        AsyncTransformer --> InvokeMethod["invoke() method"]
        InvokeMethod --> AsyncProcessing["Async Processing"]
        AsyncProcessing --> Successful["successful property"]
        AsyncProcessing --> Failed["failed property"]
        
        Successful --> SuccessTable["Success Table"]
        Failed --> FailTable["Failed Table"] 
    end
```

### AsyncTransformer Implementation

The `AsyncTransformer` requires implementation of the `invoke` method and returns separate tables for successful and failed operations.

```python
class OutputSchema(pw.Schema):
    value: int
    result: int

class SimpleAsyncTransformer(pw.AsyncTransformer, output_schema=OutputSchema):
    async def invoke(self, value: int) -> dict:
        await asyncio.sleep(value / 10)
        return dict(value=value, result=value + 1)

# Usage
transformer = SimpleAsyncTransformer(input_table=table)
success_results = transformer.successful
failed_results = transformer.failed
```

### AsyncTransformer Configuration

Configuration options control behavior and consistency:

| Option | Purpose | Example |
|--------|---------|---------|
| `capacity` | Concurrent operation limit | `with_options(capacity=100)` |
| `timeout` | Operation timeout | `with_options(timeout=30.0)` |
| `retry_strategy` | Failure handling | `ExponentialBackoffRetryStrategy` |
| `cache_strategy` | Result caching | `InMemoryCache()` |
| `instance` | Consistency grouping | `instance=pw.this.group_key` |

Sources: [examples/notebooks/tutorials/asynctransformer.ipynb:95-98](examples/notebooks/tutorials/asynctransformer.ipynb:95-98), [examples/notebooks/tutorials/asynctransformer.ipynb:285-295](examples/notebooks/tutorials/asynctransformer.ipynb:285-295), [examples/notebooks/tutorials/asynctransformer.ipynb:556-557](examples/notebooks/tutorials/asynctransformer.ipynb:556-557)

## Temporal Consistency and Data Flow

Pathway maintains temporal consistency across table operations through its differential dataflow engine, ensuring correct results even with out-of-order data.

### Consistency Architecture

```mermaid
flowchart TD
    subgraph "Temporal Consistency System"
        DataStream["Input Data Stream"] --> TimeAssignment["__time__ Assignment"]
        TimeAssignment --> TableOps["Table Operations"]
        TableOps --> ConsistencyCheck["Consistency Validation"]
        ConsistencyCheck --> OutputGen["Output Generation"]
        
        subgraph "Consistency Mechanisms"
            TimeTracking["Time-based Ordering"]
            DiffUpdates["Differential Updates"]
            AtomicBatch["Atomic Batch Processing"]
            EventPacks["Event Pack Handling"]
        end
        
        ConsistencyCheck --> Mechanisms
    end
```

### Event Processing Model

Pathway processes events in atomic batches, ensuring that related operations complete together:

```python
# Example: Bank transaction processing
events = input.flatten(pw.this.events).select(
    event_type=pw.unwrap(pw.this.events["event_type"].as_str()),
    account_id=pw.unwrap(pw.this.events["account_id"].as_int()),
    amount=pw.unwrap(pw.this.events["amount"].as_int()),
)

credits = events.filter(pw.this.event_type == "credit").groupby(pw.this.account_id).reduce(
    pw.this.account_id, 
    balance=pw.reducers.sum(pw.this.amount)
)

debits = events.filter(pw.this.event_type == "debit").groupby(pw.this.account_id).reduce(
    pw.this.account_id, 
    balance=pw.reducers.sum(pw.this.amount)
)
```

Sources: [examples/notebooks/tutorials/consistency.ipynb:172-189](examples/notebooks/tutorials/consistency.ipynb:172-189), [examples/notebooks/tutorials/consistency.ipynb:209-214](examples/notebooks/tutorials/consistency.ipynb:209-214)

## Advanced Table Operations

### Iterative Computations

The `pw.iterate()` function enables iterative table transformations until convergence or maximum iterations.

```python
def collatz_step(t: pw.Table) -> pw.Table:
    return t.with_columns(
        a=pw.if_else(
            pw.this.a == 1,
            1,
            pw.if_else(pw.this.a % 2 == 0, pw.this.a // 2, 3 * pw.this.a + 1),
        )
    )

result = pw.iterate(collatz_step, t=initial_table)
```

### Custom Reducers

Extend aggregation capabilities through `BaseCustomAccumulator`:

```python
class StdDevAccumulator(pw.BaseCustomAccumulator):
    def __init__(self, cnt, sum, sum_sq):
        self.cnt = cnt
        self.sum = sum 
        self.sum_sq = sum_sq

    @classmethod
    def from_row(cls, row):
        [val] = row
        return cls(1, val, val**2)

    def update(self, other):
        self.cnt += other.cnt
        self.sum += other.sum
        self.sum_sq += other.sum_sq

    def compute_result(self) -> float:
        mean = self.sum / self.cnt
        mean_sq = self.sum_sq / self.cnt
        return mean_sq - mean**2

stddev = pw.reducers.udf_reducer(StdDevAccumulator)
```

### Performance Considerations

Table operation performance depends on several factors:

| Factor | Impact | Optimization Strategy |
|--------|--------|----------------------|
| Join selectivity | High | Use selective join conditions |
| Window size | Memory usage | Balance window size with requirements |
| Async concurrency | Throughput | Configure `capacity` parameter |
| Custom UDF complexity | CPU usage | Minimize computation in hot paths |

Sources: [examples/notebooks/tutorials/iterate.ipynb:97-106](examples/notebooks/tutorials/iterate.ipynb:97-106), [examples/notebooks/tutorials/custom_reducers.ipynb:83-108](examples/notebooks/tutorials/custom_reducers.ipynb:83-108)

## Summary

Table operations in Pathway provide a powerful way to transform and analyze data in both static and streaming contexts. From basic operations like selection and filtering to advanced features like asynchronous transformations and specialized joins, Pathway offers a comprehensive suite of tools for data manipulation.

The combination of functional programming style (immutable tables), declarative operations, and streaming capabilities makes Pathway suitable for a wide range of data processing applications, from simple data transformations to complex real-time analytics systems.

---

# Page: Persistence and Monitoring

# Persistence and Monitoring

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [python/pathway/internals/config.py](python/pathway/internals/config.py)
- [python/pathway/internals/graph_runner/__init__.py](python/pathway/internals/graph_runner/__init__.py)
- [python/pathway/internals/graph_runner/telemetry.py](python/pathway/internals/graph_runner/telemetry.py)
- [src/connectors/posix_like.rs](src/connectors/posix_like.rs)
- [src/engine/license.rs](src/engine/license.rs)
- [src/engine/telemetry.rs](src/engine/telemetry.rs)
- [src/persistence/backends/azure.rs](src/persistence/backends/azure.rs)
- [src/persistence/backends/file.rs](src/persistence/backends/file.rs)
- [src/persistence/backends/mock.rs](src/persistence/backends/mock.rs)
- [src/persistence/backends/mod.rs](src/persistence/backends/mod.rs)
- [src/persistence/backends/s3.rs](src/persistence/backends/s3.rs)
- [src/persistence/cached_object_storage.rs](src/persistence/cached_object_storage.rs)
- [src/persistence/config.rs](src/persistence/config.rs)
- [src/persistence/tracker.rs](src/persistence/tracker.rs)
- [tests/integration/test_cached_object_storage.rs](tests/integration/test_cached_object_storage.rs)
- [tests/integration/test_file_kv.rs](tests/integration/test_file_kv.rs)
- [tests/integration/test_operator_persistence.rs](tests/integration/test_operator_persistence.rs)

</details>



This document covers Pathway's state persistence and monitoring capabilities. The persistence system enables state snapshots and recovery across restarts, while the monitoring system provides telemetry, metrics collection, and observability through OpenTelemetry integration.

For information about table operations and data processing, see [Table Operations](#2.3). For details about the core dataflow engine, see [Dataflow Engine](#2.1).

## State Persistence Architecture

Pathway's persistence system consists of two main layers: state management for dataflow operators and cached object storage for connector data. The system supports multiple storage backends and provides configurable persistence modes.

### Persistence Manager Structure

```mermaid
graph TB
    subgraph "Python Configuration Layer"
        PathwayConfig["PathwayConfig"]
        PersistenceConfig["persistence.Config"]
        GraphRunner["GraphRunner"]
    end
    
    subgraph "Rust Persistence Core"
        PersistenceManagerConfig["PersistenceManagerConfig"]
        WorkerPersistentStorage["WorkerPersistentStorage"]
        MetadataAccessor["MetadataAccessor"]
    end
    
    subgraph "Storage Backends"
        FilesystemKVStorage["FilesystemKVStorage"]
        S3KVStorage["S3KVStorage"]
        AzureKVStorage["AzureKVStorage"]
        MockKVStorage["MockKVStorage"]
    end
    
    subgraph "Snapshot Management"
        InputSnapshotWriter["InputSnapshotWriter"]
        ConcreteSnapshotWriter["ConcreteSnapshotWriter"]
        CachedObjectStorage["CachedObjectStorage"]
    end
    
    PathwayConfig --> PersistenceConfig
    PersistenceConfig --> GraphRunner
    GraphRunner --> PersistenceManagerConfig
    PersistenceManagerConfig --> WorkerPersistentStorage
    WorkerPersistentStorage --> MetadataAccessor
    
    PersistenceManagerConfig --> FilesystemKVStorage
    PersistenceManagerConfig --> S3KVStorage
    PersistenceManagerConfig --> AzureKVStorage
    PersistenceManagerConfig --> MockKVStorage
    
    WorkerPersistentStorage --> InputSnapshotWriter
    WorkerPersistentStorage --> ConcreteSnapshotWriter
    WorkerPersistentStorage --> CachedObjectStorage
```

Sources: [src/persistence/config.rs:89-141](), [src/persistence/tracker.rs:51-61](), [python/pathway/internals/config.py:64-115]()

### Persistence Modes and Configuration

The system supports multiple persistence modes controlled through `PersistenceMode` enum:

| Mode | Description | Use Case |
|------|-------------|----------|
| `Persisting` | Full input and operator persistence | Production workloads requiring complete recovery |
| `OperatorPersisting` | Operator state only, input offsets stored | Memory-efficient persistence with operator state recovery |
| `SelectivePersisting` | User-controlled selective persistence | Custom persistence strategies |
| `Batch` | Batch processing mode | Non-streaming batch jobs |
| `UdfCaching` | UDF result caching only | Performance optimization without full persistence |

The configuration is established through `PersistenceManagerOuterConfig` which validates licensing requirements and creates worker-specific configurations.

Sources: [src/connectors/mod.rs:25-32](), [src/persistence/config.rs:89-127]()

## Cached Object Storage System

The cached object storage provides versioned object caching with automatic compression and background uploading. It maintains both in-memory SQLite snapshots and persistent storage backends.

### Cached Storage Architecture

```mermaid
graph TB
    subgraph "CachedObjectStorage Components"
        CachedObjectStorage["CachedObjectStorage"]
        CachedObjectsExternalAccessor["CachedObjectsExternalAccessor"]
        SqliteObjectsSnapshot["SqliteObjectsSnapshot"]
        BatchRepackProcessor["BatchRepackProcessor"]
    end
    
    subgraph "Event Management"
        EventsBatch["EventsBatch"]
        MetadataEvent["MetadataEvent"]
        EventType["EventType::Update/Delete"]
    end
    
    subgraph "Background Processing"
        CurrentUpload["CurrentUpload"]
        BackgroundObjectUploader["BackgroundObjectUploader"]
    end
    
    CachedObjectStorage --> CachedObjectsExternalAccessor
    CachedObjectStorage --> SqliteObjectsSnapshot
    
    CachedObjectsExternalAccessor --> EventsBatch
    CachedObjectsExternalAccessor --> BackgroundObjectUploader
    CachedObjectsExternalAccessor --> BatchRepackProcessor
    
    EventsBatch --> MetadataEvent
    MetadataEvent --> EventType
    
    BackgroundObjectUploader --> CurrentUpload
    
    BatchRepackProcessor --> EventsBatch
```

Sources: [src/persistence/cached_object_storage.rs:393-411](), [src/persistence/cached_object_storage.rs:102-108](), [src/persistence/cached_object_storage.rs:637-692]()

### Versioning and Batch Management

The cached object storage uses versioned batches with automatic compression thresholds:

- **Small Batch Thresholds**: ≤10,000 events or ≤256KB for batch reuse
- **Large Batch Thresholds**: ≥100,000 events or ≥200MB for automatic flushing
- **Compression**: LZ4 compression for blob storage with metadata separation

Each object operation creates a `MetadataEvent` with version tracking, allowing point-in-time recovery and efficient storage management.

Sources: [src/persistence/cached_object_storage.rs:33-51](), [src/persistence/cached_object_storage.rs:66-94]()

## Storage Backend Implementations

Pathway supports multiple storage backends through the `PersistenceBackend` trait, enabling deployment flexibility across different infrastructure environments.

### Backend Implementation Matrix

```mermaid
graph LR
    subgraph "PersistenceBackend Trait"
        PersistenceBackend["PersistenceBackend"]
    end
    
    subgraph "Filesystem Backend"
        FilesystemKVStorage["FilesystemKVStorage"]
        GlobPattern["GlobPattern"]
        TempFiles["Temporary Files (.tmp)"]
    end
    
    subgraph "Cloud Backends"
        S3KVStorage["S3KVStorage"]
        S3Bucket["S3Bucket"]
        AzureKVStorage["AzureKVStorage"]
        AzureCredentials["StorageCredentials"]
    end
    
    subgraph "Background Upload"
        BackgroundObjectUploader["BackgroundObjectUploader"]
        UploadQueue["Upload Queue"]
    end
    
    PersistenceBackend --> FilesystemKVStorage
    PersistenceBackend --> S3KVStorage
    PersistenceBackend --> AzureKVStorage
    
    FilesystemKVStorage --> GlobPattern
    FilesystemKVStorage --> TempFiles
    
    S3KVStorage --> S3Bucket
    S3KVStorage --> BackgroundObjectUploader
    
    AzureKVStorage --> AzureCredentials
    AzureKVStorage --> BackgroundObjectUploader
    
    BackgroundObjectUploader --> UploadQueue
```

Sources: [src/persistence/backends/mod.rs:76-89](), [src/persistence/backends/file.rs:19-36](), [src/persistence/backends/s3.rs:14-44](), [src/persistence/backends/azure.rs:17-74]()

## Telemetry and Monitoring System

The monitoring system integrates OpenTelemetry for comprehensive observability, supporting metrics, tracing, and logging with configurable endpoints.

### Telemetry Configuration Flow

```mermaid
graph TB
    subgraph "Python Telemetry Layer"
        TelemetryPython["telemetry.Telemetry"]
        TelemetryConfig["api.TelemetryConfig"]
        PathwayConfig["PathwayConfig"]
    end
    
    subgraph "Rust Telemetry Core"
        TelemetryRust["telemetry::Telemetry"]
        TelemetryEnabled["TelemetryEnabled"]
        TelemetryGuard["TelemetryGuard"]
    end
    
    subgraph "OpenTelemetry Integration"
        MeterProvider["SdkMeterProvider"]
        TracerProvider["SdkTracerProvider"]
        Resource["Resource"]
        OTLPExporter["OTLP Exporters"]
    end
    
    subgraph "License Validation"
        License["License"]
        LicenseChecker["KeygenLicenseChecker"]
    end
    
    PathwayConfig --> TelemetryConfig
    TelemetryConfig --> TelemetryPython
    TelemetryPython --> TelemetryRust
    
    TelemetryRust --> TelemetryEnabled
    TelemetryEnabled --> TelemetryGuard
    
    TelemetryGuard --> MeterProvider
    TelemetryGuard --> TracerProvider
    MeterProvider --> Resource
    TracerProvider --> Resource
    
    Resource --> OTLPExporter
    
    TelemetryEnabled --> License
    License --> LicenseChecker
```

Sources: [python/pathway/internals/graph_runner/telemetry.py:52-89](), [src/engine/telemetry.rs:200-308](), [src/engine/telemetry.rs:53-147]()

### Metrics Collection System

The telemetry system automatically collects system and application metrics:

**System Metrics**:
- `process.memory.usage`: Process memory consumption in bytes
- `process.cpu.utime`: User CPU time in seconds  
- `process.cpu.stime`: System CPU time in seconds

**Application Metrics**:
- `latency.input`: Input processing latency in milliseconds
- `latency.output`: Output processing latency in milliseconds

**Configuration Endpoints**:
- **Telemetry Server**: `https://usage.pathway.com` (license-required usage data)
- **Monitoring Server**: User-configurable OTLP endpoint for comprehensive observability
- **Metrics Export**: Periodic export every 60 seconds (configurable)

Sources: [src/engine/telemetry.rs:41-46](), [src/engine/telemetry.rs:353-441](), [src/engine/telemetry.rs:37-39]()

## State Recovery and Snapshot Management

The persistence system provides point-in-time recovery through coordinated snapshot management across input sources and dataflow operators.

### Recovery Process Flow

```mermaid
graph TB
    subgraph "Recovery Initialization"
        seek["Reader::seek()"]
        OffsetAntichain["OffsetAntichain"]
        OffsetValue["OffsetValue::PosixLikeOffset"]
    end
    
    subgraph "Snapshot Reading"
        ReadersQueryPurpose["ReadersQueryPurpose"]
        SnapshotReaders["create_snapshot_readers()"]
        InputSnapshotReader["InputSnapshotReader"]
        OperatorSnapshotReader["OperatorSnapshotReader"]
    end
    
    subgraph "State Reconstruction"
        ThresholdTime["threshold_time"]
        CachedObjectVersion["cached_object_version"]
        MetadataSnapshot["metadata_snapshot"]
        SqliteSnapshot["SqliteObjectsSnapshot"]
    end
    
    seek --> OffsetAntichain
    OffsetAntichain --> OffsetValue
    OffsetValue --> ReadersQueryPurpose
    
    ReadersQueryPurpose --> SnapshotReaders
    SnapshotReaders --> InputSnapshotReader
    SnapshotReaders --> OperatorSnapshotReader
    
    InputSnapshotReader --> ThresholdTime
    OperatorSnapshotReader --> ThresholdTime
    ThresholdTime --> CachedObjectVersion
    
    CachedObjectVersion --> MetadataSnapshot
    MetadataSnapshot --> SqliteSnapshot
```

Sources: [src/connectors/posix_like.rs:77-128](), [src/persistence/config.rs:309-341](), [src/persistence/tracker.rs:251-277]()

The recovery process supports both full reconstruction for complete state recovery and selective reconstruction for frontier management, enabling efficient restart scenarios with minimal data scanning.

Sources: [src/persistence/config.rs:142-178](), [src/persistence/cached_object_storage.rs:756-894]()

---

# Page: Data Connectors

# Data Connectors

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [Cargo.lock](Cargo.lock)
- [Cargo.toml](Cargo.toml)
- [python/pathway/io/__init__.py](python/pathway/io/__init__.py)
- [python/pathway/io/deltalake/__init__.py](python/pathway/io/deltalake/__init__.py)
- [python/pathway/tests/test_io.py](python/pathway/tests/test_io.py)
- [src/connectors/data_format.rs](src/connectors/data_format.rs)
- [src/connectors/data_storage.rs](src/connectors/data_storage.rs)
- [src/connectors/mod.rs](src/connectors/mod.rs)
- [src/connectors/offset.rs](src/connectors/offset.rs)

</details>



Data connectors provide the I/O foundation for Pathway's real-time data processing framework. They handle ingestion from various data sources and output to multiple destinations, supporting both streaming and batch processing modes. The connector system abstracts away the complexities of different data formats and protocols while providing consistent interfaces for the dataflow engine.

For information about the LLM-specific document processing connectors, see [Document Processing and Parsing](#5.3). For details about the core dataflow processing after data ingestion, see [Table Operations](#2.3).

## Core Architecture

The connector system is built around a modular architecture with clear separation of concerns between data acquisition, parsing, and routing. The core abstractions enable consistent handling of diverse data sources while maintaining high performance for streaming workloads.

### Reader-Writer-Parser Model

```mermaid
graph TB
    subgraph "Connector Core Traits"
        Reader["Reader trait<br/>data_storage.rs:398"]
        ReaderBuilder["ReaderBuilder trait<br/>data_storage.rs:513"]
        Writer["Writer trait<br/>data_storage.rs:1284"]
        Parser["Parser trait<br/>data_format.rs:266"]
        Formatter["Formatter trait<br/>data_format.rs:474"]
    end
    
    subgraph "Data Flow"
        RawData["Raw Data<br/>bytes, files, messages"]
        ReaderContext["ReaderContext enum<br/>data_storage.rs:222"]
        ParsedEvent["ParsedEvent enum<br/>data_format.rs:100"]
        FormatterContext["FormatterContext struct<br/>data_format.rs:332"]
        OutputData["Output Data<br/>formatted for destination"]
    end
    
    subgraph "Orchestration"
        Connector["Connector struct<br/>mod.rs:102"]
        InputAdaptor["InputAdaptor trait<br/>adaptors::InputAdaptor"]
        ConnectorMonitor["ConnectorMonitor<br/>monitoring"]
    end
    
    RawData --> Reader
    Reader --> ReaderContext
    ReaderContext --> Parser
    Parser --> ParsedEvent
    ParsedEvent --> InputAdaptor
    
    InputAdaptor --> Formatter
    Formatter --> FormatterContext
    FormatterContext --> Writer
    Writer --> OutputData
    
    ReaderBuilder --> Reader
    Connector --> Reader
    Connector --> Parser
    ConnectorMonitor --> Connector
```

Sources: [src/connectors/data_storage.rs:398-511](), [src/connectors/data_format.rs:266-278](), [src/connectors/mod.rs:102-112]()

### Storage Type Classification

The system categorizes connectors by their `StorageType`, which determines persistence behavior, offset management, and frontier merging strategies:

```mermaid
graph LR
    subgraph "StorageType enum"
        FileSystem["FileSystem<br/>Local files"]
        Kafka["Kafka<br/>Message streams"]
        Python["Python<br/>Custom connectors"]
        Sqlite["Sqlite<br/>Database"]
        DeltaLake["DeltaLake<br/>Data lake"]
        Nats["Nats<br/>Message streams"]
        PosixLike["PosixLike<br/>POSIX filesystems"]
        Iceberg["Iceberg<br/>Data lake"]
        Mqtt["Mqtt<br/>IoT messaging"]
    end
    
    subgraph "Persistence Strategies"
        OffsetBased["Offset-based<br/>Kafka, Nats, Mqtt"]
        PositionBased["Position-based<br/>FileSystem, PosixLike"]
        VersionBased["Version-based<br/>DeltaLake, Iceberg"]
        CustomBased["Custom<br/>Python, Sqlite"]
    end
    
    Kafka --> OffsetBased
    Nats --> OffsetBased
    Mqtt --> OffsetBased
    
    FileSystem --> PositionBased
    PosixLike --> PositionBased
    
    DeltaLake --> VersionBased
    Iceberg --> VersionBased
    
    Python --> CustomBased
    Sqlite --> CustomBased
```

Sources: [src/connectors/data_storage.rs:358-396](), [src/connectors/offset.rs:16-70]()

## Connector Implementations

### File System Connectors

File system connectors handle various file formats through the POSIX-like interface, supporting both local and cloud storage backends.

| Connector Type | Primary Class | Format Support | Key Features |
|---------------|---------------|----------------|--------------|
| CSV | `CsvParser` | CSV, TSV | Schema validation, custom separators |
| JSON Lines | `JsonLinesParser` | JSONL | Streaming JSON processing |
| Plaintext | `PlaintextParser` | UTF-8 text | Line-by-line processing |
| Binary | `BinaryParser` | Raw bytes | Direct byte stream access |
| Parquet | Via Arrow integration | Parquet | Columnar data processing |

Sources: [python/pathway/io/csv/__init__.py](), [python/pathway/io/jsonlines/__init__.py](), [python/pathway/io/plaintext/__init__.py]()

### Cloud Storage Connectors

Cloud connectors extend file system functionality with cloud-specific authentication and optimization:

```mermaid
graph TB
    subgraph "Cloud Storage Architecture"
        S3Settings["AwsS3Settings<br/>_io_helpers.py"]
        MinIOSettings["MinIOSettings<br/>minio/__init__.py"]
        AzureSettings["azure_storage<br/>Azure Blob integration"]
        GDriveSettings["Google Drive API<br/>gdrive/__init__.py"]
    end
    
    subgraph "Storage Backends"
        S3["S3 Compatible<br/>AWS, MinIO, Wasabi, DigitalOcean"]
        Azure["Azure Blob Storage<br/>azure_storage_blobs"]
        GDrive["Google Drive<br/>Drive API v3"]
    end
    
    subgraph "Common Features"
        Auth["Authentication<br/>Keys, tokens, IAM"]
        Streaming["Streaming Downloads<br/>Parallel processing"]
        Metadata["Object Metadata<br/>Timestamps, versions"]
        Monitoring["Progress Tracking<br/>Backpressure control"]
    end
    
    S3Settings --> S3
    MinIOSettings --> S3
    AzureSettings --> Azure
    GDriveSettings --> GDrive
    
    S3 --> Auth
    Azure --> Auth
    GDrive --> Auth
    
    S3 --> Streaming
    Azure --> Streaming
    GDrive --> Streaming
    
    S3 --> Metadata
    Azure --> Metadata
    GDrive --> Metadata
    
    S3 --> Monitoring
    Azure --> Monitoring
    GDrive --> Monitoring
```

Sources: [python/pathway/internals/_io_helpers.py:18-100](), [python/pathway/io/s3/__init__.py](), [python/pathway/io/minio/__init__.py]()

### Streaming Message Connectors

Message queue connectors provide real-time data ingestion with exactly-once semantics and automatic offset management:

| Connector | Implementation | Key Features |
|-----------|----------------|--------------|
| Kafka | `KafkaReader`/`KafkaWriter` | Partition-aware, schema registry support |
| Redpanda | Kafka-compatible | High-performance Kafka alternative |
| NATS | `NatsReader`/`NatsWriter` | Lightweight messaging, subject-based routing |
| MQTT | `MqttReader`/`MqttWriter` | IoT messaging, QoS levels |

Sources: [src/connectors/data_storage.rs:1450-1650](), [python/pathway/io/kafka/__init__.py](), [python/pathway/io/nats/__init__.py]()

### Data Lake Connectors

Data lake connectors handle versioned, ACID-compliant table formats with optimized query performance:

```mermaid
graph TB
    subgraph "Delta Lake Integration"
        DeltaTableReader["DeltaTableReader<br/>data_lake/delta.rs"]
        DeltaTableWriter["LakeWriter<br/>data_lake/mod.rs"]
        TableOptimizer["TableOptimizer<br/>deltalake/__init__.py:92"]
    end
    
    subgraph "Iceberg Integration"
        IcebergReader["IcebergReader<br/>data_lake/iceberg.rs"]
        IcebergCatalog["Catalog Support<br/>REST, Glue, Hive"]
        IcebergStorage["Storage Backends<br/>S3, HDFS, local"]
    end
    
    subgraph "Common Capabilities"
        VersionTracking["Version Tracking<br/>Atomic updates"]
        SchemaEvolution["Schema Evolution<br/>Backward compatibility"]
        TimeTravel["Time Travel<br/>Historical queries"]
        Optimization["Optimization<br/>VACUUM, OPTIMIZE"]
    end
    
    DeltaTableReader --> VersionTracking
    DeltaTableWriter --> VersionTracking
    IcebergReader --> VersionTracking
    
    DeltaTableReader --> SchemaEvolution
    IcebergReader --> SchemaEvolution
    
    DeltaTableReader --> TimeTravel
    IcebergReader --> TimeTravel
    
    TableOptimizer --> Optimization
    IcebergCatalog --> Optimization
```

Sources: [src/connectors/data_lake/delta.rs](), [src/connectors/data_lake/iceberg.rs](), [python/pathway/io/deltalake/__init__.py:92-308]()

### Database Connectors

Database connectors provide both read and write capabilities with transaction support and type mapping:

| Database | Reader Class | Writer Class | Key Features |
|----------|--------------|--------------|--------------|
| PostgreSQL | `PostgresReader` | `PostgresWriter` | JSONB support, array types, pgvector |
| SQLite | `SqliteReader` | `SqliteWriter` | Embedded database, file-based |
| MongoDB | N/A | `MongoWriter` | Document storage, BSON format |
| QuestDB | N/A | `QuestDBWriter` | Time-series optimized |
| DynamoDB | N/A | `DynamoDBWriter` | NoSQL, AWS integration |

Sources: [python/pathway/io/postgres/__init__.py](), [python/pathway/io/sqlite/__init__.py](), [python/pathway/io/mongodb/__init__.py]()

## Data Flow and Processing

### Offset Management and Persistence

The connector system uses a sophisticated offset tracking mechanism to ensure exactly-once processing and enable recovery from failures:

```mermaid
graph TB
    subgraph "Offset Types"
        KafkaOffset["KafkaOffset<br/>topic, partition, offset"]
        FilePosition["FilePosition<br/>path, bytes_offset, entries_read"]
        S3ObjectPosition["S3ObjectPosition<br/>path, bytes_offset, entries_read"]
        DeltaTablePosition["DeltaTablePosition<br/>version, rows_read_within_version"]
        PythonCursor["PythonCursor<br/>external_offset, entries_read"]
    end
    
    subgraph "Frontier Management"
        OffsetAntichain["OffsetAntichain<br/>persistence/frontier.rs"]
        FrontierMerging["merge_two_frontiers()<br/>Storage-specific logic"]
        PersistentStorage["WorkerPersistentStorage<br/>Snapshot persistence"]
    end
    
    subgraph "Recovery Process"
        SnapshotReader["SnapshotReader<br/>Read persisted state"]
        FrontierRecovery["frontier_for()<br/>Reconstruct position"]
        SeekOperation["seek()<br/>Resume from position"]
    end
    
    KafkaOffset --> OffsetAntichain
    FilePosition --> OffsetAntichain
    S3ObjectPosition --> OffsetAntichain
    DeltaTablePosition --> OffsetAntichain
    PythonCursor --> OffsetAntichain
    
    OffsetAntichain --> FrontierMerging
    FrontierMerging --> PersistentStorage
    
    PersistentStorage --> SnapshotReader
    SnapshotReader --> FrontierRecovery
    FrontierRecovery --> SeekOperation
```

Sources: [src/connectors/offset.rs:16-152](), [src/connectors/mod.rs:296-325](), [src/connectors/data_storage.rs:416-504]()

### Error Handling and Monitoring

Connectors implement comprehensive error handling with configurable retry strategies and detailed monitoring:

```mermaid
graph LR
    subgraph "Error Types"
        ReadError["ReadError<br/>I/O, parsing, format errors"]
        WriteError["WriteError<br/>Connection, serialization errors"]
        ConversionError["ConversionError<br/>Type conversion failures"]
    end
    
    subgraph "Error Handling"
        RetryLogic["Retry Logic<br/>Exponential backoff"]
        ErrorSkipping["Error Skipping<br/>skip_all_errors flag"]
        ErrorLogging["Error Logging<br/>Limited rate, context"]
    end
    
    subgraph "Monitoring"
        ConnectorMonitor["ConnectorMonitor<br/>Progress tracking"]
        BacklogTracker["BacklogTracker<br/>Backpressure detection"]
        PerformanceMetrics["Metrics<br/>Throughput, latency"]
    end
    
    ReadError --> RetryLogic
    WriteError --> RetryLogic
    ConversionError --> ErrorSkipping
    
    RetryLogic --> ErrorLogging
    ErrorSkipping --> ErrorLogging
    
    ErrorLogging --> ConnectorMonitor
    ConnectorMonitor --> BacklogTracker
    BacklogTracker --> PerformanceMetrics
```

Sources: [src/connectors/data_storage.rs:264-326](), [src/connectors/mod.rs:100-112](), [src/connectors/monitoring.rs]()

## Integration with Pathway Engine

### Table Creation and Schema Handling

Connectors integrate with Pathway's table system through standardized schema definitions and automatic type inference:

```mermaid
graph TB
    subgraph "Schema Definition"
        PythonSchema["Python Schema Class<br/>@pw.Schema decorator"]
        ColumnDefinition["ColumnDefinition<br/>Type, primary key, defaults"]
        TypeMapping["Type Mapping<br/>Python ↔ Rust ↔ External"]
    end
    
    subgraph "Connector Integration"
        DataSource["DataSource<br/>internals/datasource.py"]
        TableCreation["table_from_datasource<br/>table_io.py"]
        StreamingTable["Streaming Table<br/>Real-time updates"]
    end
    
    subgraph "Engine Integration"
        GraphRunner["GraphRunner<br/>Execution orchestrator"]
        DataflowGraph["DataflowGraph<br/>Computation graph"]
        TimestampManagement["Timestamp Management<br/>Event-time processing"]
    end
    
    PythonSchema --> ColumnDefinition
    ColumnDefinition --> TypeMapping
    TypeMapping --> DataSource
    DataSource --> TableCreation
    TableCreation --> StreamingTable
    
    StreamingTable --> GraphRunner
    GraphRunner --> DataflowGraph
    DataflowGraph --> TimestampManagement
```

Sources: [python/pathway/internals/datasource.py](), [python/pathway/internals/table_io.py](), [python/pathway/internals/schema.py]()

Data connectors form the foundation of Pathway's real-time processing capabilities, providing robust, scalable, and fault-tolerant data ingestion and output across a wide variety of sources and destinations. The modular architecture enables easy extension while maintaining consistent behavior and performance characteristics across all connector types.

---

# Page: File System Connectors

# File System Connectors

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [Cargo.lock](Cargo.lock)
- [Cargo.toml](Cargo.toml)
- [integration_tests/kafka/test_simple.py](integration_tests/kafka/test_simple.py)
- [python/pathway/io/__init__.py](python/pathway/io/__init__.py)
- [python/pathway/io/_utils.py](python/pathway/io/_utils.py)
- [python/pathway/io/csv/__init__.py](python/pathway/io/csv/__init__.py)
- [python/pathway/io/deltalake/__init__.py](python/pathway/io/deltalake/__init__.py)
- [python/pathway/io/fs/__init__.py](python/pathway/io/fs/__init__.py)
- [python/pathway/io/gdrive/__init__.py](python/pathway/io/gdrive/__init__.py)
- [python/pathway/io/jsonlines/__init__.py](python/pathway/io/jsonlines/__init__.py)
- [python/pathway/io/kafka/__init__.py](python/pathway/io/kafka/__init__.py)
- [python/pathway/io/plaintext/__init__.py](python/pathway/io/plaintext/__init__.py)
- [python/pathway/io/redpanda/__init__.py](python/pathway/io/redpanda/__init__.py)
- [python/pathway/tests/test_io.py](python/pathway/tests/test_io.py)
- [src/connectors/data_format.rs](src/connectors/data_format.rs)
- [src/connectors/data_storage.rs](src/connectors/data_storage.rs)
- [src/connectors/mod.rs](src/connectors/mod.rs)
- [src/connectors/offset.rs](src/connectors/offset.rs)

</details>



This page documents Pathway's file system connectors, which enable reading and writing data from local files in various formats. For cloud storage connectors like S3, see [Cloud Storage Connectors](#3.2).

## Overview

File system connectors provide a bridge between local files and Pathway's data processing capabilities. They support reading from and writing to files in various formats, including CSV, JSON, plaintext, and binary. The connectors can operate in both streaming mode (continuously monitoring file changes) and static mode (one-time reading).

```mermaid
flowchart TD
    subgraph "File System Connector"
        FileReader["File Reader/Scanner"]
        TokenParser["Tokenizer & Parser"]
        DataAdapter["Data Adapter"]
    end
    
    subgraph "Data Sources"
        CSVFiles["CSV Files"]
        JSONFiles["JSON Files"]
        PlaintextFiles["Plaintext Files"]
    end
    
    subgraph "Pathway Core"
        Table["Pathway Table"]
        DataProcessing["Data Processing"]
    end
    
    CSVFiles --> FileReader
    JSONFiles --> FileReader
    PlaintextFiles --> FileReader
    
    FileReader --> TokenParser
    TokenParser --> DataAdapter
    DataAdapter --> Table
    Table --> DataProcessing
```

Sources: [python/pathway/io/fs/__init__.py:30-98](). [python/pathway/io/csv/__init__.py:16-101](). [src/connectors/data_storage.rs:342-374]().

## Supported File Formats

The file system connectors support multiple file formats through specialized APIs:

| Format | Description | Connector Function | Data Structure |
|--------|-------------|-------------------|----------------|
| CSV | Comma-separated values or any delimiter-separated values | `pw.io.csv.read` | Tabular data with headers |
| JSON | JSON objects stored one per line | `pw.io.jsonlines.read` | Structured JSON objects |
| Plaintext | Raw text files | `pw.io.plaintext.read` | Line-by-line text |
| Binary | Raw binary files | `pw.io.fs.read` with `format="binary"` | Raw binary data |
| Generic | Any of the above | `pw.io.fs.read` with specific `format` | Depends on format |

Sources: [python/pathway/io/fs/__init__.py:30-52](). [python/pathway/io/csv/__init__.py:16-44](). [python/pathway/io/jsonlines/__init__.py:16-55](). [python/pathway/io/plaintext/__init__.py:14-35]().

## Operation Modes

### Streaming Mode
In streaming mode (the default), the connector continuously monitors the specified path for file changes:
- When new files are added, their contents are read and processed
- When files are modified, the corresponding data is updated
- When files are deleted, the rows originating from those files are removed

### Static Mode
In static mode, the connector reads all available data at once, processes it, and completes. This is suitable for batch processing scenarios where the data doesn't change during processing.

Sources: [python/pathway/io/fs/__init__.py:68-74](). [python/pathway/io/csv/__init__.py:45-51]().

## Core Architecture

The following diagram illustrates how file system connectors are implemented in Pathway:

```mermaid
graph TD
    subgraph "Python API"
        pw_io_fs["pw.io.fs.read()"]
        pw_io_csv["pw.io.csv.read()"]
        pw_io_jsonlines["pw.io.jsonlines.read()"]
        pw_io_plaintext["pw.io.plaintext.read()"]
    end

    subgraph "Rust Engine Components"
        FilesystemScanner["FilesystemScanner"]
        BufReaderTokenizer["BufReaderTokenizer"]
        CsvTokenizer["CsvTokenizer"]
        PosixLikeReader["PosixLikeReader"]
        Parser["Parser<T>"]
        DataFormat["DataFormat"]
        Connector["Connector"]
    end

    subgraph "Storage and Processing"
        Files[("Local Files")]
        PathwayTable["Pathway Table"]
    end

    pw_io_fs --> DataFormat
    pw_io_csv --> DataFormat
    pw_io_jsonlines --> DataFormat
    pw_io_plaintext --> DataFormat
    
    DataFormat --> Parser
    DataFormat --> PosixLikeReader
    
    FilesystemScanner --> Files
    PosixLikeReader --> FilesystemScanner
    PosixLikeReader --> BufReaderTokenizer
    PosixLikeReader --> CsvTokenizer
    
    Connector --> PosixLikeReader
    Connector --> Parser
    Connector --> PathwayTable
```

Sources: [src/connectors/data_storage.rs:342-409](). [src/connectors/scanner.rs](). [src/connectors/data_format.rs:250-266](). [src/connectors/mod.rs:76-92]().

## Python API Reference

### General File Reading

```python
pw.io.fs.read(
    path,                      # Path to file, directory, or glob pattern
    format,                    # Format: "csv", "json", "plaintext", "binary"
    schema=None,               # Schema definition
    mode="streaming",          # "streaming" or "static"
    csv_settings=None,         # Settings for CSV parser
    json_field_paths=None,     # JSON field paths mapping
    object_pattern="*",        # Pattern for filtering files
    with_metadata=False,       # Include file metadata
    autocommit_duration_ms=1500, # Time between commits
    name=None,                 # Unique connector name
    debug_data=None            # Debug data override
)
```

### CSV Reading

```python
pw.io.csv.read(
    path,                      # Path to CSV file(s)
    schema=None,               # Schema definition
    csv_settings=None,         # Settings for CSV parser
    mode="streaming",          # "streaming" or "static"
    object_pattern="*",        # Pattern for filtering files
    with_metadata=False,       # Include file metadata
    autocommit_duration_ms=1500, # Time between commits
    name=None,                 # Unique connector name
    debug_data=None            # Debug data override
)
```

### JSON Reading

```python
pw.io.jsonlines.read(
    path,                      # Path to JSON file(s)
    schema=None,               # Schema definition
    mode="streaming",          # "streaming" or "static"
    json_field_paths=None,     # JSON field paths mapping
    object_pattern="*",        # Pattern for filtering files
    with_metadata=False,       # Include file metadata
    autocommit_duration_ms=1500, # Time between commits
    name=None,                 # Unique connector name
    debug_data=None            # Debug data override
)
```

### Plaintext Reading

```python
pw.io.plaintext.read(
    path,                      # Path to text file(s)
    mode="streaming",          # "streaming" or "static"
    object_pattern="*",        # Pattern for filtering files
    with_metadata=False,       # Include file metadata
    name=None,                 # Unique connector name
    autocommit_duration_ms=1500, # Time between commits
    debug_data=None            # Debug data override
)
```

### CSV Writing

```python
pw.io.csv.write(
    table,                     # Table to write
    path,                      # Path to output file
    mode="append",             # "append" or "overwrite"
    sort_by=None,              # Optional column to sort by
    name=None                  # Unique connector name
)
```

Sources: [python/pathway/io/fs/__init__.py:30-98](). [python/pathway/io/csv/__init__.py:16-101](). [python/pathway/io/jsonlines/__init__.py:16-55](). [python/pathway/io/plaintext/__init__.py:14-35]().

## Implementation Details

The connector implementation follows a multi-layered architecture:

1. **Scanner Layer** (FilesystemScanner): Discovers and monitors files in the file system
2. **Tokenizer Layer** (BufReaderTokenizer, CsvTokenizer): Splits file contents into tokens or records
3. **Parser Layer** (Implemented by various Parser classes): Converts tokens into structured data
4. **Data Format Layer**: Defines the schema and format of the data
5. **Connector Layer**: Processes events and creates Pathway tables

```mermaid
flowchart TB
    subgraph "File System Connector Data Flow"
        direction TB
        
        subgraph "Input Layer"
            Files[("Local Files")]
            Scanner["FilesystemScanner"]
            Tokenizer["Tokenizer (CSV/Buffer)"]
        end
        
        subgraph "Processing Layer"
            Parser["Parser"]
            DataFormat["DataFormat"]
            ErrorHandler["Error Handler"]
        end
        
        subgraph "Integration Layer"
            Connector["Connector"]
            InputSession["InputSession"]
            Table["Pathway Table"]
        end
        
        Files -->|"read bytes"| Scanner
        Scanner -->|"file chunks"| Tokenizer
        Tokenizer -->|"tokenized data"| Parser
        Parser -->|"structured data"| DataFormat
        DataFormat -->|"typed values"| Connector
        Parser -->|"parsing errors"| ErrorHandler
        ErrorHandler -->|"error handling"| Connector
        Connector -->|"data events"| InputSession
        InputSession -->|"create/update"| Table
    end
```

Sources: [src/connectors/data_storage.rs:342-409](). [src/connectors/data_format.rs:250-266](). [src/connectors/mod.rs:196-232]().

## Examples

### Reading CSV Files

```python
import pathway as pw

# Define schema
class InputSchema(pw.Schema):
    owner: str
    pet: str

# Read CSV file in static mode
table = pw.io.csv.read("dataset.csv", schema=InputSchema, mode="static")

# Process data
result = table.select(
    owner=pw.this.owner,
    pet_count=pw.count(pw.this.pet).group_by(pw.this.owner)
)

# Output result
pw.debug.compute_and_print(result)
```

### Reading with Custom CSV Settings

```python
import pathway as pw
from pathway.io import CsvParserSettings

# Custom CSV settings
csv_settings = CsvParserSettings(
    delimiter="|",
    quotechar="'",
    escapechar="\\",
    has_header=True
)

# Define schema
class InputSchema(pw.Schema):
    id: int = pw.column_definition(primary_key=True)
    name: str
    value: float

# Read CSV with custom settings
table = pw.io.csv.read(
    "custom_dataset.csv",
    schema=InputSchema,
    csv_settings=csv_settings
)
```

### Reading JSON with Field Mapping

```python
import pathway as pw

# Define schema
class UserSchema(pw.Schema):
    user_id: int = pw.column_definition(primary_key=True)
    name: str
    email: str

# JSON field paths mapping
json_paths = {
    "user_id": "/id",
    "name": "/profile/name",
    "email": "/contact/email"
}

# Read JSON with field mapping
table = pw.io.jsonlines.read(
    "users.json",
    schema=UserSchema,
    json_field_paths=json_paths
)
```

Sources: [python/pathway/tests/test_io.py:390-414](). [python/pathway/tests/test_io.py:556-586]().

## Advanced Features

### File Metadata

When `with_metadata=True` is specified, the connector adds a `_metadata` column with information about the source file:

```python
import pathway as pw

# Read files with metadata
table = pw.io.csv.read("dataset.csv", with_metadata=True)

# Access metadata fields
result = table.select(
    data=pw.this,
    file_path=pw.this._metadata.path,
    file_size=pw.this._metadata.size,
    modified_at=pw.this._metadata.modified_at,
    created_at=pw.this._metadata.created_at,
    owner=pw.this._metadata.owner
)
```

### Glob Pattern Matching

The `path` parameter supports glob patterns to match multiple files:

```python
import pathway as pw

# Read all CSV files in a directory
table = pw.io.csv.read("/data/*.csv")

# Read all CSV files in subdirectories
table = pw.io.csv.read("/data/**/*.csv")

# Read specific log files
table = pw.io.fs.read("/logs/2023-*/*.log", format="plaintext")
```

Sources: [python/pathway/io/fs/__init__.py:56-58](). [python/pathway/io/fs/__init__.py:85-91]().

### Schema with Default Values

Default values can be specified for fields that might be missing in the source data:

```python
import pathway as pw

class UserSchema(pw.Schema):
    user_id: int = pw.column_definition(primary_key=True)
    username: str
    active: bool = pw.column_definition(default_value=True)
    score: float = pw.column_definition(default_value=0.0)
```

Sources: [python/pathway/tests/test_io.py:443-474](). [src/connectors/data_format.rs:229-248]().

## Error Handling

The connectors implement robust error handling mechanisms:

1. **Parse Errors**: When file content doesn't match the expected format, errors are logged and rows are skipped
2. **Schema Mismatches**: When data types don't match, defaults can be used or errors raised
3. **Missing Files**: In streaming mode, missing files are detected and corresponding rows are removed
4. **Malformed Data**: Malformed records are skipped with appropriate error logging

The system includes error throttling to prevent overwhelming logs with repetitive errors.

Sources: [src/connectors/mod.rs:94-95](). [src/connectors/data_format.rs:124-197]().

## Best Practices

1. **Define Schemas Explicitly**: Always define schemas to ensure type safety and proper parsing
2. **Use Appropriate Mode**: Choose "static" for one-time batch processing, "streaming" for continuous updates
3. **Provide Unique Names**: Set a unique `name` parameter for easier debugging and monitoring
4. **Handle Missing Values**: Define default values for fields that might be missing
5. **Use Metadata When Needed**: Enable `with_metadata=True` to track file origins when needed
6. **Match Connector to Format**: Use the specialized connector for each file format for optimal performance
7. **Set Appropriate Commit Duration**: Adjust `autocommit_duration_ms` for your specific use case

## Related Connectors

For other data sources, see these related connectors:

- [Cloud Storage Connectors](#3.2) - S3, Google Drive, MinIO, etc.
- [Streaming Connectors](#3.3) - Kafka, Redpanda, etc.
- [Data Lake Connectors](#3.4) - Delta Lake, Iceberg, etc.
- [HTTP and REST Connectors](#3.5) - Web APIs and services

Sources: [python/pathway/io/__init__.py:1-70]().

---

# Page: Cloud Storage Connectors

# Cloud Storage Connectors

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [integration_tests/kafka/test_simple.py](integration_tests/kafka/test_simple.py)
- [python/pathway/io/_utils.py](python/pathway/io/_utils.py)
- [python/pathway/io/csv/__init__.py](python/pathway/io/csv/__init__.py)
- [python/pathway/io/fs/__init__.py](python/pathway/io/fs/__init__.py)
- [python/pathway/io/gdrive/__init__.py](python/pathway/io/gdrive/__init__.py)
- [python/pathway/io/jsonlines/__init__.py](python/pathway/io/jsonlines/__init__.py)
- [python/pathway/io/kafka/__init__.py](python/pathway/io/kafka/__init__.py)
- [python/pathway/io/plaintext/__init__.py](python/pathway/io/plaintext/__init__.py)
- [python/pathway/io/redpanda/__init__.py](python/pathway/io/redpanda/__init__.py)

</details>



This document covers Pathway's cloud storage connectors, which enable reading data from cloud-based storage services like Google Drive and S3-compatible storage systems. These connectors integrate with Pathway's streaming data processing engine to provide real-time access to cloud-stored files.

For file system connectors that work with local storage, see [File System Connectors](#3.1). For database connectors, see [Database Connectors](#3.6).

## Overview

Cloud storage connectors in Pathway follow a consistent architecture pattern where they extend the base `ConnectorSubject` class and integrate with the core I/O system. They support both streaming and static modes, allowing for real-time monitoring of cloud storage changes or one-time batch processing.

### Cloud Storage Connector Architecture

```mermaid
graph TB
    subgraph "Cloud Storage Services"
        GDrive["Google Drive API"]
        S3["S3-Compatible Storage"]
        Azure["Azure Blob Storage"]
    end
    
    subgraph "Pathway Cloud Connectors"
        GDriveConnector["_GDriveSubject"]
        S3Connector["S3 Connectors"]
        AzureConnector["Azure Connectors"]
    end
    
    subgraph "Pathway Core I/O System"
        ConnectorSubject["ConnectorSubject"]
        PythonRead["pw.io.python.read"]
        DataStorage["api.DataStorage"]
        DataFormat["api.DataFormat"]
    end
    
    subgraph "Pathway Tables"
        Table["pw.Table"]
        BinarySchema["RawDataSchema"]
        MetadataSchema["MetadataSchema"]
    end
    
    GDrive --> GDriveConnector
    S3 --> S3Connector
    Azure --> AzureConnector
    
    GDriveConnector --> ConnectorSubject
    S3Connector --> ConnectorSubject
    AzureConnector --> ConnectorSubject
    
    ConnectorSubject --> PythonRead
    PythonRead --> DataStorage
    PythonRead --> DataFormat
    
    DataStorage --> Table
    DataFormat --> Table
    Table --> BinarySchema
    Table --> MetadataSchema
```

Sources: [python/pathway/io/gdrive/__init__.py:261-337](), [python/pathway/io/_utils.py:469-491](), [python/pathway/io/_utils.py:82-92]()

## Google Drive Connector

The Google Drive connector (`pw.io.gdrive.read`) provides access to files and folders stored in Google Drive with support for real-time monitoring and various file filtering options.

### Google Drive Connector Components

```mermaid
graph TB
    subgraph "Google Drive API Integration"
        ServiceCredentials["ServiceCredentials"]
        DriveAPI["Google Drive API v3"]
        MediaDownload["MediaIoBaseDownload"]
    end
    
    subgraph "Core Connector Classes"
        GDriveClient["_GDriveClient"]
        GDriveSubject["_GDriveSubject"]
        GDriveTree["_GDriveTree"]
        GDriveFile["GDriveFile"]
    end
    
    subgraph "File Processing"
        QueryFiles["_query()"]
        ListFiles["_ls()"]
        DownloadFiles["download()"]
        FilterFiles["_apply_filters()"]
    end
    
    subgraph "Metadata Enhancement"
        ExtendMetadata["extend_metadata()"]
        AddURL["add_url()"]
        AddPath["add_path()"]
        AddStatus["add_status()"]
        AddSeenAt["add_seen_at()"]
    end
    
    ServiceCredentials --> GDriveClient
    DriveAPI --> GDriveClient
    GDriveClient --> GDriveSubject
    GDriveClient --> GDriveTree
    
    GDriveClient --> QueryFiles
    GDriveClient --> ListFiles
    GDriveClient --> DownloadFiles
    GDriveClient --> FilterFiles
    
    ListFiles --> ExtendMetadata
    ExtendMetadata --> AddURL
    ExtendMetadata --> AddPath
    ExtendMetadata --> AddStatus
    ExtendMetadata --> AddSeenAt
    
    GDriveTree --> GDriveFile
    DownloadFiles --> MediaDownload
```

Sources: [python/pathway/io/gdrive/__init__.py:73-234](), [python/pathway/io/gdrive/__init__.py:236-259](), [python/pathway/io/gdrive/__init__.py:44-71]()

### Authentication and Configuration

The Google Drive connector requires service account credentials for authentication:

```python
def read(
    object_id: str,
    service_user_credentials_file: str,
    mode: Literal["streaming", "static"] = "streaming",
    # ... other parameters
) -> pw.Table
```

Key configuration options include:
- `object_id`: Google Drive file or folder ID to read from
- `service_user_credentials_file`: Path to service account JSON credentials
- `mode`: Either "streaming" for real-time updates or "static" for one-time read
- `object_size_limit`: Maximum file size in bytes to process
- `file_name_pattern`: Glob patterns to filter files by name
- `refresh_interval`: Polling interval for streaming mode (default: 30 seconds)

Sources: [python/pathway/io/gdrive/__init__.py:339-424]()

### File Processing and Metadata

The Google Drive connector enriches file metadata with additional fields:

| Field | Description | Source Function |
|-------|-------------|-----------------|
| `id` | Google Drive file ID | Google Drive API |
| `name` | File name | Google Drive API |
| `url` | Direct link to file | `add_url()` |
| `path` | File path (same as name) | `add_path()` |
| `seen_at` | UNIX timestamp when file was discovered | `add_seen_at()` |
| `status` | Processing status | `add_status()` |
| `size` | File size in bytes | Google Drive API |
| `mimeType` | MIME type | Google Drive API |
| `modifiedTime` | Last modification time | Google Drive API |

Sources: [python/pathway/io/gdrive/__init__.py:44-71](), [python/pathway/io/gdrive/__init__.py:33-34]()

### Streaming Mode Operation

In streaming mode, the connector continuously monitors for changes:

```mermaid
graph LR
    subgraph "Streaming Loop"
        QueryAPI["client.tree(root_id)"]
        CompareTree["tree.new_and_changed_files()"]
        DownloadFiles["client.download()"]
        UpsertData["subject.upsert()"]
        RemoveFiles["subject.remove()"]
        Sleep["time.sleep(refresh_interval)"]
    end
    
    QueryAPI --> CompareTree
    CompareTree --> DownloadFiles
    CompareTree --> RemoveFiles
    DownloadFiles --> UpsertData
    UpsertData --> Sleep
    RemoveFiles --> Sleep
    Sleep --> QueryAPI
```

Sources: [python/pathway/io/gdrive/__init__.py:303-329](), [python/pathway/io/gdrive/__init__.py:254-258]()

## S3-Compatible Storage Connectors

The codebase includes support for S3-compatible storage through various settings classes and connection utilities, though the specific connector implementations are not shown in the provided files.

### S3 Connection Settings

The system supports multiple S3-compatible storage providers:

| Storage Provider | Settings Class | Purpose |
|------------------|----------------|---------|
| AWS S3 | `AwsS3Settings` | Native AWS S3 integration |
| MinIO | `MinIOSettings` | Self-hosted S3-compatible storage |
| Wasabi | `WasabiS3Settings` | Wasabi cloud storage |
| DigitalOcean Spaces | `DigitalOceanS3Settings` | DigitalOcean's S3-compatible service |

The connection settings are processed through utility functions:

```python
def _prepare_s3_connection_settings(
    s3_connection_settings: (
        AwsS3Settings | MinIOSettings | WasabiS3Settings | DigitalOceanS3Settings | None
    ),
) -> AwsS3Settings | None
```

Sources: [python/pathway/io/_utils.py:469-480](), [python/pathway/io/_utils.py:482-491]()

## Common Connector Patterns

### Data Format Handling

Cloud storage connectors use the unified data format system:

```python
def construct_schema_and_data_format(
    format: str,
    *,
    schema: type[Schema] | None = None,
    with_metadata: bool = False,
    # ... other parameters
) -> tuple[type[Schema], api.DataFormat]
```

Supported formats include:
- `"binary"`: Raw binary data
- `"plaintext"`: UTF-8 text content
- `"only_metadata"`: Metadata only, no file content

Sources: [python/pathway/io/_utils.py:209-286]()

### Status Tracking

Cloud storage connectors track file processing status:

| Status | Description |
|--------|-------------|
| `STATUS_DOWNLOADED` | File successfully processed |
| `STATUS_SIZE_LIMIT_EXCEEDED` | File skipped due to size limit |
| `STATUS_SYMLINKS_NOT_SUPPORTED` | Symbolic links not supported |

Sources: [python/pathway/io/_utils.py:34-36]()

### Connector Subject Integration

Cloud storage connectors extend `ConnectorSubject` to integrate with Pathway's I/O system:

```python
class _GDriveSubject(ConnectorSubject):
    def __init__(self, credentials_factory, root, refresh_interval, mode, ...):
        super().__init__(datasource_name="gdrive")
    
    def run(self) -> None:
        # Implement connector-specific logic
    
    def upsert(self, file, payload):
        # Add or update file data
    
    def remove(self, file):
        # Remove file data
```

Sources: [python/pathway/io/gdrive/__init__.py:261-337]()

---

# Page: Streaming Connectors

# Streaming Connectors

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [integration_tests/kafka/test_simple.py](integration_tests/kafka/test_simple.py)
- [python/pathway/io/_utils.py](python/pathway/io/_utils.py)
- [python/pathway/io/csv/__init__.py](python/pathway/io/csv/__init__.py)
- [python/pathway/io/fs/__init__.py](python/pathway/io/fs/__init__.py)
- [python/pathway/io/gdrive/__init__.py](python/pathway/io/gdrive/__init__.py)
- [python/pathway/io/jsonlines/__init__.py](python/pathway/io/jsonlines/__init__.py)
- [python/pathway/io/kafka/__init__.py](python/pathway/io/kafka/__init__.py)
- [python/pathway/io/plaintext/__init__.py](python/pathway/io/plaintext/__init__.py)
- [python/pathway/io/redpanda/__init__.py](python/pathway/io/redpanda/__init__.py)

</details>



Streaming connectors in Pathway provide real-time data ingestion and output capabilities for message queue systems. This page covers the streaming-based connectors that handle continuous data flows from message brokers like Kafka and Redpanda, as opposed to file-based or batch processing connectors.

For file system-based streaming (watching directories for changes), see [File System Connectors](#3.1). For cloud storage connectors, see [Cloud Storage Connectors](#3.2). For database connectors, see [Database Connectors](#3.6).

## Architecture Overview

Streaming connectors in Pathway are built around the message queue paradigm, where data flows continuously through topics and partitions. The architecture supports both reading from and writing to streaming platforms with built-in support for different serialization formats and delivery guarantees.

```mermaid
graph TB
    subgraph "Streaming Sources"
        KAFKA["Kafka Cluster"]
        REDPANDA["Redpanda Cluster"]
    end
    
    subgraph "Pathway Streaming Connectors"
        KAFKA_CONN["pw.io.kafka"]
        REDPANDA_CONN["pw.io.redpanda"]
        SHARED_UTILS["MessageQueueOutputFormat"]
    end
    
    subgraph "Data Processing Pipeline"
        DATA_STORAGE["api.DataStorage"]
        DATA_FORMAT["api.DataFormat"]
        SCHEMA_PROCESSING["Schema Processing"]
        TABLE_OUTPUT["pw.Table"]
    end
    
    subgraph "Configuration"
        RDKAFKA_SETTINGS["rdkafka_settings"]
        SCHEMA_REGISTRY["SchemaRegistrySettings"]
        FORMAT_CONFIG["Format Configuration"]
    end
    
    KAFKA --> KAFKA_CONN
    REDPANDA --> REDPANDA_CONN
    REDPANDA_CONN --> KAFKA_CONN
    
    KAFKA_CONN --> DATA_STORAGE
    KAFKA_CONN --> DATA_FORMAT
    DATA_STORAGE --> SCHEMA_PROCESSING
    DATA_FORMAT --> SCHEMA_PROCESSING
    SCHEMA_PROCESSING --> TABLE_OUTPUT
    
    RDKAFKA_SETTINGS --> KAFKA_CONN
    SCHEMA_REGISTRY --> KAFKA_CONN
    FORMAT_CONFIG --> KAFKA_CONN
    
    SHARED_UTILS --> KAFKA_CONN
```

Sources: [python/pathway/io/kafka/__init__.py:1-567](), [python/pathway/io/redpanda/__init__.py:1-282](), [python/pathway/io/_utils.py:1-514]()

## Kafka Connector Implementation

The Kafka connector (`pw.io.kafka`) serves as the primary streaming connector implementation, providing comprehensive support for Apache Kafka message brokers. The connector is implemented through several key functions and classes.

### Core Functions

```mermaid
graph TB
    subgraph "Kafka Read Operations"
        READ_FUNC["kafka.read()"]
        SIMPLE_READ["kafka.simple_read()"]
        RDKAFKA_SETTINGS["rdkafka_settings dict"]
        TOPIC_CONFIG["topic specification"]
    end
    
    subgraph "Kafka Write Operations"
        WRITE_FUNC["kafka.write()"]
        OUTPUT_FORMAT["MessageQueueOutputFormat"]
        TOPIC_NAME["topic_name parameter"]
    end
    
    subgraph "Data Processing Core"
        DATA_SOURCE["GenericDataSource"]
        DATA_SINK["GenericDataSink"]
        TABLE_FROM_DS["table_from_datasource()"]
        TABLE_TO_SINK["table.to()"]
    end
    
    subgraph "Format Support"
        RAW_FORMAT["raw format"]
        JSON_FORMAT["json format"]
        PLAINTEXT_FORMAT["plaintext format"]
        DSV_FORMAT["dsv format"]
    end
    
    READ_FUNC --> DATA_SOURCE
    SIMPLE_READ --> READ_FUNC
    RDKAFKA_SETTINGS --> READ_FUNC
    TOPIC_CONFIG --> READ_FUNC
    
    WRITE_FUNC --> DATA_SINK
    OUTPUT_FORMAT --> WRITE_FUNC
    TOPIC_NAME --> WRITE_FUNC
    
    DATA_SOURCE --> TABLE_FROM_DS
    TABLE_TO_SINK --> DATA_SINK
    
    RAW_FORMAT --> READ_FUNC
    JSON_FORMAT --> READ_FUNC
    PLAINTEXT_FORMAT --> READ_FUNC
    DSV_FORMAT --> WRITE_FUNC
```

Sources: [python/pathway/io/kafka/__init__.py:27-256](), [python/pathway/io/kafka/__init__.py:357-560]()

The `kafka.read()` function accepts `rdkafka_settings` as its primary configuration mechanism, allowing fine-grained control over Kafka connection parameters including authentication, partitioning, and consumer group management. The `simple_read()` function provides a simplified interface that only requires server address and topic name.

### Data Format Support

| Format | Read Support | Write Support | Description |
|--------|-------------|---------------|-------------|
| `raw` | Yes | Yes | Binary data without UTF-8 parsing |
| `plaintext` | Yes | Yes | UTF-8 decoded string data |
| `json` | Yes | Yes | JSON objects mapped to schema fields |
| `dsv` | No | Yes | Delimiter-separated values for output |

Sources: [python/pathway/io/kafka/__init__.py:29-48](), [python/pathway/io/kafka/__init__.py:360-374]()

### Schema Registry Integration

The Kafka connector supports Confluent Schema Registry through the `SchemaRegistrySettings` class, enabling schema evolution and validation for structured data formats.

```mermaid
graph LR
    subgraph "Schema Registry Components"
        SCHEMA_SETTINGS["SchemaRegistrySettings"]
        SCHEMA_HEADER["SchemaRegistryHeader"]
        REGISTRY_URLS["registry URLs"]
        TIMEOUT_CONFIG["timeout configuration"]
    end
    
    subgraph "Kafka Operations"
        READ_WITH_SCHEMA["kafka.read() with schema_registry_settings"]
        WRITE_WITH_SCHEMA["kafka.write() with schema_registry_settings"]
        SUBJECT_PARAM["subject parameter"]
    end
    
    SCHEMA_SETTINGS --> READ_WITH_SCHEMA
    SCHEMA_SETTINGS --> WRITE_WITH_SCHEMA
    REGISTRY_URLS --> SCHEMA_SETTINGS
    TIMEOUT_CONFIG --> SCHEMA_SETTINGS
    SUBJECT_PARAM --> WRITE_WITH_SCHEMA
```

Sources: [python/pathway/io/kafka/__init__.py:36](), [python/pathway/io/kafka/__init__.py:366](), [integration_tests/kafka/test_simple.py:667-734]()

## Redpanda Connector

The Redpanda connector (`pw.io.redpanda`) provides a thin wrapper around the Kafka connector, since Redpanda is Kafka API-compatible. This design allows users to work with Redpanda clusters using familiar Kafka semantics while maintaining code clarity.

```mermaid
graph TB
    subgraph "Redpanda Interface"
        REDPANDA_READ["redpanda.read()"]
        REDPANDA_WRITE["redpanda.write()"]
        REDPANDA_SETTINGS["rdkafka_settings"]
    end
    
    subgraph "Kafka Implementation"
        KAFKA_READ["kafka.read()"]
        KAFKA_WRITE["kafka.write()"]
        KAFKA_CORE["Kafka core logic"]
    end
    
    subgraph "Shared Components"
        SCHEMA_REGISTRY_SHARED["SchemaRegistrySettings"]
        FORMAT_SUPPORT["Format support"]
        CONNECTION_MGMT["Connection management"]
    end
    
    REDPANDA_READ --> KAFKA_READ
    REDPANDA_WRITE --> KAFKA_WRITE
    REDPANDA_SETTINGS --> KAFKA_READ
    REDPANDA_SETTINGS --> KAFKA_WRITE
    
    KAFKA_READ --> KAFKA_CORE
    KAFKA_WRITE --> KAFKA_CORE
    
    SCHEMA_REGISTRY_SHARED --> KAFKA_CORE
    FORMAT_SUPPORT --> KAFKA_CORE
    CONNECTION_MGMT --> KAFKA_CORE
```

Sources: [python/pathway/io/redpanda/__init__.py:17-192](), [python/pathway/io/redpanda/__init__.py:271-281]()

The Redpanda connector supports the same data formats as Kafka (`raw`, `csv`, `json`) for reading, but currently only supports `json` format for writing operations.

## Message Queue Output Processing

Streaming connectors share common output processing logic through the `MessageQueueOutputFormat` class, which handles serialization, key extraction, header management, and topic routing for outbound messages.

```mermaid
graph TB
    subgraph "MessageQueueOutputFormat"
        CONSTRUCT["MessageQueueOutputFormat.construct()"]
        KEY_FIELD["key_field_index"]
        HEADER_FIELDS["header_fields"]
        TOPIC_INDEX["topic_name_index"]
        DATA_FORMAT_OUT["data_format"]
    end
    
    subgraph "Column Processing"
        COLUMN_REF["ColumnReference"]
        FIELD_EXTRACTION["add_column_reference_to_extract()"]
        SELECTION_LIST["selection_list"]
        FIELD_INDICES["field_indices"]
    end
    
    subgraph "Format Handling"
        JSON_DSV["json/dsv formats"]
        RAW_PLAINTEXT["raw/plaintext formats"]
        VALUE_FIELDS["_format_output_value_fields()"]
        SINGLE_COLUMN["single_column format"]
    end
    
    CONSTRUCT --> KEY_FIELD
    CONSTRUCT --> HEADER_FIELDS
    CONSTRUCT --> TOPIC_INDEX
    CONSTRUCT --> DATA_FORMAT_OUT
    
    COLUMN_REF --> FIELD_EXTRACTION
    FIELD_EXTRACTION --> SELECTION_LIST
    FIELD_EXTRACTION --> FIELD_INDICES
    
    JSON_DSV --> VALUE_FIELDS
    RAW_PLAINTEXT --> SINGLE_COLUMN
    VALUE_FIELDS --> DATA_FORMAT_OUT
    SINGLE_COLUMN --> DATA_FORMAT_OUT
```

Sources: [python/pathway/io/_utils.py:303-441]()

### Key and Header Management

The output format system allows flexible specification of message keys and headers through `ColumnReference` objects, enabling users to control message partitioning and metadata transmission.

| Component | Purpose | Configuration |
|-----------|---------|---------------|
| `key` | Message partitioning key | `ColumnReference` to source column |
| `headers` | Additional message metadata | Iterable of `ColumnReference` objects |
| `topic_name` | Dynamic topic routing | `ColumnReference` for topic selection |

Sources: [python/pathway/io/_utils.py:319-342](), [integration_tests/kafka/test_simple.py:274-334]()

## Configuration and Connection Management

Streaming connectors use `rdkafka_settings` dictionaries to configure connection parameters, authentication, and consumer/producer behavior. This follows the librdkafka configuration format, providing access to the full range of Kafka client options.

### Common Configuration Parameters

| Parameter | Purpose | Example |
|-----------|---------|---------|
| `bootstrap.servers` | Kafka broker addresses | `"localhost:9092"` |
| `security.protocol` | Authentication protocol | `"sasl_ssl"` |
| `sasl.mechanism` | SASL mechanism | `"PLAIN"`, `"SCRAM-SHA-256"` |
| `group.id` | Consumer group identifier | Generated UUID or custom string |
| `auto.offset.reset` | Initial offset behavior | `"beginning"`, `"end"` |

Sources: [python/pathway/io/kafka/__init__.py:121-129](), [python/pathway/io/kafka/__init__.py:337-341](), [integration_tests/kafka/test_simple.py:442-449]()

### Advanced Features

Streaming connectors support several advanced features for production deployments:

- **Parallel Readers**: Multiple reader instances for high-throughput scenarios
- **Timestamp-based Seeking**: Starting consumption from specific timestamps
- **Backlog Management**: Memory-aware processing limits
- **Persistence Integration**: Connector state snapshots for recovery

Sources: [python/pathway/io/kafka/__init__.py:94-106](), [python/pathway/io/kafka/__init__.py:242-244](), [integration_tests/kafka/test_simple.py:458-490]()

## Integration with Pathway Engine

Streaming connectors integrate with the core Pathway engine through the standard `DataSource` and `DataSink` abstractions, enabling seamless composition with other connector types and processing operations.

```mermaid
graph TB
    subgraph "Engine Integration"
        GENERIC_DS["GenericDataSource"]
        GENERIC_SINK["GenericDataSink"]
        DATA_STORAGE_API["api.DataStorage"]
        DATA_FORMAT_API["api.DataFormat"]
    end
    
    subgraph "Streaming Specifics"
        KAFKA_STORAGE["storage_type: kafka"]
        COMMIT_DURATION["autocommit_duration_ms"]
        PARALLEL_READERS_PARAM["parallel_readers"]
        START_TIMESTAMP["start_from_timestamp_ms"]
    end
    
    subgraph "Table Operations"
        TABLE_FROM_DS_FUNC["table_from_datasource()"]
        TABLE_TO_SINK["table.to()"]
        PATHWAY_TABLE["pw.Table"]
    end
    
    GENERIC_DS --> DATA_STORAGE_API
    GENERIC_DS --> DATA_FORMAT_API
    GENERIC_SINK --> DATA_STORAGE_API
    GENERIC_SINK --> DATA_FORMAT_API
    
    KAFKA_STORAGE --> DATA_STORAGE_API
    COMMIT_DURATION --> GENERIC_DS
    PARALLEL_READERS_PARAM --> DATA_STORAGE_API
    START_TIMESTAMP --> DATA_STORAGE_API
    
    GENERIC_DS --> TABLE_FROM_DS_FUNC
    TABLE_FROM_DS_FUNC --> PATHWAY_TABLE
    PATHWAY_TABLE --> TABLE_TO_SINK
    TABLE_TO_SINK --> GENERIC_SINK
```

Sources: [python/pathway/io/kafka/__init__.py:224-256](), [python/pathway/io/kafka/__init__.py:542-559](), [python/pathway/io/_utils.py:241-245]()

The streaming connectors leverage Pathway's incremental processing capabilities, ensuring that new messages trigger only the necessary downstream computations rather than full recomputation of results.

---

# Page: Data Lake Connectors

# Data Lake Connectors

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/2.developers/4.user-guide/20.connect/30.connectors-in-pathway.md](docs/2.developers/4.user-guide/20.connect/30.connectors-in-pathway.md)
- [integration_tests/iceberg/test_iceberg.py](integration_tests/iceberg/test_iceberg.py)
- [integration_tests/s3/test_s3_deltalake.py](integration_tests/s3/test_s3_deltalake.py)
- [python/pathway/internals/_io_helpers.py](python/pathway/internals/_io_helpers.py)
- [python/pathway/io/iceberg/__init__.py](python/pathway/io/iceberg/__init__.py)
- [src/connectors/data_lake/delta.rs](src/connectors/data_lake/delta.rs)
- [src/connectors/data_lake/iceberg.rs](src/connectors/data_lake/iceberg.rs)
- [src/connectors/data_lake/mod.rs](src/connectors/data_lake/mod.rs)
- [src/connectors/data_lake/writer.rs](src/connectors/data_lake/writer.rs)
- [tests/integration/test_arrow.rs](tests/integration/test_arrow.rs)
- [tests/integration/test_deltalake.rs](tests/integration/test_deltalake.rs)

</details>



This page describes Pathway's connectors for data lake technologies, focusing on Delta Lake and Apache Iceberg integrations. These connectors enable reading from and writing to data lake tables with support for both local and cloud storage options.

For information about other connectors, see:
- [File System Connectors](#3.1) for CSV, JSON, and other file formats
- [Cloud Storage Connectors](#3.2) for S3, GDrive, and similar technologies
- [Streaming Connectors](#3.3) for Kafka and other message brokers

## Architecture Overview

Data Lake connectors in Pathway are implemented as specialized connectors that integrate with popular open data formats like Delta Lake and Apache Iceberg. They bridge the gap between Pathway's internal data representation and the columnar storage formats used by data lakes.

### Where Data Lake Connectors Fit

```mermaid
graph TB
    subgraph "Pathway System"
        PyAPI["Python API Layer"]
        Engine["Rust Engine"]
        
        subgraph "Connector System"
            ConnectorFramework["Connector Framework"]
            
            subgraph "Data Connectors"
                style DataLakeConnectors fill:#f9f9f9,stroke:#333,stroke-width:2px
                DataLakeConnectors["Data Lake Connectors"]
                FileConnectors["File Connectors"]
                StreamingConnectors["Streaming Connectors"]
                DatabaseConnectors["Database Connectors"]
            end
        end
    end
    
    subgraph "Storage Layer"
        LocalFS["Local Filesystem"]
        S3["AWS S3/MinIO/Cloud Storage"]
        HDFS["HDFS"]
    end
    
    subgraph "Data Lake Technologies"
        DeltaLake["Delta Lake"]
        Iceberg["Apache Iceberg"]
    end
    
    PyAPI --> Engine
    Engine --> ConnectorFramework
    ConnectorFramework --> DataLakeConnectors
    
    DataLakeConnectors --> DeltaLake
    DataLakeConnectors --> Iceberg
    
    DeltaLake --> LocalFS
    DeltaLake --> S3
    DeltaLake --> HDFS
    
    Iceberg --> LocalFS
    Iceberg --> S3
    Iceberg --> HDFS
```

Sources: [src/connectors/data_lake/mod.rs:1-30](), [python/pathway/io/deltalake/__init__.py:1-30]()

### Data Lake Connector Components

```mermaid
graph TD
    subgraph "Python API Layer"
        DeltaLakeRead["pw.io.deltalake.read()"]
        DeltaLakeWrite["pw.io.deltalake.write()"]
        IcebergRead["pw.io.iceberg.read()"]
        IcebergWrite["pw.io.iceberg.write()"]
    end

    subgraph "Rust Implementation"
        DataLakeModule["connectors::data_lake"]
        DeltaReader["DeltaTableReader"]
        DeltaWriter["DeltaBatchWriter"]
        IcebergReader["IcebergReader"]
        IcebergWriter["IcebergBatchWriter"]
        LakeWriter["LakeWriter"]
        ObjectDownloader["ObjectDownloader"]
    end

    subgraph "Core Conversion Functions"
        ParquetToValues["parquet_row_into_values_map()"]
        ColumnsToValues["columns_into_pathway_values()"]
        ArrowRecordBatch["ArrowRecordBatch"]
        TypeMappingFns["delta_table_type() / iceberg_type()"]
    end

    DeltaLakeRead --> DeltaReader
    DeltaLakeWrite --> DeltaWriter
    IcebergRead --> IcebergReader
    IcebergWrite --> IcebergWriter
    
    DeltaWriter --> LakeWriter
    IcebergWriter --> LakeWriter
    DeltaReader --> ObjectDownloader
    
    DeltaReader --> ParquetToValues
    IcebergReader --> ColumnsToValues
    DeltaWriter --> ArrowRecordBatch
    IcebergWriter --> ArrowRecordBatch
    
    LakeWriter --> ArrowRecordBatch
    ArrowRecordBatch --> TypeMappingFns
    ParquetToValues --> TypeMappingFns
```

Sources: [src/connectors/data_lake/delta.rs:204-233](), [src/connectors/data_lake/delta.rs:655-770](), [src/connectors/data_lake/iceberg.rs:227-287](), [src/connectors/data_lake/iceberg.rs:358-399](), [src/connectors/data_lake/writer.rs:9-31](), [src/connectors/data_lake/mod.rs:107-122]()

## Delta Lake Connector

Delta Lake is an open-source storage layer that brings ACID transactions to big data workloads. Pathway provides both read and write capabilities for Delta Lake tables.

### Reading from Delta Lake

The `DeltaTableReader` class in Pathway allows you to stream changes from a Delta Lake table as they occur. It supports both local file system and S3-compatible storage backends.

```python
import pathway as pw

class UserSchema(pw.Schema):
    user_id: int = pw.column_definition(primary_key=True)
    name: str

# Local Delta Lake table
table = pw.io.deltalake.read(
    "./my_delta_table",
    schema=UserSchema,
    mode="streaming"
)

# S3-based Delta Lake table
s3_table = pw.io.deltalake.read(
    "s3://my-bucket/delta_table",
    schema=UserSchema,
    mode="streaming", 
    s3_connection_settings=pw.io.s3.AwsS3Settings(
        access_key="...",
        secret_access_key="..."
    )
)
```

The `DeltaTableReader` supports:
- Schema inference from table metadata
- Streaming mode for continuous updates via `ConnectorMode`
- Static mode for one-time reads  
- Timestamp-based replay using `start_from_timestamp_ms`
- Backfilling with `BackfillingThreshold` filters
- Various S3-compatible storage backends via `ObjectDownloader`

Sources: [src/connectors/data_lake/delta.rs:655-771](), [src/connectors/data_lake/delta.rs:677-686](), [src/connectors/data_lake/delta.rs:712-755]()

### Writing to Delta Lake

The `DeltaBatchWriter` class allows you to stream changes from a Pathway table to a Delta Lake table through the `LakeWriter` wrapper.

```python
import pathway as pw

# Define a Pathway table
table = pw.demo.demo_table()

# Write to a local Delta Lake table
pw.io.deltalake.write(
    table,
    "./output_delta_table"
)

# Write to an S3-based Delta Lake table with partitioning
pw.io.deltalake.write(
    table,
    "s3://my-bucket/delta_table",
    s3_connection_settings=pw.io.s3.AwsS3Settings(
        access_key="...",
        secret_access_key="..."
    ),
    partition_columns=["date_column"]
)
```

Key features of the `DeltaBatchWriter`:
- Schema metadata preservation via `MetadataPerColumn`
- Support for partitioning with `partition_columns` parameter
- Schema compatibility checking via `ensure_schema_compliance()`
- ACID transaction guarantees through Delta Lake protocol
- Support for both local and S3 storage via `storage_options`
- Automatic table optimization via `DeltaOptimizerRule`

Sources: [src/connectors/data_lake/delta.rs:204-234](), [src/connectors/data_lake/delta.rs:236-305](), [src/connectors/data_lake/delta.rs:308-355](), [src/connectors/data_lake/writer.rs:9-31]()

## Apache Iceberg Connector

Apache Iceberg is a high-performance table format for huge analytic datasets. Pathway provides both read and write capabilities for Iceberg tables.

### Reading from Iceberg

The `IcebergReader` class in Pathway allows you to stream data from an Iceberg table using REST catalog implementations.

```python
import pathway as pw

class UserSchema(pw.Schema):
    user_id: int = pw.column_definition(primary_key=True)
    name: str

# Reading from Iceberg with REST catalog
table = pw.io.iceberg.read(
    catalog_uri="http://iceberg-catalog:8181",
    namespace=["default"],
    table_name="users",
    schema=UserSchema,
    mode="streaming"
)

# Reading from Iceberg with S3 warehouse
s3_table = pw.io.iceberg.read(
    catalog_uri="http://iceberg-catalog:8181",
    namespace=["default"],
    table_name="users",
    schema=UserSchema,
    mode="streaming",
    warehouse="s3://my-bucket/warehouse",
    s3_connection_settings=pw.io.s3.AwsS3Settings(
        region="us-east-1",
        access_key="...",
        secret_access_key="..."
    )
)
```

The `IcebergReader` implementation:
- Uses `RestCatalog` for catalog access
- Tracks snapshot changes via `FileScanTask` monitoring
- Compares table plans using `FileScanTaskDescriptor`
- Generates `ReadResult` events for data changes
- Supports seek operations using `IcebergSnapshotId`

Sources: [src/connectors/data_lake/iceberg.rs:358-399](), [src/connectors/data_lake/iceberg.rs:402-475](), [src/connectors/data_lake/iceberg.rs:527-575](), [python/pathway/io/iceberg/__init__.py:26-42]()

### Writing to Iceberg

The `IcebergBatchWriter` class allows you to stream changes from a Pathway table to an Iceberg table using REST catalog.

```python
import pathway as pw

# Define a Pathway table
table = pw.demo.demo_table()

# Write to an Iceberg table with REST catalog
pw.io.iceberg.write(
    table,
    catalog_uri="http://iceberg-catalog:8181",
    namespace=["default"],
    table_name="output_table"
)

# Write to an Iceberg table with S3 warehouse
pw.io.iceberg.write(
    table,
    catalog_uri="http://iceberg-catalog:8181",
    namespace=["default"], 
    table_name="output_table",
    warehouse="s3://my-bucket/warehouse",
    s3_connection_settings=pw.io.s3.AwsS3Settings(
        region="us-east-1",
        access_key="...",
        secret_access_key="..."
    )
)
```

Key features of the `IcebergBatchWriter`:
- Uses `IcebergDBParams` and `IcebergTableParams` for configuration
- `RestCatalog` integration for table management
- Schema creation via `IcebergTableParams::build_schema()`
- Type conversion through `iceberg_type()` function
- Transaction-based writes with `DataFileWriterBuilder`
- Automatic namespace and table creation

Sources: [src/connectors/data_lake/iceberg.rs:227-257](), [src/connectors/data_lake/iceberg.rs:289-314](), [src/connectors/data_lake/iceberg.rs:114-164](), [src/connectors/data_lake/iceberg.rs:166-224](), [python/pathway/io/iceberg/__init__.py:152-165]()

## Type Mapping

Data lake formats use Apache Arrow and Parquet for storage, requiring type mapping between Pathway types and Arrow/Parquet types.

### Pathway to Arrow/Parquet Type Mapping

| Pathway Type | Arrow/Parquet Type | Notes |
|--------------|-------------------|-------|
| `pw.Int` | Int64 | 64-bit integers |
| `pw.Float` | Float64 | 64-bit floating point |
| `pw.String` | String/UTF8 | UTF-8 encoded strings |
| `pw.Bool` | Boolean | Boolean values |
| `pw.Bytes` | Binary | Binary data with Base64 encoding |
| `pw.DateTimeUtc` | Timestamp(Microsecond, UTC) | UTC timestamps |
| `pw.DateTimeNaive` | Timestamp(Microsecond) | Timezone-naive timestamps |
| `pw.Duration` | Duration(Microsecond) | Time durations |
| `pw.Array` | List | Arrays with proper shape metadata |
| `pw.Json` | String | JSON serialized to string |
| `pw.Pointer` | String | Pointers serialized as strings |

Sources: [src/connectors/data_lake/mod.rs:73-153](), [src/connectors/data_lake/writer.rs:129-237]()

### Type Conversion Flow

```mermaid
graph TB
    subgraph "Pathway Types"
        PWValue["Value"]
        PWType["Type"]
        PWSchema["Schema"]
    end
    
    subgraph "Delta Lake Conversion"
        DeltaTypeConv["DeltaBatchWriter::delta_table_type()"]
        ParquetRowToMap["parquet_row_into_values_map()"]
        ParquetValueConv["parquet_value_into_pathway_value()"]
    end
    
    subgraph "Iceberg Conversion"
        IcebergTypeConv["IcebergTableParams::iceberg_type()"]
        ColumnsToValues["columns_into_pathway_values()"]
        ColumnToValues["column_into_pathway_values()"]
    end
    
    subgraph "Arrow/Parquet Storage"
        ArrowRecordBatch["ArrowRecordBatch"]
        ParquetRow["ParquetRow"]
        DeltaTableKernelType["DeltaTableKernelType"]
        IcebergType["IcebergType"]
    end
    
    PWType --> DeltaTypeConv
    PWType --> IcebergTypeConv
    DeltaTypeConv --> DeltaTableKernelType
    IcebergTypeConv --> IcebergType
    
    ParquetRow --> ParquetRowToMap
    ParquetRowToMap --> ParquetValueConv
    ParquetValueConv --> PWValue
    
    ArrowRecordBatch --> ColumnsToValues
    ColumnsToValues --> ColumnToValues
    ColumnToValues --> PWValue
```

Sources: [src/connectors/data_lake/delta.rs:357-428](), [src/connectors/data_lake/iceberg.rs:192-223](), [src/connectors/data_lake/mod.rs:107-122](), [src/connectors/data_lake/mod.rs:272-291](), [src/connectors/data_lake/mod.rs:294-442]()

## Schema Handling

Both Delta Lake and Iceberg connectors provide sophisticated schema handling capabilities.

### Schema Inference

Delta Lake tables created by Pathway store schema metadata in special column properties, allowing the connector to infer the schema when reading:

```python
# Create a table with schema
pw.io.deltalake.write(my_table, uri="./delta_table")

# Later, read without specifying schema
inferred_table = pw.io.deltalake.read(uri="./delta_table")  # Schema inferred automatically
```

Sources: [python/pathway/io/deltalake/__init__.py:162-185]()

### Schema Validation

When writing to an existing table, the connectors validate schema compatibility:

1. For Delta Lake, field types are checked for compatibility
2. For Iceberg, both field types and nullability are validated
3. Both connectors provide clear error messages for incompatible schemas

Sources: [src/connectors/data_lake/delta.rs:56-124]()

## Advanced Features

### Partitioning

Both Delta Lake and Iceberg connectors support table partitioning:

```python
# Write to Delta Lake with partitioning
pw.io.deltalake.write(
    table,
    uri="./delta_table",
    partition_columns=["date_column", "region"]
)

# Write to Iceberg with partitioning
pw.io.iceberg.write(
    table,
    catalog_uri="http://iceberg-catalog:8181",
    table_namespace="default",
    table_name="users",
    partition_by=["date_column", "region"]
)
```

Partitioning improves query performance by organizing data based on specific columns.

Sources: [python/pathway/io/deltalake/__init__.py:286-288]()

### Backfilling and Time-based Filtering

Delta Lake connector supports reading from a specific timestamp:

```python
import time
import pathway as pw

# Read changes from a specific timestamp
start_ts = int(time.time() * 1000) - 3600000  # One hour ago
table = pw.io.deltalake.read(
    uri="./delta_table",
    schema=UserSchema,
    start_from_timestamp_ms=start_ts
)
```

This allows replaying historical data or backfilling from a specific point in time.

Sources: [python/pathway/io/deltalake/__init__.py:89-91]()

### Storage Options

Both connectors support multiple storage backends:

| Storage Backend | Delta Lake | Iceberg | Configuration |
|-----------------|------------|---------|---------------|
| Local Filesystem | ✅ | ✅ | Direct path |
| AWS S3 | ✅ | ✅ | `s3://` URI + credentials |
| MinIO | ✅ | ✅ | Custom endpoint + credentials |
| Digital Ocean Spaces | ✅ | ✅ | Custom endpoint + credentials |
| Wasabi | ✅ | ✅ | Custom endpoint + credentials |

Sources: [python/pathway/io/deltalake/__init__.py:83-88](), [integration_tests/s3/test_s3_deltalake.py:22-48]()

## Usage Patterns and Best Practices

### Reading in Streaming vs Static Mode

The Delta Lake and Iceberg connectors support two reading modes:

1. **Streaming mode** (default): Continually monitors for updates to the table
   ```python
   # Streaming mode - monitors for changes
   table = pw.io.deltalake.read(uri="./delta_table", schema=Schema, mode="streaming")
   ```

2. **Static mode**: Reads the current state and exits
   ```python
   # Static mode - reads once and exits
   table = pw.io.deltalake.read(uri="./delta_table", schema=Schema, mode="static")
   ```

Sources: [python/pathway/io/deltalake/__init__.py:78-83]()

### Schema Evolution Considerations

When evolving schemas over time:

1. Adding new optional columns is safe
2. Removing columns requires updating the schema on both read and write sides
3. Changing column types should be avoided or carefully validated
4. For Delta Lake, explicitly provide primary key fields for non-append-only tables

Sources: [src/connectors/data_lake/delta.rs:56-124]()

### Performance Optimization

For best performance with data lake connectors:

1. Use appropriate partitioning strategies for large datasets
2. Consider using streaming mode for real-time updates
3. For Delta Lake, specify a schema rather than relying on inference for critical paths
4. For large S3-based tables, configure appropriate timeouts and retries

Sources: [python/pathway/io/deltalake/__init__.py:78-91]()

## Integration with Other Pathway Components

Data lake connectors integrate seamlessly with other Pathway components:

```mermaid
graph TB
    subgraph "Data Sources"
        Kafka["Kafka"]
        S3Files["S3 Files"]
        RDBMS["Databases"]
    end
    
    subgraph "Pathway Processing"
        Tables["Pathway Tables"]
        Transformations["Transformations"]
        JoinOps["Join Operations"]
    end
    
    subgraph "Data Lakes (Sink)"
        DeltaLake["Delta Lake"]
        Iceberg["Apache Iceberg"]
    end
    
    Kafka --> Tables
    S3Files --> Tables
    RDBMS --> Tables
    
    Tables --> Transformations
    Transformations --> JoinOps
    JoinOps --> Tables
    
    Tables --> DeltaLake
    Tables --> Iceberg
    
    subgraph "Data Lakes (Source)"
        DeltaLakeSource["Delta Lake"]
        IcebergSource["Apache Iceberg"]
    end
    
    DeltaLakeSource --> Tables
    IcebergSource --> Tables
```

This enables powerful data pipelines that combine real-time processing with data lake storage:

1. Ingest data from various sources (Kafka, S3, databases)
2. Process and transform with Pathway operations
3. Store results in Delta Lake or Iceberg for analytics and historical analysis
4. Read from data lakes for further processing or enrichment

Sources: [python/pathway/io/__init__.py:1-69](), [CHANGELOG.md:47-52]()

---

# Page: HTTP and REST Connectors

# HTTP and REST Connectors

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [integration_tests/kafka/test_backfilling.py](integration_tests/kafka/test_backfilling.py)
- [integration_tests/webserver/test_rest_connector.py](integration_tests/webserver/test_rest_connector.py)
- [python/pathway/io/debezium/__init__.py](python/pathway/io/debezium/__init__.py)
- [python/pathway/io/http/__init__.py](python/pathway/io/http/__init__.py)
- [python/pathway/io/http/_server.py](python/pathway/io/http/_server.py)
- [python/pathway/io/sqlite/__init__.py](python/pathway/io/sqlite/__init__.py)
- [python/pathway/tests/test_openapi_schema_generation.py](python/pathway/tests/test_openapi_schema_generation.py)

</details>



This document covers the HTTP and REST connectors in Pathway, which enable bidirectional communication with HTTP services. These connectors allow Pathway to both consume data from external HTTP APIs (client mode) and expose Pathway's data processing capabilities as HTTP endpoints (server mode).

## Overview

Pathway provides two main types of HTTP connectivity:

1. **HTTP Client** - For consuming data from external HTTP/REST services
2. **REST Server** - For exposing Pathway tables as REST API endpoints

These connectors complement Pathway's other data connectors (see [Data Connectors](#3)) by providing HTTP-specific functionality.

```mermaid
graph TD
    subgraph "HTTP/REST Connectivity"
        subgraph "Client Mode"
            HttpRead["pw.io.http.read()"]
            HttpStreamingSubject["HttpStreamingSubject"]
        end

        subgraph "Server Mode"
            RestConnector["pw.io.http.rest_connector()"]
            PathwayWebserver["PathwayWebserver"]
            EndpointDocs["EndpointDocumentation"]
        end
    end

    ExternalAPI["External HTTP API"] -- "HTTP Request/Response" --> HttpRead
    HttpStreamingSubject --> HttpRead

    Client["HTTP Client"] -- "API Request" --> RestConnector
    RestConnector -- "Response" --> Client
    RestConnector --> PathwayWebserver
    EndpointDocs --> PathwayWebserver
    
    subgraph "Pathway Core"
        Table["pw.Table"]
    end
    
    HttpRead --> Table
    Table --> RestConnector
```

Sources: [python/pathway/io/http/__init__.py:1-72]()/[python/pathway/io/http/_server.py:1-88]()

## HTTP Client Connector

The HTTP client connector allows Pathway to read data from HTTP services, handling the HTTP request/response cycle and transforming the responses into Pathway tables.

### Key Features

- Support for common HTTP methods (GET, POST, PUT, etc.)
- Configurable headers, payloads, and timeouts
- Automatic retry logic with customizable policies
- Flexible response handling (JSON, raw text, binary data)
- Streaming capability for long-running connections

### Usage

The main entry point is the `pw.io.http.read()` function:

```python
table = pw.io.http.read(
    url="https://api.example.com/data",
    schema=MySchema,
    method="GET",
    headers={"Authorization": "Bearer token"},
    format="json"
)
```

### HTTP Request Flow

```mermaid
sequenceDiagram
    participant PWApp as "Pathway Application"
    participant HttpRead as "pw.io.http.read()"
    participant HttpClient as "HTTP Client"
    participant ExtAPI as "External API"
    participant PWTable as "pw.Table"
    
    PWApp->>HttpRead: Configure HTTP connection
    HttpRead->>HttpClient: Setup request
    HttpClient->>ExtAPI: Send HTTP request
    ExtAPI->>HttpClient: Return response
    HttpClient->>HttpRead: Process response
    HttpRead->>PWTable: Transform to table data
    PWTable->>PWApp: Process data in Pathway
```

Sources: [python/pathway/io/http/__init__.py:26-72]()/[python/pathway/io/http/_streaming.py]()

## REST Server Connector

The REST server connector enables exposing Pathway tables as REST API endpoints, allowing external systems to interact with Pathway's data processing capabilities through HTTP requests.

### Key Features

- Create HTTP endpoints that receive requests and return responses
- Support for multiple HTTP methods (GET, POST, PUT, etc.)
- Automatic request validation against a schema
- Configurable CORS support
- Automatic OpenAPI documentation generation
- Support for multiple endpoints on the same server

### Usage

The main entry point is the `pw.io.http.rest_connector()` function, which returns a tuple containing a table of incoming requests and a response writer function:

```python
# Create a webserver
webserver = pw.io.http.PathwayWebserver(host="127.0.0.1", port=8080)

# Create a REST endpoint
queries, response_writer = pw.io.http.rest_connector(
    webserver=webserver,
    schema=MySchema,
    route="/api/data",
    methods=["POST", "GET"]
)

# Process the incoming requests
responses = process_queries(queries)

# Send responses back to clients
response_writer(responses)
```

### REST Server Architecture

```mermaid
graph TD
    subgraph "Pathway REST Server Architecture"
        Client["HTTP Client"] -- "1. HTTP Request" --> WebServer["PathwayWebserver"]
        WebServer -- "2. Parse Request" --> RestConnector["rest_connector()"]
        RestConnector -- "3. Create Table Row" --> QueryTable["Queries Table"]
        QueryTable -- "4. Process Data" --> ResponseTable["Responses Table"]
        ResponseTable -- "5. Format Response" --> ResponseWriter["response_writer()"]
        ResponseWriter -- "6. Send Response" --> WebServer
        WebServer -- "7. HTTP Response" --> Client
        
        subgraph "Documentation"
            DocGen["OpenAPI Schema Generator"]
            EndpointDocs["EndpointDocumentation"]
            EndpointExamples["EndpointExamples"]
        end
        
        WebServer --> DocGen
        EndpointDocs --> DocGen
        EndpointExamples --> EndpointDocs
    end
```

Sources: [python/pathway/io/http/_server.py:52-230]()/[integration_tests/webserver/test_rest_connector.py:21-68]()

## Request-Response Flow

The following diagram illustrates the request-response flow when using the REST server connector:

```mermaid
sequenceDiagram
    participant Client as "HTTP Client"
    participant Server as "PathwayWebserver"
    participant Connector as "rest_connector()"
    participant QueriesTable as "Queries Table"
    participant App as "Pathway Application"
    participant ResponsesTable as "Responses Table"
    participant ResponseWriter as "response_writer()"
    
    Client->>Server: HTTP Request (POST /api/data)
    Server->>Connector: Forward Request
    Connector->>QueriesTable: Add Row with Request Data
    QueriesTable->>App: Process Request
    App->>ResponsesTable: Generate Response
    ResponsesTable->>ResponseWriter: Match Response to Request
    ResponseWriter->>Server: Send Response
    Server->>Client: HTTP Response
```

Sources: [python/pathway/io/http/_server.py:231-472]()/[integration_tests/webserver/test_rest_connector.py:69-142]()

## OpenAPI Documentation

Pathway automatically generates OpenAPI documentation for REST endpoints. This documentation describes the API endpoints, request/response schemas, and example values.

### Key Features

- Automatic schema generation based on Pathway schemas
- Support for endpoint descriptions, summaries, and tags
- Custom examples for request payloads
- Proper type mapping from Pathway types to OpenAPI types

### Configuration

The documentation can be customized using the `EndpointDocumentation` and `EndpointExamples` classes:

```python
# Create example documentation
examples = pw.io.http.EndpointExamples()
examples.add_example(
    id="default",
    summary="A simple query",
    values={"query": "example", "user": "pathway"}
)

# Create endpoint documentation
docs = pw.io.http.EndpointDocumentation(
    summary="Query API",
    description="API for processing text queries",
    tags=["api", "query"],
    examples=examples
)

# Create REST endpoint with documentation
queries, response_writer = pw.io.http.rest_connector(
    webserver=webserver,
    schema=MySchema,
    documentation=docs
)
```

### OpenAPI Schema Generation

```mermaid
graph TD
    subgraph "OpenAPI Schema Generation Process"
        RestConnector["rest_connector()"] -- "Configures" --> WebServer["PathwayWebserver"]
        InputSchema["Schema Definition"] --> SchemaAnalyzer["Schema Analyzer"]
        SchemaAnalyzer -- "Extracts Types" --> TypeMapper["Type Mapper"]
        TypeMapper -- "Maps to OpenAPI Types" --> OpenAPIGen["OpenAPI Generator"]
        
        EndpointDocs["EndpointDocumentation"] --> OpenAPIGen
        EndpointExamples["EndpointExamples"] --> EndpointDocs
        
        OpenAPIGen -- "Generates" --> OpenAPIDoc["OpenAPI Document"]
        WebServer -- "Uses" --> OpenAPIDoc
        WebServer -- "Exposes" --> SchemaEndpoint["/_schema Endpoint"]
    end
```

Sources: [python/pathway/io/http/_server.py:89-222]()/[python/pathway/tests/test_openapi_schema_generation.py:8-62]()

## Example: Creating a REST API

Here's a complete example of creating a simple REST API with Pathway:

```python
import pathway as pw

# Define the input schema
class QuerySchema(pw.Schema):
    query: str
    user: str = pw.column_definition(default_value="anonymous")

# Create a webserver
webserver = pw.io.http.PathwayWebserver(host="127.0.0.1", port=8080)

# Create a REST endpoint
queries, response_writer = pw.io.http.rest_connector(
    webserver=webserver,
    schema=QuerySchema,
    route="/api/query"
)

# Process the queries
responses = queries.select(
    query_id=queries.id,
    result=pw.apply(lambda q: q.upper(), queries.query),
    user=queries.user
)

# Send responses back to clients
response_writer(responses)

# Run the Pathway application
pw.run()
```

In this example:
1. We define a schema for incoming queries
2. We create a webserver and a REST endpoint
3. We process the queries by converting them to uppercase
4. We send the responses back to the clients

Sources: [integration_tests/webserver/test_rest_connector.py:21-68]()/[python/pathway/io/http/_server.py:473-602]()

## Advanced Features

### Multiple Endpoints

Pathway supports hosting multiple endpoints on the same webserver:

```python
webserver = pw.io.http.PathwayWebserver(host="127.0.0.1", port=8080)

# Create first endpoint
queries1, response_writer1 = pw.io.http.rest_connector(
    webserver=webserver,
    schema=Schema1,
    route="/api/endpoint1"
)

# Create second endpoint
queries2, response_writer2 = pw.io.http.rest_connector(
    webserver=webserver,
    schema=Schema2,
    route="/api/endpoint2"
)
```

### CORS Support

Cross-Origin Resource Sharing (CORS) can be enabled for endpoints:

```python
webserver = pw.io.http.PathwayWebserver(host="127.0.0.1", port=8080)

queries, response_writer = pw.io.http.rest_connector(
    webserver=webserver,
    schema=MySchema,
    enable_cors=True
)
```

### Request Validation

You can provide a custom validator function to validate incoming requests:

```python
def validate_request(payload):
    if "forbidden_word" in payload.get("query", ""):
        raise ValueError("Request contains forbidden words")
    return payload

queries, response_writer = pw.io.http.rest_connector(
    webserver=webserver,
    schema=MySchema,
    request_validator=validate_request
)
```

### Caching

REST connector supports caching responses for improved performance:

```python
queries, response_writer = pw.io.http.rest_connector(
    webserver=webserver,
    schema=MySchema,
    cache_strategy=pw.udfs.InMemoryCache(max_size=1000)
)
```

Sources: [python/pathway/io/http/_server.py:603-811]()/[integration_tests/webserver/test_rest_connector.py:143-277]()

## Conclusion

Pathway's HTTP and REST connectors provide flexible options for integrating with HTTP services, both as a client consuming external APIs and as a server exposing Pathway's processing capabilities. These connectors enable building interactive, real-time data processing applications that can communicate with web clients and third-party services.

For other connectivity options, see [Data Connectors](#3).

---

# Page: Database Connectors

# Database Connectors

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [integration_tests/db_connectors/conftest.py](integration_tests/db_connectors/conftest.py)
- [integration_tests/db_connectors/test_debezium.py](integration_tests/db_connectors/test_debezium.py)
- [integration_tests/db_connectors/test_postgres.py](integration_tests/db_connectors/test_postgres.py)
- [integration_tests/db_connectors/test_questdb.py](integration_tests/db_connectors/test_questdb.py)
- [integration_tests/db_connectors/utils.py](integration_tests/db_connectors/utils.py)
- [integration_tests/license/test_license.py](integration_tests/license/test_license.py)
- [python/pathway/io/postgres/__init__.py](python/pathway/io/postgres/__init__.py)
- [src/connectors/data_tokenize.rs](src/connectors/data_tokenize.rs)

</details>



This document covers Pathway's database connectors, which enable reading from and writing to various database systems including PostgreSQL, QuestDB, MongoDB, and DynamoDB. These connectors provide integration points for persisting processed data and reading existing datasets into Pathway's streaming computation framework.

For file system-based data sources, see [File System Connectors](#3.1). For streaming message queue integration, see [Streaming Connectors](#3.3). For data lake connectors, see [Data Lake Connectors](#3.4).

## PostgreSQL Connector

Pathway provides comprehensive PostgreSQL support through the `pw.io.postgres` module, offering both streaming updates and snapshot maintenance capabilities.

### Core Write Functions

The PostgreSQL connector provides two primary write modes through [`python/pathway/io/postgres/__init__.py`](python/pathway/io/postgres/__init__.py):

| Function | Purpose | Use Case |
|----------|---------|----------|
| `write()` | Stream all table updates | Audit logs, event streams |
| `write_snapshot()` | Maintain current table state | Dashboards, current data views |

#### Streaming Updates with `write()`

The `write()` function streams all table changes to PostgreSQL, including insertions, updates, and deletions. It requires `time` and `diff` columns in the target table to track change events.

```mermaid
graph LR
    subgraph "Pathway Table"
        TABLE["pw.Table"]
        TIME_DIFF["time/diff columns"]
    end
    
    subgraph "PostgreSQL"
        PG_TABLE["Target Table"]
        AUDIT_COLS["time/diff audit columns"]
    end
    
    subgraph "Configuration"
        SETTINGS["postgres_settings dict"]
        CONN_STR["Connection String"]
        INIT_MODE["init_mode"]
    end
    
    TABLE --> PG_TABLE
    TIME_DIFF --> AUDIT_COLS
    SETTINGS --> CONN_STR
    INIT_MODE --> PG_TABLE
    
    CONN_STR --> PG_TABLE
```

Sources: [`python/pathway/io/postgres/__init__.py:20-137`](python/pathway/io/postgres/__init__.py:20-137), [`integration_tests/db_connectors/test_postgres.py:15-56`](integration_tests/db_connectors/test_postgres.py:15-56)

#### Snapshot Maintenance with `write_snapshot()`

The `write_snapshot()` function maintains a live snapshot of table data, automatically handling upserts and deletions based on primary key changes.

```mermaid
graph TB
    subgraph "Pathway Processing"
        INPUT["Input Data"]
        TRANSFORM["Table Transformations"]
        SNAPSHOT["Current State"]
    end
    
    subgraph "PostgreSQL Snapshot"
        PK["Primary Key Columns"]
        DATA["Data Columns"]
        META["time/diff metadata"]
    end
    
    subgraph "Operations"
        UPSERT["Upsert on PK match"]
        DELETE["Delete on removal"]
        TRACK["Change tracking"]
    end
    
    INPUT --> TRANSFORM
    TRANSFORM --> SNAPSHOT
    
    SNAPSHOT --> PK
    SNAPSHOT --> DATA
    SNAPSHOT --> META
    
    PK --> UPSERT
    DATA --> UPSERT
    META --> TRACK
    TRACK --> DELETE
```

Sources: [`python/pathway/io/postgres/__init__.py:140-248`](python/pathway/io/postgres/__init__.py:140-248), [`integration_tests/db_connectors/test_postgres.py:58-96`](integration_tests/db_connectors/test_postgres.py:58-96)

### Connection Configuration

PostgreSQL connections use a dictionary-based configuration that gets converted to a connection string:

```python
postgres_settings = {
    "host": "localhost",
    "port": "5432", 
    "dbname": "database",
    "user": "username",
    "password": "password"
}
```

The [`_connection_string_from_settings()`](python/pathway/io/postgres/__init__.py:16-17) function converts this to a libpq connection string format.

Sources: [`python/pathway/io/postgres/__init__.py:16-17`](python/pathway/io/postgres/__init__.py:16-17), [`integration_tests/db_connectors/utils.py:21-35`](integration_tests/db_connectors/utils.py:21-35)

### Data Type Mapping

The PostgreSQL connector supports comprehensive type mapping between Pathway and PostgreSQL types:

| Pathway Type | PostgreSQL Type | Notes |
|--------------|-----------------|-------|
| `str` | `TEXT` | String data |
| `int` | `BIGINT` | 64-bit integers |
| `float` | `DOUBLE PRECISION` | IEEE 754 doubles |
| `bool` | `BOOLEAN` | Boolean values |
| `list[T]` | `ARRAY` | Array types |
| `pw.Json` | `JSONB` | JSON documents |
| `pw.DateTimeNaive` | `TIMESTAMP WITHOUT TIME ZONE` | Timezone-naive timestamps |
| `pw.DateTimeUtc` | `TIMESTAMP WITH TIME ZONE` | UTC timestamps |
| `pw.Duration` | `BIGINT` | Nanosecond durations |
| `pw.PyObjectWrapper[T]` | `BYTEA` | Serialized Python objects |
| `np.ndarray` | `VECTOR`/`HALFVEC` | Vector types (pgvector extension) |

Sources: [`integration_tests/db_connectors/test_postgres.py:234-346`](integration_tests/db_connectors/test_postgres.py:234-346), [`integration_tests/db_connectors/utils.py:123-163`](integration_tests/db_connectors/utils.py:123-163)

### PGVector Extension Support

Pathway provides native support for the pgvector extension, enabling vector storage and similarity search operations:

```mermaid
graph LR
    subgraph "Pathway"
        NUMPY["np.ndarray"]
        UDF["@pw.udf make_array()"]
        TABLE["Table with vector columns"]
    end
    
    subgraph "PostgreSQL + pgvector"
        VECTOR_COL["VECTOR column type"]
        HALFVEC_COL["HALFVEC column type"] 
        SIMILARITY["Similarity operations"]
    end
    
    NUMPY --> UDF
    UDF --> TABLE
    TABLE --> VECTOR_COL
    TABLE --> HALFVEC_COL
    VECTOR_COL --> SIMILARITY
    HALFVEC_COL --> SIMILARITY
```

Sources: [`integration_tests/db_connectors/test_postgres.py:549-584`](integration_tests/db_connectors/test_postgres.py:549-584), [`integration_tests/db_connectors/utils.py:203-214`](integration_tests/db_connectors/utils.py:203-214)

## Time-Series Database Support

### QuestDB Connector

QuestDB integration is provided for high-performance time-series data storage. The connector supports different timestamp designation policies:

| Policy | Description |
|--------|-------------|
| `use_now` | Uses current time as designated timestamp |
| `use_pathway_time` | Uses Pathway's internal time column |
| `use_column` | Uses a specified table column as timestamp |

```mermaid
graph TB
    subgraph "QuestDB Connection"
        HTTP_CONN["HTTP Line Protocol"]
        CONN_STR["http::addr=host:port"]
        LINE_PORT["QuestDB Line Port 9000"]
    end
    
    subgraph "Timestamp Policies"
        USE_NOW["use_now policy"]
        USE_PW_TIME["use_pathway_time policy"]
        USE_COLUMN["use_column policy"]
    end
    
    subgraph "Data Flow"
        PW_TABLE["Pathway Table"]
        TIME_SERIES["Time-series data"]
        QUESTDB_TABLE["QuestDB Table"]
    end
    
    PW_TABLE --> TIME_SERIES
    TIME_SERIES --> USE_NOW
    TIME_SERIES --> USE_PW_TIME  
    TIME_SERIES --> USE_COLUMN
    
    USE_NOW --> QUESTDB_TABLE
    USE_PW_TIME --> QUESTDB_TABLE
    USE_COLUMN --> QUESTDB_TABLE
    
    HTTP_CONN --> QUESTDB_TABLE
    CONN_STR --> HTTP_CONN
    LINE_PORT --> CONN_STR
```

Sources: [`integration_tests/db_connectors/test_questdb.py:15-111`](integration_tests/db_connectors/test_questdb.py:15-111), [`integration_tests/db_connectors/utils.py:37-42`](integration_tests/db_connectors/utils.py:37-42)

## NoSQL Database Support

### MongoDB Integration

MongoDB support is provided through change data capture (CDC) using Debezium integration:

```mermaid
graph LR
    subgraph "MongoDB"
        MONGO_DB["MongoDB Database"]
        COLLECTION["Collections"]
        REPLICA_SET["Replica Set rs0"]
    end
    
    subgraph "Debezium CDC"
        CONNECTOR["MongoDB Connector"]
        CHANGE_STREAM["Change Stream"]
        KAFKA_TOPIC["Kafka Topics"]
    end
    
    subgraph "Pathway"
        DEBEZIUM_READ["pw.io.debezium.read()"]
        STREAM_TABLE["Streaming Table"]
    end
    
    MONGO_DB --> COLLECTION
    COLLECTION --> REPLICA_SET
    REPLICA_SET --> CONNECTOR
    CONNECTOR --> CHANGE_STREAM
    CHANGE_STREAM --> KAFKA_TOPIC
    KAFKA_TOPIC --> DEBEZIUM_READ
    DEBEZIUM_READ --> STREAM_TABLE
```

Sources: [`integration_tests/db_connectors/test_debezium.py:36-64`](integration_tests/db_connectors/test_debezium.py:36-64), [`integration_tests/db_connectors/utils.py:281-314`](integration_tests/db_connectors/utils.py:281-314)

### DynamoDB Support

DynamoDB integration is provided through the AWS SDK with scan operations for data retrieval:

Sources: [`integration_tests/db_connectors/utils.py:316-334`](integration_tests/db_connectors/utils.py:316-334)

## Database Context Management

The test infrastructure provides context managers for different database types, demonstrating connection patterns:

```mermaid
graph TB
    subgraph "Context Managers"
        BASE_CTX["WireProtocolSupporterContext"]
        PG_CTX["PostgresContext"]
        PGVEC_CTX["PgvectorContext"] 
        QUEST_CTX["QuestDBContext"]
        MONGO_CTX["MongoDBContext"]
        DYNAMO_CTX["DynamoDBContext"]
    end
    
    subgraph "Operations"
        SCHEMA_QUERY["get_table_schema()"]
        TABLE_CREATE["create_table()"]
        DATA_QUERY["get_table_contents()"]
        ROW_INSERT["insert_row()"]
    end
    
    BASE_CTX --> PG_CTX
    BASE_CTX --> PGVEC_CTX
    BASE_CTX --> QUEST_CTX
    
    PG_CTX --> SCHEMA_QUERY
    PG_CTX --> TABLE_CREATE
    PG_CTX --> DATA_QUERY
    PG_CTX --> ROW_INSERT
    
    PGVEC_CTX --> TABLE_CREATE
    QUEST_CTX --> TABLE_CREATE
    MONGO_CTX --> DATA_QUERY
    DYNAMO_CTX --> DATA_QUERY
```

Sources: [`integration_tests/db_connectors/utils.py:66-356`](integration_tests/db_connectors/utils.py:66-356)

## Configuration Patterns

### Initialization Modes

Database connectors support multiple initialization modes for table management:

| Mode | Behavior |
|------|----------|
| `default` | Assumes table exists, fails if missing |
| `create_if_not_exists` | Creates table if it doesn't exist |
| `replace` | Drops and recreates the table |

### Batch Processing

All database connectors support `max_batch_size` parameter to control transaction sizes and optimize performance for high-throughput scenarios.

Sources: [`python/pathway/io/postgres/__init__.py:27-28`](python/pathway/io/postgres/__init__.py:27-28), [`python/pathway/io/postgres/__init__.py:147-148`](python/pathway/io/postgres/__init__.py:147-148)

---

# Page: Third-Party Integrations

# Third-Party Integrations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [integration_tests/airbyte/test-faker-connection.yaml](integration_tests/airbyte/test-faker-connection.yaml)
- [integration_tests/airbyte/test-file-connection.yaml](integration_tests/airbyte/test-file-connection.yaml)
- [python/pathway/conftest.py](python/pathway/conftest.py)
- [python/pathway/io/airbyte/__init__.py](python/pathway/io/airbyte/__init__.py)
- [python/pathway/io/airbyte/logic.py](python/pathway/io/airbyte/logic.py)
- [python/pathway/third_party/airbyte_serverless/executable_runner.py](python/pathway/third_party/airbyte_serverless/executable_runner.py)
- [python/pathway/third_party/airbyte_serverless/sources.py](python/pathway/third_party/airbyte_serverless/sources.py)

</details>



This document covers Pathway's integration with third-party data extraction and processing tools. The primary focus is on Airbyte integration, which enables Pathway to connect to hundreds of data sources through standardized connectors.

For database-specific connectors, see [Database Connectors](#3.6). For cloud storage integrations, see [Cloud Storage Connectors](#3.2).

## Airbyte Integration Overview

Pathway provides a comprehensive integration with Airbyte connectors through the `pw.io.airbyte` module. This integration supports both local and remote execution of Airbyte connectors, enabling access to a vast ecosystem of data sources including APIs, databases, SaaS platforms, and file systems.

```mermaid
graph TB
    subgraph "Airbyte Integration Architecture"
        USER[User Code] --> READ_FUNC["pw.io.airbyte.read()"]
        READ_FUNC --> CONFIG[YAML Config File]
        
        READ_FUNC --> EXECUTION_TYPE{Execution Type}
        
        EXECUTION_TYPE -->|local| LOCAL_EXEC[Local Execution]
        EXECUTION_TYPE -->|remote| REMOTE_EXEC[Remote Execution]
        
        LOCAL_EXEC --> METHOD_DETECT{Method Detection}
        METHOD_DETECT -->|PyPI available| VENV_SOURCE["VenvAirbyteSource"]
        METHOD_DETECT -->|PyPI unavailable| DOCKER_SOURCE["DockerAirbyteSource"]
        
        REMOTE_EXEC --> GCP_SOURCE["RemoteAirbyteSource"]
        
        VENV_SOURCE --> SUBJECT["_PathwayAirbyteSubject"]
        DOCKER_SOURCE --> SUBJECT
        GCP_SOURCE --> SUBJECT
        
        SUBJECT --> DESTINATION["_PathwayAirbyteDestination"]
        DESTINATION --> TABLE[Pathway Table]
        
        subgraph "State Management"
            STATE_HANDLING[State Handling]
            SYNC_MODES[Sync Modes]
            COMMITS[Commit Control]
        end
        
        SUBJECT --> STATE_HANDLING
        DESTINATION --> SYNC_MODES
        DESTINATION --> COMMITS
    end
```

Sources: [python/pathway/io/airbyte/__init__.py:108-352](), [python/pathway/third_party/airbyte_serverless/sources.py:90-401]()

## Core Components

### Main Entry Point

The primary interface for Airbyte integration is the `read` function in `pw.io.airbyte`:

| Parameter | Type | Description |
|-----------|------|-------------|
| `config_file_path` | `os.PathLike` | Path to YAML configuration file |
| `streams` | `Sequence[str]` | List of Airbyte stream names to read |
| `execution_type` | `str` | `"local"` or `"remote"` execution |
| `mode` | `str` | `"streaming"` or `"static"` processing mode |
| `enforce_method` | `str` | Force `"docker"` or `"pypi"` execution method |

Sources: [python/pathway/io/airbyte/__init__.py:108-123]()

### Execution Strategies

Pathway supports three distinct execution strategies for Airbyte connectors:

```mermaid
graph TB
    subgraph "Airbyte Execution Strategies"
        CONNECTOR_DETECT["Connector Detection"] --> PYPI_CHECK{PyPI Package Exists?}
        
        PYPI_CHECK -->|Yes| VENV_EXEC["VenvAirbyteSource"]
        PYPI_CHECK -->|No| DOCKER_EXEC["DockerAirbyteSource"]
        
        ENFORCE_METHOD["enforce_method Parameter"] --> FORCE_PYPI["Force PyPI"]
        ENFORCE_METHOD --> FORCE_DOCKER["Force Docker"]
        
        FORCE_PYPI --> VENV_EXEC
        FORCE_DOCKER --> DOCKER_EXEC
        
        REMOTE_CONFIG["Remote Configuration"] --> REMOTE_EXEC["RemoteAirbyteSource"]
        
        subgraph "Virtual Environment Execution"
            VENV_EXEC --> VENV_CREATE["venv.create()"]
            VENV_CREATE --> PIP_INSTALL["pip install airbyte-{connector}"]
            PIP_INSTALL --> VENV_EXECUTABLE["Execute in isolated venv"]
        end
        
        subgraph "Docker Execution"
            DOCKER_EXEC --> DOCKER_CMD["docker run command"]
            DOCKER_CMD --> DOCKER_MOUNT["Volume mounting"]
            DOCKER_MOUNT --> DOCKER_ENV["Environment variables"]
        end
        
        subgraph "Google Cloud Run"
            REMOTE_EXEC --> GCP_JOB["Google Cloud Run Job"]
            GCP_JOB --> CLOUD_CONTAINER["Remote container"]
            CLOUD_CONTAINER --> RESULT_LOGS["Log-based result delivery"]
        end
    end
```

Sources: [python/pathway/third_party/airbyte_serverless/sources.py:139-187](), [python/pathway/third_party/airbyte_serverless/sources.py:90-137](), [python/pathway/third_party/airbyte_serverless/sources.py:188-401]()

#### VenvAirbyteSource

Executes Python-based Airbyte connectors in isolated virtual environments:

- Creates temporary virtual environment via `venv.create()`
- Installs connector package `airbyte-{connector}` via pip
- Executes connector binary directly from venv
- Provides fastest execution for Python connectors

Sources: [python/pathway/third_party/airbyte_serverless/sources.py:139-187]()

#### DockerAirbyteSource

Runs Airbyte connectors as Docker containers:

- Uses `docker run` with volume mounting for configuration files
- Supports all Airbyte connectors regardless of implementation language
- Handles environment variable injection
- Required for non-Python connectors

Sources: [python/pathway/third_party/airbyte_serverless/sources.py:90-137]()

#### RemoteAirbyteSource

Executes connectors on Google Cloud Run for serverless deployment:

- Creates temporary Cloud Run jobs
- Delivers execution code via environment variables
- Optimizes for cost with minimal dependency installation
- Returns results through structured logging

Sources: [python/pathway/third_party/airbyte_serverless/sources.py:188-401]()

## Data Processing Pipeline

### Subject and Destination Pattern

Airbyte integration follows Pathway's connector pattern with specialized subject and destination classes:

```mermaid
graph LR
    subgraph "Airbyte Data Flow"
        AIRBYTE_SOURCE["AbstractAirbyteSource"] --> EXTRACT["extract() method"]
        EXTRACT --> MESSAGES["Airbyte Messages"]
        
        MESSAGES --> SUBJECT["_PathwayAirbyteSubject"]
        SUBJECT --> EVENT_HANDLER["on_event()"]
        SUBJECT --> STATE_HANDLER["on_state()"]
        
        EVENT_HANDLER --> DESTINATION["_PathwayAirbyteDestination"]
        STATE_HANDLER --> DESTINATION
        
        DESTINATION --> SYNC_MODE{Sync Mode}
        SYNC_MODE -->|incremental| INCREMENTAL_PROC["Direct message forwarding"]
        SYNC_MODE -->|full_refresh| FULL_REFRESH_PROC["Cached message handling"]
        
        INCREMENTAL_PROC --> PATHWAY_TABLE["Pathway Table"]
        FULL_REFRESH_PROC --> PATHWAY_TABLE
        
        subgraph "State Management"
            STATE_STORE["State Storage"]
            COMMIT_CTRL["Commit Control"]
            OFFSET_REPORT["Offset Reporting"]
        end
        
        STATE_HANDLER --> STATE_STORE
        STATE_STORE --> COMMIT_CTRL
        COMMIT_CTRL --> OFFSET_REPORT
    end
```

Sources: [python/pathway/io/airbyte/logic.py:133-235](), [python/pathway/io/airbyte/logic.py:23-131]()

### Sync Mode Handling

Airbyte connectors support two primary sync modes:

| Sync Mode | Implementation | Use Case |
|-----------|----------------|----------|
| `incremental` | Direct message forwarding to `next_json()` | Streaming data with cursor-based updates |
| `full_refresh` | Message caching with key-based deduplication | Snapshot data requiring full replacement |

Sources: [python/pathway/io/airbyte/logic.py:157-171]()

### State Management

The integration implements comprehensive state tracking for incremental synchronization:

- **Stream States**: Per-stream cursor positions and synchronization markers
- **Global States**: Shared state across multiple streams
- **Legacy States**: Backward compatibility with older Airbyte versions
- **Commit Control**: Precise control over when data commits occur

Sources: [python/pathway/io/airbyte/logic.py:31-131]()

## Configuration and CLI Integration

### Configuration Files

Airbyte connectors are configured via YAML files created using the Pathway CLI or `airbyte-serverless` tools:

```yaml
source:
  docker_image: "airbyte/source-faker:6.2.10"
  config:
    count: 500
    records_per_slice: 500
    records_per_sync: 500
    always_updated: false
  streams: ["users", "products", "purchases"]
```

Sources: [integration_tests/airbyte/test-faker-connection.yaml:1-9](), [python/pathway/conftest.py:91-119]()

### CLI Integration

The Pathway CLI provides commands for creating Airbyte source configurations:

```bash
pathway airbyte create-source simple --image "airbyte/source-faker:latest"
```

This creates configuration files in the `./connections/` directory with proper structure and defaults.

Sources: [python/pathway/conftest.py:95-103]()

## Error Handling and Reliability

### Retry Logic

The integration implements robust retry mechanisms:

- **PyPI Requests**: Multiple attempts with exponential backoff for package detection
- **pip Installation**: Retry failed installations with delay
- **Connector Execution**: Configurable retry limits for failed extractions

Sources: [python/pathway/io/airbyte/__init__.py:24-42](), [python/pathway/third_party/airbyte_serverless/sources.py:154-181](), [python/pathway/io/airbyte/logic.py:178-195]()

### Remote Execution Optimization

For Google Cloud Run execution, several optimizations reduce cost and improve reliability:

- **Code Delivery**: Execution code delivered via environment variables (no downloads)
- **Catalog Caching**: Compression and caching of connector catalogs
- **Minimal Dependencies**: Dynamic dependency installation based on configuration needs

Sources: [python/pathway/third_party/airbyte_serverless/sources.py:254-280](), [python/pathway/third_party/airbyte_serverless/executable_runner.py:74-124]()

## Integration Examples

### Basic Faker Source

```python
import pathway as pw

# Read from Faker data source
users_table = pw.io.airbyte.read(
    "./connections/simple.yaml",
    streams=["users"],
    mode="streaming"
)
```

### GitHub Repository Commits

```python
# Read GitHub commits with remote execution
commits_table = pw.io.airbyte.read(
    "./connections/github.yaml",
    streams=["commits"],
    execution_type="remote",
    service_user_credentials_file="./credentials.json"
)
```

Sources: [python/pathway/io/airbyte/__init__.py:206-287]()

---

# Page: Advanced Data Processing

# Advanced Data Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/notebooks/showcases/live-data-jupyter.ipynb](examples/notebooks/showcases/live-data-jupyter.ipynb)
- [examples/notebooks/tutorials/asof_join.ipynb](examples/notebooks/tutorials/asof_join.ipynb)
- [examples/notebooks/tutorials/asynctransformer.ipynb](examples/notebooks/tutorials/asynctransformer.ipynb)
- [examples/notebooks/tutorials/basic_datatypes.ipynb](examples/notebooks/tutorials/basic_datatypes.ipynb)
- [examples/notebooks/tutorials/consistency.ipynb](examples/notebooks/tutorials/consistency.ipynb)
- [examples/notebooks/tutorials/custom_reducers.ipynb](examples/notebooks/tutorials/custom_reducers.ipynb)
- [examples/notebooks/tutorials/from_pandas.ipynb](examples/notebooks/tutorials/from_pandas.ipynb)
- [examples/notebooks/tutorials/fs_connector.ipynb](examples/notebooks/tutorials/fs_connector.ipynb)
- [examples/notebooks/tutorials/gaussian-filtering-python.ipynb](examples/notebooks/tutorials/gaussian-filtering-python.ipynb)
- [examples/notebooks/tutorials/groupby_reduce_manual.ipynb](examples/notebooks/tutorials/groupby_reduce_manual.ipynb)
- [examples/notebooks/tutorials/iterate.ipynb](examples/notebooks/tutorials/iterate.ipynb)
- [examples/notebooks/tutorials/join_manual.ipynb](examples/notebooks/tutorials/join_manual.ipynb)
- [examples/notebooks/tutorials/option-greeks.ipynb](examples/notebooks/tutorials/option-greeks.ipynb)
- [examples/notebooks/tutorials/udf.ipynb](examples/notebooks/tutorials/udf.ipynb)
- [examples/notebooks/tutorials/upsampling.ipynb](examples/notebooks/tutorials/upsampling.ipynb)

</details>



This page covers Pathway's advanced data processing capabilities that extend beyond basic table operations. These features enable sophisticated data transformations, asynchronous processing, time-series analysis, and custom aggregations for both batch and streaming data.

For basic table operations, see [Table Operations](#2.3). For data ingestion and output, see [Data Connectors](#3).

## Advanced Processing Components Overview

Pathway's advanced processing capabilities are built around five core components that enable complex data processing patterns while maintaining consistency and performance in streaming environments.

### Core Advanced Processing Components

```mermaid
graph TD
    subgraph "Core Components"
        UDF["pw.udf / pw.apply"]
        AsyncTrans["pw.AsyncTransformer"]
        TimeSeries["pw.temporal / pw.windowby"]
        Index["pw.Index / pw.DataIndex"]
        Reducers["pw.reducers / pw.BaseCustomAccumulator"]
    end
    
    subgraph "Key Features"
        UDF --> CustomLogic["Custom Python Functions"]
        AsyncTrans --> AsyncOps["Non-blocking Table Operations"]
        TimeSeries --> TempOps["Windowing & Temporal Joins"]
        Index --> FastLookup["Fast Search & Retrieval"]
        Reducers --> CustomAgg["Custom Aggregation Logic"]
    end
    
    subgraph "Integration Layer"
        Tables["pw.Table Operations"]
        Schemas["pw.Schema Definitions"]
        Engine["Differential Dataflow Engine"]
    end
    
    CustomLogic --> Tables
    AsyncOps --> Tables
    TempOps --> Tables
    FastLookup --> Tables
    CustomAgg --> Tables
    
    Tables --> Engine
    Schemas --> Engine
```

Sources:
- examples/notebooks/tutorials/udf.ipynb
- examples/notebooks/tutorials/asynctransformer.ipynb
- examples/notebooks/tutorials/custom_reducers.ipynb
- examples/notebooks/tutorials/groupby_reduce_manual.ipynb

## User-Defined Functions (UDFs)

User-Defined Functions enable custom Python logic within Pathway's data processing pipeline. UDFs are implemented using the `@pw.udf` decorator and can be applied to table columns to produce new columns with custom transformations.

### UDF Implementation Patterns

```mermaid
graph TD
    subgraph "UDF Creation Methods"
        Decorator["@pw.udf decorator"]
        Apply["pw.apply / pw.apply_with_type"]
    end
    
    subgraph "UDF Features"
        TypeSupport["Type Annotations"]
        NoneHandling["propagate_none Parameter"]
        Caching["Cache Strategies"]
        Deterministic["deterministic Parameter"]
    end
    
    subgraph "Cache Strategies"
        DiskCache["pw.udfs.DiskCache"]
        MemoryCache["pw.udfs.InMemoryCache"]
    end
    
    Decorator --> TypeSupport
    Decorator --> NoneHandling
    Decorator --> Caching
    Decorator --> Deterministic
    
    Caching --> DiskCache
    Caching --> MemoryCache
    
    Apply --> TypeSupport
```

### Key UDF Configuration Options

| Parameter | Purpose | Example Values |
|-----------|---------|----------------|
| `return_type` | Specify output type when not annotated | `int`, `str`, `float` |
| `propagate_none` | Handle None values automatically | `True`, `False` |
| `deterministic` | Enable optimizations for pure functions | `True`, `False` |
| `cache_strategy` | Improve performance for expensive operations | `pw.udfs.InMemoryCache()` |

Sources:
- [examples/notebooks/tutorials/udf.ipynb:54-300]()
- [examples/notebooks/tutorials/udf.ipynb:422-475]()
- [examples/notebooks/tutorials/udf.ipynb:652-670]()

## Asynchronous Transformations

`pw.AsyncTransformer` provides table-level asynchronous processing capabilities, enabling non-blocking operations on entire tables. This is particularly valuable for I/O-bound operations, external API calls, and computations that require custom consistency control.

### AsyncTransformer Implementation Structure

```mermaid
graph TD
    subgraph "AsyncTransformer Components"
        BaseClass["pw.AsyncTransformer"]
        OutputSchema["output_schema Parameter"]
        InvokeMethod["async def invoke()"]
        WithOptions["with_options() Configuration"]
    end
    
    subgraph "Output Tables"
        Successful["transformer.successful"]
        Failed["transformer.failed"]
    end
    
    subgraph "Configuration Options"
        Capacity["capacity: Max Concurrent Ops"]
        Timeout["timeout: Operation Timeout"]
        RetryStrategy["retry_strategy: Failure Handling"]
        CacheStrategy["cache_strategy: Result Caching"]
        Instance["instance: Consistency Control"]
    end
    
    BaseClass --> OutputSchema
    BaseClass --> InvokeMethod
    BaseClass --> WithOptions
    
    WithOptions --> Capacity
    WithOptions --> Timeout
    WithOptions --> RetryStrategy
    WithOptions --> CacheStrategy
    WithOptions --> Instance
    
    InvokeMethod --> Successful
    InvokeMethod --> Failed
```

### AsyncTransformer vs UDF Comparison

| Aspect | UDF | AsyncTransformer |
|--------|-----|------------------|
| **Scope** | Single columns/values | Entire tables |
| **Async Model** | Within batch only | Fully asynchronous |
| **Output** | Single column | Multiple columns via schema |
| **Consistency** | Per-row deterministic | Configurable via `instance` |
| **Error Handling** | Exception propagation | Separate `failed` table |

Sources:
- [examples/notebooks/tutorials/asynctransformer.ipynb:56-70]()
- [examples/notebooks/tutorials/asynctransformer.ipynb:95-108]()
- [examples/notebooks/tutorials/asynctransformer.ipynb:285-300]()
- [examples/notebooks/tutorials/asynctransformer.ipynb:342-454]()

## Time-Series Processing

Pathway's time-series processing capabilities center around windowing operations, temporal joins, and signal processing techniques. These features support both regular time-based analysis and handling of irregular, out-of-order data streams.

### Windowing Operations with pw.windowby

```mermaid
graph TD
    subgraph "Window Types"
        Tumbling["pw.temporal.tumbling()"]
        Sliding["pw.temporal.sliding()"]
        Session["pw.temporal.session()"]
        IntervalsOver["pw.temporal.intervals_over()"]
    end
    
    subgraph "Window Configuration"
        TumblingConfig["Non-overlapping fixed intervals"]
        SlidingConfig["Overlapping moving windows"]
        SessionConfig["Activity-based grouping"]
        IntervalsConfig["Custom interval definitions"]
    end
    
    subgraph "Implementation Pattern"
        WindowBy["table.windowby(key, window)"]
        Reduce["window.reduce(aggregations)"]
        Output["Windowed results"]
    end
    
    Tumbling --> TumblingConfig
    Sliding --> SlidingConfig
    Session --> SessionConfig
    IntervalsOver --> IntervalsConfig
    
    TumblingConfig --> WindowBy
    SlidingConfig --> WindowBy
    SessionConfig --> WindowBy
    IntervalsConfig --> WindowBy
    
    WindowBy --> Reduce
    Reduce --> Output
```

### Temporal Join Operations

```mermaid
graph TD
    subgraph "Temporal Join Types"
        AsofJoin["table.asof_join()"]
        IntervalJoin["table.interval_join()"]
        AsofJoinLeft["table.asof_join_left()"]
        IntervalJoinLeft["table.interval_join_left()"]
    end
    
    subgraph "ASOF Join Modes"
        Backward["mode=backward (default)"]
        Forward["mode=forward"]
        Nearest["mode=nearest"]
    end
    
    subgraph "Use Cases"
        MarketData["Financial market data alignment"]
        SensorData["IoT sensor data correlation"]
        EventData["Event stream processing"]
        SignalProcessing["Digital signal processing"]
    end
    
    AsofJoin --> Backward
    AsofJoin --> Forward
    AsofJoin --> Nearest
    
    Backward --> MarketData
    Forward --> EventData
    Nearest --> SensorData
    IntervalJoin --> SignalProcessing
```

### Signal Processing Applications

Pathway supports advanced signal processing patterns for real-time data streams, including Gaussian filtering and upsampling for handling multiple data sources with different sampling rates.

Sources:
- [examples/notebooks/tutorials/asof_join.ipynb:56-94]()
- [examples/notebooks/tutorials/gaussian-filtering-python.ipynb:54-164]()
- [examples/notebooks/tutorials/upsampling.ipynb:54-108]()
- [examples/notebooks/showcases/live-data-jupyter.ipynb:180-240]()

## Indexing and Search

Pathway provides indexing capabilities for efficient data retrieval and search operations. The indexing system supports real-time data streams and enables fast lookups and similarity searches.

### Indexing Components

```mermaid
graph TD
    subgraph "Index Types"
        DataIndex["pw.DataIndex"]
        VectorIndex["Vector Indexes"]
        BruteForceKnn["BruteForceKnn"]
        USearchKnn["USearchKnn"]
        LshKnn["LshKnn"]
        TantivyBM25["TantivyBM25"]
    end
    
    subgraph "Search Operations"
        KnnSearch["K-Nearest Neighbor Search"]
        TextSearch["Full-text Search"]
        SimilaritySearch["Similarity Search"]
        HybridSearch["Hybrid Search"]
    end
    
    subgraph "Real-time Features"
        StreamingIndex["Streaming Index Updates"]
        IncrementalBuild["Incremental Index Building"]
        LiveQueries["Live Query Processing"]
    end
    
    DataIndex --> KnnSearch
    VectorIndex --> SimilaritySearch
    BruteForceKnn --> KnnSearch
    USearchKnn --> KnnSearch
    LshKnn --> SimilaritySearch
    TantivyBM25 --> TextSearch
    
    KnnSearch --> StreamingIndex
    TextSearch --> IncrementalBuild
    SimilaritySearch --> LiveQueries
```

### Index Configuration and Usage

```mermaid
graph TD
    subgraph "Index Creation"
        CreateIndex["pw.DataIndex.build()"]
        IndexConfig["Index Configuration"]
        MetricConfig["Distance Metrics"]
    end
    
    subgraph "Query Operations"
        GetKnn["index.get_nearest_items()"]
        QueryTable["Query with Tables"]
        ResultProcessing["Result Processing"]
    end
    
    subgraph "Integration Points"
        VectorStore["VectorStoreServer"]
        DocumentStore["DocumentStore"]
        RAGSystems["RAG Question Answering"]
    end
    
    CreateIndex --> IndexConfig
    IndexConfig --> MetricConfig
    
    GetKnn --> QueryTable
    QueryTable --> ResultProcessing
    
    CreateIndex --> VectorStore
    VectorStore --> DocumentStore
    DocumentStore --> RAGSystems
```

The indexing system integrates with Pathway's LLM extensions to provide vector search capabilities for AI applications, including document retrieval and RAG (Retrieval-Augmented Generation) systems.

Sources:
- [examples/notebooks/tutorials/asof_join.ipynb:56-94]()
- [examples/notebooks/tutorials/join_manual.ipynb:54-71]()

## Reducers and Aggregations

Pathway's aggregation system combines built-in reducers with custom reducer capabilities. This enables both standard statistical operations and specialized aggregation logic for complex data processing scenarios.

### Built-in Reducers

```mermaid
graph TD
    subgraph "Standard Reducers"
        Sum["pw.reducers.sum()"]
        Count["pw.reducers.count()"]
        Avg["pw.reducers.avg()"]
        Min["pw.reducers.min()"]
        Max["pw.reducers.max()"]
        First["pw.reducers.earliest()"]
        Last["pw.reducers.latest()"]
    end
    
    subgraph "Collection Reducers"
        Tuple["pw.reducers.tuple()"]
        Sorted["pw.reducers.sorted_tuple()"]
        Unique["pw.reducers.unique()"]
    end
    
    subgraph "Statistical Reducers"
        Percentile["pw.reducers.percentile()"]
        Median["pw.reducers.median()"]
        Stddev["pw.reducers.stddev()"]
        Variance["pw.reducers.variance()"]
    end
    
    subgraph "Usage Pattern"
        Table["table.groupby(key)"]
        Reduce["grouped.reduce(aggregations)"]
        Result["Aggregated Results"]
    end
    
    Sum --> Table
    Count --> Table
    Avg --> Table
    Tuple --> Table
    Percentile --> Table
    
    Table --> Reduce
    Reduce --> Result
```

### Custom Reducer Implementation

```mermaid
graph TD
    subgraph "Custom Reducer Architecture"
        BaseAccumulator["pw.BaseCustomAccumulator"]
        CustomAccumulator["Custom Accumulator Class"]
        UDFReducer["pw.reducers.udf_reducer()"]
    end
    
    subgraph "Required Methods"
        FromRow["from_row(cls, row)"]
        Update["update(self, other)"]
        ComputeResult["compute_result(self)"]
    end
    
    subgraph "Optional Methods"
        Retract["retract(self, other)"]
        Neutral["neutral(cls)"]
    end
    
    subgraph "Usage"
        ReduceOp["table.groupby().reduce()"]
        WindowOp["table.windowby().reduce()"]
    end
    
    BaseAccumulator --> CustomAccumulator
    CustomAccumulator --> FromRow
    CustomAccumulator --> Update
    CustomAccumulator --> ComputeResult
    CustomAccumulator --> Retract
    CustomAccumulator --> Neutral
    
    CustomAccumulator --> UDFReducer
    UDFReducer --> ReduceOp
    UDFReducer --> WindowOp
```

### Custom Reducer Example Structure

| Method | Purpose | Implementation Requirement |
|--------|---------|---------------------------|
| `from_row(cls, row)` | Initialize accumulator from single row | Required - creates initial state |
| `update(self, other)` | Merge two accumulators | Required - handles incremental updates |
| `compute_result(self)` | Generate final result | Required - produces output value |
| `retract(self, other)` | Handle negative updates | Optional - for efficient streaming updates |
| `neutral(cls)` | Provide empty state | Optional - for zero-element groups |

This system enables complex aggregations like weighted statistics, custom variance calculations, and domain-specific accumulations while maintaining Pathway's streaming update capabilities.

Sources:
- [examples/notebooks/tutorials/custom_reducers.ipynb:56-112]()
- [examples/notebooks/tutorials/custom_reducers.ipynb:175-220]()
- [examples/notebooks/tutorials/groupby_reduce_manual.ipynb:54-66]()
- [examples/notebooks/tutorials/groupby_reduce_manual.ipynb:134-156]()

## Advanced Processing Patterns

Beyond the core components, Pathway supports several advanced processing patterns that combine multiple features for sophisticated data analysis.

### Iterative Computations with pw.iterate

```mermaid
graph TD
    subgraph "Iterative Processing"
        PWIterate["pw.iterate(step_function)"]
        StepFunc["Step Function Definition"]
        Convergence["Convergence Detection"]
        MaxSteps["Maximum Step Limit"]
    end
    
    subgraph "Common Applications"
        GraphAlgo["Graph Algorithms"]
        Optimization["Optimization Problems"]
        FixedPoint["Fixed-point Computations"]
        RecursiveCalc["Recursive Calculations"]
    end
    
    subgraph "Implementation Pattern"
        InitialTable["Initial Table State"]
        IterStep["def step_function(table)"]
        IterateCall["pw.iterate(step_function, t=initial)"]
        FinalResult["Converged Result"]
    end
    
    PWIterate --> StepFunc
    StepFunc --> Convergence
    Convergence --> MaxSteps
    
    GraphAlgo --> PWIterate
    Optimization --> PWIterate
    FixedPoint --> PWIterate
    RecursiveCalc --> PWIterate
    
    InitialTable --> IterStep
    IterStep --> IterateCall
    IterateCall --> FinalResult
```

### Signal Processing Applications

Pathway's advanced processing capabilities enable sophisticated signal processing workflows that handle real-world data challenges like irregular sampling, missing data, and multi-stream synchronization.

```mermaid
graph TD
    subgraph "Signal Processing Pipeline"
        MultiStream["Multiple Data Sources"]
        Preprocessing["Data Preprocessing"]
        Alignment["Stream Alignment"]
        Processing["Signal Processing"]
        Output["Processed Results"]
    end
    
    subgraph "Key Techniques"
        IntervalJoin["Interval Joins for Correlation"]
        WindowOps["Windowing for Filtering"]
        Upsampling["Upsampling for Rate Matching"]
        AsyncProcess["Async Processing for I/O"]
    end
    
    MultiStream --> Preprocessing
    Preprocessing --> Alignment
    Alignment --> Processing
    Processing --> Output
    
    IntervalJoin --> Alignment
    WindowOps --> Processing
    Upsampling --> Alignment
    AsyncProcess --> Processing
```

### Data Consistency in Advanced Operations

Pathway maintains consistency across all advanced processing operations by tracking timestamps and ensuring that outputs represent complete computations for specific time intervals.

Sources:
- [examples/notebooks/tutorials/iterate.ipynb:54-62]()
- [examples/notebooks/tutorials/iterate.ipynb:97-145]()
- [examples/notebooks/tutorials/gaussian-filtering-python.ipynb:76-164]()
- [examples/notebooks/tutorials/upsampling.ipynb:104-142]()
- [examples/notebooks/tutorials/consistency.ipynb:56-84]()

## Indexes

Pathway provides reactive indexes that improve the speed of queries and enable efficient processing of streaming data. Unlike conventional database indexes, Pathway's indexes are designed to work with continuously updating data streams.

Key features of Pathway indexes:

- Automatically maintained as data changes
- Support for both sides of a join operation
- Efficient for streaming data processing
- Built on LSM (Log-Structured Merge) trees for performance

```mermaid
graph TD
    subgraph "Index Usage in Pathway"
        Table1["Table A"]
        Table2["Table B"]
        Index1["Index on Table A"]
        Index2["Index on Table B"]
        Join["Join Operation"]
        Result["Join Result"]
    end
    
    Table1 --> |"Builds"| Index1
    Table2 --> |"Builds"| Index2
    Index1 --> |"Used by"| Join
    Index2 --> |"Used by"| Join
    Join --> Result
    
    subgraph "New Data Arrivals"
        NewDataA["New Data for Table A"]
        NewDataB["New Data for Table B"]
    end
    
    NewDataA --> |"Updates"| Table1
    NewDataB --> |"Updates"| Table2
    
    style Table1 fill:#f9f9f9,stroke:#333,stroke-width:1px
    style Table2 fill:#f9f9f9,stroke:#333,stroke-width:1px
    style Index1 fill:#f9f9f9,stroke:#333,stroke-width:1px
    style Index2 fill:#f9f9f9,stroke:#333,stroke-width:1px
```

Sources:
- examples/notebooks/tutorials/indexes.ipynb:54-72
- examples/notebooks/tutorials/indexes.ipynb:71-79

## Data Consistency

Pathway ensures consistent results when processing streaming data by explicitly tracking time. Each input message carries a timestamp, and each output specifies exactly which input times it was computed from. This ensures that outputs represent the complete answer for all inputs up to the indicated cutoff times.

Key aspects of data consistency in Pathway:

- Complete consistency for all table operations
- Temporal reasoning about input and output data
- Support for out-of-order data arrival
- Automatic handling of late-arriving data

### Consistency Model

```mermaid
graph TD
    subgraph "Pathway Data Consistency"
        Input["Input Data with Timestamps"]
        Engine["Pathway Engine"]
        Output["Output Data with Cut-off Times"]
    end
    
    subgraph "Time Tracking"
        Batch["Processing Batches"]
        Update["Update Consistency"]
        Late["Late Data Handling"]
    end
    
    Input --> |"Enters"| Engine
    Engine --> |"Processes"| Batch
    Batch --> |"Maintains"| Update
    Late --> |"Reprocessed by"| Engine
    Engine --> |"Produces"| Output
    
    style Input fill:#f9f9f9,stroke:#333,stroke-width:1px
    style Engine fill:#f9f9f9,stroke:#333,stroke-width:1px
    style Output fill:#f9f9f9,stroke:#333,stroke-width:1px
    style Batch fill:#f9f9f9,stroke:#333,stroke-width:1px
    style Update fill:#f9f9f9,stroke:#333,stroke-width:1px
```

Sources:
- examples/notebooks/tutorials/consistency.ipynb:56-63
- examples/notebooks/tutorials/consistency.ipynb:72-84

## Integration with Advanced Processing Components

Pathway's advanced data processing capabilities integrate seamlessly with the rest of the Pathway system, allowing for complex processing pipelines that leverage multiple features together.

```mermaid
graph TD
    subgraph "Data Flow"
        Connectors["Data Connectors"]
        Processing["Advanced Processing"]
        Output["Output Connectors"]
    end
    
    subgraph "Advanced Processing Components"
        UDF["User-Defined Functions"]
        AsyncTrans["AsyncTransformer"]
        TimeSeries["Time-Series Operations"]
        AdvJoins["Advanced Joins"]
        Algos["Algorithmic Processing"]
        Custom["Custom Reducers"]
        Iter["Iterative Computations"]
        Indexes["Indexes"]
    end
    
    Connectors --> Processing
    Processing --> Output
    
    Processing --> UDF
    Processing --> AsyncTrans
    Processing --> TimeSeries
    Processing --> AdvJoins
    Processing --> Algos
    Processing --> Custom
    Processing --> Iter
    Processing --> Indexes
    
    UDF & AsyncTrans & TimeSeries & AdvJoins & Algos & Custom & Iter & Indexes --> Processing
    
    style Connectors fill:#f9f9f9,stroke:#333,stroke-width:1px
    style Processing fill:#f9f9f9,stroke:#333,stroke-width:1px
    style Output fill:#f9f9f9,stroke:#333,stroke-width:1px
    style UDF fill:#f9f9f9,stroke:#333,stroke-width:1px
    style AsyncTrans fill:#f9f9f9,stroke:#333,stroke-width:1px
    style TimeSeries fill:#f9f9f9,stroke:#333,stroke-width:1px
    style AdvJoins fill:#f9f9f9,stroke:#333,stroke-width:1px
    style Algos fill:#f9f9f9,stroke:#333,stroke-width:1px
    style Custom fill:#f9f9f9,stroke:#333,stroke-width:1px
    style Iter fill:#f9f9f9,stroke:#333,stroke-width:1px
    style Indexes fill:#f9f9f9,stroke:#333,stroke-width:1px
```

Sources:
- examples/notebooks/tutorials/udf.ipynb:54-136
- examples/notebooks/tutorials/asynctransformer.ipynb:56-72
- examples/notebooks/tutorials/windowby_manual.ipynb:54-72
- examples/notebooks/tutorials/join_manual.ipynb:54-71
- examples/notebooks/tutorials/iterate.ipynb:54-62
- examples/notebooks/tutorials/custom_reducers.ipynb:56-112
- examples/notebooks/tutorials/indexes.ipynb:54-72

## Summary

Pathway's advanced data processing capabilities provide powerful tools for complex data transformation and analysis tasks. These capabilities enable you to implement sophisticated processing logic while maintaining the consistency, performance, and reactivity that Pathway is designed for.

By leveraging these advanced features, you can build complex data processing pipelines that handle both static and streaming data with the same code, making Pathway a versatile tool for a wide range of data processing scenarios.

For more details on specific advanced processing capabilities, refer to the dedicated pages for each feature:

- [User-Defined Functions](#4.1)
- [Asynchronous Transformations](#4.2)
- [Time-Series Processing](#4.3)
- [Advanced Joins](#4.4)
- [Algorithmic Processing](#4.5)

---

# Page: User-Defined Functions

# User-Defined Functions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/notebooks/showcases/live-data-jupyter.ipynb](examples/notebooks/showcases/live-data-jupyter.ipynb)
- [examples/notebooks/tutorials/asof_join.ipynb](examples/notebooks/tutorials/asof_join.ipynb)
- [examples/notebooks/tutorials/asynctransformer.ipynb](examples/notebooks/tutorials/asynctransformer.ipynb)
- [examples/notebooks/tutorials/basic_datatypes.ipynb](examples/notebooks/tutorials/basic_datatypes.ipynb)
- [examples/notebooks/tutorials/consistency.ipynb](examples/notebooks/tutorials/consistency.ipynb)
- [examples/notebooks/tutorials/custom_reducers.ipynb](examples/notebooks/tutorials/custom_reducers.ipynb)
- [examples/notebooks/tutorials/from_pandas.ipynb](examples/notebooks/tutorials/from_pandas.ipynb)
- [examples/notebooks/tutorials/fs_connector.ipynb](examples/notebooks/tutorials/fs_connector.ipynb)
- [examples/notebooks/tutorials/gaussian-filtering-python.ipynb](examples/notebooks/tutorials/gaussian-filtering-python.ipynb)
- [examples/notebooks/tutorials/groupby_reduce_manual.ipynb](examples/notebooks/tutorials/groupby_reduce_manual.ipynb)
- [examples/notebooks/tutorials/iterate.ipynb](examples/notebooks/tutorials/iterate.ipynb)
- [examples/notebooks/tutorials/join_manual.ipynb](examples/notebooks/tutorials/join_manual.ipynb)
- [examples/notebooks/tutorials/option-greeks.ipynb](examples/notebooks/tutorials/option-greeks.ipynb)
- [examples/notebooks/tutorials/udf.ipynb](examples/notebooks/tutorials/udf.ipynb)
- [examples/notebooks/tutorials/upsampling.ipynb](examples/notebooks/tutorials/upsampling.ipynb)

</details>



User-Defined Functions (UDFs) in Pathway enable developers to create custom data transformation logic using Python functions when built-in operations are insufficient. UDFs provide a bridge between Pathway's native Rust-powered expressions and arbitrary Python code, allowing integration with external libraries and complex custom logic while maintaining streaming data processing capabilities.

This document covers synchronous and asynchronous UDFs, caching strategies, error handling, and performance considerations. For table-level asynchronous transformations, see [Asynchronous Transformations](#4.2). For aggregation-specific custom logic, see [Reducers and Aggregations](#4.5).

## UDF Architecture and Execution Flow

UDFs in Pathway operate within the Python-Rust bridge architecture, where user-defined Python functions are executed on individual table rows while maintaining consistency with the streaming dataflow engine.

```mermaid
graph TB
    subgraph "User Python Code"
        PYTHON_FUNC["@pw.udf decorated function"]
        USER_LOGIC["Custom Python logic<br/>External library calls"]
    end
    
    subgraph "Pathway UDF System"
        UDF_DECORATOR["pw.udf decorator"]
        UDF_WRAPPER["UDF wrapper"]
        CONFIG["UDF Configuration<br/>• deterministic<br/>• cache_strategy<br/>• timeout<br/>• retry_strategy"]
        CACHE["Caching Layer<br/>• InMemoryCache<br/>• DiskCache"]
    end
    
    subgraph "Pathway Table Processing"
        TABLE_ROW["Table Row Data"]
        EXPRESSION_ENGINE["Expression Engine"]
        RUST_ENGINE["Rust Dataflow Engine"]
    end
    
    subgraph "Output"
        RESULT_COLUMN["Result Column"]
        TYPE_SYSTEM["Type System<br/>Return type validation"]
    end
    
    PYTHON_FUNC --> UDF_DECORATOR
    USER_LOGIC --> PYTHON_FUNC
    UDF_DECORATOR --> UDF_WRAPPER
    UDF_WRAPPER --> CONFIG
    CONFIG --> CACHE
    
    TABLE_ROW --> EXPRESSION_ENGINE
    EXPRESSION_ENGINE --> UDF_WRAPPER
    UDF_WRAPPER --> PYTHON_FUNC
    PYTHON_FUNC --> TYPE_SYSTEM
    TYPE_SYSTEM --> RESULT_COLUMN
    RESULT_COLUMN --> RUST_ENGINE
```

Sources: `examples/notebooks/tutorials/udf.ipynb:54-86`, `examples/notebooks/tutorials/udf.ipynb:562-625`

## Basic UDF Declaration and Usage

### Simple UDF Creation

UDFs are created by decorating Python functions with `@pw.udf`. The decorator transforms regular Python functions into Pathway expressions that can be applied to table columns.

```python
@pw.udf
def increment(x: int) -> int:
    return x + 1

# Usage in table transformation
result = table.with_columns(incremented=increment(table.value))
```

### Type Annotations and Schema Integration

UDFs require proper type annotations to integrate with Pathway's type system. The return type can be specified either through function annotations or the decorator parameter.

```python
# Return type via annotation
@pw.udf
def process_data(x: int) -> float:
    return x * 0.5

# Return type via decorator
@pw.udf(return_type=float)
def process_data_alt(x: int):
    return x * 0.5
```

Sources: `examples/notebooks/tutorials/udf.ipynb:82-86`, `examples/notebooks/tutorials/udf.ipynb:191-199`

## UDF Configuration Options

### Determinism Control

The `deterministic` parameter controls whether Pathway memoizes UDF results for consistency in streaming scenarios.

| Parameter | Behavior | Use Case |
|-----------|----------|----------|
| `deterministic=True` | No result memoization, faster execution | Pure functions with consistent outputs |
| `deterministic=False` | Results memoized until row deletion | Non-deterministic or external API calls |

```python
@pw.udf(deterministic=True)
def pure_function(x: int) -> int:
    return x * 2

@pw.udf(deterministic=False)  # Default
def external_api_call(x: str) -> str:
    return requests.get(f"api.example.com/{x}").text
```

### None Propagation

The `propagate_none` parameter automatically handles `None` values in input arguments.

```python
@pw.udf(propagate_none=True)
def safe_multiply(a: int, b: int) -> int:
    return a * b  # Not called if either a or b is None
```

Sources: `examples/notebooks/tutorials/udf.ipynb:481-499`, `examples/notebooks/tutorials/udf.ipynb:422-467`

## Caching Strategies

UDFs support multiple caching strategies for expensive computations:

```mermaid
graph TB
    subgraph "Caching Strategy Options"
        NO_CACHE["No Caching<br/>Default behavior"]
        IN_MEMORY["InMemoryCache<br/>• Fast access<br/>• Lost on restart"]
        DISK_CACHE["DiskCache<br/>• Persistent across restarts<br/>• Requires persistence config"]
    end
    
    subgraph "Cache Implementation"
        CACHE_KEY["Cache Key Generation<br/>Based on function arguments"]
        CACHE_LOOKUP["Cache Lookup"]
        FUNCTION_EXEC["Function Execution"]
        CACHE_STORE["Cache Storage"]
    end
    
    subgraph "Performance Impact"
        REDUCED_COMPUTE["Reduced Computation"]
        MEMORY_USAGE["Memory Usage Optimization"]
        RESTART_RECOVERY["Restart Recovery (DiskCache)"]
    end
    
    IN_MEMORY --> CACHE_KEY
    DISK_CACHE --> CACHE_KEY
    CACHE_KEY --> CACHE_LOOKUP
    CACHE_LOOKUP --> FUNCTION_EXEC
    FUNCTION_EXEC --> CACHE_STORE
    
    CACHE_LOOKUP --> REDUCED_COMPUTE
    CACHE_STORE --> MEMORY_USAGE
    DISK_CACHE --> RESTART_RECOVERY
```

```python
# In-memory caching
@pw.udf(cache_strategy=pw.udfs.InMemoryCache())
def expensive_computation(x: int) -> float:
    return complex_calculation(x)

# Disk-based caching (requires persistence)
@pw.udf(cache_strategy=pw.udfs.DiskCache())
def ml_inference(data: str) -> float:
    return model.predict(preprocess(data))
```

Sources: `examples/notebooks/tutorials/udf.ipynb:652-759`, `examples/notebooks/tutorials/udf.ipynb:775-827`

## Asynchronous UDFs

### Async UDF Configuration

Asynchronous UDFs enable non-blocking execution for I/O-bound operations:

```python
@pw.udf(return_type=str)
async def fetch_data(url: str) -> str:
    async with aiohttp.ClientSession() as session:
        async with session.get(url) as response:
            return await response.text()

# Configuration options
@pw.udf(
    return_type=dict,
    capacity=50,  # Max concurrent operations
    timeout=30.0,  # Timeout in seconds
    retry_strategy=pw.udfs.ExponentialBackoffRetryStrategy(max_retries=3)
)
async def api_call_with_retry(endpoint: str) -> dict:
    return await make_api_request(endpoint)
```

### AsyncTransformer vs Async UDFs

While both handle asynchronous operations, they serve different purposes:

| Feature | Async UDF | AsyncTransformer |
|---------|-----------|------------------|
| **Scope** | Single column/row | Entire table |
| **Concurrency** | Row-level batching | Fully asynchronous |
| **Output** | Single column | Multiple columns via dictionary |
| **Error Handling** | Per-call basis | Separate `successful` and `failed` tables |
| **Consistency** | Within batch | Configurable via `instance` parameter |

Sources: `examples/notebooks/tutorials/udf.ipynb:852-941`, `examples/notebooks/tutorials/asynctransformer.ipynb:56-71`

## Custom Reducers

Custom reducers are specialized UDFs for aggregation operations, implemented through the `BaseCustomAccumulator` class:

```mermaid
graph TB
    subgraph "Custom Reducer Architecture"
        ACCUMULATOR["BaseCustomAccumulator<br/>• from_row()<br/>• update()<br/>• compute_result()<br/>• retract()<br/>• neutral()"]
        UDF_REDUCER["pw.reducers.udf_reducer()"]
        GROUPBY["Table.groupby()"]
        REDUCE["GroupedTable.reduce()"]
    end
    
    subgraph "Accumulator Lifecycle"
        FROM_ROW["from_row(row)<br/>Initialize from single row"]
        UPDATE["update(other)<br/>Combine accumulators"]
        COMPUTE["compute_result()<br/>Produce final result"]
        RETRACT["retract(other)<br/>Handle deletions"]
    end
    
    subgraph "Streaming Support"
        INCREMENTAL["Incremental Updates"]
        NEGATIVE_UPDATES["Negative Update Handling"]
        STATE_MANAGEMENT["State Management"]
    end
    
    ACCUMULATOR --> UDF_REDUCER
    UDF_REDUCER --> GROUPBY
    GROUPBY --> REDUCE
    
    FROM_ROW --> UPDATE
    UPDATE --> COMPUTE
    UPDATE --> RETRACT
    
    RETRACT --> INCREMENTAL
    UPDATE --> NEGATIVE_UPDATES
    COMPUTE --> STATE_MANAGEMENT
```

```python
class StandardDeviationAccumulator(pw.BaseCustomAccumulator):
    def __init__(self, count, sum_val, sum_sq):
        self.count = count
        self.sum_val = sum_val
        self.sum_sq = sum_sq

    @classmethod
    def from_row(cls, row):
        [value] = row
        return cls(1, value, value**2)

    def update(self, other):
        self.count += other.count
        self.sum_val += other.sum_val
        self.sum_sq += other.sum_sq

    def compute_result(self) -> float:
        mean = self.sum_val / self.count
        return (self.sum_sq / self.count) - (mean**2)

# Usage
stddev_reducer = pw.reducers.udf_reducer(StandardDeviationAccumulator)
result = table.groupby(table.category).reduce(
    category=table.category,
    std_dev=stddev_reducer(table.value)
)
```

Sources: `examples/notebooks/tutorials/custom_reducers.ipynb:83-111`, `examples/notebooks/tutorials/custom_reducers.ipynb:121-128`

## External Library Integration

UDFs provide seamless integration with external Python libraries:

```python
# Scientific computing with scipy
from scipy.stats import norm

@pw.udf(return_type=float)
def normal_quantile(probability: float) -> float:
    return norm.ppf(probability)

# Pandas integration
import pandas as pd

@pw.udf
def is_leap_year(timestamp: pd.Timestamp) -> bool:
    return timestamp.is_leap_year

# Machine learning inference
@pw.udf(return_type=float, cache_strategy=pw.udfs.InMemoryCache())
def model_prediction(features: str) -> float:
    feature_vector = json.loads(features)
    return trained_model.predict([feature_vector])[0]
```

Sources: `examples/notebooks/tutorials/udf.ipynb:352-366`, `examples/notebooks/tutorials/udf.ipynb:408-415`

## Performance Considerations and Best Practices

### UDF Execution Overhead

UDFs introduce Python-Rust bridge overhead and should be used judiciously:

- **Prefer native operations**: Use built-in Pathway expressions when possible
- **Batch processing**: Leverage deterministic UDFs for better performance
- **Caching**: Use appropriate caching strategies for expensive operations
- **Async for I/O**: Use async UDFs for network calls and file operations

### Side Effects and Consistency

UDFs should be pure functions without side effects:

```python
# Avoid - side effects in UDFs
@pw.udf
def bad_udf(x: int) -> int:
    global counter
    counter += 1  # Side effect
    send_notification(x)  # External side effect
    return x * 2

# Prefer - pure function
@pw.udf(deterministic=True)
def good_udf(x: int) -> int:
    return x * 2
```

For side effects, use `pw.io.subscribe` instead of UDFs.

Sources: `examples/notebooks/tutorials/udf.ipynb:631-644`, `examples/notebooks/tutorials/udf.ipynb:297-301`

## Error Handling and Retry Strategies

UDFs support configurable retry strategies for handling failures:

```python
# Exponential backoff retry
@pw.udf(
    return_type=str,
    retry_strategy=pw.udfs.ExponentialBackoffRetryStrategy(
        initial_delay=1.0,
        backoff_factor=2.0,
        max_retries=3
    )
)
async def resilient_api_call(endpoint: str) -> str:
    return await external_api.get(endpoint)

# Fixed delay retry
@pw.udf(
    return_type=dict,
    retry_strategy=pw.udfs.FixedDelayRetryStrategy(
        delay=5.0,
        max_retries=2
    )
)
async def database_query(query: str) -> dict:
    return await db.execute(query)
```

Sources: `examples/notebooks/tutorials/asynctransformer.ipynb:285-294`

---

# Page: Asynchronous Transformations

# Asynchronous Transformations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/notebooks/showcases/live-data-jupyter.ipynb](examples/notebooks/showcases/live-data-jupyter.ipynb)
- [examples/notebooks/tutorials/asof_join.ipynb](examples/notebooks/tutorials/asof_join.ipynb)
- [examples/notebooks/tutorials/asynctransformer.ipynb](examples/notebooks/tutorials/asynctransformer.ipynb)
- [examples/notebooks/tutorials/basic_datatypes.ipynb](examples/notebooks/tutorials/basic_datatypes.ipynb)
- [examples/notebooks/tutorials/consistency.ipynb](examples/notebooks/tutorials/consistency.ipynb)
- [examples/notebooks/tutorials/custom_reducers.ipynb](examples/notebooks/tutorials/custom_reducers.ipynb)
- [examples/notebooks/tutorials/from_pandas.ipynb](examples/notebooks/tutorials/from_pandas.ipynb)
- [examples/notebooks/tutorials/fs_connector.ipynb](examples/notebooks/tutorials/fs_connector.ipynb)
- [examples/notebooks/tutorials/gaussian-filtering-python.ipynb](examples/notebooks/tutorials/gaussian-filtering-python.ipynb)
- [examples/notebooks/tutorials/groupby_reduce_manual.ipynb](examples/notebooks/tutorials/groupby_reduce_manual.ipynb)
- [examples/notebooks/tutorials/iterate.ipynb](examples/notebooks/tutorials/iterate.ipynb)
- [examples/notebooks/tutorials/join_manual.ipynb](examples/notebooks/tutorials/join_manual.ipynb)
- [examples/notebooks/tutorials/option-greeks.ipynb](examples/notebooks/tutorials/option-greeks.ipynb)
- [examples/notebooks/tutorials/udf.ipynb](examples/notebooks/tutorials/udf.ipynb)
- [examples/notebooks/tutorials/upsampling.ipynb](examples/notebooks/tutorials/upsampling.ipynb)

</details>



Asynchronous Transformations in Pathway provide a powerful mechanism for processing data in a fully asynchronous manner. Unlike [User-Defined Functions (UDFs)](#4.1), which operate on individual rows and within a single batch, AsyncTransformer allows for concurrent processing of multiple rows across different batches and can return multiple columns at once.

This document covers how to create, use, and configure AsyncTransformers, with a focus on consistency management options for different use cases.

## Overview of AsyncTransformer

AsyncTransformer is a component in Pathway that enables you to perform asynchronous operations on a Pathway Table. It operates directly on the whole table and returns a new table with the processed results.

```mermaid
flowchart TD
    subgraph "Input Processing"
        InputTable["Input Table"]
        AsyncInvoke["Async invoke() method"]
    end
    
    subgraph "Transformation Results"
        SuccessfulTable["successful Table"]
        FailedTable["failed Table"]
    end
    
    InputTable --> AsyncTransformer
    AsyncTransformer --> AsyncInvoke
    AsyncInvoke -->|"Completed calls"| SuccessfulTable
    AsyncInvoke -->|"Failed/timed out calls"| FailedTable
    
    class AsyncTransformer,AsyncInvoke important;
```

Key characteristics of AsyncTransformer:
- Fully asynchronous - starts the `invoke` method for every row without waiting for previous batches
- Returns results with new processing times when calls are completed
- Provides access to both successful and failed transformations
- Offers configurable consistency guarantees

Sources: [examples/notebooks/tutorials/asynctransformer.ipynb:56-65]()

## Creating an AsyncTransformer

To create an AsyncTransformer, you need to:
1. Define an output schema
2. Create a class that inherits from `pw.AsyncTransformer`
3. Implement the `invoke` method as a coroutine

### Defining the Output Schema

First, define a schema for the output table:

```mermaid
classDiagram
    class OutputSchema {
        <<Schema>>
        +value: int
        +ret: int
    }
    
    class AsyncTransformer {
        <<AsyncTransformer>>
        +output_schema: OutputSchema
        +async invoke(value: int): dict
    }
    
    AsyncTransformer --> OutputSchema: uses
```

The schema specifies the column names and types that your transformer will produce.

Sources: [examples/notebooks/tutorials/asynctransformer.ipynb:89-92]()

### Implementing the AsyncTransformer

Next, create a class that inherits from `pw.AsyncTransformer` and implement the `invoke` method:

```python
class SimpleAsyncTransformer(pw.AsyncTransformer, output_schema=OutputSchema):
    async def invoke(self, value: int) -> dict:
        await asyncio.sleep(value / 10)
        return dict(value=value, ret=value + 1)
```

Important points about the `invoke` method:
- It must be declared with the `async` keyword as it's a coroutine
- The argument names must match column names in the input table
- Additional arguments can be included with default values
- It must return a dictionary with keys matching the output schema fields

Sources: [examples/notebooks/tutorials/asynctransformer.ipynb:95-98]()

## Using AsyncTransformer

### Basic Usage

To use an AsyncTransformer, instantiate it with an input table and access the `successful` property:

```python
result = SimpleAsyncTransformer(input_table=table).successful
```

The resulting table contains the output of successful transformations.

Sources: [examples/notebooks/tutorials/asynctransformer.ipynb:142-143]()

### Handling Failed Calls

When `invoke` raises an exception or times out, the corresponding row isn't included in the `successful` table. Failed rows are accessible via the `failed` property:

```mermaid
flowchart LR
    Input["Input Table"] --> AsyncTransformer
    AsyncTransformer --> Successful["successful property"]
    AsyncTransformer --> Failed["failed property"]
    
    Successful -->|"Contains successfully transformed rows"| FinalTable
    Failed -->|"Contains only IDs of failed rows"| ErrorHandling
```

The `failed` table contains only the row IDs with NULL values for other columns, as no values could be returned from the failed call.

Sources: [examples/notebooks/tutorials/asynctransformer.ipynb:204-236]()

You can join the `failed` table with the input table to see which input values caused failures:

```python
failed = transformer.failed.join(table, pw.left.id == pw.right.id, id=pw.left.id).select(
    pw.right.value
)
```

Sources: [examples/notebooks/tutorials/asynctransformer.ipynb:263-267]()

## Controlling AsyncTransformer Behavior

You can customize the behavior of AsyncTransformer using the `with_options` method:

```python
transformer = SimpleAsyncTransformer(input_table=table).with_options(
    capacity=10,
    timeout=0.9,
    retry_strategy=pw.udfs.ExponentialBackoffRetryStrategy(retries=3),
    cache_strategy=pw.udfs.InMemoryCache()
)
```

Available options include:
- `capacity`: Maximum number of concurrent operations
- `timeout`: Maximum time (in seconds) to wait for function result
- `retry_strategy`: Strategy for handling retries (e.g., `ExponentialBackoffRetryStrategy`, `FixedDelayRetryStrategy`)
- `cache_strategy`: Caching strategy (e.g., `DiskCache`, `InMemoryCache`)

Sources: [examples/notebooks/tutorials/asynctransformer.ipynb:284-298](), [examples/notebooks/tutorials/asynctransformer.ipynb:320-325]()

## Consistency in AsyncTransformers

AsyncTransformer offers different levels of consistency guarantees for processing data.

### Default Consistency (Per-Key Ordering)

By default, AsyncTransformer preserves order for a given key. If a row is still being processed and an update to that row finishes earlier, the update waits for the original row to complete before being returned.

```mermaid
sequenceDiagram
    participant E as Engine
    participant A as AsyncTransformer
    participant R1 as Row 1 Processing
    participant R1U as Row 1 Update Processing
    
    E->>A: Process Row 1
    A->>R1: Start processing
    E->>A: Process Row 1 Update
    A->>R1U: Start processing
    R1U-->>A: Finishes early
    Note over A,R1U: Update waits for original
    R1-->>A: Original finishes
    A->>E: Return original result
    A->>E: Return update result
```

This ensures that updates cannot have earlier times than the original rows, preserving correctness of computations.

Sources: [examples/notebooks/tutorials/asynctransformer.ipynb:338-452]()

### Partial Consistency with `instance`

You can guarantee order within a group of records using the `instance` parameter:

```python
result = GroupAsyncTransformer(input_table=sums, instance=pw.this.group % 2).successful
```

With `instance`, rows within a single instance are ordered - results for rows with higher initial processing times cannot overtake results for rows with lower times within the same instance.

```mermaid
flowchart LR
    subgraph "Instance 0"
        GroupA["Group 2"] 
        GroupC["Group 4"]
    end
    
    subgraph "Instance 1"
        GroupB["Group 1"]
        GroupD["Group 3"]
    end
    
    Note["Results within each instance<br>wait for each other"]
    
    GroupA -->|"Synchronizes with"| GroupC
    GroupB -->|"Synchronizes with"| GroupD
```

This allows you to synchronize results across different groups by assigning them to the same instance.

Sources: [examples/notebooks/tutorials/asynctransformer.ipynb:453-566]()

### Full Consistency

To make the output preserve the temporal ordering of the input, set `instance` to the same value for all rows:

```python
result = GroupAsyncTransformer(input_table=sums, instance=0).successful
```

With this setting, results for rows with a given time wait for all previous times to finish before being returned. Rows with a given time are returned together and have the same time assigned.

Sources: [examples/notebooks/tutorials/asynctransformer.ipynb:605-648]()

### Failing Calls and Consistency

If the `instance` parameter is used and a call for a given instance fails, the instance enters a failed state from that time. AsyncTransformer requires all calls with a given (instance, processing time) pair to finish successfully.

This ensures that partial results for an instance at a specific time aren't returned, which could lead to an inconsistent state.

Sources: [examples/notebooks/tutorials/asynctransformer.ipynb:654-707]()

## AsyncTransformer vs UDFs

Here's a comparison between AsyncTransformer and UDFs:

| Feature | AsyncTransformer | Asynchronous UDFs |
|---------|------------------|-------------------|
| Asynchronicity | Fully asynchronous across batches | Asynchronous only within a single batch |
| Return values | Can return multiple columns | Returns values to a single column |
| Consistency | Configurable via `instance` parameter | No explicit consistency controls |
| Processing model | Row-by-row with independent timing | Batch-oriented processing |

Understanding these differences helps choose the right tool for your data processing needs.

Sources: [examples/notebooks/tutorials/asynctransformer.ipynb:714-725]()

## Summary

AsyncTransformer provides a powerful way to process data asynchronously in Pathway. By offering configurable consistency guarantees and handling of failures, it enables complex data processing scenarios while maintaining the integrity of your data flows.

Key takeaways:
- AsyncTransformer processes rows independently and asynchronously
- You can control tradeoffs between speed and consistency
- Failed transformations are explicitly handled via the `failed` property
- Behavior can be fine-tuned with options like timeout, capacity, and caching

For synchronous processing needs, consider using standard [UDFs](#4.1) instead.

---

# Page: Time-Series Processing

# Time-Series Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/notebooks/showcases/fuzzy_join_part1.ipynb](examples/notebooks/showcases/fuzzy_join_part1.ipynb)
- [examples/notebooks/showcases/fuzzy_join_part2.ipynb](examples/notebooks/showcases/fuzzy_join_part2.ipynb)
- [examples/notebooks/tutorials/combining-time-series.ipynb](examples/notebooks/tutorials/combining-time-series.ipynb)
- [examples/notebooks/tutorials/indexes.ipynb](examples/notebooks/tutorials/indexes.ipynb)
- [examples/notebooks/tutorials/windowby_manual.ipynb](examples/notebooks/tutorials/windowby_manual.ipynb)

</details>



This document explains how Pathway processes time-series data, focusing on windowing operations, time-based joins, and consistency guarantees for handling streaming time-based data. For information about asynchronous transformations that can be used with time-series data, see [Asynchronous Transformations](#4.2).

## Overview of Time-Series Processing in Pathway

Pathway provides robust capabilities for time-series data processing in both streaming and batch contexts. It offers specialized operators for windowing, temporal joins, and consistent handling of out-of-order data - all critical for working with time-based data streams.

```mermaid
flowchart TB
    subgraph "Time-Series Processing Components"
        TimeWindows["Time Windows"]
        TemporalJoins["Temporal Joins"]
        Consistency["Consistency Guarantees"]
    end

    subgraph "Window Types"
        Sliding["Sliding Windows"]
        Tumbling["Tumbling Windows"]
        Session["Session Windows"]
    end
    
    subgraph "Join Types"
        ASOF["ASOF Joins"]
        IntervalJoin["Interval Joins"]
    end

    TimeWindows --> Sliding & Tumbling & Session
    TemporalJoins --> ASOF & IntervalJoin
    
    class TimeWindows,TemporalJoins,Consistency emphasis;
```

Sources: examples/notebooks/tutorials/windowby_manual.ipynb, examples/notebooks/tutorials/consistency.ipynb, examples/notebooks/tutorials/asof_join.ipynb

## Temporal Windows

Pathway provides three primary windowing operations for grouping time-series data points:

### Windowing Operation Flow

```mermaid
flowchart TB
    subgraph "Windowing with table.windowby()"
        TableData["table.windowby(table.time, window=window_type, instance=table.name)"]
        
        subgraph "Window Types"
            Session["pw.temporal.session(max_gap=timedelta)"]
            Sliding["pw.temporal.sliding(duration=timedelta, hop=timedelta)"]
            Tumbling["pw.temporal.tumbling(duration=timedelta)"]
        end
        
        TableData --> Session & Sliding & Tumbling
        
        subgraph "Window Columns"
            WindowStart["pw.this._pw_window_start"]
            WindowEnd["pw.this._pw_window_end"]
            WindowInstance["pw.this._pw_instance"]
        end
        
        Session --> WindowStart & WindowEnd & WindowInstance
        Sliding --> WindowStart & WindowEnd & WindowInstance
        Tumbling --> WindowStart & WindowEnd & WindowInstance
    end
    
    TableData --> ReduceOp["reduce() with pw.reducers"]
    ReduceOp --> AggregatedResults["Aggregated Time-Series Results"]
```

Sources: [examples/notebooks/tutorials/windowby_manual.ipynb:170-182]()

### Window Types

1. **Session Windows**: Group adjacent events based on activity gaps, using `max_gap` parameter.

```python
window = pw.temporal.session(max_gap=timedelta(hours=2))
```

2. **Sliding Windows**: Create overlapping windows with specified `duration` and `hop` intervals.

```python
window = pw.temporal.sliding(duration=timedelta(hours=10), hop=timedelta(hours=3))
```

3. **Tumbling Windows**: Non-overlapping fixed-size windows using only `duration`.

```python
window = pw.temporal.tumbling(duration=timedelta(hours=5))
```

### Windowing Usage Pattern

The `windowby` operation follows this pattern:

```python
result = table.windowby(
    table.time,
    window=window_function,
    instance=table.name,  # Group by instance for parallel processing
).reduce(
    name=pw.this._pw_instance,
    window_start=pw.this._pw_window_start,
    window_end=pw.this._pw_window_end,
    total=pw.reducers.sum(pw.this.value),
)
```

The windowing operation provides special columns:
- `_pw_window_start`: Window start time
- `_pw_window_end`: Window end time  
- `_pw_instance`: Instance identifier

Sources: [examples/notebooks/tutorials/windowby_manual.ipynb:170-182](), [examples/notebooks/tutorials/windowby_manual.ipynb:230-242](), [examples/notebooks/tutorials/windowby_manual.ipynb:286-298]()

## Temporal Joins

Pathway provides specialized join operations for aligning time-series data from different sources.

### As-Of-Now Join Operations

```mermaid
flowchart TB
    subgraph "Join Types for Time-Series"
        QueriesTable["queries table"]
        DataTable["data table (continuously updated)"]
        
        QueriesTable --> RegularJoin["join()"]
        QueriesTable --> AsofNowJoin["asof_now_join()"]
        DataTable --> RegularJoin
        DataTable --> AsofNowJoin
        
        subgraph "Join Behavior"
            RegularJoin --> UpdatesAnswers["Updates answers to old queries"]
            AsofNowJoin --> ForgetQueries["Forgets queries after answering"]
        end
        
        subgraph "KNN Index Operations"
            GetNearest["index.get_nearest_items()"]
            GetNearestAsof["index.get_nearest_items_asof_now()"]
        end
        
        RegularJoin --> GetNearest
        AsofNowJoin --> GetNearestAsof
    end
```

Sources: [examples/notebooks/tutorials/indexes.ipynb:216-280]()

### ASOF Now Join

The `asof_now_join` operation answers queries once based on current data state, then forgets the query. This is useful for query-response systems where you don't want historical answers updated.

Key differences between join types:

| Operation | Updates Old Queries | Memory Usage | Use Case |
|-----------|-------------------|--------------|----------|
| `join()` | Yes | High (keeps all queries) | Real-time monitoring |
| `asof_now_join()` | No | Low (forgets queries) | One-time query answering |

Example usage:

```python
# Regular join - updates answers when data changes
answers = queries.join(
    total_visits_by_country, 
    pw.left.country == pw.right.country
).select(pw.left.query_id, pw.this.country, pw.right.visits)

# ASOF now join - answers once and forgets
answers = queries.asof_now_join(
    total_visits_by_country, 
    pw.left.country == pw.right.country
).select(pw.left.query_id, pw.this.country, pw.right.visits)
```

Sources: [examples/notebooks/tutorials/indexes.ipynb:196-278]()

### KNN Index Temporal Operations

For nearest neighbor operations on time-series data:

```python
# Updates results as index changes
result_with_updates = queries + index.get_nearest_items(queries.coords, k=2)

# Returns results once, doesn't update old queries
result_asof_now = queries + index.get_nearest_items_asof_now(queries.coords, k=2)
```

Sources: [examples/notebooks/tutorials/indexes.ipynb:365-405]()

### Time-Series Combination Joins

For combining multiple time-series with different timestamps:

```python
# Concatenate timestamps from multiple series
merged_timestamps = pw.Table.concat_reindex(
    t1_timestamp[["timestamp"]], 
    t2_timestamp[["timestamp"]]
)

# Join to add positions from both series
joined_table = (
    merged_timestamps.join_left(t1_timestamp, pw.left.timestamp == pw.right.timestamp)
    .select(*pw.left, **pw.right[["lat", "lng", "alt"]].with_suffix("_1"))
    .join_left(t2_timestamp, pw.left.timestamp == pw.right.timestamp)
    .select(*pw.left, **pw.right[["lat", "lng", "alt"]].with_suffix("_2"))
)
```

Sources: [examples/notebooks/tutorials/combining-time-series.ipynb:423-506]()

## Time-Series Consistency Guarantees

Pathway provides strong consistency guarantees for time-series processing, ensuring accurate results even with out-of-order data arrival.

```mermaid
flowchart TB
    subgraph "Consistency Mechanisms"
        direction TB
        TimeTracking["Explicit timestamp tracking"]
        BatchProcessing["Batch-based processing"]
        Persistence["State persistence"]
    end
    
    InputEvents[("Input Events with Timestamps")] --> TimeTracking
    TimeTracking --> ConsistentOutputs["Consistent Outputs"]
    
    subgraph "Consistency Properties"
        direction TB
        EventualConsistency["Eventually consistent results"]
        ExactlyOnce["Exactly-once processing"]
        OutOfOrder["Out-of-order data handling"]
    end
    
    ConsistentOutputs --> EventualConsistency & ExactlyOnce & OutOfOrder
```

Sources: examples/notebooks/tutorials/consistency.ipynb, examples/notebooks/tutorials/asynctransformer.ipynb

### Out-of-Order Data Handling

Pathway can process data points that arrive out of chronological order by explicitly tracking timestamps and maintaining the correct state. This ensures that late-arriving data is incorporated correctly into time windows and aggregations.

Key behaviors:
- Each data point is processed with its associated timestamp
- Results are updated when late data arrives
- Window calculations are recomputed when necessary
- Outputs reflect the complete state as if all data had arrived in order

### Consistency Levels

Pathway offers different consistency modes when working with asynchronous transformations:

1. **Per-key consistency**: Preserves order for a given key (default)
2. **Partial consistency**: Guarantees order within specified groups using the `instance` parameter
3. **Full consistency**: Preserves temporal ordering across all data

Example of configuring consistency:

```python
# Per-key consistency (default)
result = AsyncTransformer(input_table=data).successful

# Partial consistency (by group)
result = AsyncTransformer(input_table=data, instance=pw.this.group % 2).successful

# Full consistency
result = AsyncTransformer(input_table=data, instance=0).successful
```

Sources: examples/notebooks/tutorials/asynctransformer.ipynb, examples/notebooks/tutorials/consistency.ipynb

## Advanced Time-Series Operations

### Time-Series Interpolation

Pathway provides interpolation capabilities for filling missing values in time-series data.

```mermaid
flowchart TB
    subgraph "Time-Series Interpolation Process"
        ConcatStep["pw.Table.concat_reindex()"]
        JoinStep["join_left() operations"]
        InterpolateStep["interpolate() method"]
        
        subgraph "Input Tables"
            TimeSeries1["t1_timestamp (with gaps)"]
            TimeSeries2["t2_timestamp (with gaps)"]
        end
        
        TimeSeries1 --> ConcatStep
        TimeSeries2 --> ConcatStep
        ConcatStep --> MergedTimestamps["merged_timestamps"]
        
        MergedTimestamps --> JoinStep
        TimeSeries1 --> JoinStep
        TimeSeries2 --> JoinStep
        JoinStep --> JoinedTable["joined_table (with None values)"]
        
        JoinedTable --> InterpolateStep
        InterpolateStep --> FilledTable["interpolated_table (complete values)"]
    end
```

Sources: [examples/notebooks/tutorials/combining-time-series.ipynb:545-579]()

### Combining Multiple Time Series

For merging time-series data with different timestamps:

1. **Concatenate timestamps** from all series:
```python
merged_timestamps = pw.Table.concat_reindex(
    t1_timestamp[["timestamp"]], t2_timestamp[["timestamp"]]
)
```

2. **Join to add existing positions** with missing values:
```python
joined_table = (
    merged_timestamps.join_left(t1_timestamp, pw.left.timestamp == pw.right.timestamp)
    .select(*pw.left, **pw.right[["lat", "lng", "alt"]].with_suffix("_1"))
    .join_left(t2_timestamp, pw.left.timestamp == pw.right.timestamp)  
    .select(*pw.left, **pw.right[["lat", "lng", "alt"]].with_suffix("_2"))
)
```

3. **Interpolate missing values**:
```python
interpolated_table = joined_table.interpolate(
    pw.this.timestamp,
    pw.this.lat_1, pw.this.lng_1, pw.this.alt_1,
    pw.this.lat_2, pw.this.lng_2, pw.this.alt_2,
)
```

Sources: [examples/notebooks/tutorials/combining-time-series.ipynb:423-580]()

### Time-Series Processing with Sort Operations

For computing time-based derivatives and sequences:

```python
# Add sorting to get previous/next pointers
interpolated_table += interpolated_table.sort(key=pw.this.timestamp)

# Use ix() to access previous/next values
interpolated_table_prev = interpolated_table.ix(pw.this.prev, optional=True)
interpolated_table_next = interpolated_table.ix(pw.this.next, optional=True)

# Compute speed using temporal differences
table_speed = interpolated_table.select(
    pw.this.timestamp,
    speed_1=compute_speed(
        pw.coalesce(interpolated_table_prev.timestamp, pw.this.timestamp),
        pw.coalesce(interpolated_table_prev.position_1, pw.this.position_1),
        pw.coalesce(interpolated_table_next.timestamp, pw.this.timestamp),
        pw.coalesce(interpolated_table_next.position_1, pw.this.position_1),
    )
)
```

Sources: [examples/notebooks/tutorials/combining-time-series.ipynb:718-784]()

## Best Practices

1. **Choose the appropriate window type**:
   - Use tumbling windows for non-overlapping fixed periods (e.g., hourly statistics)
   - Use sliding windows for moving averages or rolling calculations
   - Use session windows for activity-based grouping (e.g., user sessions)

2. **Handle late data correctly**:
   - Set appropriate window behaviors
   - Consider using `exactly_once_behavior()` for complete results
   - Use `complete_behavior()` for incremental updates

3. **Time alignment considerations**:
   - Use ASOF joins for market data or sparsely sampled series
   - Use interval joins for finding temporally proximate events
   - Consider upsampling when combining series with different rates

4. **Performance optimization**:
   - Limit window sizes when possible
   - Use appropriate instance keys to parallelize processing
   - Consider the tradeoff between update frequency and processing cost

Sources: examples/notebooks/tutorials/windowby_manual.ipynb, examples/notebooks/tutorials/combining-time-series.ipynb, examples/notebooks/tutorials/asof_join.ipynb

## Example Applications

| Application | Recommended Approach | Key Operations |
|-------------|---------------------|----------------|
| Financial market data analysis | ASOF joins, tumbling windows | `asof_join()`, `temporal.tumbling()` |
| IoT sensor fusion | Upsampling, sliding windows | `windowby()` with interpolation, `temporal.sliding()` |
| User session analysis | Session windows | `temporal.session()` |
| Anomaly detection | Sliding windows, signal processing | `temporal.sliding()`, Gaussian filtering |
| Real-time analytics | Tumbling windows with fast updates | `temporal.tumbling()` with `complete_behavior()` |

Sources: examples/notebooks/tutorials/asof_join.ipynb, examples/notebooks/tutorials/upsampling.ipynb, examples/notebooks/tutorials/combining-time-series.ipynb, examples/notebooks/showcases/live-data-jupyter.ipynb

---

# Page: Indexing and Search

# Indexing and Search

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [python/pathway/stdlib/indexing/__init__.py](python/pathway/stdlib/indexing/__init__.py)
- [python/pathway/stdlib/indexing/bm25.py](python/pathway/stdlib/indexing/bm25.py)
- [python/pathway/stdlib/indexing/data_index.py](python/pathway/stdlib/indexing/data_index.py)
- [python/pathway/stdlib/indexing/full_text_document_index.py](python/pathway/stdlib/indexing/full_text_document_index.py)
- [python/pathway/stdlib/indexing/nearest_neighbors.py](python/pathway/stdlib/indexing/nearest_neighbors.py)
- [python/pathway/stdlib/indexing/vector_document_index.py](python/pathway/stdlib/indexing/vector_document_index.py)
- [python/pathway/tests/ml/test_index.py](python/pathway/tests/ml/test_index.py)

</details>



Pathway provides a comprehensive indexing system for efficient data retrieval operations. The indexing framework supports both vector-based similarity search and full-text search capabilities, enabling real-time query processing over large datasets. The system is designed to handle streaming data with incremental updates to indexes.

## Indexing System Overview

The Pathway indexing system consists of several key components that work together to provide efficient search capabilities:

```mermaid
graph TB
    subgraph "Core Index Components"
        DataIndex["DataIndex<br/>Main query interface"]
        InnerIndex["InnerIndex<br/>Abstract base class"]
        IndexFactories["Index Factories<br/>Simplified creation"]
    end

    subgraph "Vector Search Indexes"
        USearchKnn["USearchKnn<br/>HNSW algorithm"]
        BruteForceKnn["BruteForceKnn<br/>Exact search"]
        LshKnn["LshKnn<br/>LSH approximation"]
    end

    subgraph "Text Search Indexes"
        TantivyBM25["TantivyBM25<br/>Full-text search"]
    end

    subgraph "Advanced Indexes"
        HybridIndex["HybridIndex<br/>Multi-index combination"]
    end

    DataIndex --> InnerIndex
    InnerIndex --> USearchKnn
    InnerIndex --> BruteForceKnn
    InnerIndex --> LshKnn
    InnerIndex --> TantivyBM25
    InnerIndex --> HybridIndex
    IndexFactories --> USearchKnn
    IndexFactories --> BruteForceKnn
    IndexFactories --> LshKnn
    IndexFactories --> TantivyBM25
    IndexFactories --> HybridIndex
```

Sources: [python/pathway/stdlib/indexing/data_index.py:277-293](), [python/pathway/stdlib/indexing/__init__.py:1-52]()

## Core Components

### DataIndex

The `DataIndex` class serves as the main interface for querying indexed data. It wraps an `InnerIndex` implementation and provides methods for augmenting search results with supplementary data from a data table.

Key features of `DataIndex`:
- Supports both streaming (`query`) and snapshot (`query_as_of_now`) operations
- Provides configurable result formatting with `collapse_rows` parameter
- Handles metadata filtering using JMESPath expressions
- Automatically manages data table joins with search results

```mermaid
graph TD
    subgraph "DataIndex Query Flow"
        QueryInput["Query Input<br/>query_column"]
        InnerIndexQuery["InnerIndex.query()<br/>Returns matching IDs + scores"]
        DataTableJoin["Join with data_table<br/>Augment with full records"]
        ResultFormat["Result Formatting<br/>collapse_rows option"]
    end

    QueryInput --> InnerIndexQuery
    InnerIndexQuery --> DataTableJoin
    DataTableJoin --> ResultFormat
```

The `DataIndex` constructor takes a `data_table` containing the actual data records and an `inner_index` that handles the search logic.

Sources: [python/pathway/stdlib/indexing/data_index.py:277-293](), [python/pathway/stdlib/indexing/data_index.py:349-410]()

### InnerIndex Abstract Interface

The `InnerIndex` abstract base class defines the interface that all index implementations must follow:

- `query()`: Updates answers when index state changes (streaming mode)
- `query_as_of_now()`: Fixed answers based on current index state (snapshot mode)
- Both methods return tables with `_pw_index_reply` column containing matching IDs and scores

Sources: [python/pathway/stdlib/indexing/data_index.py:205-275]()

## Vector Search

Pathway provides multiple implementations for vector similarity search, each optimized for different use cases and performance requirements.

### USearchKnn

The `USearchKnn` class implements k-nearest neighbors search using the HNSW (Hierarchical Navigable Small World) algorithm via the USearch library. This provides fast approximate nearest neighbor search for high-dimensional vectors.

Key parameters:
- `dimensions`: Vector dimensionality
- `reserved_space`: Initial index capacity
- `metric`: Distance metric (`USearchMetricKind.COS`, `USearchMetricKind.L2SQ`, etc.)
- `connectivity`: Maximum edges per node in HNSW graph
- `expansion_add`/`expansion_search`: Work parameters for indexing/querying

```mermaid
graph LR
    subgraph "USearchKnn Components"
        VectorData["Vector Data<br/>data_column"]
        USearchImpl["USearch HNSW<br/>Implementation"]
        MetricCalc["Distance Metric<br/>Cosine, L2, etc."]
        HNSWGraph["HNSW Graph<br/>Hierarchical structure"]
    end

    VectorData --> USearchImpl
    USearchImpl --> MetricCalc
    USearchImpl --> HNSWGraph
```

Sources: [python/pathway/stdlib/indexing/nearest_neighbors.py:64-167]()

### BruteForceKnn

The `BruteForceKnn` class provides exact k-nearest neighbors search by computing distances to all indexed vectors. While slower for large datasets, it guarantees exact results.

Key parameters:
- `dimensions`: Vector dimensionality  
- `reserved_space`: Initial index capacity
- `auxiliary_space`: Memory for distance calculations
- `metric`: Distance metric (`BruteForceKnnMetricKind.COS`, `BruteForceKnnMetricKind.L2SQ`, etc.)

Sources: [python/pathway/stdlib/indexing/nearest_neighbors.py:169-259]()

### LshKnn

The `LshKnn` class implements approximate k-nearest neighbors using Locality Sensitive Hashing (LSH). This provides scalable approximate search with configurable accuracy-performance tradeoffs.

Key parameters:
- `dimensions`: Vector dimensionality
- `n_or`: Number of OR operations (affects recall)
- `n_and`: Number of AND operations (affects precision)
- `bucket_length`: LSH bucket size
- `distance_type`: Distance metric ("euclidean" or "cosine")

```mermaid
graph TD
    subgraph "LSH Index Structure" 
        InputVectors["Input Vectors"]
        HashFunctions["LSH Hash Functions<br/>n_or × n_and"]
        HashBuckets["Hash Buckets<br/>Locality groups"]
        CandidateSelection["Candidate Selection<br/>From relevant buckets"]
    end

    InputVectors --> HashFunctions
    HashFunctions --> HashBuckets
    HashBuckets --> CandidateSelection
```

Sources: [python/pathway/stdlib/indexing/nearest_neighbors.py:261-404]()

### Embedders Integration

All KNN indexes support automatic embedding generation via the `embedder` parameter. When provided, the embedder UDF is applied to the data column before indexing:

| Index Type | Embedder Support | Use Case |
|------------|------------------|----------|
| `USearchKnn` | Yes | Fast approximate search on embeddings |
| `BruteForceKnn` | Yes | Exact search on embeddings |
| `LshKnn` | Yes | Scalable approximate search |

Sources: [python/pathway/stdlib/indexing/nearest_neighbors.py:51-62]()

## Full-Text Search

Pathway provides full-text search capabilities through the `TantivyBM25` class, which implements the BM25 ranking algorithm using the Tantivy search engine.

### TantivyBM25

The `TantivyBM25` class enables efficient full-text search over document collections with BM25 scoring:

Key parameters:
- `data_column`: Text column to index for search
- `metadata_column`: Optional JSON metadata for filtering
- `ram_budget`: Memory budget for index operations (default: 50MB)
- `in_memory_index`: Whether to store entire index in RAM

```mermaid
graph TD
    subgraph "TantivyBM25 Architecture"
        TextData["Text Documents<br/>data_column"]
        TantivyEngine["Tantivy Search Engine<br/>Rust implementation"]
        BM25Scoring["BM25 Scoring<br/>Term frequency + IDF"]
        InvertedIndex["Inverted Index<br/>Term → Document mapping"]
    end

    TextData --> TantivyEngine
    TantivyEngine --> InvertedIndex
    TantivyEngine --> BM25Scoring
```

The `TantivyBM25` index supports:
- Full-text query parsing and execution
- Metadata filtering using JMESPath expressions  
- Configurable memory management
- Real-time index updates for streaming data

Sources: [python/pathway/stdlib/indexing/bm25.py:40-106]()

### Full-Text Search Usage

```python
# Create BM25 index
bm25_index = TantivyBM25(
    data_column=documents.content,
    metadata_column=documents.metadata,
    ram_budget=100 * 1024 * 1024  # 100MB
)

# Wrap in DataIndex for querying
search_index = DataIndex(documents, bm25_index)

# Execute search queries
results = search_index.query_as_of_now(
    query_column=queries.text,
    number_of_matches=10
)
```

Sources: [python/pathway/tests/ml/test_index.py:534-577]()

## Hybrid Indexing

The `HybridIndex` class combines multiple index types to leverage their complementary strengths. This enables sophisticated retrieval strategies that balance different ranking signals.

### HybridIndex Architecture

A `HybridIndex` merges results from multiple underlying indexes using configurable combination strategies:

```mermaid
graph TD
    subgraph "HybridIndex Components"
        Query["Query Input"]
        Index1["Index 1<br/>e.g., TantivyBM25"]
        Index2["Index 2<br/>e.g., USearchKnn"]
        Index3["Index N<br/>e.g., BruteForceKnn"]
        ScoreMerging["Score Merging<br/>Reciprocal Rank Fusion"]
        FinalResults["Combined Results<br/>Ranked by merged scores"]
    end

    Query --> Index1
    Query --> Index2  
    Query --> Index3
    Index1 --> ScoreMerging
    Index2 --> ScoreMerging
    Index3 --> ScoreMerging
    ScoreMerging --> FinalResults
```

Key features:
- Combines results from heterogeneous index types
- Handles score normalization and merging
- Removes duplicate results across indexes
- Supports configurable result limits (`k` parameter)

Sources: [python/pathway/stdlib/indexing/hybrid_index.py:1-50](), [python/pathway/tests/ml/test_index.py:954-1012]()

### Hybrid Index Usage

```python
# Create individual indexes
bm25_index = TantivyBM25(docs.text, metadata_column=None)
vector_index = USearchKnn(
    docs.embeddings, 
    metadata_column=None,
    dimensions=768,
    metric=USearchMetricKind.COS
)

# Combine into hybrid index
hybrid_index = HybridIndex([bm25_index, vector_index], k=10)
search_index = DataIndex(docs, hybrid_index)

# Query returns results ranked by combined scores
results = search_index.query_as_of_now(
    query_column=queries.text,
    number_of_matches=5
)
```

Sources: [python/pathway/tests/ml/test_index.py:954-1012]()

## Query Operations

The indexing system provides two primary query modes to handle different data processing scenarios:

### Streaming Queries (`query`)

The `query` method provides streaming updates where results change as the index is updated:

```mermaid
graph LR
    subgraph "Streaming Query Flow"
        QueryInput["Query Table<br/>Continuous updates"]
        IndexState["Index State<br/>Dynamic updates"]
        QueryExecution["query() method<br/>Reactive updates"]
        StreamingResults["Results Table<br/>Updates with index changes"]
    end

    QueryInput --> QueryExecution
    IndexState --> QueryExecution
    QueryExecution --> StreamingResults
```

- Results automatically update when new documents are added to the index
- Maintains consistency across incremental index updates
- Suitable for real-time applications requiring live search results

Sources: [python/pathway/stdlib/indexing/data_index.py:349-410]()

### Snapshot Queries (`query_as_of_now`)

The `query_as_of_now` method provides point-in-time results that don't update:

- Results based on current index state at query time
- Fixed results that don't change with subsequent index updates  
- More efficient for one-time queries or batch processing
- Used when you need stable results for downstream processing

Sources: [python/pathway/stdlib/indexing/data_index.py:412-473]()

### Query Parameters

Both query methods support common parameters:

| Parameter | Type | Description |
|-----------|------|-------------|
| `query_column` | `pw.ColumnReference` | Column containing query data |
| `number_of_matches` | `int` or `pw.ColumnExpression` | Maximum results per query |
| `metadata_filter` | `str` or `pw.ColumnExpression` | JMESPath filter expression |
| `collapse_rows` | `bool` | Result formatting (tuple vs individual rows) |

Sources: [python/pathway/stdlib/indexing/data_index.py:349-410](), [python/pathway/stdlib/indexing/data_index.py:412-473]()

### Metadata Filtering

All index types support metadata filtering using JMESPath expressions:

```python
# Filter results where metadata.category equals "tech"
results = index.query_as_of_now(
    query_column=queries.text,
    metadata_filter="category == `tech`"
)

# Complex filters with boolean logic
results = index.query_as_of_now(
    query_column=queries.text,
    metadata_filter="score > `0.5` && category == `tech`"
)
```

Sources: [python/pathway/tests/ml/test_index.py:158-214]()

## Index Factories

Index factories provide simplified creation of common index configurations. They handle parameter validation and provide sensible defaults for different use cases.

### KNN Index Factories

The KNN index factories support automatic dimension detection from embedders:

```mermaid
graph TD
    subgraph "Index Factory Hierarchy"
        KnnIndexFactory["KnnIndexFactory<br/>Base class"]
        UsearchKnnFactory["UsearchKnnFactory<br/>HNSW implementation"]
        BruteForceKnnFactory["BruteForceKnnFactory<br/>Exact search"]
        LshKnnFactory["LshKnnFactory<br/>LSH approximation"]
    end

    subgraph "Factory Configuration"
        Dimensions["dimensions parameter<br/>Vector size"]
        Embedder["embedder parameter<br/>Text-to-vector UDF"]
        AutoDetect["Automatic dimension<br/>detection from embedder"]
    end

    KnnIndexFactory --> UsearchKnnFactory
    KnnIndexFactory --> BruteForceKnnFactory  
    KnnIndexFactory --> LshKnnFactory
    Dimensions --> AutoDetect
    Embedder --> AutoDetect
```

Key features:
- Automatic dimension detection from embedder functions
- Validation that either `dimensions` or `embedder` is provided
- Sensible defaults for algorithm-specific parameters

Sources: [python/pathway/stdlib/indexing/nearest_neighbors.py:406-429](), [python/pathway/stdlib/indexing/nearest_neighbors.py:431-586]()

### Factory Usage Examples

```python
# Create factory with embedder (dimensions auto-detected)
factory = UsearchKnnFactory(
    embedder=my_embedding_function,
    metric=USearchMetricKind.COS,
    reserved_space=1000
)

# Create factory with explicit dimensions
factory = BruteForceKnnFactory(
    dimensions=768,
    metric=BruteForceKnnMetricKind.L2SQ
)

# Build index from factory
index = factory.build_index(data_column=docs.content, data_table=docs)
```

Sources: [python/pathway/tests/ml/test_index.py:797-856]()

### Specialized Factories

Additional factories provide domain-specific configurations:

| Factory | Purpose | Key Parameters |
|---------|---------|----------------|
| `TantivyBM25Factory` | Full-text search | `ram_budget`, `in_memory_index` |
| `HybridIndexFactory` | Multi-index combination | List of inner index factories |
| `DefaultKnnFactory` | Simple KNN with defaults | Inherits from `BruteForceKnnFactory` |

Sources: [python/pathway/stdlib/indexing/bm25.py:108-136]()

## Embedders and Preprocessing

The indexing system integrates seamlessly with embedding functions to support text-based similarity search and hybrid retrieval scenarios.

### Embedder Integration

All KNN index types support an optional `embedder` parameter that automatically converts text to vectors:

```mermaid
graph LR
    subgraph "Embedder Pipeline"
        TextInput["Text Data<br/>Raw documents"]
        EmbedderUDF["Embedder UDF<br/>Text → Vector conversion"]
        VectorIndex["Vector Index<br/>KNN search"]
        SimilaritySearch["Similarity Search<br/>Vector space queries"]
    end

    TextInput --> EmbedderUDF
    EmbedderUDF --> VectorIndex
    VectorIndex --> SimilaritySearch
```

When an embedder is provided:
- Text data is automatically converted to vectors during indexing
- Query text is embedded using the same function during search
- Dimension detection happens automatically from embedder output
- No manual vector conversion required

Sources: [python/pathway/stdlib/indexing/nearest_neighbors.py:51-62](), [python/pathway/tests/ml/test_index.py:792-856]()

### Embedder Types

The system supports various embedder implementations:

| Embedder Type | Use Case | Integration |
|---------------|----------|-------------|
| Custom UDFs | Domain-specific embeddings | Manual vector conversion |
| BaseEmbedder | LLM-based embeddings | Automatic dimension detection |
| Pre-computed | Cached vector representations | Direct vector indexing |

### Preprocessing and Text Normalization

For optimal search performance, consider preprocessing text data:

- Normalize casing and punctuation
- Handle special characters and encodings  
- Apply domain-specific cleaning (e.g., remove HTML tags)
- Implement consistent tokenization strategies

Sources: [python/pathway/stdlib/indexing/nearest_neighbors.py:411-420]()

## Summary

Pathway provides a rich set of advanced join operations that go beyond simple equality-based joins:

| Join Type | Main Purpose | Key Feature | Use Case |
|-----------|--------------|-------------|----------|
| ASOF Join | Time-based alignment | Matches on nearest timestamp | Financial data analysis |
| Fuzzy Join | Similarity-based matching | Tolerates minor differences | Data reconciliation |
| Interval Join | Range-based temporal matching | Matches within time bounds | Sensor data fusion |
| Self-Join | Finding relationships within data | Joins table with itself | Relationship discovery |
| Outer Joins | Preserving non-matching records | Retains rows without matches | Comprehensive data views |

These advanced join capabilities make Pathway particularly well-suited for real-time data processing where exact matches aren't always available or practical, especially when working with time-series data, human-entered information, or multiple data streams with different characteristics.

---

# Page: Reducers and Aggregations

# Algorithmic Processing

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



This document covers Pathway's support for implementing and executing various algorithms and computational processes. It focuses on graph algorithms, classification techniques, financial calculations, and other algorithmic implementations. For related topics on asynchronous transformations, see [Asynchronous Transformations](#4.2), and for time-series specific processing, see [Time-Series Processing](#4.3).

## Overview

Pathway provides powerful tools for implementing complex algorithms directly within data processing pipelines. It supports:

1. Graph algorithms (shortest paths, traversals)
2. Classification algorithms (nearest neighbors, LSH)
3. Financial computation models
4. Iterative algorithms with fixed-point convergence

The framework enables implementation of these algorithms in a way that naturally works with both batch and streaming data, with automatic incremental updates when data changes.

```mermaid
flowchart TD
    subgraph "Pathway Algorithmic Processing"
        GraphAlgo["Graph Algorithms"]
        ClassificationAlgo["Classification Algorithms"]
        FinancialAlgo["Financial Algorithms"]
        IterativeAlgo["Iterative Algorithms"]
    end

    subgraph "Core Mechanisms"
        Tables["Tables"]
        Pointers["Pointers & References"]
        Iteration["Fixed-Point Iteration"]
        Reducers["Reducer Functions"]
    end

    Tables --> GraphAlgo
    Tables --> ClassificationAlgo
    Tables --> FinancialAlgo
    Tables --> IterativeAlgo
    
    Pointers --> GraphAlgo
    Iteration --> GraphAlgo
    Iteration --> IterativeAlgo
    Reducers --> ClassificationAlgo
    Reducers --> FinancialAlgo
```

Sources: [examples/notebooks/tutorials/bellman_ford.ipynb](), [examples/notebooks/showcases/lsh.ipynb](), [examples/notebooks/tutorials/option-greeks.ipynb]()

## Graph Algorithms

Pathway enables implementation of classic graph algorithms through its table operations, pointers, and iteration capabilities.

### Bellman-Ford Algorithm

The Bellman-Ford algorithm computes the shortest paths from a single source vertex to all other vertices in a weighted graph. Pathway implements this through:

1. Schema definitions for graph structure
2. Edge relaxation operations
3. Fixed-point iteration

```mermaid
graph TD
    subgraph "Graph Representation"
        VertexSchema["Vertex Schema\n- is_source: bool"]
        EdgeSchema["Edge Schema\n- u: pw.Pointer[Vertex]\n- v: pw.Pointer[Vertex]\n- dist: int"]
        DistSchema["DistFromSource Schema\n- dist_from_source: int"]
    end

    subgraph "Algorithm Implementation"
        BellmanFordStep["bellman_ford_step()\n- Edge relaxation\n- Distance updates"]
        Iteration["pw.iterate()\n- Loop until fixed point"]
        Init["Initial distances\n- Source: 0\n- Others: ∞"]
    end

    VertexSchema --> Init
    EdgeSchema --> BellmanFordStep
    Init --> Iteration
    BellmanFordStep --> Iteration
    Iteration --> Result["Final shortest paths"]
```

Sources: [examples/notebooks/tutorials/bellman_ford.ipynb:174-224]()

The key components in the implementation include:

1. **Schema Definition** - Defining the graph structure using schemas:
   ```python
   class Vertex(pw.Schema):
       is_source: bool

   class Edge(pw.Schema):
       u: pw.Pointer[Vertex]
       v: pw.Pointer[Vertex]
       dist: int
       
   class DistFromSource(pw.Schema):
       dist_from_source: int
   ```

2. **Relaxation Step** - Processing edges and updating distances:
   ```python
   def bellman_ford_step(vertices_dist, edges):
       relaxed_edges = edges + edges.select(
           dist_from_source=vertices_dist.ix(edges.u).dist_from_source + edges.dist
       )
       vertices_dist = vertices_dist.update_rows(
           relaxed_edges.groupby(id=relaxed_edges.v).reduce(
               dist_from_source=pw.reducers.min(relaxed_edges.dist_from_source),
           )
       )
       return vertices_dist
   ```

3. **Fixed-Point Iteration** - Repeating the relaxation until convergence:
   ```python
   fixed_point = pw.iterate(
       lambda iterated, edges: dict(
           iterated=bellman_ford_step(vertices_dist=iterated, edges=edges)
       ),
       iterated=pw.iterate_universe(vertices_dist),
       edges=edges,
   ).iterated
   ```

Sources: [examples/notebooks/tutorials/bellman_ford.ipynb:174-224]()

## Classification Algorithms

Pathway provides implementations for efficient classification algorithms, particularly focusing on nearest neighbor approaches and locality-sensitive hashing (LSH).

### LSH-based Nearest Neighbors Classification

The k-Nearest Neighbors (kNN) classification with Locality-Sensitive Hashing (LSH) implementation in Pathway offers efficient and real-time classification capabilities:

```mermaid
graph TD
    subgraph "LSH+kNN Classification Pipeline"
        Training["knn_lsh_train()\n- Build LSH index\n- Process training data"]
        Classification["knn_lsh_classify()\n- Find nearest neighbors\n- Assign labels"]
        Evaluation["classifier_accuracy()\n- Measure performance"]
    end

    subgraph "Parameters & Components"
        TrainingData["X_train_table\nTraining features"]
        Labels["y_train_table\nTraining labels"]
        TestData["X_test_table\nTest features"]
        Dimensions["d: Dimensions"]
        HashTables["L: Number of hash tables"]
        HashFunctions["M: Functions per table"]
        ApproxFactor["A: Approximation factor"]
        KNeighbors["k: Number of neighbors"]
    end

    TrainingData --> Training
    Dimensions --> Training
    HashTables --> Training
    HashFunctions --> Training
    ApproxFactor --> Training
    
    Training --> LSHIndex["lsh_index\nIndexed training data"]
    LSHIndex --> Classification
    Labels --> Classification
    TestData --> Classification
    KNeighbors --> Classification
    
    Classification --> Predictions["predicted_labels"]
    Predictions --> Evaluation
```

Sources: [examples/notebooks/showcases/lsh.ipynb:201-232]()

The classification process consists of:

1. **Training Phase** - Building the LSH index:
   ```python
   lsh_index = pw.ml.classifiers.knn_lsh_train(
       X_train_table, d=28 * 28, L=10, M=10, A=0.5, metric="euclidean"
   )
   ```

2. **Classification Phase** - Finding nearest neighbors and classifying:
   ```python
   predicted_labels = pw.ml.classifiers.knn_lsh_classify(
       lsh_index, y_train_table, X_test_table, k=3
   )
   ```

3. **Evaluation** - Measuring classification accuracy:
   ```python
   accuracy = pw.ml.utils.classifier_accuracy(predicted_labels, y_test_table)
   ```

This implementation is particularly efficient for real-time classification as new data arrives in the stream, automatically updating the classification results.

Sources: [examples/notebooks/showcases/lsh.ipynb:201-232]()

## Financial Algorithms

Pathway supports implementation of financial algorithms, such as the Black/Black 76 model for option pricing and Option Greeks calculation.

### Option Greeks Calculation

Option Greeks measure the sensitivity of option prices to various factors. The implementation in Pathway demonstrates how to calculate these metrics in real-time:

```mermaid
graph TD
    subgraph "Data Processing Flow"
        MarketData["Market Data Input\n- Option definitions\n- Live orders"]
        Filtering["Data Filtering\n- Filter relevant options"]
        Parameters["Parameter Calculation\n- Future price (F)\n- Strike price (K)\n- Time to expiration (T)\n- Interest rate (r)\n- Volatility (σ)"]
    end

    subgraph "Option Greeks Calculation"
        D1D2["Calculate d1, d2\nd1 = (ln(F/K) + (0.5*σ²)T)/(σ√T)\nd2 = d1 - σ√T"]
        Delta["Delta (Δ)\nPrice sensitivity"]
        Gamma["Gamma (Γ)\nDelta rate of change"]
        Theta["Theta (Θ)\nTime decay"]
        Vega["Vega (V)\nVolatility sensitivity"]
        Rho["Rho (ρ)\nInterest rate sensitivity"]
    end

    MarketData --> Filtering
    Filtering --> Parameters
    Parameters --> D1D2
    D1D2 --> Delta
    D1D2 --> Gamma
    D1D2 --> Theta
    D1D2 --> Vega
    D1D2 --> Rho
```

Sources: [examples/notebooks/tutorials/option-greeks.ipynb:737-877]()

The implementation involves:

1. **Data Ingestion** - Reading market data:
   ```python
   class DefinitionInputSchema(pw.Schema):
       ts_recv: int
       raw_symbol: str
       expiration: int
       instrument_class: str
       strike_price: float
       underlying: str
       instrument_id: int
   
   # Reading option definitions
   table_es = pw.io.python.read(DefinitionSubject(), schema=DefinitionInputSchema)
   ```

2. **Data Processing** - Filtering and preparing data:
   ```python
   # Filter options for specific underlying
   table_esm4 = table_es.filter(pw.this.underlying==front_month_symbol)
   # Calculate option midprices
   table_mbp1 = table_mbp1.groupby(pw.this.raw_symbol).reduce(
       raw_symbol=pw.this.raw_symbol,
       option_midprice=(pw.reducers.avg(pw.this.bid_px) + pw.reducers.avg(pw.this.ask_px)) / 2,
   )
   ```

3. **Option Greeks Calculation** - Applying the Black/Black 76 model formulas to calculate Delta, Gamma, Theta, Vega, and Rho using the computed parameters.

Sources: [examples/notebooks/tutorials/option-greeks.ipynb:353-877]()

## Iterative Algorithms

Pathway provides powerful support for iterative algorithms through its `pw.iterate` construct, enabling fixed-point computation on streaming data.

### Fixed-Point Iteration Pattern

Many algorithms require iteration until a fixed point is reached. Pathway's `pw.iterate` function enables this pattern:

```mermaid
graph TD
    subgraph "Fixed-Point Iteration Pattern"
        InitialState["Initial State\nStarting values"]
        IterationStep["Iteration Step\nData transformation"]
        FixedPointCheck["Fixed Point Check\nNo further changes?"]
        FinalState["Final State\nConverged result"]
    end

    subgraph "Pathway Implementation"
        IterateFunction["pw.iterate()\nIteration mechanism"]
        IterationLambda["Lambda Function\nDefining iteration step"]
        IterateUniverse["pw.iterate_universe()\nHandling growing tables"]
    end

    InitialState --> IterateFunction
    IterationLambda --> IterateFunction
    IterateUniverse --> IterateFunction
    
    IterateFunction --> IterationStep
    IterationStep --> FixedPointCheck
    FixedPointCheck -->|"No"| IterationStep
    FixedPointCheck -->|"Yes"| FinalState
```

Sources: [examples/notebooks/tutorials/bellman_ford.ipynb:213-221]()

The general pattern for fixed-point iteration in Pathway is:

```python
fixed_point = pw.iterate(
    lambda iterated, other_inputs: dict(
        iterated=iteration_step(iterated, other_inputs)
    ),
    iterated=pw.iterate_universe(initial_state),
    other_inputs=other_inputs,
).iterated
```

This pattern is used for implementing various algorithms, including:
- Graph algorithms (Bellman-Ford)
- Convergent numerical methods
- Recursive computation

Sources: [examples/notebooks/tutorials/bellman_ford.ipynb:213-221]()

## Adaptive Algorithmic Strategies

Pathway supports adaptive algorithmic strategies that dynamically adjust processing based on feedback or requirements.

### Adaptive RAG Strategy

The Adaptive Retrieval-Augmented Generation (RAG) strategy dynamically adjusts the number of context documents based on LLM feedback:

```mermaid
graph TD
    subgraph "Adaptive RAG Components"
        DocumentIndex["default_vector_document_index\nVector search index"]
        GeometricRAG["answer_with_geometric_rag_strategy_from_index\nAdaptive RAG function"]
        StartDocs["n_starting_documents\nInitial context size"]
        ExpansionFactor["factor\nContext growth rate"]
        MaxIter["max_iterations\nMaximum attempts"]
    end

    subgraph "Execution Flow"
        InitialQuery["Initial Query\nSmall context"]
        Evaluation["Response Evaluation\nDoes LLM say 'I don't know'?"]
        ContextExpansion["Context Expansion\nIncrease by factor"]
        FinalAnswer["Final Answer\nWhen LLM responds confidently"]
    end

    DocumentIndex --> GeometricRAG
    StartDocs --> GeometricRAG
    ExpansionFactor --> GeometricRAG
    MaxIter --> GeometricRAG
    
    GeometricRAG --> InitialQuery
    InitialQuery --> Evaluation
    Evaluation -->|"Yes"| ContextExpansion
    ContextExpansion --> InitialQuery
    Evaluation -->|"No"| FinalAnswer
```

Sources: [examples/notebooks/showcases/adaptive_rag_question_answering.ipynb:441-463]()

The implementation uses a geometric expansion strategy that doubles the context size when the LLM indicates it doesn't have enough information:

```python
result = query.select(
    question=query.query,
    result=answer_with_geometric_rag_strategy_from_index(
        query.query,
        index,
        documents.doc,
        model,
        n_starting_documents=2,
        factor=2,
        max_iterations=5,
    ),
)
```

This approach significantly reduces processing costs while maintaining high accuracy by only using larger contexts when necessary.

Sources: [examples/notebooks/showcases/adaptive_rag_question_answering.ipynb:441-463]()

## Summary

Pathway's algorithmic processing capabilities enable efficient implementation of a wide range of algorithms, from classic graph algorithms to modern machine learning classification techniques and financial calculations. The framework's support for table operations, pointers, iteration, and reducers provides a powerful foundation for expressing complex algorithms in a way that works seamlessly with both batch and streaming data.

Key advantages of implementing algorithms in Pathway include:
- Automatic handling of incremental updates
- Seamless transition between batch and streaming processing
- Efficient fixed-point computation
- Support for adaptive processing strategies

These capabilities make Pathway well-suited for implementing sophisticated algorithms in real-time data processing applications.

---

# Page: LLM and RAG Extensions

# LLM and RAG Extensions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/2.developers/4.user-guide/90.development/10.troubleshooting.md](docs/2.developers/4.user-guide/90.development/10.troubleshooting.md)
- [integration_tests/xpack/test_parsers.py](integration_tests/xpack/test_parsers.py)
- [pyproject.toml](pyproject.toml)
- [python/pathway/xpacks/llm/_parser_utils.py](python/pathway/xpacks/llm/_parser_utils.py)
- [python/pathway/xpacks/llm/parsers.py](python/pathway/xpacks/llm/parsers.py)
- [python/pathway/xpacks/llm/tests/test_parsers.py](python/pathway/xpacks/llm/tests/test_parsers.py)
- [python/pathway/xpacks/llm/tests/test_vector_store.py](python/pathway/xpacks/llm/tests/test_vector_store.py)
- [python/pathway/xpacks/llm/vector_store.py](python/pathway/xpacks/llm/vector_store.py)

</details>



This document covers Pathway's LLM and RAG (Retrieval-Augmented Generation) extension pack (`pathway.xpacks.llm`), which provides comprehensive AI/ML capabilities for building intelligent document processing pipelines, vector search systems, and question-answering applications. The extension pack includes document parsers, embedding integrations, vector stores, and RAG implementations that work seamlessly with Pathway's streaming data processing framework.

For general data processing capabilities, see [Advanced Data Processing](#4). For specific indexing and search functionality beyond vector search, see [Indexing and Search](#4.4).

## Extension Pack Overview

The LLM extension pack is distributed as an optional dependency group that extends Pathway's core functionality with AI/ML capabilities. The extension provides three main areas of functionality: document processing and parsing, vector storage and search, and complete RAG question-answering systems.

### LLM Extension Architecture

```mermaid
graph TB
    subgraph "Document Processing Layer"
        Utf8Parser["Utf8Parser"]
        UnstructuredParser["UnstructuredParser"] 
        DoclingParser["DoclingParser"]
        ImageParser["ImageParser"]
        SlideParser["SlideParser"]
    end
    
    subgraph "LLM Integration Layer"
        OpenAIChat["llms.OpenAIChat"]
        LiteLLMChat["llms.LiteLLMChat"]
        CohereChat["llms.CohereChat"]
        OpenAIEmbedder["OpenAIEmbedder"]
        SentenceTransformer["SentenceTransformer"]
    end
    
    subgraph "Vector Storage & Search"
        VectorStoreServer["VectorStoreServer"]
        DocumentStore["DocumentStore"]
        DocumentStoreClient["DocumentStoreClient"] 
        DefaultKnnFactory["DefaultKnnFactory"]
    end
    
    subgraph "RAG Systems"
        BaseRAGQuestionAnswerer["BaseRAGQuestionAnswerer"]
        AdaptiveRAGQuestionAnswerer["AdaptiveRAGQuestionAnswerer"]
        QASummaryRestServer["QASummaryRestServer"]
        RAGClient["RAGClient"]
    end
    
    subgraph "External Framework Integration"
        LangChainComponents["langchain_core.embeddings.Embeddings<br/>langchain_core.documents.BaseDocumentTransformer"]
        LlamaIndexComponents["llama_index.core.schema.TransformComponent<br/>llama_index.core.base.embeddings.BaseEmbedding"]
    end
    
    Utf8Parser --> VectorStoreServer
    UnstructuredParser --> VectorStoreServer
    DoclingParser --> VectorStoreServer
    ImageParser --> VectorStoreServer
    
    VectorStoreServer --> DocumentStore
    DocumentStore --> DefaultKnnFactory
    DefaultKnnFactory --> OpenAIEmbedder
    
    VectorStoreServer --> BaseRAGQuestionAnswerer
    BaseRAGQuestionAnswerer --> AdaptiveRAGQuestionAnswerer
    BaseRAGQuestionAnswerer --> QASummaryRestServer
    
    OpenAIChat --> DoclingParser
    LiteLLMChat --> ImageParser
    
    LangChainComponents --> VectorStoreServer
    LlamaIndexComponents --> VectorStoreServer
    
    VectorStoreServer --> DocumentStoreClient
    QASummaryRestServer --> RAGClient
```

Sources: [python/pathway/xpacks/llm/vector_store.py:31-376](), [python/pathway/xpacks/llm/parsers.py:48-1001](), [pyproject.toml:56-71]()

## Document Processing Pipeline

The document processing pipeline transforms raw documents into structured, searchable content through a series of parsing and transformation steps. The system supports multiple document formats and provides both synchronous and asynchronous processing capabilities.

### Document Parser Architecture

```mermaid
graph TB
    subgraph "Input Sources"
        RawBytes["bytes"]
        TextContent["str"]
        PDFFiles["PDF files"]
        ImageFiles["Image files"]
        PPTXFiles["PPTX files"]
    end
    
    subgraph "Parser Layer"
        Utf8Parser["Utf8Parser<br/>__wrapped__(contents: bytes|str)"]
        UnstructuredParser["UnstructuredParser<br/>partition_kwargs<br/>chunking_mode: ChunkingMode"]
        DoclingParser["DoclingParser<br/>image_parsing_strategy<br/>table_parsing_strategy<br/>multimodal_llm"]
        ImageParser["ImageParser<br/>parse_prompt<br/>detail_parse_schema"]
        SlideParser["SlideParser<br/>_convert_pptx_to_pdf"]
    end
    
    subgraph "Processing Utilities"
        HybridChunker["_HybridChunker<br/>merge_peers: bool"]
        HierarchicalChunker["_HierarchicalChunker<br/>chunk(dl_doc: DoclingDocument)"]
        ParserUtils["parse_images<br/>parse_image<br/>maybe_downscale"]
    end
    
    subgraph "Vision LLM Processing"
        VisionLLM["multimodal_llm<br/>DEFAULT_VISION_MODEL"]
        ImageDescriptions["parse_visual_data<br/>DEFAULT_IMAGE_PARSE_PROMPT"]
        TableDescriptions["DEFAULT_TABLE_PARSE_PROMPT"]
    end
    
    subgraph "Output Format"
        ParsedDocs["list[tuple[str, dict]]<br/>text + metadata"]
    end
    
    RawBytes --> Utf8Parser
    TextContent --> Utf8Parser
    RawBytes --> UnstructuredParser
    PDFFiles --> DoclingParser
    ImageFiles --> ImageParser
    PPTXFiles --> SlideParser
    
    DoclingParser --> HybridChunker
    HybridChunker --> HierarchicalChunker
    DoclingParser --> VisionLLM
    ImageParser --> ParserUtils
    ParserUtils --> VisionLLM
    VisionLLM --> ImageDescriptions
    VisionLLM --> TableDescriptions
    
    Utf8Parser --> ParsedDocs
    UnstructuredParser --> ParsedDocs
    DoclingParser --> ParsedDocs
    ImageParser --> ParsedDocs
    SlideParser --> ParsedDocs
```

Sources: [python/pathway/xpacks/llm/parsers.py:48-1001](), [python/pathway/xpacks/llm/_parser_utils.py:302-440]()

### Parser Implementation Details

The document parsing system provides several specialized parsers, each optimized for different content types:

| Parser Class | Input Format | Key Features | Configuration |
|--------------|--------------|--------------|---------------|
| `Utf8Parser` | `bytes`, `str` | Simple UTF-8 decoding | None |
| `UnstructuredParser` | Various formats | Uses unstructured.io library | `chunking_mode`, `partition_kwargs` |
| `DoclingParser` | PDF | Advanced PDF parsing with vision LLM | `image_parsing_strategy`, `table_parsing_strategy` |
| `ImageParser` | Image files | Vision LLM analysis | `parse_prompt`, `detail_parse_schema` |
| `SlideParser` | PPTX, PDF slides | Presentation parsing | Requires LibreOffice |

The `UnstructuredParser` supports multiple chunking modes defined in the `ChunkingMode` type alias: `"single"`, `"elements"`, `"paged"`, `"basic"`, `"by_title"`.

Sources: [python/pathway/xpacks/llm/parsers.py:81-82](), [python/pathway/xpacks/llm/parsers.py:334-484]()

## Vector Store and Search System

The vector store system provides real-time document indexing and similarity search capabilities. The `VectorStoreServer` builds a complete document processing pipeline and exposes REST API endpoints for querying the indexed content.

### Vector Store Server Architecture

```mermaid
graph TB
    subgraph "VectorStoreServer Pipeline"
        InputDocs["*docs: pw.Table"]
        ParserStage["parser: Callable | pw.UDF"]
        SplitterStage["splitter: Callable | pw.UDF"]
        PostProcessors["doc_post_processors: list[Callable]"]
        EmbedderStage["embedder: pw.UDF"]
        IndexStage["DefaultKnnFactory"]
    end
    
    subgraph "REST API Endpoints"
        RetrieveEndpoint["/v1/retrieve<br/>RetrieveQuerySchema"]
        StatisticsEndpoint["/v1/statistics<br/>StatisticsQuerySchema"] 
        InputsEndpoint["/v1/inputs<br/>InputsQuerySchema"]
    end
    
    subgraph "Query Processing"
        RetrieveQuery["retrieve_query<br/>query: str<br/>k: int<br/>metadata_filter: str<br/>filepath_globpattern: str"]
        StatisticsQuery["statistics_query<br/>file_count, last_updated"]
        InputsQuery["inputs_query<br/>metadata filtering"]
    end
    
    subgraph "Web Server Infrastructure"
        PathwayWebserver["pw.io.http.PathwayWebserver<br/>host, port, with_cors"]
        RestConnector["pw.io.http.rest_connector<br/>autocommit_duration_ms: 50"]
        EndpointDocumentation["pw.io.http.EndpointDocumentation"]
    end
    
    subgraph "Caching & Persistence"
        CacheBackend["cache_backend: pw.persistence.Backend"]
        PersistenceConfig["pw.persistence.Config<br/>UDF_CACHING mode"]
        FilesystemBackend["Backend.filesystem('./Cache')"]
    end
    
    InputDocs --> ParserStage
    ParserStage --> SplitterStage
    SplitterStage --> PostProcessors
    PostProcessors --> EmbedderStage
    EmbedderStage --> IndexStage
    
    IndexStage --> RetrieveQuery
    IndexStage --> StatisticsQuery
    IndexStage --> InputsQuery
    
    RetrieveQuery --> RetrieveEndpoint
    StatisticsQuery --> StatisticsEndpoint
    InputsQuery --> InputsEndpoint
    
    RetrieveEndpoint --> PathwayWebserver
    StatisticsEndpoint --> PathwayWebserver
    InputsEndpoint --> PathwayWebserver
    
    PathwayWebserver --> RestConnector
    RestConnector --> EndpointDocumentation
    
    EmbedderStage --> CacheBackend
    CacheBackend --> PersistenceConfig
    PersistenceConfig --> FilesystemBackend
```

Sources: [python/pathway/xpacks/llm/vector_store.py:31-169](), [python/pathway/xpacks/llm/vector_store.py:94-168]()

### Framework Integration Methods

The `VectorStoreServer` provides factory methods for integration with popular ML frameworks:

```mermaid
graph LR
    subgraph "LangChain Integration"
        LCEmbeddings["langchain_core.embeddings.Embeddings"]
        LCSplitter["langchain_core.documents.BaseDocumentTransformer"]
        LCFactory["from_langchain_components"]
    end
    
    subgraph "LlamaIndex Integration" 
        LITransformations["llama_index.core.schema.TransformComponent"]
        LIEmbedding["llama_index.core.base.embeddings.BaseEmbedding"]
        LIFactory["from_llamaindex_components"]
    end
    
    subgraph "Pathway Native"
        PWEmbedder["embedder: pw.UDF"]
        PWParser["parser: Callable | pw.UDF"]
        PWConstructor["VectorStoreServer.__init__"]
    end
    
    LCEmbeddings --> LCFactory
    LCSplitter --> LCFactory
    LCFactory --> PWConstructor
    
    LITransformations --> LIFactory
    LIEmbedding --> LIFactory
    LIFactory --> PWConstructor
    
    PWEmbedder --> PWConstructor
    PWParser --> PWConstructor
```

Sources: [python/pathway/xpacks/llm/vector_store.py:174-216](), [python/pathway/xpacks/llm/vector_store.py:218-290]()

## Client and Query Interface

The system provides client interfaces for querying vector stores and managing document collections. The `DocumentStoreClient` (which replaces the deprecated `VectorStoreClient`) handles HTTP communication with the server endpoints.

### Query Schema Definitions

The vector store server defines several schema classes for different types of queries:

- `RetrieveQuerySchema`: For similarity search queries with parameters `query`, `k`, `metadata_filter`, and `filepath_globpattern`
- `StatisticsQuerySchema`: For server statistics requests  
- `InputsQuerySchema`: For listing indexed documents with filtering options

The server uses `pw.io.http.rest_connector` to handle HTTP requests and automatically converts between query schemas and internal table representations.

Sources: [python/pathway/xpacks/llm/vector_store.py:109-142](), [python/pathway/xpacks/llm/vector_store.py:356-375]()

## Configuration and Dependencies

The LLM extension pack requires additional dependencies that are organized into several optional dependency groups in the project configuration:

### Dependency Groups

| Group | Purpose | Key Packages |
|-------|---------|--------------|
| `xpack-llm` | Core LLM integrations | `openai`, `litellm`, `cohere`, `langchain`, `llama-index-core` |
| `xpack-llm-local` | Local ML inference | `sentence_transformers`, `transformers` |
| `xpack-llm-docs` | Document processing | `docling`, `unstructured`, `python-docx` |

The extension pack integrates with Pathway's caching and persistence systems, supporting multiple cache strategies including `InMemoryCache`, `DiskCache`, and `DefaultCache` for UDF operations.

Sources: [pyproject.toml:56-84](), [python/pathway/xpacks/llm/vector_store.py:144-161]()

---

# Page: Vector Store and Document Indexing

# Vector Store and Document Indexing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/2.developers/4.user-guide/90.development/10.troubleshooting.md](docs/2.developers/4.user-guide/90.development/10.troubleshooting.md)
- [integration_tests/xpack/test_parsers.py](integration_tests/xpack/test_parsers.py)
- [pyproject.toml](pyproject.toml)
- [python/pathway/stdlib/indexing/__init__.py](python/pathway/stdlib/indexing/__init__.py)
- [python/pathway/stdlib/indexing/bm25.py](python/pathway/stdlib/indexing/bm25.py)
- [python/pathway/stdlib/indexing/data_index.py](python/pathway/stdlib/indexing/data_index.py)
- [python/pathway/stdlib/indexing/full_text_document_index.py](python/pathway/stdlib/indexing/full_text_document_index.py)
- [python/pathway/stdlib/indexing/nearest_neighbors.py](python/pathway/stdlib/indexing/nearest_neighbors.py)
- [python/pathway/stdlib/indexing/vector_document_index.py](python/pathway/stdlib/indexing/vector_document_index.py)
- [python/pathway/tests/ml/test_index.py](python/pathway/tests/ml/test_index.py)
- [python/pathway/xpacks/llm/_parser_utils.py](python/pathway/xpacks/llm/_parser_utils.py)
- [python/pathway/xpacks/llm/parsers.py](python/pathway/xpacks/llm/parsers.py)
- [python/pathway/xpacks/llm/tests/test_parsers.py](python/pathway/xpacks/llm/tests/test_parsers.py)
- [python/pathway/xpacks/llm/tests/test_vector_store.py](python/pathway/xpacks/llm/tests/test_vector_store.py)
- [python/pathway/xpacks/llm/vector_store.py](python/pathway/xpacks/llm/vector_store.py)

</details>



This document covers Pathway's vector store and document indexing system, which provides real-time vector search capabilities over document collections. The system combines document parsing, embedding generation, vector indexing, and HTTP API serving to enable similarity search and retrieval-augmented generation (RAG) applications.

For information about LLM integrations and chat services, see [5.2](#5.2). For document processing and parsing details, see [5.3](#5.3). For question answering and RAG systems built on top of vector stores, see [5.4](#5.4).

## System Architecture

The vector store system consists of several key components that work together to provide real-time document indexing and vector search capabilities.

### High-Level Architecture

```mermaid
graph TB
    subgraph "Document Input"
        DOCS["pw.Table Documents"]
        PARSERS["Document Parsers<br/>UnstructuredParser<br/>DoclingParser<br/>ImageParser"]
        SPLITTERS["Text Splitters"]
        EMBEDDERS["Embedders<br/>OpenAIEmbedder<br/>SentenceTransformer"]
    end
    
    subgraph "VectorStoreServer"
        DOCSTORE["DocumentStore<br/>Base class"]
        VECTORSERVER["VectorStoreServer<br/>HTTP REST API"]
        RETRIEVER["DefaultKnnFactory<br/>Index configuration"]
    end
    
    subgraph "Indexing Layer"
        DATAINDEX["DataIndex<br/>Query orchestrator"]
        INNERINDEX["InnerIndex implementations<br/>USearchKnn<br/>LshKnn<br/>BruteForceKnn<br/>TantivyBM25<br/>HybridIndex"]
    end
    
    subgraph "HTTP Interface"
        WEBSERVER["PathwayWebserver<br/>CORS enabled"]
        ENDPOINTS["REST Endpoints<br/>/v1/retrieve<br/>/v1/statistics<br/>/v1/inputs"]
        CLIENT["VectorStoreClient<br/>Query interface"]
    end
    
    DOCS --> PARSERS
    PARSERS --> SPLITTERS
    SPLITTERS --> EMBEDDERS
    EMBEDDERS --> VECTORSERVER
    
    VECTORSERVER --> DOCSTORE
    VECTORSERVER --> RETRIEVER
    RETRIEVER --> DATAINDEX
    DATAINDEX --> INNERINDEX
    
    VECTORSERVER --> WEBSERVER
    WEBSERVER --> ENDPOINTS
    CLIENT --> ENDPOINTS
```

Sources: [python/pathway/xpacks/llm/vector_store.py:31-61](), [python/pathway/stdlib/indexing/data_index.py:277-292](), [python/pathway/stdlib/indexing/nearest_neighbors.py:64-103]()

### VectorStoreServer Core Components

The `VectorStoreServer` class is the primary interface for building and serving vector search systems.

```mermaid
graph TB
    subgraph "VectorStoreServer Class Structure"
        VS["VectorStoreServer"]
        DS["DocumentStore<br/>Base class inheritance"]
        KNN["DefaultKnnFactory<br/>embedder parameter"]
        
        VS --> DS
        VS --> KNN
    end
    
    subgraph "Key Methods"
        RUNSERVER["run_server()<br/>Host, port, threading"]
        RETRIEVE["retrieve_query()<br/>Query processing"]
        STATS["statistics_query()<br/>Index statistics"]
        INPUTS["inputs_query()<br/>Document listing"]
    end
    
    subgraph "REST Schema Classes"
        RETSCHEMA["RetrieveQuerySchema<br/>query, k, metadata_filter"]
        STATSCHEMA["StatisticsQuerySchema<br/>Empty schema"]
        INPUTSCHEMA["InputsQuerySchema<br/>pattern, metadata_filter"]
    end
    
    VS --> RUNSERVER
    VS --> RETRIEVE
    VS --> STATS
    VS --> INPUTS
    
    RETRIEVE --> RETSCHEMA
    STATS --> STATSCHEMA
    INPUTS --> INPUTSCHEMA
```

Sources: [python/pathway/xpacks/llm/vector_store.py:31-61](), [python/pathway/xpacks/llm/vector_store.py:64-168]()

## Document Processing Pipeline

The system processes documents through a multi-stage pipeline that transforms raw bytes into searchable vector representations.

### Processing Flow

```mermaid
graph LR
    subgraph "Input Stage"
        BYTES["bytes<br/>Raw document data"]
        METADATA["dict<br/>Document metadata"]
    end
    
    subgraph "Parsing Stage"
        PARSER["parser: pw.UDF<br/>bytes → list[tuple[str, dict]]"]
        UTF8["Utf8Parser"]
        UNSTR["UnstructuredParser"]
        DOCLING["DoclingParser"]
        IMG["ImageParser"]
    end
    
    subgraph "Splitting Stage"
        SPLITTER["splitter: pw.UDF<br/>str → list[tuple[str, dict]]"]
        CHUNKS["Text chunks with metadata"]
    end
    
    subgraph "Embedding Stage"
        EMBEDDER["embedder: pw.UDF<br/>str → np.ndarray"]
        VECTORS["Vector representations"]
    end
    
    subgraph "Post-Processing"
        POSTPROC["doc_post_processors<br/>list[Callable]"]
        FINAL["Final processed documents"]
    end
    
    BYTES --> PARSER
    METADATA --> PARSER
    PARSER --> UTF8
    PARSER --> UNSTR
    PARSER --> DOCLING
    PARSER --> IMG
    
    UTF8 --> SPLITTER
    UNSTR --> SPLITTER
    DOCLING --> SPLITTER
    IMG --> SPLITTER
    
    SPLITTER --> CHUNKS
    CHUNKS --> EMBEDDER
    EMBEDDER --> VECTORS
    VECTORS --> POSTPROC
    POSTPROC --> FINAL
```

Sources: [python/pathway/xpacks/llm/vector_store.py:44-60](), [python/pathway/xpacks/llm/parsers.py:48-72](), [python/pathway/xpacks/llm/parsers.py:87-232]()

## Indexing Systems

The vector store supports multiple indexing backends through the `InnerIndex` abstraction, allowing different search strategies and performance characteristics.

### Index Types and Factories

```mermaid
graph TB
    subgraph "Index Factory Pattern"
        FACTORY["InnerIndexFactory<br/>Abstract base"]
        DEFAULTKNN["DefaultKnnFactory<br/>embedder parameter"]
        USEARCHFACT["UsearchKnnFactory<br/>HNSW parameters"]
        LSHFACT["LshKnnFactory<br/>LSH parameters"]
        BRUTERFACT["BruteForceKnnFactory<br/>Brute force parameters"]
        BM25FACT["TantivyBM25Factory<br/>Full text search"]
        HYBRIDFACT["HybridIndexFactory<br/>Multiple index combination"]
    end
    
    subgraph "Inner Index Implementations"
        INNERIDX["InnerIndex<br/>Abstract interface"]
        USEARCH["USearchKnn<br/>HNSW algorithm"]
        LSH["LshKnn<br/>LSH algorithm"]
        BRUTE["BruteForceKnn<br/>Exact search"]
        BM25["TantivyBM25<br/>Text search"]
        HYBRID["HybridIndex<br/>Multiple indexes"]
    end
    
    subgraph "Data Index Wrapper"
        DATAINDEX["DataIndex<br/>Query orchestration"]
        QUERY["query()<br/>Streaming updates"]
        QUERYASOF["query_as_of_now()<br/>Snapshot search"]
    end
    
    FACTORY --> DEFAULTKNN
    FACTORY --> USEARCHFACT
    FACTORY --> LSHFACT
    FACTORY --> BRUTERFACT
    FACTORY --> BM25FACT
    FACTORY --> HYBRIDFACT
    
    USEARCHFACT --> USEARCH
    LSHFACT --> LSH
    BRUTERFACT --> BRUTE
    BM25FACT --> BM25
    HYBRIDFACT --> HYBRID
    
    USEARCH --> INNERIDX
    LSH --> INNERIDX
    BRUTE --> INNERIDX
    BM25 --> INNERIDX
    HYBRID --> INNERIDX
    
    INNERIDX --> DATAINDEX
    DATAINDEX --> QUERY
    DATAINDEX --> QUERYASOF
```

Sources: [python/pathway/stdlib/indexing/nearest_neighbors.py:406-429](), [python/pathway/stdlib/indexing/data_index.py:205-275](), [python/pathway/stdlib/indexing/bm25.py:40-106]()

### Index Configuration Parameters

| Index Type | Key Parameters | Use Case |
|------------|----------------|----------|
| `USearchKnn` | `dimensions`, `reserved_space`, `metric`, `connectivity` | High-performance vector search with HNSW |
| `LshKnn` | `dimensions`, `n_or`, `n_and`, `bucket_length`, `distance_type` | Approximate nearest neighbors with LSH |
| `BruteForceKnn` | `dimensions`, `reserved_space`, `auxiliary_space`, `metric` | Exact search for small datasets |
| `TantivyBM25` | `ram_budget`, `in_memory_index` | Full-text search with BM25 scoring |
| `HybridIndex` | List of inner indexes | Combined vector and text search |

Sources: [python/pathway/stdlib/indexing/nearest_neighbors.py:64-103](), [python/pathway/stdlib/indexing/nearest_neighbors.py:169-197](), [python/pathway/stdlib/indexing/nearest_neighbors.py:261-287](), [python/pathway/stdlib/indexing/bm25.py:40-58]()

## REST API Interface

The `VectorStoreServer` exposes three main HTTP endpoints for interacting with the indexed documents.

### API Endpoints

```mermaid
graph TB
    subgraph "PathwayWebserver Configuration"
        WS["PathwayWebserver<br/>host, port, with_cors=True"]
        ROUTE["rest_connector<br/>route, methods, schema"]
    end
    
    subgraph "API Endpoints"
        RETRIEVE["/v1/retrieve<br/>POST, GET<br/>Similarity search"]
        STATS["/v1/statistics<br/>POST, GET<br/>Index statistics"]
        INPUTS["/v1/inputs<br/>POST, GET<br/>Document listing"]
    end
    
    subgraph "Request Schemas"
        RETSCHEMA["RetrieveQuerySchema<br/>query: str<br/>k: int<br/>metadata_filter: str<br/>filepath_globpattern: str"]
        STATSCHEMA["StatisticsQuerySchema<br/>No parameters"]
        INPUTSCHEMA["InputsQuerySchema<br/>metadata_filter: str<br/>filepath_globpattern: str<br/>return_status: bool"]
    end
    
    subgraph "Response Processing"
        HANDLER["Query handler functions<br/>retrieve_query()<br/>statistics_query()<br/>inputs_query()"]
        WRITER["Response writer<br/>autocommit_duration_ms=50"]
    end
    
    WS --> ROUTE
    ROUTE --> RETRIEVE
    ROUTE --> STATS
    ROUTE --> INPUTS
    
    RETRIEVE --> RETSCHEMA
    STATS --> STATSCHEMA
    INPUTS --> INPUTSCHEMA
    
    RETSCHEMA --> HANDLER
    STATSCHEMA --> HANDLER
    INPUTSCHEMA --> HANDLER
    
    HANDLER --> WRITER
```

Sources: [python/pathway/xpacks/llm/vector_store.py:94-142](), [python/pathway/xpacks/llm/document_store.py:RetrieveQuerySchema](), [python/pathway/xpacks/llm/document_store.py:StatisticsQuerySchema]()

### Query Processing Pipeline

```mermaid
graph LR
    subgraph "Query Input"
        QUERY["HTTP Request<br/>JSON body"]
        SCHEMA["Schema Validation<br/>pw.io.http.rest_connector"]
    end
    
    subgraph "Query Processing"
        EMBED["Query Embedding<br/>embedder(query)"]
        FILTER["Metadata Filtering<br/>JMESPath expressions"]
        GLOB["Filepath Globbing<br/>Pattern matching"]
    end
    
    subgraph "Index Search"
        SEARCH["Index Query<br/>DataIndex.query_as_of_now()"]
        RANK["Result Ranking<br/>Distance scoring"]
        LIMIT["Result Limiting<br/>k parameter"]
    end
    
    subgraph "Response"
        FORMAT["Response Formatting<br/>JSON serialization"]
        HTTP["HTTP Response<br/>CORS headers"]
    end
    
    QUERY --> SCHEMA
    SCHEMA --> EMBED
    EMBED --> FILTER
    FILTER --> GLOB
    GLOB --> SEARCH
    SEARCH --> RANK
    RANK --> LIMIT
    LIMIT --> FORMAT
    FORMAT --> HTTP
```

Sources: [python/pathway/xpacks/llm/document_store.py:retrieve_query](), [python/pathway/stdlib/indexing/data_index.py:349-383]()

## Client Interface

The `VectorStoreClient` provides a programmatic interface for querying the vector store server.

### Client Architecture

```mermaid
graph TB
    subgraph "VectorStoreClient"
        CLIENT["VectorStoreClient<br/>Deprecated wrapper"]
        DOCSTORE["DocumentStoreClient<br/>Current implementation"]
        DEPREC["DeprecationWarning<br/>Use DocumentStoreClient"]
    end
    
    subgraph "Connection Parameters"
        HOST["host: str<br/>Server hostname"]
        PORT["port: int<br/>Server port"]
        URL["url: str<br/>Full URL alternative"]
        TIMEOUT["timeout: int<br/>Request timeout"]
    end
    
    subgraph "Query Methods"
        RETRIEVE["retrieve()<br/>Similarity search"]
        STATS["statistics()<br/>Index info"]
        INPUTS["inputs()<br/>Document list"]
    end
    
    subgraph "HTTP Client"
        REQUESTS["requests library<br/>POST/GET methods"]
        JSON["JSON serialization<br/>Response parsing"]
    end
    
    CLIENT --> DOCSTORE
    CLIENT --> DEPREC
    
    DOCSTORE --> HOST
    DOCSTORE --> PORT
    DOCSTORE --> URL
    DOCSTORE --> TIMEOUT
    
    DOCSTORE --> RETRIEVE
    DOCSTORE --> STATS
    DOCSTORE --> INPUTS
    
    RETRIEVE --> REQUESTS
    STATS --> REQUESTS
    INPUTS --> REQUESTS
    
    REQUESTS --> JSON
```

Sources: [python/pathway/xpacks/llm/vector_store.py:356-375](), [python/pathway/xpacks/llm/document_store.py:DocumentStoreClient]()

## Framework Integration

The vector store system integrates with popular ML frameworks through adapter patterns.

### LangChain Integration

```mermaid
graph LR
    subgraph "LangChain Components"
        LCEMBED["langchain_core.embeddings.Embeddings"]
        LCSPLIT["langchain_core.documents.BaseDocumentTransformer"]
        LCDOC["langchain_core.documents.Document"]
    end
    
    subgraph "Pathway Adapters"
        ADAPTER["from_langchain_components()"]
        EMBEDWRAP["Embedding wrapper<br/>aembed_documents()"]
        SPLITWRAP["Splitter wrapper<br/>transform_documents()"]
    end
    
    subgraph "VectorStoreServer"
        VS["VectorStoreServer<br/>with LangChain components"]
        GENERIC["Generic embedder/splitter<br/>pw.UDF conversion"]
    end
    
    LCEMBED --> ADAPTER
    LCSPLIT --> ADAPTER
    LCDOC --> SPLITWRAP
    
    ADAPTER --> EMBEDWRAP
    ADAPTER --> SPLITWRAP
    
    EMBEDWRAP --> GENERIC
    SPLITWRAP --> GENERIC
    GENERIC --> VS
```

Sources: [python/pathway/xpacks/llm/vector_store.py:174-216]()

### LlamaIndex Integration

```mermaid
graph LR
    subgraph "LlamaIndex Components"
        LLTRANS["llama_index.core.schema.TransformComponent"]
        LLEMBED["llama_index.core.base.embeddings.base.BaseEmbedding"]
        LLNODE["llama_index.core.schema.TextNode"]
    end
    
    subgraph "Pathway Adapters"
        ADAPTER["from_llamaindex_components()"]
        PIPELINE["run_transformations()"]
        NODEWRAP["Node transformation<br/>TextNode creation"]
    end
    
    subgraph "VectorStoreServer"
        VS["VectorStoreServer<br/>with LlamaIndex components"]
        GENERIC["Generic transformer<br/>pw.UDF conversion"]
    end
    
    LLTRANS --> ADAPTER
    LLEMBED --> ADAPTER
    LLNODE --> NODEWRAP
    
    ADAPTER --> PIPELINE
    PIPELINE --> NODEWRAP
    
    NODEWRAP --> GENERIC
    GENERIC --> VS
```

Sources: [python/pathway/xpacks/llm/vector_store.py:218-290]()

## Performance and Caching

The system provides comprehensive caching strategies for embedding computation and persistence management.

### Caching Configuration

```mermaid
graph TB
    subgraph "Cache Backends"
        FILESYSTEM["Backend.filesystem<br/>Local disk cache"]
        S3["Backend.s3<br/>Cloud storage cache"]
        AZURE["Backend.azure<br/>Azure storage cache"]
    end
    
    subgraph "Persistence Config"
        CONFIG["pw.persistence.Config<br/>Cache backend configuration"]
        MODE["PersistenceMode.UDF_CACHING<br/>Function result caching"]
    end
    
    subgraph "UDF Caching"
        EMBED["Embedder UDF<br/>cache_strategy parameter"]
        PARSE["Parser UDF<br/>cache_strategy parameter"]
        INMEM["InMemoryCache<br/>Process-local cache"]
        DISK["DiskCache<br/>Persistent cache"]
    end
    
    subgraph "Runtime Optimization"
        CACHE["with_cache=True<br/>run_server parameter"]
        DURATION["autocommit_duration_ms=50<br/>Response batching"]
    end
    
    FILESYSTEM --> CONFIG
    S3 --> CONFIG
    AZURE --> CONFIG
    
    CONFIG --> MODE
    MODE --> CACHE
    
    EMBED --> INMEM
    EMBED --> DISK
    PARSE --> INMEM
    PARSE --> DISK
    
    CACHE --> DURATION
```

Sources: [python/pathway/xpacks/llm/vector_store.py:69-87](), [python/pathway/xpacks/llm/vector_store.py:145-161]()

---

# Page: LLM Integration

# LLM Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [integration_tests/xpack/__init__.py](integration_tests/xpack/__init__.py)
- [integration_tests/xpack/test_llms.py](integration_tests/xpack/test_llms.py)
- [python/pathway/xpacks/llm/_utils.py](python/pathway/xpacks/llm/_utils.py)
- [python/pathway/xpacks/llm/embedders.py](python/pathway/xpacks/llm/embedders.py)
- [python/pathway/xpacks/llm/llms.py](python/pathway/xpacks/llm/llms.py)
- [python/pathway/xpacks/llm/rerankers.py](python/pathway/xpacks/llm/rerankers.py)
- [python/pathway/xpacks/llm/tests/test_llms.py](python/pathway/xpacks/llm/tests/test_llms.py)
- [python/pathway/xpacks/llm/tests/test_rerankers.py](python/pathway/xpacks/llm/tests/test_rerankers.py)

</details>



This document covers Pathway's LLM (Large Language Model) integration system, which provides unified wrappers for chat services, embedding models, and reranking capabilities. The integration allows seamless use of various AI/ML providers within Pathway's streaming data processing framework through the UDF (User-Defined Function) system.

For vector storage and document indexing capabilities, see [Vector Store and Document Indexing](#5.1). For document parsing and content extraction, see [Document Processing and Parsing](#5.3). For complete RAG system implementations, see [Question Answering and RAG Systems](#5.4).

## Architecture Overview

The LLM integration system is built around Pathway's UDF framework and provides three main categories of AI/ML services: chat completions, text embeddings, and document reranking. All components follow a consistent pattern of wrapping external AI/ML APIs as Pathway UDFs.

```mermaid
graph TB
    subgraph "Pathway LLM Integration System"
        subgraph "Chat Services"
            OpenAIChat["OpenAIChat"]
            LiteLLMChat["LiteLLMChat"] 
            HFPipelineChat["HFPipelineChat"]
            CohereChat["CohereChat"]
            BaseChat["BaseChat<br/>(Abstract)"]
        end
        
        subgraph "Embedding Services"
            OpenAIEmbedder["OpenAIEmbedder"]
            LiteLLMEmbedder["LiteLLMEmbedder"]
            SentenceTransformerEmbedder["SentenceTransformerEmbedder"]
            GeminiEmbedder["GeminiEmbedder"]
            BaseEmbedder["BaseEmbedder<br/>(Abstract)"]
        end
        
        subgraph "Reranking Services"
            LLMReranker["LLMReranker"]
            CrossEncoderReranker["CrossEncoderReranker"]
            EncoderReranker["EncoderReranker"]
            FlashRankReranker["FlashRankReranker"]
            rerank_topk_filter["rerank_topk_filter"]
        end
        
        subgraph "Pathway Core"
            UDF["pw.UDF"]
            AsyncExecutor["AsyncExecutor"]
            CacheStrategy["CacheStrategy"]
            RetryStrategy["RetryStrategy"]
        end
        
        subgraph "External Providers"
            OpenAI_API["OpenAI API"]
            LiteLLM_API["LiteLLM API"]
            HuggingFace["HuggingFace Models"]
            Cohere_API["Cohere API"]
            Gemini_API["Gemini API"]
        end
    end
    
    BaseChat --> UDF
    BaseEmbedder --> UDF
    OpenAIChat --> BaseChat
    LiteLLMChat --> BaseChat
    HFPipelineChat --> BaseChat
    CohereChat --> BaseChat
    
    OpenAIEmbedder --> BaseEmbedder
    LiteLLMEmbedder --> BaseEmbedder
    SentenceTransformerEmbedder --> BaseEmbedder
    GeminiEmbedder --> BaseEmbedder
    
    LLMReranker --> OpenAIChat
    CrossEncoderReranker --> UDF
    EncoderReranker --> UDF
    FlashRankReranker --> UDF
    
    UDF --> AsyncExecutor
    UDF --> CacheStrategy
    UDF --> RetryStrategy
    
    OpenAIChat -.-> OpenAI_API
    OpenAIEmbedder -.-> OpenAI_API
    LiteLLMChat -.-> LiteLLM_API
    LiteLLMEmbedder -.-> LiteLLM_API
    HFPipelineChat -.-> HuggingFace
    SentenceTransformerEmbedder -.-> HuggingFace
    CohereChat -.-> Cohere_API
    GeminiEmbedder -.-> Gemini_API
```

Sources: [python/pathway/xpacks/llm/llms.py:43-65](), [python/pathway/xpacks/llm/embedders.py:67-86](), [python/pathway/xpacks/llm/rerankers.py:60-161]()

## Chat Services

Chat services provide conversational AI capabilities through various LLM providers. All chat services inherit from `BaseChat` and implement the standard UDF interface for seamless integration with Pathway tables.

### Base Chat Interface

The `BaseChat` class defines the common interface for all chat services:

```mermaid
graph TB
    subgraph "BaseChat Interface"
        BaseChat["BaseChat"]
        accepts_call_arg["_accepts_call_arg()"]
        model_property["model property"]
        kwargs_dict["kwargs dict"]
        wrapped_method["__wrapped__()"]
        call_method["__call__()"]
    end
    
    subgraph "UDF Framework"
        UDF["pw.UDF"]
        executor["executor"]
        cache_strategy["cache_strategy"]
        retry_strategy["retry_strategy"]
    end
    
    BaseChat --> UDF
    BaseChat --> accepts_call_arg
    BaseChat --> model_property
    BaseChat --> kwargs_dict
    BaseChat --> wrapped_method
    BaseChat --> call_method
    
    UDF --> executor
    UDF --> cache_strategy
    UDF --> retry_strategy
```

Sources: [python/pathway/xpacks/llm/llms.py:43-65]()

### OpenAI Chat Integration

`OpenAIChat` provides integration with OpenAI's chat completion API:

| Parameter | Description | Default |
|-----------|-------------|---------|
| `model` | OpenAI model ID | `"gpt-3.5-turbo"` |
| `capacity` | Max concurrent operations | `None` |
| `retry_strategy` | Retry configuration | `None` |
| `cache_strategy` | Caching mechanism | `None` |
| `api_key` | OpenAI API key | From `OPENAI_API_KEY` env var |

Key features:
- Automatic message logging with configurable verbosity
- Support for multimodal inputs (text and images)
- Built-in parameter validation using `_accepts_call_arg()`
- Async execution with configurable retry strategies

Sources: [python/pathway/xpacks/llm/llms.py:95-322]()

### LiteLLM Chat Integration

`LiteLLMChat` provides access to multiple LLM providers through the LiteLLM library:

```mermaid
graph LR
    LiteLLMChat["LiteLLMChat"] --> OpenAI_Models["OpenAI Models"]
    LiteLLMChat --> Anthropic_Models["Anthropic Models"]
    LiteLLMChat --> Azure_Models["Azure Models"]
    LiteLLMChat --> Ollama_Models["Ollama Models"]
    LiteLLMChat --> Other_Providers["Other Providers"]
    
    OpenAI_Models --> gpt_3_5["gpt-3.5-turbo"]
    OpenAI_Models --> gpt_4["gpt-4"]
    Anthropic_Models --> claude_3["claude-3-sonnet"]
    Azure_Models --> azure_gpt["azure/gpt-4"]
```

Sources: [python/pathway/xpacks/llm/llms.py:324-454]()

### HuggingFace Pipeline Chat

`HFPipelineChat` enables local model execution through HuggingFace transformers:

Key features:
- Local model execution (CPU/GPU)
- Batch processing for improved throughput
- Automatic tokenization and text generation
- Support for various model architectures

Sources: [python/pathway/xpacks/llm/llms.py:456-619]()

### Cohere Chat Integration

`CohereChat` provides integration with Cohere's chat API with built-in citation support:

```python
# Returns tuple[str, list[dict]] - response and citations
response, citations = cohere_chat(messages, documents=context_docs)
```

Sources: [python/pathway/xpacks/llm/llms.py:621-758]()

## Embedding Services

Embedding services convert text into vector representations for semantic search and similarity computations. All embedders inherit from `BaseEmbedder` and return numpy arrays.

### Base Embedder Interface

```mermaid
graph TB
    subgraph "BaseEmbedder Interface"
        BaseEmbedder["BaseEmbedder"]
        get_embedding_dimension["get_embedding_dimension()"]
        wrapped_method["__wrapped__()"]
        call_method["__call__()"]
    end
    
    subgraph "Return Types"
        numpy_array["numpy.ndarray"]
        embedding_dims["Embedding Dimensions"]
    end
    
    BaseEmbedder --> get_embedding_dimension
    BaseEmbedder --> wrapped_method
    BaseEmbedder --> call_method
    
    wrapped_method --> numpy_array
    get_embedding_dimension --> embedding_dims
```

Sources: [python/pathway/xpacks/llm/embedders.py:67-86]()

### OpenAI Embedder

`OpenAIEmbedder` integrates with OpenAI's embedding models:

| Parameter | Description | Default |
|-----------|-------------|---------|
| `model` | OpenAI embedding model | `"text-embedding-3-small"` |
| `truncation_keep_strategy` | Text truncation method | `"start"` |
| `capacity` | Max concurrent operations | `None` |

Features:
- Automatic text truncation for long documents
- Token-aware context management using tiktoken
- Support for all OpenAI embedding models

Sources: [python/pathway/xpacks/llm/embedders.py:88-249]()

### Sentence Transformer Embedder

`SentenceTransformerEmbedder` provides local embedding generation:

```mermaid
graph LR
    SentenceTransformerEmbedder["SentenceTransformerEmbedder"] --> Local_Models["Local Models"]
    Local_Models --> all_MiniLM["all-MiniLM-L6-v2"]
    Local_Models --> e5_large["intfloat/e5-large-v2"]
    Local_Models --> bge_large["BAAI/bge-large-en-v1.5"]
    Local_Models --> custom_models["Custom Models"]
```

Key features:
- Offline operation
- Batch processing optimization
- Support for custom fine-tuned models
- Device selection (CPU/GPU)

Sources: [python/pathway/xpacks/llm/embedders.py:342-444]()

## Reranking Services

Reranking services improve retrieval quality by re-scoring documents based on query relevance. Multiple reranking strategies are available.

### LLM-Based Reranking

`LLMReranker` uses language models for pointwise document scoring:

```mermaid
graph TB
    LLMReranker["LLMReranker"] --> prompt_template["prompt_template"]
    LLMReranker --> llm_instance["llm instance"]
    LLMReranker --> response_parser["response_parser"]
    
    prompt_template --> prompt_rerank["prompts.prompt_rerank"]
    llm_instance --> BaseChat["BaseChat implementation"]
    response_parser --> parse_score_json["prompts.parse_score_json"]
    
    subgraph "Workflow"
        doc_query["Document + Query"] --> prompt_generation["Prompt Generation"]
        prompt_generation --> llm_call["LLM Call"]
        llm_call --> score_parsing["Score Parsing"]
        score_parsing --> relevance_score["Relevance Score (1-5)"]
    end
```

Sources: [python/pathway/xpacks/llm/rerankers.py:60-161]()

### Cross-Encoder Reranking

`CrossEncoderReranker` uses specialized cross-encoder models:

| Model Type | Example | Use Case |
|------------|---------|----------|
| MS MARCO | `cross-encoder/ms-marco-TinyBERT-L-2-v2` | General retrieval |
| Domain-specific | `cross-encoder/nli-distilroberta-base` | Natural language inference |

Sources: [python/pathway/xpacks/llm/rerankers.py:163-226]()

### Top-K Filtering

The `rerank_topk_filter` function applies score-based filtering:

```python
filtered_docs, filtered_scores = rerank_topk_filter(docs, scores, k=5)
```

Sources: [python/pathway/xpacks/llm/rerankers.py:16-58]()

## Configuration and Usage Patterns

### UDF Configuration

All LLM integration components support standard Pathway UDF configuration:

```mermaid
graph TB
    subgraph "UDF Configuration"
        capacity["capacity: int | None"]
        retry_strategy["retry_strategy: AsyncRetryStrategy"]
        cache_strategy["cache_strategy: CacheStrategy"]
        async_mode["async_mode: 'batch_async' | 'fully_async'"]
    end
    
    subgraph "Execution Strategies"
        BatchAsync["Batch Async<br/>Default for most services"]
        FullyAsync["Fully Async<br/>For streaming applications"]
    end
    
    subgraph "Retry Strategies"
        ExponentialBackoff["ExponentialBackoffRetryStrategy"]
        LinearBackoff["LinearBackoffRetryStrategy"]
        NoRetries["None (no retries)"]
    end
    
    async_mode --> BatchAsync
    async_mode --> FullyAsync
    retry_strategy --> ExponentialBackoff
    retry_strategy --> LinearBackoff
    retry_strategy --> NoRetries
```

Sources: [python/pathway/xpacks/llm/_utils.py:131-149](), [python/pathway/xpacks/llm/llms.py:248-260]()

### Parameter Validation

The system includes parameter validation to ensure compatibility between models and API parameters:

```python
def _accepts_call_arg(self, arg_name: str) -> bool:
    if self.model is None:
        return False
    return _check_model_accepts_arg(self.model, "openai", arg_name)
```

Sources: [python/pathway/xpacks/llm/llms.py:311-322](), [python/pathway/xpacks/llm/_utils.py:52-61]()

### Async Execution Patterns

The integration supports both batch and fully async execution modes through the `_prepare_executor` utility:

```mermaid
graph LR
    subgraph "Execution Modes"
        batch_async["batch_async"] --> AsyncExecutor["pw.udfs.async_executor"]
        fully_async["fully_async"] --> FullyAsyncExecutor["pw.udfs.fully_async_executor"]
    end
    
    AsyncExecutor --> BatchProcessing["Batch Processing<br/>Better for throughput"]
    FullyAsyncExecutor --> StreamProcessing["Stream Processing<br/>Better for latency"]
```

Sources: [python/pathway/xpacks/llm/_utils.py:131-149]()

---

# Page: Document Processing and Parsing

# Document Processing and Parsing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/2.developers/4.user-guide/90.development/10.troubleshooting.md](docs/2.developers/4.user-guide/90.development/10.troubleshooting.md)
- [integration_tests/xpack/test_parsers.py](integration_tests/xpack/test_parsers.py)
- [pyproject.toml](pyproject.toml)
- [python/pathway/xpacks/llm/_parser_utils.py](python/pathway/xpacks/llm/_parser_utils.py)
- [python/pathway/xpacks/llm/parsers.py](python/pathway/xpacks/llm/parsers.py)
- [python/pathway/xpacks/llm/tests/test_parsers.py](python/pathway/xpacks/llm/tests/test_parsers.py)
- [python/pathway/xpacks/llm/tests/test_vector_store.py](python/pathway/xpacks/llm/tests/test_vector_store.py)
- [python/pathway/xpacks/llm/vector_store.py](python/pathway/xpacks/llm/vector_store.py)

</details>



Document processing and parsing in Pathway's LLM extensions enables extraction of structured text and metadata from various document formats. This system provides a unified interface for parsing documents ranging from simple text files to complex PDFs with embedded images and tables, leveraging both traditional parsing libraries and advanced AI models for multimodal content extraction.

For information about vector indexing and search capabilities that work with parsed documents, see [Vector Store and Document Indexing](#5.1). For LLM integration details, see [LLM Integration](#5.2). For complete RAG system implementations, see [Question Answering and RAG Systems](#5.4).

## Parser Architecture Overview

The document parsing system is built around a pluggable architecture where different parsers can be composed together and integrated with Pathway's streaming data processing pipeline.

### Core Parser Framework

```mermaid
graph TB
    subgraph "Document Input Layer"
        RAW_DOCS["Raw Documents<br/>bytes/str data"]
        FILE_CONNECTORS["File Connectors<br/>pw.io.fs, pw.io.gdrive"]
    end
    
    subgraph "Parser Layer"
        UTF8_PARSER["Utf8Parser<br/>Simple text decoding"]
        UNSTRUCTURED_PARSER["UnstructuredParser<br/>unstructured.io integration"]
        DOCLING_PARSER["DoclingParser<br/>Advanced PDF parsing"]
        IMAGE_PARSER["ImageParser<br/>Vision LLM parsing"]
        SLIDE_PARSER["SlideParser<br/>PPTX/PDF slide parsing"]
        PYPDF_PARSER["PypdfParser<br/>Basic PDF extraction"]
    end
    
    subgraph "Processing Engine"
        PARSER_UTILS["_parser_utils<br/>Image processing utilities"]
        MULTIMODAL_LLM["Multimodal LLMs<br/>Vision model integration"]
        CHUNKING_STRATEGIES["Chunking Strategies<br/>Text splitting methods"]
    end
    
    subgraph "Output Layer"
        PARSED_DOCS["list[tuple[str, dict]]<br/>Text chunks + metadata"]
        DOCUMENT_STORE["DocumentStore<br/>Indexed document storage"]
        VECTOR_STORE["VectorStoreServer<br/>Searchable embeddings"]
    end
    
    RAW_DOCS --> UTF8_PARSER
    RAW_DOCS --> UNSTRUCTURED_PARSER
    RAW_DOCS --> DOCLING_PARSER
    RAW_DOCS --> IMAGE_PARSER
    RAW_DOCS --> SLIDE_PARSER
    RAW_DOCS --> PYPDF_PARSER
    
    FILE_CONNECTORS --> RAW_DOCS
    
    UNSTRUCTURED_PARSER --> CHUNKING_STRATEGIES
    DOCLING_PARSER --> PARSER_UTILS
    DOCLING_PARSER --> MULTIMODAL_LLM
    IMAGE_PARSER --> MULTIMODAL_LLM
    SLIDE_PARSER --> MULTIMODAL_LLM
    
    UTF8_PARSER --> PARSED_DOCS
    UNSTRUCTURED_PARSER --> PARSED_DOCS
    DOCLING_PARSER --> PARSED_DOCS
    IMAGE_PARSER --> PARSED_DOCS
    SLIDE_PARSER --> PARSED_DOCS
    PYPDF_PARSER --> PARSED_DOCS
    
    PARSED_DOCS --> DOCUMENT_STORE
    PARSED_DOCS --> VECTOR_STORE
```

Sources: [python/pathway/xpacks/llm/parsers.py:1-1100](), [python/pathway/xpacks/llm/_parser_utils.py:1-440]()

## Core Parser Types

### Text Parsers

The simplest parsing capability handles UTF-8 encoded text documents.

**Utf8Parser**: Decodes raw bytes to UTF-8 text or passes through existing strings unchanged. Returns text with empty metadata dictionary.

**Key Methods**:
- `__wrapped__(contents: bytes | str) -> list[tuple[str, dict]]`
- `__call__(contents: pw.ColumnExpression) -> pw.ColumnExpression`

### Document Format Parsers

**UnstructuredParser**: Integrates with the unstructured.io library to parse various document formats including PDFs, Word documents, and web pages.

**Chunking Modes**:
- `"single"`: Entire document as one text string
- `"elements"`: Split into unstructured elements
- `"paged"`: Extract text by page
- `"basic"`: Default unstructured chunking
- `"by_title"`: Chunk by section boundaries

**DoclingParser**: Advanced PDF parser using the docling library with optional LLM-based enhancement for images and tables.

**Parsing Strategies**:
- `image_parsing_strategy`: `"llm"` for vision model analysis
- `table_parsing_strategy`: `"docling"` or `"llm"` for table extraction
- `chunk`: Enable/disable structural chunking

Sources: [python/pathway/xpacks/llm/parsers.py:48-323](), [python/pathway/xpacks/llm/parsers.py:334-674]()

### Multimodal Parsers

**ImageParser**: Processes images using vision LLMs to extract textual descriptions and structured data.

**SlideParser**: Specialized parser for presentation slides (PPTX/PDF) that converts slides to images and processes them with vision models.

```mermaid
graph LR
    subgraph "Multimodal Processing Pipeline"
        IMG_INPUT["Image Input<br/>PIL.Image.Image"]
        IMG_RESIZE["maybe_downscale()<br/>Size optimization"]
        B64_CONVERT["img_to_b64()<br/>Base64 encoding"]
        VISION_LLM["Vision LLM<br/>parse_image()"]
        SCHEMA_PARSE["parse_image_details()<br/>Structured extraction"]
        OUTPUT["Parsed Content<br/>+ Optional schema"]
    end
    
    IMG_INPUT --> IMG_RESIZE
    IMG_RESIZE --> B64_CONVERT
    B64_CONVERT --> VISION_LLM
    VISION_LLM --> OUTPUT
    B64_CONVERT --> SCHEMA_PARSE
    SCHEMA_PARSE --> OUTPUT
```

Sources: [python/pathway/xpacks/llm/parsers.py:676-828](), [python/pathway/xpacks/llm/_parser_utils.py:65-225]()

## Integration with Vector Stores

Document parsers integrate seamlessly with Pathway's vector storage and retrieval systems through the `DocumentStore` and `VectorStoreServer` classes.

### Parser Configuration in VectorStoreServer

```mermaid
graph TB
    subgraph "VectorStoreServer Architecture"
        DOCS_INPUT["*docs: pw.Table<br/>Input document tables"]
        PARSER_CONFIG["parser: Callable | pw.UDF<br/>Document parser function"]
        SPLITTER_CONFIG["splitter: Callable | pw.UDF<br/>Text splitting function"]
        EMBEDDER_CONFIG["embedder: pw.UDF<br/>Text embedding function"]
        POST_PROCESSORS["doc_post_processors<br/>list[Callable]"]
    end
    
    subgraph "Processing Pipeline"
        PARSE_STEP["Document Parsing<br/>Extract text + metadata"]
        SPLIT_STEP["Text Splitting<br/>Chunk into segments"]
        POST_PROCESS_STEP["Post Processing<br/>Text transformation"]
        EMBED_STEP["Embedding Generation<br/>Vector representation"]
        INDEX_STEP["Vector Indexing<br/>KNN search preparation"]
    end
    
    subgraph "Query Interface"
        HTTP_ENDPOINTS["HTTP REST Endpoints<br/>/v1/retrieve, /v1/statistics"]
        RETRIEVE_QUERY["RetrieveQuerySchema<br/>Search parameters"]
        STATISTICS_QUERY["StatisticsQuerySchema<br/>Index status"]
    end
    
    DOCS_INPUT --> PARSE_STEP
    PARSER_CONFIG --> PARSE_STEP
    PARSE_STEP --> SPLIT_STEP
    SPLITTER_CONFIG --> SPLIT_STEP
    SPLIT_STEP --> POST_PROCESS_STEP
    POST_PROCESSORS --> POST_PROCESS_STEP
    POST_PROCESS_STEP --> EMBED_STEP
    EMBEDDER_CONFIG --> EMBED_STEP
    EMBED_STEP --> INDEX_STEP
    
    INDEX_STEP --> HTTP_ENDPOINTS
    RETRIEVE_QUERY --> HTTP_ENDPOINTS
    STATISTICS_QUERY --> HTTP_ENDPOINTS
```

Sources: [python/pathway/xpacks/llm/vector_store.py:31-61](), [python/pathway/xpacks/llm/vector_store.py:94-143]()

### Framework Integration Support

The system provides integration adapters for popular ML frameworks:

**LangChain Integration**: 
- `from_langchain_components()` method supports LangChain embedders and document transformers
- Converts LangChain `Document` objects to Pathway format

**LlamaIndex Integration**:
- `from_llamaindex_components()` method supports LlamaIndex transformation pipelines
- Handles `BaseEmbedding` components and `TransformComponent` chains

Sources: [python/pathway/xpacks/llm/vector_store.py:174-290]()

## Advanced Parsing Capabilities

### Multimodal LLM Integration

The parser system supports sophisticated multimodal processing using vision-capable language models.

**Image Processing Workflow**:
1. **Image Preprocessing**: `maybe_downscale()` optimizes image size while maintaining aspect ratio
2. **Base64 Encoding**: `img_to_b64()` converts images for LLM consumption
3. **Parallel Processing**: `_parse_b64_images()` handles batch processing with configurable execution modes
4. **Schema Extraction**: Optional structured data extraction using Pydantic models

**Execution Modes**:
- `"sequential"`: Process images one by one (memory-conservative)
- `"parallel"`: Process all images concurrently (speed-optimized)

### Docling Advanced Features

The `DoclingParser` provides sophisticated PDF processing with optional LLM enhancement:

**Pipeline Configuration**:
- `do_table_structure`: Enable table structure detection
- `generate_page_images`: Create page images for LLM analysis
- `generate_picture_images`: Extract embedded images
- `do_ocr`: Optical character recognition
- `images_scale`: Image resolution scaling factor

**Custom Chunking**: Modified `_HybridChunker` provides structure-aware document segmentation that preserves semantic boundaries while handling multimodal content.

Sources: [python/pathway/xpacks/llm/parsers.py:386-483](), [python/pathway/xpacks/llm/_parser_utils.py:302-440]()

## Configuration and Usage Patterns

### Basic Parser Usage

```python
# Simple text parsing
utf8_parser = Utf8Parser()

# Advanced PDF parsing with LLM enhancement
docling_parser = DoclingParser(
    image_parsing_strategy="llm",
    table_parsing_strategy="docling",
    multimodal_llm=llms.OpenAIChat(model="gpt-4o"),
    chunk=True
)

# Unstructured document parsing
unstructured_parser = UnstructuredParser(
    chunking_mode="by_title",
    partition_kwargs={"strategy": "fast"},
    chunking_kwargs={"max_characters": 1000}
)
```

### Error Handling and Dependencies

**Common Issues**:
- `UnsupportedFileFormatError`: Missing libmagic dependency for file type detection
- `FileFormatOrDependencyError`: Custom wrapper providing installation guidance

**Dependency Management**:
- Core parsers: No additional dependencies
- `UnstructuredParser`: Requires `unstructured[all-docs]` package
- `DoclingParser`: Requires `docling` and optional LLM packages
- `ImageParser`/`SlideParser`: Require vision LLM capabilities

**Installation Commands**:
```bash
# Basic LLM extensions
pip install pathway[xpack-llm]

# Document parsing capabilities  
pip install pathway[xpack-llm-docs]

# Local ML inference
pip install pathway[xpack-llm-local]
```

Sources: [python/pathway/xpacks/llm/parsers.py:264-271](), [pyproject.toml:56-84](), [docs/2.developers/4.user-guide/90.development/10.troubleshooting.md:108-122]()

---

# Page: Question Answering and RAG Systems

# Question Answering and RAG Systems

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/notebooks/showcases/multimodal-rag.ipynb](examples/notebooks/showcases/multimodal-rag.ipynb)
- [integration_tests/stdlib/__init__.py](integration_tests/stdlib/__init__.py)
- [integration_tests/stdlib/test_index.py](integration_tests/stdlib/test_index.py)
- [integration_tests/webserver/conftest.py](integration_tests/webserver/conftest.py)
- [integration_tests/webserver/test_llm_xpack.py](integration_tests/webserver/test_llm_xpack.py)
- [integration_tests/wordcount/conftest.py](integration_tests/wordcount/conftest.py)
- [python/pathway/stdlib/indexing/hybrid_index.py](python/pathway/stdlib/indexing/hybrid_index.py)
- [python/pathway/stdlib/temporal/_asof_now_join.py](python/pathway/stdlib/temporal/_asof_now_join.py)
- [python/pathway/xpacks/llm/__init__.py](python/pathway/xpacks/llm/__init__.py)
- [python/pathway/xpacks/llm/_typing.py](python/pathway/xpacks/llm/_typing.py)
- [python/pathway/xpacks/llm/document_store.py](python/pathway/xpacks/llm/document_store.py)
- [python/pathway/xpacks/llm/prompts.py](python/pathway/xpacks/llm/prompts.py)
- [python/pathway/xpacks/llm/question_answering.py](python/pathway/xpacks/llm/question_answering.py)
- [python/pathway/xpacks/llm/servers.py](python/pathway/xpacks/llm/servers.py)
- [python/pathway/xpacks/llm/tests/__init__.py](python/pathway/xpacks/llm/tests/__init__.py)
- [python/pathway/xpacks/llm/tests/mocks.py](python/pathway/xpacks/llm/tests/mocks.py)
- [python/pathway/xpacks/llm/tests/test_document_store.py](python/pathway/xpacks/llm/tests/test_document_store.py)
- [python/pathway/xpacks/llm/tests/test_rag.py](python/pathway/xpacks/llm/tests/test_rag.py)
- [python/pathway/xpacks/llm/tests/utils.py](python/pathway/xpacks/llm/tests/utils.py)

</details>



This page documents Pathway's question answering and Retrieval-Augmented Generation (RAG) systems within the LLM extension pack. It covers the core RAG implementations, adaptive retrieval strategies, context processing, and REST API serving capabilities.

For vector store and document indexing details, see [Vector Store and Document Indexing](#5.1). For LLM integrations and chat models, see [LLM Integration](#5.2). For document parsing and preprocessing, see [Document Processing and Parsing](#5.3).

## Core RAG Architecture

The RAG system in Pathway is built around the `BaseRAGQuestionAnswerer` class, which provides a complete question answering pipeline that combines document retrieval with LLM-based response generation.

### RAG Pipeline Architecture

```mermaid
graph TB
    subgraph "Query Processing"
        Query["Query Input"]
        Schema["AnswerQuerySchema"]
        Query --> Schema
    end
    
    subgraph "Document Retrieval"
        Index["VectorStoreServer/DocumentStore"]
        Retriever["retrieve_query()"]
        Schema --> Retriever
        Retriever --> Index
    end
    
    subgraph "Context Processing"
        DocProcessor["BaseContextProcessor"]
        SimpleProcessor["SimpleContextProcessor"]
        ContextUDF["docs_to_context_transformer"]
        Index --> DocProcessor
        DocProcessor --> SimpleProcessor
        SimpleProcessor --> ContextUDF
    end
    
    subgraph "Prompt Generation"
        PromptTemplate["prompt_udf"]
        RAGPrompt["RAGPromptTemplate"]
        ContextUDF --> PromptTemplate
        PromptTemplate --> RAGPrompt
    end
    
    subgraph "LLM Generation"
        ChatModel["BaseChat.llm"]
        Response["LLM Response"]
        RAGPrompt --> ChatModel
        ChatModel --> Response
    end
    
    subgraph "Response Formatting"
        ResponseUDF["_prepare_RAG_response()"]
        APIResponse["JSON Response"]
        Response --> ResponseUDF
        ResponseUDF --> APIResponse
    end
```

**Sources:** [python/pathway/xpacks/llm/question_answering.py:443-742]()

### Core RAG Components

The `BaseRAGQuestionAnswerer` integrates several key components:

| Component | Class/Function | Purpose |
|-----------|----------------|---------|
| Document Indexer | `VectorStoreServer` or `DocumentStore` | Stores and retrieves relevant documents |
| Context Processor | `BaseContextProcessor` | Formats retrieved documents for LLM input |
| Prompt Template | `RAGPromptTemplate` | Generates structured prompts with context |
| Chat Model | `BaseChat` | Generates responses using LLM |
| Response Formatter | `_prepare_RAG_response` | Structures final API response |

**Sources:** [python/pathway/xpacks/llm/question_answering.py:505-544]()

## Question Answering Components

### BaseRAGQuestionAnswerer

The `BaseRAGQuestionAnswerer` class provides the core RAG functionality:

```mermaid
graph LR
    subgraph "BaseRAGQuestionAnswerer Methods"
        AnswerQuery["answer_query()"]
        Retrieve["retrieve()"]
        Statistics["statistics()"]
        Summarize["summarize_query()"]
        ListDocs["list_documents()"]
    end
    
    subgraph "Input Schemas"
        AnswerSchema["AnswerQuerySchema"]
        RetrieveSchema["RetrieveQuerySchema"] 
        StatsSchema["StatisticsQuerySchema"]
        SummarizeSchema["SummarizeQuerySchema"]
        InputsSchema["InputsQuerySchema"]
    end
    
    subgraph "Core Pipeline"
        IndexerCall["indexer.retrieve_query()"]
        ContextGen["docs_to_context_transformer()"]
        PromptGen["prompt_udf()"]
        LLMCall["llm()"]
        ResponsePrep["_prepare_RAG_response()"]
    end
    
    AnswerSchema --> AnswerQuery
    AnswerQuery --> IndexerCall
    IndexerCall --> ContextGen
    ContextGen --> PromptGen
    PromptGen --> LLMCall
    LLMCall --> ResponsePrep
```

**Sources:** [python/pathway/xpacks/llm/question_answering.py:566-604]()

### AdaptiveRAGQuestionAnswerer

The `AdaptiveRAGQuestionAnswerer` implements geometric RAG strategy with adaptive document retrieval:

```mermaid
graph TB
    subgraph "Adaptive RAG Strategy"
        StartDocs["n_starting_documents=2"]
        FirstQuery["Query with 2 docs"]
        CheckAnswer["Answer found?"]
        MultipleDocs["docs *= factor"]
        MaxIter["max_iterations reached?"]
        FinalAnswer["Return answer/no_answer_string"]
    end
    
    StartDocs --> FirstQuery
    FirstQuery --> CheckAnswer
    CheckAnswer -->|No| MultipleDocs
    MultipleDocs --> MaxIter
    MaxIter -->|No| FirstQuery
    MaxIter -->|Yes| FinalAnswer
    CheckAnswer -->|Yes| FinalAnswer
    
    subgraph "Implementation Functions"
        GeometricRAG["answer_with_geometric_rag_strategy()"]
        FromIndex["answer_with_geometric_rag_strategy_from_index()"]
        LimitDocs["_limit_documents()"]
        QueryChat["_query_chat_with_k_documents()"]
    end
```

**Sources:** [python/pathway/xpacks/llm/question_answering.py:744-874](), [python/pathway/xpacks/llm/question_answering.py:185-301]()

## RAG Strategies

### Geometric RAG Strategy

The geometric RAG strategy incrementally increases the number of documents until an answer is found:

```mermaid
graph LR
    subgraph "Strategy Parameters"
        StartN["n_starting_documents"]
        Factor["factor"]
        MaxIter["max_iterations"] 
        NoAnswerStr["no_answer_string"]
    end
    
    subgraph "Query Pipeline"
        QueryInput["Query Input"]
        IndexQuery["index.query_as_of_now()"]
        LimitK["_limit_documents(k)"]
        ProcessCtx["context_processor()"]
        PromptGen["prompt_udf()"]
        LLMQuery["llm()"]
        CheckResponse["response == no_answer_string?"]
    end
    
    QueryInput --> IndexQuery
    IndexQuery --> LimitK
    StartN --> LimitK
    LimitK --> ProcessCtx
    ProcessCtx --> PromptGen
    PromptGen --> LLMQuery
    LLMQuery --> CheckResponse
    CheckResponse -->|Yes| Factor
    Factor --> LimitK
```

**Sources:** [python/pathway/xpacks/llm/question_answering.py:304-387]()

### Context Processing Strategies

Different context processors format retrieved documents for LLM consumption:

| Processor | Purpose | Key Methods |
|-----------|---------|-------------|
| `BaseContextProcessor` | Abstract base class | `docs_to_context()`, `as_udf()` |
| `SimpleContextProcessor` | Basic document formatting | `simplify_context_metadata()`, `docs_to_context()` |

**Sources:** [python/pathway/xpacks/llm/question_answering.py:40-104]()

## Context Processing

### Document Context Transformation

```mermaid
graph TB
    subgraph "Context Processing Pipeline"
        RawDocs["Raw Documents"]
        UnwrapDocs["maybe_unwrap_docs()"]
        FilterMeta["simplify_context_metadata()"]
        JoinDocs["context_joiner.join()"]
        ContextStr["Final Context String"]
    end
    
    subgraph "Document Types"
        JsonDocs["pw.Json"]
        ListDocs["list[pw.Json]"]
        DictDocs["list[Doc]"]
    end
    
    JsonDocs --> UnwrapDocs
    ListDocs --> UnwrapDocs  
    DictDocs --> UnwrapDocs
    
    RawDocs --> UnwrapDocs
    UnwrapDocs --> FilterMeta
    FilterMeta --> JoinDocs
    JoinDocs --> ContextStr
    
    subgraph "Metadata Filtering"
        MetaKeys["context_metadata_keys=['path']"]
        FilteredDoc["{'text': doc['text'], 'path': doc.metadata['path']}"]
    end
    
    FilterMeta --> MetaKeys
    MetaKeys --> FilteredDoc
```

**Sources:** [python/pathway/xpacks/llm/question_answering.py:75-104]()

## REST API Serving

### Server Architecture

The RAG systems are served through REST APIs using specialized server classes:

```mermaid
graph TB
    subgraph "Server Hierarchy"
        BaseServer["BaseRestServer"]
        QAServer["QARestServer"]
        QASummaryServer["QASummaryRestServer"]
        DocumentServer["DocumentStoreServer"]
    end
    
    BaseServer --> QAServer
    BaseServer --> DocumentServer
    QAServer --> QASummaryServer
    
    subgraph "REST Endpoints"
        V1Answer["/v1/pw_ai_answer"]
        V2Answer["/v2/answer"]
        V1Summary["/v1/pw_ai_summary"]
        V2Summary["/v2/summarize"]
        V1Retrieve["/v1/retrieve"]
        V1Stats["/v1/statistics"]
        V1Inputs["/v1/pw_list_documents"]
        V2Inputs["/v2/list_documents"]
    end
    
    QASummaryServer --> V1Answer
    QASummaryServer --> V2Answer
    QASummaryServer --> V1Summary
    QASummaryServer --> V2Summary
    QASummaryServer --> V1Retrieve
    QASummaryServer --> V1Stats
    QASummaryServer --> V1Inputs
    QASummaryServer --> V2Inputs
```

**Sources:** [python/pathway/xpacks/llm/servers.py:140-248]()

### Custom Endpoint Serving

The `serve_callable` decorator allows adding custom endpoints to RAG applications:

```mermaid
graph LR
    subgraph "Custom Endpoint Flow"
        Decorator["@rag_app.serve_callable()"]
        AsyncFunc["async def custom_func()"]
        FuncTransformer["func_to_transformer()"]
        AsyncTransformer["FuncAsyncTransformer"]
        HTTPEndpoint["HTTP Endpoint"]
    end
    
    Decorator --> AsyncFunc
    AsyncFunc --> FuncTransformer
    FuncTransformer --> AsyncTransformer
    AsyncTransformer --> HTTPEndpoint
    
    subgraph "Parameters"
        Route["route='/custom'"]
        Schema["schema=pw.Schema"]
        CacheStrategy["cache_strategy"]
        RetryStrategy["retry_strategy"]
    end
```

**Sources:** [python/pathway/xpacks/llm/servers.py:250-314]()

## Integration Examples

### Building a Complete RAG System

```mermaid
graph TB
    subgraph "Setup Components"
        DataSources["Document Sources"]
        Parser["Document Parser"]
        Splitter["Text Splitter"]
        Embedder["Embedding Model"]
        ChatModel["Chat LLM"]
    end
    
    subgraph "Create Vector Store"
        VectorServer["VectorStoreServer"]
        DocIndex["Document Index"]
    end
    
    subgraph "Create RAG App"
        BaseRAG["BaseRAGQuestionAnswerer"]
        BuildServer["build_server()"]
        RunServer["run_server()"]
    end
    
    DataSources --> VectorServer
    Parser --> VectorServer
    Splitter --> VectorServer
    Embedder --> VectorServer
    VectorServer --> DocIndex
    
    ChatModel --> BaseRAG
    DocIndex --> BaseRAG
    BaseRAG --> BuildServer
    BuildServer --> RunServer
```

**Sources:** [python/pathway/xpacks/llm/question_answering.py:466-503](), [examples/notebooks/showcases/multimodal-rag.ipynb:466-503]()

### MCP Server Integration

RAG systems can be integrated with Model Context Protocol (MCP) servers:

```mermaid
graph LR
    subgraph "MCP Integration"
        McpServable["McpServable"]
        McpServer["McpServer"] 
        RegisterMcp["register_mcp()"]
    end
    
    subgraph "Available Tools"
        RetrieveTool["retrieve"]
        StatsTool["statistics"]
        ListTool["list_documents"]
        AnswerTool["answer"]
        SummarizeTool["summarize"]
    end
    
    McpServable --> RegisterMcp
    RegisterMcp --> McpServer
    McpServer --> RetrieveTool
    McpServer --> StatsTool
    McpServer --> ListTool
    McpServer --> AnswerTool
    McpServer --> SummarizeTool
```

**Sources:** [python/pathway/xpacks/llm/question_answering.py:407-440]()

---

# Page: Testing and Development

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

# Page: Deployment and Configuration

# Deployment and Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/mac_test.yml](.github/workflows/mac_test.yml)
- [.github/workflows/package_test.yml](.github/workflows/package_test.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [.github/workflows/ubuntu_test.yml](.github/workflows/ubuntu_test.yml)
- [README.md](README.md)
- [examples/README.md](examples/README.md)
- [integration_tests/webserver/example_text.md](integration_tests/webserver/example_text.md)

</details>



This document covers the deployment options, configuration management, and CI/CD workflows for the Pathway framework. It details how Pathway applications can be packaged, distributed, and deployed across different environments, from local development to production deployments.

For information about the core processing engine and runtime configuration, see [Dataflow Engine](#2.1). For persistence and state management configuration, see [Persistence and Monitoring](#2.4).

## Installation and Package Management

### Local Installation

Pathway can be installed locally using pip with Python 3.10 or above:

```bash
pip install -U pathway
```

The framework supports multithreaded execution through the `pathway spawn` command:

```bash
pathway spawn python main.py
pathway spawn --threads 3 python main.py
```

Alternative execution methods include direct Python execution:

```bash
python main.py
```

**Sources:** [README.md:105-180]()

### Package Structure and Building

Pathway uses a hybrid Python-Rust architecture where the Python frontend interfaces with a Rust engine through PyO3 bindings. The package building process leverages `maturin` for creating Python wheels from the Rust codebase.

#### Deployment Options Architecture

```mermaid
graph TB
    subgraph "Installation Methods"
        PIP["pip install pathway"]
        DOCKER["Docker Container"]
        SOURCE["Source Build"]
    end
    
    subgraph "Package Distribution"
        PYPI["PyPI Repository"]
        S3["S3 Artifact Storage"]
        WHEELS["Python Wheels<br/>(.whl files)"]
    end
    
    subgraph "Runtime Environments"
        LOCAL["Local Development<br/>python main.py"]
        SPAWN["Pathway CLI<br/>pathway spawn"]
        CONTAINER["Docker Runtime"]
        K8S["Kubernetes Pods"]
    end
    
    subgraph "Platform Support"
        LINUX_X86["Linux x86_64<br/>manylinux2014"]
        LINUX_ARM["Linux AArch64<br/>manylinux_2_28"]
        MACOS_ARM["macOS Apple Silicon<br/>aarch64-apple-darwin"]
        MACOS_X86["macOS Intel<br/>x86_64-apple-darwin"]
    end
    
    PIP --> PYPI
    DOCKER --> CONTAINER
    SOURCE --> WHEELS
    
    PYPI --> WHEELS
    S3 --> WHEELS
    
    WHEELS --> LOCAL
    WHEELS --> SPAWN
    WHEELS --> CONTAINER
    CONTAINER --> K8S
    
    WHEELS --> LINUX_X86
    WHEELS --> LINUX_ARM
    WHEELS --> MACOS_ARM
    WHEELS --> MACOS_X86
```

**Sources:** [README.md:105-244](), [.github/workflows/release.yml:88-135]()

## CI/CD Pipeline Architecture

The CI/CD system implements a comprehensive build, test, and deployment pipeline using GitHub Actions with multi-platform support.

### Release Workflow Structure

```mermaid
graph TB
    subgraph "Trigger Events"
        TAG["Tag Push<br/>v*.*.*"]
        DISPATCH["Workflow Dispatch"]
        SCHEDULE["Scheduled Build<br/>0 2 * * *"]
    end
    
    subgraph "Infrastructure Setup"
        START_RUNNER["start-runner<br/>EC2 Instance"]
        AWS_CONFIG["AWS Credentials<br/>configure-aws-credentials"]
    end
    
    subgraph "Build Matrix"
        BUILD_UBUNTU["Build_packages<br/>ubuntu-22.04"]
        BUILD_MACOS["Build_packages<br/>selfhosted-macOS"]
        BUILD_ARM["Build_packages<br/>EC2 AArch64"]
    end
    
    subgraph "Package Building"
        MATURIN_X86["maturin-action<br/>x86_64 Linux"]
        MATURIN_ARM64["maturin-action<br/>aarch64 Linux"]
        MATURIN_MACOS_ARM["maturin-action<br/>aarch64-apple-darwin"]
        MATURIN_MACOS_X86["maturin-action<br/>x86_64-apple-darwin"]
    end
    
    subgraph "Verification"
        VERIFY_LINUX["Verify_Linux<br/>Python 3.10, 3.11"]
        VERIFY_ARM["Verify_ARM_ARCH<br/>macOS + Linux ARM"]
    end
    
    subgraph "Publishing"
        PUBLISH["Publish<br/>PyPI + S3"]
        UPDATE_INDEX["Update_pip_index<br/>S3 HTML Index"]
        GITHUB_RELEASE["GitHub Release<br/>Draft with artifacts"]
    end
    
    TAG --> START_RUNNER
    DISPATCH --> START_RUNNER
    SCHEDULE --> START_RUNNER
    
    START_RUNNER --> AWS_CONFIG
    AWS_CONFIG --> BUILD_UBUNTU
    AWS_CONFIG --> BUILD_MACOS
    AWS_CONFIG --> BUILD_ARM
    
    BUILD_UBUNTU --> MATURIN_X86
    BUILD_MACOS --> MATURIN_MACOS_ARM
    BUILD_MACOS --> MATURIN_MACOS_X86
    BUILD_ARM --> MATURIN_ARM64
    
    MATURIN_X86 --> VERIFY_LINUX
    MATURIN_ARM64 --> VERIFY_ARM
    MATURIN_MACOS_ARM --> VERIFY_ARM
    MATURIN_MACOS_X86 --> VERIFY_ARM
    
    VERIFY_LINUX --> PUBLISH
    VERIFY_ARM --> PUBLISH
    
    PUBLISH --> UPDATE_INDEX
    PUBLISH --> GITHUB_RELEASE
```

**Sources:** [.github/workflows/release.yml:11-397]()

### Version Management

The CI/CD pipeline handles two versioning strategies:

- **Release versions**: Extracted from `Cargo.toml` and applied to tagged releases
- **Development versions**: Generated using build numbers for nightly builds

Version configuration occurs through `sed` commands that modify both `Cargo.toml` and `python/pathway/internals/version.py`:

```bash
# Development version pattern
NEXT_PATCH_VERSION=$(echo "${PACKAGE_VERSION}" | awk -F. -v OFS=. '{$NF += 1 ; print}')
DEV_VERSION="\"${NEXT_PATCH_VERSION}-dev${BUILD_NUMBER}\""
```

**Sources:** [.github/workflows/release.yml:67-86]()

## Docker Deployment

### Official Docker Images

Pathway provides official Docker images through `pathwaycom/pathway:latest` that include the complete runtime environment.

#### Dockerfile Patterns

Two primary deployment patterns are supported:

**Application Container Pattern:**
```dockerfile
FROM pathwaycom/pathway:latest
WORKDIR /app
COPY requirements.txt ./
RUN pip install --no-cache-dir -r requirements.txt
COPY . .
CMD [ "python", "./your-script.py" ]
```

**Standard Python Image Pattern:**
```dockerfile
FROM --platform=linux/x86_64 python:3.10
RUN pip install -U pathway
COPY ./pathway-script.py pathway-script.py
CMD ["python", "-u", "pathway-script.py"]
```

#### Direct Script Execution

Single-file projects can be executed directly:
```bash
docker run -it --rm --name my-pathway-app -v "$PWD":/app pathwaycom/pathway:latest python my-pathway-app.py
```

**Sources:** [README.md:185-234]()

## Platform Support and Cross-compilation

### Multi-Platform Build Matrix

The build system supports four primary target platforms through specialized build configurations:

| Platform | Target | Container | Build Args |
|----------|--------|-----------|------------|
| Linux x86_64 | `manylinux2014_x86_64` | `quay.io/pypa/manylinux2014_x86_64:2025.03.23-1` | `--release --strip` |
| Linux AArch64 | `manylinux_2_28_aarch64` | `quay.io/pypa/manylinux_2_28_aarch64:2025.03.23-1` | `--release --strip` |
| macOS Apple Silicon | `aarch64-apple-darwin` | Native | `--release --strip --target aarch64-apple-darwin` |
| macOS Intel | `x86_64-apple-darwin` | Native | `--release --strip --target x86_64-apple-darwin` |

### Cross-compilation Configuration

macOS builds require specific environment variables:
```bash
MACOSX_DEPLOYMENT_TARGET: "10.15"
DEVELOPER_DIR: /Library/Developer/CommandLineTools
SDKROOT: /Library/Developer/CommandLineTools/SDKs/MacOSX.sdk
```

**Sources:** [.github/workflows/release.yml:88-134]()

## Configuration Management

### Environment Variables

Key configuration variables used in deployment:

| Variable | Purpose | Usage Context |
|----------|---------|---------------|
| `PATHWAY_LICENSE_KEY` | License validation | Runtime and testing |
| `PATHWAY_MONITORING_HTTP_PORT` | Monitoring dashboard port | Development (default: 20099) |
| `LLAMA_READER_PORT` | LLM integration port | Testing (default: 8799) |
| `PYTEST_ADDOPTS` | Test execution options | CI/CD testing |
| `PYTEST_XDIST_AUTO_NUM_WORKERS` | Parallel test workers | Platform-specific testing |

### Build Configuration

The build process references several configuration files:

- `Cargo.toml`: Core package version and Rust dependencies
- `python/pathway/internals/version.py`: Python package version
- `library_licenses/*`: Third-party license files

License files are automatically processed during builds:
```bash
for filename in library_licenses/*; do 
    cp "$filename" "LICENSE_$(basename "${filename}")"; 
done
```

**Sources:** [.github/workflows/release.yml:62-66](), [.github/workflows/package_test.yml:34-51]()

### Testing Configuration

The testing infrastructure uses `pytest` with distributed execution:

```bash
export PYTEST_ADDOPTS="--dist worksteal -n auto"
python -m pytest -v --confcutdir "${ENV_NAME}" --doctest-modules --pyargs pathway
```

Platform-specific worker limits apply:
- macOS: `PYTEST_XDIST_AUTO_NUM_WORKERS=2` (release) or `4` (package test)
- Linux: Auto-detection based on available cores

**Sources:** [.github/workflows/release.yml:198-257](), [.github/workflows/package_test.yml:115-119]()

## Kubernetes and Cloud Deployment

### Container Orchestration

Docker containers integrate with Kubernetes for production deployments. The framework supports:

- **Distributed computing**: Enterprise version with Kubernetes cluster deployment
- **External persistence**: Integration with cloud storage backends
- **Service mesh integration**: Through standard container networking

### Cloud Platform Integration

Pathway applications can be deployed on various cloud platforms:

- **Render**: Direct deployment service integration
- **AWS**: Through EC2, EKS, and S3 integration
- **Generic Kubernetes**: Any Kubernetes-compatible platform

**Sources:** [README.md:236-245]()

### Artifact Distribution

```mermaid
graph LR
    subgraph "Build Artifacts"
        WHEELS_X86["wheels/<br/>pathway-*-x86_64.whl"]
        WHEELS_ARM["wheels/<br/>pathway-*-aarch64.whl"]
        WHEELS_MACOS["wheels/<br/>pathway-*-arm64.whl"]
        CHANGELOG["CHANGELOG.md"]
    end
    
    subgraph "Distribution Channels"
        PYPI_PUBLISH["PyPI<br/>pypa/gh-action-pypi-publish"]
        S3_UPLOAD["S3 Bucket<br/>prewk/s3-cp-action"]
        GITHUB_RELEASE["GitHub Releases<br/>ncipollo/release-action"]
        PIP_INDEX["S3 PIP Index<br/>index.html generation"]
    end
    
    subgraph "Access Methods"
        PIP_INSTALL["pip install pathway"]
        DIRECT_DOWNLOAD["Direct wheel download"]
        GITHUB_DOWNLOAD["GitHub release assets"]
    end
    
    WHEELS_X86 --> PYPI_PUBLISH
    WHEELS_ARM --> PYPI_PUBLISH
    WHEELS_MACOS --> PYPI_PUBLISH
    
    WHEELS_X86 --> S3_UPLOAD
    WHEELS_ARM --> S3_UPLOAD
    WHEELS_MACOS --> S3_UPLOAD
    
    WHEELS_X86 --> GITHUB_RELEASE
    WHEELS_ARM --> GITHUB_RELEASE
    WHEELS_MACOS --> GITHUB_RELEASE
    CHANGELOG --> GITHUB_RELEASE
    
    S3_UPLOAD --> PIP_INDEX
    
    PYPI_PUBLISH --> PIP_INSTALL
    S3_UPLOAD --> DIRECT_DOWNLOAD
    GITHUB_RELEASE --> GITHUB_DOWNLOAD
```

**Sources:** [.github/workflows/release.yml:321-372]()