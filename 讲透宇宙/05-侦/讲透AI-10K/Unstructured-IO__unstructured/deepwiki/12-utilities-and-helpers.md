<!-- source: DeepWiki mcp.deepwiki.com · repo Unstructured-IO/unstructured · page 12 Utilities and Helpers · fetched 2026-11-19 -->

# Utilities and Helpers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [test_unstructured/embed/test_openai.py](test_unstructured/embed/test_openai.py)
- [test_unstructured/embed/test_voyageai.py](test_unstructured/embed/test_voyageai.py)
- [test_unstructured/staging/test_datasaur.py](test_unstructured/staging/test_datasaur.py)
- [test_unstructured/test_utils.py](test_unstructured/test_utils.py)
- [test_unstructured_ingest/src/local-embed-octoai.sh](test_unstructured_ingest/src/local-embed-octoai.sh)
- [test_unstructured_ingest/src/local-embed-vertexai.sh](test_unstructured_ingest/src/local-embed-vertexai.sh)
- [test_unstructured_ingest/src/local-embed-voyageai.sh](test_unstructured_ingest/src/local-embed-voyageai.sh)
- [unstructured/embed/__init__.py](unstructured/embed/__init__.py)
- [unstructured/embed/bedrock.py](unstructured/embed/bedrock.py)
- [unstructured/embed/huggingface.py](unstructured/embed/huggingface.py)
- [unstructured/embed/interfaces.py](unstructured/embed/interfaces.py)
- [unstructured/embed/octoai.py](unstructured/embed/octoai.py)
- [unstructured/embed/openai.py](unstructured/embed/openai.py)
- [unstructured/embed/vertexai.py](unstructured/embed/vertexai.py)
- [unstructured/embed/voyageai.py](unstructured/embed/voyageai.py)
- [unstructured/staging/datasaur.py](unstructured/staging/datasaur.py)
- [unstructured/utils.py](unstructured/utils.py)

</details>



## Purpose and Scope

This document covers the general-purpose utility functions and helper classes provided by the `unstructured` library. These utilities support core partitioning operations across all document types, providing reusable functionality for spatial analysis, data extraction, file handling, embedding generation, and text processing.

