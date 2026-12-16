<!-- source: DeepWiki mcp.deepwiki.com · repo cocoindex-io/cocoindex · page 6 Built-in Processing Functions · fetched 2026-11-19 -->

# Built-in Processing Functions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/src/content/docs/advanced_topics/timeouts.mdx](docs/src/content/docs/advanced_topics/timeouts.mdx)
- [docs/src/content/docs/ops/litellm.mdx](docs/src/content/docs/ops/litellm.mdx)
- [docs/src/content/docs/ops/text.mdx](docs/src/content/docs/ops/text.mdx)
- [python/cocoindex/_internal/deadline.py](python/cocoindex/_internal/deadline.py)
- [python/cocoindex/ops/litellm.py](python/cocoindex/ops/litellm.py)
- [python/cocoindex/ops/sentence_transformers.py](python/cocoindex/ops/sentence_transformers.py)
- [python/tests/core/test_function_batching.py](python/tests/core/test_function_batching.py)
- [python/tests/ops/conftest.py](python/tests/ops/conftest.py)
- [python/tests/ops/test_embedder_refactor.py](python/tests/ops/test_embedder_refactor.py)
- [python/tests/ops/test_litellm_concurrency.py](python/tests/ops/test_litellm_concurrency.py)
- [python/tests/ops/test_litellm_retry_delegation.py](python/tests/ops/test_litellm_retry_delegation.py)
- [python/tests/ops/test_litellm_timeouts.py](python/tests/ops/test_litellm_timeouts.py)

</details>



## Purpose and Scope

Built-in processing functions are transformation operations implemented in the Rust engine or provided as optimized Python operations via the `@coco.fn` system. These functions are invoked through the CocoIndex dataflow pipeline to handle common tasks like text splitting, embedding generation, and entity resolution.

This page provides a high-level overview of the built-in function categories. For deep technical details, configuration parameters, and implementation specifics, refer to the child pages:

