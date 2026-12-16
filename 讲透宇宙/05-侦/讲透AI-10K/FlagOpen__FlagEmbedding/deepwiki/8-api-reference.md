<!-- source: DeepWiki mcp.deepwiki.com · repo FlagOpen/FlagEmbedding · page 8 API Reference · fetched 2026-11-19 -->

# API Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [FlagEmbedding/__init__.py](FlagEmbedding/__init__.py)
- [FlagEmbedding/abc/evaluation/__init__.py](FlagEmbedding/abc/evaluation/__init__.py)
- [FlagEmbedding/abc/evaluation/arguments.py](FlagEmbedding/abc/evaluation/arguments.py)
- [FlagEmbedding/abc/evaluation/evaluator.py](FlagEmbedding/abc/evaluation/evaluator.py)
- [FlagEmbedding/abc/evaluation/runner.py](FlagEmbedding/abc/evaluation/runner.py)
- [FlagEmbedding/abc/evaluation/searcher.py](FlagEmbedding/abc/evaluation/searcher.py)
- [FlagEmbedding/abc/evaluation/utils.py](FlagEmbedding/abc/evaluation/utils.py)
- [FlagEmbedding/abc/finetune/embedder/AbsDataset.py](FlagEmbedding/abc/finetune/embedder/AbsDataset.py)
- [FlagEmbedding/abc/finetune/embedder/AbsRunner.py](FlagEmbedding/abc/finetune/embedder/AbsRunner.py)
- [FlagEmbedding/abc/finetune/embedder/AbsTrainer.py](FlagEmbedding/abc/finetune/embedder/AbsTrainer.py)
- [FlagEmbedding/abc/finetune/reranker/AbsDataset.py](FlagEmbedding/abc/finetune/reranker/AbsDataset.py)
- [FlagEmbedding/abc/finetune/reranker/AbsModeling.py](FlagEmbedding/abc/finetune/reranker/AbsModeling.py)
- [FlagEmbedding/abc/finetune/reranker/AbsRunner.py](FlagEmbedding/abc/finetune/reranker/AbsRunner.py)
- [FlagEmbedding/abc/finetune/reranker/AbsTrainer.py](FlagEmbedding/abc/finetune/reranker/AbsTrainer.py)
- [FlagEmbedding/evaluation/air_bench/arguments.py](FlagEmbedding/evaluation/air_bench/arguments.py)
- [FlagEmbedding/evaluation/beir/evaluator.py](FlagEmbedding/evaluation/beir/evaluator.py)
- [docs/README.md](docs/README.md)
- [docs/source/API/abc.rst](docs/source/API/abc.rst)
- [docs/source/API/evaluation.rst](docs/source/API/evaluation.rst)
- [docs/source/API/evaluation/beir.rst](docs/source/API/evaluation/beir.rst)
- [docs/source/API/inference.rst](docs/source/API/inference.rst)
- [docs/source/C-MTEB.rst](docs/source/C-MTEB.rst)
- [docs/source/index.rst](docs/source/index.rst)

</details>



