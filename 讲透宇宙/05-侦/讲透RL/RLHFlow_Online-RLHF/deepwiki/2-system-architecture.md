<!-- source: DeepWiki mcp.deepwiki.com · repo RLHFlow/Online-RLHF · page 2 System Architecture · fetched 2026-12-07 -->

# System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This document describes the three-phase architecture of the Online RLHF system and explains how its components interact to enable iterative reinforcement learning from human feedback. The system consists of distinct phases for supervised fine-tuning, reward modeling, and iterative RLHF training.

For specific implementation details of each phase, see [Supervised Fine-Tuning](#4), [Iterative RLHF Process](#5), and [Configuration Management](#6).

## Overview

The Online RLHF system implements a three-phase pipeline designed to train language models through iterative reinforcement learning from human feedback. Each phase operates in a separate conda environment and serves a specific purpose in the overall training workflow.

## Three-Phase Architecture

```mermaid
graph TB
    subgraph "Phase 1: Supervised Fine-Tuning"
        A[meta-llama/Meta-Llama-3-8B] --> B[axolotl.cli.train]
        C[RLHFlow/RLHFlow-SFT-Dataset-ver2] --> B
        D[llama3-8b-it.yaml] --> B
        B --> E[RLHFlow/LLaMA3-SFT]
    end
    
    subgraph "Phase 2: Reward Modeling"
        F[External Training] --> G[sfairXC/FsfairX-LLaMA3-RM-v0.1]
        F --> H[RLHFlow/pair-preference-model-LLaMA3-8B]
        F --> I[RLHFlow/ArmoRM-Llama3-8B-v0.1]
    end
    
    subgraph "Phase 3: Iterative RLHF"
        J[run_loop2.sh] --> K[gen_hf2.py]
        J --> L[get_rewards.py]
        J --> M[run_dpo.py]
        
        K --> N[merge_data.py]
        N --> O[Data Annotation]
        O --> P[DPO Training]
        P --> Q[Updated Model]
        Q --> K
    end
    
    E --> K
    G --> L
    H --> L
    I --> L
```

**Sources:** [README.md:1-243]()

### Phase 1: Supervised Fine-Tuning

The first phase creates a base instruction-tuned model using supervised fine-tuning. This phase uses the `sft` conda environment and relies on the axolotl framework for training.

| Component | Purpose | Environment |
|-----------|---------|-------------|
| `axolotl.cli.train` | Main training script | `sft` |
| `llama3-8b-it.yaml` | SFT configuration | `sft` |
| Base model | Starting point (e.g., `meta-llama/Meta-Llama-3-8B`) | `sft` |
| SFT dataset | Training data (`RLHFlow/RLHFlow-SFT-Dataset-ver2`) | `sft` |

**Sources:** [README.md:134-147]()

### Phase 2: Reward Modeling

The second phase involves training reward models that can evaluate and rank model responses. This phase is handled externally and produces multiple reward models for use in the iterative RLHF phase.

The system supports three types of reward models:
- Bradley-Terry models (`sfairXC/FsfairX-LLaMA3-RM-v0.1`)
- Generative pairwise preference models (`RLHFlow/pair-preference-model-LLaMA3-8B`)
- Multi-head reward models (`RLHFlow/ArmoRM-Llama3-8B-v0.1`)

**Sources:** [README.md:148-149](), [README.md:16-19]()

### Phase 3: Iterative RLHF

The third phase implements the core iterative RLHF loop, alternating between data generation, reward annotation, and model training. This phase uses multiple environments depending on the specific task.

## Iterative RLHF Loop Detail

```mermaid
graph TD
    A[run_loop2.sh] --> B[conda activate vllm]
    B --> C[gen_hf2.py]
    
    subgraph "Parallel Data Generation"
        C --> D[CUDA_VISIBLE_DEVICES=0]
        C --> E[CUDA_VISIBLE_DEVICES=1]
        C --> F[CUDA_VISIBLE_DEVICES=2]
        C --> G[CUDA_VISIBLE_DEVICES=3-7]
        D --> H[output_dir/0.jsonl]
        E --> I[output_dir/1.jsonl]
        F --> J[output_dir/2.jsonl]
        G --> K[output_dir/3-7.jsonl]
    end
    
    H --> L[merge_data.py]
    I --> L
    J --> L
    K --> L
    
    L --> M[gen_data.json]
    M --> N[accelerate launch get_rewards.py]
    N --> O[data_with_rewards.jsonl]
    
    O --> P[conda activate rlhflow]
    P --> Q[accelerate launch run_dpo.py]
    Q --> R[Updated Model]
    
    R --> S{More Iterations?}
    S -->|Yes| A
    S -->|No| T[Final Model]
```

**Sources:** [README.md:151-219]()

## Component Interactions and Data Flow

The system follows a strict data flow pattern where each component produces outputs consumed by the next component in the pipeline.

### Data Generation Phase

The data generation phase uses vLLM for high-throughput inference across multiple GPUs. The `gen_hf2.py` script coordinates parallel generation:

```mermaid
graph LR
    A[gen_hf2.py] --> B[vLLM Engine]
    B --> C[GPU 0: local_index=0]
    B --> D[GPU 1: local_index=1]
    B --> E[GPU 2: local_index=2]
    B --> F[GPU 3-7: local_index=3-7]
    
    C --> G[Response Generation K=4]
    D --> G
    E --> G
    F --> G
    
    G --> H[Individual JSON Files]
    H --> I[merge_data.py]
    I --> J[Consolidated Dataset]
```

**Sources:** [README.md:160-183]()

### Reward Annotation Phase

The reward annotation phase takes generated responses and creates preference pairs using trained reward models:

```mermaid
graph LR
    A[get_rewards.py] --> B[Load Reward Models]
    B --> C[Score Responses]
    C --> D[Create Preference Pairs]
    D --> E[chosen/rejected Labels]
    
    F[sfairXC/FsfairX-LLaMA3-RM-v0.1] --> B
    G[RLHFlow/pair-preference-model-LLaMA3-8B] --> B
    H[RLHFlow/ArmoRM-Llama3-8B-v0.1] --> B
```

**Sources:** [README.md:198-204]()

### Training Phase

The training phase implements Direct Preference Optimization (DPO) using the alignment-handbook framework:

```mermaid
graph LR
    A[run_dpo.py] --> B[Load Preference Data]
    B --> C[MyDPOTrainer]
    C --> D[DPO Loss Computation]
    D --> E[Model Updates]
    E --> F[Save Checkpoint]
    
    G[training.yaml] --> A
    H[zero2.yaml] --> A
```

**Sources:** [README.md:206-213]()

## Environment Separation

The system uses three distinct conda environments, each optimized for specific tasks:

| Environment | Purpose | Key Dependencies | Scripts |
|-------------|---------|------------------|---------|
| `sft` | Supervised Fine-Tuning | `axolotl`, `deepspeed`, `torch==2.1.2` | `axolotl.cli.train` |
| `vllm` | High-throughput Inference | `vllm==0.5.4`, `accelerate==0.33.0` | `gen_hf2.py`, `merge_data.py` |
| `rlhflow` | RLHF Training | `alignment-handbook`, `flash-attn==2.6.3` | `run_dpo.py`, `get_rewards.py` |

**Sources:** [README.md:42-129]()

## Orchestration and Configuration

The main orchestration script `run_loop2.sh` coordinates the entire iterative process by:

1. Activating appropriate conda environments for each phase
2. Managing data flow between components
3. Handling environment switches during iteration
4. Coordinating parallel processing across multiple GPUs

Configuration files control different aspects of the system:

- `llama3-8b-it.yaml`: SFT training parameters
- `training.yaml`: DPO training configuration
- `zero2.yaml`: Distributed training settings
- `deepspeed_stage*.json`: Memory optimization settings

**Sources:** [README.md:214-219]()

## Key Scripts and Their Roles

```mermaid
graph TB
    A[run_loop2.sh] --> B[Main Orchestrator]
    B --> C[Environment Management]
    B --> D[Process Coordination]
    B --> E[Data Flow Control]
    
    F[gen_hf2.py] --> G[Response Generation]
    G --> H[vLLM Integration]
    G --> I[Parallel Processing]
    
    J[merge_data.py] --> K[Data Consolidation]
    K --> L[JSON File Merging]
    
    M[get_rewards.py] --> N[Reward Calculation]
    N --> O[Preference Pair Creation]
    
    P[run_dpo.py] --> Q[DPO Training]
    Q --> R[Model Updates]
```

**Sources:** [README.md:160-219]()

The system architecture enables scalable, iterative RLHF training through careful separation of concerns, environment isolation, and parallel processing capabilities. Each component is designed to be modular and can be run independently for testing or debugging purposes.

---