- **[Text Processing and Chunking](#6.1)**: Syntax-aware splitting, regex-based splitting, and language detection.
- **[Embedding Functions](#6.2)**: Local model support via `SentenceTransformer` and cloud API support via `LiteLLM`.
- **[Entity Resolution](#6.3)**: Deduplication and canonicalization of entities across datasets.

Sources: [python/cocoindex/ops/text.py:1-12](), [python/cocoindex/ops/sentence_transformers.py:1-5]()

## Function Architecture

CocoIndex functions bridge the gap between high-level Python definitions and high-performance execution. Functions are typically decorated with `@coco.fn` (or `as_async`), which enables features like automatic memoization (caching), batching for I/O efficiency, and specialized execution on GPUs.

### Natural Language Space to Code Entity Space

The following diagrams illustrate how high-level processing concepts map to specific code entities within the CocoIndex codebase.

**Processing Logic Mapping**
```mermaid
graph TD
    subgraph "Natural Language Concepts"
        Split["'Split this text by syntax'"]
        Embed["'Generate vectors for these chunks'"]
        Resolve["'Find duplicate entities'"]
    end

    subgraph "Code Entity Space (python/cocoindex/ops/)"
        RecursiveSplitter["[text.py] RecursiveSplitter"]
        STEmbedder["[sentence_transformers.py] SentenceTransformerEmbedder"]
        LiteLLMEmbedder["[litellm.py] LiteLLMEmbedder"]
        EntityResolution["[entity_resolution/] resolve_entities()"]
    end

    subgraph "Execution Layer (python/cocoindex/_internal/)"
        GPURunner["[runner.py] GPURunner"]
        BatchQueue["[core.py] BatchQueue"]
    end

    Split --> RecursiveSplitter
    Embed --> STEmbedder
    Embed --> LiteLLMEmbedder
    Resolve --> EntityResolution

    STEmbedder --> GPURunner
    LiteLLMEmbedder --> BatchQueue
```
Sources: [python/cocoindex/ops/text.py:121-145](), [python/cocoindex/ops/sentence_transformers.py:53-78](), [python/cocoindex/ops/litellm.py:170-194](), [python/cocoindex/_internal/runner.py:38-66]()

**Internal Resource and Chunking Flow**
```mermaid
graph LR
    subgraph "Data Structures"
        Chunk["[resources/chunk.py] Chunk"]
        TextPos["[resources/chunk.py] TextPosition"]
    end

    subgraph "Rust Implementation (rust/ops_text/)"
        RS_Chunk["[src/split/mod.rs] Chunk"]
        RS_Recursive["[src/split/recursive.rs] RecursiveChunker"]
    end

    subgraph "Python Interface"
        PY_Text["[ops/text.py] _convert_chunk"]
    end

    RS_Recursive --> RS_Chunk
    RS_Chunk -- "FFI/PyO3" --> PY_Text
    PY_Text --> Chunk
    Chunk --> TextPos
```
Sources: [rust/ops_text/src/split/mod.rs:16-25](), [rust/ops_text/src/split/recursive.rs:47-54](), [python/cocoindex/ops/text.py:194-200]()

## Built-in Categories

### 1. Text Processing and Chunking
CocoIndex provides robust utilities for breaking down large documents into manageable pieces while preserving semantic context.
- **`RecursiveSplitter`**: Uses tree-sitter parsers for syntax-aware splitting across 30+ programming languages and Markdown. [python/cocoindex/ops/text.py:121-153]()
- **`SeparatorSplitter`**: A regex-based splitter for custom delimiters with options to keep separators left or right. [python/cocoindex/ops/text.py:40-73]()
- **`detect_code_language`**: Utility to map file extensions to supported tree-sitter languages. [python/cocoindex/ops/text.py:20-38]()

For details, see [Text Processing and Chunking](#6.1).

### 2. Embedding Functions
Embedding functions transform text into high-dimensional vectors for semantic search.
- **Local Execution**: `SentenceTransformerEmbedder` allows running models locally with `runner=coco.GPU` support for high throughput and automatic OOM retries. [python/cocoindex/ops/sentence_transformers.py:122-165]()
- **Cloud APIs**: `LiteLLMEmbedder` provides a unified interface to 100+ providers with built-in transient error retries and batch splitting. [python/cocoindex/ops/litellm.py:147-167]()

For details, see [Embedding Functions](#6.2).

### 3. Entity Resolution
The `entity_resolution` module provides tools to link disparate mentions of the same real-world entity.
- **Similarity Search**: Uses FAISS-based indexing for fast candidate retrieval.
- **LLM Refinement**: Employs `LlmPairResolver` to handle complex disambiguation tasks where simple string matching fails.

For details, see [Entity Resolution](#6.3).

Sources: [python/cocoindex/ops/text.py:1-12](), [python/cocoindex/ops/sentence_transformers.py:1-10](), [python/cocoindex/ops/litellm.py:1-15]()

## Execution Characteristics

Built-in functions leverage the CocoIndex core engine to optimize performance:

| Feature | Description | Implementation |
| :--- | :--- | :--- |
| **Batching** | Concurrent calls are automatically grouped into a single execution to optimize GPU or API utilization. | `coco.fn.as_async(batching=True)` [python/tests/core/test_function_batching.py:35-42]() |
| **Memoization** | Results are cached based on input content and logic fingerprints to avoid redundant computation. | `coco.fn(memo=True)` [python/cocoindex/ops/sentence_transformers.py:167-171]() |
| **GPU Isolation** | GPU-heavy tasks can be isolated in separate processes or fractional allocations. | `GPURunner` via `coco.GPU` [python/cocoindex/ops/sentence_transformers.py:122-125]() |
| **Retry Logic** | Built-in handling for transient API failures or local OOM errors. | `_retry_litellm_call` [python/cocoindex/ops/litellm.py:93-109]() |

**Execution Flow Diagram**
```mermaid
sequenceDiagram
    participant User as "User Code"
    participant Fn as "@coco.fn Decorator"
    participant Runner as "[runner.py] Runner"
    participant Batch as "[core.py] BatchQueue"

    User->>Fn: Call embed("hello")
    Fn->>Runner: Check Cache / Request Execution
    Runner->>Batch: Enqueue Item
    Note over Batch: Accumulate concurrent calls
    Batch->>Runner: Execute Batch (e.g., on GPU)
    Runner-->>User: Return Future/Result
```
Sources: [python/cocoindex/ops/sentence_transformers.py:122-165](), [python/cocoindex/_internal/runner.py:38-66](), [python/tests/core/test_function_batching.py:108-152]()

## Summary Table

| Category | Main Class/Function | File Path |
| :--- | :--- | :--- |
| **Text** | `RecursiveSplitter` | [python/cocoindex/ops/text.py]() |
| **Text** | `SeparatorSplitter` | [python/cocoindex/ops/text.py]() |
| **Embedding** | `SentenceTransformerEmbedder` | [python/cocoindex/ops/sentence_transformers.py]() |
| **Embedding** | `LiteLLMEmbedder` | [python/cocoindex/ops/litellm.py]() |
| **Transcription**| `LiteLLMTranscriber` | [python/cocoindex/ops/litellm.py]() |
| **Resolution** | `resolve_entities` | `python/cocoindex/ops/entity_resolution/` |

Sources: [python/cocoindex/ops/text.py:6-11](), [python/cocoindex/ops/sentence_transformers.py:9-10](), [python/cocoindex/ops/litellm.py:10-14]()

---

