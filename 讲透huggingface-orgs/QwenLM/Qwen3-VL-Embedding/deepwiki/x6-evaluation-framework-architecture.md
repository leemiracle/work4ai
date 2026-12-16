<!-- source: DeepWiki mcp.deepwiki.com · repo QwenLM/Qwen3-VL-Embedding · extra page Evaluation Framework Architecture · fetched 2026-11-18 -->

# Evaluation Framework Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/Qwen3VL_Multimodal_RAG.ipynb](examples/Qwen3VL_Multimodal_RAG.ipynb)
- [examples/embedding.ipynb](examples/embedding.ipynb)
- [src/evaluation/mmeb_v2/eval_embedding.py](src/evaluation/mmeb_v2/eval_embedding.py)
- [src/evaluation/mmeb_v2/models.py](src/evaluation/mmeb_v2/models.py)

</details>



## Purpose and Scope

This document describes the technical architecture of the MMEB-V2 evaluation framework, which provides distributed infrastructure for benchmarking embedding and reranking models across 78 multimodal datasets. The framework implements a PyTorch Distributed Data Parallel (DDP) pipeline that orchestrates model loading, embedding generation, similarity computation, and metric calculation.

For information about individual dataset loaders, see [Dataset Loaders](#5.2.2). For instructions on running evaluations, see [Running Evaluations](#5.4).

## Core Architecture Overview

The evaluation framework consists of five primary layers that transform dataset inputs into ranked predictions and computed metrics:

```mermaid
graph TB
    subgraph "Orchestration Layer"
        SHELL["eval_embedding.sh<br/>eval_reranker.sh"]
    end
    
    subgraph "Execution Layer"
        TORCHRUN["torchrun<br/>DDP Launcher"]
        EVAL_MAIN["eval_embedding.py:main()"]
    end
    
    subgraph "Model Layer"
        MMEB["MMEBEmbeddingModel"]
        ENCODER["Qwen3VLEmbedder"]
        MMEB --> ENCODER
    end
    
    subgraph "Data Layer"
        REGISTRY["AutoEvalPairDataset"]
        COLLATOR["MultimodalEvalDataCollator"]
        LOADER["DataLoader"]
        REGISTRY --> COLLATOR
        COLLATOR --> LOADER
    end
    
    subgraph "Computation Layer"
        ENCODE["encode_embeddings()"]
        SIMILARITY["compute_similarity()"]
        METRICS["RankingMetrics"]
        ENCODE --> SIMILARITY
        SIMILARITY --> METRICS
    end
    
    SHELL --> TORCHRUN
    TORCHRUN --> EVAL_MAIN
    EVAL_MAIN --> MMEB
    EVAL_MAIN --> REGISTRY
    LOADER --> ENCODE
    MMEB --> ENCODE
    
    style EVAL_MAIN fill:#f9f9f9
    style MMEB fill:#f9f9f9
    style ENCODE fill:#f9f9f9
```

**Sources:** [src/evaluation/mmeb_v2/eval_embedding.py:1-391](), [src/evaluation/mmeb_v2/models.py:1-155]()

## Distributed Processing Pipeline

The framework uses PyTorch DDP to parallelize embedding generation across multiple GPUs and nodes. The following diagram shows the data flow through the distributed pipeline:

```mermaid
graph LR
    subgraph "Initialization"
        INIT_ENV["Environment Setup<br/>LOCAL_RANK, RANK, WORLD_SIZE"]
        INIT_DIST["dist.init_process_group()"]
        INIT_ENV --> INIT_DIST
    end
    
    subgraph "Model Loading"
        RANK0_LOAD["Rank 0: Load Model<br/>MMEBEmbeddingModel.load()"]
        BARRIER1["dist.barrier()"]
        OTHER_LOAD["Rank N: Load from Cache"]
        RANK0_LOAD --> BARRIER1
        BARRIER1 --> OTHER_LOAD
    end
    
    subgraph "Dataset Sharding"
        PAD["pad_dataset_to_divisible()"]
        SPLIT["split_dataset_by_node()"]
        PAD --> SPLIT
    end
    
    subgraph "Encoding Phase"
        LOCAL_ENCODE["Local Process:<br/>encode_embeddings()"]
        GATHER_EMB["dist.all_gather()<br/>embeddings"]
        GATHER_INFO["dist.all_gather_object()<br/>metadata"]
        LOCAL_ENCODE --> GATHER_EMB
        LOCAL_ENCODE --> GATHER_INFO
    end
    
    subgraph "Result Aggregation"
        RANK0_COMPUTE["Rank 0 Only:<br/>Compute Similarities<br/>Calculate Metrics"]
        SAVE["Save Embeddings<br/>Save Scores<br/>Save Predictions"]
        RANK0_COMPUTE --> SAVE
    end
    
    INIT_DIST --> RANK0_LOAD
    OTHER_LOAD --> SPLIT
    SPLIT --> LOCAL_ENCODE
    GATHER_EMB --> RANK0_COMPUTE
    GATHER_INFO --> RANK0_COMPUTE
    
    style LOCAL_ENCODE fill:#f9f9f9
    style RANK0_COMPUTE fill:#f9f9f9
```

**Sources:** [src/evaluation/mmeb_v2/eval_embedding.py:107-158](), [src/evaluation/mmeb_v2/eval_embedding.py:26-36](), [src/evaluation/mmeb_v2/eval_embedding.py:86-105]()

### DDP Initialization

The framework initializes the distributed environment at process startup:

```python
# Environment variables set by torchrun
local_rank = int(os.environ.get("LOCAL_RANK", 0))
rank = dist.get_rank() if dist.is_initialized() else 0
world_size = dist.get_world_size() if dist.is_initialized() else 1
```

The `dist.init_process_group()` call establishes communication between processes using NCCL backend with a 60-minute timeout [src/evaluation/mmeb_v2/eval_embedding.py:112]().

### DDP-Safe Model Loading

To prevent multiple processes from simultaneously downloading models, the framework implements a three-step loading protocol [src/evaluation/mmeb_v2/eval_embedding.py:129-155]():

1. **Rank 0 Download**: Only the master process (rank 0) downloads the model from Hugging Face Hub
2. **Synchronization Barrier**: All processes wait at `dist.barrier()` until rank 0 completes
3. **Cache Loading**: Non-master processes load from the local HuggingFace cache with randomized delays to avoid I/O contention

This pattern prevents race conditions and reduces bandwidth usage.

**Sources:** [src/evaluation/mmeb_v2/eval_embedding.py:129-156]()

## Encoding Pipeline

The `encode_embeddings()` function implements the core embedding generation logic with DDP support:

```mermaid
graph TB
    subgraph "Input"
        LOADER["DataLoader<br/>batch_size, num_workers"]
    end
    
    subgraph "Local Processing"
        BATCH["Iterate Batches<br/>batch_inputs, dataset_info"]
        AUTOCAST["torch.autocast<br/>bfloat16"]
        MODEL_ENCODE["model.encode_input()<br/>Returns [Batch, Dim]"]
        DETACH["reps.detach()"]
        APPEND["Append to local_embeds"]
        
        BATCH --> AUTOCAST
        AUTOCAST --> MODEL_ENCODE
        MODEL_ENCODE --> DETACH
        DETACH --> APPEND
    end
    
    subgraph "Metadata Processing"
        CHECK_SIDE{"encode_side?"}
        QRY_META["Extract dataset_info<br/>label_name, cand_names"]
        CAND_META["Extract cand_name<br/>from dataset_info"]
        
        CHECK_SIDE -->|"qry"| QRY_META
        CHECK_SIDE -->|"cand"| CAND_META
    end
    
    subgraph "DDP Synchronization"
        CAT["torch.cat(local_embeds)"]
        ALL_GATHER_EMB["dist.all_gather()<br/>Gather embeddings"]
        ALL_GATHER_INFO["dist.all_gather_object()<br/>Gather metadata"]
        TRUNCATE["Truncate to original length<br/>Remove padding"]
        
        CAT --> ALL_GATHER_EMB
        CAT --> ALL_GATHER_INFO
        ALL_GATHER_EMB --> TRUNCATE
        ALL_GATHER_INFO --> TRUNCATE
    end
    
    subgraph "Output"
        RETURN["Return embeddings, metadata<br/>Rank 0 only"]
    end
    
    LOADER --> BATCH
    APPEND --> CHECK_SIDE
    QRY_META --> CAT
    CAND_META --> CAT
    TRUNCATE --> RETURN
    
    style MODEL_ENCODE fill:#f9f9f9
    style ALL_GATHER_EMB fill:#f9f9f9
```

**Sources:** [src/evaluation/mmeb_v2/eval_embedding.py:39-105]()

### Batch Processing Loop

The function processes batches with automatic mixed precision (AMP) using `torch.autocast` with `bfloat16` dtype [src/evaluation/mmeb_v2/eval_embedding.py:69-70](). Each batch returns embeddings of shape `[Batch, Dim]` where `Dim` is typically 2048 or 4096 depending on the `output_dimension` parameter.

Progress tracking is shown only on the local rank 0 process to avoid cluttered logs [src/evaluation/mmeb_v2/eval_embedding.py:61-66]().

### Metadata Handling

The framework distinguishes between query-side and candidate-side encoding [src/evaluation/mmeb_v2/eval_embedding.py:76-79]():

- **Query side** (`encode_side="qry"`): Preserves full `dataset_info` dictionaries containing `label_name`, `cand_names`, and `rel_scores`
- **Candidate side** (`encode_side="cand"`): Extracts only `cand_name` strings for efficient storage

### DDP Gathering

After local encoding completes, `dist.all_gather()` collects embeddings from all processes [src/evaluation/mmeb_v2/eval_embedding.py:88-90](). The gathered tensors are concatenated and truncated to the original dataset length to remove padding added by `pad_dataset_to_divisible()` [src/evaluation/mmeb_v2/eval_embedding.py:100-101]().

Only rank 0 returns the aggregated results; other ranks return `None` to save memory [src/evaluation/mmeb_v2/eval_embedding.py:96-103]().

**Sources:** [src/evaluation/mmeb_v2/eval_embedding.py:39-105]()

## Evaluation Workflow

The `main()` function orchestrates the complete evaluation pipeline for each dataset:

```mermaid
graph TB
    subgraph "Dataset Loop"
        LOAD_CONFIG["Load dataset_config YAML<br/>Parse task configurations"]
        CHECK_CACHE{"Embeddings<br/>exist?"}
        
        LOAD_CONFIG --> CHECK_CACHE
    end
    
    subgraph "Dataset Loading"
        INSTANTIATE["AutoEvalPairDataset.instantiate()<br/>Returns qry_dataset, corpus"]
        GEN_CAND["generate_cand_dataset()<br/>Create candidate dataset"]
        PAD_SPLIT["pad_dataset_to_divisible()<br/>split_dataset_by_node()"]
        
        INSTANTIATE --> GEN_CAND
        GEN_CAND --> PAD_SPLIT
    end
    
    subgraph "Query Encoding"
        QRY_COLLATOR["MultimodalEvalDataCollator<br/>encode_side='qry'"]
        QRY_LOADER["DataLoader<br/>batch_size, num_workers"]
        ENCODE_QRY["encode_embeddings()<br/>Generate query embeddings"]
        SAVE_QRY["Rank 0: Save to<br/>{dataset}_qry.pkl<br/>{dataset}_info.jsonl"]
        
        QRY_COLLATOR --> QRY_LOADER
        QRY_LOADER --> ENCODE_QRY
        ENCODE_QRY --> SAVE_QRY
    end
    
    subgraph "Candidate Encoding"
        CAND_COLLATOR["MultimodalEvalDataCollator<br/>encode_side='cand'"]
        CAND_LOADER["DataLoader<br/>batch_size, num_workers"]
        ENCODE_CAND["encode_embeddings()<br/>Generate candidate embeddings"]
        MAP_DICT["Create dict:<br/>{cand_id: embedding}"]
        SAVE_CAND["Rank 0: Save to<br/>{dataset}_tgt.pkl"]
        
        CAND_COLLATOR --> CAND_LOADER
        CAND_LOADER --> ENCODE_CAND
        ENCODE_CAND --> MAP_DICT
        MAP_DICT --> SAVE_CAND
    end
    
    subgraph "Scoring Rank 0 Only"
        LOAD_EMB["Load embeddings<br/>from disk"]
        COMPUTE_SIM["compute_similarity()<br/>torch.matmul(qry, cand.T)"]
        RANK_RESULTS["Sort by similarity<br/>Generate predictions"]
        CALC_METRICS["RankingMetrics.evaluate()<br/>hit, ndcg, precision, recall"]
        SAVE_RESULTS["Save scores.json<br/>Save predictions.jsonl"]
        
        LOAD_EMB --> COMPUTE_SIM
        COMPUTE_SIM --> RANK_RESULTS
        RANK_RESULTS --> CALC_METRICS
        CALC_METRICS --> SAVE_RESULTS
    end
    
    CHECK_CACHE -->|"No"| INSTANTIATE
    CHECK_CACHE -->|"Yes"| LOAD_EMB
    PAD_SPLIT --> QRY_COLLATOR
    PAD_SPLIT --> CAND_COLLATOR
    SAVE_QRY --> LOAD_EMB
    SAVE_CAND --> LOAD_EMB
    
    style ENCODE_QRY fill:#f9f9f9
    style ENCODE_CAND fill:#f9f9f9
    style COMPUTE_SIM fill:#f9f9f9
```

**Sources:** [src/evaluation/mmeb_v2/eval_embedding.py:107-389]()

### Configuration Loading

Each dataset configuration is loaded from YAML files (e.g., `image.yaml`, `video.yaml`) that specify dataset paths, metrics to compute, and evaluation type [src/evaluation/mmeb_v2/eval_embedding.py:159-160]().

If `data_basedir` is provided, the framework prepends it to relative paths in the configuration [src/evaluation/mmeb_v2/eval_embedding.py:177-180]().

### Caching Strategy

The framework implements three-level caching [src/evaluation/mmeb_v2/eval_embedding.py:169-175]():

| Cache File | Content | Purpose |
|------------|---------|---------|
| `{dataset}_qry` | Query embeddings (pickle) | Reuse query encodings |
| `{dataset}_tgt` | Candidate embeddings dict (pickle) | Reuse candidate encodings |
| `{dataset}_info.jsonl` | Query metadata (JSONL) | Ground truth labels |
| `{dataset}_score.json` | Computed metrics | Skip re-evaluation |
| `{dataset}_pred.jsonl` | Full rankings | Analysis and debugging |

Files are checked before processing, enabling incremental evaluation when adding new datasets [src/evaluation/mmeb_v2/eval_embedding.py:173-174]().

### Candidate Dictionary Structure

Candidate embeddings are stored as `{cand_id: embedding_vector}` dictionaries rather than arrays [src/evaluation/mmeb_v2/eval_embedding.py:264-266](). This enables efficient lookup during evaluation when `eval_type="local"` (per-query candidate sets) versus `eval_type="global"` (full corpus retrieval).

**Sources:** [src/evaluation/mmeb_v2/eval_embedding.py:163-272]()

## Similarity Computation

The framework supports two evaluation modes controlled by the `eval_type` configuration parameter:

### Global Retrieval Mode

When `eval_type="global"`, all queries are ranked against the complete candidate corpus [src/evaluation/mmeb_v2/eval_embedding.py:309-337]():

1. **Construct Candidate Matrix**: Convert the `cand_embed_dict` into a stacked numpy array `[Nc, D]`
2. **GPU Transfer**: Move query and candidate tensors to GPU
3. **Batch Similarity**: Compute `scores = torch.matmul(qry_tensor, cand_tensor.T)` producing `[Nq, Nc]` matrix
4. **Ranking**: Use `torch.sort(scores, dim=1, descending=True)` to get ranked candidate indices
5. **Cleanup**: Delete candidate tensor and call `torch.cuda.empty_cache()`

This mode is memory-efficient because it computes the full similarity matrix once rather than repeatedly.

### Local Ranking Mode

When `eval_type="local"`, each query is ranked against its specific candidate set [src/evaluation/mmeb_v2/eval_embedding.py:339-363]():

1. **Per-Query Loop**: Iterate through queries with their associated `cand_names`
2. **Lookup Embeddings**: Retrieve embeddings from `cand_embed_dict` for each candidate
3. **Single-Row Similarity**: Compute `sim_scores = model.compute_similarity(qry_vec.unsqueeze(0), cand_tensor)`
4. **Ranking**: Sort similarity scores to produce ranked candidate list

This mode is used for tasks where candidates are pre-filtered (e.g., image classification with fixed label set).

**Sources:** [src/evaluation/mmeb_v2/eval_embedding.py:302-364]()

## Model Wrapper Layer

The `MMEBEmbeddingModel` class wraps `Qwen3VLEmbedder` to provide additional functionality required for evaluation:

```mermaid
graph TB
    subgraph "MMEBEmbeddingModel"
        INIT["__init__()<br/>encoder: Qwen3VLEmbedder<br/>normalize: bool<br/>temperature: float"]
        
        subgraph "Core Methods"
            ENCODE_INPUT["encode_input()<br/>Handles dict/list inputs<br/>Calls encoder.process()"]
            POOLING["_pooling_last()<br/>Extract last non-pad token"]
            FORWARD["forward()<br/>Contrastive learning<br/>DDP gathering"]
            SIMILARITY["compute_similarity()<br/>torch.matmul(q_reps, p_reps.T)"]
        end
        
        subgraph "DDP Support"
            DIST_GATHER["_dist_gather()<br/>dist.all_gather()"]
            LOSS_SCALE["Loss scaling<br/>multiply by world_size"]
        end
        
        subgraph "Class Methods"
            LOAD["load()<br/>Factory method<br/>Initialize from checkpoint"]
            SAVE["save()<br/>Persist model & processor"]
        end
    end
    
    subgraph "Underlying Model"
        QWEN["Qwen3VLEmbedder<br/>model: Qwen2VLForConditionalGeneration<br/>processor: Qwen2VLProcessor"]
    end
    
    INIT --> QWEN
    ENCODE_INPUT --> QWEN
    POOLING --> ENCODE_INPUT
    FORWARD --> ENCODE_INPUT
    FORWARD --> DIST_GATHER
    FORWARD --> LOSS_SCALE
    SIMILARITY --> FORWARD
    LOAD --> INIT
    
    style ENCODE_INPUT fill:#f9f9f9
    style FORWARD fill:#f9f9f9
```

**Sources:** [src/evaluation/mmeb_v2/models.py:10-122]()

### Input Processing

The `encode_input()` method accepts two input formats [src/evaluation/mmeb_v2/models.py:57-77]():

1. **Preprocessed tensors**: When `input_ids` is present, directly forwards through the encoder and applies pooling
2. **Raw multimodal inputs**: Delegates to `embedder.process()` for tokenization and encoding

This dual-mode design supports both evaluation pipelines (using DataCollator) and direct inference.

### Pooling Strategy

The `_pooling_last()` method implements last-token pooling [src/evaluation/mmeb_v2/models.py:79-84]():

```python
last_pos = attention_mask.flip(dims=[1]).argmax(dim=1)
col = attention_mask.shape[1] - last_pos - 1
row = torch.arange(hidden_state.shape[0], device=hidden_state.device)
return hidden_state[row, col]
```

This extracts the final non-padded token's hidden state, which serves as the sentence embedding.

### Contrastive Training Support

The `forward()` method implements in-batch contrastive learning [src/evaluation/mmeb_v2/models.py:86-109]():

1. **Encode Query and Target**: Generate embeddings for both sides
2. **DDP Gathering**: Collect representations from all processes via `_dist_gather()`
3. **Similarity Matrix**: Compute `scores = torch.matmul(all_qry, all_tgt.T) / temperature`
4. **Target Generation**: Create labels assuming positive pairs are diagonal
5. **Loss Computation**: Apply cross-entropy loss, scaled by world_size for DDP

This enables fine-tuning on retrieval tasks with proper gradient accumulation across devices.

**Sources:** [src/evaluation/mmeb_v2/models.py:10-122]()

## Dataset Processing Integration

The evaluation framework delegates dataset-specific logic to the `AutoEvalPairDataset` registry system (documented in [Dataset Loaders](#5.2.2)). The evaluation script interacts with this layer through three operations:

### Dataset Instantiation

```python
full_eval_qry_dataset, corpus = AutoEvalPairDataset.instantiate(
    model_args=model_args, 
    data_args=data_args, 
    **task_config
)
```

This returns a HuggingFace `Dataset` object containing query samples and a separate corpus list [src/evaluation/mmeb_v2/eval_embedding.py:183-186]().

### Candidate Dataset Generation

```python
full_eval_cand_dataset = generate_cand_dataset(full_eval_qry_dataset, corpus)
```

The `generate_cand_dataset()` function creates a candidate dataset with appropriate metadata for the evaluation type [src/evaluation/mmeb_v2/eval_embedding.py:186]().

### Collation

The `MultimodalEvalDataCollator` handles tokenization and batching:

```python
eval_qry_collator = MultimodalEvalDataCollator(encode_side="qry")
```

The collator tokenizes text, processes images/videos, and creates batches with proper padding [src/evaluation/mmeb_v2/eval_embedding.py:207]().

**Sources:** [src/evaluation/mmeb_v2/eval_embedding.py:183-215]()

## Metric Computation

After generating ranked predictions, the framework computes retrieval metrics using the `RankingMetrics` class:

| Metric | Description | Use Case |
|--------|-------------|----------|
| `hit@k` | Binary hit rate at cutoff k | Recall-oriented tasks |
| `ndcg@k` | Normalized Discounted Cumulative Gain | Ranked relevance |
| `precision@k` | Precision at cutoff k | Precision-oriented tasks |
| `recall@k` | Recall at cutoff k | Coverage measurement |
| `f1@k` | Harmonic mean of precision and recall | Balanced evaluation |
| `map` | Mean Average Precision | Overall ranking quality |
| `mrr` | Mean Reciprocal Rank | First relevant position |

Metrics are computed from prediction dictionaries containing:

```python
{
    "prediction": [cand_id_1, cand_id_2, ...],  # Complete ranking
    "label": [rel_cand_id_1, rel_cand_id_2, ...],  # Ground truth
    "rel_scores": [score_1, score_2, ...]  # Optional graded relevance
}
```

The framework saves three output files per dataset [src/evaluation/mmeb_v2/eval_embedding.py:276-384]():

1. **`{dataset}_score.json`**: Aggregate metrics dictionary
2. **`{dataset}_pred.jsonl`**: Per-query predictions for analysis
3. **Cached embeddings**: Reusable for future evaluations

All file I/O operations are performed exclusively on rank 0 to prevent write conflicts [src/evaluation/mmeb_v2/eval_embedding.py:275-276]().

**Sources:** [src/evaluation/mmeb_v2/eval_embedding.py:366-384](), [examples/embedding.ipynb:134-147]()

## Execution Example

A complete evaluation run follows this sequence:

1. **Shell invocation**: `bash scripts/eval_embedding.sh` launches torchrun with DDP configuration
2. **Process initialization**: Each rank loads configuration and initializes distributed backend
3. **Model loading**: Rank 0 downloads, other ranks wait and load from cache
4. **Dataset iteration**: For each dataset in config YAML:
   - Check cache, skip if embeddings exist
   - Load and shard dataset across ranks
   - Encode queries and candidates in parallel
   - Rank 0 gathers embeddings and computes metrics
5. **Result persistence**: Save embeddings, scores, and predictions
6. **Cleanup**: Destroy process group and exit

The framework's distributed design enables evaluation of large-scale benchmarks (78 datasets, millions of samples) by parallelizing the computationally expensive embedding generation phase while centralizing the similarity computation and metric calculation on rank 0.

**Sources:** [src/evaluation/mmeb_v2/eval_embedding.py:107-391](), [examples/Qwen3VL_Multimodal_RAG.ipynb:1-582]()

---

