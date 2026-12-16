<!-- source: DeepWiki mcp.deepwiki.com · repo neuml/txtai · page 13 Glossary · fetched 2026-11-19 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/agent/configuration.md](docs/agent/configuration.md)
- [docs/agent/index.md](docs/agent/index.md)
- [docs/examples.md](docs/examples.md)
- [docs/pipeline/llm/llm.md](docs/pipeline/llm/llm.md)
- [docs/pipeline/llm/rag.md](docs/pipeline/llm/rag.md)
- [docs/usecases.md](docs/usecases.md)
- [examples/79_RAG_is_more_than_Vector_Search.ipynb](examples/79_RAG_is_more_than_Vector_Search.ipynb)
- [examples/84_Agent_Tools.ipynb](examples/84_Agent_Tools.ipynb)
- [setup.py](setup.py)
- [src/python/txtai/agent/__init__.py](src/python/txtai/agent/__init__.py)
- [src/python/txtai/agent/base.py](src/python/txtai/agent/base.py)
- [src/python/txtai/agent/factory.py](src/python/txtai/agent/factory.py)
- [src/python/txtai/agent/tool/__init__.py](src/python/txtai/agent/tool/__init__.py)
- [src/python/txtai/agent/tool/embeddings.py](src/python/txtai/agent/tool/embeddings.py)
- [src/python/txtai/agent/tool/factory.py](src/python/txtai/agent/tool/factory.py)
- [src/python/txtai/agent/tool/function.py](src/python/txtai/agent/tool/function.py)
- [src/python/txtai/agent/tool/skill.py](src/python/txtai/agent/tool/skill.py)
- [src/python/txtai/ann/__init__.py](src/python/txtai/ann/__init__.py)
- [src/python/txtai/ann/base.py](src/python/txtai/ann/base.py)
- [src/python/txtai/database/base.py](src/python/txtai/database/base.py)
- [src/python/txtai/database/sql/__init__.py](src/python/txtai/database/sql/__init__.py)
- [src/python/txtai/database/sql/aggregate.py](src/python/txtai/database/sql/aggregate.py)
- [src/python/txtai/database/sql/base.py](src/python/txtai/database/sql/base.py)
- [src/python/txtai/database/sql/expression.py](src/python/txtai/database/sql/expression.py)
- [src/python/txtai/database/sql/token.py](src/python/txtai/database/sql/token.py)
- [src/python/txtai/database/sqlite.py](src/python/txtai/database/sqlite.py)
- [src/python/txtai/embeddings/base.py](src/python/txtai/embeddings/base.py)
- [src/python/txtai/models/pooling/base.py](src/python/txtai/models/pooling/base.py)
- [src/python/txtai/models/pooling/factory.py](src/python/txtai/models/pooling/factory.py)
- [src/python/txtai/models/pooling/late.py](src/python/txtai/models/pooling/late.py)
- [src/python/txtai/models/pooling/muvera.py](src/python/txtai/models/pooling/muvera.py)
- [src/python/txtai/pipeline/llm/__init__.py](src/python/txtai/pipeline/llm/__init__.py)
- [src/python/txtai/pipeline/llm/factory.py](src/python/txtai/pipeline/llm/factory.py)
- [src/python/txtai/pipeline/llm/opencode.py](src/python/txtai/pipeline/llm/opencode.py)
- [src/python/txtai/pipeline/text/lateencoder.py](src/python/txtai/pipeline/text/lateencoder.py)
- [src/python/txtai/scoring/base.py](src/python/txtai/scoring/base.py)
- [src/python/txtai/scoring/bm25.py](src/python/txtai/scoring/bm25.py)
- [src/python/txtai/scoring/factory.py](src/python/txtai/scoring/factory.py)
- [src/python/txtai/scoring/sif.py](src/python/txtai/scoring/sif.py)
- [src/python/txtai/vectors/dense/huggingface.py](src/python/txtai/vectors/dense/huggingface.py)
- [src/python/txtai/version.py](src/python/txtai/version.py)
- [src/python/txtai/workflow/__init__.py](src/python/txtai/workflow/__init__.py)
- [src/python/txtai/workflow/base.py](src/python/txtai/workflow/base.py)
- [src/python/txtai/workflow/task/__init__.py](src/python/txtai/workflow/task/__init__.py)
- [src/python/txtai/workflow/task/base.py](src/python/txtai/workflow/task/base.py)
- [src/python/txtai/workflow/task/image.py](src/python/txtai/workflow/task/image.py)
- [src/python/txtai/workflow/task/retrieve.py](src/python/txtai/workflow/task/retrieve.py)
- [src/python/txtai/workflow/task/service.py](src/python/txtai/workflow/task/service.py)
- [src/python/txtai/workflow/task/template.py](src/python/txtai/workflow/task/template.py)
- [test/python/testagent.py](test/python/testagent.py)
- [test/python/testdatabase/testsql.py](test/python/testdatabase/testsql.py)
- [test/python/testembeddings.py](test/python/testembeddings.py)
- [test/python/testmodels/__init__.py](test/python/testmodels/__init__.py)
- [test/python/testmodels/testmodels.py](test/python/testmodels/testmodels.py)
- [test/python/testmodels/testpooling.py](test/python/testmodels/testpooling.py)
- [test/python/testoptional.py](test/python/testoptional.py)
- [test/python/testpipeline/testllm/testopencode.py](test/python/testpipeline/testllm/testopencode.py)
- [test/python/testpipeline/testtext/testlabels.py](test/python/testpipeline/testtext/testlabels.py)
- [test/python/testworkflow.py](test/python/testworkflow.py)

