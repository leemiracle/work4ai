<!-- source: DeepWiki mcp.deepwiki.com · repo EleutherAI/pythia · page 4 Configuration Reference · fetched 2026-11-18 -->

# Configuration Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [models/1.4B/pythia-1.4b-deduped.yml](models/1.4B/pythia-1.4b-deduped.yml)
- [models/1.4B/pythia-1.4b.yml](models/1.4B/pythia-1.4b.yml)
- [models/12B/pythia-12b-deduped.yml](models/12B/pythia-12b-deduped.yml)
- [models/12B/pythia-12b.yml](models/12B/pythia-12b.yml)
- [models/14M/pythia-14m.yml](models/14M/pythia-14m.yml)
- [models/160M/pythia-160m-deduped.yml](models/160M/pythia-160m-deduped.yml)
- [models/160M/pythia-160m.yml](models/160M/pythia-160m.yml)
- [models/1B/pythia-1b-deduped.yml](models/1B/pythia-1b-deduped.yml)
- [models/1B/pythia-1b.yml](models/1B/pythia-1b.yml)
- [models/2.8B/pythia-2.8b-deduped.yml](models/2.8B/pythia-2.8b-deduped.yml)
- [models/2.8B/pythia-2.8b.yml](models/2.8B/pythia-2.8b.yml)
- [models/31M/pythia-31m.yml](models/31M/pythia-31m.yml)
- [models/410M/pythia-410m-deduped.yml](models/410M/pythia-410m-deduped.yml)
- [utils/dummy_config.yml](utils/dummy_config.yml)

</details>



