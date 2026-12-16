<!-- source: DeepWiki mcp.deepwiki.com · repo FlagOpen/FlagEmbedding · page 3 Reranker Models · fetched 2026-11-19 -->

# Reranker Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [FlagEmbedding/abc/inference/AbsEmbedder.py](FlagEmbedding/abc/inference/AbsEmbedder.py)
- [FlagEmbedding/abc/inference/AbsReranker.py](FlagEmbedding/abc/inference/AbsReranker.py)
- [FlagEmbedding/inference/__init__.py](FlagEmbedding/inference/__init__.py)
- [FlagEmbedding/inference/auto_embedder.py](FlagEmbedding/inference/auto_embedder.py)
- [FlagEmbedding/inference/auto_reranker.py](FlagEmbedding/inference/auto_reranker.py)
- [FlagEmbedding/inference/embedder/__init__.py](FlagEmbedding/inference/embedder/__init__.py)
- [FlagEmbedding/inference/embedder/decoder_only/__init__.py](FlagEmbedding/inference/embedder/decoder_only/__init__.py)
- [FlagEmbedding/inference/embedder/decoder_only/base.py](FlagEmbedding/inference/embedder/decoder_only/base.py)
- [FlagEmbedding/inference/embedder/decoder_only/icl.py](FlagEmbedding/inference/embedder/decoder_only/icl.py)
- [FlagEmbedding/inference/embedder/decoder_only/pseudo_moe.py](FlagEmbedding/inference/embedder/decoder_only/pseudo_moe.py)
- [FlagEmbedding/inference/embedder/encoder_only/__init__.py](FlagEmbedding/inference/embedder/encoder_only/__init__.py)
- [FlagEmbedding/inference/embedder/encoder_only/base.py](FlagEmbedding/inference/embedder/encoder_only/base.py)
- [FlagEmbedding/inference/embedder/encoder_only/m3.py](FlagEmbedding/inference/embedder/encoder_only/m3.py)
- [FlagEmbedding/inference/embedder/model_mapping.py](FlagEmbedding/inference/embedder/model_mapping.py)
- [FlagEmbedding/inference/reranker/__init__.py](FlagEmbedding/inference/reranker/__init__.py)
- [FlagEmbedding/inference/reranker/decoder_only/base.py](FlagEmbedding/inference/reranker/decoder_only/base.py)
- [FlagEmbedding/inference/reranker/decoder_only/layerwise.py](FlagEmbedding/inference/reranker/decoder_only/layerwise.py)
- [FlagEmbedding/inference/reranker/decoder_only/lightweight.py](FlagEmbedding/inference/reranker/decoder_only/lightweight.py)
- [FlagEmbedding/inference/reranker/encoder_only/base.py](FlagEmbedding/inference/reranker/encoder_only/base.py)
- [FlagEmbedding/inference/reranker/model_mapping.py](FlagEmbedding/inference/reranker/model_mapping.py)

</details>