</details>



This page provides a technical reference for codebase-specific terms, abbreviations, and domain concepts used throughout the txtai framework. It is designed to help onboarding engineers navigate the relationships between natural language concepts and their implementations in the code.

## Core Concepts

### Embeddings Database
The foundational component of txtai. Unlike a simple vector store, an embeddings database in txtai is a union of vector indexes, a relational database (content storage), and a graph network.
*   **Implementation**: Defined in the `Embeddings` class in [src/python/txtai/embeddings/base.py:22-27]().
*   **Data Flow**: The `index` method [src/python/txtai/embeddings/base.py:103-154]() coordinates the transformation of raw data into vectors via a `Transform` object, storage in the `database`, and the building of the `ann` (Approximate Nearest Neighbor) index.

### Pipeline
A modular unit of work that wraps a specific AI model or task (e.g., translation, transcription, LLM generation).
*   **Implementation**: Base logic is often derived from `HFPipeline` or `Pipeline`.
*   **Key Classes**: `LLM` [src/python/txtai/pipeline/llm/__init__.py](), `RAG` [docs/pipeline/llm/rag.md](), and `Transcription`.
*   **Factory**: Pipelines are typically instantiated via a factory pattern to handle different backends (e.g., `GenerationFactory` in [src/python/txtai/pipeline/llm/factory.py]()).

### Workflow
A system for chaining multiple pipelines and tasks into a processing graph. Workflows are generator-based to support streaming large datasets without memory exhaustion.
*   **Implementation**: `Workflow` class in [src/python/txtai/workflow/base.py:19-20]().
*   **Execution**: Tasks within a workflow are executed via the `__call__` method, which iterates through `Task` objects [src/python/txtai/workflow/base.py:76-100]().

### Agent
An autonomous system built on top of `smolagents` that uses LLMs to plan and execute tasks by calling tools (embeddings, pipelines, or workflows).
*   **Implementation**: `Agent` class in [src/python/txtai/agent/base.py:15-20]().
*   **Bridge**: Uses `PipelineModel` to allow txtai pipelines to act as LLM backends for the agent.

---

## Technical Terms & Jargon

| Term | Definition | Code Pointer |
| :--- | :--- | :--- |
| **ANN** | Approximate Nearest Neighbor. The backend used to search high-dimensional vectors. | [src/python/txtai/ann/base.py:1-10]() |
| **Content Storage** | The relational database (SQLite or DuckDB) that stores the actual document text and metadata. | [src/python/txtai/database/base.py:15-20]() |
| **Hybrid Search** | A search method combining dense vector similarity with sparse keyword scoring (e.g., BM25). | [test/python/testembeddings.py:206-215]() |
| **Subindex** | A nested embeddings index within a main index, used for sharding or multi-stage retrieval. | [src/python/txtai/embeddings/base.py:73-74]() |
| **Transform** | The process of converting input data (text, images, audio) into numerical vector representations. | [src/python/txtai/embeddings/base.py:117-123]() |
| **WAL Mode** | Write-Ahead Logging. A SQLite configuration used to improve concurrency for read/write operations. | [src/python/txtai/database/sqlite.py:21-22]() |

