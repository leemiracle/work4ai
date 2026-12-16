<!-- source: DeepWiki mcp.deepwiki.com · repo FlagOpen/FlagEmbedding · page 6 Evaluation · fetched 2026-11-19 -->

# Evaluation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [FlagEmbedding/abc/evaluation/__init__.py](FlagEmbedding/abc/evaluation/__init__.py)
- [FlagEmbedding/abc/evaluation/arguments.py](FlagEmbedding/abc/evaluation/arguments.py)
- [FlagEmbedding/abc/evaluation/evaluator.py](FlagEmbedding/abc/evaluation/evaluator.py)
- [FlagEmbedding/abc/evaluation/runner.py](FlagEmbedding/abc/evaluation/runner.py)
- [FlagEmbedding/abc/evaluation/searcher.py](FlagEmbedding/abc/evaluation/searcher.py)
- [FlagEmbedding/abc/evaluation/utils.py](FlagEmbedding/abc/evaluation/utils.py)
- [FlagEmbedding/evaluation/air_bench/arguments.py](FlagEmbedding/evaluation/air_bench/arguments.py)
- [FlagEmbedding/evaluation/beir/evaluator.py](FlagEmbedding/evaluation/beir/evaluator.py)
- [examples/README.md](examples/README.md)
- [examples/evaluation/README.md](examples/evaluation/README.md)
- [examples/finetune/embedder/README.md](examples/finetune/embedder/README.md)
- [examples/finetune/reranker/README.md](examples/finetune/reranker/README.md)
- [examples/inference/embedder/README.md](examples/inference/embedder/README.md)
- [examples/inference/reranker/README.md](examples/inference/reranker/README.md)

</details>



