<!-- source: DeepWiki mcp.deepwiki.com · repo QwenLM/Qwen3-VL-Embedding · extra page Running Reranker Evaluation · fetched 2026-11-18 -->

# Running Reranker Evaluation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/embedding_vllm.ipynb](examples/embedding_vllm.ipynb)
- [examples/rerank_results/image_rerank_results.pkl](examples/rerank_results/image_rerank_results.pkl)
- [examples/rerank_results/text_rerank_results.pkl](examples/rerank_results/text_rerank_results.pkl)
- [examples/reranker.ipynb](examples/reranker.ipynb)
- [examples/reranker_template.jinja](examples/reranker_template.jinja)
- [examples/reranker_vllm.ipynb](examples/reranker_vllm.ipynb)
- [scripts/evaluation/mmeb_v2/eval_embedding.sh](scripts/evaluation/mmeb_v2/eval_embedding.sh)
- [scripts/evaluation/mmeb_v2/eval_reranker.sh](scripts/evaluation/mmeb_v2/eval_reranker.sh)

</details>



This page provides a step-by-step guide for running distributed reranker evaluation using the MMEB-V2 framework. This evaluation measures how well the reranker model scores and ranks candidate documents for retrieval tasks.

**Scope**: This guide covers the practical execution of reranker evaluation using [scripts/evaluation/mmeb_v2/eval_reranker.sh](). For information about downloading evaluation datasets, see [Evaluation Data Setup](#5.4.1). For information about using the reranker for inference, see [Reranking Documents](#4.1.2) and [vLLM Reranking](#4.2.2). For details on the evaluation framework architecture, see [Evaluation Framework Architecture](#5.2.1).

## Overview

Reranker evaluation differs from embedding evaluation in that it requires pre-computed embeddings and candidate sets from the embedding model. The reranker then scores these candidates to produce final rankings, which are evaluated against ground truth relevance judgments.

**Evaluation Flow**:

```mermaid
graph LR
    subgraph "Prerequisites"
        EMB_EVAL["Embedding Evaluation<br/>(eval_embedding.sh)"]
        EMB_OUTPUT["Embedding Outputs<br/>.pkl files"]
    end
    
    subgraph "Reranker Evaluation"
        SCRIPT["eval_reranker.sh"]
        CONFIG["Dataset Config<br/>image/video/visdoc_retrieval.yaml"]
        MODEL["Reranker Model<br/>Qwen3-VL-Reranker-2B/8B"]
    end
    
    subgraph "Execution"
        TORCHRUN["torchrun<br/>DDP Launch"]
        EVAL_MOD["src.evaluation.mmeb_v2.eval_reranker"]
        WORKERS["Worker Processes<br/>Per-GPU Processing"]
    end
    
    subgraph "Outputs"
        SCORES["Rerank Scores<br/>.json files"]
        GATHER["gather_results"]
        METRICS["Aggregated Metrics<br/>NDCG@10, MAP, MRR"]
    end
    
    EMB_EVAL --> EMB_OUTPUT
    EMB_OUTPUT --> SCRIPT
    CONFIG --> SCRIPT
    MODEL --> SCRIPT
    
    SCRIPT --> TORCHRUN
    TORCHRUN --> EVAL_MOD
    EVAL_MOD --> WORKERS
    
    WORKERS --> SCORES
    SCORES --> GATHER
    GATHER --> METRICS
```

Sources: [scripts/evaluation/mmeb_v2/eval_reranker.sh:1-157]()

## Prerequisites

Before running reranker evaluation, you must:

1. **Download evaluation datasets** (see [Evaluation Data Setup](#5.4.1))
2. **Run embedding evaluation** to generate candidate sets:
   ```bash
   bash scripts/evaluation/mmeb_v2/eval_embedding.sh \
       Qwen/Qwen3-VL-Embedding-2B \
       results/evaluation/mmeb_v2/Qwen3-VL-Embedding-2B
   ```
3. **Download the reranker model**:
   ```bash
   huggingface-cli download Qwen/Qwen3-VL-Reranker-2B --local-dir models/Qwen3-VL-Reranker-2B
   ```

Sources: [scripts/evaluation/mmeb_v2/eval_reranker.sh:45-67]()

## Reranker Evaluation Architecture

The reranker evaluation pipeline processes pre-computed candidate sets through the reranker model to produce relevance scores:

```mermaid
graph TB
    subgraph "Input Processing"
        EMB_PKL["Embedding Output<br/>encode_output_path/<modality>/*.pkl"]
        CONFIG_YAML["Dataset Config<br/>*_retrieval.yaml"]
        TOPK["Top-K Setting<br/>default: 100"]
    end
    
    subgraph "Data Loading"
        DATASET_LOADER["Dataset Loader"]
        CANDIDATE_FILTER["Filter to Top-K Candidates"]
        COLLATOR["MultimodalEvalDataCollator"]
    end
    
    subgraph "Model Processing"
        RERANKER["Qwen3VLForSequenceClassification"]
        TEMPLATE["reranker_template.jinja<br/>Query+Document Formatting"]
        FORWARD["Forward Pass"]
        SCORES_EXTRACT["Extract yes/no Probabilities"]
    end
    
    subgraph "Output Generation"
        SCORE_FILES["Per-Dataset Scores<br/>.json files"]
        RANK_LISTS["Reranked Results"]
        METRICS_CALC["Metrics Calculation<br/>NDCG, MAP, MRR"]
    end
    
    EMB_PKL --> CANDIDATE_FILTER
    CONFIG_YAML --> DATASET_LOADER
    TOPK --> CANDIDATE_FILTER
    
    DATASET_LOADER --> CANDIDATE_FILTER
    CANDIDATE_FILTER --> COLLATOR
    
    COLLATOR --> TEMPLATE
    TEMPLATE --> RERANKER
    RERANKER --> FORWARD
    FORWARD --> SCORES_EXTRACT
    
    SCORES_EXTRACT --> SCORE_FILES
    SCORE_FILES --> RANK_LISTS
    RANK_LISTS --> METRICS_CALC
```

Sources: [scripts/evaluation/mmeb_v2/eval_reranker.sh:88-132](), [examples/reranker_template.jinja:1-7]()

## Command-Line Arguments

The `eval_reranker.sh` script accepts two required positional arguments and uses environment variables for distributed configuration:

### Positional Arguments

| Argument | Description | Example |
|----------|-------------|---------|
| `model_path` | Path to reranker model (local or HuggingFace Hub) | `Qwen/Qwen3-VL-Reranker-2B` |
| `encode_output_path` | Path to embedding evaluation outputs | `results/evaluation/mmeb_v2/Qwen3-VL-Embedding-2B` |

### Environment Variables

| Variable | Default | Description |
|----------|---------|-------------|
| `CUDA_VISIBLE_DEVICES` | All GPUs | GPUs to use (e.g., `0,1,2,3`) |
| `MASTER_ADDR` | `localhost` | Master node address for multi-node |
| `MASTER_PORT` | `2277` | Communication port |
| `RANK` | `0` | Node rank (0 for master) |
| `WORLD_SIZE` | `1` | Total number of nodes |

### Script Configuration

The script configures these parameters internally at [scripts/evaluation/mmeb_v2/eval_reranker.sh:69-74]():

```bash
TOPK=100                                    # Number of candidates to rerank
BATCH_SIZE=16                               # Per-device batch size
MODALITIES=("image" "video" "visdoc")       # Modalities to evaluate
DATA_BASEDIR=data/evaluation/mmeb_v2        # Dataset directory
OUTPUT_BASEDIR=results/evaluation/mmeb_v2   # Output directory
```

Sources: [scripts/evaluation/mmeb_v2/eval_reranker.sh:14-74]()

## Running Single-Node Evaluation

### Basic Single-Node Execution

To run reranker evaluation on a single node with all available GPUs:

```bash
bash scripts/evaluation/mmeb_v2/eval_reranker.sh \
    Qwen/Qwen3-VL-Reranker-2B \
    results/evaluation/mmeb_v2/Qwen3-VL-Embedding-2B
```

This will:
1. Detect all available GPUs using `nvidia-smi`
2. Launch distributed evaluation across all GPUs using `torchrun`
3. Process image, video, and visual document modalities sequentially
4. Gather and aggregate results on the master process

### Specifying GPUs

To use specific GPUs (e.g., GPUs 0 and 1):

```bash
CUDA_VISIBLE_DEVICES=0,1 bash scripts/evaluation/mmeb_v2/eval_reranker.sh \
    Qwen/Qwen3-VL-Reranker-2B \
    results/evaluation/mmeb_v2/Qwen3-VL-Embedding-2B
```

### Using Local Models

To use a locally downloaded model:

```bash
bash scripts/evaluation/mmeb_v2/eval_reranker.sh \
    models/Qwen3-VL-Reranker-2B \
    results/evaluation/mmeb_v2/Qwen3-VL-Embedding-2B
```

Sources: [scripts/evaluation/mmeb_v2/eval_reranker.sh:31-83]()

## Distributed Execution Flow

The script executes `torchrun` for each modality with distributed configuration:

```mermaid
graph TB
    subgraph "Master Node (RANK=0)"
        SHELL_MASTER["eval_reranker.sh"]
        GPU0["GPU 0"]
        GPU1["GPU 1"]
        GATHER_MASTER["gather_results<br/>Aggregation"]
    end
    
    subgraph "Worker Node (RANK=1)"
        SHELL_WORKER["eval_reranker.sh"]
        GPU2["GPU 2"]
        GPU3["GPU 3"]
    end
    
    subgraph "Distributed Launch"
        TORCHRUN_M["torchrun<br/>--nproc_per_node=2<br/>--node_rank=0"]
        TORCHRUN_W["torchrun<br/>--nproc_per_node=2<br/>--node_rank=1"]
    end
    
    subgraph "Evaluation Module"
        EVAL_RERANKER["src.evaluation.mmeb_v2.eval_reranker"]
        DDP["PyTorch DDP<br/>NCCL Backend"]
        DATA_SPLIT["Data Sharding<br/>Per-Process"]
    end
    
    subgraph "Outputs"
        OUT_0["results/.../image/dataset_0.json"]
        OUT_1["results/.../image/dataset_1.json"]
        OUT_2["results/.../video/dataset_0.json"]
        OUT_3["results/.../visdoc/dataset_0.json"]
    end
    
    SHELL_MASTER --> TORCHRUN_M
    SHELL_WORKER --> TORCHRUN_W
    
    TORCHRUN_M --> EVAL_RERANKER
    TORCHRUN_W --> EVAL_RERANKER
    
    EVAL_RERANKER --> DDP
    DDP --> DATA_SPLIT
    
    DATA_SPLIT --> GPU0
    DATA_SPLIT --> GPU1
    DATA_SPLIT --> GPU2
    DATA_SPLIT --> GPU3
    
    GPU0 --> OUT_0
    GPU1 --> OUT_1
    GPU0 --> OUT_2
    GPU2 --> OUT_3
    
    OUT_0 --> GATHER_MASTER
    OUT_1 --> GATHER_MASTER
    OUT_2 --> GATHER_MASTER
    OUT_3 --> GATHER_MASTER
```

Sources: [scripts/evaluation/mmeb_v2/eval_reranker.sh:105-122]()

## Running Multi-Node Evaluation

For large-scale evaluation across multiple nodes:

### On Master Node (Rank 0)

```bash
MASTER_ADDR=192.168.1.100 \
MASTER_PORT=2277 \
RANK=0 \
WORLD_SIZE=2 \
bash scripts/evaluation/mmeb_v2/eval_reranker.sh \
    Qwen/Qwen3-VL-Reranker-2B \
    results/evaluation/mmeb_v2/Qwen3-VL-Embedding-2B
```

### On Worker Node (Rank 1)

```bash
MASTER_ADDR=192.168.1.100 \
MASTER_PORT=2277 \
RANK=1 \
WORLD_SIZE=2 \
bash scripts/evaluation/mmeb_v2/eval_reranker.sh \
    Qwen/Qwen3-VL-Reranker-2B \
    results/evaluation/mmeb_v2/Qwen3-VL-Embedding-2B
```

**Important**: 
- All nodes must have access to the same `encode_output_path` (e.g., via shared filesystem)
- The master node (rank 0) creates output directories and gathers final results
- Worker nodes participate in processing but skip result aggregation

Sources: [scripts/evaluation/mmeb_v2/eval_reranker.sh:50-62](), [scripts/evaluation/mmeb_v2/eval_reranker.sh:98-103]()

## The eval_reranker Module

The Python module `src.evaluation.mmeb_v2.eval_reranker` performs the actual evaluation. The `torchrun` command invokes it with these key arguments:

```bash
torchrun \
    --nproc_per_node=$GPU_COUNT \
    --nnodes=$WORLD_SIZE \
    --node_rank=$RANK \
    --master_addr=$MASTER_ADDR \
    --master_port=$MASTER_PORT \
    -m src.evaluation.mmeb_v2.eval_reranker \
    --per_device_eval_batch_size 16 \
    --model_name_or_path "Qwen/Qwen3-VL-Reranker-2B" \
    --dataset_config "scripts/evaluation/mmeb_v2/image_retrieval.yaml" \
    --encode_output_path "results/.../Qwen3-VL-Embedding-2B/image/" \
    --rerank_output_path "results/.../Qwen3-VL-Reranker-2B/image/" \
    --data_basedir "data/evaluation/mmeb_v2" \
    --topk 100
```

### Reranker Processing Flow

```mermaid
graph LR
    subgraph "Input"
        QUERY["Query"]
        CANDIDATES["Top-K Candidates<br/>from Embedding"]
    end
    
    subgraph "Template Application"
        JINJA["reranker_template.jinja"]
        INSTRUCT["Instruction"]
        FORMATTED["Formatted Prompt"]
    end
    
    subgraph "Model Inference"
        MODEL["Qwen3VLForSequenceClassification"]
        LOGITS["Classification Logits<br/>[no, yes]"]
        SOFTMAX["Softmax"]
        PROB["Relevance Score<br/>P(yes)"]
    end
    
    subgraph "Output"
        RANKING["Reranked List<br/>Sorted by P(yes)"]
    end
    
    QUERY --> JINJA
    CANDIDATES --> JINJA
    INSTRUCT --> JINJA
    
    JINJA --> FORMATTED
    FORMATTED --> MODEL
    
    MODEL --> LOGITS
    LOGITS --> SOFTMAX
    SOFTMAX --> PROB
    
    PROB --> RANKING
```

Sources: [scripts/evaluation/mmeb_v2/eval_reranker.sh:105-122](), [examples/reranker_template.jinja:1-7]()

## Template Format

The reranker uses a Jinja template to format query-document pairs. The template at [examples/reranker_template.jinja:1-7]() follows this structure:

```jinja
<|im_start|>system
Judge whether the Document meets the requirements based on the Query and the Instruct provided. Note that the answer can only be "yes" or "no".<|im_end|>
<|im_start|>user
<Instruct>: {{ instruction }}<Query>:{{ query_content }}
<Document>:{{ doc_content }}<|im_end|>
<|im_start|>assistant
{{ "" }}
```

The model generates logits for `["no", "yes"]` tokens, and the probability of `"yes"` serves as the relevance score.

Sources: [examples/reranker_template.jinja:1-7](), [examples/reranker_vllm.ipynb:99-106]()

## Output Structure

After evaluation completes, the output directory contains:

```
results/evaluation/mmeb_v2/Qwen3-VL-Reranker-2B/
├── image/
│   ├── dataset1_scores.json
│   ├── dataset2_scores.json
│   └── ...
├── video/
│   ├── dataset1_scores.json
│   └── ...
├── visdoc/
│   ├── dataset1_scores.json
│   └── ...
└── results.json  # Aggregated metrics (created by gather_results)
```

### Score File Format

Each `*_scores.json` file contains relevance scores for query-document pairs:

```json
{
  "dataset_name": "example_dataset",
  "scores": {
    "query_id_1": {
      "doc_id_1": 0.95,
      "doc_id_2": 0.82,
      "doc_id_3": 0.45
    },
    "query_id_2": {
      "doc_id_1": 0.73,
      "doc_id_2": 0.91
    }
  }
}
```

### Aggregated Results

The `gather_results` module produces `results.json` with metrics across all datasets:

```json
{
  "image": {
    "dataset1": {
      "NDCG@10": 0.7234,
      "MAP@10": 0.6891,
      "MRR@10": 0.7456,
      "Precision@1": 0.8123
    }
  },
  "video": { ... },
  "visdoc": { ... },
  "average": {
    "NDCG@10": 0.6987,
    "MAP@10": 0.6543
  }
}
```

Sources: [scripts/evaluation/mmeb_v2/eval_reranker.sh:134-154]()

## Result Gathering Process

The script automatically gathers results on the master node (rank 0):

```mermaid
graph TB
    subgraph "Individual Results"
        IMG["image/<br/>dataset_scores.json"]
        VID["video/<br/>dataset_scores.json"]
        DOC["visdoc/<br/>dataset_scores.json"]
    end
    
    subgraph "gather_results Module"
        LOAD["Load All Score Files"]
        COMPUTE["Compute Metrics<br/>NDCG, MAP, MRR, Precision, Recall"]
        AGGREGATE["Aggregate Across Datasets"]
    end
    
    subgraph "Final Output"
        RESULTS["results.json<br/>All Metrics"]
        SUMMARY["Console Output<br/>Tabulated Results"]
    end
    
    IMG --> LOAD
    VID --> LOAD
    DOC --> LOAD
    
    LOAD --> COMPUTE
    COMPUTE --> AGGREGATE
    
    AGGREGATE --> RESULTS
    AGGREGATE --> SUMMARY
```

The gathering happens at [scripts/evaluation/mmeb_v2/eval_reranker.sh:145-147]():

```bash
python -m src.evaluation.mmeb_v2.gather_results \
    "$BASE_OUTPUT_PATH" \
    --output_dir "$BASE_OUTPUT_PATH"
```

Sources: [scripts/evaluation/mmeb_v2/eval_reranker.sh:134-154]()

## Evaluation Parameters

### Top-K Configuration

The `TOPK` variable controls how many candidates are reranked per query. Default is 100 at [scripts/evaluation/mmeb_v2/eval_reranker.sh:69]():

```bash
TOPK=100  # Rerank top 100 candidates from embedding retrieval
```

Increasing `TOPK` evaluates more candidates but increases computation time.

### Batch Size

The `BATCH_SIZE` variable controls per-device batch size at [scripts/evaluation/mmeb_v2/eval_reranker.sh:70]():

```bash
BATCH_SIZE=16  # Process 16 query-document pairs per GPU
```

Adjust based on GPU memory:
- **2B model**: 16-32 on 24GB GPUs, 32-64 on 40GB+ GPUs
- **8B model**: 8-16 on 40GB GPUs, 16-24 on 80GB GPUs

### Modality Selection

Modify the `MODALITIES` array to evaluate specific modalities at [scripts/evaluation/mmeb_v2/eval_reranker.sh:71]():

```bash
# Evaluate all modalities (default)
MODALITIES=("image" "video" "visdoc")

# Evaluate only images
MODALITIES=("image")

# Evaluate images and videos
MODALITIES=("image" "video")
```

Sources: [scripts/evaluation/mmeb_v2/eval_reranker.sh:69-74]()

## Monitoring Execution

The script provides detailed progress information:

### Startup Information

```
==> Environment
Python location: /path/to/python
Python version: Python 3.11.x

==> Distributed Training Configuration
MASTER_ADDR: localhost
MASTER_PORT: 2277
RANK: 0
WORLD_SIZE: 1

Using 8 GPUs per node: 0,1,2,3,4,5,6,7
Total GPUs across all nodes: 8

=================================================
🚀 Processing Model: Qwen/Qwen3-VL-Reranker-2B
🚀 Encode Output Path: results/.../Qwen3-VL-Embedding-2B
   Output Base: results/.../Qwen3-VL-Reranker-2B
=================================================
```

### Per-Modality Progress

```
-------------------------------------------------
  - Modality: image
  - Output Path: results/.../Qwen3-VL-Reranker-2B/image/
  - Executing command on node 0...
  - ✅ Done on node 0.
-------------------------------------------------

-------------------------------------------------
  - Modality: video
  - Output Path: results/.../Qwen3-VL-Reranker-2B/video/
  - Executing command on node 0...
  - ✅ Done on node 0.
-------------------------------------------------
```

### Result Gathering

```
=================================================
📊 Gathering evaluation results...
=================================================
✅ Results gathered successfully.
```

Sources: [scripts/evaluation/mmeb_v2/eval_reranker.sh:6-26](), [scripts/evaluation/mmeb_v2/eval_reranker.sh:78-157]()

## Troubleshooting

### Common Issues

#### Missing Embedding Outputs

**Error**: `FileNotFoundError: encode_output_path not found`

**Solution**: Run embedding evaluation first (see [Running Embedding Evaluation](#5.4.2)):
```bash
bash scripts/evaluation/mmeb_v2/eval_embedding.sh \
    Qwen/Qwen3-VL-Embedding-2B \
    results/evaluation/mmeb_v2/Qwen3-VL-Embedding-2B
```

#### CUDA Out of Memory

**Error**: `CUDA out of memory`

**Solution**: Reduce batch size at [scripts/evaluation/mmeb_v2/eval_reranker.sh:70]():
```bash
BATCH_SIZE=8  # or 4 for very large models
```

#### Multi-Node Communication Timeout

**Error**: `TimeoutError: Distributed initialization failed`

**Solution**: Verify network configuration:
- Ensure `MASTER_ADDR` is reachable from all nodes
- Check firewall allows traffic on `MASTER_PORT`
- Verify `RANK` is unique for each node
- Ensure `WORLD_SIZE` matches total number of nodes

#### Inconsistent Results Across Nodes

**Cause**: Different nodes accessing different data or checkpoints

**Solution**: 
- Use shared filesystem for `encode_output_path` and model checkpoints
- Verify all nodes see the same files: `ls -l <path>` on each node
- Synchronize nodes before execution: `sleep 2` is added at [scripts/evaluation/mmeb_v2/eval_reranker.sh:103]()

Sources: [scripts/evaluation/mmeb_v2/eval_reranker.sh:98-132]()

## Performance Optimization

### Maximizing Throughput

1. **Use all available GPUs**: Don't set `CUDA_VISIBLE_DEVICES` unless you need to limit GPUs
2. **Maximize batch size**: Increase `BATCH_SIZE` until you hit GPU memory limits
3. **Enable Flash Attention**: Reranker models use Flash Attention by default for 2-3x speedup
4. **Multi-node scaling**: Add more nodes with `WORLD_SIZE` for near-linear scaling

### Estimated Timing

Approximate evaluation time for full MMEB-V2 (all modalities):

| Configuration | Time per Modality | Total Time (3 modalities) |
|---------------|-------------------|---------------------------|
| 1x 40GB GPU | ~45-60 minutes | ~2.5-3 hours |
| 8x 40GB GPUs | ~8-10 minutes | ~25-30 minutes |
| 8x 80GB GPUs | ~6-8 minutes | ~18-24 minutes |
| 2 nodes × 8 GPUs | ~4-5 minutes | ~12-15 minutes |

*Times for Qwen3-VL-Reranker-2B. The 8B model takes approximately 1.5-2x longer.*

Sources: [scripts/evaluation/mmeb_v2/eval_reranker.sh:105-122]()

## Comparing Reranker vs Embedding Performance

After running both embedding and reranker evaluation, you can compare results:

```bash
# Run embedding evaluation
bash scripts/evaluation/mmeb_v2/eval_embedding.sh \
    Qwen/Qwen3-VL-Embedding-2B \
    results/evaluation/mmeb_v2/Qwen3-VL-Embedding-2B

# Run reranker evaluation
bash scripts/evaluation/mmeb_v2/eval_reranker.sh \
    Qwen/Qwen3-VL-Reranker-2B \
    results/evaluation/mmeb_v2/Qwen3-VL-Embedding-2B

# Compare results
cat results/evaluation/mmeb_v2/Qwen3-VL-Embedding-2B/results.json
cat results/evaluation/mmeb_v2/Qwen3-VL-Reranker-2B/results.json
```

Typical performance improvement from reranking:
- **NDCG@10**: +3-8 points absolute improvement
- **MAP@10**: +2-6 points absolute improvement  
- **MRR@10**: +2-5 points absolute improvement

The reranker provides the most improvement on difficult queries where the embedding model's top candidates include both relevant and irrelevant documents.

Sources: [scripts/evaluation/mmeb_v2/eval_reranker.sh:1-157]()

---

