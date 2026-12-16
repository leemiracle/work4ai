<!-- source: DeepWiki mcp.deepwiki.com · repo mit-han-lab/fastrl · page 1 Overview · fetched 2026-11-22 -->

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