The Evaluation module in FlagEmbedding provides a comprehensive framework for assessing the performance of embedding and reranking models across various benchmarks. This system enables users to evaluate models on standard datasets such as MTEB, BEIR, MSMARCO, and others, as well as on custom datasets. For information about fine-tuning models, see [Fine-tuning](#5).

## Architecture Overview

The evaluation system follows a modular architecture with several key components working together to provide a flexible and extensible evaluation framework. It bridges the gap between raw model inference and benchmark-specific data formats.

### Evaluation Framework Logic
This diagram illustrates how core abstract classes like `AbsEvalRunner` coordinate the interaction between inference models (via `FlagAutoModel`) and evaluation datasets.

```mermaid
flowchart TD
    subgraph "Evaluation Framework Core"
        AbsEvalRunner["AbsEvalRunner"] --> |"creates"| AbsEvaluator["AbsEvaluator"]
        AbsEvalRunner --> |"loads"| AbsEvalDataLoader["AbsEvalDataLoader"]
        AbsEvalRunner --> |"creates"| EvalRetriever["EvalRetriever\nEvalDenseRetriever"]
        AbsEvalRunner --> |"creates"| EvalReranker["EvalReranker"]
        
        AbsEvaluator --> |"uses"| EvalRetriever
        AbsEvaluator --> |"uses"| EvalReranker
        AbsEvaluator --> |"uses"| AbsEvalDataLoader
        
        AbsEvalArgs["AbsEvalArgs"] --> |"configures"| AbsEvalRunner
        AbsEvalModelArgs["AbsEvalModelArgs"] --> |"configures"| AbsEvalRunner
    end
    
    subgraph "Benchmark-Specific Implementations"
        MTEBRunner["MTEBEvalRunner"] -.-> AbsEvalRunner
        BEIRRunner["BEIREvalRunner"] -.-> AbsEvalRunner
        MSMARCORunner["MSMARCOEvalRunner"] -.-> AbsEvalRunner
        CustomRunner["CustomEvalRunner"] -.-> AbsEvalRunner
        
        MTEBDataLoader["MTEBEvalDataLoader"] -.-> AbsEvalDataLoader
        BEIRDataLoader["BEIRDataLoader"] -.-> AbsEvalDataLoader
        CustomDataLoader["CustomEvalDataLoader"] -.-> AbsEvalDataLoader
    end
    
    subgraph "Model Integration"
        FlagAutoModel["FlagAutoModel"] --> |"provides"| AbsEmbedder["AbsEmbedder"]
        FlagAutoReranker["FlagAutoReranker"] --> |"provides"| AbsReranker["AbsReranker"]
        
        AbsEmbedder --> |"wrapped by"| EvalRetriever
        AbsReranker --> |"wrapped by"| EvalReranker
    end
    
    subgraph "Evaluation Output"
        AbsEvaluator --> |"generates"| Metrics["Evaluation Metrics\nNDCG, MAP, Recall, Precision, MRR"]
        Metrics --> |"saved as"| JSON["JSON Results"]
        Metrics --> |"saved as"| Markdown["Markdown Results"]
    end
```
Sources: 
- [FlagEmbedding/abc/evaluation/runner.py:16-35]()
- [FlagEmbedding/abc/evaluation/evaluator.py:18-35]()
- [FlagEmbedding/abc/evaluation/searcher.py:18-25]()
- [FlagEmbedding/abc/evaluation/arguments.py:9-13]()

## Core Components

### Evaluation Runner
The `AbsEvalRunner` is the central component that orchestrates the evaluation process. It handles the instantiation of models via `FlagAutoModel` [FlagEmbedding/abc/evaluation/runner.py:47-66]() and `FlagAutoReranker` [FlagEmbedding/abc/evaluation/runner.py:70-92](). For details, see [Evaluation Framework](#6.1).

### Evaluator
The `AbsEvaluator` handles the execution logic, including checking data validity [FlagEmbedding/abc/evaluation/evaluator.py:37-44]() and managing the retrieval and reranking loop. It saves search results in JSON format and computes metrics using `pytrec_eval` [FlagEmbedding/abc/evaluation/utils.py:122-125](). For details, see [Evaluation Framework](#6.1).

### Retriever and Reranker
The `EvalRetriever` and `EvalReranker` classes wrap standard inference models for the evaluation pipeline. `EvalDenseRetriever` specifically utilizes `faiss` for efficient vector search [FlagEmbedding/abc/evaluation/searcher.py:145-146](). For details, see [Evaluation Framework](#6.1).

### Data Loader
The `AbsEvalDataLoader` manages dataset loading, supporting local paths or remote downloads [FlagEmbedding/abc/evaluation/arguments.py:18-25](). It is responsible for providing the corpus, queries, and qrels (ground truth) [FlagEmbedding/abc/evaluation/evaluator.py:161-166](). For details, see [Evaluation Framework](#6.1).

### Evaluation Arguments
Configuration is handled by two main dataclasses:
- `AbsEvalArgs`: Controls task-level settings like `search_top_k`, `rerank_top_k`, and `eval_metrics` [FlagEmbedding/abc/evaluation/arguments.py:9-78]().
- `AbsEvalModelArgs`: Controls model-level settings like `embedder_name_or_path`, `pooling_method`, and `use_fp16` [FlagEmbedding/abc/evaluation/arguments.py:81-151]().

## Evaluation Process

The evaluation process is a sequential pipeline starting from embedding generation to metric calculation.

```mermaid
sequenceDiagram
    participant User
    participant Runner as AbsEvalRunner
    participant Evaluator as AbsEvaluator
    participant Retriever as EvalDenseRetriever
    participant Reranker as EvalReranker
    
    User->>Runner: Initialize with AbsEvalArgs & AbsEvalModelArgs
    Runner->>Runner: load_retriever_and_reranker()
    Runner->>Evaluator: __call__(splits, retriever, reranker)
    
    Evaluator->>Retriever: __call__(corpus, queries)
    Retriever->>Retriever: index(corpus_embeddings)
    Retriever->>Retriever: search(query_embeddings)
    Retriever-->>Evaluator: return search_results
    
    alt reranker is not None
        Evaluator->>Reranker: __call__(corpus, queries, search_results)
        Reranker-->>Evaluator: return reranked_results
    end
    
    Evaluator->>Evaluator: evaluate_metrics(qrels, results)
    Evaluator-->>User: output results (JSON/Markdown)
```
Sources:
- [FlagEmbedding/abc/evaluation/runner.py:95-110]()
- [FlagEmbedding/abc/evaluation/evaluator.py:102-178]()
- [FlagEmbedding/abc/evaluation/searcher.py:75-157]()
- [FlagEmbedding/abc/evaluation/utils.py:150-188]()

## Supported Benchmarks

FlagEmbedding supports a wide range of standard benchmarks. Each benchmark can be evaluated using provided scripts in the `examples/evaluation/` directory. For details, see [Benchmarks](#6.2).

| Benchmark | Description | Key Metric |
|-----------|-------------|------------|
| **MTEB** | Massive Text Embedding Benchmark | NDCG@10 |
| **BEIR** | Heterogeneous retrieval benchmark | NDCG@10 |
| **MSMARCO** | Large-scale passage/document retrieval | MRR@10 |
| **MIRACL** | Multilingual retrieval across 18 languages | nDCG@10 |
| **AIR-Bench** | Automated IR Benchmark | Various |
| **BRIGHT** | Reasoning-intensive retrieval benchmark | NDCG@10 |

Sources:
- [examples/evaluation/README.md:3-24]()
- [FlagEmbedding/evaluation/air_bench/arguments.py:7-107]()

## Custom Evaluation

Users can evaluate on their own data by providing files in the standard JSONL format: `corpus.jsonl`, `queries.jsonl`, and `qrels.jsonl`. For details, see [Custom Evaluation](#6.3).

**Requirements for Custom Data:**
- `corpus.jsonl`: `{"id": "...", "text": "..."}` [examples/evaluation/README.md:34-38]()
- `queries.jsonl`: `{"id": "...", "text": "..."}`
- `qrels.jsonl`: `{"qid": "...", "docid": "...", "relevance": 1}`

## Evaluation Metrics

The framework calculates multiple IR metrics via `pytrec_eval` [FlagEmbedding/abc/evaluation/utils.py:122-125]():
- **NDCG@K**: Normalized Discounted Cumulative Gain [FlagEmbedding/abc/evaluation/utils.py:129]().
- **MAP@K**: Mean Average Precision [FlagEmbedding/abc/evaluation/utils.py:130]().
- **Recall@K**: Fraction of relevant documents retrieved [FlagEmbedding/abc/evaluation/utils.py:131]().
- **MRR@K**: Mean Reciprocal Rank [FlagEmbedding/abc/evaluation/utils.py:14-52]().

Sources:
- [FlagEmbedding/abc/evaluation/utils.py:14-147]()

---

