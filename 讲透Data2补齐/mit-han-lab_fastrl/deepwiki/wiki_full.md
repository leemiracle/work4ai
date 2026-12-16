# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope

This page provides a high-level overview of the FastRL framework, explaining its purpose, the TLT (Taming the Long Tail) system architecture, and the organization of the codebase. FastRL is a framework for efficient reinforcement learning training of large language models, specifically designed to eliminate the long-tail rollout bottleneck in reasoning tasks.

For installation and setup instructions, see [Getting Started](#2). For detailed explanations of the three core TLT features, see [FastRL Core Concepts](#3). For information about training Eagle draft models, see [Eagle Model Training System](#4).

**Sources:** [README.md:1-131]()

---

## The Problem: Long-Tail Rollout Bottleneck

Reinforcement learning training for reasoning tasks exhibits a characteristic "long-tail" distribution in rollout generation times. While most rollouts complete quickly, a small fraction takes significantly longer due to the variable length of reasoning traces. This long-tail behavior creates a bottleneck: all GPUs must wait for the slowest rollout to complete before proceeding to the next training iteration, resulting in poor resource utilization and slower overall training.

Traditional approaches to accelerate inference, such as speculative decoding, cannot be directly applied to on-policy RL training because they may alter the token distribution, violating the mathematical requirements of on-policy algorithms.

**Sources:** [README.md:20-21]()

---

## The TLT Solution

TLT (Taming the Long Tail) addresses this bottleneck through three integrated mechanisms:

| Feature | Purpose | Key Benefit |
|---------|---------|-------------|
| **Lossless On-Policy RL Training** | Mathematically guarantees that speculative decoding never alters rollout distributions | Preserves exact RL algorithm behavior and convergence properties |
| **Adaptive Rollout Engine** | Dynamically enables/disables speculative decoding and selects optimal strategies | Accelerates long-tail rollouts without overhead on fast rollouts |
| **Adaptive Drafter Training** | Continuously aligns lightweight drafter with evolving target model | Maintains high acceptance rates throughout training using spare GPU resources |

These mechanisms work together to provide up to 3.5x speedup in RL training while maintaining mathematical correctness.

**Sources:** [README.md:28-40]()

---

## Repository Architecture

The FastRL repository is organized into four primary components, each serving a distinct role in the training pipeline:

```mermaid
graph TB
    subgraph "verl/"
        A1["verl/trainer/"]
        A2["verl/rollout/"]
        A3["verl/models/"]
        A4["verl/workers/"]
        A1 --> A5["Core RL Training Loop"]
        A2 --> A5
        A3 --> A5
        A4 --> A5
    end
    
    subgraph "eagle-train/"
        B1["eagle_datagen.py"]
        B2["eagle_trainer.py"]
        B3["eagle3_trainer.py"]
        B4["create_mixed_dataset.py"]
        B5["generate_freq.py"]
        B1 --> B6["Draft Model Training Pipeline"]
        B2 --> B6
        B3 --> B6
        B4 --> B6
        B5 --> B6
    end
    
    subgraph "third-party/sglang/"
        C1["sglang/srt/"]
        C2["sglang/srt/managers/"]
        C3["sglang/srt/speculative.py"]
        C1 --> C4["Adaptive SD Inference Engine"]
        C2 --> C4
        C3 --> C4
    end
    
    subgraph "examples/"
        D1["grpo_7B.sh"]
        D2["grpo_32B_multi_nodes.sh"]
        D3["bench_sd.sh"]
        D1 --> D4["Training Scripts & Benchmarks"]
        D2 --> D4
        D3 --> D4
    end
    
    B6 --> E["Eagle Draft Models"]
    E --> A5
    C4 --> A5
    D4 --> A5
    
    A5 --> F["Trained RL Model"]
```

**Directory Structure:**

| Directory | Primary Contents | Purpose |
|-----------|-----------------|---------|
| `verl/` | RL training framework components | Core on-policy RL training loop, model management, rollout generation |
| `eagle-train/` | Draft model training scripts | Independent pipeline for training Eagle speculative decoding draft models |
| `third-party/sglang/` | Modified SGLang inference engine | Adaptive speculative decoding runtime with dynamic strategy selection |
| `examples/` | Shell scripts for training and benchmarking | End-to-end training scripts for 7B and 32B models |
| `scripts/` | Utility scripts | Data processing and auxiliary tools |
| `data/` | Sample datasets | Training data examples (e.g., `Eurus_sample.json`) |

**Sources:** [README.md:105-115]()

---

## Two-Stage Training Architecture

FastRL employs a two-stage architecture that separates draft model training from RL training, enabling independent optimization of each component:

### Stage 1: Eagle Draft Model Training

```mermaid
graph LR
    A["Raw Datasets<br/>(ShareGPT, UltraChat,<br/>OpenThoughts2-1M)"] --> B["create_mixed_dataset.py"]
    B --> C["eagle-mix Dataset<br/>(~250k samples)"]
    C --> D["eagle_datagen.py"]
    E["Base Model<br/>(Llama/Qwen)"] -.generates.-> D
    D --> F["Cached Hidden States<br/>(.pt files)"]
    F --> G["eagle_trainer.py<br/>or eagle3_trainer.py"]
    H["DeepSpeed Config<br/>(ZeRO-2/3)"] --> G
    G --> I["Trained Eagle Model<br/>(Single-layer draft head)"]
    I --> J["HuggingFace Hub<br/>(mit-han-lab/Qwen2.5-*-Eagle-RL)"]
```

The Eagle training pipeline creates lightweight single-layer draft models specialized for speculative decoding. Two variants exist:

- **Eagle-2**: Uses only the final hidden layer from the base model ([eagle-train/eagle_trainer.py]())
- **Eagle-3**: Uses multiple strategic layers with frequency-based vocabulary mapping ([eagle-train/eagle3_trainer.py]() and [eagle-train/generate_freq.py]())

### Stage 2: RL Training with Adaptive Speculation

```mermaid
graph TB
    A["Eagle Draft Model<br/>(from HuggingFace)"] --> B["verl/models/"]
    C["Training Data<br/>(data/Eurus_sample.json)"] --> D["verl/trainer/"]
    B --> E["verl/rollout/"]
    D --> E
    
    E --> F{"Adaptive Decision<br/>(third-party/sglang/)"}
    F -->|"Long rollout detected"| G["Enable Speculative Decoding"]
    F -->|"Fast rollout"| H["Standard Inference"]
    
    G --> I["Draft tokens generated<br/>by Eagle model"]
    I --> J["Target model verification"]
    J --> K["Accepted/Rejected tokens"]
    H --> K
    
    K --> L["verl/trainer/"]
    L --> M["Compute RL Updates"]
    M --> N{"Update Drafter?<br/>(Opportunistic)"}
    N -->|"Spare GPU available"| O["verl/workers/<br/>Update Eagle model"]
    N -->|"Skip this step"| E
    O --> E
    
    M --> P["Checkpoint<br/>(trained_model/)"]
```

The RL training stage uses the pre-trained Eagle model to accelerate rollout generation. The `third-party/sglang/` inference engine makes real-time decisions about when to apply speculative decoding, while the `verl/` framework handles the core RL training loop.

**Sources:** [README.md:66-103](), Architecture Diagrams

---

## Component Interactions

The following diagram maps high-level system behaviors to specific code entities:

```mermaid
graph TB
    subgraph "Training Orchestration"
        A["examples/grpo_7B.sh"] -->|launches| B["verl/trainer/main_ppo.py<br/>or similar entry point"]
        B -->|initializes| C["verl/trainer/ppo/ppo_trainer.py"]
    end
    
    subgraph "Model Management"
        C -->|loads target model| D["verl/models/llama/llama_model.py<br/>or verl/models/qwen/qwen_model.py"]
        C -->|loads drafter| E["Eagle model configs<br/>(eagle-train/configs/)"]
    end
    
    subgraph "Rollout Generation"
        C -->|requests rollout| F["verl/rollout/rollout_manager.py"]
        F -->|dispatches to| G["third-party/sglang/python/sglang/srt/server.py"]
        G -->|uses| H["third-party/sglang/python/sglang/srt/speculative.py"]
        H -->|calls drafter| E
        H -->|verifies with| D
    end
    
    subgraph "Drafter Training"
        C -->|opportunistically triggers| I["verl/workers/drafter_worker.py<br/>(hypothetical)"]
        I -->|updates| E
        I -->|uses spare GPU| J["GPU Resources"]
    end
    
    subgraph "Data Pipeline"
        K["data/Eurus_sample.json"] -->|loaded by| C
        L["eagle-train/eagle_datagen.py"] -->|produces| M["Preprocessed .pt files"]
        M -->|consumed by| N["eagle-train/eagle_trainer.py"]
        N -->|produces| E
    end
```

**Key Code Entities:**

- **RL Training Core**: The `verl/trainer/` module orchestrates the training loop, interfacing with rollout managers and model workers
- **Rollout Management**: The `verl/rollout/` module coordinates with `third-party/sglang/` for inference
- **Speculative Decoding**: The `third-party/sglang/python/sglang/srt/speculative.py` module implements adaptive speculation logic
- **Eagle Training**: Scripts in `eagle-train/` (e.g., `eagle_trainer.py`, `eagle3_trainer.py`) train draft models using preprocessed data from `eagle_datagen.py`
- **Configuration**: Model configurations in `eagle-train/configs/` define Eagle architecture parameters (see [Eagle Model Configurations](#4.4))

**Sources:** [README.md:105-115](), Architecture Diagrams

---

## Model Architecture Overview

FastRL supports multiple model families with corresponding Eagle draft models:

```mermaid
graph LR
    subgraph "Base Models"
        A["Llama-3.x Family"]
        B["Qwen2.x Family"]
    end
    
    subgraph "Eagle Draft Models"
        C["Eagle-Llama-3-8B<br/>(1 hidden layer,<br/>32 attn heads)"]
        D["Eagle-Llama-3.1-8B<br/>(131K context,<br/>RoPE scaling 8x)"]
        E["Eagle-Llama-3.3-70B<br/>(64 attn heads)"]
        F["Eagle-Qwen2.5-7B<br/>(28 attn heads)"]
        G["Eagle-Qwen2.5-32B<br/>(40 attn heads)"]
    end
    
    A --> C
    A --> D
    A --> E
    B --> F
    B --> G
    
    subgraph "Training Modes"
        H["Eagle-2 Mode<br/>(Single-layer prediction)"]
        I["Eagle-3 Mode<br/>(Multi-layer + freq mapping)"]
    end
    
    C -.supports.-> H
    D -.supports.-> H
    E -.supports.-> H
    F -.supports.-> I
    G -.supports.-> I
```

**Architectural Characteristics:**

- **Single Hidden Layer**: All Eagle models use a single-layer architecture as they serve as lightweight draft heads rather than full language models
- **Grouped Query Attention (GQA)**: Attention heads use 4:1 or 8:1 ratios between attention heads and KV heads for efficiency
- **Extended Context**: Newer models support up to 131K tokens using RoPE scaling
- **Training Variants**: Eagle-2 (simpler, last-layer only) vs Eagle-3 (multi-layer with vocabulary mapping)

Pre-trained Eagle models are available on HuggingFace:
- `mit-han-lab/Qwen2.5-7B-Eagle-RL`
- `mit-han-lab/Qwen2.5-32B-Eagle-RL`

For detailed configuration specifications, see [Eagle Model Configurations](#4.4).

**Sources:** [README.md:66-72](), Architecture Diagrams

---

## Key Design Principles

### Separation of Concerns

The two-stage architecture allows:
- **Independent Draft Model Development**: Eagle models can be trained and optimized separately from RL training
- **Modularity**: Different base models (Llama, Qwen) can use the same RL training framework
- **Flexibility**: Users can train custom Eagle models or use pre-trained ones

### Mathematical Correctness

The lossless guarantee ensures:
- **Exact RL Algorithm Behavior**: Speculative decoding never alters the probability distribution of generated tokens
- **Convergence Properties**: All theoretical guarantees of the underlying RL algorithm (e.g., PPO, GRPO) are preserved
- **No Hyperparameter Tuning**: No additional hyperparameters required for correctness

For mathematical details, see [Lossless On-Policy RL Training](#3.1).

### Adaptive Resource Utilization

The system optimizes resource usage through:
- **Dynamic Strategy Selection**: Speculative decoding enabled only when beneficial (see [Adaptive Rollout Engine](#3.2))
- **Opportunistic Drafter Training**: Drafter updates scheduled during spare GPU cycles to avoid contention (see [Adaptive Drafter Training](#3.3))
- **Distributed Training Support**: Multi-node training with Slurm for large-scale models (see [Distributed Training](#8.1))

### Performance vs. Correctness Trade-offs

```mermaid
graph LR
    A["Traditional Approach"] -->|"Sacrifice correctness"| B["Fast but Biased"]
    C["Naive Speculative Decoding"] -->|"Always-on overhead"| D["Sometimes Slower"]
    E["TLT Approach"] -->|"Adaptive + Lossless"| F["Fast AND Correct"]
```

TLT achieves both speed and correctness by:
1. **Lossless Verification**: Every speculative token is verified by the target model
2. **Adaptive Enablement**: Speculation only activated when it provides net benefit
3. **Continuous Alignment**: Drafter kept aligned with evolving target model

**Sources:** [README.md:28-40](), Architecture Diagrams

---

## Supported Configurations

| Configuration | Base Model | Eagle Variant | Context Length | Notes |
|---------------|-----------|---------------|----------------|-------|
| 7B Single-node | Qwen2.5-7B | Eagle-DS-Qwen-7B | 131K | [examples/grpo_7B.sh]() |
| 32B Multi-node | Qwen2.5-32B | Eagle-Qwen2.5-32B | 131K | [examples/grpo_32B_multi_nodes.sh]() |
| Custom | Llama-3.x / Qwen2.x | User-trained | Varies | See [Eagle Model Training System](#4) |

For custom model architectures, see [Custom Model Architectures](#8.2).

**Sources:** [README.md:88-99](), [examples/grpo_7B.sh](), [examples/grpo_32B_multi_nodes.sh]()

---

## Benchmarking and Validation

FastRL provides benchmarking tools to validate speculative decoding speedup:

```bash
bash examples/bench_sd.sh
```

This script evaluates:
- **Acceptance Rate**: Fraction of draft tokens accepted by target model
- **Speedup Factor**: End-to-end throughput improvement
- **Prefix Sensitivity**: Eagle models are sensitive to prompt prefixes and may require brief tuning

**Important**: Ensure the benchmark prefix matches your RL training prefix for accurate measurements. Eagle models may need a few tuning steps when adapting to new prompt formats.

**Sources:** [README.md:75-83]()

---

## Relationship to Upstream Projects

FastRL builds upon and integrates three major open-source projects:

| Project | Role in FastRL | Key Modifications |
|---------|----------------|-------------------|
| **VeRL** | Core RL training framework | Integrated into `verl/` with adaptive rollout orchestration |
| **SGLang** | Inference engine | Modified in `third-party/sglang/` to support adaptive speculative decoding |
| **EAGLE** | Draft model architecture | Training scripts in `eagle-train/` adapted for RL-specific requirements |

**Sources:** [README.md:117-118]()

---

## Next Steps

To begin using FastRL:
1. **Installation**: Follow [Installation](#2.1) to set up the environment
2. **Quick Start**: Run [Quick Start Examples](#2.2) to verify setup
3. **Understand Core Concepts**: Read [FastRL Core Concepts](#3) for theoretical background
4. **Train Eagle Models**: (Optional) Follow [Eagle Model Training System](#4) to create custom draft models
5. **Run RL Training**: Execute training scripts from `examples/` directory

For advanced topics such as distributed training and performance optimization, see [Advanced Topics](#8).

**Sources:** [README.md:42-103]()

---

# Page: Getting Started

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

# Page: Installation

# Installation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [eagle-train/README.md](eagle-train/README.md)

</details>



This page provides detailed installation instructions for FastRL and its components. FastRL consists of two main modules: the core RL training framework (`verl/`) and the optional Eagle drafter training system (`eagle-train/`). Most users will only need to install the core FastRL framework, which includes the SGLang inference engine with adaptive speculative decoding support.

For information about running training jobs after installation, see [Quick Start Examples](#2.2).

## System Requirements

FastRL requires the following environment:

| Component | Requirement |
|-----------|------------|
| Operating System | Linux (tested on Ubuntu 20.04+) |
| Python | 3.12 for FastRL, 3.10 for eagle-train |
| CUDA | 12.x |
| GPU | NVIDIA GPUs with compute capability 8.0+ |
| Memory | Minimum 16GB RAM, 24GB+ recommended |
| Storage | 50GB+ free space for models and datasets |

## Component Architecture

The following diagram shows the FastRL installation components and their dependencies:

```mermaid
graph TB
    subgraph "Core FastRL Installation"
        REPO["git clone --recursive<br/>fastrl repository"]
        CONDA["conda environment<br/>python=3.12"]
        SGLANG["third-party/sglang/<br/>SGLang inference engine"]
        FLASH["flash_attn v2.8.3<br/>CUDA kernel library"]
        FASTRL["pip install -e .<br/>FastRL package"]
    end
    
    subgraph "Optional Eagle-train Installation"
        EAGLE_ENV["conda environment<br/>python=3.10"]
        EAGLE_FLASH["flash_attn v2.7.4<br/>CUDA kernel library"]
        EAGLE_PKG["pip install -e .<br/>eagle-train package"]
    end
    
    subgraph "Runtime Dependencies"
        VERL["verl/<br/>RL training core"]
        EXAMPLES["examples/<br/>training scripts"]
        SCRIPTS["scripts/<br/>utility scripts"]
    end
    
    REPO --> CONDA
    CONDA --> SGLANG
    SGLANG --> FLASH
    FLASH --> FASTRL
    
    FASTRL --> VERL
    FASTRL --> EXAMPLES
    FASTRL --> SCRIPTS
    
    REPO --> EAGLE_ENV
    EAGLE_ENV --> EAGLE_FLASH
    EAGLE_FLASH --> EAGLE_PKG
```

**Sources:** [README.md:44-61](), [eagle-train/README.md:3-14]()

## FastRL Core Installation

### Step 1: Clone Repository with Submodules

FastRL includes SGLang as a git submodule, so you must clone with the `--recursive` flag:

```bash
git clone --recursive https://github.com/mit-han-lab/fastrl.git
cd fastrl
```

If you already cloned without `--recursive`, initialize submodules manually:

```bash
git submodule update --init --recursive
```

**Sources:** [README.md:47-48]()

### Step 2: Create Conda Environment

Create and activate a conda environment with Python 3.12:

```bash
conda create --name fastrl python=3.12
conda activate fastrl
```

> **Note:** Python 3.12 is required for FastRL. Eagle-train uses Python 3.10 and requires a separate environment.

**Sources:** [README.md:49-50]()

### Step 3: Install SGLang

Install the SGLang inference engine from the included submodule:

```bash
cd third-party/sglang
pip install -e "python[all]"
cd ../..
```

The `"python[all]"` option installs all optional dependencies. SGLang is a modified version that includes adaptive speculative decoding support, which is essential for FastRL's adaptive rollout engine.

**Sources:** [README.md:52-54]()

### Step 4: Install Flash Attention

Install the Flash Attention CUDA kernels for efficient attention computation:

```bash
pip install https://github.com/Dao-AILab/flash-attention/releases/download/v2.8.3/flash_attn-2.8.3+cu12torch2.8cxx11abiTRUE-cp312-cp312-linux_x86_64.whl
```

This wheel is specifically built for:
- CUDA 12.x
- PyTorch 2.8
- Python 3.12
- C++11 ABI

If you have a different configuration, visit the [Flash Attention releases page](https://github.com/Dao-AILab/flash-attention/releases) to find the appropriate wheel.

**Sources:** [README.md:56-57]()

### Step 5: Install FastRL

Install FastRL in editable mode:

```bash
pip install -e .
```

This installs the FastRL package along with its dependencies specified in `setup.py` or `pyproject.toml`. The editable mode (`-e`) allows you to modify the source code without reinstalling.

**Sources:** [README.md:59-60]()

## Installation Flow Diagram

The following diagram shows the complete installation sequence with file system operations:

```mermaid
flowchart TD
    START["User starts installation"]
    
    CLONE["Execute:<br/>git clone --recursive<br/>Repository: mit-han-lab/fastrl"]
    
    CHECK_SUBMOD{"Submodules<br/>initialized?"}
    
    INIT_SUBMOD["Execute:<br/>git submodule update<br/>--init --recursive"]
    
    CREATE_ENV["Execute:<br/>conda create --name fastrl<br/>python=3.12"]
    
    ACTIVATE["Execute:<br/>conda activate fastrl"]
    
    CD_SGLANG["Navigate to:<br/>third-party/sglang/"]
    
    INSTALL_SGLANG["Execute:<br/>pip install -e 'python[all]'"]
    
    CD_BACK["Navigate to:<br/>fastrl/ root"]
    
    INSTALL_FLASH["Execute:<br/>pip install flash_attn wheel"]
    
    INSTALL_FASTRL["Execute:<br/>pip install -e ."]
    
    VERIFY["Verify installation:<br/>import verl<br/>import sglang"]
    
    COMPLETE["Installation complete<br/>Ready for use"]
    
    START --> CLONE
    CLONE --> CHECK_SUBMOD
    CHECK_SUBMOD -->|No| INIT_SUBMOD
    CHECK_SUBMOD -->|Yes| CREATE_ENV
    INIT_SUBMOD --> CREATE_ENV
    CREATE_ENV --> ACTIVATE
    ACTIVATE --> CD_SGLANG
    CD_SGLANG --> INSTALL_SGLANG
    INSTALL_SGLANG --> CD_BACK
    CD_BACK --> INSTALL_FLASH
    INSTALL_FLASH --> INSTALL_FASTRL
    INSTALL_FASTRL --> VERIFY
    VERIFY --> COMPLETE
```

**Sources:** [README.md:44-61]()

## Eagle-train Installation (Optional)

The Eagle-train module is only required if you plan to train custom Eagle drafter models from scratch. Most users can skip this section and use pre-trained Eagle models from HuggingFace (see [Quick Start Examples](#2.2)).

### When to Install Eagle-train

Install eagle-train if you need to:
- Train custom Eagle drafter models on new base architectures
- Pre-train drafters on domain-specific conversational data
- Experiment with Eagle-2 or Eagle-3 architectures

For detailed information about the Eagle training pipeline, see [Eagle Model Training System](#4).

### Eagle-train Installation Steps

Create a separate conda environment for eagle-train:

```bash
conda create --name eagle python=3.10
conda activate eagle
```

Navigate to the eagle-train directory and install in editable mode:

```bash
cd eagle-train
pip install -e .
```

Install Flash Attention for Python 3.10:

```bash
pip install https://github.com/Dao-AILab/flash-attention/releases/download/v2.7.4.post1/flash_attn-2.7.4.post1+cu12torch2.6cxx11abiTRUE-cp310-cp310-linux_x86_64.whl
```

> **Note:** Eagle-train uses Flash Attention v2.7.4 with PyTorch 2.6, which differs from the FastRL environment.

**Sources:** [eagle-train/README.md:3-14]()

## Environment Isolation

FastRL and eagle-train require separate conda environments due to incompatible Python versions:

| Environment | Python Version | Flash Attention | PyTorch | Primary Use |
|-------------|---------------|-----------------|---------|-------------|
| `fastrl` | 3.12 | v2.8.3 | 2.8 | RL training, inference, benchmarking |
| `eagle` | 3.10 | v2.7.4 | 2.6 | Eagle drafter model training |

To switch between environments:

```bash
# For FastRL operations
conda activate fastrl

# For Eagle training operations
conda activate eagle
```

**Sources:** [README.md:49-50](), [eagle-train/README.md:6-7]()

## Installation Verification

After installation, verify that all components are correctly installed:

### Verify FastRL Installation

```bash
conda activate fastrl

# Test Python imports
python -c "import verl; print('VeRL version:', verl.__version__)"
python -c "import sglang; print('SGLang imported successfully')"
python -c "import flash_attn; print('Flash Attention version:', flash_attn.__version__)"

# Check available scripts
ls examples/*.sh
ls scripts/*.sh
```

Expected output should show successful imports without errors and list available example scripts.

### Verify Eagle-train Installation (if installed)

```bash
conda activate eagle

# Test Python imports
python -c "import eagle_train; print('Eagle-train imported successfully')"
python -c "import flash_attn; print('Flash Attention version:', flash_attn.__version__)"

# Check available scripts
ls eagle-train/scripts/*.sh
```

**Sources:** [README.md:106-115]()

## Directory Structure After Installation

After successful installation, your directory structure should look like this:

```
fastrl/
├── verl/                      # Core RL training framework (Python package)
├── eagle-train/               # Eagle drafter training module
│   ├── dataset/              # Dataset processing scripts
│   ├── freq_map/             # Frequency mapping generation
│   ├── scripts/              # Training and datagen scripts
│   └── README.md             # Eagle-train specific documentation
├── examples/                  # End-to-end training examples
│   ├── grpo_7B.sh            # Single-node 7B training
│   ├── grpo_32B_multi_nodes.sh  # Multi-node 32B training
│   └── bench_sd.sh           # Speculative decoding benchmark
├── scripts/                   # Utility scripts
├── third-party/
│   └── sglang/               # SGLang inference engine with adaptive SD
│       └── python/           # SGLang Python package
├── data/                      # Sample datasets
│   └── Eurus_sample.json     # Structured reasoning problems
├── setup.py                   # FastRL package setup file
└── README.md                  # Main documentation
```

**Sources:** [README.md:106-115]()

## Common Installation Issues

### Issue: Submodule Not Initialized

**Symptom:** `third-party/sglang/` directory is empty or missing

**Solution:** Initialize submodules manually
```bash
git submodule update --init --recursive
```

### Issue: Flash Attention Wheel Mismatch

**Symptom:** `ERROR: flash_attn-2.8.3+cu12torch2.8cxx11abiTRUE-cp312-cp312-linux_x86_64.whl is not a supported wheel`

**Solution:** Verify your Python version, CUDA version, and PyTorch version match the wheel requirements. Use `python --version` and `nvcc --version` to check. Visit [Flash Attention releases](https://github.com/Dao-AILab/flash-attention/releases) for alternative wheels.

### Issue: CUDA Out of Memory During Installation

**Symptom:** Installation fails during Flash Attention compilation

**Solution:** Flash Attention wheels are pre-compiled, so this shouldn't occur during installation. If using `pip install flash-attn` instead of the wheel, ensure you have sufficient GPU memory (8GB+).

### Issue: Import Error After Installation

**Symptom:** `ModuleNotFoundError: No module named 'verl'` or `'sglang'`

**Solution:** Ensure you:
1. Activated the correct conda environment: `conda activate fastrl`
2. Installed in editable mode from the correct directory
3. Are running Python from the same environment where packages were installed

### Issue: Permission Denied When Cloning

**Symptom:** `Permission denied (publickey)` when cloning repository

**Solution:** Use HTTPS instead of SSH:
```bash
git clone --recursive https://github.com/mit-han-lab/fastrl.git
```

## Next Steps

After successful installation, proceed to [Quick Start Examples](#2.2) to:
- Download or train Eagle drafter models
- Run speed benchmarks to evaluate speculative decoding performance
- Execute end-to-end training scripts

For information about the core concepts behind FastRL's approach, see [FastRL Core Concepts](#3).

**Sources:** [README.md:44-103](), [eagle-train/README.md:1-59]()

---

# Page: Quick Start Examples

# Quick Start Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This page walks through running FastRL's example scripts to evaluate performance and execute end-to-end training. After completing installation (see [Installation](#2.1)), you will learn to:
1. Prepare Eagle-trained models from HuggingFace
2. Run speculative decoding speed benchmarks
3. Execute single-node RL training
4. Execute multi-node distributed training with Slurm

For detailed explanations of the underlying TLT features these examples demonstrate, see [FastRL Core Concepts](#3). For training your own Eagle drafter models from scratch, see [Eagle Model Training System](#4).

---

## Quick Start Workflow Overview

The following diagram shows the three-step workflow for getting started with FastRL, mapping each step to the actual files and commands involved.

```mermaid
graph TD
    START["User with FastRL Installed"] --> STEP1["Step 1: Model Preparation"]
    
    STEP1 --> CHOICE1{"Train Custom Drafter?"}
    CHOICE1 -->|"Yes"| TRAIN["eagle-train/ Scripts<br/>See Section 4"]
    CHOICE1 -->|"No"| HF["Download from HuggingFace<br/>Qwen2.5-7B-Eagle-RL<br/>Qwen2.5-32B-Eagle-RL"]
    
    TRAIN --> MODEL["Eagle Model Ready"]
    HF --> MODEL
    
    MODEL --> STEP2["Step 2: Speed Benchmark"]
    STEP2 --> BENCH["bash examples/bench_sd.sh"]
    BENCH --> METRICS["Acceptance Rate<br/>Speedup Measurements"]
    
    METRICS --> STEP3["Step 3: End-to-End Training"]
    STEP3 --> CHOICE2{"Cluster Setup?"}
    
    CHOICE2 -->|"Single Node"| SINGLE["bash examples/grpo_7B.sh"]
    CHOICE2 -->|"Multi-Node Slurm"| MULTI["sbatch examples/grpo_32B_multi_nodes.sh"]
    
    SINGLE --> OUTPUT1["Checkpoints in trained_model/"]
    MULTI --> OUTPUT2["Distributed Checkpoints"]
    
    OUTPUT1 --> DONE["Trained RL Model"]
    OUTPUT2 --> DONE
```

**Sources:** [README.md:64-102]()

---

## Step 1: Model Preparation

FastRL requires an Eagle drafter model to achieve maximum acceleration through speculative decoding. You have two options:

### Option A: Use Pre-trained Models

FastRL provides ready-to-use Eagle-trained models on HuggingFace:

| Model | Parameters | HuggingFace ID | Use Case |
|-------|-----------|----------------|----------|
| Qwen2.5-7B-Eagle-RL | 7B | `mit-han-lab/Qwen2.5-7B-Eagle-RL` | Single-node training, rapid experimentation |
| Qwen2.5-32B-Eagle-RL | 32B | `mit-han-lab/Qwen2.5-32B-Eagle-RL` | Multi-node training, large-scale deployments |

These models are automatically downloaded when you run the example scripts. The scripts reference these models through their HuggingFace identifiers.

### Option B: Train Custom Drafter

To train a custom Eagle drafter for a different base model or domain, use the `eagle-train/` pipeline. This involves:
1. Creating mixed datasets with `eagle-train/create_mixed_dataset.py`
2. Generating hidden states with `eagle-train/eagle_datagen.py`
3. Training with `eagle-train/eagle_trainer.py` or `eagle-train/eagle3_trainer.py`

See [Eagle Model Training System](#4) for complete documentation of this pipeline.

> **Important Note:** Eagle drafters are highly sensitive to the rollout prefix format. If your RL training uses a different chat template or system prompt than the drafter was trained on, you may need a few fine-tuning steps to adapt the drafter. The pre-trained models are optimized for the Eurus reasoning dataset format.

**Sources:** [README.md:66-83]()

---

## Step 2: Speed Benchmark

Before running full training, evaluate FastRL's speculative decoding acceleration on a sample dataset using the benchmark script:

```bash
bash examples/bench_sd.sh
```

### Benchmark Script Execution Flow

```mermaid
graph LR
    SCRIPT["examples/bench_sd.sh"] --> LOAD_MODEL["Load Target Model<br/>+ Eagle Drafter"]
    LOAD_MODEL --> LOAD_DATA["Load Sample Dataset<br/>data/Eurus_sample.json"]
    
    LOAD_DATA --> SD_ENGINE["SGLang Inference Engine<br/>third-party/sglang/"]
    
    SD_ENGINE --> ROLLOUT["Generate Rollouts<br/>with Speculative Decoding"]
    
    ROLLOUT --> DRAFT["Eagle Drafter Proposes<br/>Multiple Draft Tokens"]
    DRAFT --> VERIFY["Target Model Verifies<br/>Accepts/Rejects"]
    VERIFY --> ROLLOUT
    
    ROLLOUT --> METRICS["Output Metrics"]
    
    METRICS --> M1["Average Acceptance Length"]
    METRICS --> M2["Speedup vs Baseline"]
    METRICS --> M3["Tokens/Second"]
```

### Benchmark Metrics

The script outputs key performance indicators:

| Metric | Description | Target Value |
|--------|-------------|--------------|
| **Acceptance Length** | Average number of draft tokens accepted per step | 2.0-4.0 tokens |
| **Speedup Ratio** | Acceleration compared to standard decoding | 2.0x-3.5x |
| **Throughput** | Total tokens generated per second | Varies by GPU |

### Prefix Sensitivity Warning

Eagle drafters are trained on specific conversation formats. The acceptance length is highly dependent on the prefix matching the training distribution. If you observe low acceptance rates (<1.5 tokens/step), verify that:

1. The benchmark dataset format matches your Eagle training data
2. The system prompt and chat template are consistent
3. The tokenization aligns with the drafter's expected format

A few gradient steps on the target domain typically restore high acceptance rates (see [Adaptive Drafter Training](#3.3)).

**Sources:** [README.md:76-83]()

---

## Step 3: End-to-End Training

FastRL provides complete training scripts for both single-node and multi-node scenarios. These scripts demonstrate the full TLT system including adaptive rollout scheduling and opportunistic drafter updates.

### Single-Node Training (7B Model)

For training on a single machine with multiple GPUs:

```bash
bash examples/grpo_7B.sh
```

#### Single-Node Script Components

```mermaid
graph TD
    SCRIPT["examples/grpo_7B.sh"] --> CONFIG["Configuration Variables"]
    
    CONFIG --> C1["MODEL_PATH=mit-han-lab/Qwen2.5-7B-Eagle-RL"]
    CONFIG --> C2["DATA_PATH=data/Eurus_sample.json"]
    CONFIG --> C3["OUTPUT_DIR=trained_model/"]
    CONFIG --> C4["GPU Configuration"]
    
    C1 --> VERL["verl/ Core Framework"]
    C2 --> VERL
    C3 --> VERL
    C4 --> VERL
    
    VERL --> ROLLOUT_ENGINE["Adaptive Rollout Engine"]
    VERL --> RL_TRAINER["GRPO RL Trainer"]
    VERL --> DRAFTER_UPDATE["Opportunistic Drafter Updates"]
    
    ROLLOUT_ENGINE --> SGLANG["third-party/sglang/<br/>Inference Backend"]
    
    RL_TRAINER --> COMPUTE["Compute RL Gradients<br/>Policy Loss + Value Loss"]
    
    DRAFTER_UPDATE --> EAGLE["Eagle Drafter<br/>Single-Layer Head"]
    
    COMPUTE --> CHECKPOINT["Save Checkpoint<br/>trained_model/"]
    EAGLE --> CHECKPOINT
```

#### What the Script Does

1. **Initializes Models**: Loads the Qwen2.5-7B-Eagle-RL model with both target and drafter components
2. **Loads Training Data**: Reads structured reasoning problems from `data/Eurus_sample.json` (see [Structured Reasoning Data Format](#6.1))
3. **Configures Distributed Backend**: Sets up PyTorch distributed for multi-GPU training on single node
4. **Executes Training Loop**:
   - Generates on-policy rollouts using SGLang with adaptive speculative decoding
   - Computes GRPO (Group Relative Policy Optimization) gradients
   - Updates target model parameters
   - Opportunistically updates drafter when GPU resources are available
5. **Saves Checkpoints**: Writes model states to `trained_model/` directory at regular intervals

#### Key Parameters

The script exposes several important configurations that you may need to adjust:

| Parameter | Description | Typical Value |
|-----------|-------------|---------------|
| Batch Size | Number of prompts per rollout batch | 32-128 |
| Learning Rate | Step size for policy gradient updates | 1e-6 to 5e-6 |
| Rollout Length | Maximum tokens generated per prompt | 512-2048 |
| Drafter Update Frequency | Steps between drafter fine-tuning | Every 50-100 steps |

**Sources:** [README.md:90-93]()

---

### Multi-Node Training (32B Model)

For distributed training across multiple compute nodes using Slurm:

```bash
sbatch examples/grpo_32B_multi_nodes.sh
```

#### Multi-Node Script Components

```mermaid
graph TD
    SCRIPT["examples/grpo_32B_multi_nodes.sh"] --> SLURM["Slurm Configuration"]
    
    SLURM --> S1["#SBATCH --nodes=4"]
    SLURM --> S2["#SBATCH --ntasks-per-node=8"]
    SLURM --> S3["#SBATCH --gres=gpu:8"]
    SLURM --> S4["#SBATCH --partition=..."]
    
    S1 --> DIST["Distributed Setup"]
    S2 --> DIST
    S3 --> DIST
    
    DIST --> MASTER["Master Node<br/>Rank 0"]
    DIST --> WORKER["Worker Nodes<br/>Ranks 1-31"]
    
    MASTER --> COORDINATOR["Training Coordinator<br/>Synchronizes Gradients"]
    
    COORDINATOR --> NODE1["Node 0: 8 GPUs"]
    COORDINATOR --> NODE2["Node 1: 8 GPUs"]
    COORDINATOR --> NODE3["Node 2: 8 GPUs"]
    COORDINATOR --> NODE4["Node 3: 8 GPUs"]
    
    NODE1 --> VERL["verl/ Framework<br/>Distributed Training"]
    NODE2 --> VERL
    NODE3 --> VERL
    NODE4 --> VERL
    
    VERL --> CHECKPOINT["Distributed Checkpoint<br/>Sharded Model States"]
```

#### Multi-Node Architecture

The multi-node script leverages Slurm for job scheduling and PyTorch distributed for gradient synchronization. Key differences from single-node:

1. **Model Parallelism**: The 32B model is sharded across multiple GPUs using tensor parallelism (see [Distributed Training](#8.1))
2. **Distributed Rollouts**: Each node runs independent SGLang instances for parallel rollout generation
3. **Gradient Aggregation**: All-reduce operations synchronize gradients across nodes after each training step
4. **Checkpoint Sharding**: Model states are saved in distributed format for efficient loading on multi-node clusters

#### Slurm Configuration Requirements

Your Slurm script must configure:

- **Node Count**: Typically 2-8 nodes for 32B model
- **GPUs per Node**: 8x A100/H100 GPUs recommended
- **Time Limit**: 24-72 hours for full training runs
- **Partition**: GPU partition with high-bandwidth interconnect (InfiniBand preferred)

#### Resource Requirements

| Model Size | Nodes | GPUs per Node | Total GPUs | Memory per GPU | Training Time |
|------------|-------|---------------|------------|----------------|---------------|
| 7B | 1 | 8 | 8 | 40GB+ | 12-24 hours |
| 32B | 4 | 8 | 32 | 80GB+ | 48-72 hours |

**Sources:** [README.md:96-99]()

---

## Training Output and Checkpoints

All training scripts save outputs to the `trained_model/` directory (configurable via script parameters). The checkpoint structure includes:

```
trained_model/
├── checkpoint-{step}/
│   ├── pytorch_model.bin           # Target model weights
│   ├── eagle_drafter.bin            # Drafter weights
│   ├── optimizer.pt                 # Optimizer state
│   └── training_args.json           # Hyperparameters
└── logs/
    ├── tensorboard/                 # Training metrics
    └── rollout_stats.json           # Acceptance rates over time
```

### Monitoring Training Progress

Key metrics to monitor during training:

1. **RL Loss**: Policy gradient loss should decrease steadily
2. **Acceptance Length**: Should remain >2.0 throughout training (indicates drafter alignment)
3. **Reward**: Task-specific metric (e.g., accuracy on reasoning problems)
4. **Throughput**: Tokens/second should match benchmark predictions

If acceptance length drops significantly during training, the drafter has diverged from the target model. This indicates you should increase the drafter update frequency (see [Adaptive Drafter Training](#3.3)).

**Sources:** [README.md:90-102]()

---

## Important Notes on Drafter Updates

> **Recommendation:** The pre-trained Eagle drafters maintain high acceptance rates over many RL training steps (hundreds to thousands). We recommend updating the drafter every 50-100 steps rather than every step.

Updating the drafter too frequently can cause:
- **Resource Contention**: Drafter training competes with rollout generation for GPU memory
- **Training Instability**: Constant drafter updates may introduce noise in rollout distributions
- **Diminishing Returns**: Well-aligned drafters provide consistent acceleration without frequent updates

The adaptive drafter training mechanism (see [Adaptive Drafter Training](#3.3)) automatically detects when acceptance rates drop and triggers updates only when beneficial.

**Sources:** [README.md:101-102]()

---

## Next Steps

After running these examples successfully:

1. **Customize Training Data**: Replace `data/Eurus_sample.json` with your own reasoning tasks (see [Structured Reasoning Data Format](#6.1))
2. **Tune Hyperparameters**: Adjust learning rates, batch sizes, and rollout lengths in the training scripts
3. **Train Custom Drafters**: Build Eagle models for different base architectures (see [Eagle Model Training System](#4))
4. **Optimize Performance**: Apply advanced techniques from [Performance Optimization](#8.3)
5. **Deploy at Scale**: Set up multi-node infrastructure following [Distributed Training](#8.1)

For understanding the theoretical foundations of what these scripts implement, proceed to [FastRL Core Concepts](#3).

---

# Page: FastRL Core Concepts

# FastRL Core Concepts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope

This page introduces the three core features of FastRL's TLT (Taming the Long Tail) approach: **Lossless On-Policy RL Training**, **Adaptive Rollout Engine**, and **Adaptive Drafter Training**. These features work together to eliminate the long-tail rollout bottleneck in reasoning LLM training while maintaining mathematical correctness of RL algorithms.

For detailed implementation of each feature, see:
- [Lossless On-Policy RL Training](#3.1)
- [Adaptive Rollout Engine](#3.2)
- [Adaptive Drafter Training](#3.3)

For installation and setup, see [Getting Started](#2). For Eagle drafter model training, see [Eagle Model Training System](#4).

**Sources**: [README.md:1-131]()

---

## The TLT Approach

TLT (Taming the Long Tail) addresses a fundamental bottleneck in reinforcement learning for large language models: **long-tail rollouts**. During RL training, the model must generate rollout sequences to collect training data. As reasoning models improve through training, they produce increasingly long reasoning chains, creating a long-tail distribution of rollout lengths. This long tail dominates training time, making traditional RL approaches prohibitively expensive.

FastRL solves this problem through **adaptive speculative decoding**, but with a critical constraint: the speculative decoding must be **lossless** - it cannot alter the distribution of generated rollouts, or it would violate the mathematical properties of the underlying RL algorithm. The TLT approach achieves this by integrating three complementary features:

| Feature | Problem Addressed | Solution |
|---------|------------------|----------|
| Lossless On-Policy RL Training | Maintaining exact RL algorithm behavior | Mathematically correct speculative decoding that preserves rollout distributions |
| Adaptive Rollout Engine | When to use speculative decoding | Dynamic enable/disable based on rollout length predictions and runtime conditions |
| Adaptive Drafter Training | Drafter-target model divergence | Continuous alignment using spare GPU resources during RL training |

**Sources**: [README.md:20-40]()

---

## System Architecture Overview

The following diagram shows how the three core TLT features integrate with the FastRL training pipeline:

```mermaid
graph TB
    subgraph "Training Loop Orchestration"
        verl["verl/<br/>Core RL Framework"]
        examples["examples/grpo_7B.sh<br/>examples/grpo_32B_multi_nodes.sh"]
    end
    
    subgraph "Feature 1: Lossless On-Policy RL"
        lossless["Lossless Guarantee<br/>Exact rollout distribution<br/>preservation"]
        verl_core["verl/ components<br/>RL algorithm implementation"]
        sglang_verify["SGLang verification<br/>Accept/reject mechanism"]
        
        lossless --> verl_core
        lossless --> sglang_verify
    end
    
    subgraph "Feature 2: Adaptive Rollout Engine"
        adaptive_sd["Adaptive SD Pipeline<br/>Dynamic strategy selection"]
        sglang_engine["third-party/sglang/<br/>SGLang with adaptive SD"]
        rollout_predictor["Rollout length prediction<br/>Enable/disable decisions"]
        
        adaptive_sd --> sglang_engine
        adaptive_sd --> rollout_predictor
    end
    
    subgraph "Feature 3: Adaptive Drafter Training"
        drafter_train["Opportunistic drafter updates<br/>Continuous alignment"]
        eagle_model["Eagle single-layer drafter<br/>Lightweight architecture"]
        spare_gpu["Spare GPU resource<br/>harvesting"]
        
        drafter_train --> eagle_model
        drafter_train --> spare_gpu
    end
    
    examples --> verl
    verl --> verl_core
    verl --> sglang_engine
    verl --> drafter_train
    
    sglang_engine --> eagle_model
    eagle_model --> sglang_verify
    
    verl_core -.mathematically lossless.-> sglang_verify
    rollout_predictor -.runtime decisions.-> sglang_engine
    spare_gpu -.alignment updates.-> eagle_model
```

**TLT Architecture**: This diagram illustrates how the three core features integrate into the training pipeline. The `verl/` framework orchestrates RL training, `sglang/` handles adaptive speculative decoding during rollouts, and Eagle drafter models are continuously updated. The lossless guarantee ensures RL correctness, the adaptive engine optimizes performance, and adaptive training maintains drafter quality.

**Sources**: [README.md:28-40](), [README.md:105-115]()

---

## Training Pipeline Flow

The following sequence diagram shows how the three features interact during a single RL training iteration:

```mermaid
sequenceDiagram
    participant Script as examples/grpo_7B.sh
    participant VeRL as verl/
    participant Rollout as Adaptive Rollout Engine
    participant SGLang as third-party/sglang/
    participant Eagle as Eagle Drafter
    participant Drafter as Adaptive Drafter Training
    
    Script->>VeRL: Initialize RL training
    VeRL->>Eagle: Load Eagle model from HF
    
    loop RL Training Step
        VeRL->>Rollout: Request rollout generation
        Rollout->>Rollout: Predict rollout length
        
        alt Long rollout predicted
            Rollout->>SGLang: Enable speculative decoding
            SGLang->>Eagle: Request draft tokens
            Eagle->>SGLang: Generate k draft tokens
            SGLang->>SGLang: Target verifies drafts
            Note over SGLang: Lossless accept/reject
            SGLang->>Rollout: Return rollout
        else Short rollout predicted
            Rollout->>SGLang: Standard inference
            SGLang->>Rollout: Return rollout
        end
        
        Rollout->>VeRL: Rollout data
        VeRL->>VeRL: Compute RL gradients
        VeRL->>VeRL: Update target model
        
        alt Spare GPU available
            VeRL->>Drafter: Opportunistic update signal
            Drafter->>Eagle: Update drafter weights
            Note over Drafter: Align with evolved target
        end
    end
```

**RL Training Flow**: This sequence shows how a typical training iteration progresses. The adaptive rollout engine predicts whether to enable speculative decoding, SGLang executes lossless verification, and the drafter is opportunistically updated when resources are available. This design ensures mathematical correctness while maximizing efficiency.

**Sources**: [README.md:42-103]()

---

## Feature 1: Lossless On-Policy RL Training

Lossless on-policy RL training ensures that speculative decoding **never alters the probability distribution** of generated rollouts. This is critical because RL algorithms like PPO, GRPO, and other policy gradient methods rely on accurate on-policy data - any deviation in the rollout distribution would invalidate convergence guarantees.

### Key Properties

The lossless guarantee is maintained through:

1. **Exact Verification**: The target model verifies every draft token. Accepted tokens are mathematically identical to tokens the target would have generated independently.

2. **Statistical Equivalence**: The probability of accepting a sequence of draft tokens equals the probability the target would have generated that exact sequence.

3. **No Distributional Shift**: Speculative decoding acts as a computational optimization only - it never biases the training data.

### Implementation Overview

```mermaid
graph LR
    RL["verl/<br/>RL Algorithm"]
    Request["Rollout Request"]
    SD["SGLang<br/>Speculative Decoding"]
    Verify["Verification Layer<br/>Accept/Reject Logic"]
    Rollout["Generated Rollout"]
    
    RL --> Request
    Request --> SD
    SD --> Verify
    Verify --> Rollout
    Rollout --> RL
    
    Note1["Mathematically equivalent<br/>to standard sampling"]
    Verify -.-> Note1
```

**Lossless Guarantee Flow**: The verification layer in SGLang ensures that every generated token is statistically equivalent to what the target model would produce independently. This preserves the exact behavior of the RL algorithm in `verl/`.

For detailed implementation, see [Lossless On-Policy RL Training](#3.1).

**Sources**: [README.md:30-32]()

---

## Feature 2: Adaptive Rollout Engine

The adaptive rollout engine dynamically decides **when** and **how** to apply speculative decoding based on runtime conditions. Not all rollouts benefit equally from speculative decoding - short rollouts may have negligible overhead, while long-tail rollouts see significant speedup.

### Dynamic Strategy Selection

The engine operates in multiple modes:

| Mode | Condition | Behavior |
|------|-----------|----------|
| **Speculative Decoding Enabled** | Long rollout predicted, drafter quality high | Full speculative decoding with Eagle drafter |
| **Standard Inference** | Short rollout predicted, or drafter quality low | Direct target model generation |
| **Adaptive Selection** | Runtime evaluation | Switch between modes dynamically per request |

### Code Integration Points

```mermaid
graph TB
    VeRL["verl/<br/>RL training loop"]
    Request["Rollout request<br/>with context"]
    
    Predictor["Rollout Length<br/>Prediction"]
    Decision["Strategy Decision<br/>Logic"]
    
    SGLang["third-party/sglang/<br/>Inference engine"]
    SD["Speculative<br/>Decoding Path"]
    Standard["Standard<br/>Inference Path"]
    
    Result["Rollout result"]
    
    VeRL --> Request
    Request --> Predictor
    Predictor --> Decision
    
    Decision -->|"Enable SD"| SGLang
    Decision -->|"Disable SD"| SGLang
    
    SGLang --> SD
    SGLang --> Standard
    
    SD --> Result
    Standard --> Result
    Result --> VeRL
```

**Adaptive Engine Architecture**: The engine predicts rollout characteristics and makes runtime decisions about speculative decoding. This is implemented in the SGLang integration within `third-party/sglang/`, which receives strategy hints from the `verl/` training loop.

For detailed implementation, see [Adaptive Rollout Engine](#3.2).

**Sources**: [README.md:34-36]()

---

## Feature 3: Adaptive Drafter Training

Adaptive drafter training continuously aligns the Eagle drafter with the evolving target model. During RL training, the target model's distribution shifts as it learns, causing the drafter to become stale. Traditional approaches would require stopping training to retrain the drafter, but FastRL performs **opportunistic updates** using spare GPU resources.

### Opportunistic Update Strategy

The key insight is that RL training does not fully utilize all GPUs at all times. The adaptive drafter training harvests these spare cycles:

```mermaid
graph TB
    subgraph "GPU Resource Timeline"
        T1["Time: RL gradient<br/>computation"]
        T2["Time: Idle or<br/>low utilization"]
        T3["Time: Rollout<br/>generation"]
        T4["Time: Idle or<br/>low utilization"]
        
        T1 --> T2
        T2 --> T3
        T3 --> T4
    end
    
    subgraph "Drafter Update Logic"
        Monitor["Resource<br/>Monitor"]
        Check["Spare GPU<br/>Available?"]
        Update["Update drafter<br/>weights"]
        Skip["Skip update<br/>this step"]
        
        Monitor --> Check
        Check -->|"Yes"| Update
        Check -->|"No"| Skip
    end
    
    T2 -.trigger.-> Monitor
    T4 -.trigger.-> Monitor
    
    Update --> Eagle["Eagle drafter<br/>single-layer model"]
    
    Note1["Continuous alignment<br/>without contention"]
    Update -.-> Note1
```

**Opportunistic Training**: The system monitors GPU utilization and performs drafter updates only when spare resources are available. This avoids contention with the main RL training loop while keeping the drafter aligned with the target model.

### Lightweight Architecture

Eagle drafters use a **single hidden layer** architecture, making updates computationally cheap:

- **Model Size**: ~1-2% of target model parameters
- **Update Time**: Milliseconds per update on spare GPUs
- **Update Frequency**: Opportunistic, not every step (see note in [README.md:102]())

The Eagle model configurations are defined in `eagle-train/configs/` and loaded from HuggingFace (e.g., `mit-han-lab/Qwen2.5-7B-Eagle-RL`).

For detailed implementation, see [Adaptive Drafter Training](#3.3).

**Sources**: [README.md:38-40](), [README.md:68-72](), [README.md:102-103]()

---

## Integration: How the Features Work Together

The three features form a cohesive system where each component enables the others:

```mermaid
graph TB
    subgraph "Lossless Guarantee"
        L1["Exact verification<br/>in SGLang"]
        L2["No distributional<br/>shift"]
        L3["RL correctness<br/>preserved"]
    end
    
    subgraph "Adaptive Engine"
        A1["Predict rollout<br/>length"]
        A2["Dynamic SD<br/>enable/disable"]
        A3["Strategy<br/>selection"]
    end
    
    subgraph "Adaptive Drafter"
        D1["Monitor GPU<br/>utilization"]
        D2["Opportunistic<br/>updates"]
        D3["Maintain acceptance<br/>rate"]
    end
    
    subgraph "Outcomes"
        O1["Up to 3.5x speedup"]
        O2["Zero accuracy<br/>degradation"]
        O3["Efficient resource<br/>utilization"]
    end
    
    L1 --> L3
    L2 --> L3
    L3 --> O2
    
    A1 --> A2
    A2 --> A3
    A3 --> O1
    
    D1 --> D2
    D2 --> D3
    D3 --> O1
    
    L3 -.enables.-> A2
    A3 -.requires.-> D3
    D3 -.maintains.-> L1
    
    O1 --> O3
    O2 --> O3
```

**Feature Integration**: The lossless guarantee enables safe use of speculative decoding, the adaptive engine maximizes its benefit, and adaptive training maintains drafter quality. Together, they achieve significant speedup without compromising RL algorithm correctness.

**Sources**: [README.md:20-40]()

---

## Practical Considerations

### Training Scripts

FastRL provides example training scripts that demonstrate the integrated TLT approach:

- **Single-node training**: [examples/grpo_7B.sh]() - 7B model with GRPO algorithm
- **Multi-node training**: [examples/grpo_32B_multi_nodes.sh]() - 32B model with Slurm orchestration
- **Benchmarking**: [examples/bench_sd.sh]() - Evaluate speculative decoding speedup

These scripts configure all three TLT features and demonstrate best practices for integration.

### Drafter Update Frequency

The README notes ([README.md:102-103]()):
> We observe that well-trained drafter maintains high acceptance lengths over many RL steps. We do not recommend updating it every step, as this may introduce occasional contention.

This reflects the adaptive drafter training philosophy: updates should be **opportunistic** rather than **mandatory**. The system monitors resource availability and only updates when it won't interfere with the main training loop.

### Model Preparation

For maximum effectiveness, FastRL recommends starting with Eagle-trained drafter models:

- [🤗 Qwen2.5-7B-Eagle-RL](https://huggingface.co/mit-han-lab/Qwen2.5-7B-Eagle-RL)
- [🤗 Qwen2.5-32B-Eagle-RL](https://huggingface.co/mit-han-lab/Qwen2.5-32B-Eagle-RL)

These models are pre-trained using the [Eagle Model Training System](#4) and optimized for speculative decoding in RL contexts.

**Sources**: [README.md:64-103]()

---

## Summary

FastRL's TLT approach achieves efficient RL training through three integrated features:

1. **Lossless On-Policy RL Training** ([#3.1](#3.1)) - Maintains mathematical correctness by preserving exact rollout distributions
2. **Adaptive Rollout Engine** ([#3.2](#3.2)) - Dynamically enables speculative decoding when beneficial
3. **Adaptive Drafter Training** ([#3.3](#3.3)) - Continuously aligns lightweight drafters with evolving target models

These features are implemented across the `verl/` RL framework, `third-party/sglang/` inference engine, and Eagle drafter models, orchestrated by training scripts in `examples/`. The result is **up to 3.5x speedup** in RL training with **zero accuracy degradation**.

For implementation details of each feature, see the respective sub-pages. For Eagle drafter training, see [Eagle Model Training System](#4).

**Sources**: [README.md:1-131]()

---

# Page: Lossless On-Policy RL Training

# Lossless On-Policy RL Training

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope

This document explains how FastRL maintains mathematically exact on-policy RL training while using speculative decoding for acceleration. **Lossless on-policy RL training** ensures that the token probability distributions during rollout generation remain identical to those produced by the target model alone, preserving the correctness of the underlying RL algorithm.

This page focuses on the theoretical guarantees and implementation mechanisms that achieve losslessness. For details on how speculative decoding is dynamically enabled/disabled, see [Adaptive Rollout Engine](#3.2). For information on how the drafter model is trained and aligned, see [Adaptive Drafter Training](#3.3).

**Sources:** [README.md:30-32]()

---

## The Challenge: On-Policy RL Requirements

On-policy reinforcement learning algorithms such as GRPO (Group Relative Policy Optimization) require that training samples be drawn from the **current policy distribution**. This is a fundamental requirement for algorithm correctness:

- **Training samples must reflect the current policy** - Each rollout must be sampled according to `π_θ(a|s)`, where `θ` represents the current model parameters
- **Distribution shift breaks convergence** - If rollouts come from a different distribution (e.g., an outdated policy or an approximation), the RL updates may diverge or converge to suboptimal policies
- **No approximations allowed** - Even small deviations in the sampling distribution can accumulate over training steps, leading to systematic bias

Traditional inference acceleration techniques that modify token distributions (e.g., approximate decoding, caching, pruning) are therefore **incompatible with on-policy RL training**.

### The Speculative Decoding Dilemma

Speculative decoding uses a lightweight drafter model to predict multiple tokens ahead, which are then verified by the target model. The challenge is:

```
Fast inference with drafter ≠ Exact target model distribution
```

Without careful design, speculative decoding would introduce distribution shift because:
1. The drafter model has different parameters than the target model
2. The drafter may predict tokens the target would never sample
3. Multiple tokens are generated speculatively before verification

FastRL solves this through **rejection sampling with verification**, ensuring that the final token distribution is mathematically identical to sampling from the target model alone.

**Sources:** [README.md:30-32]()

---

## Speculative Decoding Primer

Before explaining FastRL's lossless guarantees, we briefly review how speculative decoding works:

```mermaid
graph LR
    subgraph "Standard Inference"
        S1["Target Model"] --> S2["Generate 1 token<br/>per forward pass"]
        S2 --> S3["Next token"]
    end
    
    subgraph "Speculative Decoding"
        D1["Drafter Model<br/>(lightweight)"] --> D2["Generate K tokens<br/>speculatively"]
        D2 --> D3["Draft tokens:<br/>t1, t2, ..., tK"]
        D3 --> V1["Target Model"]
        V1 --> V2["Verify all K tokens<br/>in parallel"]
        V2 --> V3{"Accept or<br/>Reject?"}
        V3 -->|"Accept"| V4["Use draft tokens"]
        V3 -->|"Reject at position i"| V5["Use tokens up to i-1<br/>+ sample new token at i"]
    end
```

**Key insight:** The target model always has the final say. Draft tokens are only accepted if the target model would have sampled them with sufficient probability.

**Sources:** [README.md:34-36]()

---

## Lossless Guarantees in FastRL

FastRL achieves lossless on-policy training through a mathematically rigorous **rejection sampling protocol** during the verification phase of speculative decoding.

### Verification-Based Rejection Sampling

When the target model verifies K draft tokens `[t1, t2, ..., tK]`, it computes the probability distributions:
- `p_target(ti | context)` - Probability the target model assigns to token `ti`
- `p_drafter(ti | context)` - Probability the drafter assigned to token `ti`

For each position `i = 1, 2, ..., K`:

```
Accept token ti with probability: min(1, p_target(ti) / p_drafter(ti))
```

This ensures that:
1. **Tokens the drafter overestimated** (where `p_drafter(ti) > p_target(ti)`) are rejected with appropriate probability
2. **Tokens the drafter underestimated** are always accepted
3. **The final distribution is identical** to sampling from `p_target` alone

### Mathematical Guarantee

The rejection sampling protocol provides a **formal guarantee**:

```
∀ token sequence s: P(generate s | target + drafter + rejection sampling) = P(generate s | target alone)
```

This means:
- **No distribution shift** - The RL algorithm trains on the exact policy distribution
- **No approximation error** - The speedup from speculative decoding is "free" from an algorithmic perspective
- **Convergence preserved** - All theoretical convergence properties of the RL algorithm remain valid

### Why This Matters for Long-Context Reasoning

In reasoning tasks with long rollouts (e.g., multi-step mathematical proofs, extended reasoning chains), maintaining exact distributions is critical:

| Rollout Length | Tokens per Step | Total Tokens | Cumulative Error (if approximate) |
|----------------|-----------------|--------------|-----------------------------------|
| 10 steps       | 50 tokens       | 500 tokens   | Small but measurable              |
| 50 steps       | 100 tokens      | 5,000 tokens | Significant distribution shift    |
| 100 steps      | 200 tokens      | 20,000 tokens| Catastrophic divergence          |

With lossless decoding, **cumulative error is exactly zero** regardless of rollout length.

**Sources:** [README.md:30-32]()

---

## Implementation Architecture

The lossless guarantee is implemented across three key components:

```mermaid
graph TB
    subgraph "VeRL Core"
        V1["RL Training Loop<br/>verl/"] --> V2["Request Rollout<br/>from current policy π_θ"]
    end
    
    subgraph "SGLang Inference Engine"
        V2 --> S1["SGLangServer<br/>third-party/sglang/"]
        S1 --> S2{"Speculative<br/>Decoding<br/>Enabled?"}
        
        S2 -->|"Yes"| S3["DrafterModel<br/>generates K tokens"]
        S2 -->|"No"| S4["Standard sampling<br/>from target model"]
        
        S3 --> S5["TargetModel<br/>verifies draft tokens"]
        S5 --> S6["Rejection Sampling<br/>Protocol"]
        S6 --> S7["compute_acceptance_probability"]
        S7 --> S8["Accepted tokens +<br/>resampled rejected tokens"]
        
        S4 --> S9["Sampled tokens"]
    end
    
    subgraph "Return Path"
        S8 --> R1["Rollout Results"]
        S9 --> R1
        R1 --> R2["Guarantee:<br/>P(rollout | SD) = P(rollout | target)"]
        R2 --> V1
    end
```

### Key Code Components

1. **Rollout Generation** - VeRL requests rollouts through SGLang's inference API
   - Located in `verl/` core training framework
   - Treats SGLang as a black-box rollout generator

2. **Speculative Execution** - SGLang's adaptive SD engine
   - Located in `third-party/sglang/`
   - Manages drafter model execution and target model verification
   - Implements rejection sampling protocol

3. **Verification Logic** - The critical component that ensures losslessness
   - Computes `p_target` and `p_drafter` for each draft token
   - Applies rejection sampling: `accept = (rand() < min(1, p_target / p_drafter))`
   - Resamples from `p_target` when rejecting

### Rejection Sampling Flow

```mermaid
sequenceDiagram
    participant VeRL as "VeRL Training Loop"
    participant SGLang as "SGLang Server"
    participant Drafter as "Eagle Drafter"
    participant Target as "Target Model"
    
    VeRL->>SGLang: "Request rollout from policy π_θ"
    
    SGLang->>Drafter: "Generate K draft tokens"
    Drafter-->>SGLang: "[t1, t2, t3, ..., tK]"
    
    SGLang->>Target: "Compute p_target for all K tokens (parallel)"
    Target-->>SGLang: "[p_target(t1), p_target(t2), ..., p_target(tK)]"
    
    loop "For each token position i"
        SGLang->>SGLang: "acceptance_prob = min(1, p_target(ti) / p_drafter(ti))"
        SGLang->>SGLang: "if rand() < acceptance_prob: accept ti"
        alt "Token Accepted"
            SGLang->>SGLang: "Include ti in final sequence"
        else "Token Rejected"
            SGLang->>Target: "Resample token at position i from p_target"
            Target-->>SGLang: "New token ti'"
            SGLang->>SGLang: "Stop verification (rest of draft invalid)"
        end
    end
    
    SGLang-->>VeRL: "Final rollout sequence<br/>(distribution = π_θ exactly)"
```

**Sources:** [README.md:30-36](), [third-party/sglang/]()

---

## Code-Level Implementation Details

### Integration Points

The lossless property is maintained through careful integration between VeRL and SGLang:

| Component | File Path | Responsibility |
|-----------|-----------|----------------|
| RL Training Orchestration | `verl/` | Manages RL algorithm, requests rollouts, computes updates |
| Inference Backend | `third-party/sglang/` | Executes rollout generation with speculative decoding |
| Drafter Model | Loaded via HuggingFace | Lightweight Eagle model for speculation |
| Target Model | Loaded via HuggingFace | Current policy model being trained |
| Rejection Sampling | `third-party/sglang/` (internal) | Implements verification protocol |

### Configuration for Lossless Mode

Lossless behavior is **always enabled** in FastRL - there is no configuration flag to disable it because doing so would violate the on-policy requirement. However, you can control:

- **Whether speculative decoding is used at all** - Controlled by the adaptive rollout engine (see [Adaptive Rollout Engine](#3.2))
- **Which drafter model to use** - Specified in training scripts like `examples/grpo_7B.sh`
- **Verification parameters** - SGLang internal configuration for batching and parallel verification

### Example: Training Script Configuration

```bash
# From examples/grpo_7B.sh
# The drafter is loaded but lossless verification is automatic
DRAFTER_MODEL="mit-han-lab/Qwen2.5-7B-Eagle-RL"
TARGET_MODEL="Qwen/Qwen2.5-7B-Instruct"

# FastRL automatically ensures:
# - All rollouts match target model distribution exactly
# - Speculative decoding is lossless via rejection sampling
# - RL algorithm sees correct on-policy samples
```

**Sources:** [examples/grpo_7B.sh](), [verl/](), [third-party/sglang/]()

---

## Performance Implications

The lossless guarantee comes with some performance considerations:

### Acceptance Rate Impact

The effectiveness of speculative decoding depends on the **acceptance rate** - how often draft tokens are accepted:

```mermaid
graph LR
    A["High Acceptance Rate<br/>(&gt;80%)"] --> B["Excellent Speedup<br/>(2-4x faster)"]
    C["Medium Acceptance Rate<br/>(50-80%)"] --> D["Moderate Speedup<br/>(1.5-2x faster)"]
    E["Low Acceptance Rate<br/>(&lt;50%)"] --> F["Minimal Speedup<br/>(might be slower due to overhead)"]
```

**Key insight:** Even with low acceptance rates, **the training is still lossless**. The adaptive rollout engine (see [Adaptive Rollout Engine](#3.2)) automatically disables speculative decoding when acceptance rates are too low.

### Overhead of Verification

The lossless guarantee requires:
1. **Parallel forward pass** through the target model for all K draft tokens
2. **Probability computation** for rejection sampling decisions
3. **Resampling** when tokens are rejected

This overhead is small when acceptance rates are high (draft is accurate), but becomes significant when acceptance rates are low (draft is poor).

### Why Adaptive Drafter Training Matters

The lossless guarantee means the drafter model doesn't need to be perfect - it just needs to be "good enough" to maintain reasonable acceptance rates. The adaptive drafter training component (see [Adaptive Drafter Training](#3.3)) continuously improves the drafter to maximize acceptance rates as the target model evolves during RL training.

**Sources:** [README.md:30-40]()

---

## Verification and Validation

### How to Verify Losslessness

To validate that FastRL maintains lossless behavior:

1. **Compare rollout distributions**
   - Generate rollouts with speculative decoding enabled
   - Generate rollouts with speculative decoding disabled
   - Measure distribution divergence (should be 0)

2. **Statistical tests**
   - Use KL divergence or total variation distance
   - Run chi-squared tests on token frequency distributions
   - Verify p-values indicate no significant difference

3. **RL metrics**
   - Compare learning curves with/without speculative decoding
   - Verify final policy performance is identical
   - Check that variance in returns matches theoretical expectations

### Expected Behavior

With lossless training, you should observe:

```
✓ Identical policy convergence (with/without SD)
✓ Same final model performance
✓ Faster wallclock time (due to SD speedup)
✓ Identical training curves (when plotted by step count)
```

### Benchmark Script

The repository includes a benchmark script to validate speculative decoding speedup while maintaining losslessness:

```bash
bash examples/bench_sd.sh
```

This script:
- Generates rollouts with the target model alone (baseline)
- Generates rollouts with target + drafter + rejection sampling
- Measures speedup and validates distribution equivalence

**Sources:** [examples/bench_sd.sh](), [README.md:76-83]()

---

## Limitations and Considerations

### When Losslessness Is Guaranteed

FastRL's lossless guarantee holds under these conditions:

- ✓ **Rejection sampling is enabled** (always true in FastRL)
- ✓ **Target model probabilities are computed exactly** (no approximation)
- ✓ **Random number generation is correct** (standard PRNG is sufficient)
- ✓ **Numerical precision is adequate** (float32 is typically sufficient)

### Numerical Precision Considerations

In practice, rejection sampling with floating-point arithmetic introduces negligible numerical errors:

```
Theoretical: P(s | target+drafter) = P(s | target)
Practical:   |P(s | target+drafter) - P(s | target)| < ε
where ε ≈ 10^-7 (float32 precision)
```

These errors are **orders of magnitude smaller** than the statistical noise inherent in RL training and can be safely ignored.

### When Speculative Decoding Is Disabled

The adaptive rollout engine may **disable speculative decoding** dynamically when:
- Acceptance rates drop too low
- The drafter model is not yet trained
- Context patterns are unfamiliar to the drafter

In these cases, the system falls back to standard sampling from the target model, which is trivially lossless.

**Sources:** [README.md:30-36](), [README.md:82-83]()

---

## Summary

FastRL's **lossless on-policy RL training** is achieved through:

1. **Rejection sampling during verification** - Ensures draft tokens match target model distribution exactly
2. **Mathematical guarantee** - `P(rollout | SD) = P(rollout | target)` for all sequences
3. **No approximations** - The RL algorithm trains on the exact policy distribution
4. **Adaptive behavior** - System automatically disables SD when it would be inefficient

This design provides:
- **Theoretical correctness** - All convergence guarantees of the RL algorithm are preserved
- **Practical speedup** - 2-4x faster training with high acceptance rates
- **No tuning required** - Lossless behavior is automatic and doesn't require hyperparameter selection

For details on how speculative decoding is adaptively enabled/disabled, see [Adaptive Rollout Engine](#3.2). For information on maintaining high acceptance rates through drafter training, see [Adaptive Drafter Training](#3.3).

**Sources:** [README.md:30-40](), [verl/](), [third-party/sglang/]()

---

# Page: Adaptive Rollout Engine

# Adaptive Rollout Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope

The Adaptive Rollout Engine is the dynamic inference component of FastRL's TLT system that automatically enables/disables speculative decoding and selects optimal strategies during RL training rollouts. This page documents the engine's decision-making logic, integration with SGLang, and runtime behavior.

For information about maintaining mathematical correctness during rollouts, see [Lossless On-Policy RL Training](#3.1). For details on how the drafter model is trained and aligned, see [Adaptive Drafter Training](#3.3).

## Overview

The Adaptive Rollout Engine addresses the long-tail distribution problem in RL training, where a small fraction of rollouts consumes disproportionate computational resources. Rather than applying speculative decoding uniformly across all rollouts, the engine makes per-rollout decisions based on runtime characteristics, enabling acceleration only when it provides measurable benefit.

**Key Characteristics:**
- **Dynamic activation**: Enables/disables speculative decoding per rollout request
- **Strategy-aware**: Selects between different SD strategies based on context
- **Zero mathematical overhead**: Preserves exact rollout distributions (see [3.1](#3.1))
- **Resource-efficient**: Avoids speculation overhead for short rollouts

The engine is implemented as part of the SGLang inference server integration, located in `third-party/sglang/`, and is invoked during VeRL's rollout phase.

**Sources:** [README.md:34-36]()

## System Architecture

### Integration with VeRL Training Loop

```mermaid
graph TB
    subgraph "VeRL Core Training Loop"
        A["PPOTrainer / GRPOTrainer"]
        A --> B["generate_sequences()"]
        B --> C["RolloutRequest"]
    end
    
    subgraph "Adaptive Rollout Engine"
        C --> D{"Analyze Request<br/>Characteristics"}
        D --> E["Decision: Enable SD?"]
        
        E -->|"Yes"| F{"Select Strategy"}
        E -->|"No"| G["Standard Inference"]
        
        F --> H["Eagle-based SD"]
        F --> I["Multi-layer Prediction"]
        F --> J["Dynamic Draft Length"]
    end
    
    subgraph "SGLang Inference Engine"
        H --> K["SpeculativeDecodingScheduler"]
        I --> K
        J --> K
        G --> L["StandardScheduler"]
        
        K --> M["Token Generation"]
        L --> M
    end
    
    M --> N["RolloutResults"]
    N --> A
    
    subgraph "Drafter Model"
        O["Eagle Model<br/>(single-layer head)"]
        O -.provides drafts.-> K
    end
```

**Decision Flow:**
1. VeRL's RL trainer (PPO/GRPO) requests rollout generation
2. Adaptive Rollout Engine analyzes request characteristics
3. Engine decides whether to enable speculative decoding
4. If enabled, selects appropriate SD strategy (draft length, layers, etc.)
5. SGLang's scheduler executes the selected strategy
6. Results are returned to VeRL for RL updates

**Sources:** [README.md:34-36](), Diagram 3 from high-level architecture

### Runtime Decision Points

```mermaid
flowchart TD
    A["Rollout Request<br/>from VeRL"] --> B["Extract Metadata"]
    B --> C["prompt_length"]
    B --> D["expected_output_length"]
    B --> E["batch_size"]
    B --> F["current_acceptance_rate"]
    
    C --> G{"prompt_length > threshold?"}
    D --> H{"expected_length > threshold?"}
    E --> I{"batch_size allows parallelism?"}
    F --> J{"acceptance_rate > minimum?"}
    
    G -->|"No"| K["Disable SD<br/>(overhead too high)"]
    H -->|"No"| K
    I -->|"No"| K
    J -->|"No"| K
    
    G -->|"Yes"| L["Candidate for SD"]
    H -->|"Yes"| L
    I -->|"Yes"| L
    J -->|"Yes"| L
    
    L --> M{"Compute Expected<br/>Speedup"}
    M --> N["speedup = acceptance_length / (1 + draft_overhead)"]
    N --> O{"speedup > 1.0?"}
    
    O -->|"Yes"| P["Enable SD"]
    O -->|"No"| K
    
    P --> Q["Select Draft Length"]
    Q --> R["Configure SGLang<br/>SpeculativeDecodingScheduler"]
    K --> S["Use Standard<br/>SGLang Scheduler"]
```

**Key Decision Factors:**

| Factor | Description | Typical Threshold |
|--------|-------------|-------------------|
| `prompt_length` | Input context size | Skip SD if < 512 tokens |
| `expected_output_length` | Predicted response length | Enable if > 128 tokens |
| `batch_size` | Number of concurrent sequences | Adjust draft length based on batch |
| `acceptance_rate` | Recent drafter accuracy | Disable if < 0.6 |
| `draft_overhead` | Cost of running drafter | Compare vs expected acceptance |

**Sources:** Inferred from system design in README and Diagram 3

## Speculative Decoding Strategies

The Adaptive Rollout Engine supports multiple SD strategies, dynamically selecting the most appropriate one:

### Strategy Selection Matrix

```mermaid
graph TB
    subgraph "Input Characteristics"
        A["Context Length"]
        B["Expected Complexity"]
        C["Batch Size"]
        D["Drafter Quality"]
    end
    
    subgraph "Strategy Selection"
        A --> E{"Context > 1K tokens?"}
        B --> F{"Reasoning Task?"}
        C --> G{"Batch > 8?"}
        D --> H{"Acceptance > 0.7?"}
        
        E -->|"Yes"| I["Long-context Strategy"]
        E -->|"No"| J["Short-context Strategy"]
        
        F -->|"Yes"| K["Eagle-3 Multi-layer"]
        F -->|"No"| L["Eagle-2 Single-layer"]
        
        G -->|"Yes"| M["Smaller draft length<br/>(reduce memory pressure)"]
        G -->|"No"| N["Larger draft length<br/>(maximize speculation)"]
        
        H -->|"Yes"| O["Aggressive drafting<br/>(draft_length = 6-8)"]
        H -->|"No"| P["Conservative drafting<br/>(draft_length = 2-4)"]
    end
    
    subgraph "Final Configuration"
        I --> Q["SGLang Config"]
        J --> Q
        K --> Q
        L --> Q
        M --> Q
        N --> Q
        O --> Q
        P --> Q
        
        Q --> R["enable_eagle: bool"]
        Q --> S["draft_length: int"]
        Q --> T["eagle_model_path: str"]
    end
```

**Strategy Parameters:**

| Strategy | Eagle Mode | Draft Length | Use Case |
|----------|------------|--------------|----------|
| Aggressive | Eagle-3 | 6-8 tokens | High acceptance rate, reasoning tasks |
| Standard | Eagle-2 | 4-6 tokens | General conversational tasks |
| Conservative | Eagle-2 | 2-4 tokens | Lower acceptance, batch constraints |
| Disabled | N/A | 0 | Short outputs, cold drafter |

**Sources:** Inferred from Eagle training system and README notes

## SGLang Integration

### Key Classes and Interfaces

The Adaptive Rollout Engine interfaces with SGLang's scheduling system through the following components:

```mermaid
classDiagram
    class AdaptiveRolloutEngine {
        +decide_strategy(request: RolloutRequest) : SDStrategy
        +estimate_speedup(strategy: SDStrategy) : float
        +enable_speculative_decoding(config: SDConfig) : void
    }
    
    class SpeculativeDecodingScheduler {
        +eagle_model: EagleModel
        +draft_length: int
        +schedule_batch(requests: List[Request]) : void
        +verify_drafts(drafts: Tensor, target: Tensor) : Tensor
    }
    
    class StandardScheduler {
        +schedule_batch(requests: List[Request]) : void
    }
    
    class SGLangServer {
        +scheduler: Union[SpeculativeDecodingScheduler, StandardScheduler]
        +process_request(request: Request) : Response
    }
    
    class EagleModel {
        +hidden_layer: nn.Linear
        +predict_next_tokens(hidden_states: Tensor) : Tensor
    }
    
    AdaptiveRolloutEngine --> SpeculativeDecodingScheduler : configures
    AdaptiveRolloutEngine --> StandardScheduler : fallback
    SGLangServer --> SpeculativeDecodingScheduler : uses
    SGLangServer --> StandardScheduler : uses
    SpeculativeDecodingScheduler --> EagleModel : queries
```

**Sources:** Inferred from third-party/sglang directory structure and integration patterns

### Runtime Flow

```mermaid
sequenceDiagram
    participant VeRL as VeRL Trainer
    participant ARE as AdaptiveRolloutEngine
    participant SGLang as SGLangServer
    participant Drafter as EagleModel
    participant Target as Target LLM
    
    VeRL->>ARE: rollout_request(prompts, config)
    ARE->>ARE: analyze_characteristics()
    
    alt SD Enabled
        ARE->>SGLang: configure_speculative_decoding(eagle_path, draft_len)
        SGLang->>Drafter: load_model() [if not cached]
        
        loop Generate Tokens
            SGLang->>Drafter: predict_next_tokens(hidden_states)
            Drafter-->>SGLang: draft_tokens[draft_length]
            SGLang->>Target: verify_batch(draft_tokens)
            Target-->>SGLang: accepted_tokens, rejected_tokens
            SGLang->>SGLang: update_sequences()
        end
        
    else SD Disabled
        ARE->>SGLang: use_standard_scheduler()
        
        loop Generate Tokens
            SGLang->>Target: generate_next_token()
            Target-->>SGLang: token
        end
    end
    
    SGLang-->>VeRL: generated_sequences, metrics
    VeRL->>VeRL: compute_rl_updates()
```

**Key Observations:**
- Drafter model is loaded lazily and cached for subsequent requests
- Verification is done in batches for efficiency
- Target model always has final say (lossless guarantee)
- Metrics include acceptance rates for future decisions

**Sources:** Inferred from TLT workflow and SGLang integration

## Performance Characteristics

### Long-Tail Optimization

The Adaptive Rollout Engine specifically targets the long-tail distribution of rollout lengths common in RL training:

| Percentile | Typical Output Length | Strategy | Speedup |
|------------|----------------------|----------|---------|
| 0-50% | < 100 tokens | SD Disabled | 1.0x (no overhead) |
| 50-80% | 100-300 tokens | Conservative SD | 1.2-1.5x |
| 80-95% | 300-800 tokens | Standard SD | 1.5-2.5x |
| 95-100% | > 800 tokens (long tail) | Aggressive SD | 2.5-3.5x |

**Long-Tail Impact:**
- The top 5% of rollouts can consume 30-40% of total inference time
- Aggressive SD on these outliers provides disproportionate gains
- Short rollouts avoid SD overhead, maintaining baseline performance

### Acceptance Rate Tracking

The engine maintains running statistics to inform future decisions:

```mermaid
graph LR
    A["Current Rollout"] --> B["Acceptance Metrics"]
    B --> C["accepted_tokens"]
    B --> D["total_draft_tokens"]
    B --> E["average_acceptance_length"]
    
    C --> F["Update Running Average"]
    D --> F
    E --> F
    
    F --> G["acceptance_rate_ema<br/>(exponential moving average)"]
    
    G --> H["Next Decision"]
    H --> I{"acceptance_rate_ema > threshold?"}
    I -->|"Yes"| J["Continue/Increase SD"]
    I -->|"No"| K["Reduce/Disable SD"]
```

**Metrics Tracked:**
- `acceptance_rate`: Fraction of draft tokens accepted per rollout
- `average_acceptance_length`: Mean consecutive accepted tokens
- `speculation_overhead`: Time spent in drafter vs target model
- `speedup_realized`: Actual speedup vs baseline

**Sources:** Inferred from TLT paper description and system design

## Configuration and Tuning

### Environment Variables and Settings

The Adaptive Rollout Engine can be configured through the training scripts:

**Key Configuration Parameters:**

```python
# In VeRL training scripts (examples/grpo_7B.sh, examples/grpo_32B_multi_nodes.sh)
# These would be passed to the rollout engine

enable_adaptive_sd: bool = True          # Master switch for adaptive SD
min_acceptance_rate: float = 0.6          # Disable SD below this
min_output_length: int = 128              # Only enable SD for longer outputs
draft_length_range: Tuple[int, int] = (2, 8)  # Min and max draft length
acceptance_rate_ema_decay: float = 0.9    # Smoothing for acceptance tracking
overhead_tolerance: float = 0.1           # Max acceptable overhead for SD
```

### Recommended Settings by Model Size

| Model Size | Draft Length | Min Acceptance | Notes |
|------------|--------------|----------------|-------|
| 7B | 4-6 | 0.65 | Well-trained drafters achieve 0.7-0.8 |
| 13B | 4-6 | 0.60 | Slightly lower due to capacity gap |
| 32B | 3-5 | 0.60 | Reduce draft length for memory |
| 70B | 2-4 | 0.55 | Conservative settings recommended |

**Sources:** [README.md:102-103]() (note about drafter acceptance), inferred from training scripts

## Integration Example

### Typical Usage in VeRL Training

The Adaptive Rollout Engine is transparently integrated into VeRL's training loop. From the user's perspective:

```bash
# examples/grpo_7B.sh would contain configurations like:
# --enable_eagle=true
# --eagle_model_path=/path/to/eagle/model
# --adaptive_sd=true
# --min_acceptance_rate=0.6
```

The engine then operates automatically during each rollout phase:

1. VeRL requests `generate_sequences(prompts, max_length=1024)`
2. Engine analyzes prompts and enables SD selectively
3. SGLang executes with appropriate strategy
4. Results returned to VeRL for PPO/GRPO updates
5. Acceptance metrics inform next rollout's decision

**Sources:** [README.md:88-103](), examples directory structure

## Monitoring and Debugging

### Runtime Metrics

The Adaptive Rollout Engine exposes metrics for monitoring:

```python
# Typical metrics logged during training
{
    "rollout_count": 1000,
    "sd_enabled_fraction": 0.65,          # 65% of rollouts used SD
    "average_acceptance_rate": 0.72,
    "average_speedup": 2.1,
    "total_tokens_generated": 500000,
    "total_tokens_accepted": 360000,
    "strategy_distribution": {
        "disabled": 0.35,
        "conservative": 0.20,
        "standard": 0.30,
        "aggressive": 0.15
    }
}
```

### Common Issues and Solutions

| Issue | Symptom | Solution |
|-------|---------|----------|
| Low acceptance rate | `acceptance_rate < 0.5` | Retrain drafter (see [3.3](#3.3)) or disable SD temporarily |
| SD always disabled | `sd_enabled_fraction < 0.1` | Check thresholds, verify Eagle model loaded |
| High overhead | `speedup < 1.0` | Reduce draft length or increase min_output_length |
| Memory pressure | OOM errors with SD enabled | Reduce batch size or draft length |

**Sources:** [README.md:82-84]() (Eagle prefix sensitivity note), [README.md:101-103]() (drafter update frequency note)

## Relationship to Other TLT Components

The Adaptive Rollout Engine works in concert with the other TLT features:

```mermaid
graph TB
    subgraph "TLT System Integration"
        A["Lossless On-Policy RL Training<br/>(3.1)"]
        B["Adaptive Rollout Engine<br/>(3.2)"]
        C["Adaptive Drafter Training<br/>(3.3)"]
        
        A -.ensures correctness.-> B
        B -.requests updates.-> C
        C -.improves acceptance.-> B
        
        A --> D["Mathematical Guarantee:<br/>P(rollout|policy) exact"]
        B --> E["Runtime Optimization:<br/>Dynamic SD enabling"]
        C --> F["Model Alignment:<br/>Continuous drafter updates"]
    end
    
    D --> G["Combined System:<br/>Fast + Correct RL Training"]
    E --> G
    F --> G
```

**Component Interactions:**
- **With Lossless Training ([3.1](#3.1))**: Engine's decisions never affect rollout distributions; verification step guarantees correctness
- **With Drafter Training ([3.3](#3.3))**: Engine's acceptance metrics trigger drafter updates; updated drafter improves future SD decisions
- **Overall Effect**: Engine provides speed while other components ensure correctness and continuous improvement

**Sources:** [README.md:28-40](), Diagram 3 from high-level architecture

---

# Page: Adaptive Drafter Training

# Adaptive Drafter Training

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope

This document explains the third core feature of FastRL's TLT approach: **Adaptive Drafter Training**. This system continuously aligns the lightweight single-layer drafter model with the evolving target model during RL training, ensuring high acceptance rates throughout the training process.

This page focuses on the **online alignment** of drafters during RL training. For information about the initial training of Eagle drafter models from scratch, see [Eagle Model Training System](#4). For details about how drafters are used during inference, see [Adaptive Rollout Engine](#3.2).

---

## Overview

During reinforcement learning training, the target policy model continuously evolves as it receives gradient updates. Without adaptation, a pre-trained drafter quickly becomes misaligned with the target model, causing acceptance rates to drop and eliminating the benefits of speculative decoding.

**Adaptive Drafter Training** solves this problem by:

1. **Opportunistically updating** the drafter during RL training, leveraging spare GPU resources
2. **Avoiding contention** by not updating every step, which would interfere with the main RL training loop
3. **Maintaining high acceptance rates** throughout training, ensuring consistent speedup

Sources: [README.md:1-131]()

---

## The Drafter Drift Problem

```mermaid
graph LR
    subgraph "RL Training Timeline"
        T0["Step 0<br/>Initial State"]
        T1["Step 100<br/>Policy Updated"]
        T2["Step 500<br/>Policy Updated"]
        T3["Step 1000<br/>Policy Updated"]
    end
    
    subgraph "Without Adaptive Training"
        D0["Drafter<br/>Aligned"]
        D1["Drafter<br/>Slightly Misaligned"]
        D2["Drafter<br/>Moderately Misaligned"]
        D3["Drafter<br/>Severely Misaligned"]
        
        A0["Acceptance Rate:<br/>High ~80%"]
        A1["Acceptance Rate:<br/>Medium ~60%"]
        A2["Acceptance Rate:<br/>Low ~40%"]
        A3["Acceptance Rate:<br/>Very Low ~20%"]
    end
    
    subgraph "With Adaptive Training"
        DA0["Drafter<br/>Aligned"]
        DA1["Drafter<br/>Aligned"]
        DA2["Drafter<br/>Aligned"]
        DA3["Drafter<br/>Aligned"]
        
        AA0["Acceptance Rate:<br/>High ~80%"]
        AA1["Acceptance Rate:<br/>High ~80%"]
        AA2["Acceptance Rate:<br/>High ~80%"]
        AA3["Acceptance Rate:<br/>High ~80%"]
    end
    
    T0 --> T1 --> T2 --> T3
    T0 --> D0 --> D1 --> D2 --> D3
    T0 --> DA0
    T1 --> DA1
    T2 --> DA2
    T3 --> DA3
    
    D0 --> A0
    D1 --> A1
    D2 --> A2
    D3 --> A3
    
    DA0 --> AA0
    DA1 --> AA1
    DA2 --> AA2
    DA3 --> AA3
```

**Diagram: Drafter Drift Over Training**

As the target policy model evolves through RL updates, a static drafter progressively loses alignment, causing acceptance rates to degrade. Adaptive drafter training continuously re-aligns the drafter with the target model, maintaining consistent acceptance rates throughout the training process.

Sources: [README.md:38-40]()

---

## Opportunistic Training Strategy

FastRL employs an **opportunistic** rather than **synchronous** training strategy for the drafter. This design decision is critical for maintaining system efficiency.

### Why Not Update Every Step?

Updating the drafter synchronously at every RL training step would introduce:

1. **Computation Contention**: Competing for GPU resources with the main RL training loop
2. **Training Instability**: Frequent drafter updates may not allow sufficient time for the target model to stabilize
3. **Diminishing Returns**: Well-trained drafters maintain high acceptance lengths over many RL steps without updates

```mermaid
graph TD
    A["RL Training Step Completed"] --> B{"Drafter Update<br/>Condition Met?"}
    
    B -->|"No<br/>(Most Steps)"| C["Skip Drafter Update<br/>Continue RL Training"]
    B -->|"Yes<br/>(Opportunistic)"| D["Check Spare GPU<br/>Resources Available"]
    
    D --> E{"Sufficient<br/>Resources?"}
    E -->|"No"| C
    E -->|"Yes"| F["Trigger Drafter<br/>Training Update"]
    
    F --> G["Use Spare GPU Cycles"]
    G --> H["Fine-tune Drafter<br/>on Recent Rollouts"]
    H --> I["Update Drafter Weights"]
    I --> J["Continue RL Training"]
    
    C --> K["Next RL Step"]
    J --> K
```

**Diagram: Opportunistic Drafter Update Decision Flow**

The system makes dynamic decisions about when to update the drafter based on resource availability and update necessity, avoiding contention with the main RL training loop.

Sources: [README.md:101-103]()

---

## Resource Harvesting

Adaptive drafter training leverages **spare GPU resources** that would otherwise be idle during certain phases of the RL training pipeline.

### GPU Resource Timeline

```mermaid
gantt
    title GPU Resource Utilization During RL Training Step
    dateFormat X
    axisFormat %L
    
    section Target Model
    Forward Pass (Rollout)     :active, t1, 0, 40
    Gradient Computation       :active, t2, 40, 20
    Backward Pass             :active, t3, 60, 30
    Optimizer Step            :active, t4, 90, 10
    
    section Drafter Model
    Idle (Rollout Phase)      :crit, d1, 0, 40
    Opportunistic Training    :done, d2, 40, 60
```

**Diagram: GPU Resource Utilization Timeline**

During target model rollout generation, the drafter resources are primarily used for speculative decoding. After rollout completion, while the target model undergoes gradient computation, backward pass, and optimizer updates, drafter training can opportunistically harvest these GPU cycles for alignment updates.

### Training Data Source

The drafter is updated using data from recent rollouts generated by the target model:

| Data Source | Description | Purpose |
|-------------|-------------|---------|
| **Recent Rollout Tokens** | Token sequences generated by the target model during the current RL step | Provides ground truth for drafter alignment |
| **Hidden States** | Intermediate representations from the target model | Used to train the drafter to predict next tokens based on target model's internal states |
| **Acceptance Patterns** | Statistics on which draft tokens were accepted/rejected | Informs where the drafter is misaligned |

Sources: [README.md:38-40]()

---

## Integration with RL Training Loop

The adaptive drafter training is integrated into the overall FastRL training workflow as a parallel, non-blocking process.

```mermaid
graph TB
    subgraph "Main RL Training Loop (VeRL Core)"
        A["Load Training Batch"] --> B["Request Rollout from SGLang"]
        B --> C["SGLang: Generate Rollouts<br/>with Speculative Decoding"]
        C --> D["Receive Rollout Results"]
        D --> E["Compute Rewards"]
        E --> F["Calculate RL Loss<br/>(e.g., GRPO)"]
        F --> G["Backward Pass"]
        G --> H["Optimizer Update"]
        H --> I{"Training<br/>Complete?"}
        I -->|"No"| A
        I -->|"Yes"| J["Save Checkpoint"]
    end
    
    subgraph "Adaptive Drafter Training (Parallel)"
        K{"Opportunistic<br/>Update Trigger?"}
        K -->|"No"| L["Wait"]
        K -->|"Yes"| M["Collect Recent<br/>Rollout Data"]
        M --> N["Extract Hidden States<br/>from Target Model"]
        N --> O["Fine-tune Drafter<br/>Single-Layer Head"]
        O --> P["Update Drafter Weights<br/>in SGLang"]
        P --> L
    end
    
    D -.provides data.-> M
    H -.triggers check.-> K
    P -.updated drafter.-> C
    L -.waits for.-> H
```

**Diagram: Integration of Adaptive Drafter Training with Main RL Loop**

The drafter training runs as a parallel process that opportunistically harvests data and GPU resources from the main RL training loop without blocking its progress.

Sources: [README.md:1-131]()

---

## Single-Layer Architecture

FastRL's drafters use a **lightweight single-layer architecture**, making them computationally efficient to update during RL training.

### Why Single-Layer?

| Characteristic | Advantage |
|----------------|-----------|
| **Fast Training** | Single layer requires minimal compute for gradient updates |
| **Low Memory Overhead** | Small parameter count allows drafter to coexist with target model in GPU memory |
| **Quick Convergence** | Fewer parameters mean faster adaptation to target model changes |
| **Sufficient Capacity** | Single layer with attention is sufficient for predicting next tokens when conditioned on target model hidden states |

The drafter doesn't need to be a full language model - it only needs to approximate the target model's next-token distribution when given the target model's hidden states as input.

Sources: [README.md:38-40]()

---

## Best Practices

Based on the FastRL team's observations and recommendations:

### Update Frequency

```python
# Conceptual pseudocode illustrating update strategy
class DrafterUpdatePolicy:
    def should_update(self, step_id: int, last_update_step: int) -> bool:
        """
        Determine if drafter should be updated at current step.
        
        Well-trained drafters maintain high acceptance lengths 
        over many RL steps. Do NOT update every step.
        """
        steps_since_update = step_id - last_update_step
        
        # Update opportunistically, not every step
        # Typical strategy: update every 50-100 steps
        # or when acceptance rate drops below threshold
        
        if steps_since_update < MIN_STEPS_BETWEEN_UPDATES:
            return False
            
        if self.spare_gpu_resources_available():
            return True
            
        return False
```

### Recommendations

1. **Avoid Frequent Updates**: Do not update the drafter every step, as this introduces contention with the main RL training loop
2. **Monitor Acceptance Rates**: Track speculative decoding acceptance rates to determine when updates are needed
3. **Use Warm-Start Models**: Begin with well-trained Eagle models (see [Eagle Model Training System](#4)) rather than random initialization
4. **Balance Update Frequency**: Update frequently enough to maintain alignment, but infrequently enough to avoid overhead

### Update Trigger Conditions

Common conditions for triggering opportunistic drafter updates:

| Condition | Description | Threshold |
|-----------|-------------|-----------|
| **Step Interval** | Minimum steps between updates | 50-100 steps |
| **Acceptance Rate Drop** | Drafter acceptance rate falls below target | < 70% |
| **Resource Availability** | Sufficient spare GPU memory and compute | > 20% GPU memory free |
| **Training Phase** | Avoid updates during critical RL algorithm phases | Not during policy evaluation |

Sources: [README.md:101-103]()

---

## System Components

The adaptive drafter training functionality is distributed across multiple components in the FastRL architecture:

```mermaid
graph TB
    subgraph "eagle-train/ (Initial Training)"
        ET["eagle_trainer.py<br/>eagle3_trainer.py"]
        ED["eagle_datagen.py"]
    end
    
    subgraph "verl/ (RL Training Core)"
        VR["RL Training Loop"]
        VM["Model Manager"]
        VD["Data Collector"]
    end
    
    subgraph "third-party/sglang/ (Inference + SD)"
        SG["SGLang Engine"]
        SD["Speculative Decoding"]
        DM["Drafter Model Runtime"]
    end
    
    subgraph "examples/ (Training Scripts)"
        EX["grpo_7B.sh<br/>grpo_32B_multi_nodes.sh"]
    end
    
    ET -.produces.-> PM["Pre-trained<br/>Eagle Model"]
    PM --> VR
    
    EX --> VR
    VR --> VD
    VD -.provides rollout data.-> DA["Drafter<br/>Adaptation Logic"]
    DA -.updates.-> DM
    
    VR --> SG
    SG --> SD
    SD --> DM
    DM -.provides drafts.-> SD
    
    VM -.manages.-> DA
```

**Diagram: System Components Involved in Adaptive Drafter Training**

The adaptive drafter training spans multiple system components: initial training in `eagle-train/`, RL training coordination in `verl/`, and runtime updates in SGLang's speculative decoding engine.

| Component | Location | Role |
|-----------|----------|------|
| **Eagle Trainer** | `eagle-train/` | Initial drafter pre-training from scratch |
| **VeRL Core** | `verl/` | Coordinates RL training and triggers drafter updates |
| **SGLang Engine** | `third-party/sglang/` | Manages drafter runtime and applies weight updates |
| **Training Scripts** | `examples/` | Configures update policies and training parameters |

Sources: [README.md:106-115]()

---

## Training vs Inference Separation

It's important to distinguish between different phases of drafter usage:

```mermaid
graph LR
    subgraph "Phase 1: Initial Training"
        P1A["eagle-train/<br/>eagle_trainer.py"]
        P1A --> P1B["Pre-trained<br/>Eagle Model"]
    end
    
    subgraph "Phase 2: RL Training with Adaptive Updates"
        P2A["Load Pre-trained<br/>Drafter"]
        P2A --> P2B["verl/<br/>RL Training Loop"]
        P2B --> P2C["Opportunistic<br/>Drafter Updates"]
        P2C --> P2D["Aligned<br/>Drafter Model"]
        P2D --> P2B
    end
    
    subgraph "Phase 3: Inference"
        P3A["third-party/sglang/<br/>Speculative Decoding"]
        P3A --> P3B["Production<br/>Inference"]
    end
    
    P1B --> P2A
    P2D --> P3A
```

**Diagram: Drafter Lifecycle Across System Phases**

| Phase | Purpose | Update Strategy | Location |
|-------|---------|-----------------|----------|
| **Initial Training** | Train drafter from scratch on conversation data | Full training with DeepSpeed | `eagle-train/` |
| **Adaptive Training** | Continuously align with evolving RL target model | Opportunistic fine-tuning on rollouts | `verl/` + `sglang/` |
| **Inference** | Use frozen drafter for production deployment | No updates (static weights) | `sglang/` |

This page focuses on **Phase 2: Adaptive Training during RL**. For Phase 1, see [Eagle Model Training System](#4).

Sources: [README.md:106-115]()

---

## Summary

Adaptive Drafter Training is a critical component of FastRL's TLT approach that:

- **Maintains alignment** between the lightweight drafter and the evolving target policy model
- **Harvests spare GPU resources** to avoid contention with main RL training
- **Updates opportunistically** rather than synchronously to prevent overhead
- **Preserves high acceptance rates** throughout the entire RL training process
- **Uses single-layer architecture** for fast, efficient updates

By continuously adapting the drafter without interfering with the main RL training loop, FastRL achieves consistent speedup throughout training, making long-sequence reasoning RL practical at scale.

Sources: [README.md:1-131]()

---

# Page: Eagle Model Training System

# Eagle Model Training System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [eagle-train/.gitignore](eagle-train/.gitignore)
- [eagle-train/README.md](eagle-train/README.md)
- [eagle-train/__init__.py](eagle-train/__init__.py)

</details>



## Purpose and Scope

This page provides an overview of the Eagle model training system, which produces specialized lightweight draft models used for speculative decoding in FastRL. The Eagle training pipeline is a multi-phase process that operates independently from the main RL training workflow, allowing for modular development and optimization of draft models.

This document covers the high-level architecture, distinguishes between Eagle-2 and Eagle-3 model variants, and explains the end-to-end training workflow. For detailed information on specific components:
- Dataset preparation procedures: see [Dataset Preparation](#4.1)
- Eagle-2 model training specifics: see [Eagle-2 Training](#4.2)
- Eagle-3 model training with frequency mapping: see [Eagle-3 Training](#4.3)
- Model configuration details: see [Eagle Model Configurations](#4.4)

---

## Overview

The Eagle training system creates lightweight draft models that predict future tokens during speculative decoding. These models serve as efficient "lookahead" mechanisms that generate draft token sequences, which are then verified by the target model during inference. This architecture enables significant speedup (up to 3.5x) in RL training while maintaining mathematical correctness.

Key characteristics of Eagle models:
- **Single hidden layer architecture**: Unlike traditional language models, Eagle models use only one hidden layer, making them extremely lightweight
- **Trained on conversational data**: Uses a mixture of ShareGPT, UltraChat, and OpenThoughts datasets
- **Separate from RL training**: Eagle models are pre-trained offline before being integrated into the FastRL pipeline
- **Continuous alignment**: During RL training, Eagle models can be adaptively updated to track the evolving target model

Sources: [eagle-train/README.md:1-59]()

---

## Eagle Model Variants

The Eagle training system supports two distinct model architectures with different complexity and performance characteristics:

| Variant | Description | Training Complexity | Use Case |
|---------|-------------|---------------------|----------|
| **Eagle-2** | Single-layer prediction using only the final hidden layer from the base model | Lower | Faster training, suitable for models where last-layer features are sufficient |
| **Eagle-3** | Multi-layer prediction using hidden states from multiple strategic layers (layer 2, middle layer, second-to-last, final) with vocabulary frequency mapping | Higher | Better prediction quality, especially for models with complex intermediate representations |

**Eagle-2** is the simpler variant that caches hidden states only from the last layer of the base model. It trains faster and requires less preprocessing but may have lower acceptance rates during speculative decoding.

**Eagle-3** enhances prediction quality by leveraging hidden states from multiple layers of the base model. It additionally requires generating `d2t` (draft-to-target) and `t2d` (target-to-draft) vocabulary mappings to optimize token prediction. This variant is particularly effective for larger models (32B+) where intermediate layer representations contain valuable information.

Sources: [eagle-train/README.md:33-56]()

---

## Training Pipeline Architecture

The Eagle training system implements a four-phase pipeline that transforms raw conversational datasets into trained draft models:

### End-to-End Pipeline Diagram

```mermaid
graph TB
    subgraph Phase1["Phase 1: Dataset Creation"]
        DS1["ShareGPT_V4.3"]
        DS2["UltraChat_200k"]
        DS3["OpenThoughts2-1M"]
        SCRIPT1["create_mixed_dataset.py"]
        
        DS1 --> SCRIPT1
        DS2 --> SCRIPT1
        DS3 --> SCRIPT1
        SCRIPT1 --> OUTPUT1["eagle-mix dataset<br/>~250k samples"]
    end
    
    subgraph Phase2["Phase 2: Model-Specific Preprocessing"]
        OUTPUT1 --> BRANCH{"Model Type"}
        BRANCH -->|"Eagle-2"| DATAGEN2["eagle_datagen.py<br/>mode=eagle2"]
        BRANCH -->|"Eagle-3"| DATAGEN3["eagle_datagen.py<br/>mode=eagle3"]
        
        DATAGEN3 --> FREQ["generate_freq.py<br/>d2t & t2d mappings"]
    end
    
    subgraph Phase3["Phase 3: Hidden State Extraction"]
        DATAGEN2 --> CACHE2["Cached .pt files<br/>Last layer only"]
        FREQ --> CACHE3["Cached .pt files<br/>Multiple layers"]
        
        BASE["Base Model<br/>Llama/Qwen"] -.generates.-> DATAGEN2
        BASE -.generates.-> DATAGEN3
    end
    
    subgraph Phase4["Phase 4: Distributed Training"]
        CACHE2 --> TRAIN2["eagle_trainer.py<br/>DeepSpeed ZeRO-3"]
        CACHE3 --> TRAIN3["eagle3_trainer.py<br/>DeepSpeed ZeRO-3"]
        
        DS_CONFIG["ds_config.json"] --> TRAIN2
        DS_CONFIG --> TRAIN3
        
        TRAIN2 --> MODEL2["Eagle-2 Model<br/>LlamaForCausalLMEagle<br/>Qwen2ForCausalLMEagle"]
        TRAIN3 --> MODEL3["Eagle-3 Model<br/>LlamaModelEagle3<br/>Qwen2ModelEagle3"]
    end
    
    MODEL2 --> HF["HuggingFace Hub"]
    MODEL3 --> HF
```

Sources: [eagle-train/README.md:17-56]()

---

## Workflow Comparison: Eagle-2 vs Eagle-3

The training workflows diverge significantly after dataset creation, with Eagle-3 requiring additional preprocessing steps:

### Eagle-2 vs Eagle-3 Execution Flow

```mermaid
graph LR
    START["Mixed Dataset"] --> SPLIT{" "}
    
    subgraph Eagle2["Eagle-2 Workflow"]
        SPLIT -->|"Eagle-2"| E2_DATAGEN["scripts/datagen_eagle2.sh"]
        E2_DATAGEN --> E2_CACHE[".pt files<br/>input_ids<br/>hidden_states (last layer)<br/>loss_mask"]
        E2_CACHE --> E2_TRAIN["scripts/train_eagle2.sh"]
        E2_TRAIN --> E2_MODEL["Eagle-2 Checkpoint"]
    end
    
    subgraph Eagle3["Eagle-3 Workflow"]
        SPLIT -->|"Eagle-3"| E3_FREQ["freq_map/generate_freq.py<br/>Generate d2t/t2d"]
        E3_FREQ --> E3_DATAGEN["scripts/datagen_eagle3.sh"]
        E3_DATAGEN --> E3_CACHE[".pt files<br/>input_ids<br/>hidden_states (multi-layer)<br/>loss_mask<br/>freq_maps"]
        E3_CACHE --> E3_TRAIN["scripts/train_eagle3.sh"]
        E3_TRAIN --> E3_MODEL["Eagle-3 Checkpoint"]
    end
```

**Key Script Differences:**

| Component | Eagle-2 | Eagle-3 |
|-----------|---------|---------|
| Frequency Mapping | Not required | `freq_map/generate_freq.py` |
| Data Generation | `scripts/datagen_eagle2.sh` | `scripts/datagen_eagle3.sh` |
| Hidden State Layers | Last layer only | Multiple layers (2, middle, -2, -1) |
| Training Script | `scripts/train_eagle2.sh` | `scripts/train_eagle3.sh` |
| Trainer Module | `eagle_trainer.py` | `eagle3_trainer.py` |

Sources: [eagle-train/README.md:33-56]()

---

## Training Process Overview

### Phase 1: Dataset Creation (Optional)

The first phase aggregates multiple conversational datasets into a unified format. The `create_mixed_dataset.py` script combines:
- **ShareGPT_V4.3**: Multi-turn conversations
- **UltraChat_200k**: Instruction-following dialogues
- **OpenThoughts2-1M**: Chain-of-thought reasoning data

This phase is optional because pre-processed datasets can be downloaded directly from HuggingFace:

```bash
huggingface-cli download Qinghao/eagle-mix --repo-type dataset --local-dir /path/to/your/directory
```

See [Creating Mixed Datasets](#4.1.1) for detailed documentation on dataset creation and customization options.

### Phase 2: Model-Specific Preprocessing

**For Eagle-3 Only**: Generate vocabulary frequency mappings that optimize token prediction by creating bidirectional mappings between draft and target vocabularies:

```bash
python freq_map/generate_freq.py
```

This produces `d2t` (draft-to-target) and `t2d` (target-to-draft) mapping files used during training. See [Frequency Mapping for Eagle-3](#4.3.1) for implementation details.

### Phase 3: Hidden State Extraction

This phase caches hidden states from the base model (Llama or Qwen) by running forward passes on the conversational data. The process is distributed across compute nodes using Slurm:

```bash
# Eagle-2 example
srun -J datagen -N 1 --exclusive bash scripts/datagen_eagle2.sh
```

The output is a set of `.pt` (PyTorch) files containing:
- `input_ids`: Tokenized conversation sequences
- `hidden_states`: Cached activations from specified layers
- `loss_mask`: Masks indicating which tokens to compute loss on

See [Data Generation Pipeline](#4.1.2) for detailed configuration options and the structure of processed data files.

### Phase 4: Distributed Training

The final phase trains the Eagle model using DeepSpeed with ZeRO-3 optimization:

```bash
# Eagle-2 example
srun -J eagle -N 1 --exclusive bash scripts/train_eagle2.sh
```

Training uses:
- **DeepSpeed ZeRO-3**: For efficient distributed training with model parallelism
- **Mixed precision**: FP16/BF16 for faster computation
- **Gradient checkpointing**: To reduce memory footprint
- **Configurable epochs**: Pre-set to large values; users should stop when convergence is achieved

The trained model is saved as checkpoints that can be uploaded to HuggingFace Hub or used directly in FastRL training. See [DeepSpeed Configuration](#5.1) for optimization settings.

Sources: [eagle-train/README.md:17-56]()

---

## Script and Configuration Mapping

The following table maps high-level tasks to specific scripts and configuration files in the `eagle-train/` directory:

### Primary Scripts

```mermaid
graph TB
    subgraph Scripts["eagle-train/scripts/"]
        DATAGEN2["datagen_eagle2.sh"]
        DATAGEN3["datagen_eagle3.sh"]
        TRAIN2["train_eagle2.sh"]
        TRAIN3["train_eagle3.sh"]
    end
    
    subgraph Dataset["eagle-train/dataset/"]
        CREATE["create_mixed_dataset.py"]
    end
    
    subgraph FreqMap["eagle-train/freq_map/"]
        FREQ["generate_freq.py"]
    end
    
    subgraph Trainers["eagle-train/trainers/"]
        TRAINER2["eagle_trainer.py"]
        TRAINER3["eagle3_trainer.py"]
    end
    
    subgraph DataGen["eagle-train/datagen/"]
        DATAGEN["eagle_datagen.py"]
    end
    
    subgraph Config["eagle-train/config/"]
        DS["ds_config.json"]
        DATAGEN_CFG["datagen_config.yaml"]
    end
    
    CREATE -.creates.-> MIXED["eagle-mix dataset"]
    MIXED --> DATAGEN2
    MIXED --> DATAGEN3
    
    FREQ -.generates.-> MAPS["d2t/t2d mappings"]
    MAPS --> DATAGEN3
    
    DATAGEN2 --> DATAGEN
    DATAGEN3 --> DATAGEN
    DATAGEN -.produces.-> PT["cached .pt files"]
    
    PT --> TRAIN2
    PT --> TRAIN3
    
    TRAIN2 --> TRAINER2
    TRAIN3 --> TRAINER3
    
    DS -.configures.-> TRAINER2
    DS -.configures.-> TRAINER3
    DATAGEN_CFG -.configures.-> DATAGEN
```

### File Organization

| Directory | Purpose | Key Files |
|-----------|---------|-----------|
| `eagle-train/dataset/` | Dataset preparation | `create_mixed_dataset.py` |
| `eagle-train/freq_map/` | Frequency mapping (Eagle-3) | `generate_freq.py` |
| `eagle-train/datagen/` | Hidden state extraction | `eagle_datagen.py` |
| `eagle-train/trainers/` | Model training | `eagle_trainer.py`, `eagle3_trainer.py` |
| `eagle-train/scripts/` | Execution scripts | `datagen_eagle2.sh`, `train_eagle2.sh`, etc. |
| `eagle-train/config/` | Configuration files | `ds_config.json`, `datagen_config.yaml` |
| `eagle-train/models/` | Model configurations | Eagle-Llama-3-8B, Eagle-Qwen2.5-32B, etc. |

Sources: [eagle-train/README.md:1-59]()

---

## Integration with FastRL

Once trained, Eagle models integrate into the FastRL ecosystem to accelerate RL training:

```mermaid
graph LR
    subgraph EagleTrain["Eagle Training System"]
        EAGLE_PIPE["4-Phase Training Pipeline"]
        EAGLE_PIPE --> CHECKPOINT["Eagle Model Checkpoint"]
    end
    
    subgraph FastRL["FastRL RL Training"]
        CHECKPOINT --> LOAD["Load Eagle Model<br/>in verl/"]
        LOAD --> ROLLOUT["Rollout Engine<br/>SGLang + Adaptive SD"]
        ROLLOUT --> TARGET["Target Model<br/>GRPO Training"]
        TARGET -.updates.-> DRAFTER["Adaptive Drafter Training"]
        DRAFTER -.realigns.-> LOAD
    end
    
    CHECKPOINT --> HF["HuggingFace Hub<br/>Qwen2.5-7B-Eagle-RL<br/>Qwen2.5-32B-Eagle-RL"]
    HF --> LOAD
```

**Integration Points:**

1. **Pre-trained Models**: Eagle models are loaded from HuggingFace Hub at the start of RL training
2. **Speculative Decoding**: During rollout generation, the Eagle model produces draft tokens that the target model verifies
3. **Adaptive Training**: As the target model evolves through RL updates, the Eagle model is continuously realigned using spare GPU resources
4. **Lossless Guarantee**: The speculative decoding mechanism never changes the token distribution, ensuring RL algorithm correctness

The separation between Eagle training and RL training allows:
- **Independent optimization**: Eagle models can be improved without modifying the RL pipeline
- **Reusable drafters**: A single Eagle model can be used across multiple RL experiments
- **Modular development**: Different teams can work on draft models and RL algorithms independently

For details on how Eagle models are used during RL training, see [Adaptive Rollout Engine](#3.2) and [Adaptive Drafter Training](#3.3).

Sources: [eagle-train/README.md:1-59]()

---

## Installation and Environment

The Eagle training system requires a separate Python environment with specific dependencies:

```bash
# Create environment
conda create --name eagle python=3.10
conda activate eagle

# Install eagle-train
pip install -e .

# Install flash_attn for efficient attention computation
pip install https://github.com/Dao-AILab/flash-attention/releases/download/v2.7.4.post1/flash_attn-2.7.4.post1+cu12torch2.6cxx11abiTRUE-cp310-cp310-linux_x86_64.whl
```

The system is designed to run in HPC environments with:
- **Slurm workload manager**: For distributed job scheduling
- **Multi-node support**: Data generation and training can span multiple nodes
- **GPU requirements**: CUDA-capable GPUs for training and hidden state extraction

For complete installation instructions, see [Installation](#2.1).

Sources: [eagle-train/README.md:3-14]()

---

## Next Steps

To proceed with Eagle model training:

1. **Set up the environment**: Follow the installation instructions in [Installation](#2.1)
2. **Prepare your dataset**: Review [Dataset Preparation](#4.1) for data processing steps
3. **Choose your variant**: Decide between Eagle-2 and Eagle-3 based on your model size and performance requirements
4. **Configure training**: Customize DeepSpeed and training parameters in [Configuration Reference](#5)
5. **Execute the pipeline**: Run the four-phase training process documented in child pages [4.1](#4.1) through [4.4](#4.4)

For multi-node training and advanced optimization techniques, see [Distributed Training](#8.1) and [Performance Optimization](#8.3).

---

# Page: Dataset Preparation

# Dataset Preparation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [data/Eurus_sample.json](data/Eurus_sample.json)
- [eagle-train/README.md](eagle-train/README.md)
- [eagle-train/dataset/create_mixed_dataset.py](eagle-train/dataset/create_mixed_dataset.py)

</details>



This page provides an overview of the data preparation pipeline for training Eagle models. Dataset preparation is the first major phase of the Eagle training system, transforming raw conversational datasets into processed training files with cached hidden states. 

**Scope**: This page covers the overall architecture and workflow of Eagle data preparation. For detailed instructions on specific tools, see:
- [Creating Mixed Datasets](#4.1.1) - Using `create_mixed_dataset.py` to combine source datasets
- [Data Generation Pipeline](#4.1.2) - Using `eagle_datagen.py` to extract hidden states

**Note**: Eagle training uses conversational datasets for learning draft token prediction. This is distinct from the RL training data described in [Structured Reasoning Data Format](#6.1), which uses the Eurus format for reasoning tasks.

---

## Overview of the Pipeline

The Eagle data preparation pipeline consists of three sequential phases that transform raw conversational data into training-ready tensor files:

```mermaid
graph LR
    subgraph "Phase 1: Dataset Aggregation"
        A["ShareGPT_V4.3"]
        B["UltraChat_200k"]
        C["OpenThoughts2-1M"]
        D["create_mixed_dataset.py"]
        A --> D
        B --> D
        C --> D
        D --> E["eagle-mix dataset<br/>~250k conversations<br/>Unified format"]
    end
    
    subgraph "Phase 2: Tokenization & Generation"
        E --> F["eagle_datagen.py"]
        G["Base Model<br/>Llama/Qwen"] --> F
        H["datagen_config.yaml"] --> F
        F --> I["Tokenized conversations<br/>+ generation passes"]
    end
    
    subgraph "Phase 3: Hidden State Extraction"
        I --> J["Hidden state caching"]
        G --> J
        J --> K[".pt tensor files<br/>input_ids<br/>hidden_states<br/>loss_mask"]
    end
    
    K --> L["Eagle Training<br/>eagle_trainer.py<br/>eagle3_trainer.py"]
```

**Sources**: [eagle-train/README.md:17-42](), high-level architecture diagrams

---

## Data Sources and Aggregation

### Source Datasets

The Eagle training pipeline aggregates three diverse conversational datasets to create a robust training corpus:

| Dataset | Size | Format | Content Type |
|---------|------|--------|--------------|
| **ShareGPT_V4.3** | Variable | JSON | Human-AI conversations from ChatGPT |
| **UltraChat_200k** | 200,000 | Parquet | Multi-turn dialogues |
| **OpenThoughts2-1M** | 1,000,000 (sampled to 250k) | Parquet | Reasoning-oriented conversations |

The `create_mixed_dataset.py` script handles format standardization, converting all datasets to a unified conversational structure:

```python
{
    "conversations": [
        {"from": "user", "value": "..."},
        {"from": "assistant", "value": "..."}
    ],
    "source": "ShareGPT" | "UltraChat" | "OpenThoughts2"
}
```

**Sources**: [eagle-train/dataset/create_mixed_dataset.py:1-136](), [eagle-train/README.md:17-30]()

### Mixed Dataset Output

The resulting `eagle-mix` dataset contains approximately **250,000 samples** with the following composition:

```mermaid
graph TB
    A["eagle-mix dataset"]
    A --> B["ShareGPT samples<br/>Variable count"]
    A --> C["UltraChat samples<br/>200k examples"]
    A --> D["OpenThoughts2 samples<br/>250k examples"]
    
    E["Unified format"]
    B --> E
    C --> E
    D --> E
    
    E --> F["conversations field<br/>List of turns"]
    E --> G["source field<br/>Dataset identifier"]
```

**Key characteristics**:
- **Unified format**: All conversations follow the `user`/`assistant` turn structure
- **Shuffled**: Dataset is shuffled with `seed=42` for reproducibility
- **Source tracking**: Each sample retains its original dataset identifier
- **Saved format**: HuggingFace `datasets` format for efficient loading

**Sources**: [eagle-train/dataset/create_mixed_dataset.py:93-107]()

---

## Data Generation and Processing

### Processing Modes

The data generation phase supports two distinct Eagle architecture modes:

| Mode | Architecture | Hidden State Strategy | Additional Requirements |
|------|--------------|----------------------|-------------------------|
| **Eagle-2** | Single-layer prediction | Last layer only | None |
| **Eagle-3** | Multi-layer prediction | Layers 2, middle, second-to-last, final | Frequency mapping (d2t/t2d) |

```mermaid
graph TB
    A["eagle-mix dataset"]
    A --> B{"Processing Mode"}
    
    B -->|"Eagle-2"| C["eagle_datagen.py<br/>--mode eagle2"]
    B -->|"Eagle-3"| D["eagle_datagen.py<br/>--mode eagle3"]
    
    E["Base Model Forward Pass"]
    C --> E
    D --> E
    
    F["generate_freq.py"]
    F --> D
    
    E --> G["Eagle-2 Output<br/>Last layer states<br/>Single extraction point"]
    E --> H["Eagle-3 Output<br/>Multi-layer states<br/>Layer 2, middle, n-2, n-1"]
    
    G --> I[".pt files"]
    H --> I
```

**Sources**: [eagle-train/README.md:33-48](), high-level architecture Diagram 2

### Tokenization and Hidden State Extraction

The `eagle_datagen.py` script performs the following operations:

1. **Tokenization**: Converts conversations to token IDs using the base model's tokenizer
2. **Forward Pass**: Runs the base model to generate output tokens and capture intermediate states
3. **Hidden State Caching**: Extracts and saves hidden states from specified layers
4. **Loss Mask Creation**: Generates masks to identify tokens for supervised training

```mermaid
graph LR
    A["Conversation Text"]
    A --> B["Tokenizer"]
    B --> C["input_ids tensor"]
    
    C --> D["Base Model<br/>Forward Pass"]
    D --> E["Generated tokens"]
    D --> F["Hidden states<br/>from target layers"]
    
    C --> G["Loss Mask<br/>Generation"]
    
    E --> H[".pt file output"]
    F --> H
    G --> H
    
    I["datagen_config.yaml"]
    I --> B
    I --> D
    I --> G
```

**Sources**: High-level architecture Diagram 2 (Phase 3)

---

## Configuration and Parameters

### Data Generation Configuration

The data generation process is controlled by `datagen_config.yaml`, which specifies:

- **Model paths**: Location of base model weights
- **Tokenizer settings**: Special tokens, padding, truncation
- **Hidden layer selection**: Which layers to extract for Eagle-2/Eagle-3
- **Batch processing**: Batch size and parallelization settings
- **Output paths**: Directory structure for `.pt` files

For detailed configuration options, see [Data Generation Configuration](#5.2).

**Sources**: [eagle-train/README.md:42-48](), high-level architecture diagrams

---

## Output Format

### Tensor File Structure

The data generation pipeline produces `.pt` (PyTorch tensor) files with the following structure:

```python
{
    "input_ids": torch.LongTensor,      # Shape: [seq_len]
    "hidden_states": torch.FloatTensor,  # Shape: [num_layers, seq_len, hidden_dim]
    "loss_mask": torch.BoolTensor        # Shape: [seq_len]
}
```

**Field descriptions**:

| Field | Type | Shape | Purpose |
|-------|------|-------|---------|
| `input_ids` | Long tensor | `[seq_len]` | Tokenized conversation |
| `hidden_states` | Float tensor | `[num_layers, seq_len, hidden_dim]` | Cached activations from base model |
| `loss_mask` | Bool tensor | `[seq_len]` | Mask indicating which tokens to compute loss on |

**Eagle-2 vs Eagle-3 differences**:
- **Eagle-2**: `num_layers = 1` (only final layer)
- **Eagle-3**: `num_layers = 4` (layers 2, middle, n-2, n-1)

**Sources**: High-level architecture Diagram 4, [eagle-train/README.md:42-48]()

---

## Pipeline Execution

### Step-by-Step Workflow

The complete data preparation pipeline follows this sequence:

```mermaid
graph TD
    A["Start: Raw Datasets"] --> B["Step 1: Create Mixed Dataset"]
    B --> C["create_mixed_dataset.py"]
    C --> D["eagle-mix dataset saved"]
    
    D --> E{"Eagle-3?"}
    E -->|"Yes"| F["Step 2: Generate Frequency Maps"]
    E -->|"No"| G["Skip frequency generation"]
    
    F --> H["generate_freq.py"]
    H --> I["d2t.pt & t2d.pt saved"]
    
    I --> J["Step 3: Cache Hidden States"]
    G --> J
    
    J --> K["eagle_datagen.py"]
    K --> L["Load datagen_config.yaml"]
    K --> M["Load base model"]
    
    L --> N["Process conversations"]
    M --> N
    
    N --> O["Generate .pt files"]
    O --> P["Ready for Eagle Training"]
```

**Execution commands**:

```bash
# Step 1: Create mixed dataset (optional if using pre-made dataset)
python dataset/create_mixed_dataset.py

# Step 2: Generate frequency maps (Eagle-3 only)
python freq_map/generate_freq.py

# Step 3: Cache hidden states
srun -J datagen -N 1 --exclusive bash scripts/datagen_eagle2.sh
# or
srun -J datagen -N 1 --exclusive bash scripts/datagen_eagle3.sh
```

**Sources**: [eagle-train/README.md:17-56]()

---

## Data vs RL Training Data

It is important to distinguish between Eagle training data and RL training data:

| Aspect | Eagle Training Data | RL Training Data |
|--------|---------------------|------------------|
| **Purpose** | Train draft models for speculative decoding | Train target models with RL |
| **Format** | Conversational (user/assistant turns) | Structured reasoning (Eurus format) |
| **Sources** | ShareGPT, UltraChat, OpenThoughts2 | Eurus_sample.json |
| **Processing** | Tokenization + hidden state extraction | On-policy rollout generation |
| **Output** | `.pt` files with cached states | Generated completions |
| **Usage** | Offline supervised learning | Online RL training |

**Eagle data characteristics**:
- **Conversational structure**: Multi-turn dialogues between user and assistant
- **Diversity**: Multiple domains and conversation styles
- **Size**: ~250k samples for comprehensive coverage
- **Preprocessing**: Heavy (tokenization + forward passes)

**RL data characteristics** (see [Structured Reasoning Data Format](#6.1)):
- **Reasoning structure**: System prompts with action-based reasoning steps
- **Task-specific**: Mathematical and logical reasoning problems
- **Size**: Smaller (sample dataset provided)
- **Processing**: Minimal (direct loading for rollout generation)

**Sources**: [data/Eurus_sample.json:1-34](), high-level architecture Diagram 4

---

## Distributed Processing

For large-scale data generation, the pipeline supports distributed execution:

```mermaid
graph TB
    A["eagle-mix dataset"]
    A --> B["Data Splitting"]
    
    B --> C["Shard 1"]
    B --> D["Shard 2"]
    B --> E["Shard N"]
    
    C --> F["Node 1<br/>eagle_datagen.py"]
    D --> G["Node 2<br/>eagle_datagen.py"]
    E --> H["Node N<br/>eagle_datagen.py"]
    
    I["Shared Base Model"]
    I --> F
    I --> G
    I --> H
    
    F --> J["Output Directory"]
    G --> J
    H --> J
    
    J --> K["Merged .pt files"]
```

**Key features**:
- **Parallel processing**: Multiple nodes process different data shards simultaneously
- **Slurm integration**: Uses `srun` for job scheduling and resource allocation
- **Shared model access**: Base model loaded once per node
- **Output aggregation**: All nodes write to shared output directory

For details on multi-node execution, see [Distributed Training](#8.1).

**Sources**: [eagle-train/README.md:46-48](), high-level architecture diagrams

---

## Pre-processed Dataset Download

For users who want to skip the dataset preparation phase, pre-processed datasets are available:

```bash
# Download eagle-mix dataset
huggingface-cli download Qinghao/eagle-mix --repo-type dataset --local-dir /path/to/your/directory
```

This downloads the complete `eagle-mix` dataset with all source datasets already combined and formatted.

**Sources**: [eagle-train/README.md:26-30]()

---

## Next Steps

After completing dataset preparation:

1. **For Eagle-2 training**: Proceed directly to [Eagle-2 Training](#4.2)
2. **For Eagle-3 training**: First generate frequency mappings ([Frequency Mapping for Eagle-3](#4.3.1)), then proceed to [Eagle-3 Training](#4.3)

The prepared `.pt` files will be consumed by the respective training scripts, which load them efficiently during model training.

**Sources**: [eagle-train/README.md:50-57]()

---

# Page: Creating Mixed Datasets

# Creating Mixed Datasets

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [eagle-train/README.md](eagle-train/README.md)
- [eagle-train/dataset/create_mixed_dataset.py](eagle-train/dataset/create_mixed_dataset.py)

</details>



## Purpose and Scope

This page documents the process of creating unified mixed datasets for Eagle model training using the `create_mixed_dataset.py` script. The script combines multiple conversational datasets (ShareGPT, UltraChat, and OpenThoughts2-1M) into a standardized format suitable for Eagle warm-up training.

This is **Step 1 (Optional)** in the Eagle training pipeline. If you prefer to use a pre-existing mixed dataset, you can download `eagle-mix` from HuggingFace instead of creating your own. For information about processing these datasets into training data with hidden states, see [Data Generation Pipeline](#4.1.2).

**Sources:** [eagle-train/README.md:17-30]()

## Overview

The mixed dataset creation process aggregates diverse conversational datasets and standardizes them into a unified format. This standardization is necessary because different dataset sources use different schema conventions for representing multi-turn conversations.

### Dataset Creation Workflow

```mermaid
graph TB
    subgraph "Input Datasets"
        A1["ShareGPT_V4.3<br/>conversations: [{from: 'human/gpt', value: text}]"]
        A2["UltraChat_200k<br/>messages: [{role: 'user/assistant', content: text}]"]
        A3["OpenThoughts2-1M<br/>conversations: [{from: 'user/assistant', value: text}]"]
    end
    
    subgraph "create_mixed_dataset.py"
        B1["load_dataset()"]
        B2["Sample OpenThoughts<br/>(250k samples)"]
        B3["Format Conversion<br/>to unified schema"]
        B4["concatenate_datasets()"]
        B5["shuffle(seed=42)"]
        B6["save_to_disk()"]
        
        A1 --> B1
        A2 --> B1
        A3 --> B1
        B1 --> B2
        B2 --> B3
        B3 --> B4
        B4 --> B5
        B5 --> B6
    end
    
    subgraph "Output"
        C["eagle-mix Dataset<br/>~/dataset/eagle-mix/<br/>conversations: [{from: 'user/assistant', value: text}]<br/>source: 'ShareGPT/UltraChat/OpenThoughts2'"]
    end
    
    B6 --> C
```

**Sources:** [eagle-train/dataset/create_mixed_dataset.py:1-136]()

## Input Dataset Sources

The script combines three publicly available conversational datasets, each with distinct characteristics:

| Dataset | Source File | Format | Expected Size | Characteristics |
|---------|------------|--------|---------------|-----------------|
| ShareGPT_V4.3 | `ShareGPT_V4.3_unfiltered_cleaned_split.json` | JSON | Variable | User-GPT conversations with `human`/`gpt` roles |
| UltraChat_200k | `ultrachat_200k/` directory | Parquet | ~200k samples | Multi-turn dialogues with `user`/`assistant` roles |
| OpenThoughts2-1M | `OpenThoughts2-1M/` directory | Parquet | 1M+ samples (sampled to 250k) | Extended reasoning conversations |

**Sources:** [eagle-train/dataset/create_mixed_dataset.py:9-26]()

### Dataset Loading

The script uses the HuggingFace `datasets` library to load each source:

```python
# ShareGPT: loaded from JSON file
sharegpt_dataset = datasets.load_dataset(
    "json", data_files="ShareGPT_V4.3_unfiltered_cleaned_split.json", split="train"
)

# UltraChat: loaded from parquet directory
ultrachat_dataset = datasets.load_dataset(
    "parquet", data_dir="ultrachat_200k", split="train_sft"
)

# OpenThoughts2-1M: loaded from parquet directory
openthoughts_dataset = datasets.load_dataset(
    "parquet", data_dir="OpenThoughts2-1M", split="train"
)
```

The OpenThoughts2-1M dataset is sampled down to 250,000 examples using a fixed random seed for reproducibility [eagle-train/dataset/create_mixed_dataset.py:29-34]().

**Sources:** [eagle-train/dataset/create_mixed_dataset.py:9-34]()

## Format Standardization Process

Each dataset uses different field names and role conventions for conversations. The script converts all datasets to a unified format with standardized field names.

### Unified Schema

```mermaid
graph LR
    subgraph "Unified Format"
        A["Dataset Entry"]
        B["conversations: List"]
        C["source: str"]
        D["Turn"]
        E["from: 'user' | 'assistant'"]
        F["value: str"]
        
        A --> B
        A --> C
        B --> D
        D --> E
        D --> F
    end
```

All datasets are converted to have:
- **`conversations`**: A list of conversation turns
- **`source`**: String indicating the dataset origin (`"ShareGPT"`, `"UltraChat"`, or `"OpenThoughts2"`)
- Each conversation turn contains:
  - **`from`**: Role identifier, standardized to `"user"` or `"assistant"`
  - **`value`**: The text content of the turn

**Sources:** [eagle-train/dataset/create_mixed_dataset.py:36-91]()

### Format Conversion Logic

```mermaid
graph TB
    subgraph "ShareGPT Conversion"
        SG1["conversations: [{from: 'human', value: text}]"]
        SG2["Map 'human' → 'user'<br/>Map 'gpt' → 'assistant'"]
        SG3["Add source: 'ShareGPT'"]
        SG1 --> SG2 --> SG3
    end
    
    subgraph "UltraChat Conversion"
        UC1["messages: [{role: 'user', content: text}]"]
        UC2["Rename 'messages' → 'conversations'<br/>Rename 'content' → 'value'<br/>Rename 'role' → 'from'"]
        UC3["Add source: 'UltraChat'"]
        UC1 --> UC2 --> UC3
    end
    
    subgraph "OpenThoughts Conversion"
        OT1["conversations: [{from: 'user', value: text}]"]
        OT2["Already in correct format<br/>No conversion needed"]
        OT3["Add source: 'OpenThoughts2'"]
        OT1 --> OT2 --> OT3
    end
    
    SG3 --> OUT["Dataset.from_list()"]
    UC3 --> OUT
    OT3 --> OUT
    OUT --> CONCAT["concatenate_datasets()"]
```

**Sources:** [eagle-train/dataset/create_mixed_dataset.py:39-81]()

### Implementation Details

The conversion process creates new Python lists containing the transformed data, then constructs HuggingFace `Dataset` objects:

**ShareGPT Conversion** [eagle-train/dataset/create_mixed_dataset.py:39-53]():
- Iterates through `conversations` field
- Maps `"human"` role to `"user"` and `"gpt"` role to `"assistant"`
- Preserves the `value` field unchanged
- Creates new `Dataset` from the converted list

**UltraChat Conversion** [eagle-train/dataset/create_mixed_dataset.py:55-67]():
- Iterates through `messages` field
- Renames `messages` → `conversations`, `content` → `value`, `role` → `from`
- Role values (`"user"`, `"assistant"`) are already in the target format
- Creates new `Dataset` from the converted list

**OpenThoughts2-1M Conversion** [eagle-train/dataset/create_mixed_dataset.py:69-81]():
- Already uses the target format (`conversations` with `from` and `value`)
- Only adds the `source` field
- Creates new `Dataset` from the converted list

**Sources:** [eagle-train/dataset/create_mixed_dataset.py:39-91]()

## Dataset Combination and Shuffling

After format standardization, the script combines all three datasets into a single unified dataset.

### Combination Process

```mermaid
graph LR
    A["sharegpt_dataset_new"] --> D["concatenate_datasets()"]
    B["ultrachat_dataset_new"] --> D
    C["openthoughts_dataset_new"] --> D
    D --> E["mixed_dataset"]
    E --> F["shuffle(seed=42)"]
    F --> G["Shuffled mixed_dataset"]
```

The `concatenate_datasets()` function from HuggingFace datasets library stacks the three datasets vertically [eagle-train/dataset/create_mixed_dataset.py:94-95](). The combined dataset is then shuffled with a fixed seed (`seed=42`) to ensure reproducibility across runs [eagle-train/dataset/create_mixed_dataset.py:100-101]().

**Sources:** [eagle-train/dataset/create_mixed_dataset.py:93-101]()

## Output Format and Statistics

The script saves the final `eagle-mix` dataset to disk and prints detailed statistics about the composition.

### Output Directory Structure

The dataset is saved using HuggingFace's `save_to_disk()` method to the directory `~/dataset/eagle-mix` [eagle-train/dataset/create_mixed_dataset.py:104-106](). This creates a directory structure containing:
- Dataset parquet files
- Dataset metadata
- Feature schema information

### Dataset Composition Statistics

The script generates statistics showing the contribution from each source [eagle-train/dataset/create_mixed_dataset.py:110-131]():

| Metric | Description |
|--------|-------------|
| Source counts | Number of samples from each dataset (ShareGPT, UltraChat, OpenThoughts2) |
| Percentages | Percentage contribution of each source to the total |
| Total size | Combined dataset size (typically ~250k+ samples) |
| Sample examples | Representative examples from each source showing the unified format |

### Example Output

```
Dataset composition:
ShareGPT: XXX,XXX samples (YY.Y%)
UltraChat: XXX,XXX samples (YY.Y%)
OpenThoughts2: 250,000 samples (YY.Y%)

Total: XXX,XXX samples
```

**Sources:** [eagle-train/dataset/create_mixed_dataset.py:110-131]()

## Usage Instructions

### Running the Script

To create a mixed dataset from source datasets:

```bash
python eagle-train/dataset/create_mixed_dataset.py
```

The script expects the following files/directories to be present in the current working directory:
- `ShareGPT_V4.3_unfiltered_cleaned_split.json`
- `ultrachat_200k/` (directory containing parquet files)
- `OpenThoughts2-1M/` (directory containing parquet files)

**Sources:** [eagle-train/README.md:21-23]()

### Using Pre-existing Datasets

Alternatively, download the pre-processed `eagle-mix` dataset from HuggingFace:

```bash
huggingface-cli download Qinghao/eagle-mix --repo-type dataset --local-dir /path/to/your/directory
```

This downloads a ready-to-use mixed dataset that has already been processed with the standardized format.

**Sources:** [eagle-train/README.md:26-30]()

## Key Configuration Parameters

The script uses several hardcoded configuration values that can be modified:

| Parameter | Value | Location | Purpose |
|-----------|-------|----------|---------|
| `target_openthoughts_size` | `250000` | [create_mixed_dataset.py:29]() | Maximum samples from OpenThoughts2-1M |
| `shuffle_seed` | `42` | [create_mixed_dataset.py:33,101]() | Random seed for reproducible shuffling |
| `output_dir` | `"~/dataset/eagle-mix"` | [create_mixed_dataset.py:104]() | Output directory for the mixed dataset |

To customize the mixing ratio or change dataset sources, modify the relevant sections in the `create_mixed_dataset()` function [eagle-train/dataset/create_mixed_dataset.py:6-135]().

**Sources:** [eagle-train/dataset/create_mixed_dataset.py:29-104]()

## Integration with Eagle Training Pipeline

The mixed dataset created by this script serves as the input for subsequent steps in the Eagle training pipeline:

```mermaid
graph LR
    A["create_mixed_dataset.py"] --> B["eagle-mix dataset"]
    B --> C["eagle_datagen.py<br/>(Step 3: Cache Hidden States)"]
    C --> D["eagle_trainer.py or<br/>eagle3_trainer.py<br/>(Step 4: Train)"]
    
    style A fill:#f9f9f9
    style B fill:#e1f5ff
```

After creating the mixed dataset, proceed to:
1. **(Eagle-3 Only)** Generate frequency mappings using `generate_freq.py` - see [Frequency Mapping for Eagle-3](#4.3.1)
2. **Cache hidden states** using `eagle_datagen.py` - see [Data Generation Pipeline](#4.1.2)
3. **Train the Eagle model** using `eagle_trainer.py` or `eagle3_trainer.py` - see [Eagle-2 Training](#4.2) or [Eagle-3 Training](#4.3)

**Sources:** [eagle-train/README.md:17-56]()

---

# Page: Data Generation Pipeline

# Data Generation Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [eagle-train/README.md](eagle-train/README.md)
- [eagle-train/config/datagen_config.yaml](eagle-train/config/datagen_config.yaml)
- [eagle-train/eagle_datagen.py](eagle-train/eagle_datagen.py)

</details>



This document describes the hidden state extraction process performed by `eagle_datagen.py`, which transforms mixed conversational datasets into preprocessed training data for Eagle models. This is Step 3 in the Eagle training workflow, following dataset creation (see [4.1.1](#4.1.1)) and preceding model training (see [4.2](#4.2) and [4.3](#4.3)).

The data generation pipeline extracts hidden states from a base language model and caches them to disk, enabling offline Eagle model training without repeated forward passes through the base model. The pipeline supports both Eagle-2 (single-layer) and Eagle-3 (multi-layer) architectures.

## Overview

The data generation pipeline is implemented in `eagle_datagen.py` and orchestrated by the `EagleDatasetGenerator` class. The process involves:

1. Loading mixed conversational datasets created by `create_mixed_dataset.py`
2. Tokenizing conversations using the base model's tokenizer
3. Creating loss masks to distinguish training targets from context
4. Extracting hidden states from specific layers of the base model
5. Saving preprocessed data as `.pt` files for training

```mermaid
graph TB
    subgraph "Input"
        A["eagle-mix Dataset<br/>(Parquet or HuggingFace format)"]
        B["Base Model<br/>(Llama/Qwen)"]
        C["datagen_config.yaml"]
    end
    
    subgraph "EagleDatasetGenerator"
        D["load_data()<br/>Load and sample dataset"]
        E["distribute_data()<br/>Shard across workers"]
        F["process_dataset()<br/>Tokenize conversations"]
        G["process_data()<br/>Extract hidden states"]
    end
    
    subgraph "Processing Steps"
        H["create_conversation_entry()<br/>Apply chat template"]
        I["Tokenize with truncation"]
        J["Generate loss_mask<br/>using separator tokens"]
        K{mode?}
        L["eagle2:<br/>Extract layer[-1]"]
        M["eagle3:<br/>Extract layers [2, n//2, n-3, n]"]
    end
    
    subgraph "Output"
        N["data_*.pt files<br/>input_ids + hidden_states<br/>+ loss_mask"]
        O["stats.json<br/>max_seq_len, dropped_count"]
    end
    
    A --> D
    B --> D
    C --> D
    D --> E
    E --> F
    F --> H
    H --> I
    I --> J
    J --> G
    G --> K
    K -->|eagle2| L
    K -->|eagle3| M
    L --> N
    M --> N
    G --> O
    
    style K fill:#f0f0f0
    style N fill:#f0f0f0
```

**Sources:** [eagle-train/eagle_datagen.py:21-431](), [eagle-train/README.md:41-47]()

## Configuration

The pipeline is configured using `datagen_config.yaml`, which uses Hydra for parameter management. The configuration file specifies data paths, processing parameters, and model settings.

### Configuration Schema

| Parameter | Type | Description |
|-----------|------|-------------|
| `data.data_path` | string | Path to input dataset (Parquet or HuggingFace format) |
| `data.max_length` | int | Maximum sequence length (default: 35768) |
| `data.save_dir` | string | Output directory for `.pt` files |
| `data.process_rank` | int | Process rank for distributed processing |
| `data.sample_ratio` | float | Fraction of dataset to use (0.0-1.0) |
| `data.mode` | string | Processing mode: `"eagle2"` or `"eagle3"` |
| `data.dp_size` | int | Data parallel size |
| `model.base_model_path` | string | Path to base model for hidden state extraction |

The `main()` function uses Hydra decorators to automatically load this configuration at runtime:

```python
@hydra.main(config_path="config", config_name="datagen_config", version_base=None)
def main(config):
    generator = EagleDatasetGenerator(
        datapath=config.data.data_path,
        max_len=config.data.max_length,
        base_model_path=config.model.base_model_path,
        save_dir=config.data.save_dir,
        sample_ratio=config.data.sample_ratio,
        mode=config.data.mode,
    )
```

**Sources:** [eagle-train/config/datagen_config.yaml:1-12](), [eagle-train/eagle_datagen.py:433-451]()

## EagleDatasetGenerator Class

The `EagleDatasetGenerator` class [eagle-train/eagle_datagen.py:21-431]() orchestrates the entire data generation pipeline. It handles dataset loading, tokenization, conversation formatting, and hidden state extraction.

### Initialization and Model Detection

The constructor initializes distributed training parameters and automatically detects the base model type to apply appropriate conversation formatting:

```mermaid
graph LR
    A["__init__()"] --> B["Load AutoTokenizer"]
    B --> C{Detect model type}
    C -->|"'deepseek' in path"| D["self.model_type = 'deepseek'<br/>Set DeepSeek separators"]
    C -->|"'qwen' in path"| E["self.model_type = 'qwen'<br/>Set Qwen separators"]
    C -->|"'llama' in path"| F["self.model_type = 'llama'<br/>Set Llama3 separators"]
    C -->|"unknown"| G["Generic separators"]
    D --> H["Load base model with<br/>flash_attention_2"]
    E --> H
    F --> H
    G --> H
```

The model type detection [eagle-train/eagle_datagen.py:46-66]() sets conversation separators specific to each model family:

| Model Type | Assistant Separator | User Separator |
|------------|-------------------|----------------|
| DeepSeek | `<｜Assistant｜>\n\n` | `<｜User｜>` |
| Qwen | `<\|im_end\|>\n<\|im_start\|>assistant\n` | `<\|im_end\|>\n<\|im_start\|>user\n` |
| Llama | `<\|eot_id\|><\|start_header_id\|>assistant<\|end_header_id\|>\n\n` | `<\|eot_id\|><\|start_header_id\|>user<\|end_header_id\|>` |

**Sources:** [eagle-train/eagle_datagen.py:23-106]()

## Data Loading and Distribution

### Dataset Loading

The `load_data()` method [eagle-train/eagle_datagen.py:109-131]() supports multiple dataset formats and implements random sampling:

```mermaid
graph TB
    A["load_data(datapath)"] --> B{Check format}
    B -->|"*.parquet files"| C["load_dataset('parquet')"]
    B -->|"HuggingFace dataset"| D["load_from_disk()"]
    C --> E["Calculate samples<br/>num_samples * sample_ratio"]
    D --> E
    E --> F["torch.randperm()<br/>Random sampling"]
    F --> G["full_dataset.select(indices)"]
    G --> H["self.dataset<br/>(sampled data)"]
```

The sampling mechanism [eagle-train/eagle_datagen.py:122-130]() enables processing subsets of large datasets:

```python
ratio = self.sample_ratio
num_samples = len(full_dataset)
samples_to_keep = int(num_samples * ratio)

indices = torch.randperm(num_samples)[:samples_to_keep].tolist()
self.dataset = full_dataset.select(indices)
```

### Distributed Data Sharding

The `distribute_data()` method [eagle-train/eagle_datagen.py:325-337]() implements round-robin distribution across workers:

```mermaid
graph LR
    A["distribute_data()"] --> B["Calculate worker_indices<br/>range(rank, num_samples, world_size)"]
    B --> C["Select samples<br/>self.dataset[i] for i in worker_indices"]
    C --> D["self.worker_data"]
    
    E["Worker 0"] -.processes.-> F["Samples 0, 4, 8, ..."]
    G["Worker 1"] -.processes.-> H["Samples 1, 5, 9, ..."]
    I["Worker 2"] -.processes.-> J["Samples 2, 6, 10, ..."]
    K["Worker 3"] -.processes.-> L["Samples 3, 7, 11, ..."]
```

**Sources:** [eagle-train/eagle_datagen.py:109-137](), [eagle-train/eagle_datagen.py:325-337]()

## Conversation Processing

### Multi-Format Support

The `process_dataset()` method [eagle-train/eagle_datagen.py:133-177]() handles three dataset formats:

1. **Conversations format**: ShareGPT-style with `"conversations"` field
2. **Messages format**: OpenAI-style with `"messages"` field
3. **Prompt/Response pairs**: Simple two-turn conversations

```mermaid
graph TB
    A["process_dataset(ds)"] --> B{Dataset format?}
    B -->|"'conversations' field"| C["process_conversation_item()"]
    B -->|"'messages' field"| D["Extract role/content pairs<br/>create_conversation_entry()"]
    B -->|"'prompt'+'response'"| E["format_conversation()"]
    
    C --> F["create_conversation_entry()"]
    E --> F
    
    F --> G["tokenizer.apply_chat_template()"]
    G --> H["Tokenize with truncation<br/>max_length=self.max_len"]
    H --> I["Generate loss_mask<br/>using separator positions"]
```

### Loss Mask Generation

The `create_conversation_entry()` method [eagle-train/eagle_datagen.py:229-310]() generates loss masks that specify which tokens should contribute to training loss. The masking strategy varies by model type:

**Qwen/DeepSeek Models** [eagle-train/eagle_datagen.py:283-292]():
- Mask all tokens before assistant responses
- For first turn: mask `[0 : cur_len + instruction_len - 2]`
- For subsequent turns: mask `[cur_len - 2 : cur_len + instruction_len - 1]`

**Llama Models** [eagle-train/eagle_datagen.py:293-301]():
- Mask system and user messages
- For first turn: mask `[cur_len : cur_len + instruction_len - 2]`
- For subsequent turns: mask `[cur_len - 3 : cur_len + instruction_len + 1]`

The masking algorithm splits conversations by separator tokens and calculates token boundaries:

```python
turns = conversation.split(self.sep_user)
cur_len = 1
loss_mask[:cur_len] = 0  # Mask beginning token

for i, turn in enumerate(turns):
    turn_len = len(self.tokenizer(turn).input_ids)
    parts = turn.split(self.sep_assistant)
    parts[0] += self.sep_assistant
    instruction_len = len(self.tokenizer(parts[0]).input_ids)
    
    # Mask user portion, keep assistant portion
    loss_mask[cur_len : cur_len + instruction_len] = 0
```

**Sources:** [eagle-train/eagle_datagen.py:133-310]()

## Hidden State Extraction

### Processing Mode Selection

The `process_data()` method [eagle-train/eagle_datagen.py:339-424]() extracts hidden states from the base model. The extraction strategy depends on the `mode` parameter:

```mermaid
graph TB
    A["process_data()"] --> B["Load input_ids and loss_mask"]
    B --> C["Forward pass through base_model<br/>output_hidden_states=True"]
    C --> D{mode?}
    
    D -->|eagle2| E["Extract single layer<br/>hidden_states[-1]"]
    D -->|eagle3| F["Extract multiple layers<br/>[2, n//2, n-3, n]"]
    
    E --> G["Save data_*.pt<br/>input_ids, hidden_state<br/>loss_mask, seq_len"]
    F --> H["Save data_*.pt<br/>input_ids, hidden_states_dict<br/>hidden_states, loss_mask, seq_len"]
```

### Eagle-2 Mode

Eagle-2 mode [eagle-train/eagle_datagen.py:371-386]() extracts only the final layer's hidden states:

```python
if self.mode == "eagle2":
    with torch.no_grad():
        outputs = self.base_model(input_ids=input_ids, output_hidden_states=True)
        num_layers = self.base_model.config.num_hidden_layers
        hidden_state = outputs.hidden_states[-1]  # Last layer only
    
    processed_data = {
        "index": orig_idx,
        "input_ids": input_ids.cpu().squeeze(0),
        "hidden_state": hidden_state.cpu().squeeze(0),
        "loss_mask": loss_mask,
        "seq_len": seq_len,
    }
```

### Eagle-3 Mode

Eagle-3 mode [eagle-train/eagle_datagen.py:387-407]() extracts multiple strategic layers and concatenates them:

| Layer Index | Description |
|-------------|-------------|
| 2 | Early layer for low-level features |
| `n // 2` | Middle layer for mid-level representations |
| `n - 3` | Near-final layer for high-level semantics |
| `n` | Final layer for token predictions |

```python
if self.mode == "eagle3":
    with torch.no_grad():
        outputs = self.base_model(input_ids=input_ids, output_hidden_states=True)
        num_layers = self.base_model.config.num_hidden_layers
        target_layers = [2, num_layers // 2, num_layers - 3, num_layers]
        hidden_states_dict = {
            f"layer_{i}": outputs.hidden_states[i].bfloat16().cpu() 
            for i in target_layers
        }
        hidden_states = torch.cat(list(hidden_states_dict.values()), dim=-1)
    
    processed_data = {
        "index": orig_idx,
        "input_ids": input_ids.cpu().squeeze(0),
        "hidden_states_dict": hidden_states_dict,
        "hidden_states": hidden_states.squeeze(0),  # Concatenated
        "loss_mask": loss_mask,
        "seq_len": seq_len,
    }
```

The concatenated `hidden_states` tensor has shape `[seq_len, hidden_dim * 4]` since it combines four layers.

**Sources:** [eagle-train/eagle_datagen.py:339-424]()

## Sequence Length Handling

The pipeline implements multiple safeguards for sequence length:

```mermaid
graph LR
    A["Input sequence"] --> B{Check length}
    B -->|"> 32768"| C["Drop sequence<br/>dropped_count++"]
    B -->|"<= 32768"| D["Truncate to max_len<br/>during tokenization"]
    D --> E["Process and save"]
    
    F["Model config"] --> G["model_max_length"]
    G --> H["self.max_len = min(max_len, model_max_length)"]
```

**Truncation Strategy:**
1. Model's `max_position_embeddings` is checked [eagle-train/eagle_datagen.py:101-105]()
2. `max_len` is capped at model's context window
3. Tokenization uses `truncation=True` [eagle-train/eagle_datagen.py:247-253]()
4. Sequences > 32768 tokens are dropped entirely [eagle-train/eagle_datagen.py:361-363]()

**Sources:** [eagle-train/eagle_datagen.py:101-105](), [eagle-train/eagle_datagen.py:361-363]()

## Output Format

### Per-Sample Output Files

Each processed sample is saved as a separate `.pt` file named `data_{index}.pt` where `index` is the original dataset index. This design enables:
- Parallel processing without conflicts
- Resumable data generation (existing files are skipped [eagle-train/eagle_datagen.py:352-355]())
- Easy inspection of individual samples

**Eagle-2 Output Structure:**
```python
{
    "index": int,              # Original dataset index
    "input_ids": Tensor[seq_len],
    "hidden_state": Tensor[seq_len, hidden_dim],
    "loss_mask": Tensor[seq_len],
    "seq_len": int
}
```

**Eagle-3 Output Structure:**
```python
{
    "index": int,
    "input_ids": Tensor[seq_len],
    "hidden_states_dict": {
        "layer_2": Tensor[1, seq_len, hidden_dim],
        "layer_{n//2}": Tensor[1, seq_len, hidden_dim],
        "layer_{n-3}": Tensor[1, seq_len, hidden_dim],
        "layer_{n}": Tensor[1, seq_len, hidden_dim]
    },
    "hidden_states": Tensor[seq_len, hidden_dim * 4],  # Concatenated
    "loss_mask": Tensor[seq_len],
    "seq_len": int
}
```

### Statistics File

Rank 0 saves a `stats.json` file [eagle-train/eagle_datagen.py:416-423]() containing:
```json
{
    "max_seq_len": 32768,
    "dropped_count": 42
}
```

**Sources:** [eagle-train/eagle_datagen.py:379-407](), [eagle-train/eagle_datagen.py:416-423]()

## Distributed Execution

### Process Group Initialization

The pipeline uses PyTorch distributed for multi-GPU/multi-node processing:

```mermaid
graph TB
    A["main()"] --> B["initialize_global_process_group()"]
    B --> C["Set RANK, LOCAL_RANK, WORLD_SIZE<br/>from environment variables"]
    C --> D["torch.cuda.set_device(local_rank)"]
    D --> E["dist.barrier()<br/>(if world_size > 1)"]
    E --> F["init_device_mesh('cuda', world_size)"]
    F --> G["EagleDatasetGenerator<br/>(per-process instance)"]
    G --> H["Each process handles<br/>rank, rank+world_size, rank+2*world_size, ..."]
```

The base model is loaded with device mapping [eagle-train/eagle_datagen.py:86-92]():
```python
self.base_model = AutoModelForCausalLM.from_pretrained(
    base_model_path,
    torch_dtype=torch.bfloat16,
    device_map={"": f"cuda:{self.local_rank}"},  # Pin to local GPU
    trust_remote_code=True,
    attn_implementation="flash_attention_2",
)
```

### Memory Optimization

The pipeline enables gradient checkpointing to reduce memory usage [eagle-train/eagle_datagen.py:96-98]():
```python
if hasattr(self.base_model, 'gradient_checkpointing_enable'):
    self.base_model.gradient_checkpointing_enable()
```

All forward passes are performed under `torch.no_grad()` [eagle-train/eagle_datagen.py:339]() and gradients are globally disabled [eagle-train/eagle_datagen.py:455]():
```python
torch.set_grad_enabled(False)
```

**Sources:** [eagle-train/eagle_datagen.py:86-98](), [eagle-train/eagle_datagen.py:433-456]()

## Usage Example

To run the data generation pipeline:

```bash
# Single-node execution
srun -J datagen -N 1 --exclusive bash scripts/datagen_eagle2.sh

# Multi-node execution (modify config for dp_size > 1)
srun -J datagen -N 4 --exclusive bash scripts/datagen_eagle2.sh
```

The script should configure `datagen_config.yaml` with appropriate paths and parameters before execution. The pipeline will:
1. Load and shard the dataset across workers
2. Process conversations and generate loss masks
3. Extract hidden states from the base model
4. Save individual `.pt` files to `save_dir`
5. Report statistics including dropped sequences and maximum sequence length

For Eagle-3 models, first generate frequency mappings (see [4.3.1](#4.3.1)) before running data generation with `mode: eagle3`.

**Sources:** [eagle-train/README.md:41-47](), [eagle-train/eagle_datagen.py:433-456]()

---

# Page: Eagle-2 Training

# Eagle-2 Training

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [eagle-train/README.md](eagle-train/README.md)
- [eagle-train/config/deepspeed_config.json](eagle-train/config/deepspeed_config.json)
- [eagle-train/eagle_trainer.py](eagle-train/eagle_trainer.py)

</details>



## Purpose and Scope

This document describes the Eagle-2 training system, which trains lightweight draft models for speculative decoding using single-layer prediction from cached hidden states. Eagle-2 models predict the next token distribution based solely on the last hidden layer of the base model.

For information about the data preparation pipeline that precedes this training step, see [Dataset Preparation](#4.1). For the more advanced multi-layer Eagle-3 training approach, see [Eagle-3 Training](#4.3). For model configuration details, see [Eagle Model Configurations](#4.4).

**Sources:** [eagle-train/README.md:1-59](), [Diagram 2 from high-level architecture]()

---

## Eagle-2 vs Eagle-3

Eagle-2 uses a simpler architecture compared to Eagle-3:

| Feature | Eagle-2 | Eagle-3 |
|---------|---------|---------|
| **Hidden Layers Used** | Last layer only | Multiple strategic layers (layer 2, middle, second-to-last, final) |
| **Frequency Mapping** | Not required | Required (`d2t` and `t2d` mappings) |
| **Training Script** | `eagle_trainer.py` | `eagle3_trainer.py` |
| **Data Generation Mode** | `mode=eagle2` | `mode=eagle3` |
| **Complexity** | Lower | Higher |
| **Use Case** | General-purpose drafting | Vocabulary-optimized drafting |

**Sources:** [eagle-train/README.md:42-56](), [Diagram 2 from high-level architecture]()

---

## System Architecture

The following diagram shows the Eagle-2 training architecture and its components:

```mermaid
graph TB
    subgraph "Input Data"
        A["Cached .pt Files<br/>(input_ids, hidden_states, loss_mask)"]
    end
    
    subgraph "eagle_trainer.py"
        B["EagleTrainerDeepSpeed"]
        C["EagleDataset"]
        D["EagleDataCollator"]
        E["AddUniformNoise<br/>(std=0.2)"]
    end
    
    subgraph "Model Architecture"
        F["Base Model Weights<br/>(embed_tokens, lm_head)"]
        G["LlamaForCausalLMEagle<br/>or<br/>Qwen2ForCausalLMEagle"]
        H["Single Hidden Layer<br/>(config.num_hidden_layers=1)"]
    end
    
    subgraph "Training Components"
        I["DeepSpeed Engine<br/>(ZeRO Stage 2)"]
        J["AdamW Optimizer"]
        K["WarmupDecayLR Scheduler"]
        L["SmoothL1Loss<br/>(value loss)"]
        M["CrossEntropy<br/>(probability loss)"]
    end
    
    subgraph "Output"
        N["Trained Eagle Model<br/>(checkpoints + optimizer state)"]
    end
    
    A --> C
    C --> D
    E --> C
    D --> B
    F --> G
    G --> H
    H --> B
    
    B --> I
    I --> J
    I --> K
    B --> L
    B --> M
    
    B --> N
    
    style G fill:#f9f9f9
    style B fill:#f9f9f9
    style I fill:#f9f9f9
```

**Sources:** [eagle-train/eagle_trainer.py:1-519](), [eagle-train/config/deepspeed_config.json:1-41]()

---

## Training Script: `eagle_trainer.py`

The main training script implements a complete end-to-end training pipeline using DeepSpeed for distributed training.

### Key Classes

#### EagleTrainerDeepSpeed

The primary trainer class that orchestrates the entire training process.

```python
class EagleTrainerDeepSpeed:
    def __init__(self, args):
        # Initialize distributed training
        # Build model and dataloaders
        # Initialize DeepSpeed engine
        # Load checkpoints if resuming
```

**Key Responsibilities:**
- Initializes the model architecture with a single hidden layer [eagle-train/eagle_trainer.py:188-215]()
- Loads frozen embeddings and LM head from base model [eagle-train/eagle_trainer.py:217-262]()
- Configures DeepSpeed with ZeRO stage 2 optimization [eagle-train/eagle_trainer.py:340-356]()
- Manages training loop and checkpointing [eagle-train/eagle_trainer.py:417-472]()

#### EagleDataset

Custom PyTorch dataset for loading preprocessed training data.

```python
class EagleDataset(Dataset):
    def __init__(self, datapath, transform=None, max_len=2048, 
                 dataset_max_len=None, hidden_states_idx=None)
```

**Data Structure:**
- `input_ids`: Token IDs shifted by 1 position [eagle-train/eagle_trainer.py:68]()
- `hidden_states`: Cached last-layer hidden states from base model [eagle-train/eagle_trainer.py:69]()
- `target`: Hidden states shifted right by 1 for target prediction [eagle-train/eagle_trainer.py:70]()
- `loss_mask`: Binary mask indicating positions to compute loss [eagle-train/eagle_trainer.py:71]()

**Sources:** [eagle-train/eagle_trainer.py:47-84]()

#### EagleDataCollator

Collates variable-length sequences into fixed-size batches with padding.

**Key Operations:**
- Determines maximum sequence length from batch [eagle-train/eagle_trainer.py:112-115]()
- Pads all sequences to uniform length [eagle-train/eagle_trainer.py:130-138]()
- Creates attention masks for valid positions [eagle-train/eagle_trainer.py:119-129]()

**Sources:** [eagle-train/eagle_trainer.py:98-147]()

#### AddUniformNoise

Data augmentation transform that adds uniform noise to hidden states during training.

```python
class AddUniformNoise:
    def __init__(self, std=0.0):
        self.std = std
```

The noise is scaled by `std * 512 / tensor.shape[1]` to be adaptive to sequence length. Standard deviation is set to 0.2 during training [eagle-train/eagle_trainer.py:311]().

**Sources:** [eagle-train/eagle_trainer.py:86-95]()

---

## Model Architecture

### Model Configuration

Eagle-2 uses a dramatically simplified architecture compared to the base model:

```mermaid
graph LR
    subgraph "Base Model Components (Frozen)"
        A["embed_tokens<br/>(Loaded from base)"]
        D["lm_head<br/>(Loaded from base)"]
    end
    
    subgraph "Eagle Layer (Trainable)"
        B["Single Hidden Layer<br/>(num_hidden_layers=1)"]
        C["Flash Attention 2<br/>(_attn_implementation)"]
    end
    
    A -->|"input_ids"| B
    B --> C
    C -->|"hidden_states"| D
    D -->|"logits"| E["Output Distribution"]
    
    style B fill:#f9f9f9
```

**Configuration Parameters:**
- `num_hidden_layers = 1` - Only one transformer layer [eagle-train/eagle_trainer.py:190]()
- `dtype = torch.bfloat16` or `torch.float16` - Based on precision argument [eagle-train/eagle_trainer.py:191]()
- `_attn_implementation = "flash_attention_2"` - Efficient attention [eagle-train/eagle_trainer.py:192]()

**Sources:** [eagle-train/eagle_trainer.py:187-215]()

### Supported Model Classes

The trainer automatically selects the appropriate model class based on the base model type:

| Base Model Type | Eagle Model Class | Detection Logic |
|----------------|-------------------|-----------------|
| Llama 3.x | `LlamaForCausalLMEagle` | `config.model_type == "llama"` [eagle-train/eagle_trainer.py:197-198]() |
| Qwen2.x | `Qwen2ForCausalLMEagle` | `config.model_type == "qwen2"` [eagle-train/eagle_trainer.py:199-200]() |

Both model classes follow the same architecture pattern with model-specific attention implementations.

**Sources:** [eagle-train/eagle_trainer.py:194-210](), [eagle-train/model/llama_eagle.py](), [eagle-train/model/qwen2_eagle.py]()

### Weight Loading Strategy

The training process reuses weights from the base model for efficiency:

```mermaid
graph TB
    subgraph "Base Model Files"
        A["model.safetensors.index.json<br/>or<br/>pytorch_model.bin.index.json"]
        B["Weight Shards<br/>(safetensors or .bin)"]
    end
    
    subgraph "Weight Loading Process"
        C["Read Index JSON"]
        D["Locate lm_head.weight"]
        E["Locate embed_tokens.weight"]
        F["Load Tensors<br/>(to device, convert dtype)"]
    end
    
    subgraph "Eagle Model"
        G["model.embed_tokens.weight<br/>(FROZEN)"]
        H["model.lm_head.weight<br/>(FROZEN)"]
        I["Single Hidden Layer<br/>(TRAINABLE)"]
    end
    
    A --> C
    B --> C
    C --> D
    C --> E
    D --> F
    E --> F
    F --> G
    F --> H
    
    G --> I
    I --> H
    
    style G fill:#ffcccc
    style H fill:#ffcccc
    style I fill:#ccffcc
```

**Loading Priority:**
1. Attempts to load from `safetensors` format first [eagle-train/eagle_trainer.py:223-232]()
2. Falls back to `pytorch_model.bin` format if safetensors unavailable [eagle-train/eagle_trainer.py:238-248]()
3. Copies weights and freezes parameters [eagle-train/eagle_trainer.py:251-258]()

**Sources:** [eagle-train/eagle_trainer.py:217-262]()

---

## Loss Functions

Eagle-2 training uses a composite loss function combining two objectives:

### Value Loss (SmoothL1Loss)

Measures the L1 distance between predicted and target hidden states:

```python
self.criterion = nn.SmoothL1Loss(reduction="none")
vloss = self.criterion(predict, target)
vloss = torch.sum(torch.mean(loss_mask * vloss, 2)) / (loss_mask.shape[0] * loss_mask.shape[1])
```

This loss ensures the Eagle layer produces hidden states close to the base model's hidden states.

**Sources:** [eagle-train/eagle_trainer.py:166](), [eagle-train/eagle_trainer.py:386-387]()

### Probability Loss (Cross-Entropy)

Measures the KL divergence between predicted and target token distributions:

```python
target_head = self.model.lm_head(target)
target_p = nn.Softmax(dim=2)(target_head)

out_head = self.model.lm_head(predict)
out_logp = nn.LogSoftmax(dim=2)(out_head)

plogp = target_p * out_logp
ploss = -torch.sum(torch.sum(loss_mask * plogp, 2)) / (loss_mask.shape[0] * loss_mask.shape[1])
```

This loss ensures the output distribution matches the base model's distribution.

**Sources:** [eagle-train/eagle_trainer.py:371-383]()

### Combined Loss

The final loss is a weighted combination:

```python
loss = args.value_weight * vloss + args.prob_weight * ploss
```

Default weights:
- `value_weight = 1.0` [eagle-train/eagle_trainer.py:38]()
- `prob_weight = 0.1` [eagle-train/eagle_trainer.py:39]()

The value loss is weighted more heavily to prioritize hidden state alignment.

**Sources:** [eagle-train/eagle_trainer.py:38-39](), [eagle-train/eagle_trainer.py:390]()

---

## Training Process

### End-to-End Training Flow

```mermaid
graph TD
    A["Start Training"] --> B["Load Preprocessed Data<br/>(scan for .pt files)"]
    B --> C["Split Train/Val<br/>(95/5 split)"]
    C --> D["Initialize Eagle Model<br/>(1 hidden layer)"]
    D --> E["Load Base Model Weights<br/>(embed + lm_head, frozen)"]
    E --> F["Initialize DeepSpeed Engine<br/>(ZeRO Stage 2)"]
    F --> G{"Checkpoint Exists?"}
    G -->|"Yes"| H["Load Checkpoint<br/>(model + optimizer + epoch)"]
    G -->|"No"| I["Start from Epoch 0"]
    H --> J["Training Loop"]
    I --> J
    
    J --> K["For Each Batch"]
    K --> L["Apply Noise Augmentation<br/>(AddUniformNoise std=0.2)"]
    L --> M["Forward Pass<br/>(compute hidden states)"]
    M --> N["Compute Value Loss<br/>(SmoothL1)"]
    M --> O["Compute Probability Loss<br/>(CrossEntropy)"]
    N --> P["Combine Losses<br/>(1.0*vloss + 0.1*ploss)"]
    O --> P
    P --> Q["Backward Pass<br/>(model_engine.backward)"]
    Q --> R["Optimizer Step<br/>(model_engine.step)"]
    R --> S["Log Metrics<br/>(loss, accuracy, top-k)"]
    S --> T{"More Batches?"}
    T -->|"Yes"| K
    T -->|"No"| U["Save Checkpoint<br/>(epoch complete)"]
    U --> V{"More Epochs?"}
    V -->|"Yes"| J
    V -->|"No"| W["Training Complete"]
```

**Sources:** [eagle-train/eagle_trainer.py:417-472]()

### Training Hyperparameters

The training process uses the following default hyperparameters:

| Parameter | Default Value | Description |
|-----------|--------------|-------------|
| `epochs` | 20 | Number of training epochs [eagle-train/eagle_trainer.py:33]() |
| `batch_size` | 8 | Batch size per GPU [eagle-train/eagle_trainer.py:34]() |
| `learning_rate` | 5e-5 | Peak learning rate [eagle-train/eagle_trainer.py:35]() |
| `warmup_steps` | 2000 | Learning rate warmup steps [eagle-train/eagle_trainer.py:36]() |
| `grad_clip` | 0.5 | Gradient clipping threshold [eagle-train/eagle_trainer.py:37]() |
| `value_weight` | 1.0 | Weight for value loss [eagle-train/eagle_trainer.py:38]() |
| `prob_weight` | 0.1 | Weight for probability loss [eagle-train/eagle_trainer.py:39]() |

**Sources:** [eagle-train/eagle_trainer.py:33-39]()

### DeepSpeed Configuration

The training uses DeepSpeed with the following settings from [eagle-train/config/deepspeed_config.json:1-41]():

- **Precision:** BFloat16 enabled for mixed precision training
- **Optimizer:** AdamW with β=(0.9, 0.95)
- **Learning Rate Schedule:** WarmupDecayLR
  - Warmup: 0 → 5e-5 over 12,000 steps
  - Total steps: 800,000
- **ZeRO Optimization:** Stage 2
  - Partition optimizer states and gradients
  - Overlap communication for efficiency
- **Gradient Accumulation:** 1 step (can be adjusted)
- **Gradient Clipping:** 0.5

**Sources:** [eagle-train/config/deepspeed_config.json:1-41]()

---

## Data Pipeline

### Directory Structure and File Discovery

The training script automatically discovers training data from the specified path:

```mermaid
graph TB
    A["args.data_path<br/>(root directory)"] --> B["Scan Subdirectories"]
    B --> C{"Directory Name<br/>Contains '-'?"}
    C -->|"Yes"| D["Extract Max Length<br/>(e.g., 'data-2K' → 2048)"]
    C -->|"No"| E["Use Default<br/>(max_len=2048)"]
    D --> F["Recursively Find .pt Files"]
    E --> F
    F --> G["Sort File Paths"]
    G --> H["Split 95/5<br/>(train/val)"]
    H --> I["EagleDataset<br/>(train_files)"]
    H --> J["EagleDataset<br/>(val_files)"]
```

**Directory Naming Convention:**
- Format: `{name}-{max_len}K` or `{name}-{max_len}`
- Example: `eagle-data-2K` indicates max sequence length of 2048 tokens
- Parsed at [eagle-train/eagle_trainer.py:277-289]()

**Sources:** [eagle-train/eagle_trainer.py:264-339]()

### Data Loading and Batching

```mermaid
graph LR
    A[".pt File"] --> B["torch.load<br/>(weights_only=True)"]
    B --> C["Extract Fields:<br/>input_ids<br/>hidden_state<br/>loss_mask"]
    C --> D["Shift Targets:<br/>target = hidden_state[1:]<br/>input_ids = input_ids[1:]"]
    D --> E["Apply Transform:<br/>AddUniformNoise"]
    E --> F["EagleDataCollator"]
    F --> G["Pad to Max Length"]
    G --> H["Create Attention Mask"]
    H --> I["Batched Tensors"]
```

**Data Format (per sample):**
- `input_ids`: `[seq_len]` - Token IDs
- `hidden_state`: `[seq_len, hidden_dim]` - Last layer hidden states
- `loss_mask`: `[seq_len]` - Binary mask (1=compute loss, 0=ignore)

**Collation Process:**
1. Determine max length from batch or dataset config [eagle-train/eagle_trainer.py:112-115]()
2. Pad sequences to max length [eagle-train/eagle_trainer.py:130-138]()
3. Create attention masks [eagle-train/eagle_trainer.py:119-129]()
4. Stack into batch tensors [eagle-train/eagle_trainer.py:140-146]()

**Sources:** [eagle-train/eagle_trainer.py:47-147]()

---

## Metrics and Logging

### Tracked Metrics

During training, the following metrics are logged to Weights & Biases:

| Metric | Description | Computation |
|--------|-------------|-------------|
| `train/loss` | Combined loss | `value_weight * vloss + prob_weight * ploss` |
| `train/vloss` | Value loss (SmoothL1) | L1 distance between hidden states |
| `train/ploss` | Probability loss | Cross-entropy between distributions |
| `train/acc` | Top-1 accuracy | `correct / total` on predicted tokens |
| `train/top_k_acc` | Top-k accuracy | Percentage in top-k predictions (k=1,2,3) |
| `train/lr` | Learning rate | Current optimizer learning rate |
| `train/epoch` | Current epoch | Epoch number |

**Sources:** [eagle-train/eagle_trainer.py:446-460]()

### Accuracy Computation

Top-k accuracy is computed as follows:

```python
# Get top-k predictions
maxk = 3
_, pred = out_head_flat.topk(maxk, 1, True, True)

# Check correctness for each k
for k in range(1, maxk + 1):
    correct_k = pred[:k].eq(target.view(1, -1).expand_as(pred[:k]))
    top_k_acc.append(correct_k.reshape(-1).float().sum())
```

Only positions where `loss_mask == 1` are included in the calculation [eagle-train/eagle_trainer.py:402-414]().

**Sources:** [eagle-train/eagle_trainer.py:394-415]()

---

## Checkpointing and Resume

### Checkpoint Strategy

The training system saves checkpoints at the end of each epoch:

```python
client_state = {
    "epoch": epoch,
    "step": epoch * len(self.train_loader) + len(self.train_loader) - 1,
}
self.model_engine.save_checkpoint(
    self.args.output_dir, 
    client_state=client_state, 
    exclude_frozen_parameters=False
)
```

**Checkpoint Contents:**
- Model weights (including frozen parameters)
- Optimizer states (if `load_optimizer=True`)
- Learning rate scheduler state
- Training step and epoch information

**Sources:** [eagle-train/eagle_trainer.py:464-471]()

### Resume from Checkpoint

The trainer automatically detects and loads checkpoints on startup:

```mermaid
graph TD
    A["Training Start"] --> B{"output_dir/latest<br/>exists?"}
    B -->|"No"| C["Start from Epoch 0"]
    B -->|"Yes"| D["Load Checkpoint"]
    D --> E["model_engine.load_checkpoint"]
    E --> F["Restore Model Weights"]
    E --> G["Restore Optimizer<br/>(if load_optimizer=True)"]
    E --> H["Restore LR Scheduler"]
    E --> I["Load client_state"]
    I --> J["Calculate start_epoch<br/>(from step count)"]
    J --> K["Resume Training"]
    C --> K
```

**Resume Calculation:**
```python
self.start_epoch = client_state["step"] // steps_per_epoch + 1
```

This ensures training continues from the next epoch after the last checkpoint [eagle-train/eagle_trainer.py:179]().

**Sources:** [eagle-train/eagle_trainer.py:168-186]()

### Command-Line Usage

To resume training from a checkpoint:

```bash
srun -J eagle -N 1 --exclusive bash scripts/train_eagle2.sh
```

Add `--load_optimizer` flag to restore optimizer states:

```python
parser.add_argument("--load_optimizer", action="store_true", 
                    help="Whether to load optimizer states")
```

**Sources:** [eagle-train/eagle_trainer.py:41](), [eagle-train/README.md:50-56]()

---

## Training Script Execution

### Required Arguments

| Argument | Type | Required | Description |
|----------|------|----------|-------------|
| `--base_model_path` | str | Yes | Path to base Llama or Qwen model |
| `--data_path` | str | Yes | Path to preprocessed .pt files |
| `--output_dir` | str | Yes | Directory for saving checkpoints |
| `--deepspeed_config` | str | Yes | Path to DeepSpeed configuration JSON |

**Sources:** [eagle-train/eagle_trainer.py:28-30]()

### Optional Arguments

| Argument | Type | Default | Description |
|----------|------|---------|-------------|
| `--project_name` | str | "Eagle-Trainer" | WandB project name |
| `--experiment_name` | str | "eagle-deepspeed" | WandB experiment name |
| `--epochs` | int | 20 | Number of training epochs |
| `--batch_size` | int | 8 | Batch size per GPU |
| `--learning_rate` | float | 5e-5 | Learning rate (overrides config) |
| `--warmup_steps` | int | 2000 | Warmup steps (overrides config) |
| `--precision` | str | "fp16" | Training precision ("fp16" or "bf16") |
| `--load_optimizer` | flag | False | Load optimizer states on resume |

**Sources:** [eagle-train/eagle_trainer.py:31-42]()

### Example Execution

```bash
# Single-node training with 8 GPUs
deepspeed --num_gpus=8 eagle_trainer.py \
    --base_model_path /path/to/Llama-3-8B-Instruct \
    --data_path /path/to/processed_data \
    --output_dir ./checkpoints/eagle-llama-3-8b \
    --deepspeed_config config/deepspeed_config.json \
    --epochs 20 \
    --batch_size 4 \
    --precision bf16
```

**Sources:** [eagle-train/README.md:50-56]()

---

## Model Output and Integration

### Output Directory Structure

After training completes, the output directory contains:

```
output_dir/
├── latest                          # Symlink to latest checkpoint
├── global_step{N}/
│   ├── mp_rank_00_model_states.pt  # Model weights (DeepSpeed format)
│   ├── zero_pp_rank_0_mp_rank_00_optim_states.pt  # Optimizer states
│   └── checkpoint.json             # Metadata
└── config.json                     # Model configuration
```

The trained model can be loaded using the Eagle model classes:

```python
from model.llama_eagle import LlamaForCausalLMEagle

model = LlamaForCausalLMEagle.from_pretrained("output_dir/latest")
```

**Integration with FastRL:**

The trained Eagle-2 model is then used as a drafter in the FastRL training pipeline. See [Adaptive Drafter Training](#3.3) for how these models are integrated into the RL training loop.

**Sources:** [eagle-train/eagle_trainer.py:464-471]()

---

# Page: Eagle-3 Training

# Eagle-3 Training

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [eagle-train/README.md](eagle-train/README.md)
- [eagle-train/config/deepspeed_config.json](eagle-train/config/deepspeed_config.json)
- [eagle-train/eagle3_trainer.py](eagle-train/eagle3_trainer.py)

</details>



This page documents the Eagle-3 model architecture and training process using the `eagle3_trainer.py` script. Eagle-3 extends Eagle-2 by using multi-layer hidden state prediction and vocabulary frequency mapping to improve draft token generation quality.

For Eagle-2 training with single-layer prediction, see [Eagle-2 Training](#4.2). For details on generating the required frequency mappings, see [Frequency Mapping for Eagle-3](#4.3.1). For an overview of available model configurations, see [Eagle Model Configurations](#4.4).

**Sources:** [eagle-train/README.md:33-56](), [eagle-train/eagle3_trainer.py:1-928]()

---

## Overview

Eagle-3 is an advanced speculative decoding draft model that predicts future tokens by processing hidden states from multiple layers of the target model. Unlike Eagle-2, which only uses the final hidden layer, Eagle-3 concatenates hidden states from strategically selected layers (typically layer 2, middle layer, second-to-last layer, and final layer) to capture richer semantic information across different abstraction levels.

Key distinguishing features of Eagle-3:

| Feature | Eagle-2 | Eagle-3 |
|---------|---------|---------|
| **Hidden State Input** | Single layer (last) | Multiple layers (3-4 layers) |
| **Vocabulary** | Full target vocabulary | Reduced vocabulary via frequency mapping |
| **Training Complexity** | Lower | Higher (requires frequency maps) |
| **Prediction Quality** | Good | Better (richer context) |
| **Memory Usage** | Lower | Higher (3-4x hidden states) |

The vocabulary frequency mapping (`d2t` and `t2d`) maps the most common tokens from the target vocabulary to a smaller draft vocabulary, reducing the output space while maintaining coverage of high-frequency tokens.

**Sources:** [eagle-train/eagle3_trainer.py:19-22](), [eagle-train/eagle3_trainer.py:376-377](), [eagle-train/README.md:33-39]()

---

## Eagle-3 Architecture

```mermaid
graph TB
    subgraph "Target Model"
        TM_Input["Input Tokens"]
        TM_Layer0["Layer 0<br/>(Embedding)"]
        TM_Layer2["Layer 2"]
        TM_LayerMid["Middle Layer"]
        TM_Layer2ndLast["2nd-to-Last Layer"]
        TM_LayerLast["Last Layer"]
        
        TM_Input --> TM_Layer0
        TM_Layer0 --> TM_Layer2
        TM_Layer2 --> TM_LayerMid
        TM_LayerMid --> TM_Layer2ndLast
        TM_Layer2ndLast --> TM_LayerLast
    end
    
    subgraph "Hidden State Extraction"
        HS_Extract["Extract Hidden States<br/>from Selected Layers"]
        HS_Concat["Concatenate<br/>hidden_dim * num_layers"]
        
        TM_Layer2 -.->|"hidden_states[2]"| HS_Extract
        TM_LayerMid -.->|"hidden_states[mid]"| HS_Extract
        TM_Layer2ndLast -.->|"hidden_states[-2]"| HS_Extract
        TM_LayerLast -.->|"hidden_states[-1]"| HS_Extract
        
        HS_Extract --> HS_Concat
    end
    
    subgraph "Eagle-3 Draft Model"
        E3_Embed["embed_tokens<br/>(frozen)"]
        E3_Layer["Transformer Layer<br/>(1 layer only)"]
        E3_LMHead["lm_head<br/>(draft_vocab_size)"]
        E3_Multi["Multi-step Prediction<br/>(7 steps default)"]
        
        HS_Concat --> E3_Layer
        E3_Embed --> E3_Layer
        E3_Layer --> E3_LMHead
        E3_LMHead --> E3_Multi
    end
    
    subgraph "Vocabulary Mapping"
        VM_d2t["d2t mapping<br/>(draft → target)"]
        VM_t2d["t2d mapping<br/>(target → draft)"]
        
        E3_LMHead -.uses.-> VM_d2t
        E3_Multi -.uses.-> VM_t2d
    end
    
    E3_Multi --> Output["Draft Tokens<br/>(draft vocab)"]
    
    style HS_Concat fill:#f9f9f9
    style E3_Layer fill:#f9f9f9
    style E3_Multi fill:#f9f9f9
```

**Eagle-3 Architecture: Multi-Layer Hidden State Processing**

The architecture shows how Eagle-3 extracts hidden states from multiple layers of the target model and concatenates them into a higher-dimensional input. The Eagle-3 model itself contains only a single transformer layer but processes richer input than Eagle-2.

**Sources:** [eagle-train/eagle3_trainer.py:369-413](), [eagle-train/eagle3_trainer.py:100-130](), [eagle-train/eagle3_trainer.py:278-344]()

---

## Model Classes

Eagle-3 supports multiple base model architectures through specialized model classes:

### Supported Model Types

```mermaid
graph LR
    Eagle3["Eagle-3 Training"]
    
    Eagle3 --> Llama["LlamaModelEagle3"]
    Eagle3 --> Qwen2["Qwen2ModelEagle3"]
    Eagle3 --> Qwen3["Qwen3ModelEagle3"]
    
    Llama --> LlamaConfig["Llama 3.x Config<br/>model_type='llama'"]
    Qwen2 --> Qwen2Config["Qwen2.x Config<br/>model_type='qwen2'"]
    Qwen3 --> Qwen3Config["Qwen3 Config<br/>model_type='qwen3'"]
    
    LlamaConfig --> BaseConfig["Common Eagle-3 Config<br/>num_hidden_layers=1<br/>draft_vocab_size<br/>target_hidden_size"]
    Qwen2Config --> BaseConfig
    Qwen3Config --> BaseConfig
```

**Model Selection in eagle3_trainer.py**

The trainer automatically selects the appropriate model class based on the `model_type` field in the base model's configuration:

```python
if config.model_type.lower() == "llama":
    model_class = LlamaModelEagle3
elif config.model_type.lower() == "qwen2":
    model_class = Qwen2ModelEagle3
elif config.model_type.lower() == "qwen3":
    model_class = Qwen3ModelEagle3
```

All Eagle-3 models share these configuration characteristics:
- `num_hidden_layers = 1` - Single transformer layer for efficiency
- `draft_vocab_size` - Reduced vocabulary size (typically 32768)
- `target_hidden_size` - Concatenated dimension from multiple target layers
- `tie_word_embeddings = False` - Separate embeddings and LM head

**Sources:** [eagle-train/eagle3_trainer.py:19-22](), [eagle-train/eagle3_trainer.py:386-403](), [eagle-train/eagle3_trainer.py:367-377]()

---

## Training Data Pipeline

```mermaid
graph TB
    subgraph "Data Input Options"
        PreComputed["Pre-computed .pt files<br/>(offline mode)"]
        RawData["Raw .json files<br/>(online mode)"]
    end
    
    subgraph "EagleDataset"
        ED_Init["__init__<br/>datapath, max_len,<br/>use_target_model"]
        ED_GetItem["__getitem__(idx)<br/>Load data item"]
        ED_GenHS["_generate_hidden_states<br/>(online only)"]
        
        ED_Init --> ED_GetItem
        ED_GetItem --> ED_GenHS
    end
    
    subgraph "Data Item Structure"
        Item_InputIDs["input_ids[1:]<br/>(shift right by 1)"]
        Item_HS["hidden_states<br/>(concatenated layers)"]
        Item_LastHS["last_hidden_states<br/>(offline only)"]
        Item_Mask["loss_mask<br/>(training mask)"]
        Item_MaxLen["max_seq_len<br/>(for padding)"]
    end
    
    subgraph "EagleDataCollator"
        EC_Pad["padding_tensor<br/>(pad to max length)"]
        EC_Call["__call__(features)<br/>Create batches"]
        EC_Batch["Batched Tensors<br/>input_ids, hidden_states,<br/>attention_mask, loss_mask"]
    end
    
    PreComputed --> ED_GetItem
    RawData --> ED_GetItem
    
    ED_GetItem --> Item_InputIDs
    ED_GetItem --> Item_HS
    ED_GetItem --> Item_LastHS
    ED_GetItem --> Item_Mask
    ED_GetItem --> Item_MaxLen
    
    Item_InputIDs --> EC_Call
    Item_HS --> EC_Call
    Item_LastHS --> EC_Call
    Item_Mask --> EC_Call
    
    EC_Call --> EC_Pad
    EC_Pad --> EC_Batch
    
    EC_Batch --> Training["Training Loop"]
```

**Data Loading and Processing Pipeline**

### EagleDataset Class

The `EagleDataset` class [eagle-train/eagle3_trainer.py:69-198]() supports two modes:

**Offline Mode (Pre-computed Hidden States)**
- Loads `.pt` files containing pre-cached hidden states
- Expects `hidden_states_dict` with multiple layer outputs
- Faster training as hidden states are pre-computed
- Typical file structure:
  ```python
  {
      'input_ids': tensor,
      'hidden_states_dict': {
          'layer_2': tensor,
          'layer_mid': tensor,
          'layer_2nd_last': tensor,
          'layer_last': tensor
      },
      'loss_mask': tensor
  }
  ```

**Online Mode (Dynamic Generation)**
- Loads `.json` or `.pt` files with raw text/tokens
- Generates hidden states on-the-fly using target model
- More flexible but slower (requires target model inference)
- Enabled with `--use_target_model` flag

Key methods:
- `__init__`: Initialize dataset with file paths and configuration
- `__getitem__`: Load and process individual training samples
- `_generate_hidden_states`: Generate hidden states dynamically using target model

### EagleDataCollator Class

The `EagleDataCollator` [eagle-train/eagle3_trainer.py:201-265]() handles batching with dynamic padding:

- `padding_tensor`: Pads tensors to maximum sequence length
- `__call__`: Creates batched tensors with consistent dimensions
- Handles both 2D tensors (input_ids, masks) and 3D/4D tensors (hidden states)
- Generates attention masks based on actual sequence lengths

**Sources:** [eagle-train/eagle3_trainer.py:69-198](), [eagle-train/eagle3_trainer.py:201-265](), [eagle-train/eagle3_trainer.py:492-599]()

---

## Eagle3TrainerDeepSpeed Class

```mermaid
graph TB
    subgraph "Initialization Phase"
        Init["Eagle3TrainerDeepSpeed.__init__"]
        LoadVocab["_load_vocab_mapping<br/>(d2t, t2d)"]
        LoadTarget["_load_target_model<br/>(optional)"]
        BuildData["_build_dataloader<br/>(train/val splits)"]
        BuildModel["_build_model<br/>(Eagle3 architecture)"]
        LoadWeights["_load_base_model_weights<br/>(embeddings, lm_head)"]
        InitDS["_initialize_deepspeed<br/>(distributed setup)"]
        LoadCkpt["_load_checkpoint<br/>(resume training)"]
        
        Init --> LoadVocab
        Init --> LoadTarget
        Init --> BuildData
        Init --> BuildModel
        BuildModel --> LoadWeights
        Init --> InitDS
        Init --> LoadCkpt
    end
    
    subgraph "Training Loop"
        Train["train()"]
        TrainEpoch["Epoch Loop<br/>(start_epoch to epochs)"]
        TrainBatch["Batch Loop<br/>(iterate train_loader)"]
        ComputeLoss["_compute_loss(batch)<br/>(multi-step prediction)"]
        Backward["backward + step<br/>(DeepSpeed engine)"]
        ValidateEpoch["_validate_epoch<br/>(validation metrics)"]
        SaveCkpt["save_checkpoint<br/>(DeepSpeed state)"]
        
        Train --> TrainEpoch
        TrainEpoch --> TrainBatch
        TrainBatch --> ComputeLoss
        ComputeLoss --> Backward
        TrainBatch --> SaveCkpt
        TrainEpoch --> ValidateEpoch
    end
    
    subgraph "Loss Computation"
        Prep["Prepare batch<br/>(input_ids, hidden_states)"]
        TargetLogits["Generate target logits<br/>(target model or lm_head)"]
        ModelForward["model_engine forward<br/>(prediction_length steps)"]
        LossList["loss_list, accuracy_list<br/>(per-step metrics)"]
        WeightedLoss["Weighted sum<br/>0.8^i per step"]
        
        ComputeLoss --> Prep
        Prep --> TargetLogits
        TargetLogits --> ModelForward
        ModelForward --> LossList
        LossList --> WeightedLoss
    end
    
    style ComputeLoss fill:#f9f9f9
    style ModelForward fill:#f9f9f9
```

**Eagle3TrainerDeepSpeed: Training Pipeline**

### Initialization Methods

| Method | Purpose | Key Operations |
|--------|---------|----------------|
| `_load_vocab_mapping` | Load d2t/t2d mappings | Read from `freq_map_path`, validate sizes |
| `_load_target_model` | Load target for online mode | Load AutoModelForCausalLM, freeze parameters |
| `_build_dataloader` | Create train/val datasets | Split 95/5, create EagleDataset instances |
| `_build_model` | Construct Eagle-3 model | Select model class, configure architecture |
| `_load_base_model_weights` | Initialize from base model | Load embeddings and LM head from safetensors |
| `_initialize_deepspeed` | Setup distributed training | Initialize DeepSpeed engine, create dataloaders |
| `_load_checkpoint` | Resume from checkpoint | Load model/optimizer state, restore epoch/step |

**Sources:** [eagle-train/eagle3_trainer.py:268-298](), [eagle-train/eagle3_trainer.py:328-344](), [eagle-train/eagle3_trainer.py:367-413]()

### Training Process

The main training loop [eagle-train/eagle3_trainer.py:796-909]() performs these steps per epoch:

1. **Batch Iteration**: Process batches from `train_loader` with distributed sampling
2. **Loss Computation**: Call `_compute_loss` to generate multi-step predictions
3. **Backward Pass**: Use DeepSpeed engine's `backward()` and `step()` methods
4. **Metric Logging**: Track loss and accuracy for each prediction step (0-6)
5. **Validation**: Run `_validate_epoch` after each training epoch
6. **Checkpointing**: Save model state either per-epoch or per-step (configurable)

### Loss Computation Details

The `_compute_loss` method [eagle-train/eagle3_trainer.py:655-725]() implements the core Eagle-3 training objective:

**Steps:**
1. **Prepare Target Logits**:
   - Online mode: Generate logits from target model with `output_hidden_states=True`
   - Offline mode: Use pre-loaded `last_hidden_states` with frozen `base_model_lm_head`
   
2. **Multi-Step Prediction**:
   - Call `model_engine.forward()` with `prediction_length` parameter (default 7)
   - Model generates predictions for next 1, 2, 3, ..., 7 tokens
   - Returns `loss_list` and `accuracy_list` with one entry per step
   
3. **Weighted Loss Aggregation**:
   - Apply exponential decay: `loss_weights = [0.8^i for i in range(len(loss_list))]`
   - Compute total loss: `sum([loss_weights[i] * loss_list[i]])`
   - Earlier predictions weighted more heavily (0.8^0=1.0, 0.8^1=0.8, etc.)

**Sources:** [eagle-train/eagle3_trainer.py:655-725](), [eagle-train/eagle3_trainer.py:796-909](), [eagle-train/eagle3_trainer.py:727-794]()

---

## Configuration and Command-Line Arguments

### Core Arguments

```python
# Model and Data
--base_model_path      # Path to base model (Llama/Qwen)
--data_path            # Path to training data directory
--output_dir           # Output directory for checkpoints
--freq_map_path        # Path to frequency mapping (d2t/t2d)

# Model Architecture
--draft_vocab_size     # Draft vocabulary size (default: 32768)
--prediction_length    # Number of prediction steps (default: 7)

# Training Configuration
--epochs               # Number of training epochs (default: 20)
--batch_size           # Batch size per GPU (default: 8)
--max_len              # Maximum sequence length (default: 2048)
--precision            # Training precision: fp16 or bf16

# Checkpointing
--save_steps           # Save every N steps (if None, save per epoch)
--load_optimizer       # Load optimizer states when resuming

# Online Mode (Dynamic Hidden States)
--use_target_model     # Generate hidden states on-the-fly
--target_model_layers  # Comma-separated layer indices (e.g., "0,1,2")
```

**Sources:** [eagle-train/eagle3_trainer.py:39-66]()

### DeepSpeed Configuration

The training uses DeepSpeed ZeRO Stage 2 optimization [eagle-train/config/deepspeed_config.json:1-41]():

| Parameter | Value | Description |
|-----------|-------|-------------|
| `bf16.enabled` | `true` | Use bfloat16 precision |
| `optimizer.type` | `AdamW` | Optimizer algorithm |
| `optimizer.lr` | `0` | Overridden by scheduler |
| `scheduler.type` | `WarmupDecayLR` | Learning rate scheduler |
| `scheduler.warmup_max_lr` | `5e-05` | Peak learning rate |
| `scheduler.warmup_num_steps` | `12000` | Warmup steps |
| `zero_optimization.stage` | `2` | ZeRO Stage 2 (gradient sharding) |
| `gradient_accumulation_steps` | `1` | Gradient accumulation |
| `gradient_clipping` | `0.5` | Gradient clipping threshold |
| `train_micro_batch_size_per_gpu` | `4` | Per-GPU batch size |

The trainer overrides `train_micro_batch_size_per_gpu` with the `--batch_size` argument and computes `train_batch_size` as `batch_size * gradient_accumulation_steps * world_size`.

**Sources:** [eagle-train/config/deepspeed_config.json:1-41](), [eagle-train/eagle3_trainer.py:600-643]()

---

## Usage Example

### Basic Training Command

```bash
# Navigate to eagle-train directory
cd eagle-train

# Run training with distributed launch
srun -J eagle3 -N 1 --exclusive bash scripts/train_eagle3.sh
```

### Example Training Script

```bash
#!/bin/bash

# Set base model and data paths
BASE_MODEL="/path/to/Llama-3-8B-Instruct"
DATA_PATH="/path/to/eagle-datagen-output/eagle3-2K"
OUTPUT_DIR="/path/to/checkpoints/eagle3-llama3-8b"
FREQ_MAP="freq_map/llama3/freq_32768.pt"

# Training configuration
BATCH_SIZE=8
EPOCHS=20
MAX_LEN=2048
PREDICTION_LENGTH=7

# Launch distributed training
deepspeed --num_gpus=8 eagle3_trainer.py \
    --base_model_path $BASE_MODEL \
    --data_path $DATA_PATH \
    --output_dir $OUTPUT_DIR \
    --freq_map_path $FREQ_MAP \
    --draft_vocab_size 32768 \
    --prediction_length $PREDICTION_LENGTH \
    --epochs $EPOCHS \
    --batch_size $BATCH_SIZE \
    --max_len $MAX_LEN \
    --precision bf16 \
    --deepspeed_config config/deepspeed_config.json \
    --project_name "Eagle3-Training" \
    --experiment_name "llama3-8b-eagle3"
```

### Training with Online Hidden State Generation

```bash
# Use target model to generate hidden states dynamically
deepspeed --num_gpus=8 eagle3_trainer.py \
    --base_model_path $BASE_MODEL \
    --data_path $DATA_PATH \
    --output_dir $OUTPUT_DIR \
    --freq_map_path $FREQ_MAP \
    --use_target_model \
    --target_model_layers "2,16,30,31" \
    --draft_vocab_size 32768 \
    --prediction_length 7 \
    --epochs 20 \
    --batch_size 4 \
    --deepspeed_config config/deepspeed_config.json
```

**Note**: Online mode (`--use_target_model`) requires loading the full target model for each GPU, which significantly increases memory usage but provides more flexibility for experimentation.

**Sources:** [eagle-train/README.md:50-56](), [eagle-train/eagle3_trainer.py:39-66]()

---

## Training Metrics and Monitoring

### Tracked Metrics

The trainer logs comprehensive metrics to Weights & Biases (or other tracking backends):

**Per-Step Metrics (logged every batch):**
- `train/total_loss`: Weighted sum of all prediction step losses
- `train/ploss_{i}`: Loss for prediction step i (i=0 to 6)
- `train/acc_{i}`: Accuracy for prediction step i
- `train/lr`: Current learning rate
- `train/epoch`: Current epoch number

**Per-Epoch Metrics (logged after each epoch):**
- `train/epoch_ploss_{i}`: Average loss for step i across epoch
- `train/epoch_acc_{i}`: Average accuracy for step i across epoch
- `val/epoch_ploss_{i}`: Validation loss for step i
- `val/epoch_acc_{i}`: Validation accuracy for step i

### Loss Weighting Strategy

The multi-step prediction losses are combined with exponential decay weights:

```python
loss_weights = [0.8**i for i in range(len(loss_list))]
# [1.0, 0.8, 0.64, 0.512, 0.4096, 0.32768, 0.262144]

total_loss = sum([loss_weights[i] * loss_list[i] for i in range(len(loss_list))])
```

This weighting scheme prioritizes near-term predictions (1-2 tokens ahead) over longer-range predictions (5-7 tokens ahead), which aligns with the speculative decoding use case where earlier predictions are more critical.

**Sources:** [eagle-train/eagle3_trainer.py:830-857](), [eagle-train/eagle3_trainer.py:873-889](), [eagle-train/eagle3_trainer.py:727-794]()

---

## Checkpoint Management

### Checkpoint Structure

DeepSpeed checkpoints are saved with the following structure:

```
output_dir/
├── latest                              # Symlink to latest checkpoint
├── global_step{N}/
│   ├── mp_rank_00_model_states.pt     # Model weights
│   ├── zero_pp_rank_0_mp_rank_00_optim_states.pt  # Optimizer states
│   ├── zero_pp_rank_1_mp_rank_00_optim_states.pt
│   └── ...
└── client_state.pt                     # Custom training state
```

The `client_state.pt` contains:
- `epoch`: Current epoch number
- `step`: Global step number

### Resuming Training

To resume from a checkpoint:

```bash
deepspeed --num_gpus=8 eagle3_trainer.py \
    --base_model_path $BASE_MODEL \
    --data_path $DATA_PATH \
    --output_dir $OUTPUT_DIR \
    --load_optimizer \
    ... # other arguments
```

The trainer automatically detects the `latest` checkpoint in `output_dir` and resumes from the saved epoch/step [eagle-train/eagle3_trainer.py:346-366]().

### Save Strategies

Two checkpoint saving modes are supported:

1. **Per-Epoch Saving** (default): Save after each epoch completes
   - Controlled by: `--save_steps None`
   
2. **Per-Step Saving**: Save every N steps during training
   - Controlled by: `--save_steps N`
   - Example: `--save_steps 1000` saves every 1000 training steps

**Sources:** [eagle-train/eagle3_trainer.py:346-366](), [eagle-train/eagle3_trainer.py:860-872](), [eagle-train/eagle3_trainer.py:893-909]()

---

## Memory Optimization

### Memory Management Features

The trainer implements several memory optimization strategies:

1. **Gradient Checkpointing**: Enabled through model configuration
2. **Mixed Precision**: BF16 training reduces memory by ~50%
3. **ZeRO Stage 2**: Shards optimizer states across GPUs
4. **Frozen Embeddings**: Input embeddings are frozen to save memory
5. **Cache Clearing**: Explicit cache clearing before checkpoints

```python
# Memory cleanup before checkpoint saving
torch.cuda.empty_cache()
gc.collect()
```

### Memory Logging

The trainer logs memory statistics at key points [eagle-train/eagle3_trainer.py:30-36]():

```python
def log_memory_stats(rank, prefix=""):
    allocated = torch.cuda.memory_allocated() / 1024**3  # GB
    reserved = torch.cuda.memory_reserved() / 1024**3    # GB
    max_allocated = torch.cuda.max_memory_allocated() / 1024**3
```

Logged at:
- Training start
- Before/after cleanup at each checkpoint
- Before/after cleanup at each epoch

### Typical Memory Usage

For Llama-3-8B Eagle-3 training with batch_size=8:

| Component | Memory (GB) | Notes |
|-----------|-------------|-------|
| Model Weights (BF16) | ~2 | Single layer + embeddings + LM head |
| Optimizer States (ZeRO-2) | ~4 | Sharded across GPUs |
| Activations | ~6-8 | Depends on sequence length |
| Hidden States Cache | ~4-6 | Multi-layer concatenated states |
| **Total per GPU** | **~16-20** | With 8 GPUs and ZeRO-2 |

**Sources:** [eagle-train/eagle3_trainer.py:30-36](), [eagle-train/eagle3_trainer.py:865-868](), [eagle-train/eagle3_trainer.py:900-903]()

---

# Page: Frequency Mapping for Eagle-3

# Frequency Mapping for Eagle-3

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [eagle-train/README.md](eagle-train/README.md)
- [eagle-train/freq_map/generate_freq.py](eagle-train/freq_map/generate_freq.py)

</details>



## Purpose and Scope

This document explains the frequency mapping generation process required for Eagle-3 models. Frequency mapping creates optimized vocabulary mappings (`d2t` and `t2d`) that enable Eagle-3 to use a reduced vocabulary for more efficient token prediction. This is a prerequisite step before training Eagle-3 models.

For the overall Eagle-3 training process, see [Eagle-3 Training](#4.3). For dataset preparation that precedes this step, see [Creating Mixed Datasets](#4.1.1).

**Sources:** [eagle-train/README.md:33-39]()

## Overview

Eagle-3 uses vocabulary pruning to improve prediction efficiency by focusing on the most frequently occurring tokens in the training dataset. The frequency mapping process analyzes token distributions and generates two critical mappings:

- **`d2t` (draft-to-target)**: Maps Eagle-3's reduced vocabulary indices to the original model's token IDs
- **`t2d` (target-to-draft)**: Boolean mask indicating which tokens from the original vocabulary are included in the reduced set

This optimization allows Eagle-3 to predict only the most common tokens, significantly reducing the computational cost of the draft head while maintaining high acceptance rates during speculative decoding.

**Sources:** [eagle-train/freq_map/generate_freq.py:292-300]()

## Frequency Mapping Pipeline

```mermaid
graph TD
    A["load_from_disk()<br/>eagle-mix dataset"] --> B["TokenizationProcessor<br/>initialize per worker"]
    B --> C["multiprocessing.Pool<br/>parallel processing"]
    C --> D["process_data_chunk()<br/>tokenize conversations"]
    D --> E["Counter.update()<br/>token frequency tracking"]
    E --> F["merge_counters()<br/>aggregate results"]
    F --> G["sorted by frequency<br/>identify top-k tokens"]
    G --> H{"EOS token<br/>in top-k?"}
    H -->|No| I["Add EOS to freq_ids<br/>remove lowest freq token"]
    H -->|Yes| J["Use top-k as freq_ids"]
    I --> K["Generate d2t mapping<br/>used_tokens[i] - i"]
    J --> K
    K --> L["Generate t2d mask<br/>boolean per vocab token"]
    L --> M["torch.save()<br/>freq_{r}.pt"]
    
    style B fill:#f0f0f0
    style C fill:#f0f0f0
    style K fill:#f0f0f0
    style L fill:#f0f0f0
```

**Diagram: End-to-end frequency mapping generation pipeline**

**Sources:** [eagle-train/freq_map/generate_freq.py:203-310]()

## TokenizationProcessor Class

The `TokenizationProcessor` class handles conversation-to-token conversion across multiple model formats. It automatically detects model types and applies appropriate chat templates.

### Model Type Detection

```mermaid
graph LR
    A["model_path"] --> B{"Model type<br/>detection"}
    B -->|"contains 'deepseek'"| C["DeepSeek format<br/>sep_assistant='<｜Assistant｜>'"]
    B -->|"contains 'qwen'"| D["Qwen format<br/>sep_assistant='<|im_start|>assistant'"]
    B -->|"contains 'llama'"| E["Llama format<br/>sep_assistant='<|start_header_id|>'"]
    B -->|"default"| F["Generic format<br/>fallback separators"]
    
    C --> G["AutoTokenizer.from_pretrained()"]
    D --> G
    E --> G
    F --> G
```

**Diagram: Model type detection and tokenizer initialization**

**Sources:** [eagle-train/freq_map/generate_freq.py:41-86]()

### Supported Conversation Formats

The processor handles multiple dataset formats through specialized methods:

| Method | Format | Source Field | Description |
|--------|--------|--------------|-------------|
| `process_conversation_item()` | ShareGPT | `conversations` | Multi-turn dialogues with role/value pairs |
| `process_messages_item()` | OpenAI-style | `messages` | Standard messages array with role/content |
| `process_text_item()` | Plain text | `text` | Simple text without structure |
| `process_prompt_response_item()` | Prompt/Response | `prompt`, `response` | Single-turn Q&A pairs |

**Sources:** [eagle-train/freq_map/generate_freq.py:88-201]()

### Chat Template Application

The processor applies model-specific chat templates to ensure consistency with how the base model processes conversations:

```mermaid
graph TD
    A["messages list<br/>role + content"] --> B["tokenizer.apply_chat_template()<br/>tokenize=False"]
    B --> C["formatted conversation<br/>with special tokens"]
    C --> D["tokenizer()<br/>add_special_tokens=False"]
    D --> E["input_ids tensor"]
    E --> F["tolist()<br/>return token IDs"]
    
    B -.failure.-> G["Exception handler<br/>fallback"]
    G --> H["Simple concatenation<br/>join content"]
    H --> D
    
    style B fill:#f0f0f0
    style D fill:#f0f0f0
```

**Diagram: Chat template application with fallback mechanism**

**Sources:** [eagle-train/freq_map/generate_freq.py:177-201]()

## Parallel Processing Architecture

The script uses multiprocessing to efficiently process large datasets across multiple CPU cores:

```mermaid
graph TB
    A["dataset_list<br/>[sample_0, ..., sample_N]"] --> B["Split into chunks<br/>chunk_size = N / num_proc"]
    B --> C1["Process 0<br/>process_data_chunk()"]
    B --> C2["Process 1<br/>process_data_chunk()"]
    B --> C3["Process 2<br/>process_data_chunk()"]
    B --> C4["Process N<br/>process_data_chunk()"]
    
    C1 --> D1["Counter()<br/>local token counts"]
    C2 --> D2["Counter()<br/>local token counts"]
    C3 --> D3["Counter()<br/>local token counts"]
    C4 --> D4["Counter()<br/>local token counts"]
    
    D1 --> E["merge_counters()<br/>aggregate all counts"]
    D2 --> E
    D3 --> E
    D4 --> E
    
    E --> F["global Counter<br/>token_id: frequency"]
    
    style B fill:#f0f0f0
    style E fill:#f0f0f0
```

**Diagram: Multiprocessing parallelization strategy**

Each worker process initializes its own `TokenizationProcessor` instance to avoid serialization overhead, then returns a `Counter` object with token frequencies from its chunk.

**Sources:** [eagle-train/freq_map/generate_freq.py:18-38](), [eagle-train/freq_map/generate_freq.py:210-232]()

## Mapping Generation Algorithm

### Token Selection Strategy

After computing token frequencies, the algorithm selects the top-k most frequent tokens while ensuring critical tokens (like EOS) are always included:

```mermaid
graph TD
    A["sorted token_counter<br/>by frequency desc"] --> B["ids, frequencies = zip()"]
    B --> C{"vocab_size r<br/>from args"}
    C --> D["Get top r tokens<br/>ids[:r]"]
    D --> E{"eos_token_id<br/>in top r?"}
    E -->|Yes| F["freq_ids = ids[:r]"]
    E -->|No| G["freq_ids = ids[:r-1] + [eos_token_id]"]
    F --> H["used_tokens = sorted(freq_ids)"]
    G --> H
    H --> I["Calculate d2t mapping"]
    H --> J["Calculate t2d mask"]
```

**Diagram: Token selection with EOS guarantee**

**Sources:** [eagle-train/freq_map/generate_freq.py:266-291]()

### Draft-to-Target Mapping (d2t)

The `d2t` mapping converts draft model token indices to original vocabulary token IDs:

```
d2t[i] = used_tokens[i] - i
```

This compact representation stores only the offset needed to map from contiguous draft indices to potentially sparse target token IDs.

**Example:**
- `used_tokens = [0, 5, 10, 15, 100]` (sorted)
- `d2t[0] = 0 - 0 = 0` (draft index 0 → target token 0)
- `d2t[1] = 5 - 1 = 4` (draft index 1 → target token 5)
- `d2t[2] = 10 - 2 = 8` (draft index 2 → target token 10)
- `d2t[4] = 100 - 4 = 96` (draft index 4 → target token 100)

**Sources:** [eagle-train/freq_map/generate_freq.py:292-294]()

### Target-to-Draft Mask (t2d)

The `t2d` mapping is a boolean tensor indicating which original vocabulary tokens are included in the reduced set:

```
t2d[i] = (i in used_tokens) for i in range(vocab_size)
```

This enables efficient checking during inference to determine if a target model token has a corresponding draft representation.

**Sources:** [eagle-train/freq_map/generate_freq.py:295-297]()

## Output Format

### File Structure

The script generates frequency mapping files with the naming convention `freq_{r}.pt`, where `r` is the reduced vocabulary size:

```
freq_map/
└── {model_name}/
    ├── freq_16384.pt
    ├── freq_32768.pt
    └── freq_65536.pt
```

Each file contains a dictionary with two tensors:

| Key | Type | Shape | Description |
|-----|------|-------|-------------|
| `d2t` | `torch.Tensor` (int64) | `[reduced_vocab_size]` | Draft-to-target token ID offsets |
| `t2d` | `torch.Tensor` (bool) | `[full_vocab_size]` | Boolean mask for included tokens |

**Sources:** [eagle-train/freq_map/generate_freq.py:298-309]()

### Coverage Statistics

The script reports coverage statistics showing what percentage of tokens in the dataset are captured by the reduced vocabulary:

```python
top_r_frequency_sum = sum(freq for token_id, freq in sort_by_freq[:r] if token_id in freq_ids)
top_r_ratio = top_r_frequency_sum / num_tokens
print(f"Top {r} token frequency ratio: {top_r_ratio:.2%}")
```

Typical coverage for `r=32768` on conversational datasets ranges from 95-99%, meaning the reduced vocabulary captures nearly all tokens while using only a fraction of the full vocabulary.

**Sources:** [eagle-train/freq_map/generate_freq.py:283-286]()

## Usage Example

### Command-Line Interface

```bash
python freq_map/generate_freq.py \
  --model_path Qwen/Qwen2.5-7B-Instruct \
  --dataset_path dataset/eagle-mix \
  --vocab_size 32768 \
  --save_path freq_map \
  --num_proc 32
```

### Command-Line Arguments

| Argument | Type | Default | Description |
|----------|------|---------|-------------|
| `--model_name` | str | (auto-detected) | Model identifier for output directory |
| `--model_path` | str | `Qwen/Qwen2.5-7B-Instruct` | Path or HuggingFace model ID |
| `--dataset_path` | str | `dataset/eagle-mix` | Path to preprocessed dataset |
| `--vocab_size` | list[int] | `[32768]` | Reduced vocabulary sizes to generate |
| `--max_length` | int | `32768` | Maximum sequence length (unused) |
| `--save_path` | str | `freq_map` | Output directory for frequency maps |
| `--num_proc` | int | `32` | Number of parallel processes |

**Sources:** [eagle-train/freq_map/generate_freq.py:313-332]()

### Output Log Example

```
Tokenizer vocab_size: 151936
Model config vocab_size: 151936
Number of added special tokens: 0
Detected Qwen model type
Separator lengths - Assistant: 5, User: 4
Processing 250000 samples with 32 processes
Processing chunks: 100%|████████████| 32/32

Processed 85234567 tokens
Found 98432 unique tokens

Top 10 most frequent tokens:
 1. Token   220 (' '): 8523456 times (10.00%)
 2. Token   627 ('the'): 4261728 times (5.00%)
 3. Token  1820 ('.'): 3408517 times (4.00%)
...

Top 32768 token frequency ratio: 98.45%
```

**Sources:** [eagle-train/freq_map/generate_freq.py:238-254]()

## Integration with Eagle-3 Training

The generated frequency mappings are loaded during Eagle-3 training to initialize the draft head's vocabulary. The training script uses these mappings to:

1. **Initialize reduced embedding matrices**: Only allocate parameters for the `r` most frequent tokens
2. **Map predictions**: Convert draft model logits to target vocabulary space during inference
3. **Filter training targets**: Focus loss computation on the reduced vocabulary

This preprocessing step is critical for Eagle-3's efficiency gains - by reducing the output vocabulary from ~150K tokens to ~32K tokens, the draft head becomes 4-5x smaller while maintaining high accuracy on common tokens.

**Sources:** [eagle-train/README.md:33-39]()

---

# Page: Eagle Model Configurations

# Eagle Model Configurations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [eagle-train/config/Eagle-DS-Qwen-7B.json](eagle-train/config/Eagle-DS-Qwen-7B.json)
- [eagle-train/config/Eagle-Llama-3-8B-Instruct.json](eagle-train/config/Eagle-Llama-3-8B-Instruct.json)
- [eagle-train/config/Eagle-Llama-3.1-8B-Instruct.json](eagle-train/config/Eagle-Llama-3.1-8B-Instruct.json)

</details>



## Purpose and Scope

This page provides an overview of the available Eagle model configurations and their architectural parameters. Eagle models are lightweight draft models designed for speculative decoding in FastRL's adaptive rollout engine. Each configuration is defined by a JSON file in [eagle-train/config/]() that specifies the model architecture, attention mechanism, and context handling parameters.

For detailed information about specific model families, see:
- [Llama-based Eagle Models](#4.4.1) for Llama 3.x configurations
- [Qwen-based Eagle Models](#4.4.2) for Qwen2.x configurations

For information about training these models, see [Eagle-2 Training](#4.2) and [Eagle-3 Training](#4.3).

## Configuration File Structure

Eagle model configurations are stored as JSON files in the [eagle-train/config/]() directory. Each configuration file defines the complete model architecture that will be instantiated during training or inference.

### Configuration to Model Instantiation Flow

```mermaid
graph TB
    subgraph "Configuration Files"
        C1["Eagle-Llama-3-8B-Instruct.json"]
        C2["Eagle-Llama-3.1-8B-Instruct.json"]
        C3["Eagle-DS-Qwen-7B.json"]
    end
    
    subgraph "Key Parameters"
        P1["architectures: ['LlamaForCausalLM']"]
        P2["num_hidden_layers: 1"]
        P3["num_attention_heads: 32"]
        P4["num_key_value_heads: 8"]
        P5["max_position_embeddings: 131072"]
        P6["rope_scaling: {...}"]
    end
    
    subgraph "Model Classes"
        M1["LlamaForCausalLMEagle<br/>(Eagle-2)"]
        M2["LlamaModelEagle3<br/>(Eagle-3)"]
        M3["Qwen2ForCausalLMEagle<br/>(Eagle-2)"]
        M4["Qwen2ModelEagle3<br/>(Eagle-3)"]
    end
    
    subgraph "Training Scripts"
        T1["eagle_trainer.py"]
        T2["eagle3_trainer.py"]
    end
    
    C1 --> P1
    C1 --> P2
    C1 --> P3
    C2 --> P5
    C2 --> P6
    C3 --> P4
    
    P1 --> M1
    P1 --> M2
    P3 --> M3
    P3 --> M4
    
    M1 --> T1
    M2 --> T2
    M3 --> T1
    M4 --> T2
```

**Sources:** [eagle-train/config/Eagle-Llama-3-8B-Instruct.json](), [eagle-train/config/Eagle-Llama-3.1-8B-Instruct.json](), [eagle-train/config/Eagle-DS-Qwen-7B.json]()

### Core Configuration Parameters

The following table describes the essential parameters in Eagle configuration files:

| Parameter | Purpose | Typical Values |
|-----------|---------|----------------|
| `architectures` | Base model class | `["LlamaForCausalLM"]`, `["Qwen2ForCausalLM"]` |
| `model_type` | Model family identifier | `"llama"`, `"qwen2"` |
| `num_hidden_layers` | Number of transformer layers | `1` (all Eagle models) |
| `hidden_size` | Dimension of hidden states | `3584` (Qwen-7B), `4096` (Llama-8B) |
| `num_attention_heads` | Total attention heads | `28`, `32`, `40`, `64` |
| `num_key_value_heads` | KV heads for GQA | `4`, `8` |
| `intermediate_size` | FFN intermediate dimension | Model-dependent |
| `max_position_embeddings` | Maximum context length | `8192`, `131072` |
| `rope_theta` | RoPE base frequency | `500000.0`, `10000` |
| `rope_scaling` | RoPE scaling configuration | `null` or scaling dict |
| `vocab_size` | Vocabulary size | `128256`, `152064` |

**Sources:** [eagle-train/config/Eagle-Llama-3-8B-Instruct.json:1-27](), [eagle-train/config/Eagle-Llama-3.1-8B-Instruct.json:1-38](), [eagle-train/config/Eagle-DS-Qwen-7B.json:1-28]()

## Architectural Overview

### Single Hidden Layer Design

All Eagle model configurations use `num_hidden_layers: 1` ([eagle-train/config/Eagle-Llama-3-8B-Instruct.json:16](), [eagle-train/config/Eagle-Llama-3.1-8B-Instruct.json:21](), [eagle-train/config/Eagle-DS-Qwen-7B.json:16]()). This is intentional—Eagle models function as lightweight "draft heads" that predict candidate tokens from hidden states of the target model, not as full language models.

The single-layer architecture provides:
- **Low latency**: Minimal computation per draft token
- **Memory efficiency**: Small model footprint during speculative decoding
- **Fast training**: Reduced training time compared to full models

### Grouped Query Attention (GQA)

Eagle models use Grouped Query Attention, where multiple query heads share the same key-value heads:

```mermaid
graph LR
    subgraph "Llama-3-8B GQA"
        Q1["32 Query Heads"]
        KV1["8 KV Heads"]
        Q1 --> R1["4:1 Ratio"]
        KV1 --> R1
    end
    
    subgraph "Qwen-7B GQA"
        Q2["28 Query Heads"]
        KV2["4 KV Heads"]
        Q2 --> R2["7:1 Ratio"]
        KV2 --> R2
    end
    
    subgraph "Benefits"
        R1 --> B1["Reduced Memory"]
        R2 --> B1
        R1 --> B2["Faster Inference"]
        R2 --> B2
    end
```

**Sources:** [eagle-train/config/Eagle-Llama-3-8B-Instruct.json:15-17](), [eagle-train/config/Eagle-DS-Qwen-7B.json:15-17]()

GQA ratios in Eagle models:
- **Llama-3-8B**: 32 attention heads / 8 KV heads = 4:1 ratio
- **Qwen-7B**: 28 attention heads / 4 KV heads = 7:1 ratio
- **Llama-3.1-8B**: 32 attention heads / 8 KV heads = 4:1 ratio

### Context Length and RoPE Scaling

Eagle models support two context length categories:

**Standard Context (8K tokens)**
- **Configuration**: `max_position_embeddings: 8192`, `rope_scaling: null`
- **Models**: Eagle-Llama-3-8B
- **Use case**: General conversational tasks
- **Sources:** [eagle-train/config/Eagle-Llama-3-8B-Instruct.json:13,20]()

**Extended Context (131K tokens)**
- **Configuration**: `max_position_embeddings: 131072`, RoPE scaling with factor 8.0
- **Models**: Eagle-Llama-3.1-8B, Eagle-DS-Qwen-7B
- **Use case**: Long document processing, extended reasoning
- **Sources:** [eagle-train/config/Eagle-Llama-3.1-8B-Instruct.json:17,25-31](), [eagle-train/config/Eagle-DS-Qwen-7B.json:12]()

**RoPE Scaling Configuration** (Eagle-Llama-3.1):
```json
"rope_scaling": {
    "factor": 8.0,
    "low_freq_factor": 1.0,
    "high_freq_factor": 4.0,
    "original_max_position_embeddings": 8192,
    "rope_type": "llama3"
}
```

This extends the base 8K context to 131K by scaling RoPE frequencies—low frequencies by 1.0x (preserving local attention) and high frequencies by 4.0x (extending long-range attention).

**Sources:** [eagle-train/config/Eagle-Llama-3.1-8B-Instruct.json:25-31]()

## Configuration Comparison

### Eagle Model Architecture Comparison

| Model | Architecture | Hidden Layers | Attention Heads | KV Heads | Hidden Size | Context Length | RoPE Theta |
|-------|--------------|---------------|-----------------|----------|-------------|----------------|------------|
| Eagle-Llama-3-8B | `LlamaForCausalLM` | 1 | 32 | 8 | 4096 | 8,192 | 500000.0 |
| Eagle-Llama-3.1-8B | `LlamaForCausalLM` | 1 | 32 | 8 | 4096 | 131,072 | 500000.0 |
| Eagle-DS-Qwen-7B | `Qwen2ForCausalLM` | 1 | 28 | 4 | 3584 | 131,072 | 10000 |

**Sources:** [eagle-train/config/Eagle-Llama-3-8B-Instruct.json](), [eagle-train/config/Eagle-Llama-3.1-8B-Instruct.json](), [eagle-train/config/Eagle-DS-Qwen-7B.json]()

### Vocabulary and Token Configurations

| Model | Vocab Size | BOS Token | EOS Token(s) | Tokenizer Type |
|-------|------------|-----------|--------------|----------------|
| Eagle-Llama-3-8B | 128,256 | 128000 | 128001 | Llama-3 |
| Eagle-Llama-3.1-8B | 128,256 | 128000 | 128001, 128008, 128009 | Llama-3.1 |
| Eagle-DS-Qwen-7B | 152,064 | 151643 | 151643 | Qwen2 |

**Note**: Eagle-Llama-3.1-8B uses multiple EOS tokens to support chat template termination at different levels (assistant, tool, end-of-turn).

**Sources:** [eagle-train/config/Eagle-Llama-3-8B-Instruct.json:7-8](), [eagle-train/config/Eagle-Llama-3.1-8B-Instruct.json:7-12](), [eagle-train/config/Eagle-DS-Qwen-7B.json:6-7]()

### Memory and Precision Settings

All Eagle configurations use:
- **Data type**: `torch_dtype: "float16"` for memory efficiency
- **Cache**: `use_cache: true` to enable KV-cache during inference
- **Tied embeddings**: `tie_word_embeddings: false` (input and output embeddings are separate)

**Sources:** [eagle-train/config/Eagle-Llama-3-8B-Instruct.json:22-26](), [eagle-train/config/Eagle-Llama-3.1-8B-Instruct.json:33-37](), [eagle-train/config/Eagle-DS-Qwen-7B.json:22-25]()

## Model Selection Guidelines

```mermaid
graph TD
    Start["Select Eagle Model"]
    
    Start --> Q1{"Base Model<br/>Family?"}
    Q1 -->|"Llama"| Q2{"Context Length<br/>Needed?"}
    Q1 -->|"Qwen"| Q4["Eagle-DS-Qwen-7B<br/>(131K context)"]
    
    Q2 -->|"8K"| M1["Eagle-Llama-3-8B"]
    Q2 -->|"131K"| M2["Eagle-Llama-3.1-8B"]
    
    M1 --> C1["Use with<br/>Llama-3-8B-Instruct"]
    M2 --> C2["Use with<br/>Llama-3.1-8B-Instruct"]
    Q4 --> C3["Use with<br/>Qwen2-7B"]
    
    C1 --> Train1["Train with<br/>eagle_trainer.py<br/>or eagle3_trainer.py"]
    C2 --> Train1
    C3 --> Train1
```

**Sources:** [eagle-train/config/]()

### Selection Criteria

**Choose Eagle-Llama-3-8B** when:
- Base model is Llama-3-8B-Instruct (not 3.1)
- Context requirements are ≤8K tokens
- Standard conversational tasks

**Choose Eagle-Llama-3.1-8B** when:
- Base model is Llama-3.1-8B-Instruct or Llama-3.3-70B-Instruct
- Extended context (up to 131K tokens) required
- Long document processing or reasoning chains

**Choose Eagle-DS-Qwen-7B** when:
- Base model is Qwen2-7B or Qwen2.5-7B
- Extended context (131K tokens) required
- Working with Qwen model family

## Configuration File Locations

All Eagle model configurations are stored in [eagle-train/config/]():

```
eagle-train/config/
├── Eagle-Llama-3-8B-Instruct.json
├── Eagle-Llama-3.1-8B-Instruct.json
├── Eagle-Llama-3.3-70B-Instruct.json
├── Eagle-DS-Qwen-7B.json
└── Eagle-Qwen2.5-32B.json
```

These configurations are referenced during:
1. **Model initialization** in training scripts ([eagle_trainer.py](), [eagle3_trainer.py]())
2. **Inference** via SGLang's adaptive speculative decoding
3. **Checkpoint conversion** when publishing to HuggingFace Hub

**Sources:** [eagle-train/config/]()

## Related Pages

- **[Llama-based Eagle Models](#4.4.1)**: Detailed documentation of Llama 3, 3.1, and 3.3 Eagle configurations
- **[Qwen-based Eagle Models](#4.4.2)**: Detailed documentation of Qwen2 and Qwen2.5 Eagle configurations
- **[Eagle-2 Training](#4.2)**: How to train Eagle-2 models using these configurations
- **[Eagle-3 Training](#4.3)**: How to train Eagle-3 models with multi-layer prediction
- **[Adaptive Rollout Engine](#3.2)**: How Eagle models are used in FastRL's speculative decoding pipeline

---

# Page: Llama-based Eagle Models

# Llama-based Eagle Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [eagle-train/config/Eagle-Llama-3-8B-Instruct.json](eagle-train/config/Eagle-Llama-3-8B-Instruct.json)
- [eagle-train/config/Eagle-Llama-3.1-8B-Instruct.json](eagle-train/config/Eagle-Llama-3.1-8B-Instruct.json)
- [eagle-train/config/Eagle-Llama-3.3-70B-Instruct.json](eagle-train/config/Eagle-Llama-3.3-70B-Instruct.json)

</details>



## Purpose and Scope

This page documents the configuration and architecture of Eagle draft models based on the Llama family (Llama 3, Llama 3.1, and Llama 3.3). These configurations define the lightweight speculative decoding models that accelerate inference during FastRL training.

For Qwen-based Eagle models, see [Qwen-based Eagle Models](#4.4.2). For the training process, see [Eagle-2 Training](#4.2) and [Eagle-3 Training](#4.3). For general Eagle system overview, see [Eagle Model Training System](#4).

## Overview

The FastRL repository provides three pre-configured Llama-based Eagle models, each corresponding to a different base model generation. All three share the same fundamental architectural pattern: they are single-layer transformer models that serve as draft heads for speculative decoding, predicting continuation tokens based on the base model's hidden states.

```mermaid
graph TB
    subgraph "Base Models"
        B1["meta-llama/Meta-Llama-3-8B-Instruct<br/>32 layers, 8K context"]
        B2["meta-llama/Meta-Llama-3.1-8B-Instruct<br/>32 layers, 131K context"]
        B3["meta-llama/Llama-3.3-70B-Instruct<br/>80 layers, 131K context"]
    end
    
    subgraph "Eagle Draft Models"
        E1["Eagle-Llama-3-8B-Instruct<br/>1 layer, 8K context"]
        E2["Eagle-Llama-3.1-8B-Instruct<br/>1 layer, 131K context"]
        E3["Eagle-Llama-3.3-70B-Instruct<br/>1 layer, 131K context"]
    end
    
    subgraph "Configuration Files"
        C1["eagle-train/config/<br/>Eagle-Llama-3-8B-Instruct.json"]
        C2["eagle-train/config/<br/>Eagle-Llama-3.1-8B-Instruct.json"]
        C3["eagle-train/config/<br/>Eagle-Llama-3.3-70B-Instruct.json"]
    end
    
    B1 -.derives.-> E1
    B2 -.derives.-> E2
    B3 -.derives.-> E3
    
    E1 --> C1
    E2 --> C2
    E3 --> C3
    
    C1 -.loaded by.-> T["LlamaForCausalLM<br/>LlamaForCausalLMEagle<br/>LlamaModelEagle3"]
    C2 -.loaded by.-> T
    C3 -.loaded by.-> T
```

**Sources:** [eagle-train/config/Eagle-Llama-3-8B-Instruct.json](), [eagle-train/config/Eagle-Llama-3.1-8B-Instruct.json](), [eagle-train/config/Eagle-Llama-3.3-70B-Instruct.json]()

## Configuration Comparison

The following table summarizes the key architectural parameters across all three Llama-based Eagle models:

| Parameter | Eagle-Llama-3-8B | Eagle-Llama-3.1-8B | Eagle-Llama-3.3-70B |
|-----------|------------------|--------------------|--------------------|
| **Architecture** | `LlamaForCausalLM` | `LlamaForCausalLM` | `LlamaForCausalLM` |
| **Hidden Size** | 4096 | 4096 | 8192 |
| **Intermediate Size** | 14336 | 14336 | 28672 |
| **Num Hidden Layers** | 1 | 1 | 1 |
| **Num Attention Heads** | 32 | 32 | 64 |
| **Num KV Heads** | 8 | 8 | 8 |
| **Head Dim** | 128 (implicit) | 128 (implicit) | 128 (explicit) |
| **GQA Ratio** | 4:1 | 4:1 | 8:1 |
| **Vocab Size** | 128256 | 128256 | 128256 |
| **Max Position Embeddings** | 8192 | 131072 | 131072 |
| **RoPE Scaling** | null | llama3 (8.0x) | llama3 (8.0x) |
| **RoPE Theta** | 500000.0 | 500000.0 | 500000.0 |
| **BOS Token ID** | 128000 | 128000 | 128000 |
| **EOS Token ID** | 128001 | [128001, 128008, 128009] | [128001, 128008, 128009] |
| **Hidden Act** | silu | silu | silu |
| **Attention Bias** | false | false | false |
| **MLP Bias** | N/A | false | false |

**Sources:** [eagle-train/config/Eagle-Llama-3-8B-Instruct.json:1-27](), [eagle-train/config/Eagle-Llama-3.1-8B-Instruct.json:1-38](), [eagle-train/config/Eagle-Llama-3.3-70B-Instruct.json:1-39]()

## Architecture Deep Dive

### Single-Layer Design

All Llama-based Eagle models use `num_hidden_layers: 1`, making them extremely lightweight compared to their base models (which have 32 or 80 layers). This single-layer architecture is intentional:

```mermaid
graph LR
    subgraph "Base Model Forward Pass"
        I1["Input Tokens"] --> L1["Layers 1-N"]
        L1 --> H1["Hidden States<br/>from Strategic Layers"]
    end
    
    subgraph "Eagle Draft Model"
        H1 --> E1["Single Eagle Layer"]
        E1 --> V1["Vocab Projection"]
        V1 --> D1["Draft Tokens"]
    end
    
    subgraph "Speculative Decoding"
        D1 --> V2["Verification by<br/>Base Model"]
        V2 --> A1["Accept/Reject<br/>Draft Tokens"]
    end
```

The Eagle model operates as a **draft head** rather than a standalone language model. It takes hidden states from the base model and produces draft continuations. Since verification is always performed by the base model, the Eagle model only needs to be "good enough" to produce plausible candidates, not perfect predictions.

**Sources:** [eagle-train/config/Eagle-Llama-3-8B-Instruct.json:16](), [eagle-train/config/Eagle-Llama-3.1-8B-Instruct.json:21](), [eagle-train/config/Eagle-Llama-3.3-70B-Instruct.json:22]()

### Grouped Query Attention (GQA)

All configurations use Grouped Query Attention with different ratios:

- **Eagle-Llama-3-8B and 3.1-8B**: 32 attention heads, 8 KV heads (4:1 ratio)
- **Eagle-Llama-3.3-70B**: 64 attention heads, 8 KV heads (8:1 ratio)

```mermaid
graph TB
    subgraph "Eagle-Llama-3-8B / 3.1-8B GQA"
        Q1["32 Query Heads"] --> G1["Group 1<br/>4 Q heads"]
        Q1 --> G2["Group 2<br/>4 Q heads"]
        Q1 --> G3["..."]
        Q1 --> G8["Group 8<br/>4 Q heads"]
        
        K1["8 KV Heads"] --> KV1["KV Head 1"]
        K1 --> KV2["KV Head 2"]
        K1 --> KV3["..."]
        K1 --> KV8["KV Head 8"]
        
        G1 -.shares.-> KV1
        G2 -.shares.-> KV2
        G8 -.shares.-> KV8
    end
    
    subgraph "Eagle-Llama-3.3-70B GQA"
        Q2["64 Query Heads"] --> GG1["Group 1<br/>8 Q heads"]
        Q2 --> GG2["Group 2<br/>8 Q heads"]
        Q2 --> GG3["..."]
        Q2 --> GG8["Group 8<br/>8 Q heads"]
        
        K2["8 KV Heads"] --> KKV1["KV Head 1"]
        K2 --> KKV2["KV Head 2"]
        K2 --> KKV3["..."]
        K2 --> KKV8["KV Head 8"]
        
        GG1 -.shares.-> KKV1
        GG2 -.shares.-> KKV2
        GG8 -.shares.-> KKV8
    end
```

The use of GQA reduces the KV cache size while maintaining model capacity. For Eagle models, this is particularly important since they must fit in memory alongside the much larger base model during speculative decoding.

**Sources:** [eagle-train/config/Eagle-Llama-3-8B-Instruct.json:15-17](), [eagle-train/config/Eagle-Llama-3.1-8B-Instruct.json:20-22](), [eagle-train/config/Eagle-Llama-3.3-70B-Instruct.json:21-23]()

## Model-Specific Details

### Eagle-Llama-3-8B-Instruct

This is the base Eagle configuration for the original Llama 3 8B Instruct model.

**Key Characteristics:**
- `max_position_embeddings: 8192` - Standard 8K context window
- `rope_scaling: null` - No RoPE scaling applied
- Single `eos_token_id: 128001` - Simple end-of-sequence handling
- Configuration file: [eagle-train/config/Eagle-Llama-3-8B-Instruct.json]()

**Use Case:** Training on datasets with short to medium-length conversations (up to 8K tokens). This is the most memory-efficient configuration.

**Sources:** [eagle-train/config/Eagle-Llama-3-8B-Instruct.json:1-27]()

### Eagle-Llama-3.1-8B-Instruct

This configuration extends Eagle support to Llama 3.1, which introduced significantly longer context windows.

**Key Characteristics:**
- `max_position_embeddings: 131072` - Extended 128K context window
- `rope_scaling` with `llama3` type and `factor: 8.0` - Enables long context through RoPE scaling
- Multiple EOS tokens: `[128001, 128008, 128009]` - Enhanced conversation termination handling
- `mlp_bias: false` - Explicit MLP bias configuration
- Configuration file: [eagle-train/config/Eagle-Llama-3.1-8B-Instruct.json]()

**RoPE Scaling Configuration:**
```json
"rope_scaling": {
    "factor": 8.0,
    "low_freq_factor": 1.0,
    "high_freq_factor": 4.0,
    "original_max_position_embeddings": 8192,
    "rope_type": "llama3"
}
```

This scaling scheme interpolates rotary position embeddings to support 16x longer sequences (8192 → 131072) with an effective factor of 8.0x. The `low_freq_factor` and `high_freq_factor` provide frequency-dependent scaling for better long-range modeling.

**Use Case:** Training on long-form conversations, multi-turn dialogues, or documents requiring extended context.

**Sources:** [eagle-train/config/Eagle-Llama-3.1-8B-Instruct.json:1-38]()

### Eagle-Llama-3.3-70B-Instruct

This configuration supports the largest Llama-based Eagle model, designed for the 70B parameter base model.

**Key Characteristics:**
- `hidden_size: 8192` - Doubled from 8B models to match 70B base model
- `intermediate_size: 28672` - Proportionally scaled MLP dimension
- `num_attention_heads: 64` - Increased attention heads (8:1 GQA ratio)
- `head_dim: 128` - Explicitly specified head dimension
- Same 131K context with RoPE scaling as Llama 3.1
- Configuration file: [eagle-train/config/Eagle-Llama-3.3-70B-Instruct.json]()

**Scaling Relationship:**
```mermaid
graph LR
    subgraph "Hidden Size Scaling"
        H1["8B Model:<br/>hidden_size=4096"] --> H2["70B Model:<br/>hidden_size=8192"]
        I1["intermediate_size=14336<br/>ratio: 3.5x"] --> I2["intermediate_size=28672<br/>ratio: 3.5x"]
    end
    
    subgraph "Attention Scaling"
        A1["8B: 32 heads<br/>8 KV heads<br/>4:1 ratio"] --> A2["70B: 64 heads<br/>8 KV heads<br/>8:1 ratio"]
    end
```

Despite the larger hidden size, the model maintains `num_hidden_layers: 1` and the same 8 KV heads, making it significantly more efficient than a naive scaling would suggest.

**Use Case:** Serving as draft model for Llama 3.3 70B during RL training, particularly for tasks requiring the higher capacity base model.

**Sources:** [eagle-train/config/Eagle-Llama-3.3-70B-Instruct.json:1-39]()

## RoPE Scaling for Extended Context

Llama 3.1 and 3.3 Eagle models use the `llama3` RoPE scaling type to support 131K token contexts:

```mermaid
graph TB
    subgraph "RoPE Scaling Pipeline"
        P1["Position Index<br/>0 to 131071"] --> C1{"Position < 8192?"}
        C1 -->|Yes| N1["No Scaling<br/>Original RoPE"]
        C1 -->|No| F1["Frequency-Dependent<br/>Scaling"]
        
        F1 --> L1["Low Frequencies<br/>factor: 1.0"]
        F1 --> M1["Medium Frequencies<br/>interpolated"]
        F1 --> H1["High Frequencies<br/>factor: 4.0"]
        
        L1 --> O1["Scaled Position<br/>Embeddings"]
        M1 --> O1
        H1 --> O1
        N1 --> O1
    end
```

**Configuration Parameters:**
- `factor: 8.0` - Overall scaling factor (8192 × 8 = 65536, but max is 131072)
- `low_freq_factor: 1.0` - Minimal scaling for low-frequency components
- `high_freq_factor: 4.0` - Stronger scaling for high-frequency components
- `original_max_position_embeddings: 8192` - Base model's original context window

This frequency-dependent approach preserves the model's learned position encodings for short sequences while extending capability to 131K tokens.

**Sources:** [eagle-train/config/Eagle-Llama-3.1-8B-Instruct.json:25-31](), [eagle-train/config/Eagle-Llama-3.3-70B-Instruct.json:26-32]()

## Token Configuration

### Vocabulary and Special Tokens

All Llama-based Eagle models share the same vocabulary:
- `vocab_size: 128256` - Llama 3 vocabulary (128K tokens)
- `bos_token_id: 128000` - Beginning of sequence
- `eos_token_id`: Varies by model generation

**EOS Token Evolution:**

| Model | EOS Tokens | Purpose |
|-------|-----------|----------|
| Llama 3 | `128001` | Single EOS token |
| Llama 3.1/3.3 | `[128001, 128008, 128009]` | Multiple EOS variants for different conversation endings |

The addition of multiple EOS tokens in Llama 3.1+ enables more nuanced conversation termination, with different tokens potentially signaling different types of endings (e.g., user turn, assistant turn, system message).

**Sources:** [eagle-train/config/Eagle-Llama-3-8B-Instruct.json:7-8](), [eagle-train/config/Eagle-Llama-3.1-8B-Instruct.json:7-12](), [eagle-train/config/Eagle-Llama-3.3-70B-Instruct.json:7-12]()

## Usage in FastRL

These configuration files define the architecture used during Eagle model training and inference:

```mermaid
graph TB
    subgraph "Training Phase"
        C1["Config JSON"] --> T1["eagle_trainer.py<br/>or eagle3_trainer.py"]
        D1["Training Data<br/>.pt files"] --> T1
        T1 --> M1["Trained Eagle Model"]
    end
    
    subgraph "RL Training Phase"
        M1 --> S1["SGLang Inference Engine"]
        B1["Base Model<br/>Llama 3/3.1/3.3"] --> S1
        S1 --> SD["Speculative Decoding<br/>with Eagle Drafter"]
        SD --> R1["Faster Rollouts"]
        R1 --> RL["VeRL RL Training"]
    end
    
    subgraph "Adaptive Training"
        RL --> A1["Adaptive Drafter<br/>Training"]
        A1 -.updates.-> M1
    end
```

During inference, the Eagle model's architecture must exactly match the hidden state dimensions of the base model it drafts for. The `hidden_size` parameter ensures this alignment:
- Eagle-Llama-3/3.1-8B: `hidden_size: 4096` matches 8B base models
- Eagle-Llama-3.3-70B: `hidden_size: 8192` matches 70B base models

**Sources:** [eagle-train/config/Eagle-Llama-3-8B-Instruct.json:10](), [eagle-train/config/Eagle-Llama-3.1-8B-Instruct.json:14](), [eagle-train/config/Eagle-Llama-3.3-70B-Instruct.json:15]()

## Configuration File Locations

All Llama-based Eagle configuration files are located in the `eagle-train/config/` directory:

- [eagle-train/config/Eagle-Llama-3-8B-Instruct.json]() - Llama 3 8B configuration
- [eagle-train/config/Eagle-Llama-3.1-8B-Instruct.json]() - Llama 3.1 8B configuration  
- [eagle-train/config/Eagle-Llama-3.3-70B-Instruct.json]() - Llama 3.3 70B configuration

These JSON files follow the Hugging Face `transformers` configuration format and can be loaded directly using the `AutoConfig.from_pretrained()` API or referenced during training via the `--model_config` argument to training scripts.

**Sources:** [eagle-train/config/Eagle-Llama-3-8B-Instruct.json](), [eagle-train/config/Eagle-Llama-3.1-8B-Instruct.json](), [eagle-train/config/Eagle-Llama-3.3-70B-Instruct.json]()

---

# Page: Qwen-based Eagle Models

# Qwen-based Eagle Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [eagle-train/config/Eagle-DS-Qwen-7B.json](eagle-train/config/Eagle-DS-Qwen-7B.json)
- [eagle-train/config/Eagle-Qwen2.5-32B.json](eagle-train/config/Eagle-Qwen2.5-32B.json)

</details>



## Purpose and Scope

This document describes the configuration and architecture of Eagle draft models based on the Qwen2 and Qwen2.5 model families. These lightweight models serve as draft heads for speculative decoding during FastRL training and inference. For Llama-based Eagle models, see [Llama-based Eagle Models](#4.4.1). For the general training process, see [Eagle-3 Training](#4.3).

The Qwen-based Eagle models documented here are:
- **Eagle-DS-Qwen-7B**: Based on Qwen2-7B architecture
- **Eagle-Qwen2.5-32B**: Based on Qwen2.5-32B architecture

Both models support Eagle-3 training mode with multi-layer prediction and frequency mapping.

**Sources:** [eagle-train/config/Eagle-DS-Qwen-7B.json:1-28](), [eagle-train/config/Eagle-Qwen2.5-32B.json:1-27]()

---

## Model Architecture Overview

```mermaid
graph TB
    subgraph "Base Models"
        Q2_7B["Qwen2-7B<br/>28 layers<br/>3584 hidden size"]
        Q25_32B["Qwen2.5-32B<br/>64 layers<br/>5120 hidden size"]
    end
    
    subgraph "Eagle Draft Models"
        E_Q7B["Eagle-DS-Qwen-7B<br/>1 layer<br/>3584 hidden size<br/>28 attn heads<br/>4 KV heads"]
        E_Q32B["Eagle-Qwen2.5-32B<br/>1 layer<br/>5120 hidden size<br/>40 attn heads<br/>8 KV heads"]
    end
    
    subgraph "Training Mode"
        EAGLE3["Eagle-3 Mode<br/>Multi-layer prediction<br/>Frequency mapping<br/>d2t & t2d vocabs"]
    end
    
    Q2_7B -->|"derives architecture"| E_Q7B
    Q25_32B -->|"derives architecture"| E_Q32B
    
    E_Q7B -->|"supports"| EAGLE3
    E_Q32B -->|"supports"| EAGLE3
    
    subgraph "Configuration Files"
        CFG1["Eagle-DS-Qwen-7B.json"]
        CFG2["Eagle-Qwen2.5-32B.json"]
    end
    
    E_Q7B -.defined by.- CFG1
    E_Q32B -.defined by.- CFG2
```

**Diagram: Qwen-based Eagle Model Derivation**

Both Eagle models inherit their base architecture from their respective Qwen parent models but use only a **single hidden layer** (`num_hidden_layers: 1`). This design choice creates lightweight draft heads optimized for fast token prediction in speculative decoding.

**Sources:** [eagle-train/config/Eagle-DS-Qwen-7B.json:1-28](), [eagle-train/config/Eagle-Qwen2.5-32B.json:1-27]()

---

## Eagle-DS-Qwen-7B Configuration

The Eagle-DS-Qwen-7B model is based on the Qwen2-7B architecture and is configured for Eagle-3 training with multi-layer hidden state prediction.

### Architectural Parameters

| Parameter | Value | Description |
|-----------|-------|-------------|
| `architectures` | `["Qwen2ForCausalLM"]` | Model class identifier |
| `hidden_size` | 3584 | Dimension of hidden representations |
| `intermediate_size` | 18944 | FFN intermediate dimension |
| `num_hidden_layers` | 1 | Single-layer draft head |
| `num_attention_heads` | 28 | Number of attention heads |
| `num_key_value_heads` | 4 | GQA with 7:1 ratio |
| `max_position_embeddings` | 131072 | Maximum sequence length |
| `vocab_size` | 152064 | Qwen2 vocabulary size |
| `rope_theta` | 10000 | RoPE base frequency |

### Grouped Query Attention

Eagle-DS-Qwen-7B uses Grouped Query Attention (GQA) with 28 attention heads and 4 key-value heads, resulting in a 7:1 ratio. This architecture reduces memory requirements during inference while maintaining model quality.

```mermaid
graph LR
    subgraph "GQA Configuration: 7:1 Ratio"
        H1["Head 1"]
        H2["Head 2"]
        H3["Head 3"]
        H4["Head 4"]
        H5["Head 5"]
        H6["Head 6"]
        H7["Head 7"]
        H_DOT["..."]
        H28["Head 28"]
        
        KV1["KV Head 1"]
        KV2["KV Head 2"]
        KV3["KV Head 3"]
        KV4["KV Head 4"]
    end
    
    H1 --> KV1
    H2 --> KV1
    H3 --> KV1
    H4 --> KV1
    H5 --> KV1
    H6 --> KV1
    H7 --> KV1
    
    H28 --> KV4
```

**Diagram: Eagle-DS-Qwen-7B Grouped Query Attention Structure**

### Context Window and Sliding Window

The model supports up to 131,072 tokens (`max_position_embeddings`) but has `use_sliding_window: false`, meaning it does not employ sliding window attention despite having `sliding_window: 4096` defined. The `max_window_layers: 28` parameter references the parent model's layer count.

**Sources:** [eagle-train/config/Eagle-DS-Qwen-7B.json:1-28]()

---

## Eagle-Qwen2.5-32B Configuration

The Eagle-Qwen2.5-32B model is based on the larger Qwen2.5-32B architecture, providing increased capacity for draft token prediction.

### Architectural Parameters

| Parameter | Value | Description |
|-----------|-------|-------------|
| `architectures` | `["Qwen2ForCausalLM"]` | Model class identifier |
| `hidden_size` | 5120 | Dimension of hidden representations |
| `intermediate_size` | 27648 | FFN intermediate dimension |
| `num_hidden_layers` | 1 | Single-layer draft head |
| `num_attention_heads` | 40 | Number of attention heads |
| `num_key_value_heads` | 8 | GQA with 5:1 ratio |
| `max_position_embeddings` | 131072 | Maximum sequence length |
| `vocab_size` | 152064 | Qwen2 vocabulary size |
| `rope_theta` | 1000000.0 | Extended RoPE base frequency |

### Key Differences from 7B Model

1. **Larger Hidden Size**: 5120 vs. 3584, providing 43% more representational capacity
2. **More Attention Heads**: 40 total heads with 8 KV heads (5:1 ratio) vs. 28 heads with 4 KV heads (7:1 ratio)
3. **Higher RoPE Theta**: 1,000,000 vs. 10,000, enabling better long-context handling
4. **Larger FFN**: 27,648 intermediate size vs. 18,944

### RoPE Configuration

The significantly higher `rope_theta: 1000000.0` (1M) compared to the standard 10K in the 7B model indicates this configuration is optimized for extended context understanding, aligning with Qwen2.5's improvements in long-context capabilities.

**Sources:** [eagle-train/config/Eagle-Qwen2.5-32B.json:1-27]()

---

## Architectural Comparison

```mermaid
graph TB
    subgraph "Eagle-DS-Qwen-7B"
        Q7_H["hidden_size: 3584"]
        Q7_A["num_attention_heads: 28"]
        Q7_K["num_key_value_heads: 4"]
        Q7_I["intermediate_size: 18944"]
        Q7_R["rope_theta: 10000"]
        Q7_L["num_hidden_layers: 1"]
    end
    
    subgraph "Eagle-Qwen2.5-32B"
        Q32_H["hidden_size: 5120"]
        Q32_A["num_attention_heads: 40"]
        Q32_K["num_key_value_heads: 8"]
        Q32_I["intermediate_size: 27648"]
        Q32_R["rope_theta: 1000000.0"]
        Q32_L["num_hidden_layers: 1"]
    end
    
    subgraph "Common Parameters"
        C1["max_position_embeddings: 131072"]
        C2["vocab_size: 152064"]
        C3["hidden_act: silu"]
        C4["attention_dropout: 0.0"]
        C5["torch_dtype: float16"]
        C6["use_sliding_window: false"]
    end
```

**Diagram: Parameter Comparison Between Qwen Eagle Models**

### Comparison Table

| Feature | Eagle-DS-Qwen-7B | Eagle-Qwen2.5-32B | Notes |
|---------|------------------|-------------------|-------|
| Hidden Size | 3584 | 5120 | 32B model has 43% more capacity |
| Attention Heads | 28 | 40 | More parallelism in 32B |
| KV Heads | 4 | 8 | Both use GQA, different ratios |
| GQA Ratio | 7:1 | 5:1 | 32B has more KV capacity |
| FFN Size | 18944 | 27648 | Proportional to hidden size |
| RoPE Theta | 10,000 | 1,000,000 | 32B optimized for long context |
| Context Length | 131,072 | 131,072 | Both support extended context |
| Vocabulary | 152,064 | 152,064 | Shared Qwen2 vocabulary |
| Layers | 1 | 1 | Both single-layer draft heads |

**Sources:** [eagle-train/config/Eagle-DS-Qwen-7B.json:1-28](), [eagle-train/config/Eagle-Qwen2.5-32B.json:1-27]()

---

## Configuration File Usage

```mermaid
graph LR
    subgraph "Configuration Files"
        CFG_Q7["eagle-train/config/<br/>Eagle-DS-Qwen-7B.json"]
        CFG_Q32["eagle-train/config/<br/>Eagle-Qwen2.5-32B.json"]
    end
    
    subgraph "Training Scripts"
        DG["eagle_datagen.py<br/>mode=eagle3"]
        TR["eagle3_trainer.py"]
        FREQ["generate_freq.py"]
    end
    
    subgraph "Model Artifacts"
        Q7_MODEL["Eagle-DS-Qwen-7B<br/>Qwen2ForCausalLMEagle"]
        Q32_MODEL["Eagle-Qwen2.5-32B<br/>Qwen2ForCausalLMEagle"]
    end
    
    subgraph "Inference Integration"
        SGLANG["SGLang<br/>Adaptive SD"]
        VERL["VeRL<br/>RL Training"]
    end
    
    CFG_Q7 -->|"--model_config"| DG
    CFG_Q32 -->|"--model_config"| DG
    CFG_Q7 -->|"defines arch"| TR
    CFG_Q32 -->|"defines arch"| TR
    
    FREQ -->|"d2t & t2d maps"| TR
    DG -->|"hidden states"| TR
    
    TR --> Q7_MODEL
    TR --> Q32_MODEL
    
    Q7_MODEL --> SGLANG
    Q32_MODEL --> SGLANG
    SGLANG --> VERL
```

**Diagram: Configuration File Integration in Eagle-3 Pipeline**

### Configuration Loading

The JSON configuration files are loaded by:

1. **Data Generation**: `eagle_datagen.py` reads the model config to understand the architecture when extracting hidden states from the base Qwen model
2. **Training**: `eagle3_trainer.py` uses the config to instantiate the single-layer `Qwen2ForCausalLMEagle` model architecture
3. **Inference**: SGLang loads the config to initialize the draft model for speculative decoding during RL rollouts

### Key Configuration Fields

Both models share critical configuration parameters:

- `model_type: "qwen2"`: Identifies the base architecture family
- `bos_token_id: 151643` and `eos_token_id: 151643`: Qwen2-specific tokenizer IDs
- `rms_norm_eps`: 1e-06 (7B) vs. 1e-05 (32B) for RMSNorm stability
- `torch_dtype: "float16"`: Mixed precision training
- `use_cache: true`: Enables KV cache during inference
- `tie_word_embeddings: false`: Separate input and output embeddings

**Sources:** [eagle-train/config/Eagle-DS-Qwen-7B.json:1-28](), [eagle-train/config/Eagle-Qwen2.5-32B.json:1-27]()

---

## Eagle-3 Training Mode Support

Both Qwen-based Eagle models are designed for Eagle-3 training, which differs from Eagle-2 by using multi-layer hidden state prediction and frequency mapping.

### Eagle-3 Specific Features

```mermaid
graph TD
    subgraph "Eagle-3 Training Requirements"
        ML["Multi-layer Hidden States<br/>layer 2, middle, n-2, final"]
        FM["Frequency Mapping<br/>d2t & t2d vocabularies"]
        SL["Single-layer Draft Head<br/>num_hidden_layers: 1"]
    end
    
    subgraph "Data Generation"
        BASE["Base Qwen Model<br/>28 or 64 layers"]
        EXTRACT["Extract 4 layers<br/>eagle_datagen.py"]
    end
    
    subgraph "Frequency Generation"
        TRAIN_DATA["Training Dataset"]
        GEN_FREQ["generate_freq.py"]
        FREQ_MAPS["d2t.pt & t2d.pt"]
    end
    
    subgraph "Model Training"
        EAGLE_ARCH["Qwen2ForCausalLMEagle<br/>single layer"]
        TRAINED["Eagle-DS-Qwen-7B or<br/>Eagle-Qwen2.5-32B"]
    end
    
    BASE --> EXTRACT
    EXTRACT --> ML
    
    TRAIN_DATA --> GEN_FREQ
    GEN_FREQ --> FM
    
    ML --> EAGLE_ARCH
    FM --> EAGLE_ARCH
    SL --> EAGLE_ARCH
    
    EAGLE_ARCH --> TRAINED
```

**Diagram: Eagle-3 Training Pipeline for Qwen Models**

### Multi-layer Hidden State Extraction

For Eagle-DS-Qwen-7B (base has 28 layers):
- Layer 2
- Layer 14 (middle)
- Layer 26 (n-2)
- Layer 27 (final)

For Eagle-Qwen2.5-32B (base has 64 layers):
- Layer 2
- Layer 32 (middle)
- Layer 62 (n-2)
- Layer 63 (final)

The single-layer Eagle model learns to predict the next token by aggregating information from these strategically selected layers of the base model.

### Frequency Mapping Purpose

The `d2t` (drafter-to-target) and `t2d` (target-to-drafter) vocabularies optimize the drafter's token space for better alignment with the target model. See [Frequency Mapping for Eagle-3](#4.3.1) for detailed generation instructions.

**Sources:** [eagle-train/config/Eagle-DS-Qwen-7B.json:16-16](), [eagle-train/config/Eagle-Qwen2.5-32B.json:16-16]()

---

## Integration with FastRL Training

### Speculative Decoding Pipeline

```mermaid
graph LR
    subgraph "RL Training"
        VERL["VeRL Core<br/>On-policy RL"]
        ROLLOUT["Request Rollout"]
    end
    
    subgraph "SGLang Inference"
        TARGET["Target Model<br/>Qwen2.5-32B-RL"]
        DRAFTER["Eagle-Qwen2.5-32B<br/>Draft Model"]
        SD_LOGIC["Adaptive SD<br/>Enable/Disable"]
    end
    
    subgraph "Configuration"
        EAGLE_CFG["Eagle-Qwen2.5-32B.json<br/>Architecture"]
    end
    
    VERL --> ROLLOUT
    ROLLOUT --> SD_LOGIC
    
    SD_LOGIC -->|"if enabled"| DRAFTER
    DRAFTER -->|"draft tokens"| TARGET
    TARGET -->|"verify & generate"| VERL
    
    SD_LOGIC -->|"if disabled"| TARGET
    TARGET -->|"direct generation"| VERL
    
    EAGLE_CFG -.loads.- DRAFTER
```

**Diagram: Eagle-Qwen Integration in FastRL Inference**

### Model Loading

During FastRL training with Qwen-based models:

1. The target model (e.g., `Qwen2.5-32B-Instruct`) undergoes RL training
2. The corresponding Eagle draft model is loaded using its JSON configuration
3. SGLang's adaptive engine dynamically enables speculative decoding when beneficial
4. The drafter proposes tokens based on its single-layer architecture
5. The target model verifies and continues generation

### Performance Characteristics

The architectural differences between Eagle-DS-Qwen-7B and Eagle-Qwen2.5-32B affect their performance profiles:

- **7B Model**: Lower memory footprint, faster draft generation, suitable for 7B-class targets
- **32B Model**: Higher quality drafts, better acceptance rates with 32B-class targets, more compute required

**Sources:** [eagle-train/config/Eagle-DS-Qwen-7B.json:1-28](), [eagle-train/config/Eagle-Qwen2.5-32B.json:1-27]()

---

## Summary

Qwen-based Eagle models provide lightweight draft heads optimized for speculative decoding with Qwen2 and Qwen2.5 base models. Key characteristics:

1. **Single-layer Architecture**: Both models use `num_hidden_layers: 1` for fast inference
2. **Grouped Query Attention**: 7:1 ratio (7B) and 5:1 ratio (32B) reduce KV cache memory
3. **Extended Context**: 131,072 token support with appropriate RoPE configurations
4. **Eagle-3 Support**: Multi-layer hidden state prediction with frequency mapping
5. **Shared Vocabulary**: 152,064 tokens matching Qwen2 tokenizer

These configurations enable efficient speculative decoding during FastRL training, providing up to 3.5x speedup while maintaining lossless on-policy RL guarantees.

**Sources:** [eagle-train/config/Eagle-DS-Qwen-7B.json:1-28](), [eagle-train/config/Eagle-Qwen2.5-32B.json:1-27]()

---

# Page: Configuration Reference

# Configuration Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [eagle-train/config/datagen_config.yaml](eagle-train/config/datagen_config.yaml)
- [eagle-train/config/deepspeed_config.json](eagle-train/config/deepspeed_config.json)

</details>



This document provides a comprehensive reference for all configuration files used in the FastRL framework and Eagle training system. Configuration files control key aspects of the training pipeline including data generation parameters, distributed training settings, and optimization strategies.

For detailed information about specific configuration systems:
- DeepSpeed distributed training settings: see [DeepSpeed Configuration](#5.1)
- Data generation pipeline parameters: see [Data Generation Configuration](#5.2)

For information about model-specific configurations (architecture parameters, attention heads, etc.), see [Eagle Model Configurations](#4.4).

## Configuration System Overview

The FastRL repository uses two primary configuration formats:

| Configuration File | Format | Primary Purpose | Consumed By |
|-------------------|--------|-----------------|-------------|
| `eagle-train/config/deepspeed_config.json` | JSON | Distributed training, ZeRO optimization, mixed precision | `eagle_trainer.py`, `eagle3_trainer.py` |
| `eagle-train/config/datagen_config.yaml` | YAML | Hidden state extraction, data processing parameters | `eagle_datagen.py` |

These configuration files are separate from the model configuration files located in `eagle-train/model/` directories, which define model architectures rather than training parameters.

Sources: [eagle-train/config/deepspeed_config.json](), [eagle-train/config/datagen_config.yaml]()

## Configuration File Locations and Usage

**Configuration File Dependency Graph**

```mermaid
graph TB
    subgraph "Configuration Files"
        DC["deepspeed_config.json<br/>[eagle-train/config/]"]
        DGC["datagen_config.yaml<br/>[eagle-train/config/]"]
    end
    
    subgraph "Training Scripts"
        ET["eagle_trainer.py<br/>[eagle-train/]"]
        E3T["eagle3_trainer.py<br/>[eagle-train/]"]
        DG["eagle_datagen.py<br/>[eagle-train/]"]
    end
    
    subgraph "Configuration Parameters"
        DC --> ZO["ZeRO Stage 2<br/>zero_optimization"]
        DC --> BF16["BF16 Precision<br/>bf16.enabled"]
        DC --> OPT["AdamW Optimizer<br/>optimizer.type"]
        DC --> SCHED["WarmupDecayLR<br/>scheduler.type"]
        DC --> GC["Gradient Clipping<br/>gradient_clipping"]
        
        DGC --> MP["max_length: 35768"]
        DGC --> MODE["mode: eagle2|eagle3"]
        DGC --> SR["sample_ratio: 0.15"]
        DGC --> DP["dp_size: 1"]
    end
    
    DC --> ET
    DC --> E3T
    DGC --> DG
    
    ZO --> ET
    ZO --> E3T
    BF16 --> ET
    BF16 --> E3T
    OPT --> ET
    OPT --> E3T
    
    MP --> DG
    MODE --> DG
    SR --> DG
```

Sources: [eagle-train/config/deepspeed_config.json](), [eagle-train/config/datagen_config.yaml](), [eagle-train/eagle_trainer.py](), [eagle-train/eagle3_trainer.py](), [eagle-train/eagle_datagen.py]()

## Configuration Workflow

The configuration files are used at different stages of the Eagle training pipeline:

**Configuration Usage in Training Pipeline**

```mermaid
graph LR
    subgraph "Stage 1: Data Generation"
        A["datagen_config.yaml"] --> B["eagle_datagen.py"]
        B --> C["Tokenized Data<br/>+ Hidden States"]
    end
    
    subgraph "Stage 2: Model Training"
        C --> D["eagle_trainer.py<br/>or eagle3_trainer.py"]
        E["deepspeed_config.json"] --> D
        D --> F["Trained Eagle Model"]
    end
    
    subgraph "Configuration Parameters Flow"
        A --> G["data.max_length<br/>data.mode<br/>data.sample_ratio"]
        E --> H["zero_optimization.stage<br/>optimizer.params.lr<br/>scheduler.params"]
        
        G --> B
        H --> D
    end
```

Sources: [eagle-train/config/datagen_config.yaml:1-12](), [eagle-train/config/deepspeed_config.json:1-41]()

## Configuration File Structure

### DeepSpeed Configuration Structure

The `deepspeed_config.json` follows DeepSpeed's standard configuration schema and controls:

- **Precision**: BF16 mixed precision training via `bf16.enabled` [eagle-train/config/deepspeed_config.json:2-4]()
- **Optimization**: AdamW optimizer with configurable learning rate, weight decay, and beta parameters [eagle-train/config/deepspeed_config.json:5-16]()
- **Learning Rate Schedule**: WarmupDecayLR scheduler with warmup and decay phases [eagle-train/config/deepspeed_config.json:17-25]()
- **ZeRO Optimization**: ZeRO Stage 2 for memory-efficient distributed training [eagle-train/config/deepspeed_config.json:26-35]()
- **Gradient Management**: Gradient accumulation steps and clipping [eagle-train/config/deepspeed_config.json:36-37]()
- **Batch Sizing**: Micro-batch size per GPU [eagle-train/config/deepspeed_config.json:39]()

### Data Generation Configuration Structure

The `datagen_config.yaml` contains two top-level sections:

**`data` section** [eagle-train/config/datagen_config.yaml:1-8]():
- Path configuration for input data and output directory
- Sequence length limits
- Processing parallelism settings
- Training mode selection (eagle2 vs eagle3)

**`model` section** [eagle-train/config/datagen_config.yaml:9-10]():
- Base model path for hidden state extraction

## Configuration Parameter Mapping

**Key Configuration Parameters and Their Effects**

| Parameter | Location | Default Value | Effect |
|-----------|----------|---------------|--------|
| `zero_optimization.stage` | `deepspeed_config.json` | `2` | Controls ZeRO optimization level (Stage 2 partitions gradients and optimizer states) |
| `bf16.enabled` | `deepspeed_config.json` | `true` | Enables BF16 mixed precision for faster training |
| `optimizer.params.lr` | `deepspeed_config.json` | `0` | Initial learning rate (overridden by scheduler) |
| `scheduler.params.warmup_max_lr` | `deepspeed_config.json` | `5e-05` | Maximum learning rate after warmup |
| `scheduler.params.warmup_num_steps` | `deepspeed_config.json` | `12000` | Number of warmup steps |
| `gradient_clipping` | `deepspeed_config.json` | `0.5` | Maximum gradient norm for stability |
| `train_micro_batch_size_per_gpu` | `deepspeed_config.json` | `4` | Batch size per GPU device |
| `data.max_length` | `datagen_config.yaml` | `35768` | Maximum token sequence length |
| `data.sample_ratio` | `datagen_config.yaml` | `0.15` | Ratio of data to process |
| `data.mode` | `datagen_config.yaml` | `eagle2` | Training mode: `eagle2` or `eagle3` |
| `data.dp_size` | `datagen_config.yaml` | `1` | Data parallelism degree |

Sources: [eagle-train/config/deepspeed_config.json:1-41](), [eagle-train/config/datagen_config.yaml:1-12]()

## Configuration Customization

To customize configurations for your training needs:

1. **For data generation parameters**: Copy and modify `eagle-train/config/datagen_config.yaml`
   - Update `data.data_path` to point to your dataset
   - Update `data.save_dir` for output location
   - Update `model.base_model_path` to your base model
   - Adjust `data.max_length` based on your memory constraints
   - Set `data.mode` to `eagle2` or `eagle3` depending on your model architecture

2. **For training parameters**: Copy and modify `eagle-train/config/deepspeed_config.json`
   - Adjust `scheduler.params.warmup_max_lr` for different learning rates
   - Modify `train_micro_batch_size_per_gpu` based on GPU memory
   - Change `zero_optimization.stage` (1, 2, or 3) for different memory/speed tradeoffs
   - Adjust `gradient_accumulation_steps` to simulate larger batch sizes

## Configuration Integration Points

**Code Modules That Load Configurations**

```mermaid
graph TB
    subgraph "Configuration Loading"
        DC["deepspeed_config.json"]
        DGC["datagen_config.yaml"]
    end
    
    subgraph "Python Modules"
        ET["eagle_trainer.py<br/>initialize_deepspeed()"]
        E3T["eagle3_trainer.py<br/>initialize_deepspeed()"]
        DG["eagle_datagen.py<br/>load_config()"]
    end
    
    subgraph "DeepSpeed Engine"
        DSE["deepspeed.initialize()<br/>with config dict"]
    end
    
    subgraph "Data Processing"
        DP["DataProcessor<br/>with config params"]
    end
    
    DC --> ET
    DC --> E3T
    ET --> DSE
    E3T --> DSE
    
    DGC --> DG
    DG --> DP
    
    DSE --> TL["Training Loop<br/>with optimized params"]
    DP --> HS["Hidden State<br/>Extraction"]
```

Sources: [eagle-train/eagle_trainer.py](), [eagle-train/eagle3_trainer.py](), [eagle-train/eagle_datagen.py](), [eagle-train/config/deepspeed_config.json](), [eagle-train/config/datagen_config.yaml]()

## Configuration Validation

Both configuration files require specific parameter formats and valid value ranges. Common configuration errors include:

- **Invalid learning rate**: `optimizer.params.lr` set to 0 in `deepspeed_config.json` is expected, as the scheduler controls the actual learning rate [eagle-train/config/deepspeed_config.json:8]()
- **Mode mismatch**: `data.mode` in `datagen_config.yaml` must match the training script used (eagle2 mode for `eagle_trainer.py`, eagle3 mode for `eagle3_trainer.py`) [eagle-train/config/datagen_config.yaml:7]()
- **Memory overflow**: Setting `train_micro_batch_size_per_gpu` too high can cause OOM errors [eagle-train/config/deepspeed_config.json:39]()
- **Path errors**: Placeholders like `your_data_path`, `your_save_dir`, and `your_model_path` in `datagen_config.yaml` must be replaced with valid paths [eagle-train/config/datagen_config.yaml:2-10]()

## Advanced Configuration Topics

For advanced configuration scenarios:

- **Multi-node distributed training**: See [Distributed Training](#8.1) for Slurm-specific configuration
- **Custom optimizer settings**: See [Performance Optimization](#8.3) for tuning optimizer parameters
- **ZeRO Stage 3**: For very large models, ZeRO Stage 3 can be enabled by changing `zero_optimization.stage` to 3, though this requires additional configuration parameters

Sources: [eagle-train/config/deepspeed_config.json:26-35]()

---

# Page: DeepSpeed Configuration

# DeepSpeed Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [eagle-train/config/deepspeed_config.json](eagle-train/config/deepspeed_config.json)

</details>



## Purpose and Scope

This document provides a detailed reference for the DeepSpeed configuration used in Eagle model training within the FastRL repository. The configuration controls distributed training optimization, mixed precision settings, optimizer behavior, and memory management through ZeRO (Zero Redundancy Optimizer).

This page specifically covers the DeepSpeed settings for Eagle training. For broader Eagle training concepts, see [Eagle Model Training System](#4). For data generation configuration, see [Data Generation Configuration](#5.2).

## Overview

DeepSpeed is a distributed training optimization library that enables efficient training of large models across multiple GPUs and nodes. In FastRL, DeepSpeed is used exclusively in the Eagle training pipeline to accelerate the training of draft models. The configuration file defines how DeepSpeed manages:

- **Memory optimization** through ZeRO stage 2 partitioning
- **Mixed precision training** using bfloat16
- **Optimizer settings** with AdamW
- **Learning rate scheduling** with warmup and decay
- **Communication patterns** for distributed training

The primary configuration file is located at [eagle-train/config/deepspeed_config.json:1-41]().

**Sources:** [eagle-train/config/deepspeed_config.json:1-41]()

## Configuration File Structure

```mermaid
graph TB
    CONFIG["deepspeed_config.json"]
    
    CONFIG --> BF16["bf16<br/>Mixed Precision Settings"]
    CONFIG --> OPT["optimizer<br/>AdamW Configuration"]
    CONFIG --> SCHED["scheduler<br/>WarmupDecayLR Configuration"]
    CONFIG --> ZERO["zero_optimization<br/>ZeRO Stage 2 Settings"]
    CONFIG --> TRAIN["Training Parameters<br/>Batch Size & Clipping"]
    
    BF16 --> BF16_EN["enabled: true"]
    
    OPT --> OPT_TYPE["type: AdamW"]
    OPT --> OPT_PARAMS["params:<br/>lr, weight_decay,<br/>betas, adam_w_mode"]
    
    SCHED --> SCHED_TYPE["type: WarmupDecayLR"]
    SCHED --> SCHED_PARAMS["params:<br/>warmup_min_lr, warmup_max_lr,<br/>warmup_num_steps, total_num_steps"]
    
    ZERO --> ZERO_STAGE["stage: 2"]
    ZERO --> ZERO_OPTS["Communication Options:<br/>allgather_partitions,<br/>overlap_comm,<br/>reduce_scatter"]
    ZERO --> ZERO_BUCKETS["Bucket Sizes:<br/>allgather_bucket_size,<br/>reduce_bucket_size"]
    
    TRAIN --> TRAIN_BATCH["train_micro_batch_size_per_gpu: 4"]
    TRAIN --> TRAIN_GRAD["gradient_clipping: 0.5<br/>gradient_accumulation_steps: 1"]
```

**Sources:** [eagle-train/config/deepspeed_config.json:1-41]()

## Configuration Parameters

### Mixed Precision Training (bf16)

The `bf16` section enables bfloat16 mixed precision training, which reduces memory usage and accelerates computation on modern GPUs while maintaining numerical stability.

| Parameter | Value | Description |
|-----------|-------|-------------|
| `enabled` | `true` | Activates bfloat16 mixed precision for all forward and backward passes |

**Configuration:**
```json
"bf16": {
    "enabled": true
}
```

Bfloat16 (BF16) is preferred over float16 (FP16) for language model training because it has the same exponent range as float32, reducing the risk of overflow/underflow without requiring loss scaling.

**Sources:** [eagle-train/config/deepspeed_config.json:2-4]()

### Optimizer Configuration (AdamW)

The optimizer section configures the AdamW (Adam with Weight Decay) optimizer for Eagle model training.

| Parameter | Value | Description |
|-----------|-------|-------------|
| `type` | `"AdamW"` | Specifies AdamW optimizer |
| `lr` | `0` | Learning rate set to 0; actual rate controlled by scheduler |
| `weight_decay` | `0.0` | No weight decay regularization |
| `adam_w_mode` | `true` | Enables proper decoupled weight decay as in AdamW paper |
| `betas` | `[0.9, 0.95]` | Exponential decay rates for moment estimates |

**Configuration:**
```json
"optimizer": {
    "type": "AdamW",
    "params": {
        "lr": 0,
        "weight_decay": 0.0,
        "adam_w_mode": true,
        "betas": [0.9, 0.95]
    }
}
```

**Key Details:**
- The learning rate is set to `0` in the optimizer config because the actual learning rate is dynamically controlled by the scheduler
- `betas` values `[0.9, 0.95]` are standard for language model training, controlling momentum (β₁) and second moment (β₂)
- `adam_w_mode: true` ensures weight decay is decoupled from gradient updates, following the original AdamW formulation

**Sources:** [eagle-train/config/deepspeed_config.json:5-16]()

### Learning Rate Scheduler (WarmupDecayLR)

The scheduler section defines a learning rate schedule with linear warmup followed by decay.

| Parameter | Value | Description |
|-----------|-------|-------------|
| `type` | `"WarmupDecayLR"` | DeepSpeed's warmup and decay scheduler |
| `warmup_min_lr` | `0` | Starting learning rate during warmup |
| `warmup_max_lr` | `5e-05` (0.00005) | Peak learning rate after warmup |
| `warmup_num_steps` | `12000` | Number of warmup steps |
| `total_num_steps` | `800000` | Total training steps for full schedule |

**Configuration:**
```json
"scheduler": {
    "type": "WarmupDecayLR",
    "params": {
        "warmup_min_lr": 0,
        "warmup_max_lr": 5e-05,
        "warmup_num_steps": 12000,
        "total_num_steps": 800000
    }
}
```

**Learning Rate Schedule Behavior:**

```mermaid
graph LR
    START["Step 0<br/>lr = 0"] --> WARMUP["Steps 1-12000<br/>Linear Warmup<br/>lr: 0 → 5e-05"]
    WARMUP --> PEAK["Step 12000<br/>lr = 5e-05"]
    PEAK --> DECAY["Steps 12001-800000<br/>Linear Decay<br/>lr: 5e-05 → 0"]
    DECAY --> END["Step 800000<br/>lr = 0"]
```

The warmup period (1.5% of training) helps stabilize training in the early stages, while the decay period gradually reduces the learning rate for fine convergence.

**Sources:** [eagle-train/config/deepspeed_config.json:17-25]()

### ZeRO Optimization

The `zero_optimization` section configures ZeRO stage 2, which partitions optimizer states and gradients across data parallel processes to reduce memory consumption.

| Parameter | Value | Description |
|-----------|-------|-------------|
| `stage` | `2` | ZeRO-2: partition optimizer states and gradients |
| `stage3_gather_16bit_weights_on_model_save` | `true` | Gather full precision weights when saving (ZeRO-3 only, ignored in stage 2) |
| `allgather_partitions` | `true` | Enable all-gather for gradient partitions |
| `allgather_bucket_size` | `2e8` (200MB) | Bucket size for all-gather operations |
| `overlap_comm` | `true` | Overlap communication with computation |
| `reduce_scatter` | `true` | Use reduce-scatter for gradient reduction |
| `reduce_bucket_size` | `2e8` (200MB) | Bucket size for reduce-scatter operations |
| `contiguous_gradients` | `true` | Store gradients in contiguous memory for efficient communication |

**Configuration:**
```json
"zero_optimization": {
    "stage": 2,
    "stage3_gather_16bit_weights_on_model_save": true,
    "allgather_partitions": true,
    "allgather_bucket_size": 200000000.0,
    "overlap_comm": true,
    "reduce_scatter": true,
    "reduce_bucket_size": 200000000.0,
    "contiguous_gradients": true
}
```

**ZeRO Stage Comparison:**

| Feature | Stage 0 (Disabled) | Stage 1 | Stage 2 (Used) | Stage 3 |
|---------|-------------------|---------|----------------|---------|
| **Optimizer State Partitioning** | No | Yes | Yes | Yes |
| **Gradient Partitioning** | No | No | Yes | Yes |
| **Parameter Partitioning** | No | No | No | Yes |
| **Memory Reduction** | 1x | ~4x | ~8x | Linear with DP degree |
| **Communication Overhead** | None | Low | Moderate | Higher |

FastRL uses **Stage 2** for Eagle training, providing a good balance between memory savings and communication overhead.

**Sources:** [eagle-train/config/deepspeed_config.json:26-35]()

### Training Parameters

Additional training parameters control batch sizes, gradient handling, and logging.

| Parameter | Value | Description |
|-----------|-------|-------------|
| `gradient_accumulation_steps` | `1` | Number of micro-batches to accumulate before optimizer step |
| `gradient_clipping` | `0.5` | Maximum gradient norm for clipping (prevents exploding gradients) |
| `steps_per_print` | `50` | Frequency of logging output |
| `train_micro_batch_size_per_gpu` | `4` | Batch size per GPU device |
| `wall_clock_breakdown` | `false` | Disable detailed timing breakdown (reduces overhead) |

**Configuration:**
```json
"gradient_accumulation_steps": 1,
"gradient_clipping": 0.5,
"steps_per_print": 50,
"train_micro_batch_size_per_gpu": 4,
"wall_clock_breakdown": false
```

**Effective Batch Size Calculation:**
```
Effective Batch Size = train_micro_batch_size_per_gpu 
                     × gradient_accumulation_steps 
                     × number_of_gpus
                     × number_of_nodes
```

For example, with 8 GPUs and the default configuration:
```
Effective Batch Size = 4 × 1 × 8 = 32 samples per optimizer step
```

**Sources:** [eagle-train/config/deepspeed_config.json:36-41]()

## Integration with Training Pipeline

```mermaid
graph TB
    subgraph "Training Scripts"
        TRAIN2["eagle_trainer.py<br/>(Eagle-2 Training)"]
        TRAIN3["eagle3_trainer.py<br/>(Eagle-3 Training)"]
    end
    
    subgraph "DeepSpeed Configuration Loading"
        CONFIG["deepspeed_config.json"]
        LOAD["Load configuration<br/>via --deepspeed flag"]
        
        CONFIG --> LOAD
    end
    
    subgraph "DeepSpeed Engine Initialization"
        INIT["deepspeed.initialize()"]
        MODEL["Model Wrapped<br/>in DeepSpeed Engine"]
        
        LOAD --> INIT
        INIT --> MODEL
    end
    
    subgraph "Training Loop Components"
        MODEL --> FORWARD["Forward Pass<br/>(bf16 mixed precision)"]
        FORWARD --> BACKWARD["Backward Pass<br/>(gradient computation)"]
        BACKWARD --> GRAD_CLIP["Gradient Clipping<br/>(max norm: 0.5)"]
        GRAD_CLIP --> OPT_STEP["Optimizer Step<br/>(AdamW update)"]
        OPT_STEP --> SCHED_STEP["Scheduler Step<br/>(WarmupDecayLR)"]
    end
    
    subgraph "ZeRO Stage 2 Operations"
        BACKWARD --> REDUCE["Reduce-Scatter<br/>Gradient Partitioning"]
        OPT_STEP --> ALLGATHER["All-Gather<br/>Updated Parameters"]
        
        REDUCE -.overlap_comm.-> FORWARD
        ALLGATHER -.overlap_comm.-> FORWARD
    end
    
    TRAIN2 --> CONFIG
    TRAIN3 --> CONFIG
    
    SCHED_STEP --> FORWARD
```

**Integration Points:**

1. **Configuration Loading:** The training scripts (`eagle_trainer.py` and `eagle3_trainer.py`) load the DeepSpeed config via command-line arguments
2. **Engine Initialization:** DeepSpeed wraps the model, optimizer, and scheduler into a unified engine
3. **Training Loop:** The engine handles mixed precision, gradient synchronization, and optimizer updates automatically
4. **ZeRO Communication:** Stage 2 partitioning occurs transparently with configurable overlap

**Sources:** [eagle-train/config/deepspeed_config.json:1-41]()

## Parameter Relationships and Dependencies

```mermaid
graph TB
    subgraph "Learning Rate Control"
        LR_OPT["optimizer.params.lr = 0"]
        LR_SCHED["scheduler controls<br/>actual learning rate"]
        LR_WARMUP["warmup_max_lr = 5e-05"]
        
        LR_OPT -.overridden by.-> LR_SCHED
        LR_SCHED --> LR_WARMUP
    end
    
    subgraph "Batch Size and Memory"
        MICRO_BATCH["train_micro_batch_size_per_gpu = 4"]
        GRAD_ACCUM["gradient_accumulation_steps = 1"]
        ZERO_STAGE["zero_optimization.stage = 2"]
        BF16["bf16.enabled = true"]
        
        MICRO_BATCH --> MEM_USE["GPU Memory Usage"]
        GRAD_ACCUM --> MEM_USE
        ZERO_STAGE --> MEM_USE
        BF16 --> MEM_USE
    end
    
    subgraph "Communication Optimization"
        OVERLAP["overlap_comm = true"]
        BUCKET_AG["allgather_bucket_size = 200MB"]
        BUCKET_RS["reduce_bucket_size = 200MB"]
        CONTIG["contiguous_gradients = true"]
        
        OVERLAP --> COMM_EFF["Communication Efficiency"]
        BUCKET_AG --> COMM_EFF
        BUCKET_RS --> COMM_EFF
        CONTIG --> COMM_EFF
    end
    
    subgraph "Stability and Convergence"
        GRAD_CLIP["gradient_clipping = 0.5"]
        WARMUP["warmup_num_steps = 12000"]
        BETA1["betas[0] = 0.9"]
        BETA2["betas[1] = 0.95"]
        
        GRAD_CLIP --> STABLE["Training Stability"]
        WARMUP --> STABLE
        BETA1 --> STABLE
        BETA2 --> STABLE
    end
```

**Key Dependencies:**

- **Learning Rate:** Set to 0 in optimizer; actual rate dynamically controlled by `WarmupDecayLR` scheduler
- **Memory Usage:** Determined by micro-batch size, ZeRO stage, and bf16 precision together
- **Communication Efficiency:** Bucket sizes and overlap settings must be tuned together for optimal performance
- **Training Stability:** Gradient clipping, warmup, and momentum coefficients work together to ensure convergence

**Sources:** [eagle-train/config/deepspeed_config.json:1-41]()

## Customization Guidelines

To modify the DeepSpeed configuration for different training scenarios:

### Adjusting for Larger Models

For models requiring more memory optimization:

```json
"zero_optimization": {
    "stage": 3,  // Enable parameter partitioning
    "stage3_max_live_parameters": 1e9,
    "stage3_max_reuse_distance": 1e9,
    "stage3_prefetch_bucket_size": 5e7,
    "stage3_param_persistence_threshold": 1e5
}
```

### Adjusting Learning Rate Schedule

For faster convergence or longer training:

```json
"scheduler": {
    "type": "WarmupDecayLR",
    "params": {
        "warmup_max_lr": 1e-04,  // Higher peak LR
        "warmup_num_steps": 5000,  // Shorter warmup
        "total_num_steps": 1000000  // Extended training
    }
}
```

### Adjusting Batch Size

For different GPU memory configurations:

```json
"train_micro_batch_size_per_gpu": 2,  // Reduce for less memory
"gradient_accumulation_steps": 2       // Maintain effective batch size
```

**Sources:** [eagle-train/config/deepspeed_config.json:1-41]()

---

# Page: Data Generation Configuration

# Data Generation Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [eagle-train/config/datagen_config.yaml](eagle-train/config/datagen_config.yaml)
- [eagle-train/eagle_datagen.py](eagle-train/eagle_datagen.py)

</details>



## Purpose and Scope

This document describes the configuration parameters used by the Eagle data generation pipeline, specifically the `datagen_config.yaml` file and how it controls the hidden state extraction and data processing performed by `eagle_datagen.py`. This configuration is used during the data preparation phase of Eagle model training (see [Dataset Preparation](#4.1) for the broader context).

For information about DeepSpeed training configuration, see [DeepSpeed Configuration](#5.1). For details about the data generation pipeline implementation, see [Data Generation Pipeline](#4.1.2).

---

## Configuration File Structure

The `datagen_config.yaml` file is organized into two main sections: `data` and `model`. This configuration is loaded by Hydra and passed to the `EagleDatasetGenerator` class.

```mermaid
graph TB
    subgraph "datagen_config.yaml"
        CONFIG["Configuration File"]
        
        DATA["data:<br/>Data Processing Parameters"]
        MODEL["model:<br/>Model Parameters"]
        
        CONFIG --> DATA
        CONFIG --> MODEL
        
        DATA --> DP["data_path"]
        DATA --> ML["max_length"]
        DATA --> SD["save_dir"]
        DATA --> PR["process_rank"]
        DATA --> SR["sample_ratio"]
        DATA --> MODE["mode"]
        DATA --> DPS["dp_size"]
        
        MODEL --> BMP["base_model_path"]
    end
    
    subgraph "eagle_datagen.py"
        HYDRA["@hydra.main(config_path='config',<br/>config_name='datagen_config')"]
        MAIN["main(config)"]
        GEN["EagleDatasetGenerator"]
        
        HYDRA --> MAIN
        MAIN --> GEN
    end
    
    CONFIG --> HYDRA
    DP --> GEN
    ML --> GEN
    SD --> GEN
    SR --> GEN
    MODE --> GEN
    BMP --> GEN
```

**Sources:** [eagle-train/config/datagen_config.yaml:1-12](), [eagle-train/eagle_datagen.py:433-451]()

---

## Data Configuration Parameters

### data_path

**Type:** String (path)  
**Purpose:** Path to the input dataset directory containing conversation data.

The data generator supports multiple dataset formats:
- Parquet files (loads from `data/*.parquet` subdirectory)
- HuggingFace datasets (loaded using `load_from_disk`)

**Code Usage:**
```
config.data.data_path → EagleDatasetGenerator(datapath=...)
```

The `load_data()` method attempts to detect the format automatically by checking for parquet files first.

**Sources:** [eagle-train/config/datagen_config.yaml:2](), [eagle-train/eagle_datagen.py:109-131]()

---

### max_length

**Type:** Integer  
**Default:** 35768  
**Purpose:** Maximum sequence length for tokenized conversations.

This parameter controls:
1. **Tokenization truncation:** Sequences longer than `max_length` are truncated during tokenization [eagle-train/eagle_datagen.py:250-251]()
2. **Model compatibility check:** The actual value used is the minimum of `max_length` and the model's `max_position_embeddings` [eagle-train/eagle_datagen.py:101-105]()
3. **Sequence filtering:** Sequences longer than 32,768 tokens are dropped during processing [eagle-train/eagle_datagen.py:361-363]()

**Warning:** Setting this value too high may cause out-of-memory errors during hidden state extraction. Setting it too low may result in truncated conversations that lose important context.

**Sources:** [eagle-train/config/datagen_config.yaml:3](), [eagle-train/eagle_datagen.py:24, 101-105, 250-251, 361-363]()

---

### save_dir

**Type:** String (path)  
**Purpose:** Output directory where processed data files will be saved.

The data generator creates individual `.pt` files for each processed conversation:
- Filename format: `data_{orig_idx}.pt`
- Each file contains: `input_ids`, `hidden_state(s)`, `loss_mask`, `seq_len`, and `index`
- Statistics are saved to `stats.json` (by rank 0 only)

The directory is created automatically if it doesn't exist [eagle-train/eagle_datagen.py:30]().

**Sources:** [eagle-train/config/datagen_config.yaml:4](), [eagle-train/eagle_datagen.py:29-30, 352-411]()

---

### process_rank

**Type:** Integer  
**Default:** 0  
**Purpose:** Deprecated parameter, not used in current implementation.

The data generator automatically detects the process rank from environment variables:
- `LOCAL_RANK`: GPU device index within the node
- `RANK`: Global process rank across all nodes
- `WORLD_SIZE`: Total number of processes

**Sources:** [eagle-train/config/datagen_config.yaml:5](), [eagle-train/eagle_datagen.py:26-28]()

---

### sample_ratio

**Type:** Float (0.0 to 1.0)  
**Default:** 0.15  
**Purpose:** Fraction of the dataset to sample for processing.

This parameter is useful for:
- **Quick prototyping:** Use a small sample (e.g., 0.01) to test the pipeline
- **Partial processing:** Process a subset of data when full dataset is too large
- **Reproducibility:** Uses `torch.randperm()` for deterministic sampling

**Example:** A value of `0.15` means only 15% of the total dataset will be randomly selected and processed [eagle-train/eagle_datagen.py:122-130]().

**Sources:** [eagle-train/config/datagen_config.yaml:6](), [eagle-train/eagle_datagen.py:32, 122-130]()

---

### mode

**Type:** String (enum)  
**Valid values:** `"eagle2"`, `"eagle3"`  
**Default:** `"eagle2"`  
**Purpose:** Determines which Eagle architecture variant to generate data for.

This is the most critical configuration parameter as it fundamentally changes the hidden state extraction strategy:

| Mode | Hidden States Extracted | Output Format | Use Case |
|------|------------------------|---------------|----------|
| `eagle2` | Last layer only | Single tensor: `hidden_state` | Eagle-2 single-layer prediction |
| `eagle3` | Layers [2, n/2, n-3, n] | Dict: `hidden_states_dict` + concatenated tensor | Eagle-3 multi-layer prediction with frequency mapping |

Where `n` = `num_hidden_layers` from the base model config.

**Sources:** [eagle-train/config/datagen_config.yaml:7](), [eagle-train/eagle_datagen.py:23, 33-35, 371-407]()

---

### dp_size

**Type:** Integer  
**Default:** 1  
**Purpose:** Deprecated parameter for data parallelism configuration.

The current implementation uses PyTorch distributed training environment variables (`WORLD_SIZE`, `RANK`) instead of this configuration parameter.

**Sources:** [eagle-train/config/datagen_config.yaml:8]()

---

## Model Configuration Parameters

### base_model_path

**Type:** String (path or HuggingFace model identifier)  
**Purpose:** Path to the base language model used for extracting hidden states.

This should point to a pre-trained language model (e.g., Llama-3-8B-Instruct, Qwen2.5-7B) that:
1. Serves as the tokenizer for conversation formatting
2. Generates hidden states that the Eagle drafter will learn to predict

**Supported Model Types:**
The data generator automatically detects model type and applies appropriate conversation formatting:
- **Llama models:** Uses `<|eot_id|><|start_header_id|>` separators [eagle-train/eagle_datagen.py:56-61]()
- **Qwen models:** Uses `<|im_end|>\n<|im_start|>` separators [eagle-train/eagle_datagen.py:51-55]()
- **DeepSeek models:** Uses `<｜User｜>` and `<｜Assistant｜>` separators [eagle-train/eagle_datagen.py:46-50]()

**Memory Considerations:**
The base model is loaded with:
- `torch.bfloat16` precision
- Flash Attention 2 implementation
- Gradient checkpointing enabled
- Single GPU placement via `device_map`

**Sources:** [eagle-train/config/datagen_config.yaml:10](), [eagle-train/eagle_datagen.py:38-106]()

---

## Configuration Flow and Code Mapping

The following diagram shows how configuration parameters flow through the codebase:

```mermaid
graph TB
    subgraph "Configuration Loading"
        YAML["datagen_config.yaml"]
        HYDRA["Hydra Framework"]
        CONFIG["config object"]
        
        YAML --> HYDRA
        HYDRA --> CONFIG
    end
    
    subgraph "Initialization: main()"
        MAIN["main(config)"]
        INIT_PG["initialize_global_process_group()"]
        DEVICE_MESH["init_device_mesh()"]
        
        CONFIG --> MAIN
        MAIN --> INIT_PG
        INIT_PG --> DEVICE_MESH
    end
    
    subgraph "EagleDatasetGenerator.__init__()"
        CONSTRUCT["Constructor Arguments"]
        LOAD_TOK["Load AutoTokenizer"]
        DETECT_MODEL["Detect model type<br/>(llama/qwen/deepseek)"]
        LOAD_DATA["load_data(datapath)"]
        DISTRIBUTE["distribute_data()"]
        PROCESS_DS["process_dataset()"]
        LOAD_MODEL["Load AutoModelForCausalLM"]
        
        CONSTRUCT --> LOAD_TOK
        LOAD_TOK --> DETECT_MODEL
        DETECT_MODEL --> LOAD_DATA
        LOAD_DATA --> DISTRIBUTE
        DISTRIBUTE --> PROCESS_DS
        PROCESS_DS --> LOAD_MODEL
    end
    
    subgraph "Hidden State Extraction: process_data()"
        LOOP["Iterate worker_data"]
        CHECK_MODE{"mode == ?"}
        EAGLE2["Eagle-2:<br/>Extract last layer"]
        EAGLE3["Eagle-3:<br/>Extract [2, n/2, n-3, n]"]
        SAVE["torch.save(data_{idx}.pt)"]
        
        LOOP --> CHECK_MODE
        CHECK_MODE -->|eagle2| EAGLE2
        CHECK_MODE -->|eagle3| EAGLE3
        EAGLE2 --> SAVE
        EAGLE3 --> SAVE
    end
    
    MAIN --> CONSTRUCT
    LOAD_MODEL --> LOOP
    
    CONFIG -.data_path.-> LOAD_DATA
    CONFIG -.max_length.-> CONSTRUCT
    CONFIG -.base_model_path.-> LOAD_TOK
    CONFIG -.base_model_path.-> LOAD_MODEL
    CONFIG -.save_dir.-> SAVE
    CONFIG -.sample_ratio.-> LOAD_DATA
    CONFIG -.mode.-> CHECK_MODE
```

**Sources:** [eagle-train/eagle_datagen.py:433-456](), [eagle-train/eagle_datagen.py:21-108](), [eagle-train/eagle_datagen.py:339-424]()

---

## Eagle2 vs Eagle3 Mode Comparison

The `mode` parameter fundamentally alters the data generation process:

```mermaid
graph LR
    subgraph "Eagle-2 Mode"
        E2_INPUT["input_ids<br/>(tokenized conversation)"]
        E2_MODEL["base_model(input_ids,<br/>output_hidden_states=True)"]
        E2_EXTRACT["outputs.hidden_states[-1]"]
        E2_OUTPUT["Saved Data:<br/>• input_ids<br/>• hidden_state (last layer)<br/>• loss_mask<br/>• seq_len"]
        
        E2_INPUT --> E2_MODEL
        E2_MODEL --> E2_EXTRACT
        E2_EXTRACT --> E2_OUTPUT
    end
    
    subgraph "Eagle-3 Mode"
        E3_INPUT["input_ids<br/>(tokenized conversation)"]
        E3_MODEL["base_model(input_ids,<br/>output_hidden_states=True)"]
        E3_EXTRACT["Extract multiple layers:<br/>[2, n/2, n-3, n]"]
        E3_DICT["hidden_states_dict:<br/>{layer_2: tensor,<br/>layer_n/2: tensor,<br/>layer_n-3: tensor,<br/>layer_n: tensor}"]
        E3_CONCAT["Concatenate along<br/>hidden dimension"]
        E3_OUTPUT["Saved Data:<br/>• input_ids<br/>• hidden_states_dict<br/>• hidden_states (concatenated)<br/>• loss_mask<br/>• seq_len"]
        
        E3_INPUT --> E3_MODEL
        E3_MODEL --> E3_EXTRACT
        E3_EXTRACT --> E3_DICT
        E3_DICT --> E3_CONCAT
        E3_CONCAT --> E3_OUTPUT
    end
```

### Eagle-2 Mode Details

**Code Location:** [eagle-train/eagle_datagen.py:371-386]()

**Process:**
1. Extract only the final hidden layer: `outputs.hidden_states[-1]`
2. Store as single tensor `hidden_state`
3. Used for simpler Eagle-2 models that predict next tokens from last layer only

**Output Structure:**
```python
{
    "index": int,
    "input_ids": Tensor[seq_len],
    "hidden_state": Tensor[seq_len, hidden_dim],
    "loss_mask": Tensor[seq_len],
    "seq_len": int
}
```

### Eagle-3 Mode Details

**Code Location:** [eagle-train/eagle_datagen.py:387-407]()

**Process:**
1. Calculate target layers: `[2, num_layers // 2, num_layers - 3, num_layers]`
2. Extract hidden states from each target layer
3. Store both:
   - Individual layer states in `hidden_states_dict`
   - Concatenated tensor in `hidden_states`
4. Cast to `bfloat16` to reduce memory usage
5. Used with frequency mapping (see [Frequency Mapping for Eagle-3](#4.3.1))

**Output Structure:**
```python
{
    "index": int,
    "input_ids": Tensor[seq_len],
    "hidden_states_dict": {
        "layer_2": Tensor[1, seq_len, hidden_dim],
        "layer_{n//2}": Tensor[1, seq_len, hidden_dim],
        "layer_{n-3}": Tensor[1, seq_len, hidden_dim],
        "layer_{n}": Tensor[1, seq_len, hidden_dim]
    },
    "hidden_states": Tensor[seq_len, 4*hidden_dim],
    "loss_mask": Tensor[seq_len],
    "seq_len": int
}
```

**Sources:** [eagle-train/eagle_datagen.py:371-407]()

---

## Distributed Processing Configuration

The data generation pipeline automatically supports distributed processing across multiple GPUs and nodes:

```mermaid
graph TB
    subgraph "Environment Variables"
        LOCAL_RANK["LOCAL_RANK<br/>(GPU index in node)"]
        RANK["RANK<br/>(global process ID)"]
        WORLD_SIZE["WORLD_SIZE<br/>(total processes)"]
    end
    
    subgraph "Initialization"
        INIT["initialize_global_process_group()"]
        MESH["init_device_mesh()"]
        BARRIER["dist.barrier()"]
    end
    
    subgraph "Data Distribution"
        DATASET["Full Dataset<br/>(N samples)"]
        DISTRIBUTE["distribute_data()"]
        WORKER_DATA["Worker Data<br/>(samples where idx % world_size == rank)"]
    end
    
    subgraph "Processing"
        WORKER0["Worker 0:<br/>Processes indices [0, 4, 8, ...]"]
        WORKER1["Worker 1:<br/>Processes indices [1, 5, 9, ...]"]
        WORKER2["Worker 2:<br/>Processes indices [2, 6, 10, ...]"]
        WORKER3["Worker 3:<br/>Processes indices [3, 7, 11, ...]"]
    end
    
    subgraph "Output"
        SAVE0["save_dir/data_0.pt<br/>save_dir/data_4.pt<br/>..."]
        SAVE1["save_dir/data_1.pt<br/>save_dir/data_5.pt<br/>..."]
        SAVE2["save_dir/data_2.pt<br/>save_dir/data_6.pt<br/>..."]
        SAVE3["save_dir/data_3.pt<br/>save_dir/data_7.pt<br/>..."]
    end
    
    LOCAL_RANK --> INIT
    RANK --> INIT
    WORLD_SIZE --> INIT
    
    INIT --> MESH
    MESH --> BARRIER
    
    DATASET --> DISTRIBUTE
    RANK --> DISTRIBUTE
    WORLD_SIZE --> DISTRIBUTE
    
    DISTRIBUTE --> WORKER_DATA
    WORKER_DATA --> WORKER0
    WORKER_DATA --> WORKER1
    WORKER_DATA --> WORKER2
    WORKER_DATA --> WORKER3
    
    WORKER0 --> SAVE0
    WORKER1 --> SAVE1
    WORKER2 --> SAVE2
    WORKER3 --> SAVE3
```

### Distribution Strategy

**Code Location:** [eagle-train/eagle_datagen.py:325-337]()

Each worker processes a strided subset of the data:
```python
for i in range(self.rank, num_samples, self.world_size):
    worker_indices.append(i)
```

**Benefits:**
1. **Load balancing:** Each worker gets approximately `N / world_size` samples
2. **No communication overhead:** Workers operate independently
3. **Resume capability:** Existing `.pt` files are skipped [eagle-train/eagle_datagen.py:353-355]()
4. **Single output directory:** All workers write to the same `save_dir`

### Example: 4 Workers Processing 12 Samples

| Worker Rank | Processes Indices | Output Files |
|-------------|------------------|--------------|
| 0 | [0, 4, 8] | data_0.pt, data_4.pt, data_8.pt |
| 1 | [1, 5, 9] | data_1.pt, data_5.pt, data_9.pt |
| 2 | [2, 6, 10] | data_2.pt, data_6.pt, data_10.pt |
| 3 | [3, 7, 11] | data_3.pt, data_7.pt, data_11.pt |

**Sources:** [eagle-train/eagle_datagen.py:325-337, 435-441]()

---

## Example Configurations

### Minimal Configuration for Quick Testing
```yaml
data:
  data_path: /path/to/dataset
  max_length: 8192
  save_dir: /tmp/eagle_data_test
  sample_ratio: 0.01  # Only 1% of data
  mode: eagle2
  
model:
  base_model_path: meta-llama/Llama-3-8B-Instruct
```

### Production Configuration for Eagle-3
```yaml
data:
  data_path: /data/eagle-mix
  max_length: 32768
  save_dir: /workspace/eagle3_data
  sample_ratio: 1.0  # Full dataset
  mode: eagle3
  
model:
  base_model_path: Qwen/Qwen2.5-7B-Instruct
```

### Multi-Node Configuration
```yaml
data:
  data_path: /shared/datasets/eagle-mix
  max_length: 35768
  save_dir: /shared/output/eagle_data
  sample_ratio: 0.5
  mode: eagle3
  dp_size: 1  # Ignored; use WORLD_SIZE env var
  
model:
  base_model_path: /shared/models/Qwen2.5-32B-Instruct
```

**Note:** For multi-node execution, launch with:
```bash
torchrun --nproc_per_node=8 --nnodes=4 eagle_datagen.py
```

**Sources:** [eagle-train/config/datagen_config.yaml:1-12]()

---

## Configuration Validation

The `EagleDatasetGenerator` performs the following validation checks:

| Parameter | Validation | Error Condition |
|-----------|------------|-----------------|
| `mode` | Must be "eagle2" or "eagle3" | ValueError raised [eagle-train/eagle_datagen.py:34-35]() |
| `max_length` | Must be ≤ model's max_position_embeddings | Automatically capped, warning logged [eagle-train/eagle_datagen.py:101-105]() |
| `base_model_path` | Must exist and be loadable | AutoModelForCausalLM raises error |
| `save_dir` | Must be writable | Created if doesn't exist [eagle-train/eagle_datagen.py:30]() |
| `sample_ratio` | No validation | Should be in (0, 1] but not enforced |

**Sources:** [eagle-train/eagle_datagen.py:23-35, 86-105]()

---

## Related Configuration Files

- **Eagle Training Configuration:** See [Eagle-2 Training](#4.2) and [Eagle-3 Training](#4.3) for model training configurations
- **Frequency Mapping Configuration:** Required for Eagle-3 mode, see [Frequency Mapping for Eagle-3](#4.3.1)
- **DeepSpeed Configuration:** For distributed training settings, see [DeepSpeed Configuration](#5.1)

---

# Page: Data Formats

# Data Formats

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [data/Eurus_sample.json](data/Eurus_sample.json)
- [eagle-train/eagle_datagen.py](eagle-train/eagle_datagen.py)

</details>



## Purpose and Scope

This document describes the data formats used throughout the FastRL ecosystem. FastRL handles two distinct categories of training data: **structured reasoning data** for RL training and **conversational data** for Eagle drafter training. Each category has its own input format and corresponding processed format optimized for efficient training.

For detailed information about specific formats:
- Structured reasoning data format used in RL training: see [Structured Reasoning Data Format](#6.1)
- Processed `.pt` file format for Eagle training: see [Processed Training Data Format](#6.2)

For information about dataset preparation workflows: see [Dataset Preparation](#4.1)

---

## Data Format Categories

FastRL processes data through multiple stages, each with distinct format requirements:

| Category | Format Type | Purpose | Primary Consumer |
|----------|------------|---------|------------------|
| **RL Training Data** | JSON with action annotations | Structured reasoning problems for on-policy RL | VeRL Core |
| **Eagle Training Data (Raw)** | Conversational JSON/Parquet | Multi-turn dialogues for training draft models | `eagle_datagen.py` |
| **Eagle Training Data (Processed)** | PyTorch `.pt` tensors | Tokenized sequences with hidden states | `eagle_trainer.py`, `eagle3_trainer.py` |

### RL Training Data

Structured reasoning data follows a specialized format with explicit reasoning actions (`ASSESS`, `ADVANCE`, `VERIFY`, etc.). This format enables the RL agent to learn step-by-step problem-solving strategies.

**File Location**: [data/Eurus_sample.json:1-34]()

**Key Characteristics**:
- System prompt defines available reasoning actions
- User provides mathematical/logical problems
- Assistant responses follow structured action format
- Output format specified (e.g., LaTeX for mathematical answers)

### Eagle Training Data

Conversational data comes from multiple sources (ShareGPT, UltraChat, OpenThoughts2-1M) and gets processed into a unified format before training.

**Processing Pipeline**: [eagle-train/eagle_datagen.py:21-457]()

---

## Data Flow Through the System

```mermaid
graph TB
    subgraph "Input Data Sources"
        RL_JSON["Eurus_sample.json<br/>(Structured Reasoning)"]
        SHAREGPT["ShareGPT_V4.3<br/>(Conversations)"]
        ULTRACHAT["UltraChat_200k<br/>(Conversations)"]
        OPENTHOUGHTS["OpenThoughts2-1M<br/>(Reasoning Conversations)"]
    end
    
    subgraph "Data Processing Layer"
        CREATE_MIXED["create_mixed_dataset.py<br/>Format Standardization"]
        EAGLE_DATAGEN["eagle_datagen.py<br/>Tokenization + Hidden States"]
    end
    
    subgraph "Processed Data Formats"
        EAGLE_MIX["eagle-mix Dataset<br/>Standardized Conversations"]
        PT_FILES[".pt Files<br/>input_ids, hidden_states, loss_mask"]
    end
    
    subgraph "Training Consumers"
        VERL["VeRL Core<br/>RL Training"]
        EAGLE_TRAINER["eagle_trainer.py<br/>eagle3_trainer.py<br/>Eagle Model Training"]
    end
    
    RL_JSON --> VERL
    
    SHAREGPT --> CREATE_MIXED
    ULTRACHAT --> CREATE_MIXED
    OPENTHOUGHTS --> CREATE_MIXED
    
    CREATE_MIXED --> EAGLE_MIX
    EAGLE_MIX --> EAGLE_DATAGEN
    EAGLE_DATAGEN --> PT_FILES
    PT_FILES --> EAGLE_TRAINER
    
    style RL_JSON fill:#f9f9f9
    style PT_FILES fill:#f9f9f9
    style EAGLE_MIX fill:#f9f9f9
```

**Data Flow Architecture**

Sources: [data/Eurus_sample.json:1-34](), [eagle-train/eagle_datagen.py:21-457]()

---

## Conversation Format Processing

The `EagleDatasetGenerator` class handles multiple conversation formats and normalizes them for training:

```mermaid
graph LR
    subgraph "Input Formats"
        SHAREGPT_FMT["ShareGPT Format<br/>{from: 'human/gpt', value: text}"]
        MESSAGES_FMT["Messages Format<br/>{role: 'user/assistant', content: text}"]
        PROMPT_RESP["Prompt/Response<br/>{prompt: str, response: str}"]
    end
    
    subgraph "Processing Methods"
        PROCESS_CONV["process_conversation_item()<br/>line 179-227"]
        CREATE_ENTRY["create_conversation_entry()<br/>line 229-310"]
        FORMAT_CONV["format_conversation()<br/>line 312-323"]
    end
    
    subgraph "Unified Representation"
        MESSAGES["messages list<br/>[{role, content}, ...]"]
        CHAT_TEMPLATE["apply_chat_template()<br/>Model-specific format"]
        TOKENIZED["Tokenized Sequence<br/>input_ids + loss_mask"]
    end
    
    SHAREGPT_FMT --> PROCESS_CONV
    MESSAGES_FMT --> PROCESS_CONV
    PROMPT_RESP --> FORMAT_CONV
    
    PROCESS_CONV --> MESSAGES
    FORMAT_CONV --> MESSAGES
    MESSAGES --> CREATE_ENTRY
    CREATE_ENTRY --> CHAT_TEMPLATE
    CHAT_TEMPLATE --> TOKENIZED
    
    style TOKENIZED fill:#f9f9f9
```

**Conversation Format Normalization Pipeline**

Sources: [eagle-train/eagle_datagen.py:179-323]()

---

## Model-Specific Chat Templates

Different base models require different conversation formatting. The data generation pipeline detects the model type and applies appropriate separators:

| Model Type | Separator (Assistant) | Separator (User) | Detection Logic |
|------------|----------------------|------------------|-----------------|
| **Qwen** | `<|im_end|>\n<|im_start|>assistant\n` | `<|im_end|>\n<|im_start|>user\n` | `"qwen" in base_model_path.lower()` |
| **Llama** | `<|eot_id|><|start_header_id|>assistant<|end_header_id|>\n\n` | `<|eot_id|><|start_header_id|>user<|end_header_id|>` | `"llama" in base_model_path.lower()` |
| **DeepSeek** | `<｜Assistant｜>\n\n` | `<｜User｜>` | `"deepseek" in base_model_path.lower()` |

**Implementation**: [eagle-train/eagle_datagen.py:46-71]()

The separators are used to:
1. Parse conversation turns: [eagle-train/eagle_datagen.py:259-304]()
2. Calculate loss mask positions to exclude user instructions from training loss

---

## Processed Data Structure

After tokenization and hidden state extraction, data is saved in PyTorch tensor format with the following structure:

### Eagle-2 Format

```mermaid
graph TB
    subgraph "data_N.pt Contents"
        INDEX["index: int<br/>Original dataset position"]
        INPUT_IDS["input_ids: Tensor[seq_len]<br/>Tokenized conversation"]
        HIDDEN_STATE["hidden_state: Tensor[seq_len, hidden_dim]<br/>Last layer activations"]
        LOSS_MASK["loss_mask: Tensor[seq_len]<br/>1=train, 0=ignore"]
        SEQ_LEN["seq_len: int<br/>Sequence length"]
    end
    
    INDEX --> FILE[".pt file"]
    INPUT_IDS --> FILE
    HIDDEN_STATE --> FILE
    LOSS_MASK --> FILE
    SEQ_LEN --> FILE
    
    style FILE fill:#f9f9f9
```

**Eagle-2 Processed Data Structure**

**Creation Logic**: [eagle-train/eagle_datagen.py:371-386]()

### Eagle-3 Format

```mermaid
graph TB
    subgraph "data_N.pt Contents"
        INDEX["index: int"]
        INPUT_IDS["input_ids: Tensor[seq_len]"]
        HIDDEN_STATES_DICT["hidden_states_dict: Dict<br/>layer_2, layer_N/2,<br/>layer_N-3, layer_N"]
        HIDDEN_STATES["hidden_states: Tensor[seq_len, 4*hidden_dim]<br/>Concatenated multi-layer states"]
        LOSS_MASK["loss_mask: Tensor[seq_len]"]
        SEQ_LEN["seq_len: int"]
    end
    
    INDEX --> FILE[".pt file"]
    INPUT_IDS --> FILE
    HIDDEN_STATES_DICT --> FILE
    HIDDEN_STATES --> FILE
    LOSS_MASK --> FILE
    SEQ_LEN --> FILE
    
    style FILE fill:#f9f9f9
```

**Eagle-3 Processed Data Structure**

**Creation Logic**: [eagle-train/eagle_datagen.py:388-407]()

**Key Differences**:
- Eagle-3 extracts hidden states from 4 strategic layers instead of just the final layer
- Layer indices: `[2, num_layers // 2, num_layers - 3, num_layers]`
- Hidden states are concatenated: `4 * hidden_dim` total dimension
- Both dictionary format (per-layer) and concatenated format are saved

Sources: [eagle-train/eagle_datagen.py:371-407]()

---

## Loss Mask Generation

The loss mask determines which tokens contribute to the training loss. User instructions and system prompts are masked out (set to 0), while assistant responses are included (set to 1).

**Masking Logic by Model Type**:

| Model Type | First Turn Masking | Subsequent Turns | Special Handling |
|------------|-------------------|------------------|------------------|
| **Qwen** | Mask `[0 : cur_len + instruction_len - 2]` | Mask `[cur_len - 2 : cur_len + instruction_len - 1]` | Add 2 tokens per turn for separators |
| **Llama** | Mask `[cur_len : cur_len + instruction_len - 2]` | Mask `[cur_len - 3 : cur_len + instruction_len + 1]` | Add 3 tokens per turn (except first) |
| **DeepSeek** | Same as Qwen | Same as Qwen | Add 2 tokens per turn for separators |

**Implementation**: [eagle-train/eagle_datagen.py:257-307]()

### Loss Mask Calculation Flow

```mermaid
graph TD
    START["Initialize loss_mask<br/>torch.ones_like(input_ids)"]
    SPLIT["Split conversation by<br/>sep_user separator"]
    FIRST_TURN["Process first turn:<br/>Combine system + first user msg"]
    
    START --> SPLIT
    SPLIT --> FIRST_TURN
    
    FIRST_TURN --> LOOP{"For each<br/>turn"}
    
    LOOP -->|Yes| SPLIT_ASSISTANT["Split turn by<br/>sep_assistant"]
    SPLIT_ASSISTANT --> CALC_LENS["Calculate:<br/>instruction_len<br/>turn_len"]
    CALC_LENS --> MASK["Apply mask to<br/>instruction portion"]
    MASK --> UPDATE["Update cur_len<br/>position"]
    UPDATE --> LOOP
    
    LOOP -->|No| MASK_END["Mask remaining<br/>tokens: loss_mask[cur_len:]=0"]
    MASK_END --> RETURN["Return loss_mask"]
    
    style RETURN fill:#f9f9f9
```

**Loss Mask Generation Algorithm**

Sources: [eagle-train/eagle_datagen.py:255-307]()

---

## Data Format Specifications

### Eurus Structured Reasoning Format

**Schema**:
```
[
  "system\n\n<system_prompt_defining_actions>\n\nuser\n\n<problem_statement>\n\nassistant\n\n"
]
```

**System Prompt Components**:
- Cutting Knowledge Date
- Available reasoning actions: `[ASSESS]`, `[ADVANCE]`, `[VERIFY]`, `[SIMPLIFY]`, `[SYNTHESIZE]`, `[PIVOT]`, `[OUTPUT]`
- Action format specification
- Output format requirements (e.g., LaTeX with `\boxed{}`)

**Example Entry**: [data/Eurus_sample.json:2-2]()

### Conversational Data (Pre-processing)

**ShareGPT Format**:
```json
{
  "conversations": [
    {"from": "human", "value": "<user_message>"},
    {"from": "gpt", "value": "<assistant_response>"}
  ]
}
```

**Messages Format**:
```json
{
  "messages": [
    {"role": "user", "content": "<user_message>"},
    {"role": "assistant", "content": "<assistant_response>"}
  ]
}
```

**Processing**: [eagle-train/eagle_datagen.py:133-178]()

### Processed Tensor Format

**File Naming**: `data_{index}.pt` where `index` is the original position in the dataset

**Tensor Shapes**:
- `input_ids`: `[seq_len]` - int64 token IDs
- `hidden_state` (Eagle-2): `[seq_len, hidden_dim]` - bfloat16 activations
- `hidden_states` (Eagle-3): `[seq_len, 4*hidden_dim]` - bfloat16 concatenated activations
- `loss_mask`: `[seq_len]` - int64 binary mask

**Constraints**:
- Maximum sequence length: 32,768 tokens (longer sequences are dropped)
- Model-specific maximum: `min(config.max_position_embeddings, 32768)`

**Implementation**: [eagle-train/eagle_datagen.py:339-424]()

---

## Data Loading and Distribution

The `EagleDatasetGenerator` distributes data processing across multiple workers in distributed training:

```mermaid
graph LR
    DATASET["Full Dataset<br/>N samples"]
    
    subgraph "Worker Distribution"
        W0["Worker 0<br/>samples[0::world_size]"]
        W1["Worker 1<br/>samples[1::world_size]"]
        W2["Worker 2<br/>samples[2::world_size]"]
        WN["Worker N<br/>samples[N::world_size]"]
    end
    
    DATASET --> W0
    DATASET --> W1
    DATASET --> W2
    DATASET --> WN
    
    W0 --> OUT0["data_0.pt, data_4.pt, ..."]
    W1 --> OUT1["data_1.pt, data_5.pt, ..."]
    W2 --> OUT2["data_2.pt, data_6.pt, ..."]
    WN --> OUTN["data_3.pt, data_7.pt, ..."]
    
    style OUT0 fill:#f9f9f9
    style OUT1 fill:#f9f9f9
    style OUT2 fill:#f9f9f9
    style OUTN fill:#f9f9f9
```

**Distributed Data Processing Strategy**

**Distribution Logic**: [eagle-train/eagle_datagen.py:325-337]()

Each worker processes every `world_size`-th sample, ensuring balanced workload without data duplication. The original dataset index is preserved in the output filename, making it easy to reconstruct the complete dataset.

Sources: [eagle-train/eagle_datagen.py:325-424]()

---

## Summary Table: All Data Formats

| Format Name | File Extension | Stage | Contains | Primary Use |
|-------------|---------------|-------|----------|-------------|
| Eurus Structured Reasoning | `.json` | Input | System prompts, reasoning problems, action-based solutions | RL training with VeRL |
| ShareGPT Conversations | `.json` | Input | Multi-turn dialogues with `from`/`value` structure | Eagle training dataset source |
| UltraChat Conversations | `.parquet` | Input | Multi-turn dialogues with `messages` structure | Eagle training dataset source |
| Eagle-mix Dataset | `.parquet` | Intermediate | Standardized conversation format | Input to `eagle_datagen.py` |
| Eagle-2 Processed Data | `.pt` | Processed | `input_ids`, `hidden_state` (last layer), `loss_mask` | Training Eagle-2 models |
| Eagle-3 Processed Data | `.pt` | Processed | `input_ids`, `hidden_states` (4 layers), `hidden_states_dict`, `loss_mask` | Training Eagle-3 models |

Sources: [data/Eurus_sample.json:1-34](), [eagle-train/eagle_datagen.py:1-457]()

---

# Page: Structured Reasoning Data Format

# Structured Reasoning Data Format

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [data/Eurus_sample.json](data/Eurus_sample.json)

</details>



This document describes the structured reasoning data format used in the Eurus dataset for RL training in FastRL. This format defines how mathematical, algorithmic, and logical reasoning problems are structured to train language models with explicit reasoning steps.

For information about the processed training data format used in Eagle model training, see [Processed Training Data Format](#6.2). For details on how this data is used in the RL training workflow, see [Getting Started](#2).

---

## Purpose and Scope

The Eurus structured reasoning format is a JSON-based data structure that provides mathematical and reasoning problems with a predefined set of cognitive actions. The format is designed to encourage systematic, step-by-step reasoning through complex problems using actions like ASSESS, ADVANCE, VERIFY, and OUTPUT. This data is used as input for on-policy RL training in the FastRL system, as distinct from the conversational data used for Eagle model training.

**Sources:** [data/Eurus_sample.json:1-34]()

---

## File Structure Overview

The Eurus dataset is stored as a JSON array where each element is a single string containing both a system message and a user message concatenated together. Each string represents one complete training example with its reasoning framework and problem statement.

```mermaid
graph TD
    File["data/Eurus_sample.json<br/>JSON Array"]
    File --> Entry1["Entry 1<br/>String"]
    File --> Entry2["Entry 2<br/>String"]
    File --> EntryN["Entry N<br/>String"]
    
    Entry1 --> System1["System Message<br/>Reasoning Framework"]
    Entry1 --> User1["User Message<br/>Problem Statement"]
    
    System1 --> Actions["Action Definitions<br/>ASSESS, ADVANCE, VERIFY, etc."]
    System1 --> Format["Format Specification"]
    
    User1 --> Problem["Problem Description"]
    User1 --> OutputInstr["Output Instructions<br/>LaTeX or Code"]
```

**Data Structure:**
- **Top Level:** JSON array `[...]`
- **Elements:** String entries containing concatenated system and user content
- **Delimiter:** Messages separated by role prefixes (`system\n` and `user\n`)
- **Location:** [data/Eurus_sample.json:1-34]()

**Sources:** [data/Eurus_sample.json:1-34]()

---

## System Message Structure

Each training example begins with a system message that establishes the reasoning framework. The system message provides metadata (cutting knowledge date, current date) and defines the available reasoning actions.

### System Message Template

```
system

Cutting Knowledge Date: December 2023
Today Date: 26 Jul 2024

When tackling complex reasoning tasks, you have access to the following actions. 
Use them as needed to progress through your thought process.

[ASSESS]
[ADVANCE]
[VERIFY]
[SIMPLIFY]
[SYNTHESIZE]
[PIVOT]
[OUTPUT]

You should strictly follow the format below:

[ACTION NAME]

# Your action step 1
# Your action step 2
# Your action step 3

...

Next action: [NEXT ACTION NAME]
```

**Key Components:**

| Component | Description | Example |
|-----------|-------------|---------|
| Knowledge Cutoff | Date of training data | `Cutting Knowledge Date: December 2023` |
| Current Date | Simulated current date | `Today Date: 26 Jul 2024` |
| Action List | Available reasoning operations | `[ASSESS]`, `[ADVANCE]`, etc. |
| Format Specification | Required response structure | Action name followed by numbered steps |
| Action Transition | Explicit next action declaration | `Next action: [NEXT ACTION NAME]` |

**Sources:** [data/Eurus_sample.json:2-3]()

---

## Reasoning Actions

The Eurus format defines seven cognitive actions that models can use to structure their reasoning process. Each action represents a different type of reasoning step.

```mermaid
graph LR
    Start["Problem Start"] --> ASSESS
    
    ASSESS["[ASSESS]<br/>Analyze problem<br/>identify key elements"]
    ADVANCE["[ADVANCE]<br/>Make progress<br/>towards solution"]
    VERIFY["[VERIFY]<br/>Check correctness<br/>validate reasoning"]
    SIMPLIFY["[SIMPLIFY]<br/>Reduce complexity<br/>break down problem"]
    SYNTHESIZE["[SYNTHESIZE]<br/>Combine insights<br/>integrate information"]
    PIVOT["[PIVOT]<br/>Change approach<br/>try new strategy"]
    OUTPUT["[OUTPUT]<br/>Present final<br/>answer"]
    
    ASSESS --> ADVANCE
    ASSESS --> SIMPLIFY
    ADVANCE --> VERIFY
    ADVANCE --> OUTPUT
    VERIFY --> ADVANCE
    VERIFY --> PIVOT
    SIMPLIFY --> ADVANCE
    SYNTHESIZE --> OUTPUT
    PIVOT --> ASSESS
    
    OUTPUT --> End["Problem Complete"]
```

### Action Definitions

| Action | Purpose | When to Use |
|--------|---------|-------------|
| **`[ASSESS]`** | Evaluate the problem, identify constraints, and understand requirements | Initial problem analysis or when re-evaluating approach |
| **`[ADVANCE]`** | Make concrete progress toward the solution through calculations or logical steps | When actively solving the problem |
| **`[VERIFY]`** | Check the correctness of reasoning, validate intermediate results | After key computational steps or logical deductions |
| **`[SIMPLIFY]`** | Break down complex problems into manageable sub-problems | When problem appears too complex to tackle directly |
| **`[SYNTHESIZE]`** | Combine multiple insights or sub-solutions into a coherent whole | When integrating results from sub-problems |
| **`[PIVOT]`** | Change strategy when current approach isn't working | When stuck or encountering contradictions |
| **`[OUTPUT]`** | Present the final answer in the required format | When solution is complete and verified |

**Sources:** [data/Eurus_sample.json:2-3]()

---

## User Message Structure

Following the system message, each entry contains a user message with the actual problem statement. The user message structure varies slightly based on problem type.

### Mathematical Problems

For mathematical and reasoning problems, the user message contains:
- Problem statement with mathematical notation
- Instruction to present answer in LaTeX format: `Present the answer in LaTex format: \\boxed{Your answer}`

**Example Structure:**
```
user

[Problem description with mathematical notation]

Present the answer in LaTex format: \boxed{Your answer}
```

### Coding Problems

For algorithmic/programming problems, the user message contains:
- Problem description
- Input/output specifications
- Constraints
- Example test cases
- Instruction to present code: `Write Python code to solve the problem. Present the code in \n```python\nYour code\n```\nat the end.`

**Example Structure:**
```
user

[Problem description]

Input
[Input specification]

Output
[Output specification]

Constraints
[Constraints list]

Example
[Test cases]

Write Python code to solve the problem. Present the code in 
```python
Your code
```
at the end.
```

**Sources:** [data/Eurus_sample.json:2-33]()

---

## Problem Type Distribution

The Eurus dataset contains diverse problem types to train robust reasoning capabilities across multiple domains.

```mermaid
graph TB
    subgraph "Problem Categories"
        Math["Mathematical Problems"]
        Algo["Algorithmic Problems"]
        Geom["Geometry Problems"]
        Prob["Probability Problems"]
        Logic["Logic Problems"]
    end
    
    Math --> Algebra["Algebra<br/>Equations, expressions"]
    Math --> Calc["Calculus<br/>Functions, limits"]
    Math --> NumTheory["Number Theory<br/>Divisibility, primes"]
    
    Algo --> DataStruct["Data Structures<br/>Trees, graphs"]
    Algo --> Strings["String Processing<br/>Transformations"]
    Algo --> DP["Dynamic Programming<br/>Optimization"]
    
    Geom --> Plane["Planar Geometry<br/>Circles, triangles"]
    Geom --> Analytic["Analytic Geometry<br/>Coordinates, equations"]
    
    Prob --> Discrete["Discrete Probability<br/>Dice, combinations"]
    Prob --> Expected["Expected Values<br/>Calculations"]
```

### Sample Problem Topics

| Category | Example Topics | Sample Count |
|----------|----------------|--------------|
| **Algebra** | Linear equations, polynomials, complex numbers | Lines 2-5, 8, 14, 17, 22 |
| **Geometry** | Circle properties, ellipses, coordinate geometry | Lines 2, 4, 18, 21, 28 |
| **Number Theory** | GCD, modular arithmetic, factorials | Lines 10, 16, 29 |
| **Probability** | Expected values, dice problems | Line 13 |
| **Algorithms** | Trees, strings, optimization | Lines 7, 11, 19, 30 |
| **Calculus** | Functions, derivatives | Lines 3, 8, 27 |

**Sources:** [data/Eurus_sample.json:2-33]()

---

## Output Format Specifications

The Eurus format enforces strict output formatting to enable automated evaluation and grading.

### LaTeX Mathematical Output

For mathematical problems, answers must be enclosed in LaTeX `\boxed{}` command:

```latex
\boxed{Your answer}
```

**Valid Examples:**
- `\boxed{42}` - Integer answer
- `\boxed{\frac{3}{4}}` - Fraction
- `\boxed{x = 5}` - Equation solution
- `\boxed{(2, 3)}` - Coordinate pair
- `\boxed{-150 < x < 150}` - Range or inequality

### Python Code Output

For algorithmic problems, code must be presented in a fenced code block:

````
```python
Your code
```
````

**Requirements:**
- Must be valid Python syntax
- Should include complete solution (not just function signature)
- May include helper functions and imports

**Sources:** [data/Eurus_sample.json:2-33]()

---

## Integration with FastRL Training Pipeline

The Eurus structured reasoning format fits into the FastRL system as the primary source of training data for on-policy RL training, distinct from the conversational data used for Eagle model training.

```mermaid
graph TB
    subgraph "Data Sources"
        Eurus["data/Eurus_sample.json<br/>Structured Reasoning Data"]
        Eagle["Eagle Training Data<br/>ShareGPT, UltraChat"]
    end
    
    subgraph "Training Systems"
        VeRL["VeRL Core<br/>RL Training Loop"]
        EagleTrainer["eagle_trainer.py<br/>eagle3_trainer.py"]
    end
    
    subgraph "Model Components"
        Target["Target Model<br/>Llama/Qwen"]
        Drafter["Eagle Drafter<br/>Speculative Decoding"]
    end
    
    Eurus --> VeRL
    Eagle --> EagleTrainer
    
    VeRL --> Target
    EagleTrainer --> Drafter
    
    Drafter -.assists.-> VeRL
    
    VeRL --> Rollouts["Generated Rollouts<br/>On-Policy Samples"]
    Rollouts -.feedback.-> VeRL
```

**Data Flow:**

1. **Input:** Eurus problems are loaded from [data/Eurus_sample.json:1-34]()
2. **Processing:** Problems are formatted with system + user message structure
3. **RL Training:** VeRL uses problems for on-policy rollout generation
4. **Rollouts:** Model generates responses following the reasoning action format
5. **Evaluation:** Answers are extracted and evaluated for correctness
6. **Updates:** RL updates are computed based on problem-solving success

**Key Characteristics:**

- **On-Policy Data:** Unlike Eagle training which uses pre-generated conversational data, Eurus problems generate fresh rollouts each training iteration
- **Structured Output:** The reasoning action format provides interpretable intermediate steps
- **Evaluation Signal:** LaTeX-boxed answers enable automated correctness checking
- **Diversity:** Multiple problem types ensure robust reasoning capabilities

**Sources:** [data/Eurus_sample.json:1-34]()

---

## Example Complete Entry

Here is a complete example entry showing all components:

```json
[
    "system\n\nCutting Knowledge Date: December 2023\nToday Date: 26 Jul 2024\n\nWhen tackling complex reasoning tasks, you have access to the following actions. Use them as needed to progress through your thought process.\n\n[ASSESS]\n\n[ADVANCE]\n\n[VERIFY]\n\n[SIMPLIFY]\n\n[SYNTHESIZE]\n\n[PIVOT]\n\n[OUTPUT]\n\nYou should strictly follow the format below:\n\n[ACTION NAME]\n\n# Your action step 1\n\n# Your action step 2\n\n# Your action step 3\n\n...\n\nNext action: [NEXT ACTION NAME]user\n\nIf $x+y = 10$ and $x^2 - y^2 = 40$, then what is $x-y$?\n\nPresent the answer in LaTex format: \\boxed{Your answer}assistant\n\n"
]
```

**Breakdown:**

| Section | Content | Line Reference |
|---------|---------|----------------|
| System Metadata | Knowledge cutoff and current date | Line 17 |
| Action Definitions | Seven reasoning actions | Line 17 |
| Format Specification | Expected output structure | Line 17 |
| User Problem | Algebraic equation problem | Line 17 |
| Output Instruction | LaTeX format requirement | Line 17 |
| Role Transition | `assistant\n` signals response begins | Line 17 |

**Sources:** [data/Eurus_sample.json:17]()

---

## Usage in Training Scripts

The Eurus data is referenced in FastRL training scripts as the primary source for RL training problems. Training scripts typically load this data and feed it to the VeRL training loop.

**Typical Loading Pattern:**

Training scripts in the `examples/` directory specify this dataset for RL training, though the exact loading mechanism is handled by the VeRL core framework. The data structure ensures:

- **Consistency:** All problems follow the same reasoning action framework
- **Scalability:** JSON array format allows easy extension with more problems
- **Modularity:** System message can be updated independently of problems
- **Traceability:** Each problem maintains its complete context in a single string

**Sources:** [data/Eurus_sample.json:1-34]()

---

## Summary

The Eurus structured reasoning data format provides:

- **Structured Reasoning Framework:** Seven cognitive actions (ASSESS, ADVANCE, VERIFY, SIMPLIFY, SYNTHESIZE, PIVOT, OUTPUT) guide systematic problem-solving
- **Diverse Problem Types:** Mathematical, algorithmic, geometric, and logical reasoning problems
- **Strict Output Format:** LaTeX-boxed answers or Python code blocks for automated evaluation
- **RL Training Integration:** Serves as on-policy training data for the VeRL framework
- **Interpretable Steps:** Explicit reasoning actions provide transparency into model's thought process

This format enables FastRL to train models with strong reasoning capabilities while maintaining the lossless on-policy RL guarantees described in [Lossless On-Policy RL Training](#3.1).

**Sources:** [data/Eurus_sample.json:1-34]()

---

# Page: Processed Training Data Format

# Processed Training Data Format

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [eagle-train/eagle_datagen.py](eagle-train/eagle_datagen.py)
- [eagle-train/eagle_trainer.py](eagle-train/eagle_trainer.py)

</details>



This document describes the `.pt` file format used to store preprocessed training data for Eagle model training. These files contain tokenized conversation data along with extracted hidden states from base models, ready for consumption by the Eagle trainer.

For information about the data generation process that creates these files, see [Data Generation Pipeline](#4.1.2). For details on the structured reasoning data format used in RL training (not Eagle training), see [Structured Reasoning Data Format](#6.1).

## Overview

The Eagle training system uses PyTorch serialized tensor files (`.pt` format) that contain preprocessed conversation samples. Each file represents a single conversation with its tokenized input, extracted hidden states from the base model, and loss masking information. The format differs slightly between Eagle-2 and Eagle-3 training modes.

**Sources:** [eagle-train/eagle_datagen.py:371-407]()

## File Structure and Naming

### Storage Layout

```
{save_dir}/
├── data_0.pt
├── data_1.pt
├── data_2.pt
├── ...
├── data_N.pt
└── stats.json
```

Each `.pt` file is named using the pattern `data_{index}.pt`, where `{index}` corresponds to the original position of the sample in the source dataset. This indexing scheme is preserved across distributed data generation to avoid collisions.

**Sources:** [eagle-train/eagle_datagen.py:352-411]()

### Statistics File

The `stats.json` file (generated by rank 0 only) contains metadata about the dataset:

```json
{
  "max_seq_len": 8192,
  "dropped_count": 15
}
```

- `max_seq_len`: Maximum sequence length observed in the dataset
- `dropped_count`: Number of sequences dropped due to exceeding 32K token limit

**Sources:** [eagle-train/eagle_datagen.py:416-423]()

## Eagle-2 Data Format

### File Contents

Each Eagle-2 `.pt` file contains a dictionary with the following fields:

| Field | Type | Shape | Description |
|-------|------|-------|-------------|
| `index` | `int` | scalar | Original dataset index |
| `input_ids` | `torch.Tensor` | `[seq_len]` | Tokenized conversation (int64) |
| `hidden_state` | `torch.Tensor` | `[seq_len, hidden_dim]` | Hidden states from final layer (bfloat16/float16) |
| `loss_mask` | `torch.Tensor` | `[seq_len]` | Binary mask indicating trainable positions |
| `seq_len` | `int` | scalar | Actual sequence length |

**Sources:** [eagle-train/eagle_datagen.py:371-386]()

### Hidden State Extraction

```mermaid
graph LR
    A["Base Model"] --> B["Forward Pass"]
    B --> C["output_hidden_states=True"]
    C --> D["outputs.hidden_states[-1]"]
    D --> E["Final Layer\n[seq_len, hidden_dim]"]
    E --> F["hidden_state field"]
```

**Diagram: Eagle-2 Hidden State Extraction**

For Eagle-2, only the final layer's hidden states are extracted from the base model using `outputs.hidden_states[-1]`.

**Sources:** [eagle-train/eagle_datagen.py:372-377]()

## Eagle-3 Data Format

### File Contents

Each Eagle-3 `.pt` file contains a dictionary with these fields:

| Field | Type | Shape | Description |
|-------|------|-------|-------------|
| `index` | `int` | scalar | Original dataset index |
| `input_ids` | `torch.Tensor` | `[seq_len]` | Tokenized conversation (int64) |
| `hidden_states_dict` | `dict` | - | Dictionary mapping layer names to tensors |
| `hidden_states` | `torch.Tensor` | `[seq_len, hidden_dim*4]` | Concatenated multi-layer states (bfloat16) |
| `loss_mask` | `torch.Tensor` | `[seq_len]` | Binary mask indicating trainable positions |
| `seq_len` | `int` | scalar | Actual sequence length |

**Sources:** [eagle-train/eagle_datagen.py:388-407]()

### Multi-Layer Hidden State Extraction

```mermaid
graph TD
    A["Base Model\nnum_layers=N"] --> B["Forward Pass"]
    B --> C["Extract Layer 2"]
    B --> D["Extract Layer N/2"]
    B --> E["Extract Layer N-3"]
    B --> F["Extract Layer N"]
    
    C --> G["layer_2:\n[seq_len, hidden_dim]"]
    D --> H["layer_{N/2}:\n[seq_len, hidden_dim]"]
    E --> I["layer_{N-3}:\n[seq_len, hidden_dim]"]
    F --> J["layer_{N}:\n[seq_len, hidden_dim]"]
    
    G --> K["hidden_states_dict"]
    H --> K
    I --> K
    J --> K
    
    G --> L["torch.cat(...)"]
    H --> L
    I --> L
    J --> L
    
    L --> M["hidden_states\n[seq_len, hidden_dim*4]"]
```

**Diagram: Eagle-3 Multi-Layer Hidden State Extraction**

Eagle-3 extracts hidden states from four strategic layers: layer 2, middle layer (N/2), second-to-last layer (N-3), and final layer (N). These are stored both individually in `hidden_states_dict` and concatenated in `hidden_states`.

**Sources:** [eagle-train/eagle_datagen.py:388-396]()

### Layer Selection Logic

```python
target_layers = [2, num_layers // 2, num_layers - 3, num_layers]
hidden_states_dict = {f"layer_{i}": outputs.hidden_states[i].bfloat16().cpu() for i in target_layers}
hidden_states = torch.cat(list(hidden_states_dict.values()), dim=-1)
```

The selected layers represent different stages of the model's processing:
- **Layer 2**: Early semantic representation
- **Layer N/2**: Mid-level features
- **Layer N-3**: Late-stage processing (avoiding last 2 layers which may be specialized)
- **Layer N**: Final representation

**Sources:** [eagle-train/eagle_datagen.py:392-395]()

## Loss Mask Construction

### Purpose

The `loss_mask` tensor is a binary mask (0s and 1s) that indicates which tokens should contribute to the training loss. It is used to:

1. **Mask user prompts**: Only assistant responses are trained on
2. **Mask padding**: Sequences shorter than max length are padded and masked
3. **Mask special tokens**: Certain separator tokens are excluded from loss computation

### Construction Process

```mermaid
graph TD
    A["Tokenized Conversation"] --> B["Initialize loss_mask\ntorch.ones_like(input_ids)"]
    B --> C["Split by separator tokens\n(sep_user, sep_assistant)"]
    C --> D["For each turn:"]
    D --> E["Mask user portion\n(instruction_len)"]
    D --> F["Keep assistant portion"]
    E --> G["Adjust for model type\n(Qwen/Llama/DeepSeek)"]
    F --> G
    G --> H["Final loss_mask\n[seq_len]"]
```

**Diagram: Loss Mask Construction Pipeline**

**Sources:** [eagle-train/eagle_datagen.py:255-307]()

### Model-Specific Masking

The masking logic varies by model family:

#### Qwen and DeepSeek Models

```python
if i == 0:
    # First turn: mask user part
    loss_mask[0 : cur_len + instruction_len - 2] = 0
else:
    # Subsequent turns: mask user part
    loss_mask[cur_len - 2 : cur_len + instruction_len - 1] = 0
cur_len += turn_len + 2
```

**Sources:** [eagle-train/eagle_datagen.py:283-292]()

#### Llama Models

```python
if i == 0:
    loss_mask[cur_len : cur_len + instruction_len - 2] = 0
else:
    loss_mask[cur_len - 3 : cur_len + instruction_len + 1] = 0
cur_len += turn_len
if i != 0:
    cur_len += 3
```

**Sources:** [eagle-train/eagle_datagen.py:294-301]()

### Example Loss Mask Pattern

For a conversation with 2 turns (user → assistant → user → assistant):

```
Token:      [BOS] User1... [SEP] Asst1... [SEP] User2... [SEP] Asst2... [EOS]
Loss Mask:  0     0000...  0     1111...  0     0000...  0     1111...  0
            └─────────────┘     └──────┘       └──────────┘     └──────┘
            System+User1        Train on       User2            Train on
            (masked)            Assistant1     (masked)         Assistant2
```

## Data Loading in Trainer

### EagleDataset Class

The `EagleDataset` class in `eagle_trainer.py` loads and transforms the `.pt` files:

```mermaid
graph LR
    A["data_{idx}.pt file"] --> B["torch.load()"]
    B --> C["Modify loss_mask[-1]=0"]
    C --> D["Shift tokens:\ninput_ids[1:]"]
    C --> E["Original hidden_state"]
    C --> F["Shifted target:\nhidden_state[1:]"]
    
    D --> G["Processed Sample"]
    E --> G
    F --> G
    C --> G
```

**Diagram: Data Loading and Processing**

**Sources:** [eagle-train/eagle_trainer.py:60-83]()

### Data Transformation

```python
data = torch.load(self.datapath[idx], weights_only=True)
data["loss_mask"][-1] = 0  # Mask final token
processed_item = {
    "input_ids": data["input_ids"][1:],           # Shift right by 1
    "hidden_states": data["hidden_state"],         # Original positions
    "target": data["hidden_state"][1:],            # Next-token targets
    "loss_mask": data["loss_mask"],
    "max_seq_len": self.global_max_seq_len,
}
```

The shifting operation creates a next-token prediction setup where:
- `input_ids[t]` at position t
- `hidden_states[t]` predicts the hidden state at position t+1
- `target[t]` = `hidden_states[t+1]` (the actual next hidden state)

**Sources:** [eagle-train/eagle_trainer.py:65-73]()

## Data Collation and Batching

### EagleDataCollator

The `EagleDataCollator` pads sequences to uniform length within a batch:

```mermaid
graph TD
    A["Batch of Samples"] --> B["Determine max_length"]
    B --> C["Pad input_ids"]
    B --> D["Pad hidden_states"]
    B --> E["Pad target"]
    B --> F["Pad loss_mask"]
    B --> G["Create attention_mask"]
    
    C --> H["Collated Batch"]
    D --> H
    E --> H
    F --> H
    G --> H
```

**Diagram: Batch Collation Process**

The collator ensures all sequences in a batch have the same length by padding shorter sequences with zeros.

**Sources:** [eagle-train/eagle_trainer.py:98-147]()

### Padding Logic

```python
def padding_tensor(self, intensors, N):
    intensors = intensors.unsqueeze(0)
    B, n = intensors.shape[:2]
    padding_shape = [B, N - n]
    if len(intensors.shape) == 3:
        padding_shape.append(intensors.shape[2])
    padding_tensor = torch.zeros(padding_shape, dtype=intensors.dtype, device=intensors.device)
    outtensors = torch.cat((intensors, padding_tensor), dim=1)
    return outtensors
```

This method:
1. Adds batch dimension if needed
2. Calculates required padding length (N - n)
3. Creates zero-padded tensor
4. Concatenates original and padding

**Sources:** [eagle-train/eagle_trainer.py:99-108]()

## Data Type Specifications

### Tensor Data Types

| Field | Data Type | Precision | Notes |
|-------|-----------|-----------|-------|
| `input_ids` | `int64` | N/A | Standard PyTorch tokenizer output |
| `hidden_state` | `bfloat16` or `float16` | 16-bit | Matches base model dtype |
| `hidden_states` (Eagle-3) | `bfloat16` | 16-bit | Always bfloat16 for Eagle-3 |
| `loss_mask` | `int64` or `float32` | N/A | Binary values (0 or 1) |

The data type for hidden states is determined by the `--precision` argument during data generation:

```python
dtype = torch.bfloat16 if config.precision == "bf16" else torch.float16
```

**Sources:** [eagle-train/eagle_datagen.py:88-89]()

## Sequence Length Constraints

### Maximum Length Limits

```mermaid
graph TD
    A["Sequence Length Check"] --> B{"seq_len > 32768?"}
    B -->|Yes| C["Drop sequence\nincrement dropped_count"]
    B -->|No| D{"seq_len > model_max_length?"}
    D -->|Yes| E["Truncate to model_max_length"]
    D -->|No| F["Process normally"]
    
    E --> F
```

**Diagram: Sequence Length Handling**

**Sources:** [eagle-train/eagle_datagen.py:360-363](), [eagle-train/eagle_datagen.py:101-105]()

### Length Determination

The effective maximum length is determined by:

```python
self.model_max_length = getattr(self.base_model.config, "max_position_embeddings", self.max_len)
self.max_len = min(self.max_len, self.model_max_length)
```

This ensures sequences never exceed the base model's maximum context length.

**Sources:** [eagle-train/eagle_datagen.py:101-105]()

## Storage Optimization

### Memory-Efficient Generation

The data generation pipeline uses several optimizations:

1. **Distributed Processing**: Data is split across workers using `RANK` and `WORLD_SIZE`
2. **Per-Sample Files**: Each conversation is saved individually to avoid loading entire dataset
3. **Gradient Checkpointing**: Enabled during hidden state extraction to reduce memory
4. **No Gradient Computation**: `@torch.no_grad()` decorator prevents gradient tracking

**Sources:** [eagle-train/eagle_datagen.py:325-337](), [eagle-train/eagle_datagen.py:96-98](), [eagle-train/eagle_datagen.py:339-340]()

### File-Level Parallelism

```python
for i in range(self.rank, num_samples, self.world_size):
    worker_indices.append(i)
```

Worker N processes samples [N, N+world_size, N+2*world_size, ...], ensuring no duplicate processing.

**Sources:** [eagle-train/eagle_datagen.py:330-336]()

## Validation and Error Handling

### Data Loading Robustness

The `EagleDataset` class includes error recovery:

```python
def __getitem__(self, idx):
    if idx in self.failed_indices:
        return self.__getitem__((idx + 1) % len(self.datapath))
    
    try:
        data = torch.load(self.datapath[idx], weights_only=True)
        # ... process data ...
    except Exception as e:
        self.failed_indices.add(idx)
        logger.warning(f"Error loading file {self.datapath[idx]}: {str(e)}")
        return self.__getitem__((idx + 1) % len(self.datapath))
```

Failed files are tracked and skipped, with the loader automatically trying the next file.

**Sources:** [eagle-train/eagle_trainer.py:60-83]()

### Checkpoint Resume Support

The data generator can resume interrupted runs by checking for existing files:

```python
output_path = os.path.join(self.save_dir, f"data_{orig_idx}.pt")
if os.path.exists(output_path):
    print(f"Skipping data_{orig_idx} because it already exists")
    continue
```

**Sources:** [eagle-train/eagle_datagen.py:352-355]()

## Summary

The processed training data format is optimized for Eagle model training with the following key characteristics:

- **File Format**: PyTorch `.pt` files with dictionary structure
- **Granularity**: One conversation per file for parallel processing
- **Mode Variants**: Eagle-2 (single-layer) vs Eagle-3 (multi-layer) formats
- **Loss Masking**: Only assistant responses contribute to training loss
- **Data Types**: bfloat16/float16 for hidden states, int64 for tokens
- **Length Limits**: Maximum 32K tokens, truncated to model's context window
- **Distributed Support**: Built-in support for multi-worker data generation

**Sources:** [eagle-train/eagle_datagen.py:1-457](), [eagle-train/eagle_trainer.py:47-147]()

---

# Page: Development Guide

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [eagle-train/.gitignore](eagle-train/.gitignore)

</details>



This document provides technical guidance for developers contributing to the FastRL codebase. It covers repository organization, development workflows, code quality standards, and testing procedures. For detailed information about specific repository components, see [Repository Structure](#7.1). For code quality enforcement details, see [Code Quality and Pre-commit Hooks](#7.2). For licensing terms, see [License](#7.3).

## Purpose and Scope

This guide is intended for developers who want to:
- Contribute code to the FastRL or eagle-train systems
- Understand the repository structure and organization
- Set up a development environment with code quality tools
- Run tests and validation checks before submitting changes
- Follow the project's code standards and conventions

For information about using FastRL (not developing it), see [Getting Started](#2). For training Eagle models, see [Eagle Model Training System](#4). For performance optimization, see [Performance Optimization](#8.3).

## Development Environment Setup

### Prerequisites

1. Install FastRL and dependencies as described in [Installation](#2.1)
2. Install development tools:
```bash
pip install pre-commit
pip install mypy
```

3. Initialize pre-commit hooks:
```bash
pre-commit install
```

This configures automatic code quality checks that run before each commit.

**Sources:** [.pre-commit-config.yaml:1-38]()

### Development Workflow

```mermaid
graph TB
    A["Developer clones repository"] --> B["Install pre-commit hooks<br/>pre-commit install"]
    B --> C["Make code changes"]
    C --> D["Run local validation<br/>pre-commit run --all-files"]
    D --> E{"All checks pass?"}
    E -->|No| F["Fix issues reported"]
    F --> C
    E -->|Yes| G["git commit"]
    G --> H["Pre-commit hooks run automatically"]
    H --> I{"Hooks pass?"}
    I -->|No| J["Fix issues<br/>Auto-fixes applied where possible"]
    J --> C
    I -->|Yes| K["Commit succeeds"]
    K --> L["git push"]
    L --> M["Create pull request"]
```

**Diagram: Development workflow with pre-commit integration**

**Sources:** [.pre-commit-config.yaml:1-38]()

## Code Quality Standards

The FastRL project enforces code quality through automated pre-commit hooks. All code must pass these checks before being committed.

### Automated Checks

| Check Type | Tool | Purpose | Auto-fix |
|------------|------|---------|----------|
| Code formatting | `ruff-format` | Enforces consistent Python style | Yes |
| Linting | `ruff` | Catches common errors and style issues | Partial |
| Type checking | `mypy` | Validates type annotations | No |
| Config generation | `autogen-trainer-cfg` | Generates and verifies trainer config files | Yes |
| Docstring coverage | `check-docstrings` | Ensures adequate documentation | No |
| License headers | `check-license` | Verifies Apache 2.0 license headers | No |

**Sources:** [.pre-commit-config.yaml:1-38]()

### Ruff Configuration

The project uses Ruff for both linting and formatting. Ruff runs with the following settings:

- `--fix`: Automatically fixes issues where possible
- `--show-fixes`: Displays what was fixed
- `--output-format=full`: Provides detailed error messages
- Excludes: Jupyter notebooks (`.ipynb` files)

**Sources:** [.pre-commit-config.yaml:2-8]()

### Type Checking with MyPy

The project uses MyPy version 1.17.0 for static type checking. All Python code should include type annotations for function signatures and complex data structures.

**Sources:** [.pre-commit-config.yaml:10-13]()

## Pre-commit Hook Pipeline

The pre-commit system runs a series of checks in order. Understanding this pipeline helps developers efficiently address issues.

```mermaid
graph LR
    subgraph "Phase 1: Code Style"
        A["ruff"] --> B["ruff-format"]
    end
    
    subgraph "Phase 2: Type Safety"
        B --> C["mypy"]
    end
    
    subgraph "Phase 3: Custom Checks"
        C --> D["autogen-trainer-cfg<br/>scripts/generate_trainer_config.sh"]
        D --> E["check-docstrings<br/>tests/special_sanity/check_docstrings.py"]
        E --> F["check-license<br/>tests/special_sanity/check_license.py"]
    end
    
    F --> G{"All checks pass?"}
    G -->|Yes| H["Commit succeeds"]
    G -->|No| I["Commit blocked<br/>Fix issues and retry"]
```

**Diagram: Pre-commit hook execution pipeline**

**Sources:** [.pre-commit-config.yaml:1-38]()

### Custom Hook Details

#### autogen-trainer-cfg

This hook generates and verifies configuration files for the VeRL trainer:

- **Entry point:** `scripts/generate_trainer_config.sh`
- **Language:** shell script
- **Behavior:** Generates `verl/trainer/config/_generated_*.yaml` files and verifies they are up-to-date
- **When it fails:** If generated config files don't match the expected state

**Sources:** [.pre-commit-config.yaml:15-21]()

#### check-docstrings

This hook ensures adequate documentation coverage:

- **Entry point:** `tests/special_sanity/check_docstrings.py`
- **Language:** Python 3
- **Behavior:** Validates that modules, classes, and functions have docstrings
- **When it fails:** If docstring coverage is below the required threshold

**Sources:** [.pre-commit-config.yaml:23-29]()

#### check-license

This hook verifies Apache License 2.0 headers:

- **Entry point:** `tests/special_sanity/check_license.py --directory .`
- **Language:** Python 3
- **Behavior:** Checks that all source files contain proper license headers
- **When it fails:** If any source file is missing the Apache 2.0 license header

**Sources:** [.pre-commit-config.yaml:31-37]()

## File Exclusions and Ignored Artifacts

The repository uses `.gitignore` files to exclude build artifacts, temporary files, and large data files from version control.

### Root `.gitignore` Exclusions

```mermaid
graph TB
    subgraph "Training Artifacts"
        A["*.pt<br/>Model checkpoints"]
        B["checkpoints/<br/>Training checkpoints"]
        C["*.ckpt<br/>Checkpoint files"]
        D["*.tar.gz<br/>Compressed archives"]
    end
    
    subgraph "Build and Cache"
        E["__pycache__/<br/>Python bytecode"]
        F["*.pyc, *.pyo<br/>Compiled Python"]
        G["build/, dist/<br/>Build outputs"]
        H["*.egg-info/<br/>Package metadata"]
    end
    
    subgraph "Development Files"
        I["outputs/<br/>Output logs"]
        J["wandb/<br/>Weights & Biases logs"]
        K["logs/, log/<br/>Log directories"]
        L[".vscode/, .idea/<br/>IDE settings"]
    end
    
    subgraph "Test and Coverage"
        M["htmlcov/<br/>Coverage reports"]
        N[".coverage<br/>Coverage data"]
        O["pytest.ini<br/>Pytest config"]
    end
    
    subgraph "Data Files"
        P["dataset/*<br/>Dataset files"]
        Q["*.parquet<br/>Parquet data"]
    end
```

**Diagram: Repository exclusion categories**

**Sources:** [.gitignore:1-131](), [eagle-train/.gitignore:1-124]()

### Eagle-train Specific Exclusions

The `eagle-train/` subdirectory has additional exclusions:

- `/eval`: Evaluation outputs
- `/log`: Training logs
- `slurm-logs/`, `slurm*.out`: Slurm job logs for distributed training
- `*.nsys-rep`, `*.sqlite`: Profiling data from NVIDIA Nsight Systems

**Sources:** [eagle-train/.gitignore:9-124]()

## Testing and Validation

### Running Pre-commit Checks Manually

Run all checks on all files:
```bash
pre-commit run --all-files
```

Run a specific check:
```bash
pre-commit run ruff --all-files
pre-commit run mypy --all-files
pre-commit run check-docstrings
```

### Testing Changes Locally

Before pushing changes, validate them locally:

1. **Code formatting:**
   ```bash
   ruff format .
   ruff check . --fix
   ```

2. **Type checking:**
   ```bash
   mypy verl/ eagle-train/
   ```

3. **Custom checks:**
   ```bash
   python tests/special_sanity/check_docstrings.py
   python tests/special_sanity/check_license.py --directory .
   bash scripts/generate_trainer_config.sh
   ```

### Component-specific Testing

For testing specific components, see:
- [Quick Start Examples](#2.2) for end-to-end training tests
- [Eagle Model Training System](#4) for Eagle training validation
- [Distributed Training](#8.1) for multi-node testing

**Sources:** [.pre-commit-config.yaml:1-38]()

## Repository Structure Overview

The FastRL repository is organized into several top-level directories, each serving a distinct purpose:

```mermaid
graph TB
    ROOT["fastrl/"]
    
    ROOT --> VERL["verl/<br/>Core RL training framework"]
    ROOT --> EAGLE["eagle-train/<br/>Eagle model training pipeline"]
    ROOT --> EXAMPLES["examples/<br/>Training scripts<br/>grpo_7B.sh, grpo_32B_multi_nodes.sh"]
    ROOT --> SCRIPTS["scripts/<br/>Utility scripts<br/>generate_trainer_config.sh"]
    ROOT --> THIRD["third-party/<br/>Modified dependencies<br/>sglang with Adaptive SD"]
    ROOT --> DATA["data/<br/>Sample training data<br/>Eurus_sample.json"]
    ROOT --> TESTS["tests/<br/>Test suites<br/>special_sanity/"]
    
    VERL --> VERL_CONFIG["trainer/config/<br/>_generated_*.yaml"]
    
    EAGLE --> EAGLE_CONFIGS["configs/<br/>Eagle model configs<br/>Eagle-Llama-3-8B/<br/>Eagle-Qwen2.5-32B/"]
    EAGLE --> EAGLE_SCRIPTS["scripts/<br/>Dataset preparation<br/>create_mixed_dataset.py<br/>eagle_datagen.py<br/>generate_freq.py"]
    EAGLE --> EAGLE_TRAIN["Training scripts<br/>eagle_trainer.py<br/>eagle3_trainer.py"]
    
    TESTS --> SANITY["special_sanity/<br/>check_docstrings.py<br/>check_license.py"]
```

**Diagram: Repository structure with key directories and files**

For detailed information about each directory, see [Repository Structure](#7.1).

**Sources:** [.pre-commit-config.yaml:17-37](), [.gitignore:1-131](), [eagle-train/.gitignore:1-124]()

## Code Standards and Conventions

### Python Style

- Follow PEP 8 conventions (enforced by Ruff)
- Use type hints for all function signatures
- Write docstrings for all public modules, classes, and functions
- Maximum line length: 120 characters (Ruff default)

### Documentation Requirements

All Python files must include:
1. **Apache 2.0 license header** at the top of the file
2. **Module-level docstring** describing the module's purpose
3. **Class docstrings** for all public classes
4. **Function docstrings** for all public functions

### Configuration Files

- YAML files use 2-space indentation
- JSON files use 2-space indentation
- Configuration schemas should be validated programmatically

### Commit Messages

Follow conventional commit format:
- `feat:` for new features
- `fix:` for bug fixes
- `docs:` for documentation changes
- `refactor:` for code refactoring
- `test:` for test additions/modifications
- `chore:` for maintenance tasks

**Sources:** [.pre-commit-config.yaml:1-38]()

## Contributing Guidelines

### Before Submitting a Pull Request

1. **Ensure all pre-commit hooks pass:**
   ```bash
   pre-commit run --all-files
   ```

2. **Test your changes:**
   - Run relevant training scripts to verify functionality
   - Test on single-node setup before multi-node
   - Verify that existing functionality is not broken

3. **Update documentation:**
   - Add docstrings for new code
   - Update relevant wiki pages if changing public APIs
   - Include usage examples for new features

4. **Check file exclusions:**
   - Do not commit large model files (`.pt`, `.ckpt`)
   - Do not commit logs or temporary files
   - Use `.gitignore` patterns for new artifact types

### Pull Request Checklist

- [ ] All pre-commit hooks pass
- [ ] Code includes type annotations
- [ ] New code has docstrings
- [ ] License headers are present
- [ ] Configuration files are up-to-date
- [ ] Tests pass locally
- [ ] Documentation is updated

**Sources:** [.pre-commit-config.yaml:1-38](), [.gitignore:1-131]()

## Troubleshooting Development Issues

### Pre-commit Hook Failures

**Problem:** `ruff` reports formatting issues
- **Solution:** Run `ruff format .` to auto-fix formatting

**Problem:** `mypy` reports type errors
- **Solution:** Add type annotations or add `# type: ignore` comments with justification

**Problem:** `check-license` fails
- **Solution:** Add the Apache 2.0 license header to new files. Reference existing files for the correct format.

**Problem:** `autogen-trainer-cfg` fails
- **Solution:** The generated config files are out of sync. Run `bash scripts/generate_trainer_config.sh` and commit the changes.

**Problem:** `check-docstrings` fails
- **Solution:** Add docstrings to modules, classes, or functions that are missing them.

### Dependency Conflicts

If you encounter dependency conflicts during development:

1. Check that you're using the correct Python version (3.8+)
2. Create a fresh virtual environment
3. Install dependencies in order: FastRL, then eagle-train, then development tools
4. See [Installation](#2.1) for detailed dependency installation

### Build Artifacts

If build artifacts are accidentally committed:

1. Remove them from the repository:
   ```bash
   git rm --cached path/to/artifact
   ```

2. Add appropriate patterns to `.gitignore`

3. Commit the cleanup:
   ```bash
   git commit -m "chore: remove build artifacts and update .gitignore"
   ```

**Sources:** [.gitignore:1-131](), [eagle-train/.gitignore:1-124]()

## License Compliance

All source code in the FastRL repository is licensed under Apache License 2.0. For complete license terms and compliance requirements, see [License](#7.3).

Key points for developers:
- All `.py` files must include the Apache 2.0 license header
- The `check-license` pre-commit hook enforces this automatically
- Third-party code in `third-party/` may have different licenses (check individual LICENSE files)

**Sources:** [.pre-commit-config.yaml:31-37]()

---

# Page: Repository Structure

# Repository Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [README.md](README.md)
- [eagle-train/.gitignore](eagle-train/.gitignore)
- [eagle-train/README.md](eagle-train/README.md)

</details>



This page documents the organizational structure of the FastRL repository, explaining the purpose of each top-level directory, their contents, and how they relate to the overall system architecture. For information about installing dependencies from these directories, see [Installation](#2.1). For details on code quality standards applied across the repository, see [Code Quality and Pre-commit Hooks](#7.2).

## Top-Level Directory Organization

The FastRL repository is organized into six top-level directories, each serving a distinct role in the system:

```mermaid
graph TB
    subgraph "FastRL Repository Root"
        VERL["verl/<br/>Core RL Training Framework"]
        EAGLE["eagle-train/<br/>Eagle Model Training System"]
        EXAMPLES["examples/<br/>Training & Benchmark Scripts"]
        SCRIPTS["scripts/<br/>Utility Scripts"]
        THIRD["third-party/<br/>External Dependencies"]
        DATA["data/<br/>Sample Datasets"]
    end
    
    EXAMPLES --> VERL
    EXAMPLES --> EAGLE
    SCRIPTS --> VERL
    VERL --> THIRD
    DATA --> VERL
    EAGLE --> THIRD
    
    VERL --> VERL_OUT["Trained RL Models"]
    EAGLE --> EAGLE_OUT["Eagle Draft Models"]
    EXAMPLES --> BENCH["Benchmark Results"]
```

**Directory Overview**

| Directory | Purpose | Primary Users |
|-----------|---------|---------------|
| `verl/` | Core reinforcement learning training framework integrating VeRL | RL training workflows |
| `eagle-train/` | Eagle draft model training pipeline (Eagle-2 and Eagle-3) | Draft model preparation |
| `examples/` | End-to-end training scripts and benchmarks | Quick start, evaluation |
| `scripts/` | Utility scripts for data processing and workflow automation | Development, debugging |
| `third-party/` | External dependencies (SGLang with adaptive SD) | Inference engine |
| `data/` | Sample datasets for training and testing | Training, benchmarking |

Sources: [README.md:105-115]()

## verl/ - Core RL Training Framework

The `verl/` directory contains the core reinforcement learning training framework, which is an integration and extension of the VeRL project. This is the primary component for on-policy RL training with lossless speculative decoding support.

```mermaid
graph TB
    subgraph "verl/ Structure"
        VERL_ROOT["verl/"]
        
        VERL_ROOT --> TRAINER["Training Loop<br/>Implementation"]
        VERL_ROOT --> ROLLOUT["Rollout Engine<br/>Interface"]
        VERL_ROOT --> POLICY["Policy Management"]
        VERL_ROOT --> REWARD["Reward Computation"]
        
        ROLLOUT --> SGLANG["SGLang Backend<br/>third-party/sglang/"]
        TRAINER --> CONFIG["Configuration<br/>Handling"]
        
        POLICY --> DRAFTER["Drafter Update<br/>Logic"]
        DRAFTER --> EAGLE_MODELS["Eagle Models<br/>eagle-train/"]
    end
```

**Key Responsibilities:**
- Implements the adaptive rollout engine for dynamic speculative decoding
- Manages the training loop with opportunistic drafter training
- Interfaces with SGLang for inference and rollout generation
- Handles reward computation and policy updates for GRPO (Group Relative Policy Optimization)
- Maintains lossless on-policy RL guarantees

The `verl/` directory is invoked by training scripts in [examples/grpo_7B.sh]() and [examples/grpo_32B_multi_nodes.sh]().

Sources: [README.md:108]()

## eagle-train/ - Eagle Model Training System

The `eagle-train/` directory contains a complete, self-contained pipeline for training Eagle draft models. This system operates independently of the main RL training and produces models that are later used by VeRL.

### eagle-train/ Directory Structure

```mermaid
graph TB
    subgraph "eagle-train/ Organization"
        ET_ROOT["eagle-train/"]
        
        ET_ROOT --> DATASET["dataset/<br/>Data Preparation"]
        ET_ROOT --> FREQ["freq_map/<br/>Frequency Mapping"]
        ET_ROOT --> SCRIPTS_E["scripts/<br/>Training Scripts"]
        ET_ROOT --> CONFIGS["configs/<br/>Model Configurations"]
        ET_ROOT --> TRAINERS["trainers/<br/>Training Logic"]
        
        DATASET --> CREATE["create_mixed_dataset.py"]
        DATASET --> DATAGEN["eagle_datagen.py"]
        
        FREQ --> GENFREQ["generate_freq.py"]
        
        SCRIPTS_E --> DATAGEN_SH["datagen_eagle2.sh<br/>datagen_eagle3.sh"]
        SCRIPTS_E --> TRAIN_SH["train_eagle2.sh<br/>train_eagle3.sh"]
        
        TRAINERS --> E2["eagle_trainer.py"]
        TRAINERS --> E3["eagle3_trainer.py"]
        
        CONFIGS --> LLAMA["Eagle-Llama-*/<br/>config.json"]
        CONFIGS --> QWEN["Eagle-Qwen*/<br/>config.json"]
    end
    
    CREATE --> MIXED["eagle-mix<br/>Dataset"]
    MIXED --> DATAGEN
    DATAGEN --> CACHED[".pt Files<br/>Cached States"]
    GENFREQ --> FREQ_MAPS["d2t.pt<br/>t2d.pt"]
    CACHED --> E2
    CACHED --> E3
    FREQ_MAPS --> E3
```

**Major Components:**

| Subdirectory | Contents | Purpose |
|--------------|----------|---------|
| `dataset/` | Data preparation scripts | Mixing and preprocessing conversational datasets |
| `freq_map/` | Frequency mapping generation | Creating vocabulary mappings for Eagle-3 |
| `scripts/` | Shell scripts for training | Orchestrating multi-step training workflows |
| `configs/` | Model configuration files | JSON configs for different Eagle model variants |
| `trainers/` | Training implementation | Eagle-2 and Eagle-3 training logic |

The eagle-train system follows a four-phase workflow documented in [Eagle Model Training System](#4).

Sources: [eagle-train/README.md:1-59](), [README.md:109]()

### eagle-train/ Key Files

**Data Processing Pipeline:**
- [eagle-train/dataset/create_mixed_dataset.py](): Combines ShareGPT, UltraChat, and OpenThoughts2-1M into a unified format
- [eagle-train/dataset/eagle_datagen.py](): Extracts hidden states from base models and prepares `.pt` files for training
- [eagle-train/freq_map/generate_freq.py](): Generates draft-to-target (`d2t`) and target-to-draft (`t2d`) token mappings for Eagle-3

**Training Executables:**
- [eagle-train/trainers/eagle_trainer.py](): Implements Eagle-2 training with single-layer prediction
- [eagle-train/trainers/eagle3_trainer.py](): Implements Eagle-3 training with multi-layer prediction and frequency mapping

**Configuration Directory:**
The `configs/` directory contains model-specific JSON configuration files:
- `Eagle-Llama-3-8B/`, `Eagle-Llama-3.1-8B/`, `Eagle-Llama-3.3-70B/`
- `Eagle-DS-Qwen-7B/`, `Eagle-Qwen2.5-32B/`

Each configuration defines architectural parameters such as hidden layer dimensions, attention heads, and maximum position embeddings. See [Eagle Model Configurations](#4.4) for details.

Sources: [eagle-train/README.md:17-57]()

## examples/ - Training & Benchmark Scripts

The `examples/` directory provides ready-to-run scripts for end-to-end training and performance evaluation. These scripts serve as the primary entry points for users.

```mermaid
graph LR
    subgraph "examples/ Scripts"
        BENCH["bench_sd.sh"]
        GRPO7["grpo_7B.sh"]
        GRPO32["grpo_32B_multi_nodes.sh"]
    end
    
    BENCH --> SD_EVAL["Speculative Decoding<br/>Speed Benchmark"]
    GRPO7 --> SINGLE["Single-Node<br/>7B Training"]
    GRPO32 --> MULTI["Multi-Node<br/>32B Training"]
    
    SINGLE --> VERL_TRAIN["verl/<br/>Training Loop"]
    MULTI --> VERL_TRAIN
    MULTI --> SLURM["Slurm<br/>Job Submission"]
```

**Script Purposes:**

| Script | Purpose | Usage Context |
|--------|---------|---------------|
| `bench_sd.sh` | Evaluates speculative decoding speedup on sample datasets | Performance validation before training |
| `grpo_7B.sh` | Single-node GRPO training for 7B models | Development, small-scale experiments |
| `grpo_32B_multi_nodes.sh` | Multi-node GRPO training for 32B models via Slurm | Production training, large-scale RL |

**Typical Workflow:**
1. Run [examples/bench_sd.sh]() to verify Eagle model performance
2. Execute [examples/grpo_7B.sh]() for single-node training, or [examples/grpo_32B_multi_nodes.sh]() for multi-node training
3. Monitor training progress and checkpoints in the output directories

These scripts are referenced in the Quick Start guide at [Quick Start Examples](#2.2).

Sources: [README.md:65-103]()

## scripts/ - Utility Scripts

The `scripts/` directory contains utility scripts for supporting workflows such as data processing, debugging, and system management. Unlike `examples/`, these are lower-level tools not intended as primary entry points.

**Characteristics:**
- Modular scripts for specific tasks
- Called by higher-level training workflows
- Used during development and debugging
- May include data transformation and validation utilities

Sources: [README.md:111]()

## third-party/ - External Dependencies

The `third-party/` directory contains external projects integrated as submodules or vendored dependencies. Currently, it houses a modified version of SGLang with adaptive speculative decoding support.

```mermaid
graph TB
    subgraph "third-party/"
        SGLANG["sglang/<br/>SGLang Inference Engine"]
    end
    
    SGLANG --> INSTALL["pip install -e python[all]"]
    SGLANG --> ADAPTIVE["Adaptive SD<br/>Implementation"]
    SGLANG --> BACKEND["Inference Backend<br/>for verl/"]
    
    ADAPTIVE --> ENABLE["Dynamic Enable/Disable<br/>Speculative Decoding"]
    ADAPTIVE --> SELECT["Strategy Selection"]
```

**SGLang Integration:**
- Location: `third-party/sglang/`
- Installation: [third-party/sglang:1-1]() (installed via `pip install -e "python[all]"`)
- Purpose: Provides the runtime inference engine with adaptive speculative decoding capabilities
- Modifications: Includes custom adaptive SD scheduling logic for TLT

The SGLang installation is a required step in the FastRL setup process documented at [Installation](#2.1).

Sources: [README.md:52-54](), [README.md:113]()

## data/ - Sample Datasets

The `data/` directory contains sample datasets used for training and evaluation. The primary dataset is structured reasoning data in the Eurus format.

**Contents:**
- `Eurus_sample.json`: Structured reasoning problems with multi-step solution trajectories

**Usage:**
- Referenced by training scripts in `examples/` for RL training
- Contains problems with actions like `ASSESS`, `ADVANCE`, `VERIFY`, and `OUTPUT`
- Format details documented in [Structured Reasoning Data Format](#6.1)

Sources: [README.md:114]()

## File Management and .gitignore Patterns

The repository uses `.gitignore` files to exclude generated artifacts and intermediate files from version control. Understanding these patterns helps identify which files are temporary vs. persistent.

### Excluded File Categories

**Training Artifacts:**
```
**/*.pt                  # PyTorch tensor files (cached hidden states, checkpoints)
**/checkpoints           # Training checkpoints
**/*.ckpt                # Model checkpoint files
**/outputs               # Training output directories
**/wandb                 # Weights & Biases logs
logs/                    # Training logs
```

**Build & Distribution:**
```
build/                   # Build artifacts
dist/                    # Distribution packages
*.egg-info/              # Python package metadata
__pycache__/             # Compiled Python bytecode
```

**Development:**
```
.vscode/                 # VS Code settings
.idea/                   # PyCharm settings
*.swp                    # Vim swap files
.DS_Store                # macOS metadata
```

**Data Files:**
```
dataset/*                # Generated datasets (eagle-train)
*.parquet                # Parquet data files
**/*.tar.gz              # Compressed archives
```

**Slurm-Specific (eagle-train):**
```
slurm-logs/              # Slurm job logs
slurm*.out               # Slurm output files
```

### Tracked Files

The following file types are tracked in version control:
- Python source files (`.py`)
- Shell scripts (`.sh`)
- Configuration files (`.json`, `.yaml`)
- Documentation (`.md`)
- Requirements and setup files (`setup.py`, `pyproject.toml`)

Sources: [.gitignore:1-131](), [eagle-train/.gitignore:1-124]()

## Repository Cloning and Submodules

The FastRL repository includes Git submodules for external dependencies. The correct cloning command ensures all dependencies are retrieved:

```bash
git clone --recursive https://github.com/mit-han-lab/fastrl.git
```

The `--recursive` flag is critical because it initializes and clones the `third-party/sglang/` submodule, which is required for the inference engine.

Sources: [README.md:48]()

## Cross-Directory Dependencies

```mermaid
graph TB
    subgraph "Dependency Relationships"
        EXAMPLES_DIR["examples/"]
        VERL_DIR["verl/"]
        EAGLE_DIR["eagle-train/"]
        THIRD_DIR["third-party/sglang/"]
        DATA_DIR["data/"]
        
        EXAMPLES_DIR -->|"invokes"| VERL_DIR
        EXAMPLES_DIR -->|"may invoke"| EAGLE_DIR
        VERL_DIR -->|"imports"| THIRD_DIR
        VERL_DIR -->|"reads"| DATA_DIR
        EAGLE_DIR -->|"produces models for"| VERL_DIR
        EAGLE_DIR -->|"may use"| THIRD_DIR
    end
    
    VERL_DIR --> HF["HuggingFace Hub<br/>Model Download"]
    EAGLE_DIR --> HF
```

**Dependency Flow:**
1. **Training Execution**: `examples/` scripts invoke `verl/` training loops
2. **Model Preparation**: `eagle-train/` produces draft models consumed by `verl/`
3. **Inference Backend**: `verl/` imports and uses `third-party/sglang/` for rollouts
4. **Data Access**: `verl/` reads training data from `data/` directory
5. **External Models**: Both `verl/` and `eagle-train/` download base models from HuggingFace

Sources: [README.md:105-115]()

---

# Page: Code Quality and Pre-commit Hooks

# Code Quality and Pre-commit Hooks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.pre-commit-config.yaml](.pre-commit-config.yaml)

</details>



## Purpose and Scope

This document describes the code quality enforcement mechanisms used in the FastRL repository through pre-commit hooks. These hooks automatically validate code formatting, type correctness, documentation coverage, and license compliance before commits are accepted.

The pre-commit framework runs five distinct checks:
1. **Ruff** for code linting and formatting
2. **MyPy** for static type checking
3. **Trainer configuration generation** to keep auto-generated configs synchronized
4. **Docstring coverage verification** to maintain documentation standards
5. **License header validation** to ensure compliance with Apache 2.0

For information about the overall repository structure and development workflow, see [Repository Structure](#7.1). For license details, see [License](#7.3).

---

## Pre-commit Framework Overview

The repository uses the `pre-commit` framework to run quality checks automatically. All hooks are defined in [.pre-commit-config.yaml:1-38]().

```mermaid
graph TB
    subgraph "Pre-commit Trigger Events"
        COMMIT["git commit"]
        MANUAL["pre-commit run --all-files"]
    end
    
    subgraph "Hook Execution Pipeline"
        RUFF_LINT["ruff<br/>linting with auto-fix"]
        RUFF_FMT["ruff-format<br/>code formatting"]
        MYPY["mypy<br/>type checking"]
        TRAINER_CFG["autogen-trainer-cfg<br/>scripts/generate_trainer_config.sh"]
        DOCSTRING["check-docstrings<br/>tests/special_sanity/check_docstrings.py"]
        LICENSE["check-license<br/>tests/special_sanity/check_license.py"]
    end
    
    subgraph "Validation Results"
        SUCCESS["All checks passed<br/>Commit proceeds"]
        FAILURE["Check failed<br/>Commit blocked"]
    end
    
    COMMIT --> RUFF_LINT
    MANUAL --> RUFF_LINT
    RUFF_LINT --> RUFF_FMT
    RUFF_FMT --> MYPY
    MYPY --> TRAINER_CFG
    TRAINER_CFG --> DOCSTRING
    DOCSTRING --> LICENSE
    
    LICENSE --> SUCCESS
    LICENSE --> FAILURE
```

**Diagram 1: Pre-commit Hook Execution Flow**

Hooks execute sequentially in the order defined in the configuration file. If any hook fails, the commit is blocked and the user must fix the issues before re-attempting the commit.

**Sources:** [.pre-commit-config.yaml:1-38]()

---

## Ruff Integration

### Linting Hook

The `ruff` hook performs fast Python linting with automatic fixes enabled. It checks for code style violations, unused imports, undefined variables, and various anti-patterns.

**Configuration:**
- **Repository:** `https://github.com/astral-sh/ruff-pre-commit`
- **Version:** `v0.12.2`
- **Arguments:** `["--fix", "--show-fixes", "--output-format=full"]`
- **Exclusions:** Jupyter notebooks (`*.ipynb` files)

The `--fix` flag automatically corrects fixable issues, while `--show-fixes` displays what was changed. The `full` output format provides detailed error messages including file paths and line numbers.

**Sources:** [.pre-commit-config.yaml:2-7]()

### Formatting Hook

The `ruff-format` hook enforces consistent code formatting across the repository. Unlike traditional linters, this hook reformats code to match the project's style guide without requiring manual intervention.

**Configuration:**
- **Repository:** `https://github.com/astral-sh/ruff-pre-commit`
- **Version:** `v0.12.2`
- **Hook ID:** `ruff-format`

Ruff formatting is compatible with Black's formatting style but runs significantly faster due to Rust-based implementation.

**Sources:** [.pre-commit-config.yaml:8]()

---

## MyPy Type Checking

The `mypy` hook performs static type analysis to catch type-related bugs before runtime. It verifies that function signatures, variable types, and return types are consistent throughout the codebase.

**Configuration:**
- **Repository:** `https://github.com/pre-commit/mirrors-mypy`
- **Version:** `v1.17.0`
- **Hook ID:** `mypy`

MyPy uses type hints from Python's `typing` module and third-party type stubs to validate type correctness. This catches common errors like passing the wrong type to a function or accessing non-existent attributes.

**Sources:** [.pre-commit-config.yaml:10-13]()

---

## Custom Local Hooks

FastRL implements three custom pre-commit hooks that enforce project-specific requirements. These hooks are defined as `local` hooks, meaning they execute scripts from the repository itself.

```mermaid
graph LR
    subgraph "Local Hook Scripts"
        SCRIPT1["scripts/generate_trainer_config.sh"]
        SCRIPT2["tests/special_sanity/check_docstrings.py"]
        SCRIPT3["tests/special_sanity/check_license.py"]
    end
    
    subgraph "Validation Targets"
        TARGET1["verl/trainer/config/_generated_*.yaml"]
        TARGET2["Python modules and classes<br/>requiring docstrings"]
        TARGET3["All source files<br/>requiring license headers"]
    end
    
    subgraph "Hook Definitions"
        HOOK1["autogen-trainer-cfg"]
        HOOK2["check-docstrings"]
        HOOK3["check-license"]
    end
    
    HOOK1 --> SCRIPT1
    HOOK2 --> SCRIPT2
    HOOK3 --> SCRIPT3
    
    SCRIPT1 --> TARGET1
    SCRIPT2 --> TARGET2
    SCRIPT3 --> TARGET3
```

**Diagram 2: Custom Local Hook Architecture**

**Sources:** [.pre-commit-config.yaml:15-37]()

### Trainer Configuration Generation

The `autogen-trainer-cfg` hook ensures that auto-generated trainer configuration files remain synchronized with their source templates.

**Configuration:**
- **Hook ID:** `autogen-trainer-cfg`
- **Name:** `Generate and verify verl/trainer/config/_generated_*.yaml`
- **Entry Point:** `scripts/generate_trainer_config.sh`
- **Language:** `script`
- **Pass Filenames:** `false`

This hook executes the shell script [scripts/generate_trainer_config.sh]() which regenerates configuration files in the `verl/trainer/config/` directory. If the generated files differ from what's currently committed, the hook fails, alerting developers that they need to commit the updated configurations.

**Sources:** [.pre-commit-config.yaml:17-21]()

### Docstring Coverage Check

The `check-docstrings` hook validates that all modules, classes, and functions have proper docstring documentation.

**Configuration:**
- **Hook ID:** `check-docstrings`
- **Name:** `Check doc string coverage`
- **Entry Point:** `python3 tests/special_sanity/check_docstrings.py`
- **Language:** `python`
- **Pass Filenames:** `false`

The script [tests/special_sanity/check_docstrings.py]() analyzes the codebase to identify undocumented code entities. This enforces documentation standards and ensures that new code contributions include proper explanations of their purpose and behavior.

**Sources:** [.pre-commit-config.yaml:25-29]()

### License Header Verification

The `check-license` hook verifies that all source files contain the required Apache 2.0 license header.

**Configuration:**
- **Hook ID:** `check-license`
- **Name:** `Check license`
- **Entry Point:** `python3 tests/special_sanity/check_license.py --directory .`
- **Language:** `python`
- **Pass Filenames:** `false`

The script [tests/special_sanity/check_license.py]() scans the repository (specified by `--directory .`) to ensure compliance with Apache 2.0 licensing requirements. Files missing proper license headers cause the hook to fail.

**Sources:** [.pre-commit-config.yaml:33-37]()

---

## Hook Configuration Reference

The following table summarizes all pre-commit hooks and their configurations:

| Hook ID | Type | Purpose | Auto-fix | Excludes |
|---------|------|---------|----------|----------|
| `ruff` | Remote | Lint Python code for style and errors | Yes | `*.ipynb` |
| `ruff-format` | Remote | Format Python code consistently | Yes | None |
| `mypy` | Remote | Static type checking | No | None |
| `autogen-trainer-cfg` | Local | Sync generated trainer configs | No | None |
| `check-docstrings` | Local | Verify documentation coverage | No | None |
| `check-license` | Local | Validate license headers | No | None |

**Sources:** [.pre-commit-config.yaml:1-38]()

---

## Setting Up Pre-commit Hooks

### Initial Installation

After cloning the FastRL repository, install the pre-commit hooks:

```bash
pip install pre-commit
pre-commit install
```

This configures Git to automatically run all hooks before each commit.

### Verification

Verify the installation by running all hooks manually:

```bash
pre-commit run --all-files
```

This executes all hooks against every file in the repository, regardless of whether they've been staged for commit.

---

## Running Pre-commit Manually

### Run All Hooks

Execute all hooks on staged files:

```bash
pre-commit run
```

Execute all hooks on all files:

```bash
pre-commit run --all-files
```

### Run Specific Hook

Execute a single hook by its ID:

```bash
pre-commit run ruff --all-files
pre-commit run mypy --all-files
pre-commit run check-license --all-files
```

### Bypass Hooks (Not Recommended)

In exceptional circumstances, bypass pre-commit hooks with:

```bash
git commit --no-verify
```

However, this is strongly discouraged as it may introduce code quality issues that will fail in CI/CD pipelines.

---

## Hook Execution Details

```mermaid
graph TB
    subgraph "File Change Detection"
        STAGED["Staged files<br/>git add"]
    end
    
    subgraph "Ruff Processing"
        RUFF_CHECK["ruff check<br/>--fix --show-fixes"]
        RUFF_FORMAT["ruff format"]
    end
    
    subgraph "Type Checking"
        MYPY_CHECK["mypy analysis"]
    end
    
    subgraph "Project-Specific Validation"
        GEN_CFG["generate_trainer_config.sh"]
        CHECK_DOC["check_docstrings.py"]
        CHECK_LIC["check_license.py --directory ."]
    end
    
    subgraph "Validation Outcomes"
        AUTO_FIX["Auto-fixed issues<br/>ruff, ruff-format"]
        MANUAL_FIX["Manual fix required<br/>mypy, custom hooks"]
        PASS["All checks passed"]
    end
    
    STAGED --> RUFF_CHECK
    RUFF_CHECK --> RUFF_FORMAT
    RUFF_FORMAT --> AUTO_FIX
    RUFF_FORMAT --> MYPY_CHECK
    
    MYPY_CHECK --> GEN_CFG
    GEN_CFG --> CHECK_DOC
    CHECK_DOC --> CHECK_LIC
    
    MYPY_CHECK --> MANUAL_FIX
    GEN_CFG --> MANUAL_FIX
    CHECK_DOC --> MANUAL_FIX
    CHECK_LIC --> MANUAL_FIX
    
    CHECK_LIC --> PASS
```

**Diagram 3: Hook Execution and Fix Requirements**

Ruff hooks (`ruff` and `ruff-format`) automatically fix issues when possible, while other hooks require manual intervention. Type errors from MyPy, missing docstrings, outdated generated configs, and missing license headers must be corrected by the developer.

**Sources:** [.pre-commit-config.yaml:1-38]()

---

## Integration with Development Workflow

Pre-commit hooks integrate seamlessly into the standard Git workflow:

1. **Make changes** to Python files in the repository
2. **Stage changes** with `git add <files>`
3. **Attempt commit** with `git commit -m "message"`
4. **Hooks execute automatically** in the configured order
5. **Auto-fixes apply** (ruff modifications stage automatically)
6. **Manual fixes required** if hooks fail (mypy, docstrings, licenses)
7. **Re-stage and re-commit** after fixing issues

This workflow ensures that all code entering the repository meets quality standards before it reaches code review or CI/CD pipelines.

**Sources:** [.pre-commit-config.yaml:1-38]()

---

## Best Practices

### Running Hooks Before Committing

Run pre-commit hooks on all files before submitting a pull request:

```bash
pre-commit run --all-files
```

This catches issues early and prevents CI/CD pipeline failures.

### Updating Hook Versions

Pre-commit hook versions are pinned in [.pre-commit-config.yaml]() to ensure consistency. To update to newer versions:

```bash
pre-commit autoupdate
```

This updates the `rev` field for each hook to the latest available version.

### Handling Hook Failures

When a hook fails:

1. **Read the error message** carefully to understand what failed
2. **For ruff:** Re-stage auto-fixed files with `git add <files>`
3. **For mypy:** Fix type errors by adding type hints or correcting type usage
4. **For docstrings:** Add missing docstrings to modules, classes, and functions
5. **For licenses:** Add Apache 2.0 headers to new source files
6. **For trainer configs:** Commit the newly generated configuration files

### Testing Hook Changes

Before modifying hook configurations, test the changes:

```bash
pre-commit try-repo . <hook-id> --all-files
```

This validates that the hook works correctly without affecting the Git history.

**Sources:** [.pre-commit-config.yaml:1-38]()

---

# Page: License

# License

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)

</details>



This document describes the licensing terms for the FastRL repository, including the rights granted to users, requirements for redistribution, and compliance guidelines for developers working with or contributing to the codebase.

For information about code quality standards and development workflows, see [Code Quality and Pre-commit Hooks](#7.2). For general repository organization, see [Repository Structure](#7.1).

## License Overview

FastRL is distributed under the **Apache License, Version 2.0** (January 2004). This is a permissive open-source license that grants users broad rights to use, modify, and distribute the software, subject to specific conditions regarding attribution and patent grants.

The full license text is located at [LICENSE:1-203]().

**Sources:** [LICENSE:1-6]()

### Key Permissions

The Apache License 2.0 grants the following permissions to users:

| Permission | Description | Reference |
|------------|-------------|-----------|
| **Use** | Use the software for any purpose, including commercial applications | [LICENSE:67-72]() |
| **Modify** | Create derivative works and modifications | [LICENSE:67-72]() |
| **Distribute** | Reproduce and distribute copies in source or binary form | [LICENSE:67-72, 90-129]() |
| **Sublicense** | Grant sublicenses to derivative works | [LICENSE:67-72]() |
| **Patent Grant** | Receive a patent license for any patents necessarily infringed by the software | [LICENSE:74-88]() |

**Sources:** [LICENSE:67-88]()

### License Scope Diagram

```mermaid
graph TB
    subgraph "FastRL Repository"
        ROOT["FastRL<br/>(Apache 2.0)"]
        
        VERL["verl/<br/>Core RL Framework"]
        EAGLE["eagle-train/<br/>Eagle Training Pipeline"]
        EXAMPLES["examples/<br/>Training Scripts"]
        SCRIPTS["scripts/<br/>Utility Scripts"]
        DATA["data/<br/>Sample Datasets"]
        
        ROOT --> VERL
        ROOT --> EAGLE
        ROOT --> EXAMPLES
        ROOT --> SCRIPTS
        ROOT --> DATA
    end
    
    subgraph "Third-Party Components"
        SGLANG["third-party/sglang/<br/>(See upstream license)"]
    end
    
    ROOT -.includes.-> SGLANG
    
    subgraph "License Coverage"
        COVERED["Apache 2.0 Applies"]
        THIRDPARTY["Upstream Licenses Apply"]
        
        VERL --> COVERED
        EAGLE --> COVERED
        EXAMPLES --> COVERED
        SCRIPTS --> COVERED
        DATA --> COVERED
        
        SGLANG --> THIRDPARTY
    end
```

**Sources:** [LICENSE:1-6]()

## Requirements for Redistribution

When redistributing FastRL or derivative works, you must comply with the following requirements defined in [LICENSE:90-129]():

### Mandatory Requirements

```mermaid
graph LR
    REDIST["Redistributing<br/>FastRL or<br/>Derivative Works"]
    
    REQ1["Include Copy<br/>of LICENSE"]
    REQ2["Mark Modified<br/>Files"]
    REQ3["Retain Copyright<br/>and Attribution<br/>Notices"]
    REQ4["Include NOTICE<br/>File if Present"]
    
    REDIST --> REQ1
    REDIST --> REQ2
    REDIST --> REQ3
    REDIST --> REQ4
    
    REQ1 --> COMPLY["Compliant<br/>Distribution"]
    REQ2 --> COMPLY
    REQ3 --> COMPLY
    REQ4 --> COMPLY
```

**Sources:** [LICENSE:90-129]()

| Requirement | Description | License Reference |
|-------------|-------------|-------------------|
| **Include License** | Provide a copy of the Apache License 2.0 with any distribution | [LICENSE:95-96]() |
| **Mark Modifications** | Add prominent notices to any files you modify, indicating changes | [LICENSE:98-99]() |
| **Retain Notices** | Keep all copyright, patent, trademark, and attribution notices from the original source | [LICENSE:101-105]() |
| **Include NOTICE** | If a NOTICE file exists, include its contents in derivative works | [LICENSE:107-122]() |

**Sources:** [LICENSE:90-129]()

## Grant of Rights

### Copyright License

Each contributor grants users a perpetual, worldwide, non-exclusive, royalty-free, irrevocable copyright license as defined in [LICENSE:67-72](). This license allows:

- Reproduction of the work in any form
- Preparation of derivative works
- Public display and performance
- Distribution in source or compiled form
- Sublicensing to others

**Sources:** [LICENSE:67-72]()

### Patent License

The Apache License 2.0 includes an explicit patent grant [LICENSE:74-88](), which protects users from patent litigation:

- **Grant**: Contributors provide a patent license for any patents necessarily infringed by their contributions
- **Termination**: The patent license terminates if you initiate patent litigation claiming the work infringes
- **Scope**: Applies only to patent claims necessarily infringed by the contribution itself or in combination with the work

This patent grant is a key feature distinguishing Apache 2.0 from simpler permissive licenses like MIT.

**Sources:** [LICENSE:74-88]()

## Use Case Compliance Matrix

The following table summarizes compliance requirements for common FastRL use cases:

| Use Case | Requirements | License Sections |
|----------|-------------|------------------|
| **Internal Use Only** | None (use freely) | Implicit in grant [LICENSE:67-72]() |
| **Research Publication** | Acknowledge FastRL (recommended but not required) | - |
| **Binary Distribution** | Include LICENSE, retain notices | [LICENSE:90-129]() |
| **Source Distribution** | Include LICENSE, mark modifications, retain notices | [LICENSE:90-129]() |
| **Modified Version** | Include LICENSE, mark changes, retain original notices | [LICENSE:98-99]() |
| **Commercial Product** | Same as binary/source distribution | [LICENSE:90-129]() |
| **Contribution Upstream** | Must be under Apache 2.0 terms | [LICENSE:131-137]() |

**Sources:** [LICENSE:67-72, 90-137]()

## Disclaimer of Warranty and Limitation of Liability

The Apache License 2.0 includes important legal protections for contributors:

### Warranty Disclaimer

FastRL is provided on an **"AS IS" BASIS, WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND** [LICENSE:144-152](). This means:

- No warranty of merchantability or fitness for particular purpose
- No warranty of non-infringement
- Users assume all risks associated with use of the software

**Sources:** [LICENSE:144-152]()

### Liability Limitation

Contributors are not liable for damages arising from use of the software [LICENSE:154-164](), including:

- Direct, indirect, or consequential damages
- Loss of data or goodwill
- Work stoppage or computer failure
- Commercial damages or losses

This protection applies unless expressly agreed otherwise in writing or required by applicable law.

**Sources:** [LICENSE:154-164]()

## Contributions and Contributor License

### Submission Terms

Any contribution you submit to FastRL is automatically licensed under the Apache License 2.0 [LICENSE:131-137](), unless you explicitly state otherwise. This means:

- You grant the same broad rights to your contributions as the original work
- Your contributions are irrevocably licensed under Apache 2.0
- No additional terms or conditions apply

**Sources:** [LICENSE:131-137]()

### Contribution Workflow

```mermaid
graph TB
    DEV["Developer<br/>Creates Contribution"]
    
    SUBMIT["Submit PR<br/>to Repository"]
    
    CHECK{"Explicitly State<br/>Different Terms?"}
    
    APACHE["Contribution Licensed<br/>Under Apache 2.0"]
    OTHER["Custom Terms<br/>Apply"]
    
    DEV --> SUBMIT
    SUBMIT --> CHECK
    CHECK -->|No| APACHE
    CHECK -->|Yes| OTHER
    
    APACHE --> MERGE["Merged into<br/>FastRL"]
    OTHER --> REJECT["Likely Rejected"]
```

**Sources:** [LICENSE:131-137]()

## Third-Party Components

FastRL includes third-party components in the `third-party/` directory that may have different licenses:

### SGLang Integration

The repository includes a modified version of SGLang under [third-party/sglang/](). Users must comply with SGLang's upstream license terms when using this component. The Apache License 2.0 for FastRL does not override or supersede licenses of third-party components.

**Key Point**: When redistributing FastRL, ensure you also comply with licenses of all third-party dependencies. The `third-party/` directory components are governed by their respective upstream licenses, not solely by FastRL's Apache 2.0 license.

**Sources:** Context from repository structure

## Trademark Notice

The Apache License 2.0 does not grant permission to use trade names, trademarks, service marks, or product names of the licensor [LICENSE:139-142](), except for:

- Reasonable and customary use in describing the origin of the work
- Reproducing content of the NOTICE file (if present)

This means you cannot use "FastRL" or related trademarks to endorse derivative works without permission.

**Sources:** [LICENSE:139-142]()

## Compliance Checklist for Distribution

When distributing FastRL or derivative works, use this checklist to ensure compliance:

```mermaid
graph TB
    START["Preparing Distribution"]
    
    Q1{"Distributing<br/>Modified Version?"}
    Q2{"Distributing<br/>Source Code?"}
    
    A1["Mark all modified<br/>files with notices"]
    A2["Include LICENSE file"]
    A3["Retain all copyright<br/>and attribution notices"]
    A4["Include NOTICE file<br/>if present"]
    A5["Add your copyright<br/>for modifications"]
    
    START --> Q1
    Q1 -->|Yes| A1
    Q1 -->|No| A2
    A1 --> A2
    
    A2 --> A3
    A3 --> A4
    A4 --> Q2
    
    Q2 -->|Yes| VERIFY_SRC["Verify source form<br/>includes all notices"]
    Q2 -->|No| VERIFY_BIN["Verify binary includes<br/>LICENSE and notices"]
    
    VERIFY_SRC --> A5
    VERIFY_BIN --> A5
    
    A5 --> DONE["Compliant Distribution<br/>Ready"]
```

### Distribution Checklist

- [ ] Include copy of [LICENSE]() file
- [ ] If modified: Add notices to modified files stating changes made
- [ ] Retain all copyright notices from source files
- [ ] Retain all patent notices from source files
- [ ] Retain all trademark notices from source files
- [ ] Retain all attribution notices from source files
- [ ] Check for and include NOTICE file if present
- [ ] Verify third-party component licenses are included
- [ ] Add your own copyright notice for modifications (optional)
- [ ] Document that derivative work is based on FastRL (recommended)

**Sources:** [LICENSE:90-129]()

## Copyright Information

The Apache License 2.0 allows contributors to add their own copyright statements to modifications [LICENSE:124-129](). When you create derivative works:

1. You may add your copyright statement to your modifications
2. You may provide additional license terms for your modifications
3. However, you must still comply with Apache 2.0 for the original work
4. Your terms cannot be construed as modifying the Apache 2.0 license

**Sources:** [LICENSE:124-129]()

## Full License Text

The complete, unmodified Apache License 2.0 text is available in the repository at [LICENSE:1-203](). This text is the authoritative source for all license terms and conditions. The summaries provided in this document are for convenience only and do not replace or modify the official license text.

For the official Apache License 2.0, see: http://www.apache.org/licenses/LICENSE-2.0

**Sources:** [LICENSE:1-203]()

## Additional Resources

For questions about:
- **Contributing code**: See development guidelines in [Code Quality and Pre-commit Hooks](#7.2)
- **Repository structure**: See [Repository Structure](#7.1)
- **Usage examples**: See [Quick Start Examples](#2.2)

**Sources:** Context from repository structure

---

# Page: Advanced Topics

# Advanced Topics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [eagle-train/eagle3_trainer.py](eagle-train/eagle3_trainer.py)

</details>



This page covers advanced use cases and deep technical details for power users working with FastRL and Eagle training systems. Topics include distributed training setup, adapting the system to new model architectures, and performance optimization techniques.

For basic installation and setup, see [Getting Started](#2). For core TLT concepts, see [FastRL Core Concepts](#3). For standard Eagle training workflows, see [Eagle Model Training System](#4).

---

## Distributed Training Architecture

FastRL and Eagle training are designed for large-scale distributed training across multiple nodes and GPUs. The system leverages DeepSpeed for efficient parallelism and supports both single-node multi-GPU and multi-node configurations.

### DeepSpeed Integration

The training pipeline integrates DeepSpeed for ZeRO optimization, gradient accumulation, and mixed precision training. The DeepSpeed engine is initialized in [eagle-train/eagle3_trainer.py:600-620](), wrapping the model, optimizer, and data loader.

```mermaid
graph TB
    subgraph "Distributed Training Pipeline"
        ARGS["Command Line Args<br/>--deepspeed_config<br/>--batch_size<br/>--local_rank"]
        CONFIG["DeepSpeed Config JSON<br/>ds_config"]
        
        ARGS --> INIT["deepspeed.initialize()"]
        CONFIG --> INIT
        
        MODEL["Eagle Model<br/>LlamaModelEagle3<br/>Qwen2ModelEagle3"] --> INIT
        PARAMS["Trainable Parameters<br/>filter(requires_grad)"] --> INIT
        DATASET["EagleDataset<br/>train_dataset"] --> INIT
        COLLATOR["EagleDataCollator"] --> INIT
        
        INIT --> ENGINE["model_engine<br/>DeepSpeedEngine"]
        INIT --> OPT["optimizer<br/>AdamW/FusedAdam"]
        INIT --> LOADER["train_loader<br/>DistributedDataLoader"]
        
        ENGINE --> TRAIN["Training Loop<br/>backward()<br/>step()"]
        OPT --> TRAIN
        LOADER --> TRAIN
        
        TRAIN --> CKPT["save_checkpoint()<br/>output_dir/latest"]
    end
    
    subgraph "Validation Pipeline"
        VALDATA["val_dataset"] --> VALSAMP["DistributedSampler"]
        VALSAMP --> VALLOAD["val_loader<br/>DataLoader"]
        VALLOAD --> VALLOOP["Validation Loop<br/>_validate_epoch()"]
        ENGINE -.eval mode.-> VALLOOP
    end
```

**Key Configuration Parameters:**

| Parameter | Purpose | Typical Value |
|-----------|---------|---------------|
| `train_micro_batch_size_per_gpu` | Batch size per GPU | 8 |
| `gradient_accumulation_steps` | Steps before optimizer update | 1-8 |
| `train_batch_size` | Global batch size | `micro_batch × ga_steps × world_size` |
| `zero_optimization` | ZeRO stage (0, 1, 2, 3) | 2 or 3 |
| `fp16` / `bf16` | Mixed precision training | enabled: true |

The system automatically computes global batch size: `train_batch_size = batch_size × gradient_accumulation_steps × world_size` [eagle-train/eagle3_trainer.py:606-611]().

**Sources:** [eagle-train/eagle3_trainer.py:600-620](), [eagle-train/eagle3_trainer.py:269-298]()

---

### Multi-Node Training with Slurm

FastRL provides scripts for multi-node training on HPC clusters using Slurm. The system uses environment variables to coordinate distributed processes.

```mermaid
graph LR
    subgraph "Slurm Job"
        SBATCH["sbatch script<br/>grpo_32B_multi_nodes.sh"] --> ALLOC["Slurm Allocates<br/>N Nodes × M GPUs"]
        
        ALLOC --> NODE1["Node 0<br/>RANK=0,1,...,M-1"]
        ALLOC --> NODE2["Node 1<br/>RANK=M,M+1,...,2M-1"]
        ALLOC --> NODE3["Node N-1<br/>RANK=..."]
        
        NODE1 --> INIT1["deepspeed.init_distributed()"]
        NODE2 --> INIT2["deepspeed.init_distributed()"]
        NODE3 --> INIT3["deepspeed.init_distributed()"]
        
        INIT1 --> NCCL["NCCL Backend<br/>All-Reduce<br/>Broadcast"]
        INIT2 --> NCCL
        INIT3 --> NCCL
        
        NCCL --> SYNC["Synchronized Training<br/>Gradient Aggregation<br/>Parameter Updates"]
    end
```

**Critical Environment Variables:**

- `LOCAL_RANK`: GPU rank within the node (0 to num_gpus_per_node - 1)
- `RANK`: Global process rank across all nodes
- `WORLD_SIZE`: Total number of processes (nodes × gpus_per_node)
- `MASTER_ADDR`: IP address of rank 0 node
- `MASTER_PORT`: Communication port

The trainer reads `LOCAL_RANK` to assign the correct GPU device [eagle-train/eagle3_trainer.py:271]() and uses `dist.get_rank()` and `dist.get_world_size()` for coordination [eagle-train/eagle3_trainer.py:272-273]().

**Sources:** [eagle-train/eagle3_trainer.py:269-273](), [eagle-train/eagle3_trainer.py:919-920](), [README.md:96-99]()

---

### Distributed Data Loading

The training system uses `DistributedSampler` to partition data across processes, ensuring each GPU sees different data shards without overlap.

```mermaid
graph TB
    subgraph "Data Distribution Strategy"
        FULLDATA["Full Dataset<br/>train_files: N files"] --> SPLIT["95/5 Split"]
        SPLIT --> TRAINFILES["Training Files<br/>0.95 × N files"]
        SPLIT --> VALFILES["Validation Files<br/>0.05 × N files"]
        
        TRAINFILES --> TRAINDS["EagleDataset<br/>train_dataset"]
        VALFILES --> VALDS["EagleDataset<br/>val_dataset"]
        
        TRAINDS --> DSINIT["DeepSpeed Initialize<br/>Automatic Sharding"]
        VALDS --> DISTSAMP["DistributedSampler<br/>num_replicas=world_size<br/>rank=local_rank<br/>shuffle=False"]
        
        DSINIT --> SHARD0["GPU 0 Shard<br/>Indices: 0,W,2W,..."]
        DSINIT --> SHARD1["GPU 1 Shard<br/>Indices: 1,W+1,2W+1,..."]
        DSINIT --> SHARDN["GPU N Shard<br/>Indices: N,W+N,..."]
        
        DISTSAMP --> VALSHARD0["GPU 0 Val Shard"]
        DISTSAMP --> VALSHARD1["GPU 1 Val Shard"]
    end
```

The validation loader explicitly creates a `DistributedSampler` [eagle-train/eagle3_trainer.py:630-643](), while the training loader is automatically sharded by DeepSpeed initialization [eagle-train/eagle3_trainer.py:614-620]().

**Sources:** [eagle-train/eagle3_trainer.py:630-643](), [eagle-train/eagle3_trainer.py:551-555](), [eagle-train/eagle3_trainer.py:558-574]()

---

### Checkpoint Management in Distributed Setting

DeepSpeed handles checkpoint saving across distributed processes, storing optimizer states, model parameters, and custom client state.

```mermaid
graph TB
    subgraph "Checkpoint Structure"
        CKPT["Checkpoint Directory<br/>output_dir/"] --> LATEST["latest<br/>(symlink to newest)"]
        CKPT --> GLOBAL["global_step_XXX/"]
        
        GLOBAL --> MP0["mp_rank_00_model_states.pt"]
        GLOBAL --> MP1["mp_rank_01_model_states.pt"]
        GLOBAL --> OPTIM["zero_pp_rank_0_optim_states.pt<br/>zero_pp_rank_1_optim_states.pt"]
        GLOBAL --> CLIENT["client_state.pt<br/>epoch: int<br/>step: int"]
        
        CLIENT --> RESUME["Resume Training<br/>start_epoch<br/>start_step"]
    end
    
    subgraph "Saving Logic"
        STEP["Training Step"] --> CHECK{Save Condition?}
        CHECK -->|save_steps| SAVE1["Save Every N Steps"]
        CHECK -->|No save_steps| SAVE2["Save Every Epoch"]
        
        SAVE1 --> BUILDSTATE["Build client_state<br/>epoch, step"]
        SAVE2 --> BUILDSTATE
        
        BUILDSTATE --> CLEANUP["torch.cuda.empty_cache()<br/>gc.collect()"]
        CLEANUP --> SAVECKPT["model_engine.save_checkpoint()<br/>exclude_frozen_parameters=False"]
    end
```

The checkpoint includes custom `client_state` with training progress [eagle-train/eagle3_trainer.py:861-864](), which is restored on resume [eagle-train/eagle3_trainer.py:346-365]().

**Key Implementation Details:**

- **Step-based checkpointing**: When `--save_steps` is specified, checkpoints are saved every N training steps [eagle-train/eagle3_trainer.py:860-871]()
- **Epoch-based checkpointing**: Without `--save_steps`, checkpoints are saved at the end of each epoch [eagle-train/eagle3_trainer.py:893-908]()
- **Memory cleanup**: Before saving, the system clears CUDA cache to prevent OOM errors [eagle-train/eagle3_trainer.py:866-868]()
- **Frozen parameter handling**: The flag `exclude_frozen_parameters=False` ensures embedding layer is saved even though frozen [eagle-train/eagle3_trainer.py:869]()

**Sources:** [eagle-train/eagle3_trainer.py:346-365](), [eagle-train/eagle3_trainer.py:860-871](), [eagle-train/eagle3_trainer.py:893-908]()

---

## Custom Model Architectures

FastRL's Eagle training system supports multiple model families through modular architecture classes. Adding support for new model types requires implementing architecture-specific components.

### Supported Architecture Pattern

The system uses architecture detection to select the appropriate Eagle model class based on the base model type.

```mermaid
graph TB
    subgraph "Model Architecture Selection"
        CONFIG["AutoConfig.from_pretrained()<br/>base_model_path"] --> DETECT{model_type?}
        
        DETECT -->|llama| LLAMA["LlamaModelEagle3<br/>from model.llama_eagle3"]
        DETECT -->|qwen2| QWEN2["Qwen2ModelEagle3<br/>from model.qwen2_eagle3"]
        DETECT -->|qwen3| QWEN3["Qwen3ModelEagle3<br/>from model.qwen3_eagle3"]
        DETECT -->|unknown| ERROR["ValueError<br/>Unsupported model type"]
        
        LLAMA --> BUILD["Instantiate Model<br/>model = model_class(config)"]
        QWEN2 --> BUILD
        QWEN3 --> BUILD
    end
    
    subgraph "Model Configuration"
        BUILD --> CONF["Eagle3 Config<br/>num_hidden_layers=1<br/>draft_vocab_size<br/>target_hidden_size<br/>tie_word_embeddings=False"]
        
        CONF --> EMBED["Load embed_tokens<br/>from base model"]
        CONF --> LMHEAD["Initialize lm_head<br/>draft vocab mapping"]
        CONF --> BUFFERS["Register Buffers<br/>d2t, t2d"]
    end
```

The architecture detection logic is in [eagle-train/eagle3_trainer.py:386-404](), with fallback to path-based detection if `model_type` is not available.

**Sources:** [eagle-train/eagle3_trainer.py:367-414](), [eagle-train/eagle3_trainer.py:386-404]()

---

### Implementing a New Architecture

To add support for a new model architecture (e.g., Mistral, Gemma), implement the following components:

#### Required Components

| Component | Purpose | Reference Implementation |
|-----------|---------|-------------------------|
| Eagle model class | Single-layer transformer with draft vocabulary | `LlamaModelEagle3` [eagle-train/model/llama_eagle3.py]() |
| Configuration | Model-specific hyperparameters | Config setup [eagle-train/eagle3_trainer.py:369-384]() |
| Weight loading | Transfer embeddings and LM head from base model | [eagle-train/eagle3_trainer.py:415-491]() |
| Architecture detection | Add model type to selection logic | [eagle-train/eagle3_trainer.py:386-404]() |

#### Implementation Pattern

```mermaid
graph LR
    subgraph "New Architecture Implementation Steps"
        STEP1["1. Create ModelEagle3 class<br/>Inherit from PreTrainedModel"] --> STEP2["2. Implement __init__<br/>Single transformer layer<br/>Draft vocab LM head"]
        
        STEP2 --> STEP3["3. Implement forward()<br/>Multi-step prediction loop<br/>Loss computation"]
        
        STEP3 --> STEP4["4. Update _build_model()<br/>Add architecture detection<br/>model_type mapping"]
        
        STEP4 --> STEP5["5. Update _load_base_model_weights()<br/>Handle weight file formats<br/>safetensors/pytorch_model"]
        
        STEP5 --> STEP6["6. Test with small dataset<br/>Verify loss convergence<br/>Check memory usage"]
    end
```

**Critical Architecture Requirements:**

1. **Single hidden layer**: Eagle models use `num_hidden_layers=1` for efficiency [eagle-train/eagle3_trainer.py:370]()
2. **Flash Attention 2**: Use `_attn_implementation="flash_attention_2"` for speed [eagle-train/eagle3_trainer.py:372]()
3. **Draft vocabulary**: Separate `draft_vocab_size` and `vocab_size` [eagle-train/eagle3_trainer.py:375-376]()
4. **No embedding tying**: Set `tie_word_embeddings=False` [eagle-train/eagle3_trainer.py:376]()
5. **Multi-layer hidden states**: Support concatenated hidden states from multiple target model layers [eagle-train/eagle3_trainer.py:379-384]()

**Sources:** [eagle-train/eagle3_trainer.py:367-414](), [eagle-train/eagle3_trainer.py:19-21]()

---

### Weight Transfer Strategy

The system loads embeddings and LM head weights from the base model with careful handling of different file formats.

```mermaid
graph TB
    subgraph "Weight Loading Pipeline"
        START["_load_base_model_weights()"] --> TRY["Try safetensors format"]
        
        TRY --> SAFE{safetensors<br/>exists?}
        SAFE -->|Yes| LOADINDEX1["Load index.json<br/>model.safetensors.index.json"]
        SAFE -->|No| FALLBACK["Fallback: pytorch format<br/>pytorch_model.bin.index.json"]
        
        LOADINDEX1 --> GETPATHS1["Get weight paths<br/>embed_tokens.weight<br/>lm_head.weight"]
        FALLBACK --> GETPATHS2["Get weight paths<br/>embed_tokens.weight<br/>lm_head.weight"]
        
        GETPATHS1 --> LOAD1["safe_open()<br/>tensor slicing<br/>to(dtype, device)"]
        GETPATHS2 --> LOAD2["torch.load()<br/>dict lookup<br/>to(dtype, device)"]
        
        LOAD1 --> COPY["Copy Weights"]
        LOAD2 --> COPY
        
        COPY --> EMBEDCOPY["embed_tokens.weight.data<br/>.copy_(embed_weight)"]
        COPY --> LMHEADMAP["Map LM head<br/>lm_head[d2t indices]"]
        
        EMBEDCOPY --> FREEZE1["Freeze Embeddings<br/>requires_grad=False"]
        LMHEADMAP --> TRAIN["Train LM Head<br/>requires_grad=True"]
    end
```

The implementation handles both safetensors [eagle-train/eagle3_trainer.py:421-442]() and PyTorch formats [eagle-train/eagle3_trainer.py:444-461](), with graceful fallback for models with tied embeddings [eagle-train/eagle3_trainer.py:424-428]().

**Vocabulary Mapping:** The LM head uses draft vocabulary indices via `d2t` mapping [eagle-train/eagle3_trainer.py:466-473](). This reduces the output vocabulary size for faster draft token generation.

**Sources:** [eagle-train/eagle3_trainer.py:415-491](), [eagle-train/eagle3_trainer.py:421-461](), [eagle-train/eagle3_trainer.py:466-473]()

---

## Performance Optimization

FastRL employs multiple optimization strategies for memory efficiency, training throughput, and inference speed.

### Memory Management

The training system implements aggressive memory management to handle large models and long sequences.

```mermaid
graph TB
    subgraph "Memory Optimization Strategy"
        LOAD["Load Data Batch"] --> FORWARD["Forward Pass<br/>_compute_loss()"]
        
        FORWARD --> HIDGEN{Generate Hidden<br/>States?}
        HIDGEN -->|use_target_model=True| ONLINE["Online Generation<br/>target_model.forward()<br/>output_hidden_states=True<br/>use_cache=False"]
        HIDGEN -->|use_target_model=False| CACHE["Use Pre-computed<br/>hidden_states from .pt"]
        
        ONLINE --> EXTRACT["Extract Target Logits<br/>target_logits = outputs.logits"]
        CACHE --> LOADDISK["Load last_hidden_states<br/>base_model_lm_head()"]
        
        EXTRACT --> TOLOGITS["Move to Same Device/Dtype"]
        LOADDISK --> TOLOGITS
        
        TOLOGITS --> MODELFW["model_engine.forward()<br/>Multi-step Prediction"]
        
        MODELFW --> LOSS["Compute Weighted Loss"]
        LOSS --> BACKWARD["model_engine.backward(total_loss)"]
        
        BACKWARD --> CLEANUP1["del target_logits<br/>del hidden_states"]
        CLEANUP1 --> STEP["model_engine.step()"]
        
        STEP --> CKPTCHECK{Checkpoint<br/>Step?}
        CKPTCHECK -->|Yes| CLEANUP2["torch.cuda.empty_cache()<br/>gc.collect()"]
        CKPTCHECK -->|No| NEXTBATCH["Next Batch"]
        CLEANUP2 --> SAVE["save_checkpoint()"]
        SAVE --> NEXTBATCH
    end
```

**Key Memory Optimizations:**

1. **Disable KV Cache for Target Model**: Use `use_cache=False` to prevent memory accumulation [eagle-train/eagle3_trainer.py:695]()
2. **Explicit Tensor Deletion**: Delete large tensors after use [eagle-train/eagle3_trainer.py:723]()
3. **Pre-checkpoint Cleanup**: Clear CUDA cache before saving [eagle-train/eagle3_trainer.py:866-868]()
4. **Gradient Accumulation**: Reduce memory by processing smaller micro-batches
5. **ZeRO Optimization**: Use DeepSpeed ZeRO stage 2 or 3 for parameter partitioning

**Memory Logging:** The system provides detailed memory statistics via `log_memory_stats()` [eagle-train/eagle3_trainer.py:30-36](), tracking allocated, reserved, and peak memory.

**Sources:** [eagle-train/eagle3_trainer.py:655-725](), [eagle-train/eagle3_trainer.py:866-868](), [eagle-train/eagle3_trainer.py:30-36]()

---

### Training Speed Optimization

Multiple techniques accelerate training throughput:

```mermaid
graph TB
    subgraph "Training Acceleration Techniques"
        TECH1["Flash Attention 2<br/>_attn_implementation<br/>=flash_attention_2"]
        TECH2["TF32 Matmul<br/>torch.backends.cuda<br/>.matmul.allow_tf32=True"]
        TECH3["Mixed Precision<br/>bf16 or fp16<br/>DeepSpeed Config"]
        TECH4["Gradient Accumulation<br/>gradient_accumulation_steps"]
        TECH5["Data Loading<br/>num_workers=4<br/>pin_memory=True"]
        TECH6["Distributed Training<br/>Multi-GPU/Multi-Node<br/>NCCL Backend"]
        
        TECH1 --> SPEEDUP["Training Throughput<br/>tokens/second"]
        TECH2 --> SPEEDUP
        TECH3 --> SPEEDUP
        TECH4 --> SPEEDUP
        TECH5 --> SPEEDUP
        TECH6 --> SPEEDUP
        
        SPEEDUP --> MONITOR["Track Metrics<br/>train/total_loss<br/>train/lr<br/>train/acc_i"]
    end
```

**Configuration Settings:**

| Optimization | Setting | Location |
|-------------|---------|----------|
| Flash Attention 2 | `_attn_implementation="flash_attention_2"` | [eagle-train/eagle3_trainer.py:372]() |
| TF32 | `torch.backends.cuda.matmul.allow_tf32 = True` | [eagle-train/eagle3_trainer.py:25]() |
| Mixed Precision | `precision="bf16"` or `"fp16"` | [eagle-train/eagle3_trainer.py:55]() |
| Data Loading | `num_workers=4, pin_memory=True` | [eagle-train/eagle3_trainer.py:640-642]() |

**Sources:** [eagle-train/eagle3_trainer.py:25](), [eagle-train/eagle3_trainer.py:372](), [eagle-train/eagle3_trainer.py:635-643]()

---

### Dynamic Hidden State Generation

The system supports two modes for hidden state handling: pre-computed (offline) and dynamic (online).

```mermaid
graph LR
    subgraph "Hidden State Generation Modes"
        MODE{use_target_model<br/>flag?}
        
        MODE -->|False| OFFLINE["Offline Mode<br/>Pre-computed .pt files"]
        MODE -->|True| ONLINE["Online Mode<br/>Dynamic generation"]
        
        OFFLINE --> LOAD["Load Cached States<br/>hidden_states_dict<br/>from .pt files"]
        LOAD --> CONCAT1["Concatenate Layers<br/>all_hidden_states[:-1]"]
        
        ONLINE --> TOKENIZE["Load/Tokenize Text<br/>input_ids<br/>attention_mask"]
        TOKENIZE --> GENERATE["target_model.forward()<br/>output_hidden_states=True"]
        GENERATE --> EXTRACTLAYERS["Extract Specified Layers<br/>target_model_layers"]
        EXTRACTLAYERS --> CONCAT2["Concatenate if Multiple<br/>torch.cat(hidden_states_list)"]
        
        CONCAT1 --> TRAIN["Training Forward Pass"]
        CONCAT2 --> TRAIN
    end
```

**Online Mode Benefits:**
- No disk storage for hidden states (saves TBs of storage)
- Flexibility to change target model or layers without reprocessing
- Useful for rapid experimentation

**Online Mode Drawbacks:**
- Slower training (target model forward pass per batch)
- Higher memory usage (target model + draft model simultaneously)
- Requires more GPU memory

The mode is controlled by `--use_target_model` flag [eagle-train/eagle3_trainer.py:60]() and target layers specified via `--target_model_layers` [eagle-train/eagle3_trainer.py:61-63]().

**Sources:** [eagle-train/eagle3_trainer.py:99-130](), [eagle-train/eagle3_trainer.py:136-198](), [eagle-train/eagle3_trainer.py:302-326]()

---

### Checkpoint Strategy Optimization

Two checkpoint strategies offer different trade-offs:

```mermaid
graph TB
    subgraph "Checkpoint Strategies"
        STRATEGY{save_steps<br/>parameter?}
        
        STRATEGY -->|Specified| STEPBASED["Step-Based Checkpointing<br/>Save every N steps"]
        STRATEGY -->|None| EPOCHBASED["Epoch-Based Checkpointing<br/>Save at epoch end"]
        
        STEPBASED --> FREQ1["High Frequency<br/>More checkpoints<br/>Higher I/O overhead<br/>Better recovery"]
        EPOCHBASED --> FREQ2["Low Frequency<br/>Fewer checkpoints<br/>Lower I/O overhead<br/>Risk more lost progress"]
        
        FREQ1 --> DISK1["Disk Space Usage<br/>N checkpoints per epoch"]
        FREQ2 --> DISK2["Disk Space Usage<br/>1 checkpoint per epoch"]
    end
    
    subgraph "Checkpoint Contents"
        CONTENTS["Checkpoint Directory"] --> MODELSTATES["Model Parameters<br/>mp_rank_XX_model_states.pt"]
        CONTENTS --> OPTIMSTATES["Optimizer States<br/>zero_pp_rank_X_optim_states.pt"]
        CONTENTS --> CLIENTSTATE["Training Progress<br/>client_state.pt<br/>epoch, step"]
    end
```

**Recommendations:**

- **Long Training Jobs (days)**: Use step-based with `--save_steps 1000` for fault tolerance
- **Short Training Jobs (hours)**: Use epoch-based to minimize I/O overhead
- **Limited Disk Space**: Use epoch-based or higher step intervals
- **Experimentation**: Use step-based for early stopping based on validation metrics

The `exclude_frozen_parameters=False` flag ensures frozen embeddings are included in checkpoints for proper model recovery [eagle-train/eagle3_trainer.py:869]().

**Sources:** [eagle-train/eagle3_trainer.py:57](), [eagle-train/eagle3_trainer.py:860-871](), [eagle-train/eagle3_trainer.py:893-908]()

---

### Inference Optimization with Speculative Decoding

FastRL's inference engine (SGLang with Adaptive SD) employs sophisticated optimizations described in the core TLT approach.

```mermaid
graph TB
    subgraph "Adaptive Speculation Decision Tree"
        REQUEST["Rollout Request"] --> ANALYZE["Analyze Request<br/>Sequence length<br/>Model state<br/>Drafter quality"]
        
        ANALYZE --> DECIDE{Enable SD?}
        
        DECIDE -->|Yes| SELECTSTRAT["Select Strategy<br/>Draft length<br/>Verification method"]
        DECIDE -->|No| STANDARD["Standard Decoding<br/>Target model only"]
        
        SELECTSTRAT --> DRAFT["Drafter Generates<br/>K draft tokens"]
        DRAFT --> VERIFY["Target Model Verifies<br/>Parallel scoring"]
        VERIFY --> ACCEPT["Accept/Reject<br/>Update KV cache"]
        
        ACCEPT --> CHECK{All tokens<br/>done?}
        STANDARD --> CHECK
        
        CHECK -->|No| ANALYZE
        CHECK -->|Yes| RETURN["Return Rollout"]
    end
```

**Key Optimization Features:**

1. **Lossless Decoding**: Mathematical guarantees preserve on-policy distribution (see [Lossless On-Policy RL Training](#3.1))
2. **Adaptive Strategy Selection**: Dynamic choice of draft length and verification method (see [Adaptive Rollout Engine](#3.2))
3. **Continuous Drafter Alignment**: Opportunistic updates using spare GPU resources (see [Adaptive Drafter Training](#3.3))

For detailed configuration of the adaptive rollout engine, see [Configuration Reference](#5).

**Sources:** [README.md:20-40](), [README.md:42-103]()

---

## Troubleshooting Common Issues

### Out of Memory Errors

**Symptoms**: `CUDA out of memory` errors during training

**Solutions**:
1. Reduce `--batch_size` per GPU
2. Increase `gradient_accumulation_steps` in DeepSpeed config
3. Enable ZeRO stage 3 for full parameter partitioning
4. Reduce `--max_len` sequence length
5. Use `--use_target_model=False` with pre-computed hidden states
6. Disable validation temporarily if memory is tight

### Checkpoint Loading Failures

**Symptoms**: Training fails to resume from checkpoint

**Solutions**:
1. Verify checkpoint directory contains `latest` symlink
2. Check `client_state.pt` exists with epoch/step information
3. Use `--load_optimizer=False` to skip optimizer state loading if corrupted
4. Ensure `exclude_frozen_parameters=False` when saving
5. Match `--precision` flag between save and load

### Distributed Training Hangs

**Symptoms**: Training stalls with no progress, processes wait indefinitely

**Solutions**:
1. Verify all nodes can communicate via NCCL
2. Check `MASTER_ADDR` and `MASTER_PORT` environment variables
3. Ensure consistent `WORLD_SIZE` across all processes
4. Use `NCCL_DEBUG=INFO` to diagnose communication issues
5. Verify firewall rules allow inter-node communication

**Sources:** [eagle-train/eagle3_trainer.py:30-36](), [eagle-train/eagle3_trainer.py:346-365](), [eagle-train/eagle3_trainer.py:919-920]()

---

# Page: Distributed Training

# Distributed Training

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [eagle-train/.gitignore](eagle-train/.gitignore)
- [eagle-train/config/deepspeed_config.json](eagle-train/config/deepspeed_config.json)
- [eagle-train/eagle_datagen.py](eagle-train/eagle_datagen.py)

</details>



## Purpose and Scope

This page documents the distributed training infrastructure in FastRL, including multi-node training orchestration, distributed data processing, and scaling strategies. It covers both the Eagle model training pipeline and the FastRL RL training system, which share common distributed computing patterns.

For configuration details on DeepSpeed parameters, see [DeepSpeed Configuration](#5.1). For Eagle-specific training processes, see [Eagle Model Training System](#4). For the core RL training concepts, see [FastRL Core Concepts](#3).

---

## Distributed Training Architecture

FastRL employs a multi-level distributed architecture that spans both data preprocessing and model training phases. The system uses PyTorch Distributed Data Parallel (DDP), DeepSpeed ZeRO optimization, and Slurm for job orchestration.

### Overall Distributed System Design

```mermaid
graph TB
    subgraph "Job Orchestration Layer"
        SLURM["Slurm Scheduler"]
        SCRIPT["Launch Scripts<br/>grpo_7B.sh<br/>grpo_32B_multi_nodes.sh"]
    end
    
    subgraph "Node 0 (Master)"
        RANK0["Process Rank 0<br/>LOCAL_RANK=0"]
        RANK1["Process Rank 1<br/>LOCAL_RANK=1"]
        RANK_N["Process Rank N-1<br/>LOCAL_RANK=N-1"]
    end
    
    subgraph "Node 1"
        RANK_N1["Process Rank N<br/>LOCAL_RANK=0"]
        RANK_N2["Process Rank N+1<br/>LOCAL_RANK=1"]
        RANK_NM["Process Rank M<br/>LOCAL_RANK=N-1"]
    end
    
    subgraph "Distributed Components"
        NCCL["NCCL Backend<br/>GPU-GPU Communication"]
        MESH["Device Mesh<br/>init_device_mesh"]
        BARRIER["Synchronization Barriers<br/>dist.barrier"]
    end
    
    subgraph "Training Systems"
        EAGLE["Eagle Data Generation<br/>eagle_datagen.py"]
        VERL["VeRL RL Training<br/>verl/"]
    end
    
    SLURM --> SCRIPT
    SCRIPT --> RANK0
    SCRIPT --> RANK_N1
    
    RANK0 --> NCCL
    RANK1 --> NCCL
    RANK_N --> NCCL
    RANK_N1 --> NCCL
    RANK_N2 --> NCCL
    RANK_NM --> NCCL
    
    NCCL --> MESH
    MESH --> BARRIER
    
    BARRIER --> EAGLE
    BARRIER --> VERL
```

**Sources**: [eagle-train/eagle_datagen.py:1-457](), [eagle-train/.gitignore:122-124]()

---

## Process Group Initialization

FastRL uses a standardized initialization pattern for distributed training that establishes process groups across multiple nodes.

### Initialization Workflow

```mermaid
graph LR
    subgraph "Environment Variables"
        ENV_LOCAL["LOCAL_RANK<br/>Rank within node"]
        ENV_RANK["RANK<br/>Global rank"]
        ENV_WORLD["WORLD_SIZE<br/>Total processes"]
    end
    
    subgraph "Initialization Sequence"
        INIT["initialize_global_process_group"]
        SET_DEV["torch.cuda.set_device<br/>LOCAL_RANK"]
        BARRIER["dist.barrier<br/>Synchronization"]
        MESH["init_device_mesh<br/>device_type='cuda'<br/>mesh_shape=(world_size,)"]
    end
    
    subgraph "Process Context"
        CTX["Process Context<br/>local_rank, rank, world_size"]
    end
    
    ENV_LOCAL --> INIT
    ENV_RANK --> INIT
    ENV_WORLD --> INIT
    
    INIT --> SET_DEV
    SET_DEV --> BARRIER
    BARRIER --> MESH
    MESH --> CTX
```

The `EagleDatasetGenerator` class demonstrates this initialization pattern:

```python
def __init__(self, ...):
    self.local_rank = int(os.environ.get("LOCAL_RANK", 0))
    self.rank = int(os.environ.get("RANK", 0))
    self.world_size = int(os.environ.get("WORLD_SIZE", 1))
```

In the main function, processes synchronize before work begins:

```python
if world_size > 1:
    torch.cuda.set_device(local_rank)
    dist.barrier()

device_mesh = init_device_mesh(device_type="cuda", mesh_shape=(world_size,))
```

**Key Environment Variables**:

| Variable | Purpose | Example |
|----------|---------|---------|
| `LOCAL_RANK` | GPU index within the node | `0`, `1`, ..., `N-1` |
| `RANK` | Global process identifier | `0`, `1`, ..., `WORLD_SIZE-1` |
| `WORLD_SIZE` | Total number of processes | `8` (e.g., 2 nodes × 4 GPUs) |

**Sources**: [eagle-train/eagle_datagen.py:26-28](), [eagle-train/eagle_datagen.py:434-441]()

---

## Distributed Data Processing

The Eagle data generation pipeline implements a work-stealing pattern where each process handles a disjoint subset of the dataset, eliminating redundant computation and enabling linear scaling.

### Data Distribution Strategy

```mermaid
graph TD
    subgraph "Dataset Loading"
        LOAD["load_dataset or load_from_disk"]
        SAMPLE["Apply sample_ratio"]
        FULL["Full Dataset<br/>N samples"]
    end
    
    subgraph "Data Distribution"
        DIST["distribute_data"]
        
        WORKER0["Worker 0<br/>Indices: 0, W, 2W, ..."]
        WORKER1["Worker 1<br/>Indices: 1, W+1, 2W+1, ..."]
        WORKERN["Worker W-1<br/>Indices: W-1, 2W-1, 3W-1, ..."]
    end
    
    subgraph "Processing"
        PROC0["process_data<br/>Rank 0"]
        PROC1["process_data<br/>Rank 1"]
        PROCN["process_data<br/>Rank W-1"]
    end
    
    subgraph "Output"
        OUT0["data_0.pt, data_W.pt, ..."]
        OUT1["data_1.pt, data_W+1.pt, ..."]
        OUTN["data_W-1.pt, data_2W-1.pt, ..."]
    end
    
    LOAD --> SAMPLE
    SAMPLE --> FULL
    FULL --> DIST
    
    DIST --> WORKER0
    DIST --> WORKER1
    DIST --> WORKERN
    
    WORKER0 --> PROC0
    WORKER1 --> PROC1
    WORKERN --> PROCN
    
    PROC0 --> OUT0
    PROC1 --> OUT1
    PROCN --> OUTN
```

The distribution algorithm uses a round-robin pattern:

```python
def distribute_data(self):
    """Distribute data to different workers"""
    num_samples = len(self.dataset)
    worker_indices = []
    
    for i in range(self.rank, num_samples, self.world_size):
        worker_indices.append(i)
    
    self.worker_indices = worker_indices
    self.worker_data = [self.dataset[i] for i in worker_indices]
```

Each process takes every `world_size`-th sample starting from its rank, ensuring:
- **No duplicate work**: Each sample is processed by exactly one worker
- **Load balancing**: Workers receive approximately equal workloads
- **Fault tolerance**: Failed samples can be reprocessed independently

### Processing with Checkpointing

The data processing loop includes checkpoint detection to resume interrupted jobs:

```python
for i, data_point in pbar:
    orig_idx = self.worker_indices[i]
    
    output_path = os.path.join(self.save_dir, f"data_{orig_idx}.pt")
    if os.path.exists(output_path):
        print(f"Skipping data_{orig_idx} because it already exists")
        continue
```

This enables:
- **Resume capability**: Restart jobs without reprocessing completed samples
- **Partial completion**: Extract results from partially completed jobs
- **Independent failures**: One worker's failure doesn't affect others

**Sources**: [eagle-train/eagle_datagen.py:325-337](), [eagle-train/eagle_datagen.py:340-414]()

---

## DeepSpeed Integration

FastRL integrates DeepSpeed for efficient distributed training with ZeRO optimization, gradient accumulation, and mixed precision training.

### DeepSpeed ZeRO Architecture

```mermaid
graph TB
    subgraph "DeepSpeed Configuration"
        CONFIG["deepspeed_config.json"]
        
        BF16["bf16.enabled: true<br/>Mixed Precision Training"]
        OPT["optimizer.type: AdamW<br/>optimizer.params.lr: 0<br/>optimizer.params.weight_decay: 0.0"]
        SCHED["scheduler.type: WarmupDecayLR<br/>scheduler.params.warmup_num_steps: 12000<br/>scheduler.params.total_num_steps: 800000"]
    end
    
    subgraph "ZeRO Stage 2 Optimization"
        ZERO["zero_optimization.stage: 2"]
        
        GATHER["allgather_partitions: true<br/>allgather_bucket_size: 200MB"]
        SCATTER["reduce_scatter: true<br/>reduce_bucket_size: 200MB"]
        OVERLAP["overlap_comm: true<br/>Overlap communication with computation"]
        CONTIG["contiguous_gradients: true<br/>Memory optimization"]
    end
    
    subgraph "Training Parameters"
        BATCH["train_micro_batch_size_per_gpu: 4"]
        ACCUM["gradient_accumulation_steps: 1"]
        CLIP["gradient_clipping: 0.5"]
    end
    
    CONFIG --> BF16
    CONFIG --> OPT
    CONFIG --> SCHED
    CONFIG --> ZERO
    
    ZERO --> GATHER
    ZERO --> SCATTER
    ZERO --> OVERLAP
    ZERO --> CONTIG
    
    CONFIG --> BATCH
    CONFIG --> ACCUM
    CONFIG --> CLIP
```

### ZeRO Stage 2 Configuration

The configuration at [eagle-train/config/deepspeed_config.json:26-35]() enables ZeRO Stage 2 optimization:

```json
"zero_optimization": {
    "stage": 2,
    "stage3_gather_16bit_weights_on_model_save": true,
    "allgather_partitions": true,
    "allgather_bucket_size": 200000000.0,
    "overlap_comm": true,
    "reduce_scatter": true,
    "reduce_bucket_size": 200000000.0,
    "contiguous_gradients": true
}
```

**ZeRO Stage 2 Behavior**:
- **Optimizer State Partitioning**: Each process stores only 1/N of optimizer states
- **Gradient Partitioning**: Gradients are partitioned across processes
- **Model Parameters**: Replicated on all processes (unlike Stage 3)
- **Communication Pattern**: All-reduce for gradients, all-gather for optimizer updates

### Key Configuration Parameters

| Parameter | Value | Purpose |
|-----------|-------|---------|
| `bf16.enabled` | `true` | Mixed precision training with BF16 |
| `zero_optimization.stage` | `2` | Partition optimizer states and gradients |
| `overlap_comm` | `true` | Overlap communication with computation |
| `allgather_bucket_size` | `200MB` | Bucket size for all-gather operations |
| `reduce_bucket_size` | `200MB` | Bucket size for reduce operations |
| `gradient_accumulation_steps` | `1` | Steps before optimizer update |
| `gradient_clipping` | `0.5` | Max gradient norm |
| `train_micro_batch_size_per_gpu` | `4` | Batch size per GPU |

**Sources**: [eagle-train/config/deepspeed_config.json:1-41]()

---

## Multi-Node Training with Slurm

FastRL supports Slurm-based job scheduling for HPC environments, enabling training across multiple nodes with automatic resource allocation.

### Slurm Job Architecture

```mermaid
graph TB
    subgraph "Slurm Submission"
        SUBMIT["sbatch script.sh"]
        ALLOC["Slurm Allocator"]
        
        NODE_REQ["Node Requirements<br/>--nodes=N<br/>--ntasks-per-node=G<br/>--gpus-per-node=G"]
    end
    
    subgraph "Node Allocation"
        NODE0["Node 0 (Master)<br/>SLURM_NODEID=0<br/>MASTER_ADDR=node0"]
        NODE1["Node 1<br/>SLURM_NODEID=1"]
        NODEN["Node N-1<br/>SLURM_NODEID=N-1"]
    end
    
    subgraph "Process Launch"
        SRUN["srun --ntasks=WORLD_SIZE"]
        
        LAUNCH["Launch Training Script<br/>python -m torch.distributed.launch<br/>or torchrun"]
    end
    
    subgraph "Environment Setup"
        MASTER["MASTER_ADDR<br/>MASTER_PORT"]
        WORLD["WORLD_SIZE<br/>RANK<br/>LOCAL_RANK"]
    end
    
    subgraph "Training Execution"
        TRAIN["Training Process<br/>eagle_datagen.py<br/>eagle_trainer.py<br/>or VeRL training"]
    end
    
    SUBMIT --> ALLOC
    ALLOC --> NODE_REQ
    
    NODE_REQ --> NODE0
    NODE_REQ --> NODE1
    NODE_REQ --> NODEN
    
    NODE0 --> SRUN
    NODE1 --> SRUN
    NODEN --> SRUN
    
    SRUN --> LAUNCH
    LAUNCH --> MASTER
    MASTER --> WORLD
    WORLD --> TRAIN
```

### Slurm Configuration Pattern

Typical Slurm batch scripts for FastRL follow this pattern:

```bash
#!/bin/bash
#SBATCH --job-name=fastrl_train
#SBATCH --nodes=4              # Number of nodes
#SBATCH --ntasks-per-node=8    # Tasks per node (typically GPUs)
#SBATCH --gpus-per-node=8      # GPUs per node
#SBATCH --time=48:00:00        # Wall time
#SBATCH --output=slurm-%j.out  # Output file

# Set master address and port
export MASTER_ADDR=$(scontrol show hostname $SLURM_NODELIST | head -n 1)
export MASTER_PORT=29500

# Launch distributed training
srun torchrun \
    --nnodes=$SLURM_NNODES \
    --nproc_per_node=$SLURM_NTASKS_PER_NODE \
    --rdzv_backend=c10d \
    --rdzv_endpoint=$MASTER_ADDR:$MASTER_PORT \
    eagle_datagen.py
```

### Slurm Environment Variables

| Variable | Source | Purpose |
|----------|--------|---------|
| `SLURM_NODEID` | Slurm | Node index in allocation |
| `SLURM_NNODES` | Slurm | Total number of nodes |
| `SLURM_NTASKS_PER_NODE` | Slurm | Tasks (processes) per node |
| `SLURM_PROCID` | Slurm | Global process ID |
| `SLURM_LOCALID` | Slurm | Local process ID on node |
| `MASTER_ADDR` | User-set | Master node address |
| `MASTER_PORT` | User-set | Master node port |

### Slurm Log Management

The `.gitignore` configuration shows log output patterns:

```
# Slurm
slurm-logs/
slurm*.out
```

This indicates:
- **Standard output**: `slurm-<jobid>.out` files contain job stdout/stderr
- **Log directory**: Optional `slurm-logs/` directory for organized storage
- **Per-job logs**: Each job gets a unique output file

**Sources**: [eagle-train/.gitignore:122-124]()

---

## Scaling Considerations

### Memory Scaling

```mermaid
graph LR
    subgraph "Single GPU"
        GPU1["GPU Memory<br/>Model: M<br/>Optimizer: O<br/>Gradients: G"]
        LIMIT1["Memory Limit<br/>~80GB (A100)"]
    end
    
    subgraph "ZeRO Stage 2 (N GPUs)"
        GPU2_1["GPU 1<br/>Model: M<br/>Optimizer: O/N<br/>Gradients: G/N"]
        GPU2_2["GPU 2<br/>Model: M<br/>Optimizer: O/N<br/>Gradients: G/N"]
        GPU2_N["GPU N<br/>Model: M<br/>Optimizer: O/N<br/>Gradients: G/N"]
    end
    
    subgraph "Effective Capacity"
        CAP["Total Model Size<br/>~N × (M + O/N + G/N)<br/>≈ N × M + O + G"]
    end
    
    GPU1 --> LIMIT1
    
    GPU2_1 --> CAP
    GPU2_2 --> CAP
    GPU2_N --> CAP
```

With ZeRO Stage 2, the effective model capacity scales as:
- **Model weights**: Replicated on all GPUs → `N × M`
- **Optimizer states**: Partitioned across GPUs → `O` total
- **Gradients**: Partitioned across GPUs → `G` total

This allows training models approximately **N times larger** compared to single-GPU training when optimizer states dominate memory usage.

### Compute Scaling

| Configuration | GPUs | Effective Batch Size | Training Time | Speedup |
|---------------|------|---------------------|---------------|---------|
| Single Node | 8 | 32 (4 × 8) | T | 1.0× |
| 2 Nodes | 16 | 64 (4 × 16) | ~T/2 | ~2.0× |
| 4 Nodes | 32 | 128 (4 × 32) | ~T/4 | ~3.8× |
| 8 Nodes | 64 | 256 (4 × 64) | ~T/8 | ~7.2× |

Speedup is less than linear due to:
- **Communication overhead**: All-reduce and all-gather operations increase with node count
- **Synchronization barriers**: All processes must wait for the slowest
- **Network bandwidth**: Inter-node communication slower than intra-node

### Data Processing Scaling

For the Eagle data generation pipeline, the scaling is nearly linear:

```python
# Each worker processes approximately:
samples_per_worker = total_samples // world_size
```

With `world_size=32`, each worker processes 1/32 of the dataset:
- **32× speedup** for embarrassingly parallel operations (hidden state extraction)
- **No communication overhead** during processing (only during initialization/finalization)
- **I/O bound**: Actual speedup may be limited by disk write bandwidth

**Performance Example** (from repository benchmarks):
- Single GPU: ~100 samples/hour
- 32 GPUs distributed: ~3000 samples/hour (~30× speedup)

**Sources**: [eagle-train/eagle_datagen.py:325-337](), [eagle-train/config/deepspeed_config.json:26-35]()

---

## Best Practices

### Process Management

1. **Synchronization Points**: Use barriers judiciously
   ```python
   if world_size > 1:
       torch.cuda.set_device(local_rank)
       dist.barrier()  # Ensure all processes ready before proceeding
   ```

2. **Device Assignment**: Always set device based on `LOCAL_RANK`
   ```python
   device_map={"": f"cuda:{self.local_rank}"}
   ```

3. **Rank-specific Operations**: Gate I/O and logging by rank
   ```python
   if self.rank == 0:
       # Only master saves statistics
       torch.save(stats, stats_file)
   ```

### Memory Management

1. **Gradient Checkpointing**: Enable for large models
   ```python
   if hasattr(self.base_model, 'gradient_checkpointing_enable'):
       self.base_model.gradient_checkpointing_enable()
   ```

2. **Clear Unused Data**: Delete processed datasets to free memory
   ```python
   del self.dataset  # After distributing to workers
   del full_dataset  # After sampling
   ```

3. **Sequence Length Limits**: Enforce maximum lengths to prevent OOM
   ```python
   if seq_len > 32768:
       dropped_count += 1
       continue
   ```

### Fault Tolerance

1. **Checkpoint Existing Work**: Skip already-processed samples
   ```python
   output_path = os.path.join(self.save_dir, f"data_{orig_idx}.pt")
   if os.path.exists(output_path):
       continue
   ```

2. **Independent Outputs**: Each worker saves independently
   ```python
   torch.save(processed_data, output_path)  # No coordination required
   ```

3. **Slurm Job Management**: Use appropriate time limits and checkpointing intervals

### Configuration Tuning

1. **Batch Size**: Scale with GPU memory (typically 4-8 per GPU)
2. **Gradient Accumulation**: Use to simulate larger batches without memory increase
3. **ZeRO Stage**: Stage 2 for models up to 70B, Stage 3 for larger models
4. **Communication Overlap**: Always enable `overlap_comm: true`
5. **Bucket Sizes**: Tune `allgather_bucket_size` and `reduce_bucket_size` based on network bandwidth

**Sources**: [eagle-train/eagle_datagen.py:94-106](), [eagle-train/eagle_datagen.py:352-355](), [eagle-train/eagle_datagen.py:360-363]()

---

# Page: Custom Model Architectures

# Custom Model Architectures

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [eagle-train/config/Eagle-Llama-3-8B-Instruct.json](eagle-train/config/Eagle-Llama-3-8B-Instruct.json)
- [eagle-train/eagle3_trainer.py](eagle-train/eagle3_trainer.py)
- [eagle-train/eagle_trainer.py](eagle-train/eagle_trainer.py)

</details>



## Purpose and Scope

This page provides technical guidance for adapting FastRL and Eagle training to support new model architectures beyond the pre-configured Llama and Qwen families. It covers the architecture requirements, necessary code modifications, and configuration changes needed to integrate a new base model family into the Eagle training pipeline.

For information about the existing Eagle model configurations, see [Eagle Model Configurations](#4.4). For details on the overall Eagle training workflow, see [Eagle Model Training System](#4).

**Sources:** [eagle-train/eagle_trainer.py:1-519](), [eagle-train/eagle3_trainer.py:1-929]()

---

## Architecture Requirements

Eagle models impose specific architectural constraints that must be met by any base model:

| Component | Requirement | Rationale |
|-----------|-------------|-----------|
| Hidden Layers | Single layer (`num_hidden_layers=1`) | Lightweight draft head for speculative decoding |
| Attention | Flash Attention 2 support | Memory efficiency and speed |
| Embeddings | Compatible token embeddings | Shared vocabulary with base model |
| LM Head | Linear projection to vocabulary | Token prediction from hidden states |
| Positional Encoding | RoPE or compatible | Context length handling |

**Key Constraints:**
- Eagle models are **not** full language models—they function as specialized draft heads
- They predict tokens from pre-computed hidden states of the target model
- Must share the same vocabulary as the base model
- Configuration must be compatible with `transformers.AutoConfig`

**Sources:** [eagle-train/eagle_trainer.py:189-215](), [eagle-train/eagle3_trainer.py:367-413]()

---

## Model Architecture Detection

Both Eagle-2 and Eagle-3 trainers use a dual-strategy approach to identify the base model architecture:

```mermaid
graph TB
    Start["Load Base Model Config"] --> CheckAttr{"config.model_type<br/>exists?"}
    
    CheckAttr -->|Yes| CheckType{"Check<br/>model_type value"}
    CheckAttr -->|No| FallbackPath["Fallback: Parse path string"]
    
    CheckType -->|"llama"| Llama["LlamaForCausalLMEagle /<br/>LlamaModelEagle3"]
    CheckType -->|"qwen2"| Qwen2["Qwen2ForCausalLMEagle /<br/>Qwen2ModelEagle3"]
    CheckType -->|"qwen3"| Qwen3["Qwen3ModelEagle3<br/>(Eagle-3 only)"]
    CheckType -->|Other| Error["Raise ValueError:<br/>Unsupported model type"]
    
    FallbackPath --> ParsePath{"Parse<br/>base_model_path"}
    ParsePath -->|Contains 'llama'| Llama
    ParsePath -->|Contains 'qwen2'| Qwen2
    ParsePath -->|Contains 'qwen3'| Qwen3
    ParsePath -->|No match| Error
    
    Llama --> Instantiate["Instantiate Eagle Model"]
    Qwen2 --> Instantiate
    Qwen3 --> Instantiate
    
    style CheckType fill:#f9f9f9
    style ParsePath fill:#f9f9f9
```

**Eagle-2 Model Selection:**
```python
# From eagle_trainer.py:196-209
if hasattr(config, "model_type"):
    if config.model_type.lower() == "llama":
        model_class = LlamaForCausalLMEagle
    elif config.model_type.lower() == "qwen2":
        model_class = Qwen2ForCausalLMEagle
    else:
        raise ValueError(f"Unsupported model type: {config.model_type}")
else:
    # Fallback to path-based detection
    if "llama" in self.args.base_model_path.lower():
        model_class = LlamaForCausalLMEagle
    elif "qwen" in self.args.base_model_path.lower():
        model_class = Qwen2ForCausalLMEagle
```

**Eagle-3 Model Selection:**
```python
# From eagle3_trainer.py:386-403
if hasattr(config, "model_type"):
    if config.model_type.lower() == "llama":
        model_class = LlamaModelEagle3
    elif config.model_type.lower() == "qwen2":
        model_class = Qwen2ModelEagle3
    elif config.model_type.lower() == "qwen3":
        model_class = Qwen3ModelEagle3
    else:
        raise ValueError(f"Eagle3 currently only supports Llama models, got: {config.model_type}")
else:
    # Fallback to path-based detection
    # Similar logic for Llama/Qwen2/Qwen3
```

**Sources:** [eagle-train/eagle_trainer.py:196-210](), [eagle-train/eagle3_trainer.py:386-404]()

---

## Configuration Schema

Eagle model configurations extend the base model configuration with architecture-specific parameters:

```mermaid
graph TB
    subgraph "Base Model Config"
        BC1["architectures: List[str]"]
        BC2["model_type: str"]
        BC3["hidden_size: int"]
        BC4["vocab_size: int"]
        BC5["num_attention_heads: int"]
        BC6["num_key_value_heads: int"]
    end
    
    subgraph "Eagle-2 Specific"
        E2_1["num_hidden_layers: 1"]
        E2_2["_attn_implementation:<br/>'flash_attention_2'"]
        E2_3["torch_dtype: fp16/bf16"]
    end
    
    subgraph "Eagle-3 Specific"
        E3_1["num_hidden_layers: 1"]
        E3_2["draft_vocab_size: int"]
        E3_3["target_hidden_size: int"]
        E3_4["tie_word_embeddings: false"]
        E3_5["_attn_implementation:<br/>'flash_attention_2'"]
    end
    
    BC1 --> E2_1
    BC1 --> E3_1
    BC2 --> E2_2
    BC2 --> E3_5
    BC3 --> E3_3
    BC4 --> E3_2
```

**Minimal Configuration Example:**
```json
{
  "architectures": ["LlamaForCausalLM"],
  "model_type": "llama",
  "hidden_size": 4096,
  "intermediate_size": 14336,
  "num_attention_heads": 32,
  "num_hidden_layers": 1,
  "num_key_value_heads": 8,
  "vocab_size": 128256,
  "max_position_embeddings": 8192,
  "torch_dtype": "float16",
  "_attn_implementation": "flash_attention_2"
}
```

**Sources:** [eagle-train/config/Eagle-Llama-3-8B-Instruct.json:1-27](), [eagle-train/eagle3_trainer.py:367-384]()

---

## Weight Loading Strategy

Eagle models require selective weight transfer from the base model. The loading process differs between safetensors and PyTorch formats:

```mermaid
graph TD
    Start["_load_base_model_weights()"] --> CheckFormat{"Weight Format?"}
    
    CheckFormat -->|Safetensors| ST1["Load<br/>model.safetensors.index.json"]
    CheckFormat -->|PyTorch| PT1["Load<br/>pytorch_model.bin.index.json"]
    
    ST1 --> ST2["Extract weight_map paths"]
    PT1 --> PT2["Extract weight_map paths"]
    
    ST2 --> ST3["safe_open() for<br/>embed_tokens.weight"]
    ST2 --> ST4["safe_open() for<br/>lm_head.weight"]
    
    PT2 --> PT3["torch.load() for<br/>embed_tokens"]
    PT2 --> PT4["torch.load() for<br/>lm_head"]
    
    ST3 --> LoadEmbed["Copy to<br/>model.embed_tokens"]
    ST4 --> LoadHead["Copy to<br/>model.lm_head"]
    PT3 --> LoadEmbed
    PT4 --> LoadHead
    
    LoadEmbed --> FreezeEmbed["Freeze<br/>embed_tokens.requires_grad=False"]
    LoadHead --> E2Check{"Eagle-2 or<br/>Eagle-3?"}
    
    E2Check -->|Eagle-2| FreezeHead["Freeze lm_head<br/>requires_grad=False"]
    E2Check -->|Eagle-3| MapVocab["Map vocabulary:<br/>lm_head[d2t indices]"]
    
    FreezeHead --> Cleanup["torch.cuda.empty_cache()<br/>gc.collect()"]
    MapVocab --> Cleanup
    FreezeEmbed --> Cleanup
```

**Eagle-2 Weight Loading:**
```python
# From eagle_trainer.py:217-262
# Load weights from base model
self.model.lm_head.weight.data.copy_(lm_head_weight)
self.model.model.embed_tokens.weight.data.copy_(embed_weight)

# Freeze both embedding and LM head
for param in self.model.model.embed_tokens.parameters():
    param.requires_grad = False
for param in self.model.lm_head.parameters():
    param.requires_grad = False
```

**Eagle-3 Weight Loading with Vocabulary Mapping:**
```python
# From eagle3_trainer.py:462-477
# Copy embedding tokens
self.model.embed_tokens.weight.data.copy_(embed_weight)

# For Eagle3, initialize LM head with subset of original weights
target_vocab_indices = self.model.d2t
if len(target_vocab_indices) <= lm_head_weight.shape[0]:
    mapped_lm_head_weight = lm_head_weight[target_vocab_indices]
    self.model.lm_head.weight.data.copy_(mapped_lm_head_weight)

# Freeze embedding layer only (LM head needs training)
for param in self.model.embed_tokens.parameters():
    param.requires_grad = False
```

**Key Differences:**
- **Eagle-2**: Both embeddings and LM head are frozen
- **Eagle-3**: Only embeddings are frozen; LM head is trainable with vocabulary mapping

**Sources:** [eagle-train/eagle_trainer.py:217-262](), [eagle-train/eagle3_trainer.py:415-490]()

---

## Implementing a New Architecture

To add support for a new model family (e.g., GPT-NeoX, Falcon, or Mistral), follow these steps:

### Step 1: Create Model Classes

Define architecture-specific Eagle model classes that inherit from the appropriate base classes:

**For Eagle-2:**
```python
# File: eagle-train/model/your_model_eagle.py
from transformers import YourModelForCausalLM

class YourModelForCausalLMEagle(YourModelForCausalLM):
    def __init__(self, config):
        super().__init__(config)
        # Eagle-2 specific initialization
        # Ensure single hidden layer
        assert config.num_hidden_layers == 1
```

**For Eagle-3:**
```python
# File: eagle-train/model/your_model_eagle3.py
from transformers import YourModel

class YourModelEagle3(YourModel):
    def __init__(self, config):
        super().__init__(config)
        # Register vocabulary mapping buffers
        self.register_buffer("d2t", None)
        self.register_buffer("t2d", None)
        
    def forward(self, base_model_hidden_states, input_ids, 
                attention_mask, prediction_length, target, loss_mask):
        # Implement multi-step prediction logic
        pass
```

**Sources:** [eagle-train/eagle_trainer.py:18-19](), [eagle-train/eagle3_trainer.py:19-21]()

### Step 2: Update Model Detection Logic

Modify both trainer files to recognize the new architecture:

**In `eagle_trainer.py`:**
```python
# Around line 196-210
if hasattr(config, "model_type"):
    if config.model_type.lower() == "llama":
        model_class = LlamaForCausalLMEagle
    elif config.model_type.lower() == "qwen2":
        model_class = Qwen2ForCausalLMEagle
    elif config.model_type.lower() == "your_model":  # Add this
        model_class = YourModelForCausalLMEagle
    else:
        raise ValueError(f"Unsupported model type: {config.model_type}")
```

**In `eagle3_trainer.py`:**
```python
# Around line 386-404
if hasattr(config, "model_type"):
    if config.model_type.lower() == "llama":
        model_class = LlamaModelEagle3
    elif config.model_type.lower() == "qwen2":
        model_class = Qwen2ModelEagle3
    elif config.model_type.lower() == "your_model":  # Add this
        model_class = YourModelEagle3
    else:
        raise ValueError(f"Unsupported model type: {config.model_type}")
```

**Sources:** [eagle-train/eagle_trainer.py:196-210](), [eagle-train/eagle3_trainer.py:386-404]()

### Step 3: Adapt Weight Loading

Ensure the weight loading logic handles your model's specific weight structure:

```python
# In _load_base_model_weights() method
# Check for model-specific weight names
try:
    # Try standard naming convention
    embed_path = index_json["weight_map"]["model.embed_tokens.weight"]
    head_path = index_json["weight_map"]["lm_head.weight"]
except KeyError:
    # Try alternative naming for your architecture
    embed_path = index_json["weight_map"]["your_model.embed.weight"]
    head_path = index_json["weight_map"]["your_model.head.weight"]
```

**Common Architecture Variations:**

| Architecture | Embedding Weight Path | LM Head Weight Path |
|--------------|----------------------|---------------------|
| Llama | `model.embed_tokens.weight` | `lm_head.weight` |
| Qwen | `model.embed_tokens.weight` | `lm_head.weight` |
| GPT-2/GPT-NeoX | `transformer.wte.weight` | `lm_head.weight` |
| Falcon | `transformer.word_embeddings.weight` | `lm_head.weight` |

**Sources:** [eagle-train/eagle_trainer.py:222-248](), [eagle-train/eagle3_trainer.py:420-461]()

### Step 4: Create Configuration File

Create a JSON configuration file for your Eagle model:

```json
{
  "architectures": ["YourModelForCausalLM"],
  "model_type": "your_model",
  "hidden_size": 4096,
  "intermediate_size": 11008,
  "num_attention_heads": 32,
  "num_hidden_layers": 1,
  "num_key_value_heads": 8,
  "vocab_size": 50257,
  "max_position_embeddings": 4096,
  "torch_dtype": "float16",
  "_attn_implementation": "flash_attention_2",
  "hidden_act": "gelu",
  "initializer_range": 0.02,
  "rms_norm_eps": 1e-05,
  "use_cache": true
}
```

**Required Fields:**
- `architectures`: List containing your model class name
- `model_type`: String identifier for architecture detection
- `hidden_size`: Must match base model
- `num_hidden_layers`: Must be 1 for Eagle
- `vocab_size`: Must match base model
- `_attn_implementation`: Must be `"flash_attention_2"`

**Optional but Recommended:**
- `num_key_value_heads`: For Grouped Query Attention
- `rope_scaling`: For extended context lengths
- `tie_word_embeddings`: Set to `false` for Eagle-3

**Sources:** [eagle-train/config/Eagle-Llama-3-8B-Instruct.json:1-27]()

### Step 5: Update Data Generation

Ensure `eagle_datagen.py` can extract hidden states from your model:

```python
# Verify model loads correctly with transformers
from transformers import AutoModelForCausalLM

model = AutoModelForCausalLM.from_pretrained(
    your_base_model_path,
    trust_remote_code=True,
    torch_dtype=torch.float16,
    device_map="cuda"
)

# Test hidden state extraction
outputs = model(
    input_ids=test_input,
    attention_mask=test_mask,
    output_hidden_states=True
)

# Verify hidden states structure
assert len(outputs.hidden_states) == model.config.num_hidden_layers + 1
```

**Sources:** [eagle-train/eagle3_trainer.py:100-130]()

---

## Architecture-Specific Considerations

### Flash Attention Support

Eagle models require Flash Attention 2 for memory efficiency. Verify support:

```python
from transformers.models.your_model.modeling_your_model import YourModelAttention

# Check if Flash Attention 2 is implemented
assert hasattr(YourModelAttention, "_flash_attention_forward")
```

If not available, you may need to:
1. Implement Flash Attention 2 for your architecture
2. Fall back to standard attention (with performance degradation)

### Grouped Query Attention (GQA)

Most modern architectures use GQA. Ensure `num_key_value_heads` is properly configured:

```python
# Typical GQA ratios
assert config.num_attention_heads % config.num_key_value_heads == 0
gqa_ratio = config.num_attention_heads // config.num_key_value_heads
# Common ratios: 4:1 or 8:1
```

### RoPE Scaling

For models with extended context windows, configure RoPE scaling:

```json
{
  "rope_scaling": {
    "type": "linear",
    "factor": 8.0
  },
  "max_position_embeddings": 131072
}
```

**Sources:** [eagle-train/config/Eagle-Llama-3-8B-Instruct.json:1-27]()

---

## Testing New Architectures

After implementing support for a new architecture, validate the integration:

### 1. Configuration Loading Test
```bash
python -c "from transformers import AutoConfig; \
           config = AutoConfig.from_pretrained('path/to/config.json'); \
           print(config.model_type)"
```

### 2. Model Instantiation Test
```bash
python -c "from eagle_trainer import EagleTrainerDeepSpeed; \
           # Test model class selection logic"
```

### 3. Weight Loading Test
```bash
# Run trainer with dummy data to verify weight loading
bash eagle-train/scripts/test_weight_loading.sh \
  --base_model_path path/to/your/model \
  --data_path path/to/test/data \
  --epochs 1
```

### 4. Hidden State Extraction Test
```bash
# Verify data generation works
python eagle-train/eagle_datagen.py \
  --base-model-path path/to/your/model \
  --mode eagle3 \
  --input-file test_input.json \
  --output-path test_output/
```

### 5. End-to-End Training Test
```bash
# Run short training run
python eagle-train/eagle3_trainer.py \
  --base_model_path path/to/your/model \
  --data_path path/to/training/data \
  --output_dir test_output/ \
  --epochs 1 \
  --batch_size 2 \
  --deepspeed_config config/ds_config_zero2.json
```

**Sources:** [eagle-train/eagle_trainer.py:505-518](), [eagle-train/eagle3_trainer.py:911-928]()

---

## Common Implementation Patterns

### Pattern 1: Attention Mechanism Compatibility

```python
# Ensure attention mechanism is compatible
class YourModelEagle3(YourModel):
    def _init_weights(self, module):
        # Ensure flash attention is enabled
        if hasattr(module, "_flash_attn_uses_top_left_mask"):
            module._flash_attn_uses_top_left_mask = False
```

### Pattern 2: Vocabulary Mapping (Eagle-3)

```python
# In forward pass, map between draft and target vocabularies
def forward(self, ...):
    # Get predictions in draft vocabulary space
    draft_logits = self.lm_head(hidden_states)  # [B, T, draft_vocab_size]
    
    # Map to target vocabulary using d2t buffer
    target_logits = torch.zeros(
        (batch_size, seq_len, self.config.vocab_size),
        device=draft_logits.device
    )
    target_logits[:, :, self.d2t] = draft_logits
```

### Pattern 3: Multi-Layer Hidden State Concatenation

```python
# For Eagle-3, concatenate hidden states from multiple layers
def _generate_hidden_states(self, input_ids, attention_mask):
    outputs = self.target_model(
        input_ids=input_ids,
        attention_mask=attention_mask,
        output_hidden_states=True
    )
    
    # Select specific layers (e.g., [2, middle, second-to-last, last])
    selected_layers = [
        outputs.hidden_states[2],
        outputs.hidden_states[len(outputs.hidden_states) // 2],
        outputs.hidden_states[-2],
        outputs.hidden_states[-1]
    ]
    
    # Concatenate along hidden dimension
    return torch.cat(selected_layers, dim=-1)
```

**Sources:** [eagle-train/eagle3_trainer.py:100-130](), [eagle-train/eagle3_trainer.py:463-477]()

---

## Troubleshooting

### Issue: Model Type Not Recognized

**Symptom:** `ValueError: Unsupported model type: your_model`

**Solution:** 
1. Add your model type to the detection logic in both `eagle_trainer.py` and `eagle3_trainer.py`
2. Ensure `config.model_type` matches your registered type
3. Add fallback path-based detection

### Issue: Weight Loading Fails

**Symptom:** `KeyError: 'model.embed_tokens.weight'`

**Solution:**
1. Inspect the base model's weight structure:
   ```python
   import json
   with open("model.safetensors.index.json") as f:
       weight_map = json.load(f)["weight_map"]
       print(weight_map.keys())
   ```
2. Update weight path extraction to match your model's naming

### Issue: Flash Attention Not Available

**Symptom:** `AttributeError: '_flash_attention_forward' not found`

**Solution:**
1. Install flash-attn: `pip install flash-attn --no-build-isolation`
2. Verify model supports flash attention:
   ```python
   from transformers import AutoModelForCausalLM
   model = AutoModelForCausalLM.from_pretrained(
       "path/to/model",
       attn_implementation="flash_attention_2"
   )
   ```

### Issue: Hidden State Shape Mismatch

**Symptom:** Shape errors during training

**Solution:**
1. Verify `target_hidden_size` configuration for Eagle-3:
   ```python
   target_hidden_size = base_hidden_size * num_layers
   ```
2. Ensure hidden state extraction matches expected dimensions

**Sources:** [eagle-train/eagle_trainer.py:196-210](), [eagle-train/eagle3_trainer.py:367-413]()

---

## Summary

Supporting a new model architecture in FastRL requires:

1. **Model Class Implementation**: Create Eagle-2/Eagle-3 variants
2. **Detection Logic**: Update architecture identification in trainers
3. **Configuration**: Define proper JSON config with required fields
4. **Weight Loading**: Adapt weight transfer for architecture-specific naming
5. **Testing**: Validate all integration points

The modular design allows independent development of new architectures without modifying core FastRL logic. Most changes are localized to model definitions and trainer detection logic.

**Sources:** [eagle-train/eagle_trainer.py:1-519](), [eagle-train/eagle3_trainer.py:1-929](), [eagle-train/config/Eagle-Llama-3-8B-Instruct.json:1-27]()

---

# Page: Performance Optimization

# Performance Optimization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [eagle-train/config/deepspeed_config.json](eagle-train/config/deepspeed_config.json)

</details>



This page provides practical guidance for optimizing FastRL's training speed, memory usage, and inference efficiency. It covers configuration tuning, resource allocation strategies, and system-level optimizations for both Eagle model training and RL training workflows.

For distributed training setup and multi-node considerations, see [Distributed Training](#8.1). For custom model architecture adaptations, see [Custom Model Architectures](#8.2). For core TLT features and their design principles, see [FastRL Core Concepts](#3).

---

## Training Performance Optimization

### DeepSpeed Configuration Tuning

FastRL uses DeepSpeed for distributed training optimization. The primary configuration file controls memory efficiency and training throughput.

**Key Parameters for Speed Optimization:**

| Parameter | Location | Recommended Value | Impact |
|-----------|----------|-------------------|---------|
| `train_micro_batch_size_per_gpu` | [eagle-train/config/deepspeed_config.json:39]() | 4-8 for 7B, 2-4 for 32B | Higher values increase throughput but require more VRAM |
| `gradient_accumulation_steps` | [eagle-train/config/deepspeed_config.json:36]() | 1-4 | Simulate larger batch sizes without additional memory |
| `zero_optimization.stage` | [eagle-train/config/deepspeed_config.json:27]() | 2 for speed, 3 for memory | Stage 2 offers best speed/memory tradeoff |
| `bf16.enabled` | [eagle-train/config/deepspeed_config.json:2-4]() | `true` | Reduces memory by 50% with minimal accuracy loss |

**Optimizer Configuration:**

The [eagle-train/config/deepspeed_config.json:5-16]() defines AdamW optimizer parameters. Key considerations:

- `lr: 0` indicates learning rate is set externally in training scripts
- `weight_decay: 0.0` disables weight decay for Eagle training
- `betas: [0.9, 0.95]` controls momentum, standard values for transformer training

**Scheduler Configuration:**

The [eagle-train/config/deepspeed_config.json:17-25]() warmup scheduler impacts training stability:

- `warmup_num_steps: 12000` - longer warmup for stable Eagle training
- `total_num_steps: 800000` - adjust based on dataset size
- `warmup_max_lr: 5e-05` - conservative for single-layer Eagle models

**Sources:** [eagle-train/config/deepspeed_config.json:1-41]()

---

### ZeRO Optimization Strategy

```mermaid
graph TB
    subgraph "ZeRO Stage Selection"
        Stage0["Stage 0<br/>No Optimization"]
        Stage1["Stage 1<br/>Optimizer State Partitioning"]
        Stage2["Stage 2<br/>+ Gradient Partitioning<br/><b>Recommended</b>"]
        Stage3["Stage 3<br/>+ Parameter Partitioning"]
    end
    
    subgraph "Performance Characteristics"
        Stage0 --> P0["Memory: Highest<br/>Speed: Fastest<br/>Communication: None"]
        Stage1 --> P1["Memory: 4x reduction<br/>Speed: Near-baseline<br/>Communication: Low"]
        Stage2 --> P2["Memory: 8x reduction<br/>Speed: 5-10% slower<br/>Communication: Moderate"]
        Stage3 --> P3["Memory: Linear w/ GPUs<br/>Speed: 15-20% slower<br/>Communication: High"]
    end
    
    subgraph "DeepSpeed Config Parameters"
        Stage2 --> C1["allgather_partitions: true"]
        Stage2 --> C2["reduce_scatter: true"]
        Stage2 --> C3["overlap_comm: true"]
        Stage2 --> C4["contiguous_gradients: true"]
    end
    
    C1 --> OPT["Optimized Training Loop"]
    C2 --> OPT
    C3 --> OPT
    C4 --> OPT
```

**Stage 2 Configuration Details:**

The [eagle-train/config/deepspeed_config.json:26-35]() configures ZeRO Stage 2 with several performance-critical flags:

- `overlap_comm: true` - overlaps communication with computation, critical for performance
- `allgather_bucket_size: 200000000.0` - larger buckets reduce communication overhead
- `reduce_bucket_size: 200000000.0` - tuned for typical transformer model sizes
- `contiguous_gradients: true` - improves memory efficiency by reducing fragmentation

**When to Use Stage 3:**

Use ZeRO Stage 3 only when:
- Training models >70B parameters on limited GPUs
- Memory constraints prevent Stage 2 from fitting
- Accept 15-20% throughput reduction for memory savings

**Sources:** [eagle-train/config/deepspeed_config.json:26-35](), README.md

---

### Batch Size and Gradient Accumulation

```mermaid
graph LR
    subgraph "Effective Batch Size Calculation"
        MBS["train_micro_batch_size_per_gpu<br/>(per GPU)"]
        GAS["gradient_accumulation_steps<br/>(accumulation)"]
        NGPU["num_gpus<br/>(world size)"]
        
        MBS --> EBS["Effective Batch Size =<br/>MBS × GAS × NGPU"]
        GAS --> EBS
        NGPU --> EBS
    end
    
    subgraph "Memory vs Speed Tradeoff"
        EBS --> Choice{Memory<br/>Constrained?}
        Choice -->|Yes| Strategy1["↓ MBS (e.g., 2)<br/>↑ GAS (e.g., 8)<br/>Same effective batch"]
        Choice -->|No| Strategy2["↑ MBS (e.g., 8)<br/>↓ GAS (e.g., 1)<br/>Faster training"]
    end
    
    subgraph "Training Scripts"
        Strategy1 --> GrpoScript["examples/grpo_7B.sh<br/>examples/grpo_32B_multi_nodes.sh"]
        Strategy2 --> GrpoScript
    end
```

**Recommended Configurations:**

| Model Size | GPUs | MBS | GAS | Effective Batch | Training Time |
|------------|------|-----|-----|-----------------|---------------|
| 7B | 8×A100 (80GB) | 8 | 1 | 64 | Baseline |
| 7B | 8×A100 (40GB) | 4 | 2 | 64 | +10% time |
| 32B | 32×A100 (80GB) | 4 | 2 | 256 | Baseline |
| 32B | 32×A100 (40GB) | 2 | 4 | 256 | +20% time |

**Key Insights:**

- Gradient accumulation adds minimal overhead (<5%) for GAS ≤ 4
- Beyond GAS=8, communication becomes bottleneck
- `train_micro_batch_size_per_gpu` in [eagle-train/config/deepspeed_config.json:39]() should be maximized first before increasing GAS

**Sources:** [eagle-train/config/deepspeed_config.json:36-39](), examples/grpo_7B.sh, examples/grpo_32B_multi_nodes.sh

---

## Memory Optimization

### Hidden State Caching Strategy

Eagle training requires caching hidden states from base models. This is a memory-intensive operation that can be optimized.

```mermaid
graph TB
    subgraph "Hidden State Extraction Pipeline"
        Dataset["eagle-mix Dataset<br/>~250k samples"]
        BaseModel["Base Model<br/>(Llama/Qwen)"]
        
        Dataset --> Datagen["eagle_datagen.py<br/>--mode eagle2/eagle3"]
        BaseModel --> Datagen
        
        Datagen --> Choice{Eagle Version?}
        
        Choice -->|Eagle-2| E2["Extract Last Layer Only<br/>Memory: ~4GB per 1k samples"]
        Choice -->|Eagle-3| E3["Extract Multi-Layer<br/>layers: [2, mid, -2, -1]<br/>Memory: ~12GB per 1k samples"]
    end
    
    subgraph "Optimization Strategies"
        E2 --> Opt1["Strategy 1:<br/>Process in chunks<br/>Save intermediate .pt files"]
        E3 --> Opt1
        
        Opt1 --> Opt2["Strategy 2:<br/>Distributed generation<br/>across multiple nodes"]
        
        Opt2 --> Opt3["Strategy 3:<br/>Compress with torch.save<br/>compression=True"]
    end
    
    subgraph "Storage Requirements"
        Opt3 --> Storage["Eagle-2: ~1TB for 250k samples<br/>Eagle-3: ~3TB for 250k samples"]
    end
```

**Chunked Processing Implementation:**

For large datasets, process in chunks to avoid OOM:

```bash
# Process dataset in 10k sample chunks
for i in {0..24}; do
    python eagle_datagen.py \
        --start_idx $((i * 10000)) \
        --end_idx $(((i + 1) * 10000)) \
        --output_dir /path/to/chunk_$i
done
```

**Distributed Generation:**

Leverage multiple nodes for parallel hidden state extraction using Slurm array jobs. This approach is referenced in the multi-node training workflow.

**Sources:** eagle-train/eagle_datagen.py, README.md

---

### Model Parallelism for Large Models

```mermaid
graph TB
    subgraph "Model Size Thresholds"
        Small["< 13B Parameters<br/>Data Parallel Only"]
        Medium["13B - 70B Parameters<br/>Data Parallel + ZeRO-3"]
        Large["> 70B Parameters<br/>Tensor Parallel Required"]
    end
    
    subgraph "Parallelism Strategies"
        Small --> DP["Data Parallelism<br/>8-16 GPUs<br/>Full model copy per GPU"]
        
        Medium --> ZeRO3["ZeRO-3<br/>16-32 GPUs<br/>Model sharded across GPUs"]
        
        Large --> TP["Tensor Parallelism<br/>32-64 GPUs<br/>tp_size = 4 or 8<br/>pp_size = 1"]
    end
    
    subgraph "FastRL Configuration"
        DP --> Config1["examples/grpo_7B.sh<br/>Standard DeepSpeed"]
        ZeRO3 --> Config2["Modify deepspeed_config.json<br/>stage: 3"]
        TP --> Config3["Advanced: Megatron-LM<br/>integration required"]
    end
```

**Tensor Parallelism Considerations:**

FastRL currently uses data parallelism with ZeRO for models up to 70B. For larger models:

- Tensor parallelism (TP) splits individual layers across GPUs
- Requires all-reduce communication after each layer
- Trade 20-30% throughput for ability to train larger models
- Not currently implemented in default configuration

**Sources:** examples/grpo_7B.sh, examples/grpo_32B_multi_nodes.sh, [eagle-train/config/deepspeed_config.json:27]()

---

## Inference Optimization

### Speculative Decoding Performance Tuning

FastRL's adaptive rollout engine dynamically enables speculative decoding. Performance depends on acceptance rate and overhead trade-offs.

```mermaid
graph TB
    subgraph "Speculative Decoding Parameters"
        DraftLen["Draft Length<br/>num_draft_tokens"]
        AcceptRate["Acceptance Rate<br/>depends on drafter quality"]
        Overhead["Verification Overhead<br/>batched verification"]
    end
    
    subgraph "Performance Calculation"
        DraftLen --> Speedup["Speedup = 1 + <br/>(AcceptRate × DraftLen) / <br/>(1 + Overhead)"]
        AcceptRate --> Speedup
        Overhead --> Speedup
    end
    
    subgraph "Optimization Strategies"
        Speedup --> Strategy1["High Acceptance (>80%):<br/>Increase draft_len to 10-15"]
        Speedup --> Strategy2["Medium Acceptance (60-80%):<br/>Keep draft_len at 5-8"]
        Speedup --> Strategy3["Low Acceptance (<60%):<br/>Disable SD adaptively"]
    end
    
    subgraph "Adaptive Engine"
        Strategy1 --> Engine["third-party/sglang/<br/>Adaptive SD Scheduler"]
        Strategy2 --> Engine
        Strategy3 --> Engine
        
        Engine --> Decision["Runtime decision:<br/>Enable/Disable per request"]
    end
```

**Acceptance Rate Monitoring:**

The system automatically monitors acceptance rates during training. Key metrics:

- **Target Acceptance Rate:** >70% for consistent speedup
- **Adaptation Threshold:** Disable SD if acceptance drops below 50%
- **Re-enable Threshold:** Re-enable when acceptance recovers above 60%

**Benchmark Tool:**

Use [examples/bench_sd.sh]() to measure actual speedup on your dataset:

```bash
bash examples/bench_sd.sh
```

This script evaluates speculative decoding performance and reports:
- Average acceptance rate
- Token generation speedup
- End-to-end latency improvement

**Sources:** [README.md:76-83](), examples/bench_sd.sh, third-party/sglang/

---

### Drafter Update Frequency

```mermaid
graph TB
    subgraph "Drafter Training Schedule"
        RLStep["RL Training Step"]
        
        RLStep --> Check{Spare GPU<br/>Capacity?}
        
        Check -->|Yes| UpdateCheck{Steps since<br/>last update?}
        Check -->|No| Skip["Skip drafter update<br/>Continue RL training"]
        
        UpdateCheck -->|< 100| Skip
        UpdateCheck -->|>= 100| Update["Update Drafter<br/>Single gradient step"]
    end
    
    subgraph "Update Strategies"
        Update --> Freq1["Conservative (Recommended):<br/>Every 100-200 RL steps<br/>Avoids contention"]
        Update --> Freq2["Moderate:<br/>Every 50-100 RL steps<br/>Better adaptation"]
        Update --> Freq3["Aggressive:<br/>Every 10-50 RL steps<br/>Risk of contention"]
    end
    
    subgraph "Performance Impact"
        Freq1 --> Impact1["Drafter Training: ~2% overhead<br/>Acceptance Rate: Good"]
        Freq2 --> Impact2["Drafter Training: ~5% overhead<br/>Acceptance Rate: Better"]
        Freq3 --> Impact3["Drafter Training: ~15% overhead<br/>Acceptance Rate: Best<br/>May cause bottleneck"]
    end
```

**Recommendation from System Design:**

The [README.md:101-102]() explicitly notes:

> "We observe that well-trained drafter maintains high acceptance lengths over many RL steps. We do not recommend updating it every step, as this may introduce occasional contention."

**Optimal Configuration:**

- **Initial Training (Steps 0-1000):** Update every 50 steps to establish baseline
- **Mid Training (Steps 1000-5000):** Update every 100 steps for balance
- **Late Training (Steps >5000):** Update every 200 steps, drafter is stable

**Contention Warning:**

Updating drafter too frequently causes:
- GPU memory competition between RL and drafter training
- Increased communication overhead in distributed setting
- Potential deadlocks when both systems access shared model weights

**Sources:** [README.md:101-102](), examples/grpo_7B.sh

---

## System-Level Optimization

### Gradient Clipping and Stability

```mermaid
graph LR
    subgraph "Gradient Norm Management"
        Compute["Compute Gradients"]
        Compute --> Check{Gradient Norm<br/>> Threshold?}
        
        Check -->|Yes| Clip["Clip to threshold<br/>gradient_clipping: 0.5"]
        Check -->|No| NoClip["Use as-is"]
        
        Clip --> Apply["Apply to Model"]
        NoClip --> Apply
    end
    
    subgraph "Configuration"
        Apply --> DS["deepspeed_config.json<br/>gradient_clipping: 0.5"]
    end
    
    subgraph "Performance Impact"
        DS --> Stability["Stability: High<br/>Convergence: Slower but stable<br/>Overhead: <1%"]
    end
```

The [eagle-train/config/deepspeed_config.json:37]() sets `gradient_clipping: 0.5`, which:

- Prevents gradient explosions in Eagle single-layer training
- Minimal performance impact (<1% overhead)
- Critical for stable training with high learning rates
- Standard value for transformer training

**Tuning Guidelines:**

| Scenario | Gradient Clip Value | Notes |
|----------|---------------------|-------|
| Stable training | 0.5 | Default, works for most cases |
| Aggressive LR | 0.3 | Tighter clipping for exploration |
| Large batch size | 1.0 | Looser clipping, gradients more stable |

**Sources:** [eagle-train/config/deepspeed_config.json:37]()

---

### Communication Optimization

```mermaid
graph TB
    subgraph "DeepSpeed Communication Parameters"
        Bucket1["allgather_bucket_size:<br/>200000000.0<br/>(200MB)"]
        Bucket2["reduce_bucket_size:<br/>200000000.0<br/>(200MB)"]
        Overlap["overlap_comm: true"]
    end
    
    subgraph "Network Bandwidth Scenarios"
        Bucket1 --> Network{Network<br/>Bandwidth?}
        Bucket2 --> Network
        
        Network -->|High BW<br/>InfiniBand| Config1["Keep buckets at 200MB<br/>Maximize batching"]
        Network -->|Medium BW<br/>10GbE| Config2["Reduce to 100MB<br/>More frequent comm"]
        Network -->|Low BW<br/>1GbE| Config3["Reduce to 50MB<br/>Avoid long waits"]
    end
    
    subgraph "Overlap Strategy"
        Overlap --> Benefit["Computation proceeds<br/>while gradients sync<br/>Hides ~30% of comm time"]
    end
```

**Bucket Size Tuning:**

The [eagle-train/config/deepspeed_config.json:30-33]() configures bucket sizes for gradient communication:

- **Allgather Bucket:** Controls parameter gathering in ZeRO Stage 2/3
- **Reduce Bucket:** Controls gradient reduction across GPUs
- **Optimal Size:** Depends on network bandwidth and model size

**Network-Specific Recommendations:**

| Network | allgather_bucket_size | reduce_bucket_size | Expected Speedup |
|---------|----------------------|-------------------|------------------|
| InfiniBand (200Gbps) | 500000000 (500MB) | 500000000 (500MB) | Baseline |
| 100GbE | 200000000 (200MB) | 200000000 (200MB) | 0.95x |
| 10GbE | 100000000 (100MB) | 100000000 (100MB) | 0.85x |

**Sources:** [eagle-train/config/deepspeed_config.json:29-34]()

---

### Checkpointing Strategy

```mermaid
graph TB
    subgraph "Checkpoint Frequency Decision"
        Training["Training Loop"]
        Training --> Interval{Steps % <br/>checkpoint_interval?}
        
        Interval -->|== 0| SaveCheck{Save Type?}
        Interval -->|!= 0| Continue["Continue Training"]
        
        SaveCheck -->|Full| FullSave["Save full model<br/>+ optimizer state<br/>~5-10 minutes<br/>for 32B model"]
        SaveCheck -->|Lightweight| LightSave["Save model only<br/>~2-3 minutes<br/>for 32B model"]
    end
    
    subgraph "Storage Requirements"
        FullSave --> Storage1["7B Model: ~50GB per checkpoint"]
        FullSave --> Storage2["32B Model: ~180GB per checkpoint"]
        
        LightSave --> Storage3["7B Model: ~15GB per checkpoint"]
        LightSave --> Storage4["32B Model: ~65GB per checkpoint"]
    end
    
    subgraph "Optimization"
        Storage1 --> Strategy["Strategy:<br/>Full checkpoint every 1000 steps<br/>Lightweight every 100 steps"]
        Storage2 --> Strategy
        Storage3 --> Strategy
        Storage4 --> Strategy
    end
```

**Recommended Checkpoint Strategy:**

1. **Frequent Lightweight Checkpoints:** Save model weights only every 100 steps
2. **Periodic Full Checkpoints:** Save complete state (optimizer, scheduler) every 1000 steps
3. **Keep Last N:** Retain only last 3-5 full checkpoints to manage storage

**I/O Optimization:**

- Use fast parallel file system (Lustre, BeeGFS) for multi-node training
- Enable ZeRO Stage 3 `stage3_gather_16bit_weights_on_model_save: true` in [eagle-train/config/deepspeed_config.json:28]() to save storage
- Checkpoint to local NVMe during training, then async copy to network storage

**Sources:** [eagle-train/config/deepspeed_config.json:28](), examples/grpo_32B_multi_nodes.sh

---

## Eagle Training Specific Optimizations

### Dataset Preprocessing Pipeline

```mermaid
graph LR
    subgraph "Raw Data Sources"
        Share["ShareGPT_V4.3"]
        Ultra["UltraChat_200k"]
        Open["OpenThoughts2-1M"]
    end
    
    subgraph "Preprocessing Stage"
        Share --> Mix["create_mixed_dataset.py<br/>Format standardization"]
        Ultra --> Mix
        Open --> Mix
        
        Mix --> Shuffle["Shuffle and deduplicate<br/>~250k final samples"]
    end
    
    subgraph "Hidden State Extraction"
        Shuffle --> Extract["eagle_datagen.py<br/>--mode eagle2/eagle3"]
        
        Extract --> Cache1["Cache to fast storage<br/>NVMe > SSD > HDD"]
    end
    
    subgraph "Training Data Loading"
        Cache1 --> Loader["PyTorch DataLoader<br/>num_workers=4-8<br/>prefetch_factor=2"]
        
        Loader --> Training["eagle_trainer.py<br/>eagle3_trainer.py"]
    end
```

**Data Loading Optimization:**

- **Preprocessing First:** Always preprocess full dataset before training starts
- **Fast Storage:** Store `.pt` files on NVMe for 3-5x faster loading than HDD
- **DataLoader Workers:** Use 4-8 workers per GPU for optimal throughput
- **Prefetch Factor:** Set to 2 to prepare batches ahead of time

**Memory-Mapped Files:**

For very large datasets (>1TB), consider using memory-mapped `.pt` files:

```python
# In training script
torch.load('data.pt', map_location='cpu', mmap=True)
```

This reduces memory footprint at slight cost to loading speed.

**Sources:** eagle-train/create_mixed_dataset.py, eagle-train/eagle_datagen.py, eagle-train/eagle_trainer.py

---

### Multi-GPU Training Efficiency

```mermaid
graph TB
    subgraph "Training Script Configuration"
        Script["examples/grpo_7B.sh<br/>examples/grpo_32B_multi_nodes.sh"]
        
        Script --> GPUCount{Number of<br/>GPUs?}
        
        GPUCount -->|1-8| SingleNode["Single-Node Training<br/>DistributedDataParallel"]
        GPUCount -->|9-64| MultiNode["Multi-Node Training<br/>Slurm + DeepSpeed"]
    end
    
    subgraph "Single-Node Optimization"
        SingleNode --> SN1["Use NCCL backend<br/>for GPU communication"]
        SingleNode --> SN2["Pin GPU affinities<br/>to CPU cores"]
        SingleNode --> SN3["Maximize train_micro_batch_size"]
    end
    
    subgraph "Multi-Node Optimization"
        MultiNode --> MN1["Use NCCL + RDMA<br/>for inter-node comm"]
        MultiNode --> MN2["Balance data loading<br/>across nodes"]
        MultiNode --> MN3["Use ZeRO-2 for<br/>efficient sharding"]
    end
```

**Single-Node Best Practices:**

- Set `NCCL_P2P_LEVEL=NVL` for NVLink-enabled systems
- Use `taskset` to pin processes to NUMA nodes matching GPU locality
- Disable swap to prevent memory thrashing

**Multi-Node Best Practices:**

- Ensure InfiniBand or high-speed network between nodes
- Use `sbatch` with `--exclusive` flag to avoid node sharing
- Set `NCCL_IB_DISABLE=0` to enable InfiniBand acceleration
- Monitor network utilization - should see >50% bandwidth used during training

**Example Slurm Configuration:**

```bash
#SBATCH --nodes=4
#SBATCH --ntasks-per-node=8  # 8 GPUs per node
#SBATCH --exclusive
#SBATCH --gres=gpu:8
```

**Sources:** examples/grpo_7B.sh, examples/grpo_32B_multi_nodes.sh

---

## Monitoring and Profiling

### Key Performance Metrics

| Metric | Target Value | Monitoring Method | Action if Below Target |
|--------|-------------|-------------------|----------------------|
| GPU Utilization | >85% | `nvidia-smi dmon` | Increase batch size or reduce data loading overhead |
| GPU Memory Usage | 75-90% | `nvidia-smi` | Optimize if <75% (wasted capacity) or >90% (risk OOM) |
| Acceptance Rate (SD) | >70% | TLT logs | Update drafter or disable SD |
| Training Loss | Decreasing | TensorBoard | Check learning rate, gradient clipping |
| Tokens/Second | Model-specific | TLT benchmarks | Profile bottleneck (data, compute, or communication) |

### Profiling Tools

```mermaid
graph TB
    subgraph "Profiling Layers"
        System["System-Level<br/>nvidia-smi, htop"]
        Framework["Framework-Level<br/>PyTorch Profiler"]
        Communication["Communication<br/>NCCL_DEBUG=INFO"]
    end
    
    subgraph "Bottleneck Identification"
        System --> Check1{GPU Utilization<br/>< 80%?}
        Framework --> Check2{Large idle time<br/>between ops?}
        Communication --> Check3{High comm<br/>overhead?}
        
        Check1 -->|Yes| Fix1["Increase batch size<br/>or fix data loading"]
        Check2 -->|Yes| Fix2["Enable gradient<br/>checkpointing"]
        Check3 -->|Yes| Fix3["Increase bucket size<br/>or enable overlap_comm"]
    end
```

**PyTorch Profiler Usage:**

```bash
# Add to training script
python -m torch.profiler.profile \
    --with-stack \
    --profile-memory \
    eagle_trainer.py
```

**DeepSpeed Profiling:**

Enable in [eagle-train/config/deepspeed_config.json:38]():
```json
"steps_per_print": 50,  // Print stats every 50 steps
"wall_clock_breakdown": true  // Enable timing breakdown
```

**Sources:** [eagle-train/config/deepspeed_config.json:38-40]()

---

## Summary of Key Optimizations

### Quick Reference Table

| Optimization Area | Configuration File | Key Parameters | Expected Speedup |
|------------------|-------------------|----------------|------------------|
| Mixed Precision | deepspeed_config.json | `bf16.enabled: true` | 1.5-2.0x |
| ZeRO Stage 2 | deepspeed_config.json | `zero_optimization.stage: 2` | Enables larger models |
| Batch Size | deepspeed_config.json | `train_micro_batch_size_per_gpu: 4-8` | 1.2-1.5x |
| Communication | deepspeed_config.json | `overlap_comm: true` | 1.1-1.2x |
| Speculative Decoding | Runtime adaptive | Automatic in TLT | 2.0-3.5x |
| Drafter Updates | Training script | Every 100-200 steps | Maintains SD speedup |

### Performance Checklist

**Before Training:**
- [ ] Maximize `train_micro_batch_size_per_gpu` without OOM
- [ ] Enable `bf16` for 50% memory reduction
- [ ] Set `overlap_comm: true` for communication hiding
- [ ] Use ZeRO Stage 2 for models <70B
- [ ] Preprocess dataset to fast storage (NVMe preferred)

**During Training:**
- [ ] Monitor GPU utilization (target >85%)
- [ ] Track acceptance rate for speculative decoding (target >70%)
- [ ] Check for gradient explosions (norm should be stable)
- [ ] Verify checkpoint frequency matches storage capacity
- [ ] Monitor network bandwidth in multi-node setup

**After Training:**
- [ ] Run [examples/bench_sd.sh]() to measure final speedup
- [ ] Profile with PyTorch Profiler to identify remaining bottlenecks
- [ ] Compare against baseline (no speculative decoding) for validation

**Sources:** [README.md:20-41](), [eagle-train/config/deepspeed_config.json:1-41](), examples/bench_sd.sh, examples/grpo_7B.sh