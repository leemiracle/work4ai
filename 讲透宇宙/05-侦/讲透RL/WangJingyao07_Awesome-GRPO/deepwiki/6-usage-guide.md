<!-- source: DeepWiki mcp.deepwiki.com · repo WangJingyao07/Awesome-GRPO · page 6 Usage Guide · fetched 2026-12-07 -->

# Usage Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CODE/README.md](CODE/README.md)
- [Papers and Summary/README.md](Papers and Summary/README.md)
- [README.md](README.md)

</details>



This document provides practical instructions for training models, running inference, and configuring experiments with the Awesome-GRPO framework. It covers the complete workflow from environment setup through model evaluation.

For architectural details about the training pipeline and generation worker, see [Core Architecture](#3). For algorithm-specific implementation details and theoretical background, see [Algorithm Variants](#4). For configuration dataclass schemas and DeepSpeed settings, see [Configuration System](#3.4).

---

## Prerequisites and Environment Setup

The Awesome-GRPO framework requires a multi-GPU environment with proper CUDA configuration. The system uses DeepSpeed for distributed training and vLLM for efficient inference.

### Installation Steps

```bash
# Clone repository
git clone https://github.com/WangJingyao07/Awesome-GRPO.git
cd Awesome-GRPO/CODE

# Create conda environment
conda create -n awesome-grpo python=3.10 -y
conda activate awesome-grpo

# Install dependencies
pip install -r requirements.txt
# Core dependencies: deepspeed==0.14.4 vllm==0.6.0.post1 
#                    transformers==4.44.0 accelerate==0.33.0
```

### Model Download and Path Configuration

Download models using `huggingface-cli` and update paths in two locations:

**Training Model Path** - Update in configuration files:
```python
# configs/config_grpo.py (or config_dapo.py, config_drgrpo.py, etc.)
model_path: str = "/data/models/Qwen2.5-1.5B-Instruct"
```

**Reference Model Path** - Update in reference server:
```python
# ref_client.py
model_path = "/data/models/Qwen2.5-7B-Instruct"
```

The reference model runs on a separate GPU to compute log probabilities for KL regularization.

**Sources:** [README.md:88-112](), [CODE/README.md:72-128]()

---

## Training Workflow Overview

The training process requires launching two separate processes that communicate via HTTP. The following diagram shows the complete execution flow:

```mermaid
flowchart TB
    subgraph "Terminal 1 - GPU 7"
        RefStart["CUDA_VISIBLE_DEVICES=7<br/>python ref_client.py"]
        RefServer["ref_client.py<br/>HTTP Server :59875"]
        RefModel["Reference Model<br/>Compute log probs"]
    end
    
    subgraph "Terminal 2 - GPUs 2-6"
        TrainStart["CUDA_VISIBLE_DEVICES=2,3,4,5,6<br/>deepspeed train.py --algo VARIANT"]
        ArgParse["parse --algo flag"]
        DynImport["importlib.import_module<br/>f'algorithms.{args.algo}'<br/>f'configs.config_{args.algo}'"]
        DSInit["DeepSpeed initialization<br/>ZeRO-2/3, bf16"]
        SpawnGen["mp.Process<br/>spawn gen_worker"]
    end
    
    subgraph "Generation Process"
        GenWorker["gen_worker function<br/>algorithms/{algo}.py"]
        VLLMLoad["vLLM.LLM(model_path)"]
        DataLoad["MsDataset('gsm8k')"]
        GenLoop["Generation Loop<br/>Sample questions<br/>Generate answers<br/>Calculate rewards"]
        Upload["POST /upload<br/>batch data"]
    end
    
    subgraph "Training Process"
        FetchBatch["GET /get<br/>retrieve batch"]
        AlgoStep["algo.step(batch)<br/>Forward + backward"]
        SaveCkpt["Save checkpoint<br/>every save_steps"]
        SyncWeights["Q.put(state_dict)<br/>every gen_update_steps"]
        WandBLog["wandb.log()<br/>metrics"]
    end
    
    RefStart --> RefServer
    RefServer --> RefModel
    
    TrainStart --> ArgParse
    ArgParse --> DynImport
    DynImport --> DSInit
    DSInit --> SpawnGen
    SpawnGen --> GenWorker
    
    GenWorker --> VLLMLoad
    GenWorker --> DataLoad
    VLLMLoad --> GenLoop
    DataLoad --> GenLoop
    GenLoop --> Upload
    
    Upload --> RefServer
    RefServer --> FetchBatch
    FetchBatch --> AlgoStep
    AlgoStep --> WandBLog
    AlgoStep --> SaveCkpt
    AlgoStep --> SyncWeights
    SyncWeights -.->|update weights| GenWorker
    
    style RefStart fill:#f9f9f9,stroke:#333,stroke-width:2px
    style TrainStart fill:#f9f9f9,stroke:#333,stroke-width:2px
    style GenWorker fill:#e8e8e8,stroke:#333,stroke-width:2px
    style AlgoStep fill:#e8e8e8,stroke:#333,stroke-width:2px
```

**Sources:** [README.md:96-112](), [CODE/README.md:136-160](), [CODE/train.py:40-140]()

---

## Basic Training Commands

### Step 1: Start Reference Server

The reference server must be started first on a dedicated GPU (typically GPU 7):

```bash
CUDA_VISIBLE_DEVICES=7 python ref_client.py
```

This launches an HTTP server on `localhost:59875` that handles:
- Receiving batches from `gen_worker` via `/upload` endpoint
- Serving batches to training process via `/get` endpoint
- Computing reference log probabilities for KL divergence

The server will print:
```
Bottle v0.12.25 server starting up (using WSGIRefServer())...
Listening on http://localhost:59875/
```

### Step 2: Launch Training

In a separate terminal, start the training process with 5 GPUs (2-6):

```bash
# GRPO - Base algorithm
CUDA_VISIBLE_DEVICES=2,3,4,5,6 deepspeed train.py --algo grpo

# DAPO - Dynamic sampling with decoupled clip
CUDA_VISIBLE_DEVICES=2,3,4,5,6 deepspeed train.py --algo dapo

# Dr.GRPO - Debiased relative policy optimization
CUDA_VISIBLE_DEVICES=2,3,4,5,6 deepspeed train.py --algo drgrpo

# 2-GRPO - Two-stage optimization
CUDA_VISIBLE_DEVICES=2,3,4,5,6 deepspeed train.py --algo 2grpo

# GTPO - Token-level entropy shaping
CUDA_VISIBLE_DEVICES=2,3,4,5,6 deepspeed train.py --algo gtpo

# GSPO - Sequence-level entropy shaping
CUDA_VISIBLE_DEVICES=2,3,4,5,6 deepspeed train.py --algo gspo

# GMPO - Geometric mean baseline
CUDA_VISIBLE_DEVICES=2,3,4,5,6 deepspeed train.py --algo gmpo

# GEPO - Group entropy policy optimization
CUDA_VISIBLE_DEVICES=2,3,4,5,6 deepspeed train.py --algo gepo
```

### Command Structure

The training command follows this pattern:

```
CUDA_VISIBLE_DEVICES=<gpu_list> deepspeed train.py --algo <variant> [OPTIONS]
```

| Component | Description |
|-----------|-------------|
| `CUDA_VISIBLE_DEVICES` | Comma-separated GPU IDs for training (exclude GPU used for ref_client.py) |
| `deepspeed` | DeepSpeed launcher for distributed training |
| `train.py` | Main training script [CODE/train.py:1-200]() |
| `--algo` | Algorithm variant identifier (must match module name in `algorithms/`) |
| `[OPTIONS]` | Additional arguments: `--seed`, `--max_steps`, `--save_dir`, etc. |

**Sources:** [README.md:104-111](), [CODE/README.md:136-168](), [CODE/train.py:41-51]()

---

## Algorithm Selection and Dynamic Loading

The `--algo` flag triggers dynamic module loading that instantiates the appropriate algorithm and configuration. The following diagram maps command-line arguments to code modules:

```mermaid
graph TB
    subgraph "CLI Input"
        CLI["deepspeed train.py<br/>--algo VARIANT"]
    end
    
    subgraph "train.py Logic"
        Parse["argparse.ArgumentParser<br/>args = parser.parse_args()"]
        Algo["algo_module = importlib.import_module<br/>f'algorithms.{args.algo}']
        Config["config_module = importlib.import_module<br/>f'configs.config_{args.algo}']
        GetConfig["config = config_module.Config()"]
        GetDSConfig["ds_config = config_module.make_ds_config<br/>(config)"]
        GetAlgo["algorithm = algo_module.Algorithm<br/>(engine, tokenizer, **config)"]
    end
    
    subgraph "Available Algorithms"
        GRPO["algorithms/grpo.py<br/>class Algorithm"]
        DAPO["algorithms/dapo.py<br/>class Algorithm"]
        DrGRPO["algorithms/drgrpo.py<br/>class Algorithm"]
        GRPO2["algorithms/2grpo.py<br/>class Algorithm"]
        GTPO["algorithms/gtpo.py<br/>class Algorithm"]
        GSPO["algorithms/gspo.py<br/>class Algorithm"]
        GMPO["algorithms/gmpo.py<br/>class Algorithm"]
        GEPO["algorithms/gepo.py<br/>class Algorithm"]
    end
    
    subgraph "Available Configs"
        ConfigGRPO["configs/config_grpo.py<br/>Config dataclass<br/>make_ds_config()"]
        ConfigDAPO["configs/config_dapo.py<br/>Config dataclass<br/>make_ds_config()"]
        ConfigDrGRPO["configs/config_drgrpo.py<br/>Config dataclass<br/>make_ds_config()"]
        Config2GRPO["configs/config_2grpo.py<br/>Config dataclass<br/>make_ds_config()"]
        ConfigGTPO["configs/config_gtpo.py<br/>Config dataclass<br/>make_ds_config()"]
        ConfigGSPO["configs/config_gspo.py<br/>Config dataclass<br/>make_ds_config()"]
        ConfigGMPO["configs/config_gmpo.py<br/>Config dataclass<br/>make_ds_config()"]
        ConfigGEPO["configs/config_gepo.py<br/>Config dataclass<br/>make_ds_config()"]
    end
    
    CLI --> Parse
    Parse --> Algo
    Parse --> Config
    
    Algo -->|"--algo grpo"| GRPO
    Algo -->|"--algo dapo"| DAPO
    Algo -->|"--algo drgrpo"| DrGRPO
    Algo -->|"--algo 2grpo"| GRPO2
    Algo -->|"--algo gtpo"| GTPO
    Algo -->|"--algo gspo"| GSPO
    Algo -->|"--algo gmpo"| GMPO
    Algo -->|"--algo gepo"| GEPO
    
    Config -->|"--algo grpo"| ConfigGRPO
    Config -->|"--algo dapo"| ConfigDAPO
    Config -->|"--algo drgrpo"| ConfigDrGRPO
    Config -->|"--algo 2grpo"| Config2GRPO
    Config -->|"--algo gtpo"| ConfigGTPO
    Config -->|"--algo gspo"| ConfigGSPO
    Config -->|"--algo gmpo"| ConfigGMPO
    Config -->|"--algo gepo"| ConfigGEPO
    
    Config --> GetConfig
    GetConfig --> GetDSConfig
    Algo --> GetAlgo
    GetDSConfig --> GetAlgo
    
    style CLI fill:#f9f9f9,stroke:#333,stroke-width:2px
    style GetAlgo fill:#e8e8e8,stroke:#333,stroke-width:2px
```

Each algorithm module exports:
- `Algorithm` class with `__init__`, `gen_worker`, and `step` methods
- `gen_worker` function that runs in a separate process

Each config module exports:
- `Config` dataclass with hyperparameters (e.g., `beta`, `clip_param`, `batch_size`)
- `make_ds_config(config)` function returning DeepSpeed configuration dictionary

**Sources:** [CODE/train.py:41-51](), [CODE/train.py:101-114](), [README.md:44-50]()

---

## Training Configuration Parameters

### Core Configuration Fields

All `Config` dataclasses share common fields. Here is a reference table of key parameters:

| Parameter | Type | Description | Typical Values |
|-----------|------|-------------|----------------|
| `model_path` | `str` | Path to pretrained model directory | `"/data/models/Qwen2.5-1.5B-Instruct"` |
| `lr` | `float` | Learning rate for AdamW optimizer | `5e-7` to `1e-6` |
| `beta` | `float` | KL divergence regularization coefficient | `0.001` to `0.1` |
| `clip_param` | `float` | PPO clipping parameter (epsilon) | `0.2` |
| `all_steps` | `int` | Total training iterations | `10000` |
| `Q_batch_size` | `int` | Questions per generation batch | `16` |
| `num_pre_Q` | `int` | Responses generated per question | `8` |
| `gen_update_steps` | `int` | Steps between policy weight syncs to gen_worker | `8` |
| `save_steps` | `int` | Steps between checkpoint saves | `500` |
| `batch_size` | `int` | Training batch size (questions) | `4` |
| `gradient_accumulation_steps` | `int` | Gradient accumulation steps | `1` |

### Algorithm-Specific Parameters

#### DAPO Configuration

DAPO uses asymmetric clipping bounds instead of symmetric `clip_param`:

| Parameter | Description | Default |
|-----------|-------------|---------|
| `eps_up` | Upper clip bound for positive advantages | `0.3` |
| `eps_down` | Lower clip bound for negative advantages | `0.2` |
| `beta` | Not used (DAPO removes explicit KL term) | N/A |

[configs/config_dapo.py:1-50]()

#### Dr.GRPO Configuration

Dr.GRPO removes normalization biases:

| Parameter | Description | Default |
|-----------|-------------|---------|
| `clip_param` | Standard PPO clip parameter | `0.2` |
| `beta` | KL regularization (standard PPO) | `0.01` |
| `fix_constant` | Fixed averaging constant (replaces `mask.sum()`) | `512` |

[configs/config_drgrpo.py:1-50]()

#### GSPO/GTPO Configuration

Entropy-shaping variants add coefficients:

| Parameter | Description | Algorithm |
|-----------|-------------|-----------|
| `beta1` | Reward coefficient | GSPO, GTPO |
| `beta2` | Entropy shaping coefficient | GSPO, GTPO |
| `alpha1` | Token-level entropy coefficient | GTPO |
| `alpha2` | Token-level entropy coefficient | GTPO |

[configs/config_gspo.py:1-50](), [configs/config_gtpo.py:1-50]()

### DeepSpeed Configuration

The `make_ds_config(config)` function in each config module generates a DeepSpeed configuration dictionary. Common settings:

```python
{
    "train_batch_size": batch_size * gradient_accumulation_steps,
    "gradient_accumulation_steps": gradient_accumulation_steps,
    "gradient_clipping": 1.0,
    "zero_optimization": {
        "stage": 2,  # or 3 for larger models
        "offload_optimizer": {"device": "cpu"},
        "overlap_comm": True
    },
    "bf16": {"enabled": True},
    "optimizer": {
        "type": "AdamW",
        "params": {"lr": lr, "betas": [0.9, 0.95]}
    }
}
```

**Sources:** [CODE/configs/config_grpo.py:1-70](), [CODE/configs/config_dapo.py:1-70](), [CODE/README.md:108-128]()

---

## Monitoring Training Progress

### WandB Integration

The framework automatically logs metrics to Weights & Biases if configured. Key logged metrics:

| Metric | Description |
|--------|-------------|
| `loss` | Total policy loss (negative objective) |
| `reward_mean` | Mean reward across batch |
| `reward_max` | Maximum reward in batch |
| `kl_div` | KL divergence from reference policy |
| `clip_frac` | Fraction of probability ratios clipped |
| `learning_rate` | Current learning rate |

The training loop logs these metrics at each step:
[CODE/train.py:140-160]()

### Console Output

During training, you will see periodic console output:

```
Step 100/10000 | loss: 0.234 | reward_mean: 0.45 | kl_div: 0.012
Step 200/10000 | loss: 0.189 | reward_mean: 0.52 | kl_div: 0.015
Saving checkpoint to save/checkpoint-500
Step 500/10000 | loss: 0.156 | reward_mean: 0.61 | kl_div: 0.018
```

### Checkpoint Management

Checkpoints are saved to the `save/` directory every `save_steps` iterations. Directory structure:

```
save/
├── checkpoint-500/
│   ├── pytorch_model.bin
│   ├── config.json
│   └── trainer_state.json
├── checkpoint-1000/
└── ...
```

**Sources:** [CODE/train.py:140-180](), [CODE/README.md:172-176]()

---

## Inference and Evaluation

### Using infer.py

The `infer.py` script provides model evaluation capabilities. It loads a trained checkpoint and generates predictions on test prompts.

#### Basic Usage

```bash
# Single prompt inference
python infer.py \
    --model_dir /path/to/checkpoint \
    --prompt "Explain GRPO in one sentence." \
    --device cuda \
    --max_new_tokens 128 \
    --temperature 0.2 \
    --top_k 5 \
    --output ./preds.jsonl

# Batch inference from file
python infer.py \
    --model_dir /path/to/checkpoint \
    --prompts_file prompts.txt \
    --device cuda \
    --batch_size 4 \
    --output ./results.jsonl
```

#### Command-Line Arguments

| Argument | Type | Description | Default |
|----------|------|-------------|---------|
| `--model_dir` | `str` | Path to model checkpoint directory | Required |
| `--prompt` | `str` | Single prompt for inference | None |
| `--prompts_file` | `str` | File with prompts (one per line) | None |
| `--device` | `str` | Device for inference (`cuda` or `cpu`) | `cuda` |
| `--batch_size` | `int` | Batch size for processing | `1` |
| `--max_new_tokens` | `int` | Maximum tokens to generate | `512` |
| `--temperature` | `float` | Sampling temperature | `0.7` |
| `--top_k` | `int` | Top-k sampling parameter | `50` |
| `--output` | `str` | Output file path (JSONL format) | Required |

#### Output Format

The script saves results in JSONL format (one JSON object per line):

```json
{"prompt": "What is 2+2?", "response": "<answer>4</answer>", "timestamp": "2025-01-15T10:30:00"}
{"prompt": "Calculate 5*6", "response": "<answer>30</answer>", "timestamp": "2025-01-15T10:30:01"}
```

**Sources:** [CODE/README.md:179-187](), [README.md:17]()

---

## Advanced Training Scenarios

### Multi-Node Distributed Training

For training across multiple nodes with DeepSpeed:

```bash
# Generate hostfile
cat > hostfile << EOF
node1 slots=8
node2 slots=8
EOF

# Launch with deepspeed
deepspeed --hostfile=hostfile train.py --algo grpo
```

### Custom Hyperparameters

Override configuration parameters via command line:

```bash
deepspeed train.py --algo grpo \
    --seed 42 \
    --max_steps 5000 \
    --save_dir outputs/grpo_experiment1 \
    --lr 1e-6
```

The argument parser in `train.py` merges command-line args with config defaults.

### Mixed Precision Training

All configs enable bf16 by default in `make_ds_config()`. To use fp16 instead:

```python
# Modify config_grpo.py
{
    "bf16": {"enabled": False},
    "fp16": {
        "enabled": True,
        "loss_scale": 0,
        "loss_scale_window": 1000,
        "hysteresis": 2
    }
}
```

**Sources:** [CODE/train.py:40-60](), [CODE/configs/config_grpo.py:40-70]()

---

## GPU Memory Management

### Typical Memory Requirements

| Model Size | Training (ZeRO-2) | Training (ZeRO-3) | Reference Server | Generation Worker |
|------------|-------------------|-------------------|------------------|-------------------|
| 1.5B | ~20GB per GPU | ~15GB per GPU | ~12GB | ~18GB |
| 7B | ~40GB per GPU | ~25GB per GPU | ~28GB | ~35GB |
| 14B | OOM on 48GB | ~45GB per GPU | ~55GB | ~60GB |

### Memory Optimization Strategies

1. **Enable ZeRO-3** for larger models:
   ```python
   # config_grpo.py
   "zero_optimization": {"stage": 3}
   ```

2. **Reduce batch sizes**:
   ```python
   Q_batch_size: int = 8  # instead of 16
   num_pre_Q: int = 4     # instead of 8
   ```

3. **Enable CPU offloading**:
   ```python
   "zero_optimization": {
       "stage": 3,
       "offload_optimizer": {"device": "cpu"},
       "offload_param": {"device": "cpu"}
   }
   ```

4. **Reduce vLLM tensor parallelism**:
   The generation worker can use tensor parallel if memory allows. Check vLLM initialization in algorithm files.

**Sources:** [CODE/configs/config_grpo.py:40-70](), [CODE/README.md:85-90]()

---

## Troubleshooting Common Issues

### Issue: "Connection refused" from ref_client

**Cause:** Reference server not started or listening on wrong port.

**Solution:**
```bash
# Verify ref_client.py is running
ps aux | grep ref_client.py

# Check port 59875 is listening
netstat -tulpn | grep 59875
```

### Issue: Queue timeout in gen_worker

**Cause:** Training loop not consuming batches fast enough.

**Solution:** Increase `gen_update_steps` to reduce synchronization frequency:
```python
gen_update_steps: int = 16  # instead of 8
```

### Issue: OOM during generation

**Cause:** vLLM loading too many samples in GPU memory.

**Solution:** Reduce generation batch size:
```python
Q_batch_size: int = 8
num_pre_Q: int = 4
```

### Issue: NCCL timeout in multi-GPU training

**Cause:** Network configuration or slow communication.

**Solution:**
```bash
export NCCL_TIMEOUT=1800
export NCCL_DEBUG=INFO
deepspeed train.py --algo grpo
```

**Sources:** [CODE/train.py:55-140](), [CODE/algorithms/grpo.py:17-129]()

---

## Configuration Quick Reference

### Complete GRPO Training Command

```bash
# Terminal 1
CUDA_VISIBLE_DEVICES=7 python ref_client.py

# Terminal 2
CUDA_VISIBLE_DEVICES=2,3,4,5,6 deepspeed train.py \
    --algo grpo \
    --seed 42 \
    --max_steps 10000 \
    --save_dir ./checkpoints/grpo_gsm8k
```

### File Locations to Modify

| Task | File | Lines |
|------|------|-------|
| Change training model | `configs/config_{algo}.py` | Model path parameter |
| Change reference model | `ref_client.py` | Line ~20 |
| Adjust hyperparameters | `configs/config_{algo}.py` | Config dataclass fields |
| Modify DeepSpeed settings | `configs/config_{algo}.py` | `make_ds_config()` function |
| Change reward functions | `algorithms/{algo}.py` | `gen_worker` function |
| Adjust training loop | `train.py` | Main training loop |

### Algorithm Selection Guide

| Use Case | Recommended Algorithm |
|----------|----------------------|
| Baseline comparison | GRPO |
| Large-scale training with skewed rewards | DAPO |
| Math problems with variable-length answers | Dr.GRPO |
| Need exploration via entropy | GSPO or GTPO |
| Two-stage optimization | 2-GRPO |
| Geometric mean baseline | GMPO |

**Sources:** [README.md:44-84](), [CODE/README.md:40-65](), [Papers and Summary/README.md:14-36]()

---

