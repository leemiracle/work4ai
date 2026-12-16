<!-- source: DeepWiki mcp.deepwiki.com · repo FlagOpen/FlagEmbedding · page 4 Inference · fetched 2026-11-19 -->

# Inference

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



This document explains how to use FlagEmbedding's models for inference tasks, including embedding generation and reranking. It covers the core inference components, their usage patterns, and optimization techniques. For information about fine-tuning models, see [Fine-tuning](#5), and for evaluation, see [Evaluation](#6).

## Inference Architecture Overview

FlagEmbedding provides two main types of inference capabilities:

1. **Embedding generation** - Converting text into vector representations.
2. **Reranking** - Scoring relevance between query-document pairs using cross-encoders or LLMs.

The inference system is designed with abstraction layers that make it easy to use different model types with a consistent API.

### Natural Language to Code Entity Space: Inference Flow
The following diagram maps high-level inference tasks to the specific classes and methods implemented in the codebase.

```mermaid
flowchart TD
    subgraph "Natural Language Task"
        TaskEmbed["Generate Embeddings"]
        TaskRerank["Relevance Scoring"]
    end

    subgraph "Code Entity Space (Embedders)"
        AbsEmbedder["AbsEmbedder (abc/inference/AbsEmbedder.py)"]
        FlagModel["FlagModel (inference/embedder/encoder_only/base.py)"]
        BGEM3FlagModel["BGEM3FlagModel (inference/embedder/encoder_only/m3.py)"]
        FlagICLModel["FlagICLModel (inference/embedder/decoder_only/icl.py)"]
        FlagLLMModel["FlagLLMModel (inference/embedder/decoder_only/base.py)"]
    end

    subgraph "Code Entity Space (Rerankers)"
        AbsReranker["AbsReranker (abc/inference/AbsReranker.py)"]
        FlagReranker["FlagReranker (inference/reranker/encoder_only/base.py)"]
        FlagLLMReranker["FlagLLMReranker (inference/reranker/decoder_only/base.py)"]
        LayerWiseFlagLLMReranker["LayerWiseFlagLLMReranker (inference/reranker/decoder_only/layerwise.py)"]
    end

    TaskEmbed --> AbsEmbedder
    AbsEmbedder --> FlagModel
    AbsEmbedder --> BGEM3FlagModel
    AbsEmbedder --> FlagICLModel
    AbsEmbedder --> FlagLLMModel

    TaskRerank --> AbsReranker
    AbsReranker --> FlagReranker
    AbsReranker --> FlagLLMReranker
    AbsReranker --> LayerWiseFlagLLMReranker
```

Sources:
- [FlagEmbedding/abc/inference/AbsEmbedder.py:24-82]()
- [FlagEmbedding/abc/inference/AbsReranker.py:23-85]()

## Core Abstractions

FlagEmbedding uses abstract base classes to define the interfaces for embedders and rerankers. These abstractions ensure all implementations provide consistent behaviors while allowing for model-specific optimizations.

### AbsEmbedder

The `AbsEmbedder` class defines the interface for all embedders, providing methods to:

- Encode queries: `encode_queries()` [FlagEmbedding/abc/inference/AbsEmbedder.py:159-183]()
- Encode corpus documents: `encode_corpus()` [FlagEmbedding/abc/inference/AbsEmbedder.py:185-209]()
- Handle multi-device inference via `start_multi_process_pool()` [FlagEmbedding/abc/inference/AbsEmbedder.py:306-342]()

### AbsReranker

The `AbsReranker` class defines the interface for all rerankers, providing methods to:

- Compute relevance scores: `compute_score()` [FlagEmbedding/abc/inference/AbsReranker.py:157-190]()
- Execute single-GPU inference: `compute_score_single_gpu()` [FlagEmbedding/abc/inference/AbsReranker.py:234-248]()

## Embedding Generation

