<!-- source: DeepWiki mcp.deepwiki.com · repo mit-han-lab/fastrl · page 2 Getting Started · fetched 2026-11-22 -->

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [eagle-train/README.md](eagle-train/README.md)

</details>



This page provides a roadmap for setting up FastRL and running your first training job. It covers the essential prerequisites, installation process, model preparation, and initial benchmarks to verify your setup. For detailed installation instructions, see [Installation](#2.1). For comprehensive examples of training scripts and benchmarks, see [Quick Start Examples](#2.2).

## Purpose and Scope

This guide walks you through the complete setup process from a fresh environment to running your first FastRL training job. You will:

1. Install FastRL and its dependencies (SGLang, flash_attn)
2. Optionally install eagle-train for training custom draft models
3. Prepare or download pre-trained Eagle models
4. Run speed benchmarks to verify speculative decoding
5. Execute end-to-end GRPO training on sample data

This page provides a high-level overview of the workflow. For configuration details, see [Configuration Reference](#5). For information about the Eagle training pipeline specifically, see [Eagle Model Training System](#4).

## Prerequisites

Before installing FastRL, ensure your environment meets these requirements:

| Requirement | Specification | Notes |
|------------|---------------|-------|
| **Operating System** | Linux (x86_64) | Tested on Ubuntu 20.04+ |
| **Python Version** | 3.10 - 3.12 | 3.12 recommended for FastRL, 3.10 for eagle-train |
| **CUDA** | 12.x | Required for flash_attn and SGLang |
| **GPU** | NVIDIA with compute capability ≥ 8.0 | A100, H100 recommended |
| **Disk Space** | 100+ GB | For models, datasets, and cached hidden states |
| **conda** | Latest version | For environment management |

## Installation Workflow

The following diagram shows the complete installation process, mapping each step to the actual files and commands you'll execute:

```mermaid
graph TD
    START["User Environment"] --> CLONE["git clone --recursive<br/>https://github.com/mit-han-lab/fastrl.git"]
    
    CLONE --> ENV_CHOICE{"Install FastRL<br/>or eagle-train?"}
    
    ENV_CHOICE -->|"FastRL (RL Training)"| FASTRL_ENV["conda create --name fastrl python=3.12<br/>conda activate fastrl"]
    ENV_CHOICE -->|"eagle-train (Draft Model)"| EAGLE_ENV["conda create --name eagle python=3.10<br/>conda activate eagle"]
    
    FASTRL_ENV --> SGLANG["Install SGLang<br/>cd third-party/sglang<br/>pip install -e 'python[all]'"]
    
    SGLANG --> FLASH_FASTRL["Install flash_attn v2.8.3<br/>pip install flash_attn-2.8.3+cu12...whl"]
    
    FLASH_FASTRL --> FASTRL_INSTALL["Install FastRL<br/>cd ../..<br/>pip install -e ."]
    
    EAGLE_ENV --> EAGLE_INSTALL["Install eagle-train<br/>cd eagle-train<br/>pip install -e ."]
    
    EAGLE_INSTALL --> FLASH_EAGLE["Install flash_attn v2.7.4<br/>pip install flash_attn-2.7.4.post1+cu12...whl"]
    
    FASTRL_INSTALL --> VERIFY_FASTRL["Verify Installation<br/>python -c 'import verl'"]
    FLASH_EAGLE --> VERIFY_EAGLE["Verify Installation<br/>python -c 'import eagle_train'"]
    
    VERIFY_FASTRL --> COMPLETE["Installation Complete"]
    VERIFY_EAGLE --> COMPLETE
    
    COMPLETE --> NEXT["Proceed to Model Preparation"]
```

**Sources:** [README.md:44-61](), [eagle-train/README.md:5-14]()

### Key Installation Components

1. **Repository Clone**: The `--recursive` flag is essential to fetch the modified SGLang submodule at [third-party/sglang/]()
2. **SGLang**: The inference engine that implements adaptive speculative decoding, located at [third-party/sglang/python/]()
3. **flash_attn**: CUDA kernel optimizations for attention operations, version-specific for Python compatibility
4. **FastRL Package**: The core RL training framework at [verl/]()
5. **eagle-train Package**: Optional module for training custom Eagle draft models at [eagle-train/]()

For detailed installation commands and troubleshooting, see [Installation](#2.1).

## Model Preparation Workflow

Before training, you need an Eagle-enabled model. The following diagram shows your options and the corresponding code entities:

```mermaid
graph TB
    START["Model Preparation Required"] --> DECISION{"Use Pre-trained<br/>or Train Custom?"}
    
    DECISION -->|"Use Pre-trained (Recommended)"| HF_DOWNLOAD["Download from HuggingFace"]
    DECISION -->|"Train Custom"| EAGLE_PIPELINE["eagle-train Pipeline"]
    
    HF_DOWNLOAD --> MODEL_7B["mit-han-lab/Qwen2.5-7B-Eagle-RL<br/>Base: Qwen2.5-7B-Instruct<br/>Eagle Layers: 1<br/>Context: 131K tokens"]
    HF_DOWNLOAD --> MODEL_32B["mit-han-lab/Qwen2.5-32B-Eagle-RL<br/>Base: Qwen2.5-32B-Instruct<br/>Eagle Layers: 1<br/>Context: 131K tokens"]
    
    EAGLE_PIPELINE --> DATA_MIX["Step 1: Create Mixed Dataset<br/>eagle-train/dataset/create_mixed_dataset.py<br/>Output: eagle-mix dataset"]
    
    DATA_MIX --> FREQ_MAP["Step 2: Generate Frequency Mapping (Eagle-3)<br/>eagle-train/freq_map/generate_freq.py<br/>Output: d2t & t2d mappings"]
    
    FREQ_MAP --> DATAGEN["Step 3: Cache Hidden States<br/>eagle-train/scripts/datagen_eagle2.sh<br/>or datagen_eagle3.sh<br/>Output: .pt files with hidden_states"]
    
    DATAGEN --> TRAIN["Step 4: Train Eagle Model<br/>eagle-train/scripts/train_eagle2.sh<br/>or train_eagle3.sh<br/>Output: Trained Eagle checkpoint"]
    
    MODEL_7B --> VERIFY["Verify Model Structure<br/>Check for fc layer and config"]
    MODEL_32B --> VERIFY
    TRAIN --> VERIFY
    
    VERIFY --> READY["Model Ready for RL Training"]
```

**Sources:** [README.md:66-73](), [eagle-train/README.md:17-56]()

### Pre-trained Model Details

FastRL provides two pre-trained Eagle models optimized for RL training:

| Model | Base Architecture | Eagle Layers | Max Position | KV Heads | HuggingFace Path |
|-------|------------------|--------------|--------------|----------|------------------|
| **Qwen2.5-7B-Eagle-RL** | Qwen2.5-7B-Instruct | 1 | 131,072 | 4 | `mit-han-lab/Qwen2.5-7B-Eagle-RL` |
| **Qwen2.5-32B-Eagle-RL** | Qwen2.5-32B-Instruct | 1 | 131,072 | 8 | `mit-han-lab/Qwen2.5-32B-Eagle-RL` |

These models are pre-trained with the Eagle-3 architecture, which uses multi-layer hidden state prediction and frequency mapping for optimized vocabulary selection. For details on model architectures, see [Eagle Model Configurations](#4.4).

To train your own Eagle models, follow the complete pipeline documented in [Eagle Model Training System](#4). The training process requires:
- Mixed conversational datasets (~250K samples)
- Base model for hidden state extraction
- Multi-node GPU cluster (recommended for large models)
- DeepSpeed ZeRO-3 optimization

## First Run: Speed Benchmark

After installation and model preparation, verify your setup by running the speed benchmark. This script evaluates speculative decoding speedup on sample data:

```mermaid
graph LR
    START["examples/bench_sd.sh"] --> LOAD_MODEL["Load Eagle Model<br/>from HuggingFace or local path"]
    
    LOAD_MODEL --> LOAD_DATA["Load Sample Dataset<br/>data/Eurus_sample.json"]
    
    LOAD_DATA --> SGLANG_INIT["Initialize SGLang Runtime<br/>third-party/sglang/python/sglang/"]
    
    SGLANG_INIT --> RUN_BASELINE["Run Baseline (No SD)<br/>Standard autoregressive generation"]
    
    RUN_BASELINE --> RUN_SD["Run with Speculative Decoding<br/>Eagle drafter generates k=4 tokens<br/>Target model verifies"]
    
    RUN_SD --> COMPUTE_METRICS["Compute Speedup Metrics<br/>Tokens/sec, Acceptance rate,<br/>End-to-end latency"]
    
    COMPUTE_METRICS --> REPORT["Display Results<br/>Expected: 2-3.5x speedup"]
```

**Sources:** [README.md:75-83]()

### Running the Benchmark

Execute the benchmark script:

```bash
bash examples/bench_sd.sh
```

**Important Note:** Eagle draft models are sensitive to the prompt prefix. Ensure the prefix used during benchmarking matches the prefix you'll use during RL training. If you need to adapt the model to a different prefix, a few tuning steps are typically sufficient.

The benchmark script [examples/bench_sd.sh]() performs these operations:
1. Loads the Eagle-enabled model with drafter weights
2. Processes sample data from [data/Eurus_sample.json]()
3. Runs both baseline and speculative decoding inference
4. Reports acceptance rates and speedup metrics

For troubleshooting common benchmark issues, see [Quick Start Examples](#2.2).

## First Training: End-to-End GRPO

Once your benchmark validates the setup, you can run your first complete training job. FastRL provides two example scripts:

```mermaid
graph TD
    START["Choose Training Configuration"] --> DECISION{"Single Node<br/>or Multi-Node?"}
    
    DECISION -->|"Single Node (8 GPUs)"| SINGLE["examples/grpo_7B.sh<br/>Model: Qwen2.5-7B-Eagle-RL<br/>Data: data/Eurus_sample.json<br/>CUDA_VISIBLE_DEVICES=0,1,2,3,4,5,6,7"]
    
    DECISION -->|"Multi-Node (Slurm)"| MULTI["examples/grpo_32B_multi_nodes.sh<br/>Model: Qwen2.5-32B-Eagle-RL<br/>Data: Custom dataset<br/>SBATCH configuration"]
    
    SINGLE --> LAUNCH_SINGLE["Launch Training<br/>bash examples/grpo_7B.sh"]
    MULTI --> LAUNCH_MULTI["Submit to Slurm<br/>sbatch examples/grpo_32B_multi_nodes.sh"]
    
    LAUNCH_SINGLE --> TRAIN_LOOP["Training Loop<br/>verl/trainer/main_ppo.py<br/>or main_grpo.py"]
    LAUNCH_MULTI --> TRAIN_LOOP
    
    TRAIN_LOOP --> ROLLOUT["Rollout Phase<br/>SGLang with Adaptive SD<br/>Generate reasoning traces"]
    
    ROLLOUT --> UPDATE["Update Phase<br/>Compute GRPO/PPO gradients<br/>Update target model weights"]
    
    UPDATE --> DRAFTER_UPDATE["Opportunistic Drafter Update<br/>Align Eagle with evolved target<br/>(Not every step)"]
    
    DRAFTER_UPDATE --> CHECKPOINT["Save Checkpoint<br/>trained_model/<br/>Model + Drafter weights"]
    
    CHECKPOINT --> CONTINUE{"Continue<br/>Training?"}
    CONTINUE -->|"Yes"| ROLLOUT
    CONTINUE -->|"No"| COMPLETE["Training Complete"]
```

**Sources:** [README.md:86-102]()

### Single-Node Training

For models up to 7B parameters on 8 GPUs:

```bash
bash examples/grpo_7B.sh
```

This script [examples/grpo_7B.sh]():
- Loads the Qwen2.5-7B-Eagle-RL model
- Uses sample data from [data/Eurus_sample.json]()
- Configures 8-GPU distributed training with DeepSpeed
- Implements GRPO (Group Relative Policy Optimization)
- Saves checkpoints to `trained_model/`

### Multi-Node Training (Slurm)

For models 32B+ parameters across multiple nodes:

```bash
sbatch examples/grpo_32B_multi_nodes.sh
```

This script [examples/grpo_32B_multi_nodes.sh]():
- Configures Slurm job parameters (nodes, tasks, partition)
- Sets up distributed environment variables
- Launches synchronized multi-node training
- Implements advanced checkpointing for fault tolerance

**Important Note:** Well-trained drafters maintain high acceptance rates over many RL steps. We recommend updating the drafter opportunistically rather than every step to avoid GPU contention between training and drafter updates.

For detailed explanations of the training loop and adaptive drafter updates, see [FastRL Core Concepts](#3).

## Training Output Structure

After running a training job, your directory structure will look like:

```
fastrl/
├── trained_model/                    # Training checkpoints
│   ├── checkpoint-step-100/          # Periodic checkpoints
│   │   ├── actor/                    # Target model weights
│   │   └── drafter/                  # Eagle drafter weights
│   ├── checkpoint-step-200/
│   └── final/
├── logs/                             # Training logs
│   ├── tensorboard/                  # TensorBoard events
│   └── training.log                  # Text logs
└── cache/                            # Temporary cache files
```

The checkpoints at [trained_model/]() contain:
- **actor/**: The main policy model (target model) weights
- **drafter/**: The Eagle drafter weights aligned to the current policy
- **config.json**: Training configuration snapshot
- **optimizer.pt**: Optimizer state for resuming training

## Verification Checklist

Before proceeding to production training, verify:

- [ ] Installation completed without errors ([Installation](#2.1))
- [ ] Speed benchmark shows expected speedup (2-3.5x)
- [ ] Eagle model loaded successfully (check for `fc` layer in model)
- [ ] Sample training job completes at least one rollout-update cycle
- [ ] Checkpoints are being saved to `trained_model/`
- [ ] GPU memory usage is within expected bounds
- [ ] (Multi-node only) All nodes successfully communicate via distributed backend

## Next Steps

After completing the getting started workflow:

1. **Understand Core Concepts**: Read [FastRL Core Concepts](#3) to understand lossless on-policy RL, adaptive rollout, and drafter training
2. **Customize Training**: Modify [examples/grpo_7B.sh]() or [examples/grpo_32B_multi_nodes.sh]() for your specific use case
3. **Configure DeepSpeed**: Optimize memory and compute efficiency with [DeepSpeed Configuration](#5.1)
4. **Train Custom Eagle Models**: Follow [Eagle Model Training System](#4) to create drafters for new base models
5. **Optimize Performance**: See [Performance Optimization](#8.3) for advanced tuning

## Common Issues and Quick Fixes

| Issue | Likely Cause | Solution |
|-------|-------------|----------|
| `ImportError: No module named 'verl'` | FastRL not installed | Run `pip install -e .` from repository root |
| `flash_attn not found` | Incorrect wheel version | Check Python/CUDA versions, reinstall correct wheel |
| Low acceptance rate in benchmark | Prefix mismatch | Ensure Eagle model prefix matches your data format |
| OOM during training | Insufficient GPU memory | Reduce batch size, enable gradient checkpointing, or use smaller model |
| SGLang import fails | Submodule not initialized | Run `git submodule update --init --recursive` |

For detailed troubleshooting, see [Quick Start Examples](#2.2).

**Sources:** [README.md:1-131](), [eagle-train/README.md:1-59]()

---