---

## Architecture Diagrams

### From Natural Language to Code Entities: The Embeddings Database
The following diagram bridges the conceptual "Search" request to the specific code classes that handle the data flow.

**Title: Search Execution Flow**
```mermaid
graph TD
    User["User Query (Natural Language)"] --> Embeddings["Embeddings.search()"]
    
    subgraph "src/python/txtai/embeddings/"
        Embeddings --> Query["search.Query"]
        Query --> Model["vectors.Vectors (Encoder)"]
    end
    
    subgraph "Vector Space Search"
        Model --> ANN["ann.ANN (Faiss/Hnswlib)"]
    end
    
    subgraph "Relational Content Space"
        ANN --> SQL["database.sql.SQL (Parser)"]
        SQL --> DB["database.sqlite.SQLite"]
    end
    
    DB --> Result["Final Result Set (Text + Score)"]
```
**Sources:** [src/python/txtai/embeddings/base.py:22-75](), [src/python/txtai/database/base.py:116-164](), [src/python/txtai/database/sqlite.py:11-24]().

---

### Agentic Orchestration
This diagram shows how the `Agent` entity interacts with the rest of the txtai ecosystem using the `smolagents` framework.

**Title: Agent Tool Integration**
```mermaid
graph LR
    subgraph "LLM Controller"
        Agent["agent.Agent"]
        PM["agent.PipelineModel"]
    end

    subgraph "Tools (src/python/txtai/agent/tool/)"
        Skill["tool.skill.Skill"]
        Func["tool.function.Function"]
        TFactory["tool.factory.ToolFactory"]
    end

    subgraph "Execution Layer"
        WF["workflow.Workflow"]
        EP["embeddings.Embeddings"]
    end

    Agent --> TFactory
    TFactory --> Skill
    TFactory --> Func
    Agent --> PM
    Skill --> WF
    Func --> EP
```
**Sources:** [src/python/txtai/agent/base.py:15-40](), [src/python/txtai/agent/tool/factory.py:1-15](), [src/python/txtai/agent/tool/skill.py:1-10]().

---

## Domain Concepts

### Scoring
Scoring refers to the calculation of relevance for documents. txtai supports traditional algorithms like BM25 and TF-IDF, which are implemented as `Scoring` instances.
*   **Implementation**: `Scoring` base class [src/python/txtai/scoring/base.py:6-9]().
*   **BM25**: Specifically handled in `BM25` class [src/python/txtai/scoring/bm25.py]().
*   **Integration**: Used during the `Embeddings.index` process if `issparse()` is true [src/python/txtai/embeddings/base.py:144-145]().

### SQL Translation
txtai allows querying the embeddings database using SQL. This involves a custom translation layer that maps standard SQL to the underlying storage and injects a `SIMILAR()` function for vector search.
*   **Implementation**: `SQL` parser in [src/python/txtai/database/sql/base.py]().
*   **SIMILAR() Function**: The `embed` method in the database layer handles injecting similarity results into the SQL `WHERE` clause [src/python/txtai/database/base.py:194-203]().

### Task Unpacking
In workflows, tasks can receive data in various formats (e.g., `(id, data, tags)` tuples). "Unpacking" refers to the logic that extracts the specific data field needed for a pipeline.
*   **Implementation**: Controlled by the `unpack` attribute in `Task` [src/python/txtai/workflow/task/base.py]().
*   **Usage**: See `testExtractWorkflow` in [test/python/testworkflow.py:201-216]().

---
**Sources:**
- [README.md:30-52]()
- [setup.py:30-125]()
- [src/python/txtai/embeddings/base.py:22-203]()
- [src/python/txtai/database/base.py:15-220]()
- [src/python/txtai/scoring/base.py:6-180]()
- [src/python/txtai/workflow/base.py:19-100]()
- [src/python/txtai/agent/base.py:15-40]()