The embedding generation process converts text into vector representations. For details, see [Embedder Inference](#4.1).

### Embedder Types

| Embedder Type | Model Class | Description |
|---------------|-------------|-------------|
| **Base Embedders** | `FlagModel` | Standard encoder-only models (BGE v1/v1.5). Uses `cls` pooling [FlagEmbedding/inference/embedder/encoder_only/base.py:38](). |
| **M3 Embedders** | `BGEM3FlagModel` | Supports dense, sparse (lexical), and multi-vector (ColBERT) retrieval [FlagEmbedding/inference/embedder/encoder_only/m3.py:20-44](). |
| **LLM Embedders** | `FlagLLMModel` | Decoder-only models using `last_token` pooling [FlagEmbedding/inference/embedder/decoder_only/base.py:56](). |
| **ICL Embedders** | `FlagICLModel` | LLM embedders supporting few-shot examples via `set_examples()` [FlagEmbedding/inference/embedder/decoder_only/icl.py:133-153](). |

## Reranking

Reranking scores document pairs to refine retrieval results. For details, see [Reranker Inference](#4.2).

### Reranker Types

| Reranker Type | Model Class | Description |
|---------------|-------------|-------------|
| **Base Rerankers** | `FlagReranker` | Standard cross-encoders based on `AutoModelForSequenceClassification` [FlagEmbedding/inference/reranker/encoder_only/base.py:71](). |
| **LLM Rerankers** | `FlagLLMReranker` | Uses LLM logits (Yes/No) to score relevance [FlagEmbedding/inference/reranker/decoder_only/base.py:171-180](). |
| **LayerWise** | `LayerWiseFlagLLMReranker` | Optimized LLM reranker that can output scores from specific layers [FlagEmbedding/inference/reranker/decoder_only/layerwise.py:38-66](). |
| **Lightweight** | `LightWeightFlagLLMReranker` | Uses layer compression and cost-wise strategies for faster inference [FlagEmbedding/inference/reranker/decoder_only/lightweight.py:90-121](). |

## Auto Model Loading

FlagEmbedding provides `FlagAutoModel` and `FlagAutoReranker` to automatically select the correct class based on the model name or path. For details, see [Auto Model Loading](#4.3).

### Auto-Loading Logic
The system uses a registry mapping model names to configurations.

```mermaid
graph LR
    subgraph "Auto-Loading Registry"
        Mapping["AUTO_EMBEDDER_MAPPING (inference/embedder/model_mapping.py)"]
        Config["EmbedderConfig"]
    end

    AutoModel["FlagAutoModel.from_finetuned()"] --> Mapping
    Mapping --> Config
    Config -->|"Instantiates"| TargetClass["Specific Model Class (e.g., BGEM3FlagModel)"]
```

- **Registry**: `AUTO_EMBEDDER_MAPPING` contains pre-defined configurations for BGE, E5, GTE, and Qwen models [FlagEmbedding/inference/embedder/model_mapping.py:42-245]().
- **Config**: `EmbedderConfig` stores the `model_class`, `pooling_method`, and `query_instruction_format` [FlagEmbedding/inference/embedder/model_mapping.py:33-39]().

Sources:
- [FlagEmbedding/inference/auto_embedder.py:13-115]()
- [FlagEmbedding/inference/embedder/model_mapping.py:1-245]()
- [FlagEmbedding/inference/auto_reranker.py:13-113]()

## Multi-Device Support

Both embedders and rerankers support multi-device inference using Python's `multiprocessing`.

- **Device Detection**: `get_target_devices()` automatically identifies available CUDA, NPU, MUSA, or MPS devices [FlagEmbedding/abc/inference/AbsEmbedder.py:109-154]().
- **Execution**: The `encode()` method in `AbsEmbedder` handles the switch between `encode_single_device()` and `encode_multi_process()` based on the number of target devices [FlagEmbedding/abc/inference/AbsEmbedder.py:265-285]().

Sources:
- [FlagEmbedding/abc/inference/AbsEmbedder.py:109-154]()
- [FlagEmbedding/abc/inference/AbsReranker.py:98-140]()

---

