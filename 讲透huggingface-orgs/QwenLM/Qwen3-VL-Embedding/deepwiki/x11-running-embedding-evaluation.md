<!-- source: DeepWiki mcp.deepwiki.com · repo QwenLM/Qwen3-VL-Embedding · extra page Running Embedding Evaluation · fetched 2026-11-18 -->

# Running Embedding Evaluation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/Qwen3VL_Multimodal_RAG.ipynb](examples/Qwen3VL_Multimodal_RAG.ipynb)
- [examples/embedding.ipynb](examples/embedding.ipynb)
- [scripts/evaluation/mmeb_v2/eval_embedding.sh](scripts/evaluation/mmeb_v2/eval_embedding.sh)
- [src/evaluation/mmeb_v2/eval_embedding.py](src/evaluation/mmeb_v2/eval_embedding.py)

</details>



This page provides a step-by-step guide for running distributed embedding evaluation on the MMEB-V2 benchmark using the `eval_embedding.sh` script and underlying `eval_embedding.py` module. This covers the practical execution of embedding model evaluation, including distributed setup, command-line usage, and output file formats.

For information about downloading and preparing evaluation datasets, see [Evaluation Data Setup](#5.4.1). For reranker evaluation, see [Running Reranker Evaluation](#5.4.3). For architectural details of the evaluation framework, see [Evaluation Framework Architecture](#5.2.1).

## Overview of Embedding Evaluation Workflow

The embedding evaluation process is orchestrated by [scripts/evaluation/mmeb_v2/eval_embedding.sh]() which spawns distributed processes using `torchrun`. Each process runs [src/evaluation/mmeb_v2/eval_embedding.py]() to encode queries and candidates, compute similarity scores, and calculate ranking metrics.

```mermaid
graph TB
    USER["User executes<br/>eval_embedding.sh"]
    SHELL["eval_embedding.sh<br/>Shell Orchestrator"]
    
    subgraph "Distributed Launch"
        TORCHRUN["torchrun<br/>--nproc_per_node<br/>--nnodes<br/>--node_rank"]
        
        subgraph "Per-Process Execution"
            INIT["DDP Initialization<br/>dist.init_process_group()"]
            LOAD_MODEL["MMEBEmbeddingModel.load()<br/>[eval_embedding.py:131-155]"]
            LOAD_DATA["AutoEvalPairDataset.instantiate()<br/>[eval_embedding.py:183-186]"]
            
            subgraph "Encoding Phase"
                ENCODE_Q["encode_embeddings()<br/>encode_side='qry'<br/>[eval_embedding.py:40-105]"]
                ENCODE_C["encode_embeddings()<br/>encode_side='cand'<br/>[eval_embedding.py:40-105]"]
                GATHER["dist.all_gather()<br/>[eval_embedding.py:88-94]"]
            end
            
            subgraph "Scoring Phase (Rank 0 Only)"
                LOAD_EMB["Load .pkl embeddings<br/>[eval_embedding.py:295-298]"]
                COMPUTE["model.compute_similarity()<br/>[eval_embedding.py:317]"]
                METRICS["RankingMetrics.evaluate()<br/>[eval_embedding.py:368-369]"]
            end
        end
    end
    
    RESULTS["gather_results<br/>Aggregate JSON outputs"]
    OUTPUT["Output Files:<br/>*_qry.pkl<br/>*_tgt.pkl<br/>*_score.json<br/>*_pred.jsonl"]
    
    USER --> SHELL
    SHELL --> |"Loop over modalities"| TORCHRUN
    TORCHRUN --> INIT
    INIT --> LOAD_MODEL
    LOAD_MODEL --> LOAD_DATA
    LOAD_DATA --> ENCODE_Q
    ENCODE_Q --> ENCODE_C
    ENCODE_Q --> GATHER
    ENCODE_C --> GATHER
    GATHER --> LOAD_EMB
    LOAD_EMB --> COMPUTE
    COMPUTE --> METRICS
    METRICS --> OUTPUT
    SHELL --> |"Rank 0 only"| RESULTS
    OUTPUT --> RESULTS
```

**Sources:** [scripts/evaluation/mmeb_v2/eval_embedding.sh:1-152](), [src/evaluation/mmeb_v2/eval_embedding.py:107-391]()

## Command-Line Usage

### Basic Single-Node Execution

The simplest usage runs evaluation on a single machine with all available GPUs:

```bash
bash scripts/evaluation/mmeb_v2/eval_embedding.sh <model_path>
```

**Example:**
```bash
bash scripts/evaluation/mmeb_v2/eval_embedding.sh Qwen/Qwen3-VL-Embedding-2B
```

The script automatically detects available GPUs and uses all of them. If you want to restrict GPU usage, set `CUDA_VISIBLE_DEVICES`:

```bash
CUDA_VISIBLE_DEVICES=0,1,2,3 bash scripts/evaluation/mmeb_v2/eval_embedding.sh Qwen/Qwen3-VL-Embedding-2B
```

**Sources:** [scripts/evaluation/mmeb_v2/eval_embedding.sh:45-63](), [scripts/evaluation/mmeb_v2/eval_embedding.sh:31-40]()

### Multi-Node Distributed Execution

For evaluation across multiple machines, configure distributed environment variables on each node:

**On Master Node (Rank 0):**
```bash
MASTER_ADDR=192.168.1.100 \
MASTER_PORT=2277 \
RANK=0 \
WORLD_SIZE=2 \
bash scripts/evaluation/mmeb_v2/eval_embedding.sh Qwen/Qwen3-VL-Embedding-8B
```

**On Worker Node (Rank 1):**
```bash
MASTER_ADDR=192.168.1.100 \
MASTER_PORT=2277 \
RANK=1 \
WORLD_SIZE=2 \
bash scripts/evaluation/mmeb_v2/eval_embedding.sh Qwen/Qwen3-VL-Embedding-8B
```

| Environment Variable | Description | Default |
|---------------------|-------------|---------|
| `MASTER_ADDR` | IP address of the master node | `localhost` |
| `MASTER_PORT` | Communication port for DDP | `2277` |
| `RANK` | Current node's rank (0-indexed) | `0` |
| `WORLD_SIZE` | Total number of nodes | `1` |

**Sources:** [scripts/evaluation/mmeb_v2/eval_embedding.sh:14-26](), [scripts/evaluation/mmeb_v2/eval_embedding.sh:56-61]()

## Evaluation Configuration

### Modalities and Dataset Configs

The evaluation script processes three modalities in sequence, each configured by a YAML file:

```mermaid
graph LR
    SHELL["eval_embedding.sh"]
    
    subgraph "Modality Loop"
        IMG["image.yaml<br/>Classification, QA,<br/>Text-to-Image,<br/>Image-to-Text"]
        VID["video.yaml<br/>ActivityNet, DiDeMo,<br/>EgoSchema, etc."]
        DOC["visdoc.yaml<br/>Document retrieval<br/>tasks"]
    end
    
    OUTPUT["results/evaluation/mmeb_v2/<br/>{model_name}/{modality}/"]
    
    SHELL --> |"MODALITY in (image, video, visdoc)"| IMG
    SHELL --> |"Loop iteration"| VID
    SHELL --> |"Loop iteration"| DOC
    
    IMG --> OUTPUT
    VID --> OUTPUT
    DOC --> OUTPUT
```

The modalities are defined at [scripts/evaluation/mmeb_v2/eval_embedding.sh:69]():

```bash
MODALITIES=("image" "video" "visdoc")
```

Each YAML config file (e.g., `scripts/evaluation/mmeb_v2/image.yaml`) contains dataset definitions with metadata like `data_path`, `image_root`, `eval_type`, and `metrics`.

**Sources:** [scripts/evaluation/mmeb_v2/eval_embedding.sh:69-72](), [scripts/evaluation/mmeb_v2/eval_embedding.sh:85-127]()

### Batch Size and Performance Tuning

The per-device batch size defaults to 16, controlled at [scripts/evaluation/mmeb_v2/eval_embedding.sh:68](). You can modify this based on GPU memory:

| Model Size | Recommended Batch Size | GPU Memory |
|-----------|----------------------|------------|
| 2B | 16-32 | 24GB+ |
| 8B | 8-16 | 40GB+ |

The batch size is passed to the Python script via `--per_device_eval_batch_size` at [scripts/evaluation/mmeb_v2/eval_embedding.sh:110]().

**Sources:** [scripts/evaluation/mmeb_v2/eval_embedding.sh:68](), [scripts/evaluation/mmeb_v2/eval_embedding.sh:101-114]()

## Distributed Execution Architecture

The evaluation uses PyTorch Distributed Data Parallel (DDP) with the NCCL backend for efficient multi-GPU and multi-node execution.

```mermaid
graph TB
    subgraph "Initialization Phase"
        ENV["Environment Setup<br/>LOCAL_RANK, RANK,<br/>WORLD_SIZE<br/>[eval_embedding.py:108-115]"]
        DDP_INIT["dist.init_process_group()<br/>backend='nccl'<br/>timeout=60min<br/>[eval_embedding.py:112]"]
        CUDA["torch.cuda.set_device(local_rank)<br/>[eval_embedding.py:110]"]
    end
    
    subgraph "Model Loading Strategy"
        RANK0_LOAD["Rank 0: Load model<br/>MMEBEmbeddingModel.load()<br/>[eval_embedding.py:131-139]"]
        BARRIER1["torch.distributed.barrier()<br/>[eval_embedding.py:142-143]"]
        OTHER_LOAD["Rank N: Load from cache<br/>with random sleep<br/>[eval_embedding.py:146-155]"]
    end
    
    subgraph "Data Splitting"
        PAD["pad_dataset_to_divisible()<br/>Ensure divisibility by world_size<br/>[eval_embedding.py:26-36]"]
        SPLIT["split_dataset_by_node()<br/>Assign shard to each rank<br/>[eval_embedding.py:193-194]"]
    end
    
    subgraph "Encoding with Synchronization"
        LOCAL_ENC["Each rank: encode_embeddings()<br/>Process local shard<br/>[eval_embedding.py:55-73]"]
        ALL_GATHER["dist.all_gather()<br/>Collect embeddings from all ranks<br/>[eval_embedding.py:88-94]"]
        TRUNCATE["Rank 0: Truncate padding<br/>Return original dataset size<br/>[eval_embedding.py:100-101]"]
    end
    
    ENV --> DDP_INIT
    DDP_INIT --> CUDA
    CUDA --> RANK0_LOAD
    RANK0_LOAD --> BARRIER1
    BARRIER1 --> OTHER_LOAD
    OTHER_LOAD --> PAD
    PAD --> SPLIT
    SPLIT --> LOCAL_ENC
    LOCAL_ENC --> ALL_GATHER
    ALL_GATHER --> TRUNCATE
```

### Key Distributed Components

**Process Group Initialization**
[src/evaluation/mmeb_v2/eval_embedding.py:111-112]() initializes the DDP process group with a 60-minute timeout:
```python
dist.init_process_group(backend="nccl", timeout=timedelta(minutes=60))
```

**Dataset Padding and Sharding**
To ensure even distribution across GPUs, datasets are padded to be divisible by `world_size` at [src/evaluation/mmeb_v2/eval_embedding.py:26-36](). Each rank then receives a shard via `split_dataset_by_node` at [src/evaluation/mmeb_v2/eval_embedding.py:193-194]().

**Collective Communication**
After local encoding, `dist.all_gather` at [src/evaluation/mmeb_v2/eval_embedding.py:88-94]() synchronizes embeddings across all ranks. Only rank 0 saves the final results.

**Sources:** [src/evaluation/mmeb_v2/eval_embedding.py:107-156](), [src/evaluation/mmeb_v2/eval_embedding.py:26-36](), [src/evaluation/mmeb_v2/eval_embedding.py:87-105]()

## Encoding Process

The encoding phase generates embeddings for queries and candidates separately using the `encode_embeddings` function.

```mermaid
graph TB
    subgraph "Query Encoding"
        QRY_DS["eval_qry_dataset<br/>Distributed shard<br/>[eval_embedding.py:193]"]
        QRY_COLLATOR["MultimodalEvalDataCollator<br/>encode_side='qry'<br/>[eval_embedding.py:207]"]
        QRY_LOADER["DataLoader<br/>batch_size, shuffle=False<br/>[eval_embedding.py:208-215]"]
        QRY_ENCODE["encode_embeddings()<br/>model.encode_input()<br/>[eval_embedding.py:216-222]"]
        QRY_OUTPUT["{dataset_name}_qry.pkl<br/>numpy array [Nq, D]<br/>{dataset_name}_info.jsonl<br/>metadata per query"]
    end
    
    subgraph "Candidate Encoding"
        CAND_DS["eval_cand_dataset<br/>generate_cand_dataset()<br/>[eval_embedding.py:186]"]
        CAND_COLLATOR["MultimodalEvalDataCollator<br/>encode_side='cand'<br/>[eval_embedding.py:243]"]
        CAND_LOADER["DataLoader<br/>batch_size, shuffle=False<br/>[eval_embedding.py:244-251]"]
        CAND_ENCODE["encode_embeddings()<br/>model.encode_input()<br/>[eval_embedding.py:252-258]"]
        CAND_OUTPUT["{dataset_name}_tgt.pkl<br/>Dict: cand_id -> embedding<br/>[eval_embedding.py:264-268]"]
    end
    
    QRY_DS --> QRY_COLLATOR
    QRY_COLLATOR --> QRY_LOADER
    QRY_LOADER --> QRY_ENCODE
    QRY_ENCODE --> QRY_OUTPUT
    
    CAND_DS --> CAND_COLLATOR
    CAND_COLLATOR --> CAND_LOADER
    CAND_LOADER --> CAND_ENCODE
    CAND_ENCODE --> CAND_OUTPUT
```

### Encode Function Details

The `encode_embeddings` function at [src/evaluation/mmeb_v2/eval_embedding.py:39-105]() performs the following:

1. **Local Encoding:** Each rank processes its data shard with `model.encode_input()` at [src/evaluation/mmeb_v2/eval_embedding.py:70]()
2. **Autocast:** Uses `torch.autocast(dtype=torch.bfloat16)` for memory efficiency at [src/evaluation/mmeb_v2/eval_embedding.py:69]()
3. **Metadata Collection:** Stores ground truth labels and candidate IDs at [src/evaluation/mmeb_v2/eval_embedding.py:76-79]()
4. **DDP Gathering:** Synchronizes results with `dist.all_gather` at [src/evaluation/mmeb_v2/eval_embedding.py:88-94]()
5. **Padding Removal:** Truncates to original dataset size at [src/evaluation/mmeb_v2/eval_embedding.py:100-101]()

**Progress Monitoring:**
Only the main process (LOCAL_RANK=0) displays a tqdm progress bar, controlled at [src/evaluation/mmeb_v2/eval_embedding.py:61-66]().

**Sources:** [src/evaluation/mmeb_v2/eval_embedding.py:39-105](), [src/evaluation/mmeb_v2/eval_embedding.py:204-238](), [src/evaluation/mmeb_v2/eval_embedding.py:240-272]()

## Similarity Computation and Ranking

After encoding, rank 0 computes similarity scores and rankings. The evaluation supports two modes: global retrieval and local ranking.

```mermaid
graph TB
    LOAD_QRY["Load query embeddings<br/>pickle.load(qry_pkl)<br/>[eval_embedding.py:295-296]"]
    LOAD_CAND["Load candidate embeddings<br/>pickle.load(tgt_pkl)<br/>[eval_embedding.py:297-298]"]
    LOAD_INFO["Load metadata<br/>json.loads(info.jsonl)<br/>[eval_embedding.py:300]"]
    
    TO_TENSOR["Convert to torch tensors<br/>.to(device)<br/>[eval_embedding.py:306]"]
    
    CHECK_TYPE{"eval_type<br/>from YAML config<br/>[eval_embedding.py:308]"}
    
    subgraph "Global Retrieval"
        GLOBAL_EMBED["Stack all candidate embeddings<br/>cand_tensor [Nc, D]<br/>[eval_embedding.py:311-313]"]
        GLOBAL_SIM["model.compute_similarity()<br/>scores [Nq, Nc]<br/>[eval_embedding.py:317]"]
        GLOBAL_SORT["torch.sort(descending=True)<br/>ranked_indices<br/>[eval_embedding.py:319]"]
    end
    
    subgraph "Local Ranking"
        LOCAL_LOOP["For each query"]
        LOCAL_CAND["Get candidate subset<br/>from gt_info['cand_names']<br/>[eval_embedding.py:345-347]"]
        LOCAL_SIM["model.compute_similarity()<br/>sim_scores [1, Nc]<br/>[eval_embedding.py:351]"]
        LOCAL_SORT["torch.sort(descending=True)<br/>ranked_idx<br/>[eval_embedding.py:352]"]
    end
    
    METRICS["RankingMetrics.evaluate()<br/>NDCG, MAP, MRR, etc.<br/>[eval_embedding.py:368-369]"]
    SAVE_SCORE["{dataset_name}_score.json<br/>Metrics dictionary<br/>[eval_embedding.py:375-376]"]
    SAVE_PRED["{dataset_name}_pred.jsonl<br/>Predictions per query<br/>[eval_embedding.py:379-381]"]
    
    LOAD_QRY --> TO_TENSOR
    LOAD_CAND --> TO_TENSOR
    LOAD_INFO --> CHECK_TYPE
    TO_TENSOR --> CHECK_TYPE
    
    CHECK_TYPE --> |"eval_type='global'"| GLOBAL_EMBED
    GLOBAL_EMBED --> GLOBAL_SIM
    GLOBAL_SIM --> GLOBAL_SORT
    GLOBAL_SORT --> METRICS
    
    CHECK_TYPE --> |"eval_type='local'"| LOCAL_LOOP
    LOCAL_LOOP --> LOCAL_CAND
    LOCAL_CAND --> LOCAL_SIM
    LOCAL_SIM --> LOCAL_SORT
    LOCAL_SORT --> METRICS
    
    METRICS --> SAVE_SCORE
    METRICS --> SAVE_PRED
```

### Global vs. Local Evaluation

**Global Retrieval** (default): Each query ranks against all candidates in the corpus. The similarity matrix has shape `[num_queries, num_candidates]`. This is used for most retrieval tasks at [src/evaluation/mmeb_v2/eval_embedding.py:309-337]().

**Local Ranking**: Each query ranks against a pre-defined candidate set specified in `gt_info['cand_names']`. This is more memory-efficient and used for classification-like tasks at [src/evaluation/mmeb_v2/eval_embedding.py:339-364]().

The mode is determined by the `eval_type` field in the dataset YAML configuration.

**Sources:** [src/evaluation/mmeb_v2/eval_embedding.py:274-384](), [src/evaluation/mmeb_v2/eval_embedding.py:308-364]()

## Output Files

The evaluation generates multiple output files per dataset:

| File Pattern | Description | Format | Location |
|-------------|-------------|--------|----------|
| `{dataset}_qry.pkl` | Query embeddings | Pickle: numpy array `[Nq, D]` | [eval_embedding.py:227-228]() |
| `{dataset}_tgt.pkl` | Candidate embeddings | Pickle: Dict `{cand_id: embedding}` | [eval_embedding.py:267-268]() |
| `{dataset}_info.jsonl` | Query metadata | JSONL: ground truth labels, cand_names | [eval_embedding.py:231-233]() |
| `{dataset}_score.json` | Evaluation metrics | JSON: NDCG, MAP, MRR, Hit, etc. | [eval_embedding.py:375-376]() |
| `{dataset}_pred.jsonl` | Prediction rankings | JSONL: complete ranked candidate lists | [eval_embedding.py:379-381]() |

### Output Directory Structure

```
results/evaluation/mmeb_v2/
└── {model_name}/
    ├── image/
    │   ├── imagenet_qry.pkl
    │   ├── imagenet_tgt.pkl
    │   ├── imagenet_info.jsonl
    │   ├── imagenet_score.json
    │   ├── imagenet_pred.jsonl
    │   └── ...
    ├── video/
    │   ├── activitynetqa_qry.pkl
    │   └── ...
    ├── visdoc/
    │   └── ...
    └── summary.json  # Generated by gather_results
```

The base output path is constructed at [scripts/evaluation/mmeb_v2/eval_embedding.sh:74]():
```bash
BASE_OUTPUT_PATH="$OUTPUT_BASEDIR/$MODEL_BASENAME"
```

**Sources:** [scripts/evaluation/mmeb_v2/eval_embedding.sh:72-80](), [src/evaluation/mmeb_v2/eval_embedding.py:169-171](), [src/evaluation/mmeb_v2/eval_embedding.py:224-233](), [src/evaluation/mmeb_v2/eval_embedding.py:260-269](), [src/evaluation/mmeb_v2/eval_embedding.py:375-381]()

## Results Aggregation

After all modalities complete, rank 0 runs the `gather_results` module to aggregate scores across datasets:

```bash
python -m src.evaluation.mmeb_v2.gather_results \
    "$BASE_OUTPUT_PATH" \
    --output_dir "$BASE_OUTPUT_PATH"
```

This script is invoked at [scripts/evaluation/mmeb_v2/eval_embedding.sh:140-142]() and produces a `summary.json` file containing average scores across all datasets.

**Sources:** [scripts/evaluation/mmeb_v2/eval_embedding.sh:129-149]()

## Caching and Resumption

The evaluation script implements intelligent caching to avoid redundant computation:

1. **Embedding Cache:** If `{dataset}_qry.pkl` and `{dataset}_tgt.pkl` exist, encoding is skipped at [src/evaluation/mmeb_v2/eval_embedding.py:173-174]()
2. **Score Cache:** If both `{dataset}_score.json` and `{dataset}_pred.jsonl` exist and are valid, scoring is skipped at [src/evaluation/mmeb_v2/eval_embedding.py:280-291]()

This allows for:
- Resuming interrupted evaluations
- Re-computing scores with different metrics without re-encoding
- Sharing embeddings across multiple evaluation runs

To force re-computation, delete the relevant cache files before running the script.

**Sources:** [src/evaluation/mmeb_v2/eval_embedding.py:173-174](), [src/evaluation/mmeb_v2/eval_embedding.py:279-292]()

## Troubleshooting

### Common Issues

**Out of Memory (OOM)**
- Reduce `BATCH_SIZE` in [scripts/evaluation/mmeb_v2/eval_embedding.sh:68]()
- Reduce number of GPUs with `CUDA_VISIBLE_DEVICES`
- Use 2B model instead of 8B

**DDP Timeout**
- Increase timeout in [src/evaluation/mmeb_v2/eval_embedding.py:112]()
- Check network connectivity between nodes
- Verify firewall allows traffic on `MASTER_PORT`

**NCCL Errors**
- Ensure all nodes have identical CUDA and NCCL versions
- Verify `MASTER_ADDR` is reachable from all worker nodes
- Check that `RANK` and `WORLD_SIZE` are correctly set

**Dataset Loading Failures**
- Verify datasets are downloaded (see [Evaluation Data Setup](#5.4.1))
- Check that `DATA_BASEDIR` in [scripts/evaluation/mmeb_v2/eval_embedding.sh:71]() points to correct location
- Review error messages at [src/evaluation/mmeb_v2/eval_embedding.py:197-202]()

**Sources:** [scripts/evaluation/mmeb_v2/eval_embedding.sh:68](), [src/evaluation/mmeb_v2/eval_embedding.py:112](), [src/evaluation/mmeb_v2/eval_embedding.py:197-202]()

---

