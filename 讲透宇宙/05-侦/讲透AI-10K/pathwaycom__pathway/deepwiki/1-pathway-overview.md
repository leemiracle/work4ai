<!-- source: DeepWiki mcp.deepwiki.com · repo pathwaycom/pathway · page 1 Pathway Overview · fetched 2026-11-19 -->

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

