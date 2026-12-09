<!-- source: DeepWiki mcp.deepwiki.com · repo traceloop/openllmetry · page 6 Vector Database Instrumentations · fetched 2026-11-28 -->

# Vector Database Instrumentations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [packages/opentelemetry-instrumentation-anthropic/opentelemetry/instrumentation/anthropic/version.py](packages/opentelemetry-instrumentation-anthropic/opentelemetry/instrumentation/anthropic/version.py)
- [packages/opentelemetry-instrumentation-anthropic/pyproject.toml](packages/opentelemetry-instrumentation-anthropic/pyproject.toml)
- [packages/opentelemetry-instrumentation-bedrock/opentelemetry/instrumentation/bedrock/version.py](packages/opentelemetry-instrumentation-bedrock/opentelemetry/instrumentation/bedrock/version.py)
- [packages/opentelemetry-instrumentation-bedrock/pyproject.toml](packages/opentelemetry-instrumentation-bedrock/pyproject.toml)
- [packages/opentelemetry-instrumentation-chromadb/opentelemetry/instrumentation/chromadb/version.py](packages/opentelemetry-instrumentation-chromadb/opentelemetry/instrumentation/chromadb/version.py)
- [packages/opentelemetry-instrumentation-chromadb/pyproject.toml](packages/opentelemetry-instrumentation-chromadb/pyproject.toml)
- [packages/opentelemetry-instrumentation-cohere/opentelemetry/instrumentation/cohere/version.py](packages/opentelemetry-instrumentation-cohere/opentelemetry/instrumentation/cohere/version.py)
- [packages/opentelemetry-instrumentation-cohere/pyproject.toml](packages/opentelemetry-instrumentation-cohere/pyproject.toml)
- [packages/opentelemetry-instrumentation-haystack/opentelemetry/instrumentation/haystack/version.py](packages/opentelemetry-instrumentation-haystack/opentelemetry/instrumentation/haystack/version.py)
- [packages/opentelemetry-instrumentation-haystack/pyproject.toml](packages/opentelemetry-instrumentation-haystack/pyproject.toml)
- [packages/opentelemetry-instrumentation-langchain/pyproject.toml](packages/opentelemetry-instrumentation-langchain/pyproject.toml)
- [packages/opentelemetry-instrumentation-openai/pyproject.toml](packages/opentelemetry-instrumentation-openai/pyproject.toml)
- [packages/opentelemetry-instrumentation-pinecone/pyproject.toml](packages/opentelemetry-instrumentation-pinecone/pyproject.toml)
- [packages/opentelemetry-instrumentation-transformers/pyproject.toml](packages/opentelemetry-instrumentation-transformers/pyproject.toml)
- [packages/opentelemetry-instrumentation-vertexai/pyproject.toml](packages/opentelemetry-instrumentation-vertexai/pyproject.toml)
- [packages/opentelemetry-instrumentation-weaviate/pyproject.toml](packages/opentelemetry-instrumentation-weaviate/pyproject.toml)
- [packages/traceloop-sdk/pyproject.toml](packages/traceloop-sdk/pyproject.toml)

</details>



## Purpose and Scope

