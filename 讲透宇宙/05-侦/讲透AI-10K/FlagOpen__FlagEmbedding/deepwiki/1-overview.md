<!-- source: DeepWiki mcp.deepwiki.com · repo FlagOpen/FlagEmbedding · page 1 Overview · fetched 2026-11-19 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [FlagEmbedding/inference/__init__.py](FlagEmbedding/inference/__init__.py)
- [FlagEmbedding/inference/auto_embedder.py](FlagEmbedding/inference/auto_embedder.py)
- [FlagEmbedding/inference/auto_reranker.py](FlagEmbedding/inference/auto_reranker.py)
- [FlagEmbedding/inference/embedder/__init__.py](FlagEmbedding/inference/embedder/__init__.py)
- [FlagEmbedding/inference/embedder/decoder_only/__init__.py](FlagEmbedding/inference/embedder/decoder_only/__init__.py)
- [FlagEmbedding/inference/embedder/decoder_only/pseudo_moe.py](FlagEmbedding/inference/embedder/decoder_only/pseudo_moe.py)
- [FlagEmbedding/inference/embedder/encoder_only/__init__.py](FlagEmbedding/inference/embedder/encoder_only/__init__.py)
- [FlagEmbedding/inference/embedder/model_mapping.py](FlagEmbedding/inference/embedder/model_mapping.py)
- [FlagEmbedding/inference/reranker/__init__.py](FlagEmbedding/inference/reranker/__init__.py)
- [FlagEmbedding/inference/reranker/model_mapping.py](FlagEmbedding/inference/reranker/model_mapping.py)
- [README.md](README.md)
- [README_zh.md](README_zh.md)
- [Tutorials/README.md](Tutorials/README.md)
- [Tutorials/tutorial_map.png](Tutorials/tutorial_map.png)
- [setup.py](setup.py)

</details>



FlagEmbedding is a comprehensive toolkit designed for text retrieval and Retrieval-Augmented Generation (RAG) applications. Developed by BAAI (Beijing Academy of Artificial Intelligence), it provides a collection of embedding models and reranking models (collectively known as BGE - BAAI General Embedding) along with systems for inference, fine-tuning, and evaluation.

