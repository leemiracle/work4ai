<!-- source: DeepWiki mcp.deepwiki.com · repo FlagOpen/FlagEmbedding · page 2 Embedder Models · fetched 2026-11-19 -->

# Embedder Models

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



Embedder models in FlagEmbedding are neural network-based systems that convert text into vector representations (embeddings) for semantic search, retrieval, and clustering tasks. This page documents the various embedder model architectures supported by the toolkit, their capabilities, and how they relate to each other. For information about reranker models, see [Reranker Models](#3).

## Core Concepts and Architecture

Embedder models transform text inputs into numerical vectors that capture semantic meaning. FlagEmbedding provides several types of embedder models with different capabilities. All inference embedder classes inherit from the abstract base class `AbsEmbedder` [FlagEmbedding/abc/inference/AbsEmbedder.py:24](), which defines the common interface for encoding queries and corpus.

```mermaid
classDiagram
    class AbsEmbedder {
        <<abstract>>
        +encode_queries(queries)
        +encode_corpus(corpus)
        +encode(sentences)
        +get_detailed_instruct(format, instruction, sentence)
    }

    class BaseEmbedder {
        +pooling_method: str
        +model: AutoModel
        +tokenizer: AutoTokenizer
    }

    class M3Embedder {
        +compute_lexical_matching_score()
        +convert_id_to_token()
    }

    class BaseLLMEmbedder {
        +pooling_method: "last_token"
    }

    class ICLLLMEmbedder {
        +set_examples(examples)
        +get_detailed_example()
    }

    AbsEmbedder <|-- BaseEmbedder
    AbsEmbedder <|-- M3Embedder
    AbsEmbedder <|-- BaseLLMEmbedder
    BaseLLMEmbedder <|-- ICLLLMEmbedder
```

Sources: [FlagEmbedding/abc/inference/AbsEmbedder.py:24-180](), [FlagEmbedding/inference/embedder/encoder_only/base.py:11-60](), [FlagEmbedding/inference/embedder/encoder_only/m3.py:20-110](), [FlagEmbedding/inference/embedder/decoder_only/base.py:32-108](), [FlagEmbedding/inference/embedder/decoder_only/icl.py:36-128]().

## Embedder Model Types

FlagEmbedding provides four main types of embedder models, each with distinct characteristics:

```mermaid
graph TD
    subgraph "Embedder Model Types"
        BGEBase["BGE Base Models\n(Encoder-Only)"]
        BGEM3["BGE-M3 Models\n(Multi-Functionality)"]
        BGELLM["LLM-Based Models\n(Decoder-Only)"]
        BGEICL["In-Context Learning Models\n(ICL)"]
    end
    
    BGEBase --> Features1["Single dense vector\nCLS/Mean pooling\nEncoder architecture"]
    BGEM3 --> Features2["Multiple embedding types\n(Dense, Sparse, Colbert)\nMulti-lingual (100+ langs)\nLong context (8192 tokens)"]
    BGELLM --> Features3["LLM-based embeddings\nLast-token pooling\nDecoder architecture"]
    BGEICL --> Features4["Few-shot adaptation\nIn-context examples\nTask-specific embeddings"]
```

### BGE Base Models (Encoder-Only)

The standard BGE models (v1, v1.5) are encoder-based transformer models that generate fixed-size dense vector representations. These are implemented via the `BaseEmbedder` class [FlagEmbedding/inference/embedder/encoder_only/base.py:11]().

Key features:
- Single dense vector per text input.
- Default pooling strategy is `cls` [FlagEmbedding/inference/embedder/encoder_only/base.py:38]().
- Efficient for most retrieval use cases.

For details, see [BGE Base Models](#2.1).

### BGE-M3 Models

BGE-M3 represents an advanced embedding architecture supporting multiple retrieval modes. It is implemented in the `M3Embedder` class [FlagEmbedding/inference/embedder/encoder_only/m3.py:20]().
- **Multi-Functionality**: Supports dense, sparse (lexical), and ColBERT-style embeddings [FlagEmbedding/inference/embedder/encoder_only/m3.py:68-70]().
- **Multi-Linguality**: Trained on 100+ languages.
- **Multi-Granularity**: Handles long texts (up to 8192 tokens).

For details, see [BGE-M3 Models](#2.2).

### LLM-Based Embedders

LLM-based embedders use decoder-only language models. These are implemented via `BaseLLMEmbedder` [FlagEmbedding/inference/embedder/decoder_only/base.py:32](). They typically extract the last token's hidden representation as the embedding using `last_token_pool` [FlagEmbedding/inference/embedder/decoder_only/base.py:12-29]().

Key features:
- Uses powerful LLM architectures (e.g., Qwen, Mistral, Gemma).
- Mandatory `last_token` pooling strategy [FlagEmbedding/inference/embedder/decoder_only/base.py:106-107]().
- Deeper semantic understanding and strong cross-lingual capabilities.

### In-Context Learning (ICL) Embedders

ICL embedders allow for few-shot adaptation through examples provided in the prompt. This is implemented in the `ICLLLMEmbedder` class [FlagEmbedding/inference/embedder/decoder_only/icl.py:36]().

Key features:
- Adapts to specific tasks through `examples_for_task` [FlagEmbedding/inference/embedder/decoder_only/icl.py:50]().
- No fine-tuning required; uses `examples_instruction_format` to structure few-shot demonstrations [FlagEmbedding/inference/embedder/decoder_only/icl.py:78]().

For details, see [In-Context Learning Models](#2.3).

## Model Loading and Inference

FlagEmbedding provides a unified interface for loading models through `FlagAutoModel`.

### Auto Model Loading System

The `FlagAutoModel` class [FlagEmbedding/inference/auto_embedder.py:13]() automatically selects the appropriate embedder class based on the model name using a mapping registry.

```mermaid
flowchart TB
    subgraph "FlagAutoModel.from_finetuned()"
        Auto["FlagAutoModel"] --> Map["AUTO_EMBEDDER_MAPPING"]
        Map --> Config["EmbedderConfig"]
        Config --> Class["Model Class Selection"]
    end
    
    subgraph "Inference Classes"
        Class --> Base["FlagModel (Encoder-only)"]
        Class --> M3["BGEM3FlagModel"]
        Class --> LLM["FlagLLMModel"]
        Class --> ICL["FlagICLModel"]
    end
```

The `EmbedderConfig` [FlagEmbedding/inference/embedder/model_mapping.py:34]() stores the `model_class`, `pooling_method`, and `query_instruction_format` for each model.

Sources: [FlagEmbedding/inference/auto_embedder.py:13-115](), [FlagEmbedding/inference/embedder/model_mapping.py:10-245]().

## Pooling Methods

Embedder models use different strategies to convert transformer outputs into fixed-size embeddings, defined in the `PoolingMethod` enum [FlagEmbedding/inference/embedder/model_mapping.py:27]():

| Pooling Method | Description | Suitable Models |
|----------------|-------------|-----------------|
| `cls` | Uses the `[CLS]` token representation | Encoder models (BGE v1.5) |
| `mean` | Average of all token representations | Encoder models (E5, GTE) |
| `last_token` | Uses the final non-padding token | Decoder models (LLM, ICL) |

Sources: [FlagEmbedding/inference/embedder/model_mapping.py:27-30](), [FlagEmbedding/inference/embedder/decoder_only/base.py:12-29]().

## Performance and Device Support

The toolkit supports multiple execution backends. The `get_target_devices` method [FlagEmbedding/abc/inference/AbsEmbedder.py:109]() automatically detects and configures:
- **CUDA**: Standard NVIDIA GPU support.
- **NPU**: Huawei Ascend support via `is_torch_npu_available`.
- **MUSA**: Moore Threads GPU support.
- **MPS**: Apple Silicon support.
- **CPU**: Fallback for environments without accelerators.

Sources: [FlagEmbedding/abc/inference/AbsEmbedder.py:109-154]().

---