This document provides an overview of reranker models in the FlagEmbedding toolkit, explaining their purpose, architecture, and integration into retrieval pipelines. Rerankers are used to score query-document pairs for relevance, typically after an initial retrieval stage. Unlike embedders which generate vector representations, rerankers directly compute relevance scores between query-document pairs. For information about embedder models, see [Embedder Models](#2).

## Purpose and Architecture

Rerankers serve as a crucial component in a retrieval pipeline, particularly in Retrieval-Augmented Generation (RAG) systems. They refine the initial set of retrieved documents to improve the relevance of candidates passed to downstream processes like large language models. Rerankers achieve higher accuracy than embedding models but at a higher computational cost, making them ideal for re-scoring a limited set of candidate documents.

### Retrieval Pipeline Integration

The following diagram shows how the reranker component fits into a standard RAG pipeline, bridging the natural language query to the final generated response.

Title: Reranker in RAG Pipeline
```mermaid
flowchart LR
    subgraph "Natural Language Space"
        Query["Query Text"]
        Answer["Generated Answer"]
    end

    subgraph "Code Entity Space"
        [AbsEmbedder] -- "initial_retrieval" --> [TopK_Docs]
        [TopK_Docs] --> [AbsReranker]
        [AbsReranker] -- "compute_score" --> [Ranked_Docs]
    end
    
    Query --> [AbsEmbedder]
    [Ranked_Docs] --> [LLM_Generator]
    [LLM_Generator] --> Answer

    style [AbsReranker] fill:#f96,stroke:#333,stroke-width:2px
```

### Class Hierarchy

The reranker architecture is built on the core abstraction `AbsReranker` [FlagEmbedding/abc/inference/AbsReranker.py:23-45](), which defines the interface for all reranker implementations. Concrete classes implement `compute_score_single_gpu` [FlagEmbedding/inference/reranker/encoder_only/base.py:78-87]() to handle model-specific logic.

Title: Reranker Class Architecture
```mermaid
classDiagram
    class AbsReranker {
        <<abstract>>
        +compute_score()
        +compute_score_single_gpu()*
        +get_detailed_inputs()
    }
    
    class BaseReranker {
        +tokenizer: AutoTokenizer
        +model: AutoModelForSequenceClassification
        +compute_score_single_gpu()
    }
    
    class BaseLLMReranker {
        +tokenizer: AutoTokenizer
        +model: AutoModelForCausalLM
        +compute_score_single_gpu()
    }
    
    class LayerWiseLLMReranker {
        +cutoff_layers: List[int]
        +compute_score_single_gpu()
    }
    
    class LightweightLLMReranker {
        +compress_ratio: int
        +compress_layers: List[int]
        +compute_score_single_gpu()
    }
    
    AbsReranker <|-- BaseReranker
    AbsReranker <|-- BaseLLMReranker
    BaseLLMReranker <|-- LayerWiseLLMReranker
    BaseLLMReranker <|-- LightweightLLMReranker
```

Sources: [FlagEmbedding/abc/inference/AbsReranker.py:23-141](), [FlagEmbedding/inference/reranker/encoder_only/base.py:14-51](), [FlagEmbedding/inference/reranker/decoder_only/base.py:171-205](), [FlagEmbedding/inference/reranker/decoder_only/layerwise.py:38-102](), [FlagEmbedding/inference/reranker/decoder_only/lightweight.py:90-145]()

## Types of Reranker Models

FlagEmbedding includes several types of reranker models designed for different use cases and performance requirements:

### Base Rerankers
Base rerankers utilize encoder-only transformer architectures. They process query and passage inputs through a cross-encoder architecture, typically using `AutoModelForSequenceClassification` [FlagEmbedding/inference/reranker/encoder_only/base.py:71-75](). These models output a single logit which is often passed through a `sigmoid` function [FlagEmbedding/inference/reranker/encoder_only/base.py:10-11]() to obtain a relevance score.
For details, see [Base Rerankers](#3.1).

### LLM Rerankers
LLM rerankers are built on decoder-only language model architectures. Instead of a classification head, they use a prompt-based approach, often asking the model to predict "Yes" or "No" [FlagEmbedding/inference/reranker/decoder_only/base.py:69-70](). They utilize `last_logit_pool` [FlagEmbedding/inference/reranker/decoder_only/base.py:15-32]() to extract the relevant prediction from the sequence.
For details, see [LLM Rerankers](#3.2).

### Specialized Rerankers
Specialized variants optimize for different deployment constraints:
- **Layerwise Rerankers**: Allow selecting specific `cutoff_layers` [FlagEmbedding/inference/reranker/decoder_only/layerwise.py:104]() for inference, providing a flexible speed-accuracy tradeoff.
- **Lightweight Rerankers**: Implement token compression via `compress_ratio` [FlagEmbedding/inference/reranker/decoder_only/lightweight.py:113-114]() and specific `compress_layers` [FlagEmbedding/inference/reranker/decoder_only/lightweight.py:112]() to reduce computational overhead.
For details, see [Specialized Rerankers](#3.3).

| Model Category | Base Class | Architecture | Key Parameters |
| :--- | :--- | :--- | :--- |
| **Encoder-Only** | `BaseReranker` | Cross-Encoder | `normalize`, `use_fp16` |
| **Decoder-Only** | `BaseLLMReranker` | Generative (Yes/No) | `prompt`, `peft_path` |
| **Layerwise** | `LayerWiseLLMReranker` | Decoder-Only | `cutoff_layers` |
| **Lightweight** | `LightweightLLMReranker` | Decoder-Only | `compress_ratio`, `compress_layers` |

Sources: [FlagEmbedding/inference/reranker/encoder_only/base.py:14-33](), [FlagEmbedding/inference/reranker/decoder_only/base.py:171-205](), [FlagEmbedding/inference/reranker/decoder_only/layerwise.py:38-88](), [FlagEmbedding/inference/reranker/decoder_only/lightweight.py:90-145]()

## Inference and Usage

Rerankers can be instantiated through the `FlagAutoReranker` factory class (defined in `FlagEmbedding/inference/auto_reranker.py`), which maps model names to their corresponding classes.

### Scoring Mechanism
All rerankers implement the `compute_score` method inherited from `AbsReranker`. This method processes input `sentence_pairs` [FlagEmbedding/abc/inference/AbsReranker.py:157-165]() and returns a list of floating-point relevance scores. For LLM-based models, this involves complex prompt formatting including instructions and separators [FlagEmbedding/inference/reranker/decoder_only/base.py:69-84]().

### Configuration
Key configuration parameters shared across most rerankers include:
- `query_max_length`: Maximum tokens for the query [FlagEmbedding/abc/inference/AbsReranker.py:58]().
- `max_length`: Total maximum sequence length [FlagEmbedding/abc/inference/AbsReranker.py:59]().
- `devices`: Target inference hardware (CPU, CUDA, NPU, MUSA, MPS) [FlagEmbedding/abc/inference/AbsReranker.py:99-141]().

For detailed usage examples and API documentation, see [Reranker Inference](#4.2) and [Auto Model Loading](#4.3).

Sources: [FlagEmbedding/abc/inference/AbsReranker.py:47-84](), [FlagEmbedding/inference/reranker/decoder_only/base.py:35-120](), [FlagEmbedding/inference/auto_reranker.py:13-20]()

## Fine-tuning and Adaptation

Rerankers can be fine-tuned using the `FlagEmbedding.finetune.reranker` module. The process typically involves:
1. **Data Preparation**: Formatting data into JSONL with queries, positive passages, and negative passages.
2. **Hard Negative Mining**: Using utilities like `hn_mine.py` to find challenging examples.
3. **Training**: Using `Trainer` with specific loss functions suitable for cross-encoders or Yes/No classification.

For more information on the fine-tuning pipeline, see [Reranker Fine-tuning](#5.3).

Sources: [FlagEmbedding/abc/inference/AbsReranker.py:33-38]()

---