This document provides a high-level overview of the FlagEmbedding system, its architecture, components, and typical use cases. For detailed information about specific components like embedder models, see [Embedder Models](#2), reranker models, see [Reranker Models](#3), or fine-tuning, see [Fine-tuning](#5).

## System Architecture

FlagEmbedding consists of several interconnected components that work together to enable efficient text retrieval and reranking capabilities.

```mermaid
graph TD
    subgraph "FlagEmbedding Toolkit"
        Embedders["Embedder Models"] --- Rerankers["Reranker Models"]
        Embedders --> Inference["Inference"]
        Rerankers --> Inference
        Embedders --> Finetune["Fine-tuning"]
        Rerankers --> Finetune
        Embedders --> Evaluation["Evaluation"]
        Rerankers --> Evaluation
    end

    subgraph "BGE Model Variants"
        BGE_Base["BGE v1/v1.5"] --> Embedders
        BGE_M3["BGE-M3"] --> Embedders
        BGE_ICL["BGE-ICL"] --> Embedders
        BGE_Reranker["BGE-Reranker"] --> Rerankers
        BGE_Reranker_v2["BGE-Reranker-v2"] --> Rerankers
        BGE_VL["BGE-VL"] --> Embedders
    end

    subgraph "Applications"
        RAG["Retrieval-Augmented Generation"]
        Search["Semantic Search"]
        Clustering["Text Clustering"]
    end

    Inference --> RAG
    Inference --> Search
    Inference --> Clustering
```

Sources:
- [README.md:39-48]()
- [README.md:87-114]()

## Key Components

### Embedder Models

Embedder models convert text into vector representations (embeddings) that capture semantic meaning, allowing for efficient similarity comparison. FlagEmbedding offers several types:

| Model Type | Description | Examples |
|------------|-------------|----------|
| BGE v1/v1.5 | Standard embedding models for text-to-vector conversion | `BAAI/bge-large-en-v1.5`, `BAAI/bge-base-zh-v1.5` |
| BGE-M3 | Multi-functional (dense, sparse, multi-vector), multi-lingual (100+ languages), multi-granularity (up to 8192 tokens) model | `BAAI/bge-m3` |
| BGE-ICL | Embedding model with in-context learning capabilities | `BAAI/bge-en-icl` |
| BGE-VL | Multimodal embedding models supporting visual search | `BGE-VL` series |

For details, see [Models Overview](#1.3).

Sources:
- [README.md:45-45]()
- [README.md:53-54]()
- [README.md:66-68]()
- [FlagEmbedding/inference/embedder/model_mapping.py:42-111]()

### Reranker Models

Reranker models refine search results by scoring document-query pairs directly, providing more accurate ranking but at higher computational cost:

| Model Type | Description | Examples |
|------------|-------------|----------|
| Base Rerankers | Standard cross-encoder models | `BAAI/bge-reranker-large`, `BAAI/bge-reranker-base` |
| LLM Rerankers | Rerankers based on large language models | `BAAI/bge-reranker-v2-gemma` |
| Specialized Rerankers | Optimized for specific use cases (layerwise, lightweight) | `BAAI/bge-reranker-v2-minicpm-layerwise`, `BAAI/bge-reranker-v2.5-gemma2-lightweight` |

For details, see [Models Overview](#1.3).

Sources:
- [README.md:55-55]()
- [README.md:64-64]()
- [FlagEmbedding/inference/reranker/model_mapping.py:31-75]()

### Core System Design

The FlagEmbedding system architecture is built around a set of abstract classes that define interfaces for different model types, with concrete implementations for specific model variants. The `FlagAutoModel` and `FlagAutoReranker` classes provide a convenient way to load models using a registry system.

```mermaid
flowchart TB
    subgraph "Core Interfaces [FlagEmbedding/abc/inference.py]"
        AbsEmbedder["AbsEmbedder"]
        AbsReranker["AbsReranker"]
    end
    
    subgraph "Model Loading System"
        FlagAutoModel["FlagAutoModel [inference/auto_embedder.py]"]
        FlagAutoReranker["FlagAutoReranker [inference/auto_reranker.py]"]
        EMBED_MAP["AUTO_EMBEDDER_MAPPING [inference/embedder/model_mapping.py]"]
        RERANK_MAP["AUTO_RERANKER_MAPPING [inference/reranker/model_mapping.py]"]
    end
    
    subgraph "Concrete Embedders [FlagEmbedding/inference/embedder/]"
        FlagModel["FlagModel (Encoder-only)"]
        BGEM3FlagModel["BGEM3FlagModel (M3)"]
        FlagLLMModel["FlagLLMModel (Decoder-only)"]
        FlagICLModel["FlagICLModel (ICL)"]
        FlagPseudoMoEModel["FlagPseudoMoEModel (MoE)"]
    end
    
    subgraph "Concrete Rerankers [FlagEmbedding/inference/reranker/]"
        FlagReranker["FlagReranker (Base)"]
        FlagLLMReranker["FlagLLMReranker (LLM)"]
        LayerWise["LayerWiseFlagLLMReranker"]
        LightWeight["LightWeightFlagLLMReranker"]
    end
    
    FlagAutoModel -- "uses" --> EMBED_MAP
    EMBED_MAP -- "instantiates" --> FlagModel
    EMBED_MAP -- "instantiates" --> BGEM3FlagModel
    
    FlagAutoReranker -- "uses" --> RERANK_MAP
    RERANK_MAP -- "instantiates" --> FlagReranker
    RERANK_MAP -- "instantiates" --> FlagLLMReranker
```

For details, see [Architecture](#1.1).

Sources:
- [FlagEmbedding/inference/auto_embedder.py:13-115]()
- [FlagEmbedding/inference/auto_reranker.py:14-81]()
- [FlagEmbedding/inference/embedder/model_mapping.py:18-24]()
- [FlagEmbedding/inference/reranker/model_mapping.py:17-22]()

## Typical Workflow: RAG Pipeline

A typical Retrieval-Augmented Generation (RAG) pipeline using FlagEmbedding involves several steps:

```mermaid
graph LR
    subgraph "RAG Pipeline"
        Query["User Query"] --> QueryEmb["Query Embedding"]
        Corpus["Document Corpus"] --> CorpusEmb["Corpus Embeddings"]
        QueryEmb --> Similarity["Similarity Calculation"]
        CorpusEmb --> Similarity
        Similarity --> TopK["Top-K Retrieved Documents"]
        TopK --> Reranking["Reranker"]
        Reranking --> RerankedResults["Reranked Results"]
        RerankedResults --> LLM["Large Language Model"]
        LLM --> Answer["Generated Answer"]
    end
    
    subgraph "FlagEmbedding Components"
        FAM["FlagAutoModel.from_finetuned()"] -.-> QueryEmb
        FAM -.-> CorpusEmb
        FAR["FlagAutoReranker.from_finetuned()"] -.-> Reranking
    end
```

Sources:
- [Tutorials/README.md:59-73]()
- [FlagEmbedding/inference/auto_embedder.py:23-37]()
- [FlagEmbedding/inference/auto_reranker.py:24-31]()

1. **Embedding Generation**: Convert queries and documents into vector representations using `FlagAutoModel`.
2. **Initial Retrieval**: Find the most similar documents based on vector similarity (often using indexing tools like Faiss).
3. **Reranking**: Refine the top-k results using a more precise but computationally intensive reranker via `FlagAutoReranker`.
4. **LLM Integration**: Feed the most relevant documents to an LLM to generate a response.

## Installation and Quick Start

### Installation

The toolkit can be installed via pip, with an optional `finetune` group for training dependencies like `deepspeed`.

```bash
# Basic installation for inference and evaluation
pip install -U FlagEmbedding

# Installation with fine-tuning capability
pip install -U FlagEmbedding[finetune]
```

For details, see [Installation & Quick Start](#1.2).

Sources:
- [README.md:87-96]()
- [setup.py:27-29]()

### Quick Usage Example

Here's a simple example demonstrating how to encode text with a BGE embedding model:

```python
from FlagEmbedding import FlagAutoModel

# Load the model
model = FlagAutoModel.from_finetuned('BAAI/bge-base-en-v1.5',
                                    query_instruction_for_retrieval="Represent this sentence for searching relevant passages:",
                                    use_fp16=True)

# Encode sentences
sentences = ["I love NLP", "I love machine learning"]
embeddings = model.encode(sentences)
```

Sources:
- [README.md:117-130]()
- [FlagEmbedding/inference/auto_embedder.py:23-37]()

## Additional Capabilities

FlagEmbedding also supports:

1. **Fine-tuning**: Adapt models to custom data and tasks. See [Fine-tuning](#5).
2. **Evaluation**: Assess model performance on various benchmarks. See [Evaluation](#6).
3. **Hard Negative Mining**: Generate challenging negative examples for training using `hn_mine.py`. See [Utilities](#7).
4. **Research Projects**: Specialized models like BGE-Coder, Visualized-BGE, and Long Context LLMs. See [Research Projects](#10).

Sources:
- [README.md:43-48]()
- [Tutorials/README.md:43-57]()
- [FlagEmbedding/inference/embedder/decoder_only/pseudo_moe.py:9-38]()

---

