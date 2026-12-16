<!-- source: DeepWiki mcp.deepwiki.com · repo FlagOpen/FlagEmbedding · page 7 Utilities · fetched 2026-11-19 -->

# Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [FlagEmbedding/utils/__init__.py](FlagEmbedding/utils/__init__.py)
- [scripts/README.md](scripts/README.md)
- [scripts/add_reranker_score.py](scripts/add_reranker_score.py)
- [scripts/hn_mine.py](scripts/hn_mine.py)
- [scripts/split_data_by_length.py](scripts/split_data_by_length.py)

</details>



This page documents the helper scripts and utilities available in the FlagEmbedding toolkit that support data preparation, model training, and optimization tasks. These utilities are designed to help users efficiently prepare data for fine-tuning embedding and reranker models.

## Overview of Utilities

FlagEmbedding provides several utility scripts to facilitate common tasks in the preparation of training data. These scripts are primarily located in the `scripts/` directory and handle tasks ranging from negative sampling to sequence length optimization.

```mermaid
graph TD
    subgraph "FlagEmbedding_Utility_Scripts"
        HN["hn_mine.py (Hard Negative Mining)"]
        KD["add_reranker_score.py (Teacher Scoring)"]
        DS["split_data_by_length.py (Length Splitting)"]
    end

    subgraph "Training_Pipeline"
        RAW["Raw Data (.jsonl)"] --> HN
        HN --> MINED["Data with Hard Negatives"]
        MINED --> KD
        KD --> SCORED["Data with Teacher Scores"]
        SCORED --> TRAIN["Fine-tuning Process"]
        RAW --> DS
        DS --> TRAIN
    end
```

Sources: [scripts/README.md:1-81](), [scripts/hn_mine.py:14-40](), [scripts/add_reranker_score.py:9-16]()

## Hard Negative Mining

Hard negative mining is a technique used to improve the quality of fine-tuned embedding models by identifying challenging negative examples. These "hard negatives" are semantically closer to the query than random negatives, providing better training signals for the model to learn fine-grained discriminability.

For details, see [Hard Negative Mining](#7.1).

### Logic Flow

The `hn_mine.py` script uses an embedder to create a vector index of potential candidates and then searches for the most similar items that are not labeled as positive.

```mermaid
sequenceDiagram
    participant D as DataArgs
    participant M as ModelArgs
    participant E as AbsEmbedder (FlagAutoModel)
    participant F as FAISS Index
    
    D->>E: Provide corpus and queries
    E->>E: encode() & encode_queries()
    E->>F: create_index(embeddings)
    F->>F: batch_search()
    F-->>D: Return Top-K indices
    D->>D: Filter out 'pos' & Sample 'negative_number'
    D->>D: Save to output_file
```

Sources: [scripts/hn_mine.py:102-126](), [scripts/hn_mine.py:138-194](), [scripts/README.md:14-26]()

### Usage Summary

| Parameter | Description |
|-----------|-------------|
| `input_file` | JSONL data with `query`, `pos`, and optionally `neg` [scripts/hn_mine.py:19-21]() |
| `range_for_sampling` | The range (e.g., "10-210") to sample negatives from the top-k results [scripts/hn_mine.py:28-30]() |
| `negative_number` | Number of negatives to include per query [scripts/hn_mine.py:31-33]() |
| `embedder_model_class` | Type of model: `encoder-only-base`, `encoder-only-m3`, `decoder-only-base`, `decoder-only-icl` [scripts/hn_mine.py:50-52]() |

Sources: [scripts/hn_mine.py:14-92](), [scripts/README.md:28-46]()

## Knowledge Distillation with Teacher Scores

Knowledge distillation allows a student model to learn from the soft labels (scores) of a more powerful teacher model (typically a cross-encoder reranker). The `add_reranker_score.py` script automates the generation of these scores.

For details, see [Knowledge Distillation](#7.2).

### Scoring Mechanism

The utility uses `FlagAutoReranker` to compute scores for every query-passage pair found in the input training data.

```mermaid
flowchart LR
    subgraph "add_reranker_score.py"
        direction TB
        RERANK["FlagAutoReranker.from_finetuned()"]
        LOAD["Load JSONL Data"]
        PAIR["Create (query, text) Pairs"]
        COMP["compute_score()"]
        SAVE["Write pos_scores & neg_scores"]

        LOAD --> PAIR
        PAIR --> COMP
        RERANK --> COMP
        COMP --> SAVE
    end
```

Sources: [scripts/add_reranker_score.py:85-106](), [scripts/add_reranker_score.py:108-133]()

### Usage Summary

| Parameter | Description |
|-----------|-------------|
| `reranker_name_or_path` | The teacher model (e.g., `BAAI/bge-reranker-v2-m3`) [scripts/add_reranker_score.py:30-32]() |
| `reranker_model_class` | Class type: `encoder-only-base`, `decoder-only-base`, `decoder-only-layerwise`, `decoder-only-lightweight` [scripts/add_reranker_score.py:33-35]() |
| `cutoff_layers` | Specific layers to use for layerwise or lightweight rerankers [scripts/add_reranker_score.py:73-75]() |

Sources: [scripts/add_reranker_score.py:9-81](), [scripts/README.md:61-80]()

## Data Splitting by Length

The `split_data_by_length.py` utility allows users to partition large training datasets into multiple files based on the token length of the sequences. This is critical for optimizing training speed and memory usage by grouping similar sequence lengths together, minimizing padding.

### Splitting Process

The `SplitByLengthHandler` uses a tokenizer to calculate the maximum length across the query, positive, and negative passages for each training example.

```mermaid
flowchart TD
    A["Input JSONL"] --> B["SplitByLengthHandler"]
    B --> C["AutoTokenizer.from_pretrained()"]
    C --> D["Calculate max_length for (query + pos + neg)"]
    D --> E{"Length in range?"}
    E -- "0-500" --> F["file_len-0-500.jsonl"]
    E -- "500-1000" --> G["file_len-500-1000.jsonl"]
    E -- "..." --> H["..."]
```

Sources: [scripts/split_data_by_length.py:38-49](), [scripts/split_data_by_length.py:53-73](), [scripts/split_data_by_length.py:134-149]()

### Important Parameters

| Parameter | Description |
|-----------|-------------|
| `length_list` | Thresholds for splitting (default: `0, 500, 1000, 2000, 3000, 4000, 5000, 6000, 7000`) [scripts/split_data_by_length.py:30]() |
| `model_name_or_path` | The model/tokenizer used to measure sequence length [scripts/split_data_by_length.py:31]() |
| `num_proc` | Number of processes for parallel tokenization [scripts/split_data_by_length.py:32]() |

Sources: [scripts/split_data_by_length.py:24-35](), [scripts/README.md:97-105]()

## Data Format for Fine-tuning

The utilities process and generate data in a consistent JSONL format. A standard training instance after passing through both hard negative mining and teacher scoring looks as follows:

```json
{
  "query": "What is the capital of France?",
  "pos": ["Paris is the capital of France."],
  "neg": ["Lyon is a major city in France.", "Berlin is the capital of Germany."],
  "pos_scores": [0.98],
  "neg_scores": [0.45, 0.12]
}
```

- `query`: The search query.
- `pos`: List of positive (relevant) documents.
- `neg`: List of negative (irrelevant) documents (often populated by `hn_mine.py`).
- `pos_scores` / `neg_scores`: Teacher scores (populated by `add_reranker_score.py`).

Sources: [scripts/add_reranker_score.py:121-129](), [scripts/hn_mine.py:181-192](), [scripts/README.md:28-29]()

---

