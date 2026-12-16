<!-- source: DeepWiki mcp.deepwiki.com · repo chroma-core/chroma · page 10 Embedding Functions · fetched 2026-11-19 -->

# Embedding Functions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [chromadb/api/collection_configuration.py](chromadb/api/collection_configuration.py)
- [chromadb/api/models/CollectionCommon.py](chromadb/api/models/CollectionCommon.py)
- [chromadb/base_types.py](chromadb/base_types.py)
- [chromadb/test/configurations/test_collection_configuration.py](chromadb/test/configurations/test_collection_configuration.py)
- [chromadb/test/ef/test_ef.py](chromadb/test/ef/test_ef.py)
- [chromadb/test/server/test_fastapi_security.py](chromadb/test/server/test_fastapi_security.py)
- [chromadb/test/utils/test_embedding_function_config_validation.py](chromadb/test/utils/test_embedding_function_config_validation.py)
- [chromadb/utils/embedding_functions/__init__.py](chromadb/utils/embedding_functions/__init__.py)
- [chromadb/utils/embedding_functions/bm25_embedding_function.py](chromadb/utils/embedding_functions/bm25_embedding_function.py)
- [chromadb/utils/embedding_functions/cohere_embedding_function.py](chromadb/utils/embedding_functions/cohere_embedding_function.py)
- [chromadb/utils/embedding_functions/config_validation.py](chromadb/utils/embedding_functions/config_validation.py)
- [chromadb/utils/embedding_functions/fastembed_sparse_embedding_function.py](chromadb/utils/embedding_functions/fastembed_sparse_embedding_function.py)
- [chromadb/utils/embedding_functions/google_embedding_function.py](chromadb/utils/embedding_functions/google_embedding_function.py)
- [chromadb/utils/embedding_functions/huggingface_embedding_function.py](chromadb/utils/embedding_functions/huggingface_embedding_function.py)
- [chromadb/utils/embedding_functions/huggingface_sparse_embedding_function.py](chromadb/utils/embedding_functions/huggingface_sparse_embedding_function.py)
- [chromadb/utils/embedding_functions/instructor_embedding_function.py](chromadb/utils/embedding_functions/instructor_embedding_function.py)
- [chromadb/utils/embedding_functions/jina_embedding_function.py](chromadb/utils/embedding_functions/jina_embedding_function.py)
- [chromadb/utils/embedding_functions/ollama_embedding_function.py](chromadb/utils/embedding_functions/ollama_embedding_function.py)
- [chromadb/utils/embedding_functions/onnx_mini_lm_l6_v2.py](chromadb/utils/embedding_functions/onnx_mini_lm_l6_v2.py)
- [chromadb/utils/embedding_functions/open_clip_embedding_function.py](chromadb/utils/embedding_functions/open_clip_embedding_function.py)
- [chromadb/utils/embedding_functions/openai_embedding_function.py](chromadb/utils/embedding_functions/openai_embedding_function.py)
- [chromadb/utils/embedding_functions/roboflow_embedding_function.py](chromadb/utils/embedding_functions/roboflow_embedding_function.py)
- [chromadb/utils/embedding_functions/sentence_transformer_embedding_function.py](chromadb/utils/embedding_functions/sentence_transformer_embedding_function.py)
- [chromadb/utils/embedding_functions/text2vec_embedding_function.py](chromadb/utils/embedding_functions/text2vec_embedding_function.py)
- [chromadb/utils/sparse_embedding_utils.py](chromadb/utils/sparse_embedding_utils.py)

</details>



Embedding functions are the core component responsible for transforming natural language (documents), images, or other data types into numerical vectors (embeddings). ChromaDB abstracts this process through the `EmbeddingFunction` protocol, allowing users to seamlessly integrate various providers or define custom logic.

### Embedding Function Architecture

The system distinguishes between **Dense** and **Sparse** embedding functions. Dense functions produce standard fixed-length vectors, while Sparse functions produce high-dimensional vectors where most values are zero, often used for traditional keyword-based search or hybrid retrieval.

#### Logic to Code Mapping
The following diagram bridges the high-level embedding concepts to their specific implementations in the `chromadb` codebase.