For information about bounding box operations and spatial analysis, see [Bounding Box Analysis](#12.1). For details on regular expression patterns and data extraction functions, see [Data Extraction Patterns](#12.2).

## Utility Categories

The utilities in the codebase are organized into several functional categories:

| Category | Primary Modules | Purpose |
|----------|----------------|---------|
| **Spatial Analysis** | `unstructured.utils` | Bounding box operations, overlap detection, coordinate validation. |
| **Data Extraction** | `unstructured.cleaners.extract`, `unstructured.nlp.patterns` | Pattern-based extraction of structured data (emails, IPs, phone numbers). |
| **File Operations** | `unstructured.utils` | JSONL serialization, thread-safe file handling, temp file detection. |
| **Dependency Management** | `unstructured.utils` | Runtime dependency checking with `@requires_dependencies` decorator. |
| **Embedding Encoders** | `unstructured.embed.*` | Interfaces and implementations for OpenAI, HuggingFace, Bedrock, VertexAI, and VoyageAI. |
| **Staging Adapters** | `unstructured.staging.*` | Format conversion for downstream tools like Datasaur. |
| **Functional Utilities** | `unstructured.utils` | Lazy property evaluation, iterable helpers (`first`, `only`). |

## Integration with Core Systems

The following diagram illustrates how various utility modules interact with the partitioning and embedding entry points.

### System Utility Architecture
```mermaid
graph TB
    subgraph "Partitioning & Embedding"
        PDF["partition_pdf"]
        Embed["BaseEmbeddingEncoder"]
        Stage["stage_for_datasaur"]
    end
    
    subgraph "unstructured.utils"
        BBox["Bounding Box Functions<br/>Box TypeAlias<br/>calculate_overlap_percentage"]
        Text["Text Analysis<br/>ngrams<br/>calculate_shared_ngram_percentage"]
        File["File Utilities<br/>save_as_jsonl<br/>FileHandler<br/>is_temp_file_path"]
        Deps["requires_dependencies<br/>decorator"]
        Iter["Iterable Helpers<br/>first<br/>only"]
    end
    
    subgraph "unstructured.embed"
        OpenAI["OpenAIEmbeddingEncoder"]
        HF["HuggingFaceEmbeddingEncoder"]
        Voyage["VoyageAIEmbeddingEncoder"]
    end
    
    PDF --> BBox
    PDF --> Text
    PDF --> Deps
    PDF --> File
    
    Embed --> OpenAI
    Embed --> HF
    Embed --> Voyage
    
    OpenAI --> Deps
    HF --> Deps
    Voyage --> Deps
    
    Stage --> Text
```

**Sources:** [unstructured/utils.py:1-218](), [unstructured/embed/interfaces.py:15-40](), [unstructured/staging/datasaur.py:6-24]()

## Type Definitions and Coordinates

The utilities module defines foundational type aliases for spatial coordinates used throughout the codebase:

```python
# From unstructured/utils.py
Box: TypeAlias = Tuple[float, float, float, float]  # [x_bl, y_bl, x_tr, y_tr]
Point: TypeAlias = Tuple[float, float]
Points: TypeAlias = Tuple[Point, ...]
```

These types represent bounding boxes in a bottom-left/top-right format [unstructured/utils.py:36-39](). The consistent use of these type aliases ensures proper coordinate handling across all document processors.

**Sources:** [unstructured/utils.py:36-39]()

## Dependency Management

The `@requires_dependencies` decorator [unstructured/utils.py:80-117]() provides runtime validation of optional dependencies, enabling graceful degradation when document-specific dependencies (like `langchain_openai` or `voyageai`) are not installed.

### Dependency Resolution Flow
```mermaid
graph LR
    subgraph "Decorator Application"
        Func["@requires_dependencies<br/>extras='openai'"]
        Wrapper["wrapper / wrapper_async"]
        Check["dependency_exists<br/>cached with lru_cache"]
        Import["importlib.import_module"]
    end
    
    Func --> Wrapper
    Wrapper --> Check
    Check --> Import
    
    Import -->|Success| Execute["Execute function"]
    Import -->|ImportError| Raise["Raise ImportError<br/>with pip install instructions"]
```

This decorator is used extensively to protect embedding encoders [unstructured/embed/openai.py:21-21]() and format-specific partitioners.

**Sources:** [unstructured/utils.py:80-128](), [test_unstructured/test_utils.py:46-90]()

## Embedding Encoders

The `unstructured.embed` sub-package provides a standardized interface for generating vector embeddings from document elements. All encoders inherit from `BaseEmbeddingEncoder` [unstructured/embed/interfaces.py:15-15]().

### Supported Providers
*   **OpenAI**: Uses `langchain_openai` to access models like `text-embedding-ada-002` [unstructured/embed/openai.py:17-30]().
*   **HuggingFace**: Local execution using `sentence-transformers` via `langchain_huggingface` [unstructured/embed/huggingface.py:17-32]().
*   **VoyageAI**: Features automatic batching based on token limits [unstructured/embed/voyageai.py:88-129]() and support for contextualized models [unstructured/embed/voyageai.py:144-160]().
*   **Bedrock & VertexAI**: Cloud-native embedding services from AWS and GCP [unstructured/embed/bedrock.py:17-39](), [unstructured/embed/vertexai.py:20-40]().

**Sources:** [unstructured/embed/interfaces.py:1-40](), [unstructured/embed/__init__.py:11-19]()

## File and Serialization Operations

### JSONL Serialization
The utilities provide efficient JSONL (JSON Lines) serialization for element collections, commonly used for exporting results [unstructured/utils.py:70-78]().

### Temporary File Detection
`is_temp_file_path()` [unstructured/utils.py:61-67]() determines if a path resides in the system's temporary directory, which is critical for internal cleanup logic.

### Telemetry
The library includes a lightweight telemetry ping [unstructured/utils.py:181-211]() that can be opted into via `UNSTRUCTURED_TELEMETRY_ENABLED=true` [unstructured/utils.py:173-179]().

**Sources:** [unstructured/utils.py:61-211](), [test_unstructured/test_utils.py:34-43]()

## Staging Adapters

Staging utilities convert `unstructured` elements into formats required by external labeling or storage tools. For example, `stage_for_datasaur` [unstructured/staging/datasaur.py:6-24]() maps elements and optional entities into the specific dictionary structure expected by the Datasaur platform.

**Sources:** [unstructured/staging/datasaur.py:1-36]()

---