This page provides a comprehensive reference for all configuration options used in Pythia models. It documents the structure and parameters of the YAML configuration files that define model architecture, training hyperparameters, parallelism strategies, and other critical settings for training and using Pythia models. For information about model architecture details, see [Model Architecture](#1.1), and for training methodology, see [Training Methodology](#1.2).

## Configuration Overview

Pythia models use YAML configuration files that define every aspect of model architecture and training. These files are located in the `/models/{size}` directories and follow a consistent structure across model sizes.

```mermaid
flowchart TD
    A["Configuration File Structure"] --> B["Parallelism Settings"]
    A --> C["Model Architecture"]
    A --> D["Optimizer Settings"]
    A --> E["Training Schedule"]
    A --> F["Data Configuration"]
    A --> G["Hardware Optimization"]
    
    C --> C1["Layer Definition"]
    C --> C2["Attention Mechanism"]
    C --> C3["Embedding Settings"]
    
    G --> G1["DeepSpeed ZeRO"]
    G --> G2["Activation Checkpointing"]
    G --> G3["Precision Settings"]
    
    E --> E1["Learning Rate Schedule"]
    E --> E2["Checkpointing Strategy"]
    E --> E3["Evaluation Schedule"]
```

Sources: [models/160M/pythia-160m.yml:1-100](), [models/1.4B/pythia-1.4b.yml:1-100](), [models/12B/pythia-12b.yml:1-98]()

## Model Architecture Configuration

The model architecture section defines the fundamental structure and dimensions of the Pythia transformer models.

| Parameter | Description | Example Values | 
|-----------|-------------|----------------|
| `num-layers` | Number of transformer layers | 6 (14M), 12 (160M), 24 (1.4B), 40 (12B) |
| `hidden-size` | Dimension of hidden layers | 128 (14M), 768 (160M), 2048 (1.4B), 5120 (12B) |
| `num-attention-heads` | Number of attention heads | 4 (14M), 12 (160M), 16 (1.4B), 40 (12B) |
| `seq-length` | Maximum sequence length | 2048 (all models) |
| `max-position-embeddings` | Maximum position embeddings | 2048 (all models) |
| `pos-emb` | Position embedding type | "rotary" (all models) |
| `rotary-pct` | Percentage of dimensions for rotary embeddings | 0.25 (all models) |
| `no-weight-tying` | Whether to disable weight tying | true (all models) |
| `gpt-j-residual` | Whether to use GPT-J style residuals | true (all models) |
| `output-layer-parallelism` | Parallelism strategy for output layer | "column" (all models) |
| `attention-config` | Attention type configuration | `[[["flash"], num_layers]]` |

```mermaid
graph TD
    subgraph "Pythia Model Size Variants"
        M14["14M Parameters"]
        M31["31M Parameters"]
        M160["160M Parameters"]
        M410["410M Parameters"]
        M1B["1B Parameters"] 
        M1_4B["1.4B Parameters"]
        M2_8B["2.8B Parameters"]
        M6_9B["6.9B Parameters"]
        M12B["12B Parameters"]
    end

    subgraph "Key Architecture Parameters"
        P1["num-layers"]
        P2["hidden-size"]
        P3["num-attention-heads"]
    end

    M14 --- P1["num-layers: 6"]
    M14 --- P2["hidden-size: 128"]
    M14 --- P3["num-attention-heads: 4"]

    M160 --- P1["num-layers: 12"]
    M160 --- P2["hidden-size: 768"]
    M160 --- P3["num-attention-heads: 12"]

    M1_4B --- P1["num-layers: 24"]
    M1_4B --- P2["hidden-size: 2048"]
    M1_4B --- P3["num-attention-heads: 16"]

    M12B --- P1["num-layers: 40"]
    M12B --- P2["hidden-size: 5120"]
    M12B --- P3["num-attention-heads: 40"]
```

Sources: [models/14M/pythia-14m.yml:6-19](), [models/160M/pythia-160m.yml:6-19](), [models/1.4B/pythia-1.4b.yml:6-19](), [models/12B/pythia-12b.yml:6-20]()

### Optimization and Fusion Settings

Performance optimizations for compute kernels:

```
"scaled-upper-triang-masked-softmax-fusion": true,
"bias-gelu-fusion": true,

# initialization methods
"init_method": "small_init",
"output_layer_init_method": "wang_init",
```

Sources: [models/160M/pythia-160m.yml:20-25](), [models/1.4B/pythia-1.4b.yml:20-25]()

## Parallelism and Distributed Training

Pythia models are designed to be trained on multiple GPUs with different parallelism strategies.

| Parameter | Description | Example Values |
|-----------|-------------|----------------|
| `pipe-parallel-size` | Number of pipeline parallel stages | 0 (small models), 1 (most models), 4+ (very large) |
| `model-parallel-size` | Tensor parallelism degree | 1 (most models), 4 (12B) |
| `distributed-backend` | Communication backend | "nccl" |
| `launcher` | Job launcher type | "slurm" |
| `deepspeed_slurm` | Whether to use DeepSpeed with Slurm | true |

```mermaid
graph TD
    subgraph "Parallelism Strategy"
        A["Model Configuration"]
        A --> B["Model Parallelism"]
        A --> C["Pipeline Parallelism"] 
        A --> D["ZeRO Data Parallelism"]
        
        B --> B1["model-parallel-size: 1-4"]
        C --> C1["pipe-parallel-size: 0-1"]
        D --> D1["zero_optimization.stage: 0-1"]
    end
    
    subgraph "Hardware Utilization"
        E["Small Models (14M-160M)"]
        F["Medium Models (410M-1.4B)"]
        G["Large Models (2.8B-12B)"]
        
        E --> H1["32 GPUs"]
        F --> H2["64 GPUs"]
        G --> H3["64-256 GPUs"]
    end
```

Sources: [models/14M/pythia-14m.yml:2-4](), [models/160M/pythia-160m.yml:2-4](), [models/1.4B/pythia-1.4b.yml:2-4](), [models/12B/pythia-12b.yml:2-4]()

### DeepSpeed ZeRO Optimization

DeepSpeed ZeRO (Zero Redundancy Optimizer) settings for memory-efficient distributed training:

```json
"zero_optimization": {
  "stage": 1,
  "allgather_partitions": true,
  "allgather_bucket_size": 500000000,
  "overlap_comm": true,
  "reduce_scatter": true,
  "reduce_bucket_size": 500000000,
  "contiguous_gradients": true,
  "cpu_offload": false
}
```

| Parameter | Description |
|-----------|-------------|
| `stage` | ZeRO optimization stage (0-3) |
| `allgather_partitions` | Whether to all-gather partitioned parameters |
| `allgather_bucket_size` | Communication buffer size for all-gather |
| `overlap_comm` | Whether to overlap communication and computation |
| `reduce_scatter` | Whether to use reduce-scatter for gradients |
| `reduce_bucket_size` | Communication buffer size for reduce-scatter |
| `contiguous_gradients` | Whether to make gradients contiguous in memory |
| `cpu_offload` | Whether to offload optimizer state to CPU |

Sources: [models/160M/pythia-160m.yml:37-46](), [models/1.4B/pythia-1.4b.yml:37-46](), [models/12B/pythia-12b.yml:35-44]()

## Optimization Settings

### Optimizer Configuration

Pythia models use Adam optimizer with specific hyperparameters:

```json
"optimizer": {
  "type": "Adam",
  "params": {
    "lr": 0.0006,  // Varies by model size
    "betas": [0.9, 0.95],
    "eps": 1.0e-8
  }
},
"min_lr": 0.00006,  // Typically 10% of max lr
```

Learning rates scale with model size:
- 14M/31M: 0.001
- 160M: 0.0006
- 410M: 0.0003
- 1B: 0.00025
- 1.4B: 0.0002
- 2.8B: 0.00016
- 12B: 0.00012

Sources: [models/14M/pythia-14m.yml:27-35](), [models/160M/pythia-160m.yml:27-35](), [models/1.4B/pythia-1.4b.yml:27-35](), [models/12B/pythia-12b.yml:24-33]()

### Precision Settings

FP16 mixed precision training configuration:

```json
"fp16": {
  "fp16": true,
  "enabled": true,
  "loss_scale": 0,  // Dynamic loss scaling
  "loss_scale_window": 1000,
  "initial_scale_power": 12,
  "hysteresis": 2,
  "min_loss_scale": 1
}
```

Sources: [models/160M/pythia-160m.yml:67-75](), [models/1.4B/pythia-1.4b.yml:67-75](), [models/12B/pythia-12b.yml:64-72]()

### Activation Checkpointing

Memory optimization through gradient checkpointing:

```json
"checkpoint-activations": true,
"checkpoint-num-layers": 1,
"partition-activations": true,
"synchronize-each-layer": true
```

Smaller models may disable checkpointing to speed up training:

```json
"checkpoint-activations": false,
"partition-activations": false
```

Sources: [models/14M/pythia-14m.yml:55-58](), [models/160M/pythia-160m.yml:55-58](), [models/1.4B/pythia-1.4b.yml:55-58](), [models/12B/pythia-12b.yml:52-55]()

## Training Configuration

### Batch Size and Gradient Accumulation

```json
"train_micro_batch_size_per_gpu": 32,  // Varies by model size
"gas": 1  // or "gradient_accumulation_steps": 2 for larger models
```

Batch sizes decrease with model size:
- 14M/31M/160M/410M: 32 samples per GPU
- 1B/1.4B/2.8B: 16 samples per GPU
- 12B: 8 samples per GPU with gradient accumulation of 2

Sources: [models/14M/pythia-14m.yml:49-50](), [models/160M/pythia-160m.yml:49-50](), [models/1.4B/pythia-1.4b.yml:49-50](), [models/12B/pythia-12b.yml:47-48]()

### Learning Rate Schedule

```json
"train-iters": 143000,
"lr-decay-iters": 143000,
"lr-decay-style": "cosine",
"warmup": 0.01
```

All Pythia models use a cosine learning rate decay schedule with a 1% warmup period over 143,000 total iterations.

Sources: [models/160M/pythia-160m.yml:77-81](), [models/1.4B/pythia-1.4b.yml:77-81](), [models/12B/pythia-12b.yml:74-78]()

### Regularization

```json
"gradient_clipping": 1.0,
"weight-decay": 0.1,
"hidden-dropout": 0,
"attention-dropout": 0
```

Pythia models use weight decay of 0.1 but no dropout in the transformer layers.

Sources: [models/160M/pythia-160m.yml:61-64](), [models/1.4B/pythia-1.4b.yml:61-64](), [models/12B/pythia-12b.yml:58-61]()

## Checkpointing and Evaluation

### Checkpoint Saving

```json
"checkpoint-factor": 1000,
"extra-save-iters": [0,1,2,4,8,16,32,64,128,256,512]
```

Pythia models save checkpoints:
1. Every 1,000 iterations (checkpoint-factor)
2. At specific early training iterations listed in extra-save-iters
3. This creates the 154 checkpoints per model that enable detailed learning dynamics research

Sources: [models/160M/pythia-160m.yml:82-83](), [models/1.4B/pythia-1.4b.yml:82-83](), [models/12B/pythia-12b.yml:79-80]()

### Evaluation Schedule

```json
"eval-interval": 40000,  // 1000 for 12B model
"eval-iters": 10
```

Sources: [models/160M/pythia-160m.yml:84-85](), [models/1.4B/pythia-1.4b.yml:84-85](), [models/12B/pythia-12b.yml:81-82]()

## Data and Tokenizer Configuration

```json
"train-data-paths": ["/path/to/pile/pile_20B_tokenizer_text_document"],
"valid-data-paths": ["/path/to/pile/pile_20B_tokenizer_text_document"],
"test-data-paths": ["/path/to/pile/pile_20B_tokenizer_text_document"],

"tokenizer-type": "HFTokenizer",
"vocab-file": "/path/to/pile/20B_tokenizer.json",

"data-impl": "mmap",
"num_workers": 1
```

For deduped models, the paths point to the deduplicated version of The Pile:

```json
"train-data-paths": ["/path/to/pile_deduped/pile_0.87_deduped_text_document"]
```

Sources: [models/160M/pythia-160m.yml:91-96](), [models/160M/pythia-160m-deduped.yml:91-96](), [models/1.4B/pythia-1.4b.yml:91-96](), [models/12B/pythia-12b.yml:89-94]()

## Logging Configuration

```json
"log-interval": 10,
"steps_per_print": 10,
"wall_clock_breakdown": true
```

Sources: [models/160M/pythia-160m.yml:87-89](), [models/1.4B/pythia-1.4b.yml:87-89](), [models/12B/pythia-12b.yml:85-87]()

## Complete Configuration Example

Below is a walkthrough of a complete configuration file for a medium-sized Pythia model (160M parameters). Larger models follow the same structure with adjusted values as noted in the sections above.

```mermaid
graph TD
    A["pythia-160m.yml"] --> B["Parallelism<br>model-parallel-size: 1<br>pipe-parallel-size: 1"]
    A --> C["Architecture<br>num-layers: 12<br>hidden-size: 768<br>num-attention-heads: 12"]
    A --> D["Training<br>train-iters: 143000<br>lr: 0.0006<br>batch-size: 32"]
    A --> E["Checkpointing<br>checkpoint-factor: 1000<br>extra-save-iters: [0,1,2,4...]"]
    A --> F["Data<br>train-data-paths: ['/path/to/pile']<br>tokenizer-type: 'HFTokenizer'"]
    A --> G["Optimization<br>ZeRO stage: 1<br>fp16: true"]
```

Sources: [models/160M/pythia-160m.yml:1-100]()

## Model Size Specific Configurations

Pythia models are provided in multiple sizes, each with configurations adjusted for that scale. This section shows how specific parameters scale with model size.

| Model Size | Layers | Hidden Size | Heads | Learning Rate | Batch Size per GPU | GPUs | ZeRO Stage | Model Parallel Size |
|------------|--------|-------------|-------|---------------|-------------------|------|-----------|---------------------|
| 14M        | 6      | 128         | 4     | 0.001         | 32                | 32   | 0         | 1                   |
| 31M        | 6      | 256         | 8     | 0.001         | 32                | 32   | 0         | 1                   |
| 160M       | 12     | 768         | 12    | 0.0006        | 32                | 32   | 1         | 1                   |
| 410M       | 24     | 1024        | 16    | 0.0003        | 32                | 32   | 1         | 1                   |
| 1B         | 16     | 2048        | 8     | 0.00025       | 16                | 64   | 1         | 1                   |
| 1.4B       | 24     | 2048        | 16    | 0.0002        | 16                | 64   | 1         | 1                   |
| 2.8B       | 32     | 2560        | 32    | 0.00016       | 16                | 64   | 1         | 1                   |
| 12B        | 40     | 5120        | 40    | 0.00012       | 8                 | 256  | 1         | 4                   |

Sources: [models/14M/pythia-14m.yml](), [models/31M/pythia-31m.yml](), [models/160M/pythia-160m.yml](), [models/1.4B/pythia-1.4b.yml](), [models/12B/pythia-12b.yml]()

For each model size, there is both a standard version trained on the full Pile dataset and a "deduped" version trained on a deduplicated version of the Pile.

Sources: [models/160M/pythia-160m.yml](), [models/160M/pythia-160m-deduped.yml]()

---