This document provides a technical reference for the key classes and methods in the FlagEmbedding library. It covers core abstract base classes, concrete implementations for embedders and rerankers, and the evaluation framework. For information about model specifics, see [Models Overview](#1.3); for usage examples, see [Examples & Tutorials](#9).

## Core Abstract Classes

FlagEmbedding is built on a foundation of abstract base classes that define the interfaces for embedding, reranking, and evaluation components. For detailed method signatures and implementation requirements, see [Core Abstract Classes](#8.1).

### AbsEmbedder and AbsReranker
These classes define the standard interface for model inference. Subclasses must implement device-specific logic for encoding and scoring.

- `AbsEmbedder`: Abstract base for all embedding models [FlagEmbedding/abc/inference/AbsEmbedder.py:24-444]().
- `AbsReranker`: Abstract base for all reranker models [FlagEmbedding/abc/inference/AbsReranker.py:23-361]().

### AbsEmbedderModel and AbsRerankerModel
These classes provide the structure for the underlying neural network models used during fine-tuning.

- `AbsEmbedderModel`: Base class for training embedding models [FlagEmbedding/abc/finetune/embedder/AbsModeling.py:19-146]().
- `AbsRerankerModel`: Base class for training reranker models [FlagEmbedding/abc/finetune/reranker/AbsModeling.py:20-132]().

## Model Classes

Concrete model classes implement specific architectures and features, such as multi-vector support in BGE-M3 or in-context learning in LLM-based embedders. For a full list of parameters and behaviors, see [Model Classes](#8.2).

### Embedder Implementations
- `FlagModel`: Standard encoder-only embedding model [FlagEmbedding/inference/embedder/encoder_only/base.py:11-303]().
- `BGEM3FlagModel`: Multi-functional model supporting dense, sparse, and ColBERT retrieval [FlagEmbedding/inference/embedder/encoder_only/m3.py:20-778]().
- `FlagICLModel`: Decoder-only model supporting few-shot examples for in-context learning [FlagEmbedding/inference/embedder/decoder_only/icl.py:36-556]().

### Reranker Implementations
- `FlagReranker`: Standard cross-encoder reranker [FlagEmbedding/inference/reranker/encoder_only/base.py:14-205]().
- `FlagLLMReranker`: Decoder-only reranker using LLM logits for scoring [FlagEmbedding/inference/reranker/decoder_only/base.py:171-421]().
- `LayerWiseFlagLLMReranker`: Optimized LLM reranker using specific hidden layers [FlagEmbedding/inference/reranker/decoder_only/layerwise.py:38-599]().
- `LightWeightFlagLLMReranker`: Reranker utilizing layer compression for efficiency [FlagEmbedding/inference/reranker/decoder_only/lightweight.py:91-724]().

## Evaluation Classes

The evaluation framework consists of runners that orchestrate data loading, retrieval, and metric calculation. For details on benchmarking and custom dataset evaluation, see [Evaluation Classes](#8.3).

### Key Evaluation Entities
- `AbsEvalRunner`: Coordinates the evaluation pipeline, including model loading and metric reporting [FlagEmbedding/abc/evaluation/runner.py:16-272]().
- `AbsEvaluator`: Base class for evaluating specific benchmarks like BEIR or MIRACL [FlagEmbedding/abc/evaluation/evaluator.py:18-431]().
- `EvalDenseRetriever`: Handles dense vector retrieval using Faiss indexing [FlagEmbedding/abc/evaluation/searcher.py:71-158]().
- `AbsEvalDataLoader`: Abstract base for loading evaluation datasets [FlagEmbedding/abc/evaluation/data_loader.py:14-244]().

## Code Architecture Diagrams

### System Entity Mapping
The following diagram bridges the natural language retrieval concepts to the specific code entities used in the evaluation and inference pipelines.

```mermaid
flowchart TD
    subgraph "Natural Language Space"
        Query["User Query"]
        Corpus["Document Corpus"]
        Rel["Relevance Judgments"]
    end

    subgraph "Code Entity Space (Evaluation)"
        Runner["AbsEvalRunner"]
        Loader["AbsEvalDataLoader"]
        Retriever["EvalDenseRetriever"]
        Metrics["evaluate_metrics()"]
    end

    subgraph "Code Entity Space (Inference)"
        AutoModel["FlagAutoModel"]
        AbsEmb["AbsEmbedder"]
        AbsRer["AbsReranker"]
    end

    Runner --> Loader
    Loader -->|loads| Query
    Loader -->|loads| Corpus
    Loader -->|loads| Rel
    
    Runner --> Retriever
    Retriever -->|uses| AbsEmb
    AbsEmb -->|loaded by| AutoModel
    
    Runner --> Metrics
    Metrics -->|compares results with| Rel
```
Sources: [FlagEmbedding/abc/evaluation/runner.py:16-272](), [FlagEmbedding/abc/evaluation/searcher.py:71-158](), [FlagEmbedding/abc/evaluation/utils.py:95-147]()

### Model Hierarchy and Auto-Loading
This diagram shows the relationship between abstract definitions and the concrete classes instantiated via the auto-loading mechanism.

```mermaid
flowchart TD
    subgraph "Abstract Base Classes"
        AE["AbsEmbedder"]
        AR["AbsReranker"]
    end

    subgraph "Auto-Loading Registry"
        FAM["FlagAutoModel.from_finetuned()"]
        FAR["FlagAutoReranker.from_finetuned()"]
    end

    subgraph "Concrete Implementations"
        BM["FlagModel"]
        M3["BGEM3FlagModel"]
        ICL["FlagICLModel"]
        RR["FlagReranker"]
        LLRR["FlagLLMReranker"]
    end

    FAM -.->|maps to| BM
    FAM -.->|maps to| M3
    FAM -.->|maps to| ICL
    
    FAR -.->|maps to| RR
    FAR -.->|maps to| LLRR

    BM --|> AE
    M3 --|> AE
    ICL --|> AE
    RR --|> AR
    LLRR --|> AR
```
Sources: [FlagEmbedding/abc/evaluation/runner.py:37-93](), [FlagEmbedding/abc/inference/AbsEmbedder.py:24-50](), [FlagEmbedding/abc/inference/AbsReranker.py:23-50]()

## Configuration and Arguments

The library uses specialized dataclasses for handling arguments across different stages of the lifecycle.

- **Evaluation Arguments**: `AbsEvalArgs` for general task settings and `AbsEvalModelArgs` for model-specific inference parameters [FlagEmbedding/abc/evaluation/arguments.py:10-155]().
- **Fine-tuning Arguments**: `AbsEmbedderDataArguments` and `AbsRerankerDataArguments` define data paths and group sizes [FlagEmbedding/abc/finetune/embedder/AbsDataset.py:18](), [FlagEmbedding/abc/finetune/reranker/AbsDataset.py:18]().

| Argument Class | Purpose | Source |
| :--- | :--- | :--- |
| `AbsEvalArgs` | Task names, output directories, and metric choices. | [FlagEmbedding/abc/evaluation/arguments.py:10]() |
| `AbsEvalModelArgs` | Model paths, pooling methods, and device settings. | [FlagEmbedding/abc/evaluation/arguments.py:82]() |
| `AIRBenchEvalModelArgs` | Specialized arguments for AIR-Bench evaluation. | [FlagEmbedding/evaluation/air_bench/arguments.py:7]() |

Sources: [FlagEmbedding/abc/evaluation/arguments.py:1-155](), [FlagEmbedding/evaluation/air_bench/arguments.py:1-108]()

---