This document provides technical details about the vector database instrumentations included in OpenLLMetry. Vector database instrumentations enable tracing and monitoring of operations between LLM applications and vector databases, providing critical observability into retrieval, storage, and querying of vector embeddings. For information about other types of instrumentations such as LLM provider instrumentations, see [LLM Provider Instrumentations](#4).

## Supported Vector Databases

OpenLLMetry provides instrumentation for the following vector databases:

| Vector Database | Package                                   |
|-----------------|-------------------------------------------|
| Pinecone        | `opentelemetry-instrumentation-pinecone`  |
| ChromaDB        | `opentelemetry-instrumentation-chromadb`  |
| Weaviate        | `opentelemetry-instrumentation-weaviate`  |
| Qdrant          | `opentelemetry-instrumentation-qdrant`    |
| LanceDB         | `opentelemetry-instrumentation-lancedb`   |
| Milvus          | `opentelemetry-instrumentation-milvus`    |
| Marqo           | `opentelemetry-instrumentation-marqo`     |

Sources: [packages/traceloop-sdk/pyproject.toml:45-53](), [packages/traceloop-sdk/pyproject.toml:60-62]()

## Architecture

Vector database instrumentations in OpenLLMetry follow the OpenTelemetry instrumentation pattern. Each instrumentation intercepts client library calls, adds telemetry data, and exports it through the OpenTelemetry pipeline.

### Vector Database Instrumentation Architecture

```mermaid
graph TD
    subgraph "Application Code"
        AppCode["User Application"]
    end
    
    subgraph "Vector DB Client Libraries"
        PineconeClient["Pinecone Client"]
        ChromaClient["ChromaDB Client"]
        WeaviateClient["Weaviate Client"]
        OtherClients["Other VDB Clients"]
    end
    
    subgraph "OpenLLMetry Vector DB Instrumentors"
        PineconeInstr["PineconeInstrumentor"]
        ChromaInstr["ChromaInstrumentor"]
        WeaviateInstr["WeaviateInstrumentor"]
        OtherInstr["Other Instrumentors"]
    end
    
    subgraph "OpenTelemetry Core"
        OTelAPI["OpenTelemetry API"]
        OTelSDK["OpenTelemetry SDK"]
        Exporters["OTLP Exporters"]
    end
    
    AppCode -->|"Uses"| PineconeClient & ChromaClient & WeaviateClient & OtherClients
    
    PineconeClient <-->|"Intercepted by"| PineconeInstr
    ChromaClient <-->|"Intercepted by"| ChromaInstr
    WeaviateClient <-->|"Intercepted by"| WeaviateInstr
    OtherClients <-->|"Intercepted by"| OtherInstr
    
    PineconeInstr & ChromaInstr & WeaviateInstr & OtherInstr -->|"Creates spans via"| OTelAPI
    OTelAPI -->|"Processed by"| OTelSDK
    OTelSDK -->|"Exported through"| Exporters
    Exporters -->|"Sent to"| ObsBackends["Observability Backends"]
```

Sources: [packages/opentelemetry-instrumentation-pinecone/pyproject.toml](), [packages/opentelemetry-instrumentation-chromadb/pyproject.toml]()

## Implementation Structure

Vector database instrumentations follow a common implementation pattern in the OpenLLMetry codebase:

### Instrumentation Implementation Pattern

```mermaid
classDiagram
    class BaseInstrumentor {
        +instrument(config)
        +uninstrument()
    }
    
    class VectorDBInstrumentor {
        -_instruments: List
        -_tracer: Tracer
        +_instrument(vector_db_module)
        +instrument(config)
        +uninstrument()
    }
    
    class WrappedClient {
        -_wrapped_client
        -_tracer: Tracer
        +__call__(*args, **kwargs)
        +__getattr__(name)
    }
    
    BaseInstrumentor <|-- VectorDBInstrumentor
    VectorDBInstrumentor ..> WrappedClient : creates
```

Sources: [packages/opentelemetry-instrumentation-pinecone/pyproject.toml:9-56](), [packages/opentelemetry-instrumentation-chromadb/pyproject.toml:9-53]()

## Instrumentation Registration

Each vector database instrumentation registers itself with the OpenTelemetry instrumentation system through entry points defined in its `pyproject.toml` file:

```toml
[tool.poetry.plugins."opentelemetry_instrumentor"]
pinecone_client = "opentelemetry.instrumentation.pinecone:PineconeInstrumentor"
```

Sources: [packages/opentelemetry-instrumentation-pinecone/pyproject.toml:55-56]()

```toml
[tool.poetry.plugins."opentelemetry_instrumentor"]
chromadb = "opentelemetry.instrumentation.chromadb:ChromaInstrumentor"
```

Sources: [packages/opentelemetry-instrumentation-chromadb/pyproject.toml:51-52]()

## Common Telemetry Collection Pattern

When vector database operations are executed, the instrumentations capture key telemetry data:

### Vector Database Operation Telemetry Flow

```mermaid
sequenceDiagram
    participant App as "User Application"
    participant VectorDB as "Vector DB Client"
    participant Instr as "VDB Instrumentor"
    participant OTel as "OpenTelemetry API"
    
    App->>VectorDB: Make API call (query, upsert, etc.)
    VectorDB->>Instr: Intercepted by instrumentor wrapper
    Instr->>OTel: Start span
    
    Note over Instr: Capture operation details
    Note over Instr: Add attributes (DB type, operation, dimensions, etc.)
    
    Instr->>VectorDB: Forward call to original method
    VectorDB-->>Instr: Return results
    
    alt Success
        Instr->>OTel: Add success attributes
    else Error
        Instr->>OTel: Record exception
    end
    
    Instr->>OTel: End span
    Instr-->>App: Return results
```

Sources: [packages/opentelemetry-instrumentation-pinecone/pyproject.toml](), [packages/opentelemetry-instrumentation-chromadb/pyproject.toml]()

## Instrumentation Details

### Pinecone Instrumentation

The `PineconeInstrumentor` captures operations on the Pinecone client, including:

- Index initialization
- Vector operations (upsert, update, delete)
- Query operations
- Index management

Typical span attributes include:
- `db.system`: "pinecone"
- `db.operation`: Operation type (e.g., "query", "upsert")
- `db.name`: Index name
- `vector_db.num_dimensions`: Vector dimensionality
- `vector_db.num_vectors`: Number of vectors in operation
- `vector_db.top_k`: Results requested in query

Sources: [packages/opentelemetry-instrumentation-pinecone/pyproject.toml:10-56]()

### ChromaDB Instrumentation

The `ChromaInstrumentor` captures operations on the ChromaDB client, including:

- Client initialization
- Collection operations
- Embedding operations (add, get, update, delete)
- Query operations

Typical span attributes include:
- `db.system`: "chromadb"
- `db.operation`: Operation type
- `db.collection`: Collection name
- Vector database-specific attributes

Sources: [packages/opentelemetry-instrumentation-chromadb/pyproject.toml:10-53]()

## Usage

### Basic Usage

To use vector database instrumentation, you need to:

1. Install the appropriate instrumentation package:

```bash
pip install opentelemetry-instrumentation-pinecone  # Example for Pinecone
```

2. Initialize the instrumentation in your application:

```python
from opentelemetry.instrumentation.pinecone import PineconeInstrumentor

# Initialize the instrumentation
PineconeInstrumentor().instrument()

# Use the vector database as normal
import pinecone
pinecone.init(api_key="your-api-key", environment="your-environment")
```

### Integration with LLM Applications

Vector database instrumentations are particularly valuable in Retrieval-Augmented Generation (RAG) applications, where they can be combined with LLM instrumentations to trace the complete flow from text input to embedding generation to vector operations and back.

### RAG Workflow with Instrumentation

```mermaid
sequenceDiagram
    participant App as "RAG Application"
    participant LLM as "LLM Service"
    participant VectorDB as "Vector Database"
    
    Note over App,VectorDB: Instrumentation active across all components
    
    App->>LLM: Generate embeddings for query
    LLM-->>App: Return embeddings
    
    App->>VectorDB: Query for similar vectors
    VectorDB-->>App: Return relevant documents
    
    App->>LLM: Generate response with retrieved context
    LLM-->>App: Return generated response
```

Sources: [packages/opentelemetry-instrumentation-langchain/pyproject.toml:48-50]()

## Example: RAG Application with OpenLLMetry

This example demonstrates instrumenting both OpenAI (for LLM operations) and Pinecone (for vector operations) in a RAG application:

```python
# Initialize OpenLLMetry
from traceloop.sdk import Traceloop
Traceloop.init(app_name="rag-app")

# Both OpenAI and Pinecone instrumentation are automatically enabled

# RAG application code
import openai
import pinecone

# Initialize Pinecone
pinecone.init(api_key="your-api-key", environment="your-environment")
index = pinecone.Index("your-index")

# Generate embedding for the query
embedding_response = openai.Embedding.create(
    input="How do vector databases work?",
    model="text-embedding-ada-002"
)
query_embedding = embedding_response.data[0].embedding

# Query Pinecone for similar documents
results = index.query(
    vector=query_embedding,
    top_k=3,
    include_metadata=True
)

# Generate response with retrieved context
context = " ".join([match.metadata.get("text", "") for match in results.matches])
completion = openai.ChatCompletion.create(
    model="gpt-3.5-turbo",
    messages=[
        {"role": "system", "content": "You are a helpful assistant."},
        {"role": "user", "content": f"Context: {context}\n\nQuestion: How do vector databases work?"}
    ]
)
```

In this example, OpenLLMetry will create spans for:
1. The embedding generation operation
2. The vector database query operation
3. The chat completion operation

These operations will be connected in a single trace, providing end-to-end observability of the RAG workflow.

Sources: [packages/traceloop-sdk/pyproject.toml:38-60]()

## Dependencies

Vector database instrumentations depend on:

- `opentelemetry-api`: The core OpenTelemetry API
- `opentelemetry-instrumentation`: Base instrumentation utilities
- `opentelemetry-semantic-conventions`: Standard naming conventions
- `opentelemetry-semantic-conventions-ai`: AI-specific semantic conventions

Sources: [packages/opentelemetry-instrumentation-pinecone/pyproject.toml:25-30](), [packages/opentelemetry-instrumentation-chromadb/pyproject.toml:25-30]()

---

