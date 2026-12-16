<!-- source: DeepWiki mcp.deepwiki.com · repo FlagOpen/FlagEmbedding · page 9 Examples & Tutorials · fetched 2026-11-19 -->

# Examples & Tutorials

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Tutorials/1_Embedding/1.1_Intro&Inference.ipynb](Tutorials/1_Embedding/1.1_Intro&Inference.ipynb)
- [Tutorials/1_Embedding/1.2.1_BGE_Series.ipynb](Tutorials/1_Embedding/1.2.1_BGE_Series.ipynb)
- [docs/source/Introduction/retrieval_demo.ipynb](docs/source/Introduction/retrieval_demo.ipynb)
- [docs/source/_static/img/BGE_WeChat_Group.png](docs/source/_static/img/BGE_WeChat_Group.png)
- [docs/source/bge/bge_icl.rst](docs/source/bge/bge_icl.rst)
- [docs/source/bge/bge_reranker_v2.rst](docs/source/bge/bge_reranker_v2.rst)
- [docs/source/conf.py](docs/source/conf.py)
- [examples/README.md](examples/README.md)
- [examples/evaluation/README.md](examples/evaluation/README.md)
- [examples/finetune/embedder/README.md](examples/finetune/embedder/README.md)
- [examples/finetune/reranker/README.md](examples/finetune/reranker/README.md)
- [examples/inference/embedder/README.md](examples/inference/embedder/README.md)
- [examples/inference/reranker/README.md](examples/inference/reranker/README.md)

</details>