**Embedding Function Hierarchy**
```mermaid
graph TD
    subgraph "Python API Space"
        EF_PROTOCOL["EmbeddingFunction Protocol"]
        SEF_PROTOCOL["SparseEmbeddingFunction Protocol"]
    end

    subgraph "Core Implementation"
        EF_IMPL["chromadb.utils.embedding_functions"]
        REGISTRY["known_embedding_functions"]
        SPARSE_REGISTRY["sparse_known_embedding_functions"]
    end

    subgraph "Data Entities"
        DENSE_VEC["Vector (NDArray)"]
        SPARSE_VEC["SparseVector (indices, values)"]
    end

    EF_PROTOCOL --> EF_IMPL
    SEF_PROTOCOL --> EF_IMPL
    EF_IMPL --> REGISTRY
    EF_IMPL --> SPARSE_REGISTRY
    REGISTRY --> DENSE_VEC
    SPARSE_REGISTRY --> SPARSE_VEC
```
**Sources:** [chromadb/api/types.py:3-6](), [chromadb/utils/embedding_functions/__init__.py:147-185](), [chromadb/base_types.py:12-30]()

---

### Built-in Embedding Providers
ChromaDB includes a wide array of built-in integrations for popular embedding services and local models. These are managed via the `known_embedding_functions` registry [chromadb/utils/embedding_functions/__init__.py:147-177]().

*   **Cloud Providers**: OpenAI, Google (Gemini/Palm), Cohere, Mistral, VoyageAI, and Amazon Bedrock.
*   **Local Models**: ONNX (Default), SentenceTransformers, and Ollama.
*   **Multimodal**: OpenCLIP and Cohere (supporting both text and images).

For a complete list of supported providers and their configuration parameters, see **[Built-in Embedding Function Providers](#10.1)**.

**Sources:** [chromadb/utils/embedding_functions/__init__.py:11-100](), [chromadb/utils/embedding_functions/openai_embedding_function.py:9-22](), [chromadb/utils/embedding_functions/cohere_embedding_function.py:19-59]()

---

### Sparse and Hybrid Embeddings
In addition to dense vectors, Chroma supports sparse embeddings, which are represented by the `SparseVector` class containing parallel arrays of `indices` and `values` [chromadb/base_types.py:12-30](). These are typically generated by algorithms like BM25 or learned sparse models like SPLADE.

Sparse embeddings enable:
*   **Keyword-based search**: Using traditional information retrieval techniques.
*   **Hybrid search**: Combining dense semantic similarity with sparse keyword matching for improved accuracy.

For details on implementing and using sparse functions, see **[Sparse and Hybrid Embedding Functions](#10.2)**.

**Sources:** [chromadb/base_types.py:86-99](), [chromadb/utils/embedding_functions/__init__.py:179-185]()

---

### Configuration and Validation
Embedding functions are integrated into the `Collection` configuration. When a collection is created, the embedding function's name and its initialization parameters are serialized into JSON [chromadb/api/collection_configuration.py:122-181]().

**Validation Flow**
```mermaid
graph LR
    subgraph "Collection Setup"
        INIT["CollectionCommon.__init__"]
        VAL_EF["validate_embedding_function"]
    end

    subgraph "Persistence"
        TO_JSON["collection_configuration_to_json"]
        SAFE_VAL["validate_embedding_function_config_is_safe"]
    end

    INIT --> VAL_EF
    VAL_EF --> TO_JSON
    TO_JSON --> SAFE_VAL
```

*   **Protocol Validation**: `validate_embedding_function` ensures the provided object implements the `__call__` method correctly [chromadb/api/models/CollectionCommon.py:137-140]().
*   **Safety Checks**: `validate_embedding_function_config_is_safe` prevents the execution of unsafe code or unauthorized parameters during deserialization [chromadb/utils/embedding_functions/config_validation.py:7-9]().
*   **Schema Enforcement**: Providers like `OpenAIEmbeddingFunction` use JSON schemas to validate their input configurations [chromadb/utils/embedding_functions/openai_embedding_function.py:150-165]().

**Sources:** [chromadb/api/models/CollectionCommon.py:122-141](), [chromadb/api/collection_configuration.py:59-115](), [chromadb/utils/embedding_functions/config_validation.py:1-15]()

---

### Custom Embedding Functions
Users can define custom embedding functions by inheriting from `EmbeddingFunction` and implementing the `__call__` method. To enable persistence and reconstruction across client sessions, custom functions should be decorated with `@register_embedding_function` and implement `get_config()` and `build_from_config()` [chromadb/test/ef/test_ef.py:89-111]().

**Sources:** [chromadb/test/ef/test_ef.py:89-111](), [chromadb/test/configurations/test_collection_configuration.py:51-72]()

---