This page provides practical examples and step-by-step tutorials for using the FlagEmbedding toolkit, illustrating how to use pre-trained models, adapt them to custom tasks, and evaluate their performance. For API reference information, see [API Reference](#8). For detailed model specifications, see [Embedder Models](#2) and [Reranker Models](#3).

## Overview of FlagEmbedding Components

The following diagram shows the main components of FlagEmbedding and how they relate to common applications:

```mermaid
flowchart LR
    subgraph "FlagEmbedding Toolkit"
        subgraph "Embedder Models"
            FlagAutoModel["FlagAutoModel"]
            FlagModel["FlagModel"]
            BGEM3FlagModel["BGEM3FlagModel"]
            FlagLLMModel["FlagLLMModel"]
            FlagICLModel["FlagICLModel"]
        end
        
        subgraph "Reranker Models"
            FlagAutoReranker["FlagAutoReranker"]
            FlagReranker["FlagReranker"]
            FlagLLMReranker["FlagLLMReranker"]
            LayerWiseReranker["LayerWiseFlagLLMReranker"]
            LightWeightReranker["LightWeightFlagLLMReranker"]
        end
    end
    
    subgraph "Applications"
        RAG["Retrieval-Augmented Generation"]
        Search["Semantic Search"]
        Clustering["Text Clustering"]
    end
    
    FlagAutoModel --> FlagModel
    FlagAutoModel --> BGEM3FlagModel
    FlagAutoModel --> FlagLLMModel
    FlagAutoModel --> FlagICLModel
    
    FlagAutoReranker --> FlagReranker
    FlagAutoReranker --> FlagLLMReranker
    FlagAutoReranker --> LayerWiseReranker
    FlagAutoReranker --> LightWeightReranker
    
    FlagModel --> RAG
    BGEM3FlagModel --> RAG
    FlagLLMModel --> RAG
    FlagICLModel --> RAG
    
    FlagReranker --> RAG
    FlagLLMReranker --> RAG
    LayerWiseReranker --> RAG
    LightWeightReranker --> RAG
    
    FlagModel --> Search
    BGEM3FlagModel --> Search
    FlagReranker --> Search
    
    FlagModel --> Clustering
    BGEM3FlagModel --> Clustering
```

Sources:
- [examples/README.md:9-12]()
- [examples/inference/embedder/README.md:7-10]()
- [examples/inference/reranker/README.md:7-12]()

## Inference Examples

This section demonstrates how to use pre-trained models for generating embeddings and calculating relevance scores. FlagEmbedding provides specialized classes for different architectures, including `FlagModel` for standard encoders, `BGEM3FlagModel` for multi-functional models, and `FlagICLModel` for in-context learning.

For details, see [Inference Examples](#9.1).

### Embedder Models

FlagEmbedding provides several types of embedder models:

| Model Type | Class | Description | Example Models |
|------------|-------|-------------|----------------|
| Standard Encoder | `FlagModel` | Basic dense embedding models | bge-large-en-v1.5, bge-large-zh-v1.5 |
| Multi-functional (M3) | `BGEM3FlagModel` | Dense, sparse, and ColBERT embeddings | bge-m3 |
| LLM-based | `FlagLLMModel` | Decoder-only language models | bge-multilingual-gemma2 |
| In-Context Learning | `FlagICLModel` | Few-shot learning with examples | bge-en-icl |

All embedder models can be loaded through the unified `FlagAutoModel` interface [examples/inference/embedder/README.md:41-45]().

Sources:
- [examples/README.md:40-62]()
- [examples/inference/embedder/README.md:37-65]()
- [Tutorials/1_Embedding/1.2.1_BGE_Series.ipynb:140-147]()

### Reranker Models

Rerankers directly score query-passage pairs without generating embeddings:

| Model Type | Class | Description | Example Models |
|------------|-------|-------------|----------------|
| Standard Encoder | `FlagReranker` | Cross-encoder models | bge-reranker-large, bge-reranker-v2-m3 |
| LLM-based | `FlagLLMReranker` | LLM models as rerankers | bge-reranker-v2-gemma |
| Layerwise | `LayerWiseFlagLLMReranker` | Layer-selective reranking | bge-reranker-v2-minicpm-layerwise |
| Lightweight | `LightWeightFlagLLMReranker` | Optimized for efficiency | bge-reranker-v2.5-gemma2-lightweight |

All reranker models can be loaded through the unified `FlagAutoReranker` interface [examples/inference/reranker/README.md:36-42]().

Sources:
- [examples/README.md:66-78]()
- [examples/inference/reranker/README.md:40-60]()
- [docs/source/bge/bge_reranker_v2.rst:37-40]()

## End-to-End RAG Pipeline

The following diagram illustrates a complete Retrieval-Augmented Generation (RAG) pipeline using FlagEmbedding components:

```mermaid
flowchart TD
    Query["User Query"] --> QueryEmb["Query Embedding\nFlagAutoModel.encode_queries()"]
    Corpus["Document Corpus"] --> CorpusEmb["Corpus Embeddings\nFlagAutoModel.encode_corpus()"]
    
    QueryEmb --> Similarity["Similarity Calculation\nmatrix multiplication"]
    CorpusEmb --> Similarity
    
    Similarity --> TopK["Top-K Retrieved Documents"]
    Query --> Reranking["Reranker\nFlagAutoReranker.compute_score()"]
    TopK --> Reranking
    
    Reranking --> RerankedResults["Reranked Results"]
    Query --> LLM["Large Language Model"]
    RerankedResults --> LLM
    LLM --> Answer["Generated Answer"]
    
    subgraph "Vector Types (BGE-M3 only)"
        DenseVectors["Dense Embeddings\n(standard embedding)"]
        SparseVectors["Sparse Embeddings\n(lexical matching)"]
        ColBERTVectors["ColBERT Vectors\n(token-level matching)"]
    end
    
    QueryEmb --> DenseVectors
    QueryEmb --> SparseVectors
    QueryEmb --> ColBERTVectors
```

Sources:
- [examples/README.md:36-78]()
- [Tutorials/1_Embedding/1.1_Intro&Inference.ipynb:14-16]()

## Fine-tuning Examples

This section demonstrates how to adapt models to your custom tasks and datasets. The toolkit supports standard fine-tuning, knowledge distillation using teacher scores, and hard negative mining to improve discriminability.

For details, see [Fine-tuning Examples](#9.2).

### Data Preparation

Fine-tuning data should be in JSON format [examples/finetune/embedder/README.md:39-43](). You can improve performance by mining hard negatives using `hn_mine.py` [examples/finetune/embedder/README.md:58-65]() and generating teacher scores using `add_reranker_score.py` [examples/finetune/reranker/README.md:84-92]().

Sources:
- [examples/finetune/embedder/README.md:39-46]()
- [examples/finetune/reranker/README.md:38-45]()
- [examples/finetune/embedder/README.md:49-74]()

### Fine-tuning Scripts

FlagEmbedding supports fine-tuning various types of models using `torchrun`. Key arguments include `model_name_or_path`, `train_data`, `learning_rate`, and `fp16`/`bf16` precision flags [examples/finetune/embedder/README.md:135-150]().

| Task | Script Module |
|------|---------------|
| Embedder | `FlagEmbedding.finetune.embedder.encoder_only.base` |
| M3 Model | `FlagEmbedding.finetune.embedder.encoder_only.m3` |
| Reranker | `FlagEmbedding.finetune.reranker.encoder_only.base` |
| LLM Reranker | `FlagEmbedding.finetune.reranker.decoder_only.base` |

Sources:
- [examples/README.md:93-122]()
- [examples/finetune/embedder/README.md:167-202]()
- [examples/finetune/reranker/README.md:146-174]()

## Evaluation Examples

This section demonstrates how to assess model performance on benchmark and custom datasets. The evaluation framework supports `MTEB`, `BEIR`, `MSMARCO`, and more [examples/evaluation/README.md:1-3]().

For details, see [Evaluation Examples](#9.3).

### Evaluation Workflow

The evaluation process typically involves configuring `EvalArgs` for task setup and `ModelArgs` for model configuration [examples/evaluation/README.md:28-71]().

```mermaid
flowchart LR
    Dataset["Dataset\n(corpus/queries/qrels)"] --> Runner["EvalRunner\n(e.g. msmarco.py)"]
    Model["Model\n(Embedder/Reranker)"] --> Runner
    Runner --> Retrieval["Dense Retrieval\n(Faiss)"]
    Retrieval --> Reranking["Reranking\n(Optional)"]
    Reranking --> Metrics["Metric Computation\n(pytrec_eval)"]
    Metrics --> Results["Results\n(JSON/Markdown)"]
```

Sources:
- [examples/evaluation/README.md:28-100]()
- [examples/README.md:164-178]()

### Custom Evaluation

To evaluate on your own datasets, prepare `corpus.jsonl`, `queries.jsonl`, and `qrels.jsonl` files in a local directory and use the `FlagEmbedding.evaluation.custom` module [examples/evaluation/README.md:323-329]().

Sources:
- [examples/evaluation/README.md:323-379]()
- [examples/README.md:157-158]()

---

