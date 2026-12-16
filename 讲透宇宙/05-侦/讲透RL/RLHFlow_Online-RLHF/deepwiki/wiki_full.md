# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This document provides a comprehensive overview of the Online RLHF repository, which implements an online iterative reinforcement learning from human feedback (RLHF) system for aligning large language models. The system enables iterative improvement of language models through repeated cycles of data generation, reward annotation, and preference optimization training.

For detailed information about the individual components, see [System Architecture](#2), [Iterative RLHF Process](#5), and [Configuration Management](#6). For setup instructions, see [Installation and Environment Setup](#3).

## Purpose and Key Innovation

Online RLHF represents a significant advancement over traditional offline RLHF approaches. While offline methods train on static preference datasets, online RLHF continuously generates new training data from the evolving model, creating a feedback loop that leads to superior performance. This repository provides the first comprehensive open-source implementation of online iterative RLHF.

The system achieves comparable or better results than `meta-llama/Meta-Llama-3-8B-Instruct` using only open-source data and models, as demonstrated in the benchmark results where the final model (`RLHFlow/Llama3-v2-iterative-DPO-iter3`) outperforms the original LLaMA3-8B-Instruct across multiple evaluation metrics.

## System Architecture Overview

The Online RLHF system follows a three-phase architecture:

```mermaid
graph TD
    subgraph "Phase 1: Supervised Fine-Tuning"
        BaseModel["meta-llama/Meta-Llama-3-8B"] --> SFTScript["axolotl.cli.train"]
        SFTData["RLHFlow/RLHFlow-SFT-Dataset-ver2"] --> SFTScript
        SFTConfig["llama3-8b-it.yaml"] --> SFTScript
        SFTScript --> SFTModel["RLHFlow/LLaMA3-SFT"]
    end
    
    subgraph "Phase 2: Reward Model Training"
        RMTraining["External RM Training"] --> RM1["sfairXC/FsfairX-LLaMA3-RM-v0.1"]
        RMTraining --> RM2["RLHFlow/pair-preference-model-LLaMA3-8B"]
        RMTraining --> RM3["RLHFlow/ArmoRM-Llama3-8B-v0.1"]
    end
    
    subgraph "Phase 3: Iterative RLHF Loop"
        Orchestrator["run_loop2.sh"] --> DataGen["gen_hf2.py"]
        Orchestrator --> RewardAnnot["get_rewards.py"]
        Orchestrator --> DPOTrain["run_dpo.py"]
        
        DataGen --> ResponseGen["vLLM Parallel Generation"]
        ResponseGen --> DataMerge["merge_data.py"]
        DataMerge --> RewardAnnot
        RewardAnnot --> DPOTrain
        DPOTrain --> UpdatedModel["Updated Model"]
        UpdatedModel --> DataGen
    end
    
    SFTModel --> DataGen
    RM1 --> RewardAnnot
    RM2 --> RewardAnnot
    RM3 --> RewardAnnot
```

Sources: [README.md:1-243]()

## Core Components and Code Entities

The system consists of several key components, each implemented in specific Python scripts and configuration files:

### Data Generation Pipeline
```mermaid
graph LR
    subgraph "Parallel Generation"
        PromptData["RLHFlow/ultrafeedback_iter{i}"] --> GenScript["gen_hf2.py"]
        CurrentModel["Model from Previous Iteration"] --> GenScript
        GenScript --> GPU0["CUDA_VISIBLE_DEVICES=0<br/>local_index=0"]
        GenScript --> GPU1["CUDA_VISIBLE_DEVICES=1<br/>local_index=1"]
        GenScript --> GPU7["CUDA_VISIBLE_DEVICES=7<br/>local_index=7"]
        GPU0 --> JSONFiles["Individual .jsonl Files"]
        GPU1 --> JSONFiles
        GPU7 --> JSONFiles
    end
    
    subgraph "Data Consolidation"
        JSONFiles --> MergeScript["merge_data.py"]
        MergeScript --> UnifiedData["gen_data.json"]
        UnifiedData --> RewardScript["get_rewards.py"]
        RewardScript --> AnnotatedData["data_with_rewards.jsonl"]
        AnnotatedData --> TrainingScript["run_dpo.py"]
    end
```

Sources: [README.md:151-183](), [README.md:198-203]()

### Environment and Dependency Management

The system requires three distinct conda environments, each optimized for specific tasks:

| Environment | Purpose | Key Dependencies | Primary Scripts |
|-------------|---------|------------------|-----------------|
| `sft` | Supervised Fine-Tuning | `axolotl`, `torch==2.1.2`, `flash-attn` | `axolotl.cli.train` |
| `vllm` | High-throughput Inference | `vllm==0.5.4`, `accelerate==0.33.0` | `gen_hf2.py`, `merge_data.py` |
| `rlhflow` | DPO Training | `alignment-handbook`, `flash-attn==2.6.3` | `run_dpo.py`, `get_rewards.py` |

Sources: [README.md:48-129]()

## Iterative Training Process

The core innovation lies in the iterative training loop managed by the `run_loop2.sh` orchestration script. Each iteration follows this sequence:

1. **Data Generation**: The `gen_hf2.py` script generates K=4 responses per prompt using parallel vLLM inference across 8 GPUs
2. **Data Merging**: The `merge_data.py` script consolidates parallel generation outputs into a unified dataset
3. **Reward Annotation**: The `get_rewards.py` script scores responses using multiple reward models to create preference pairs
4. **DPO Training**: The `run_dpo.py` script performs Direct Preference Optimization training with custom loss functions
5. **Model Update**: The updated model becomes the input for the next iteration

The system typically runs for 3 iterations, with each iteration improving upon the previous model's performance.

Sources: [README.md:214-219]()

## Key Benefits and Results

The online iterative approach delivers several advantages over offline RLHF:

- **Dynamic Data Generation**: Each iteration generates new training data from the current model, avoiding distribution shift issues
- **Continuous Improvement**: Performance metrics improve across iterations, as demonstrated in the benchmark results
- **Resource Efficiency**: Parallel processing across multiple GPUs optimizes computational resources
- **Modularity**: Each component can be run independently, enabling flexible experimentation

The final model (`RLHFlow/Llama3-v2-iterative-DPO-iter3`) demonstrates significant improvements over the base LLaMA3-8B-Instruct model, achieving 31.31 on LC AlpacaEval compared to 22.9 for the original model.

Sources: [README.md:27-36]()

## Configuration and Orchestration

The system uses multiple configuration files to manage different aspects of training:

- **`llama3-8b-it.yaml`**: SFT training configuration
- **`training.yaml`**: DPO training parameters and hyperparameters
- **`zero2.yaml`**: Distributed training configuration for accelerate
- **`deepspeed_stage*.json`**: Memory optimization settings

The main orchestration script `run_loop2.sh` coordinates environment switching, script execution, and parameter passing across the entire pipeline.

Sources: [README.md:137-219]()

This overview provides the foundation for understanding the Online RLHF system. For detailed implementation details, configuration options, and step-by-step instructions, refer to the subsequent sections of this documentation.

---

# Page: System Architecture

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

# Page: Installation and Environment Setup

# Installation and Environment Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This document provides step-by-step instructions for setting up the three required conda environments needed to run the Online RLHF system. The system requires separate environments to handle different phases of the training pipeline: supervised fine-tuning, high-throughput inference, and iterative RLHF training.

For information about the overall system architecture, see [System Architecture](#2). For details about running the complete iterative training process, see [Iterative RLHF Process](#5).

## Environment Architecture Overview

The Online RLHF system requires three distinct conda environments, each optimized for specific computational tasks:

```mermaid
graph TB
    subgraph "SFT Environment"
        A[axolotl] --> B["axolotl.cli.train"]
        C[FastChat] --> B
        D[torch==2.1.2] --> B
        E[flash-attn] --> B
        F[deepspeed] --> B
        B --> G["llama3-8b-it.yaml"]
    end
    
    subgraph "Inference Environment (vllm)"
        H[vllm==0.5.4] --> I["gen_hf2.py"]
        J[accelerate==0.33.0] --> I
        K[transformers==4.43.4] --> I
        L[numpy==1.26.4] --> I
        I --> M["Response Generation"]
    end
    
    subgraph "Training Environment (rlhflow)"
        N[alignment-handbook] --> O["run_dpo.py"]
        P[torch==2.1.2] --> O
        Q[flash-attn==2.6.3] --> O
        R[accelerate==0.33.0] --> O
        O --> S["DPO Training"]
    end
    
    subgraph "External Authentication"
        T[wandb] --> U["Experiment Tracking"]
        V[huggingface-cli] --> W["Model Access"]
    end
    
    G --> M
    M --> S
    S --> M
    
    U --> B
    U --> O
    W --> B
    W --> I
    W --> O
```

**Sources:** [README.md:42-129]()

## Critical Version Requirements

**Warning:** The system requires `numpy<2.0`. NumPy 2.0 will cause unexpected issues throughout the pipeline.

| Component | Version | Environment | Critical Notes |
|-----------|---------|-------------|----------------|
| Python | 3.10.9 | All | Base requirement |
| PyTorch | 2.1.2 | sft, rlhflow | Solves flash-attn CUDA errors |
| NumPy | 1.26.4 | vllm | Must be <2.0 |
| vLLM | 0.5.4 | vllm | High-throughput inference |
| flash-attn | 2.6.3 | rlhflow | Memory optimization |
| accelerate | 0.33.0 | vllm, rlhflow | Distributed training |

**Sources:** [README.md:46, 103, 115, 117]()

## SFT Environment Setup

The SFT environment handles supervised fine-tuning using the axolotl framework. This environment is used by [run_loop2.sh]() during the initial model preparation phase.

### Base Environment Creation

```bash
conda create -n sft python=3.10.9
conda activate sft
```

### Axolotl Installation

```bash
git clone https://github.com/OpenAccess-AI-Collective/axolotl
cd axolotl
git checkout 55cc214c767741e83ee7b346e5e13e6c03b7b9fa
pip install -e .
```

### Core Dependencies

```bash
# PyTorch installation (CUDA 12.1, 12.2 tested)
pip3 install torch==2.1.2 torchvision torchaudio
pip install flash-attn

# Fix axolotl pynvml dependency
pip install nvidia-ml-py3
```

**Important:** Edit [axolotl/src/axolotl/utils/bench.py:6]() to change the import to `from pynvml import NVMLError`.

### FastChat Integration

```bash
git clone https://github.com/lm-sys/FastChat.git
cd FastChat
pip install -e .

git clone https://github.com/WeiXiongUST/RLHF-Reward-Modeling.git
pip install deepspeed
```

**Sources:** [README.md:50-77]()

## Inference Environment Setup

The inference environment uses vLLM for high-throughput response generation. This environment is used by [generation/gen_hf2.py]() and [generation/gen_hf.py]().

### Environment Creation

```bash
conda create -n vllm python=3.10.9
conda activate vllm
```

### vLLM and Dependencies

```bash
pip install datasets
pip install vllm==0.5.4
pip install accelerate==0.33.0
pip install deepspeed==0.14.5
pip install transformers==4.43.4
pip install numpy==1.26.4
```

**Compatibility:** Tested with CUDA 12.0-12.2 and CUDA 12.6. Supports LLaMA-3, Mistral, Gemma-1, Gemma-1.1, Gemma-2, and DeepSeek models.

**Sources:** [README.md:91-104]()

## Training Environment Setup

The training environment uses the alignment-handbook for DPO training. This environment is used by [dpo_iteration/run_dpo.py]() and [annotate_data/get_rewards.py]().

### Environment Creation

```bash
conda create -n rlhflow python=3.10.9
conda activate rlhflow
```

### Alignment Handbook Installation

```bash
git clone https://github.com/huggingface/alignment-handbook.git
cd ./alignment-handbook/
git checkout 27f7dbf00663dab66ad7334afb7a1311fa251f41
pip3 install torch==2.1.2 torchvision torchaudio
python -m pip install .
```

### Training Dependencies

```bash
pip install flash-attn==2.6.3
pip install accelerate==0.33.0
pip install huggingface-hub==0.24.7
pip install wandb==0.17.7
```

**Sources:** [README.md:108-129]()

## Authentication Setup

Both training environments require authentication for model access and experiment tracking.

### Weights & Biases

```bash
pip install wandb
wandb login
```

### Hugging Face Hub

```bash
huggingface-cli login
```

These credentials are required for:
- Accessing LLaMA-3 models from Meta
- Downloading SFT datasets like [RLHFlow/RLHFlow-SFT-Dataset-ver2]()
- Uploading trained models to Hugging Face Hub
- Experiment tracking during training

**Sources:** [README.md:79-86, 122-129]()

## Environment Usage Mapping

```mermaid
graph LR
    subgraph "Pipeline Stages"
        A["Supervised Fine-Tuning"] --> B["Data Generation"]
        B --> C["Reward Annotation"]
        C --> D["DPO Training"]
        D --> B
    end
    
    subgraph "Environment Mapping"
        E["conda activate sft"] --> A
        F["conda activate vllm"] --> B
        G["conda activate rlhflow"] --> C
        H["conda activate rlhflow"] --> D
    end
    
    subgraph "Key Scripts"
        I["axolotl.cli.train"] --> A
        J["gen_hf2.py"] --> B
        K["get_rewards.py"] --> C
        L["run_dpo.py"] --> D
    end
    
    E --> I
    F --> J
    G --> K
    H --> L
```

**Sources:** [README.md:134-219]()

## Verification Steps

### SFT Environment Verification

```bash
conda activate sft
python -c "import axolotl; print('Axolotl installed successfully')"
python -c "import torch; print(f'PyTorch version: {torch.__version__}')"
python -c "import flash_attn; print('Flash attention installed')"
```

### Inference Environment Verification

```bash
conda activate vllm
python -c "import vllm; print(f'vLLM version: {vllm.__version__}')"
python -c "import numpy; print(f'NumPy version: {numpy.__version__}')"
python -c "import transformers; print(f'Transformers version: {transformers.__version__}')"
```

### Training Environment Verification

```bash
conda activate rlhflow
python -c "import torch; print(f'PyTorch version: {torch.__version__}')"
python -c "import accelerate; print('Accelerate installed')"
python -c "from alignment import __version__; print(f'Alignment handbook version: {__version__}')"
```

## Common Installation Issues

### CUDA Symbol Errors

If you encounter undefined symbol errors related to CUDA and flash-attn, ensure PyTorch 2.1.2 is installed:

```bash
pip3 install torch==2.1.2 torchvision torchaudio
```

### pynvml Import Error

Edit [axolotl/src/axolotl/utils/bench.py:6]() to fix the import:

```python
from pynvml import NVMLError
```

### Transformer Version Compatibility

If you encounter `TypeError: Got unsupported ScalarType BFloat16` during reward annotation, adjust your transformers version:

```bash
pip install transformers==4.43.4
```

**Sources:** [README.md:61-67, 204]()

---

# Page: Supervised Fine-Tuning

# Supervised Fine-Tuning

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [sft/llama3-8b-it.yaml](sft/llama3-8b-it.yaml)
- [sft/sft.py](sft/sft.py)

</details>



## Purpose and Scope

This document covers the Supervised Fine-Tuning (SFT) phase of the Online RLHF system, which serves as the foundational step before iterative RLHF training. SFT transforms the base LLaMA3 model into an instruction-following model that can be used as the starting point for the iterative reinforcement learning process.

For information about the iterative RLHF training that follows SFT, see [Iterative RLHF Process](#5). For details about the overall system architecture, see [System Architecture](#2).

## Overview

Supervised Fine-Tuning is the first phase of the three-phase Online RLHF pipeline. It takes a base language model and fine-tunes it on instruction-following data to create a model capable of responding to user prompts in a conversational format.

### SFT Training Flow

```mermaid
graph TB
    A[meta-llama/Meta-Llama-3-8B] --> B[axolotl.cli.train]
    C[RLHFlow/RLHFlow-SFT-Dataset-ver2] --> B
    D[llama3-8b-it.yaml] --> B
    E[sft_environment] --> B
    B --> F[pm_models/llama3-8b_bs128_lr2e-5_rlhflow]
    F --> G[RLHFlow/LLaMA3-SFT]
    G --> H[Iterative_RLHF_Phase]
    
    style B fill:#f9f,stroke:#333,stroke-width:2px
    style F fill:#bbf,stroke:#333,stroke-width:2px
```

Sources: [README.md:134-146](), [sft/llama3-8b-it.yaml:1-22]()

## Configuration Management

The SFT process is controlled by the `llama3-8b-it.yaml` configuration file, which defines all training parameters and data sources.

### Core Configuration Parameters

| Parameter | Value | Description |
|-----------|-------|-------------|
| `base_model` | `meta-llama/Meta-Llama-3-8B` | Base model from Hugging Face |
| `dataset.path` | `RLHFlow/RLHFlow-SFT-Dataset-ver2` | SFT training dataset |
| `conversation` | `llama3` | Conversation format |
| `output_dir` | `./pm_models/llama3-8b_bs128_lr2e-5_rlhflow` | Model output directory |
| `learning_rate` | `2.0e-5` | Learning rate |
| `micro_batch_size` | `1` | Batch size per GPU |
| `gradient_accumulation_steps` | `16` | Gradient accumulation |
| `num_epochs` | `3` | Training epochs |

### Training Configuration Details

```mermaid
graph LR
    A[llama3-8b-it.yaml] --> B[base_model]
    A --> C[datasets]
    A --> D[training_params]
    A --> E[optimization]
    
    B --> B1[meta-llama/Meta-Llama-3-8B]
    C --> C1[RLHFlow/RLHFlow-SFT-Dataset-ver2]
    C --> C2[sharegpt_format]
    C --> C3[llama3_conversation]
    
    D --> D1[sequence_len_8192]
    D --> D2[sample_packing_true]
    D --> D3[gradient_checkpointing]
    
    E --> E1[paged_adamw_32bit]
    E --> E2[cosine_lr_scheduler]
    E --> E3[warmup_ratio_0.05]
```

Sources: [sft/llama3-8b-it.yaml:1-99]()

## Training Process

### Environment Setup

SFT training requires the `sft` conda environment with specific dependencies:

- `axolotl` framework for training
- `torch==2.1.2` with CUDA support
- `flash-attn` for attention optimization
- `deepspeed` for distributed training

### Training Execution

The training process uses `axolotl.cli.train` with distributed training across 8 GPUs:

```bash
torchrun --nproc_per_node 8 --master_port 20001 -m axolotl.cli.train llama3-8b-it.yaml
```

For memory-constrained environments, DeepSpeed Stage 3 can be enabled:

```bash
torchrun --nproc_per_node 8 --master_port 20001 -m axolotl.cli.train llama3-8b-it.yaml --deepspeed ../configs/deepspeed_stage3.json
```

### Data Processing Pipeline

```mermaid
graph TB
    A[RLHFlow/RLHFlow-SFT-Dataset-ver2] --> B[dataset_processes_48]
    B --> C[sharegpt_conversation_format]
    C --> D[llama3_roles_mapping]
    D --> E[sequence_len_8192]
    E --> F[sample_packing]
    F --> G[pad_to_sequence_len]
    G --> H[axolotl_trainer]
    H --> I[model_checkpoints]
    
    D --> D1[input_system_user]
    D --> D2[output_assistant]
    
    style H fill:#f9f,stroke:#333,stroke-width:2px
    style I fill:#bbf,stroke:#333,stroke-width:2px
```

Sources: [sft/llama3-8b-it.yaml:9-40](), [README.md:137-146]()

## Model Outputs and Variants

The SFT process produces several model variants with different training configurations:

### Available SFT Models

| Model | Training Epochs | Description |
|-------|----------------|-------------|
| `RLHFlow/LLaMA3-SFT` | 1 | v1.0 baseline model |
| `RLHFlow/LLaMA3-SFT-v2` | 2 | v2.0 improved model |
| `RLHFlow/Llama3-SFT-v2.0-epoch1` | 1 | v2.0 single epoch |
| `RLHFlow/Llama3-SFT-v2.0-epoch3` | 3 | v2.0 extended training |

### Performance Metrics

The SFT models serve as baselines for the iterative RLHF process:

| Model | LC AlpacaEval | MATH | GSM8K | HumanEval | MMLU |
|-------|---------------|------|-------|-----------|------|
| `RLHFlow/LLaMA3-SFT` | 12.47 | 30.0 | 76.9 | 0.634 | 0.6462 |
| `RLHFlow/LLaMA3-SFT-v2` | 12.66 | 41.1 | 83.4 | 0.665 | 0.648 |

### Model Integration with RLHF Pipeline

```mermaid
graph TB
    A[axolotl_training] --> B[pm_models/llama3-8b_bs128_lr2e-5_rlhflow]
    B --> C[RLHFlow/LLaMA3-SFT]
    C --> D[gen_hf2.py]
    C --> E[vllm_inference]
    D --> F[iterative_rlhf_loop]
    E --> F
    
    F --> G[get_rewards.py]
    F --> H[run_dpo.py]
    F --> I[updated_model_iterations]
    
    style C fill:#bbf,stroke:#333,stroke-width:2px
    style F fill:#f9f,stroke:#333,stroke-width:2px
```

Sources: [README.md:10-36](), [sft/llama3-8b-it.yaml:21]()

## Alternative SFT Implementation

The repository also includes an alternative SFT implementation using TRL's `SFTTrainer` in `sft/sft.py`. This implementation provides:

- Direct integration with Hugging Face transformers
- Configurable training parameters via command-line arguments
- Support for different optimizers and learning rate schedulers
- Custom chat template formatting

### Key Components

| Component | Default Value | Purpose |
|-----------|---------------|---------|
| `ScriptArguments` | - | Command-line argument parser |
| `model_name` | `meta-llama/Meta-Llama-3-8B` | Base model identifier |
| `dataset_name` | `RLHFlow/SFT-OpenHermes-2.5-Standard` | Training dataset |
| `SFTTrainer` | - | Training orchestrator |
| `max_length` | 4096 | Maximum sequence length |

Sources: [sft/sft.py:20-155]()

---

# Page: Iterative RLHF Process

# Iterative RLHF Process

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [run_loop.sh](run_loop.sh)
- [run_loop2.sh](run_loop2.sh)

</details>



## Purpose and Scope

This document describes the core iterative RLHF training loop that forms the heart of the Online-RLHF system. The iterative process automatically orchestrates multiple rounds of response generation, reward annotation, and DPO training to progressively improve model performance through reinforcement learning from human feedback.

For information about the individual components within each iteration, see:
- Data Generation: [Data Generation](#5.2)
- Reward Annotation: [Reward Annotation](#5.4) 
- DPO Training: [DPO Training](#5.5)

For configuration details, see [Configuration Management](#6).

## Overview

The iterative RLHF process implements the core training loop where each iteration improves upon the previous model through three sequential phases: data generation, reward annotation, and DPO training. The process typically runs for 3 iterations, with each iteration producing a refined model that serves as the starting point for the next iteration.

### High-Level Iteration Flow

```mermaid
graph TD
    A[Initial_SFT_Model] --> B["Iteration 1"]
    B --> C["LLaMA3_iter1"]
    C --> D["Iteration 2"]
    D --> E["LLaMA3_iter2"]
    E --> F["Iteration 3"]
    F --> G["LLaMA3_iter3"]
    
    subgraph "Single Iteration Process"
        H["gen_hf2.py"] --> I["merge_data.py"]
        I --> J["get_rewards.py"]
        J --> K["run_dpo.py"]
    end
    
    B --> H
    D --> H
    F --> H
```

Sources: [run_loop2.sh:79-96](), [README.md:151-219]()

## Main Orchestration Script

The primary orchestration is handled by `run_loop2.sh`, which manages the complete iterative training pipeline. This script coordinates environment switching, parameter passing, and sequential execution of each iteration.

### Script Structure

```mermaid
graph TD
    A["run_loop2.sh"] --> B["Bash Environment Setup"]
    B --> C["Initial Configuration"]
    C --> D["For Loop: i=1 to 3"]
    D --> E["run_iteration() Function"]
    
    subgraph "run_iteration Function"
        F["conda activate vllm"]
        G["Parallel gen_hf2.py (8 GPUs)"]
        H["merge_data.py"]
        I["get_rewards.py"]
        J["conda activate rlhflow"]
        K["Generate dpo_config.yaml"]
        L["run_dpo.py"]
    end
    
    E --> F
    F --> G
    G --> H
    H --> I
    I --> J
    J --> K
    K --> L
```

Sources: [run_loop2.sh:1-98]()

### Key Configuration Parameters

The script defines several critical parameters that control the iterative process:

| Parameter | Default Value | Purpose |
|-----------|---------------|---------|
| `initial_model` | `RLHFlow/LLaMA3-SFT-v2` | Starting model for first iteration |
| `base_path` | `./iter_dpo` | Output directory for all iterations |
| `iteration_prefix` | `Test` | Prefix for naming iteration outputs |
| `my_world_size` | 8 | Number of parallel GPU processes |

Sources: [run_loop2.sh:8-13](), [run_loop2.sh:31]()

## Individual Iteration Workflow

Each iteration follows a consistent pattern implemented in the `run_iteration()` function, which takes five parameters and executes the complete generation-annotation-training pipeline.

### Iteration Parameters

```mermaid
graph LR
    A["run_iteration()"] --> B["iteration: LLaMA3_iter1"]
    A --> C["model_path: RLHFlow/LLaMA3-SFT-v2"]
    A --> D["jsonl_input: RLHFlow/ultrafeedback_iter1"]
    A --> E["json_output: ./iter_dpo/Test1_LLaMA3_iter1"]
    A --> F["model_output: ./iter_dpo/Test1_LLaMA3_iter1_reward.json"]
```

Sources: [run_loop2.sh:19-25]()

### Environment Management

The iteration process requires switching between two conda environments:

1. **vllm environment**: Used for data generation and reward annotation
2. **rlhflow environment**: Used for DPO training

```mermaid
graph TD
    A["conda activate vllm"] --> B["Data Generation Phase"]
    B --> C["8x gen_hf2.py processes"]
    C --> D["merge_data.py"]
    D --> E["get_rewards.py"]
    E --> F["conda activate rlhflow"]
    F --> G["DPO Training Phase"]
    G --> H["run_dpo.py"]
```

Sources: [run_loop2.sh:26](), [run_loop2.sh:46]()

## Parallel Data Generation

The data generation phase launches 8 parallel processes using `gen_hf2.py`, each assigned to a specific GPU and processing a subset of the input data.

### GPU Allocation Pattern

```mermaid
graph TD
    A["CUDA_VISIBLE_DEVICES=0"] --> B["gen_hf2.py --local_index 0"]
    C["CUDA_VISIBLE_DEVICES=1"] --> D["gen_hf2.py --local_index 1"]
    E["CUDA_VISIBLE_DEVICES=2"] --> F["gen_hf2.py --local_index 2"]
    G["..."] --> H["..."]
    I["CUDA_VISIBLE_DEVICES=7"] --> J["gen_hf2.py --local_index 7"]
    
    B --> K["wait command"]
    D --> K
    F --> K
    H --> K
    J --> K
    
    K --> L["merge_data.py"]
```

Sources: [run_loop2.sh:35-44]()

### Generation Parameters

Each parallel process uses consistent parameters:

| Parameter | Value | Purpose |
|-----------|-------|---------|
| `--K` | 4 | Number of responses per prompt |
| `--temperature` | 1.0 | Sampling temperature |
| `--my_world_size` | 8 | Total number of parallel processes |
| `--eos_ids` | 128009 | End-of-sequence token ID |

Sources: [run_loop2.sh:35-42]()

## Dynamic Configuration Generation

Each iteration dynamically generates a `dpo_config.yaml` file with iteration-specific parameters using a heredoc in the shell script.

### Configuration Template

```mermaid
graph TD
    A["run_iteration variables"] --> B["cat <<EOT > dpo_config.yaml"]
    B --> C["run_name: $iteration"]
    B --> D["output_dir: $iteration"]
    B --> E["model_name_or_path: $model_path"]
    B --> F["train_dir: $model_output"]
    B --> G["Static hyperparameters"]
    
    G --> H["learning_rate: 5.0e-7"]
    G --> I["num_train_epochs: 2"]
    G --> J["batch_size: 1"]
    G --> K["gradient_accumulation_steps: 16"]
```

Sources: [run_loop2.sh:47-73]()

## Iteration Chain Management

The script implements logic to chain iterations together by using the output model from each iteration as the input for the next iteration.

### Model Path Resolution

```mermaid
graph TD
    A["Loop iteration i"] --> B{"i == 1?"}
    B -->|Yes| C["model_path = initial_model"]
    B -->|No| D["previous_iteration = i-1"]
    D --> E["model_path = LLaMA3_iter{previous_iteration}"]
    
    C --> F["run_iteration()"]
    E --> F
```

Sources: [run_loop2.sh:88-93]()

## Dataset Progression

The system uses different prompt datasets for each iteration, following a naming convention that ensures appropriate data distribution across iterations.

### Dataset Naming Pattern

```mermaid
graph LR
    A["Iteration 1"] --> B["RLHFlow/ultrafeedback_iter1"]
    C["Iteration 2"] --> D["RLHFlow/ultrafeedback_iter2"]
    E["Iteration 3"] --> F["RLHFlow/ultrafeedback_iter3"]
```

Sources: [run_loop2.sh:83]()

## Process Synchronization

The script uses bash `wait` commands to ensure proper synchronization between parallel processes and sequential phases.

### Synchronization Points

```mermaid
graph TD
    A["8 Parallel gen_hf2.py processes"] --> B["wait command"]
    B --> C["merge_data.py"]
    C --> D["get_rewards.py"]
    D --> E["run_dpo.py"]
    E --> F["Next iteration"]
```

Sources: [run_loop2.sh:43]()

---

# Page: Orchestration Scripts

# Orchestration Scripts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [run_loop.sh](run_loop.sh)
- [run_loop2.sh](run_loop2.sh)

</details>



The orchestration scripts serve as the central control mechanism for the iterative RLHF training process, coordinating the execution of data generation, reward annotation, and DPO training across multiple iterations. These scripts manage environment switching, parallel processing coordination, and the sequential execution of the core training loop components.

For details about the individual components orchestrated by these scripts, see [Data Generation](#5.2), [Data Processing and Merging](#5.3), [Reward Annotation](#5.4), and [DPO Training](#5.5).

## Main Orchestration Scripts

The system provides two primary orchestration scripts that implement different approaches to managing the iterative training process:

| Script | Primary Method | GPU Utilization | Status |
|--------|----------------|-----------------|---------|
| `run_loop.sh` | Server-based with `register_server.sh` | 8 GPUs via API server | Legacy approach |
| `run_loop2.sh` | Direct parallel execution | 8 GPUs via parallel processes | Current implementation |

## Core Orchestration Flow

The orchestration process follows a structured three-phase execution pattern within each iteration:

```mermaid
graph TD
    A["run_loop2.sh"] --> B["Environment Setup"]
    B --> C["for i in {1..3}"]
    C --> D["run_iteration()"]
    
    D --> E["conda activate vllm"]
    E --> F["Parallel Data Generation"]
    F --> G["8x gen_hf2.py processes"]
    G --> H["merge_data.py"]
    H --> I["get_rewards.py"]
    I --> J["conda activate rlhflow"]
    J --> K["Generate dpo_config.yaml"]
    K --> L["run_dpo.py"]
    L --> M["Model Update"]
    
    M --> N{"i < 3?"}
    N -->|Yes| C
    N -->|No| O["Complete"]
    
    style A fill:#e1f5fe
    style D fill:#fff3e0
    style G fill:#f3e5f5
    style L fill:#e8f5e8
```

Sources: [run_loop2.sh:79-96]()

## Iteration Management Function

The `run_iteration()` function encapsulates the complete execution sequence for a single training iteration:

```mermaid
graph TD
    A["run_iteration()"] --> B["Parameters"]
    B --> C["iteration=$1"]
    B --> D["model_path=$2"] 
    B --> E["jsonl_input=$3"]
    B --> F["json_output=$4"]
    B --> G["model_output=$5"]
    
    C --> H["conda activate vllm"]
    H --> I["Launch 8 GPU Processes"]
    I --> J["CUDA_VISIBLE_DEVICES=0-7"]
    J --> K["gen_hf2.py --local_index 0-7"]
    K --> L["wait"]
    L --> M["merge_data.py"]
    M --> N["get_rewards.py"]
    N --> O["conda activate rlhflow"]
    O --> P["Generate dpo_config.yaml"]
    P --> Q["accelerate launch run_dpo.py"]
    
    style A fill:#e1f5fe
    style I fill:#f3e5f5
    style P fill:#fff3e0
    style Q fill:#e8f5e8
```

Sources: [run_loop2.sh:18-76]()

## Parallel Data Generation Orchestration

The orchestration script implements parallel data generation by launching eight simultaneous processes across available GPUs:

```mermaid
graph LR
    A["run_iteration()"] --> B["my_world_size=8"]
    B --> C["GPU Process Launch"]
    
    C --> D["CUDA_VISIBLE_DEVICES=0<br/>--local_index 0"]
    C --> E["CUDA_VISIBLE_DEVICES=1<br/>--local_index 1"]
    C --> F["CUDA_VISIBLE_DEVICES=2<br/>--local_index 2"]
    C --> G["CUDA_VISIBLE_DEVICES=3<br/>--local_index 3"]
    C --> H["CUDA_VISIBLE_DEVICES=4<br/>--local_index 4"]
    C --> I["CUDA_VISIBLE_DEVICES=5<br/>--local_index 5"]
    C --> J["CUDA_VISIBLE_DEVICES=6<br/>--local_index 6"]
    C --> K["CUDA_VISIBLE_DEVICES=7<br/>--local_index 7"]
    
    D --> L["gen_hf2.py --K 4"]
    E --> L
    F --> L
    G --> L
    H --> L
    I --> L
    J --> L
    K --> L
    
    L --> M["wait"]
    M --> N["merge_data.py"]
```

Sources: [run_loop2.sh:31-44]()

## Environment and Configuration Management

The orchestration scripts manage multiple conda environments and dynamically generate configuration files:

| Environment | Purpose | Key Tools |
|-------------|---------|-----------|
| `vllm` | Data generation and inference | `gen_hf2.py`, `merge_data.py`, `get_rewards.py` |
| `rlhflow` | DPO training | `run_dpo.py`, `accelerate` |

### Dynamic Configuration Generation

The scripts generate `dpo_config.yaml` dynamically for each iteration:

```mermaid
graph TD
    A["run_iteration()"] --> B["conda activate rlhflow"]
    B --> C["cat <<EOT > dpo_config.yaml"]
    C --> D["run_name: $iteration"]
    C --> E["output_dir: $iteration"]
    C --> F["model_name_or_path: $model_path"]
    C --> G["learning_rate: 5.0e-7"]
    C --> H["num_train_epochs: 2"]
    C --> I["choose_type: max_min"]
    C --> J["loss_type: sigmoid"]
    
    D --> K["accelerate launch run_dpo.py"]
    E --> K
    F --> K
    G --> K
    H --> K
    I --> K
    J --> K
```

Sources: [run_loop2.sh:47-75]()

## Iteration Control and Model Path Management

The main execution loop manages model path resolution and iteration sequencing:

```mermaid
graph TD
    A["for i in {1..3}"] --> B["iteration_name=LLaMA3_iter${i}"]
    B --> C["jsonl_input=RLHFlow/ultrafeedback_iter${i}"]
    C --> D["json_output=${base_path}/${iteration_prefix}${i}_${iteration_name}"]
    D --> E["model_output=${base_path}/${iteration_prefix}${i}_${iteration_name}_reward.json"]
    
    E --> F{"i == 1?"}
    F -->|Yes| G["model_path=$initial_model<br/>RLHFlow/LLaMA3-SFT-v2"]
    F -->|No| H["previous_iteration=$((i-1))<br/>model_path=LLaMA3_iter${previous_iteration}"]
    
    G --> I["run_iteration()"]
    H --> I
    I --> J["Model Training Complete"]
    J --> K["Next Iteration"]
    K --> A
```

Sources: [run_loop2.sh:79-96]()

## Key Configuration Parameters

The orchestration scripts use several critical parameters that control the training process:

| Parameter | Value | Purpose |
|-----------|-------|---------|
| `initial_model` | `RLHFlow/LLaMA3-SFT-v2` | Starting model for iteration 1 |
| `base_path` | `./iter_dpo` | Output directory for all iterations |
| `iteration_prefix` | `Test` | Prefix for iteration output files |
| `my_world_size` | `8` | Number of parallel GPU processes |
| `K` | `4` | Number of responses per prompt |
| `temperature` | `1.0` | Sampling temperature for generation |
| `eos_ids` | `128009` | End-of-sequence token ID |

Sources: [run_loop2.sh:7-13](), [run_loop2.sh:31-42]()

## Error Handling and Process Management

The orchestration scripts implement basic process management through shell job control:

- Background process execution using `&` operator
- Synchronization using `wait` command
- Process cleanup for server-based approaches using `pkill`

The `wait` command ensures all parallel generation processes complete before proceeding to the merge step, maintaining data integrity across the pipeline.

Sources: [run_loop2.sh:35-43](), [run_loop.sh:30]()

---

# Page: Data Generation

# Data Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [generation/gen_hf.py](generation/gen_hf.py)
- [generation/gen_hf2.py](generation/gen_hf2.py)
- [generation/register_server.sh](generation/register_server.sh)

</details>



## Purpose and Scope

The data generation system is responsible for creating multiple response candidates from prompts using the current model during each iteration of the RLHF training loop. This component generates the raw response data that will later be annotated with rewards and used for DPO training. The system supports high-throughput parallel generation across multiple GPUs to efficiently process large prompt datasets.

For information about how the generated data is processed and merged, see [Data Processing and Merging](#5.3). For details on how the generated responses are scored and annotated, see [Reward Annotation](#5.4).

## Data Generation in the RLHF Loop

Data generation occurs as the first step in each RLHF iteration, taking the current model and a prompt dataset to produce multiple response candidates per prompt. The system is designed to scale across multiple GPUs for efficient processing.

```mermaid
flowchart TD
    A["Current Model<br/>(e.g., LLaMA3_iter1)"] --> B["Data Generation<br/>gen_hf2.py"]
    C["Prompt Dataset<br/>(e.g., RLHFlow/test_generation_2k)"] --> B
    D["Generation Parameters<br/>(K=4, temperature=0.7)"] --> B
    
    B --> E["Distributed Processing<br/>8 GPUs"]
    E --> F["GPU 0<br/>local_index=0"]
    E --> G["GPU 1<br/>local_index=1"]
    E --> H["GPU 2<br/>local_index=2"]
    E --> I["GPU 3-7<br/>local_index=3-7"]
    
    F --> J["Response File 0<br/>output_0.json"]
    G --> K["Response File 1<br/>output_1.json"]
    H --> L["Response File 2<br/>output_2.json"]
    I --> M["Response Files 3-7<br/>output_3-7.json"]
    
    J --> N["Data Merging<br/>merge_data.py"]
    K --> N
    L --> N
    M --> N
    
    N --> O["Unified Dataset<br/>merged_data.jsonl"]
```

Sources: [generation/gen_hf2.py:1-137]()

## Generation Approaches

The system provides two main approaches for data generation, each optimized for different deployment scenarios.

### Direct vLLM Inference (gen_hf2.py)

The primary generation method uses vLLM's `LLM` class for direct model inference. This approach provides optimal performance by avoiding network overhead and allows for fine-grained control over generation parameters.

```mermaid
flowchart TD
    A["ScriptArguments<br/>Configuration"] --> B["LLM Instance<br/>vllm.LLM"]
    C["AutoTokenizer<br/>transformers"] --> B
    D["SamplingParams<br/>temperature, top_p, max_tokens"] --> B
    
    E["Dataset<br/>load_dataset()"] --> F["Prompt Processing<br/>apply_chat_template()"]
    F --> G["Data Sharding<br/>local_index, my_world_size"]
    G --> H["Prompt Batch<br/>ds.select()"]
    
    H --> I["Batch Generation<br/>llm.generate()"]
    B --> I
    I --> J["Response Collection<br/>gathered_data"]
    J --> K["JSON Output<br/>local_index.json"]
```

Key components in the direct inference approach:

| Component | Purpose | Configuration |
|-----------|---------|---------------|
| `LLM` | vLLM inference engine | `dtype="bfloat16"`, `max_model_len=max_input_length` |
| `SamplingParams` | Generation parameters | `temperature=0.7`, `n=K`, `max_tokens=max_new_tokens` |
| `AutoTokenizer` | Text processing | `apply_chat_template()`, `eos_token_id` |
| Data sharding | Distributed processing | `local_index`, `my_world_size` |

Sources: [generation/gen_hf2.py:82-89](), [generation/gen_hf2.py:92-99](), [generation/gen_hf2.py:109-111]()

### API Server Approach (gen_hf.py)

The alternative approach uses HTTP requests to vLLM API servers. This method is useful when the model is already deployed as a service or when network-based scaling is preferred.

```mermaid
flowchart TD
    A["register_server.sh<br/>Server Setup"] --> B["VLLM API Servers<br/>Ports 8000-8007"]
    B --> C["Server 0<br/>GPU 0, Port 8000"]
    B --> D["Server 1<br/>GPU 1, Port 8001"]
    B --> E["Servers 2-7<br/>GPUs 2-7, Ports 8002-8007"]
    
    F["gen_hf.py<br/>Client Script"] --> G["ThreadPoolExecutor<br/>max_workers=1024"]
    G --> H["Concurrent Requests<br/>query_model()"]
    H --> I["Load Balancing<br/>ports[i % len(ports)]"]
    
    I --> C
    I --> D
    I --> E
    
    C --> J["Response Collection<br/>gathered_data"]
    D --> J
    E --> J
    J --> K["JSONL Output<br/>output_dir"]
```

The API server setup creates multiple vLLM instances:

Sources: [generation/register_server.sh:13-22](), [generation/gen_hf.py:120-128]()

## Distributed Processing

The system implements distributed processing to handle large-scale generation efficiently. The `gen_hf2.py` script uses a sharding mechanism to distribute prompts across multiple GPU workers.

### Sharding Strategy

The sharding logic divides the dataset evenly across workers:

```mermaid
flowchart TD
    A["Total Dataset<br/>data_size prompts"] --> B["Shard Calculation<br/>one_num_share = data_size / my_world_size"]
    B --> C["Worker Assignment<br/>local_index parameter"]
    
    C --> D["Shard Boundaries<br/>start = local_index * one_num_share<br/>end = (local_index + 1) * one_num_share"]
    D --> E["Data Selection<br/>ds.select(np.arange(start, end))"]
    
    E --> F["Worker 0<br/>Indices 0 to one_num_share-1"]
    E --> G["Worker 1<br/>Indices one_num_share to 2*one_num_share-1"]
    E --> H["Worker N<br/>Indices N*one_num_share to (N+1)*one_num_share-1"]
    
    F --> I["Output File<br/>output_0.json"]
    G --> J["Output File<br/>output_1.json"]
    H --> K["Output File<br/>output_N.json"]
```

### Generation Parameters

Each worker generates multiple responses per prompt using configurable parameters:

| Parameter | Default | Purpose |
|-----------|---------|---------|
| `K` | 8 | Number of responses per prompt |
| `temperature` | 0.7 | Sampling temperature |
| `max_new_tokens` | 2048 | Maximum response length |
| `top_p` | 1.0 | Nucleus sampling parameter |
| `seed` | 42 | Random seed for reproducibility |

Sources: [generation/gen_hf2.py:109-111](), [generation/gen_hf2.py:41-60]()

## Output Format and Data Flow

The generation system produces structured JSON output containing prompts and their corresponding responses. Each worker saves its results to a separate file for later merging.

### Data Structure

The output format for each generated sample:

```json
{
    "prompt": [...],  // Original conversation messages
    "responses": [    // Array of K generated responses
        "Response 1 text...",
        "Response 2 text...",
        ...
    ]
}
```

### Processing Pipeline

```mermaid
flowchart TD
    A["Input Dataset<br/>HuggingFace Dataset"] --> B["Prompt Formatting<br/>apply_chat_template()"]
    B --> C["Data Sharding<br/>Per-worker subsets"]
    C --> D["Batch Generation<br/>llm.generate()"]
    
    D --> E["Response Processing<br/>output.outputs"]
    E --> F["Data Aggregation<br/>gathered_data.append()"]
    F --> G["JSON Serialization<br/>json.dump()"]
    G --> H["File Output<br/>local_index.json"]
    
    H --> I["Merge Process<br/>merge_data.py"]
    I --> J["Unified Dataset<br/>merged_data.jsonl"]
```

### Template Application

The system uses the model's chat template to format prompts correctly:

Sources: [generation/gen_hf2.py:103-107](), [generation/gen_hf2.py:122-128](), [generation/gen_hf2.py:133-136]()

## Configuration Parameters

The `ScriptArguments` class defines all configurable parameters for the generation process:

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `model_name_or_path` | str | "your model" | Path to the model to use for generation |
| `dataset_name_or_path` | str | "RLHFlow/test_generation_2k" | Dataset containing prompts |
| `local_index` | int | 999 | Index of current worker (0-based) |
| `my_world_size` | int | 4 | Total number of workers |
| `K` | int | 8 | Number of responses per prompt |
| `max_input_length` | int | 8192 | Maximum input token length |
| `max_new_tokens` | int | 2048 | Maximum generated token length |
| `temperature` | float | 0.7 | Sampling temperature |
| `dataset_key` | str | "context_messages" | Key for conversation data |
| `eos_ids` | List[int] | [] | Additional end-of-sequence tokens |

The generation process integrates with the broader RLHF system by producing the response candidates that will be evaluated by reward models in the next stage of the pipeline.

Sources: [generation/gen_hf2.py:15-70]()

---

# Page: Data Processing and Merging

# Data Processing and Merging

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [generation/merge_data.py](generation/merge_data.py)

</details>



This section describes the data consolidation process that merges outputs from parallel response generation into unified datasets for downstream processing in the iterative RLHF pipeline.

The data processing and merging system handles the consolidation of JSON files produced by distributed response generation processes running across multiple GPUs. This is a critical intermediate step between data generation (see [Data Generation](#5.2)) and reward annotation (see [Reward Annotation](#5.4)).

## Overview

The merging process takes individual JSON files created by parallel `gen_hf2.py` processes and combines them into a single, shuffled dataset. This consolidation step is necessary because the generation system distributes prompt processing across multiple GPUs, with each GPU writing its responses to separate files.

## Data Flow Architecture

The following diagram illustrates how parallel generation outputs are consolidated:

```mermaid
graph TD
    subgraph "Parallel Generation Phase"
        A[gen_hf2.py] --> B["GPU 0: local_index=0"]
        A --> C["GPU 1: local_index=1"]
        A --> D["GPU 2: local_index=2"]
        A --> E["GPU 3-7: local_index=3-7"]
        
        B --> F["base_path0.json"]
        C --> G["base_path1.json"]
        D --> H["base_path2.json"]
        E --> I["base_path3-7.json"]
    end
    
    subgraph "Merge Processing"
        J[merge_data.py] --> K["ScriptArguments"]
        K --> L["load_dataset()"]
        F --> L
        G --> L
        H --> L
        I --> L
        L --> M["gathered_data[]"]
        M --> N["random.shuffle()"]
        N --> O["JSON Lines Output"]
    end
    
    subgraph "Downstream Processing"
        O --> P[get_rewards.py]
        P --> Q["Reward Annotation"]
    end
```

Sources: [generation/merge_data.py:37-44]()

## Implementation Details

### Script Arguments

The merging process is controlled by the `ScriptArguments` dataclass, which defines the key parameters:

| Parameter | Default | Description |
|-----------|---------|-------------|
| `base_path` | `/home/xiongwei/gshf/data/gen_data` | Base directory path for input JSON files |
| `output_dir` | `""` | Output file path for merged dataset |
| `num_datasets` | `8` | Number of parallel generation processes to merge |

Sources: [generation/merge_data.py:14-31]()

### Merging Process

The core merging logic follows these steps:

```mermaid
graph TD
    A["HfArgumentParser"] --> B["script_args"]
    B --> C["Generate file paths"]
    C --> D["base_path + str(i) + '.json'"]
    D --> E["For each file path"]
    E --> F["load_dataset('json', data_files=path)"]
    F --> G["Append to gathered_data[]"]
    G --> H["random.shuffle(gathered_data)"]
    H --> I["Write JSON Lines format"]
    I --> J["json.dump() + newline"]
```

Sources: [generation/merge_data.py:37-53]()

The implementation performs the following operations:

1. **File Path Generation**: Creates a list of input file paths using `base_path + str(i) + ".json"` for each parallel process index [generation/merge_data.py:37]()

2. **Dataset Loading**: Uses the `datasets` library to load each JSON file with `load_dataset("json", data_files=my_dir, split="train")` [generation/merge_data.py:41]()

3. **Data Aggregation**: Iterates through each dataset and appends all samples to the `gathered_data` list [generation/merge_data.py:43-44]()

4. **Shuffling**: Applies `random.shuffle()` to randomize the order of samples [generation/merge_data.py:46]()

5. **Output Writing**: Writes the merged data in JSON Lines format using `json.dump()` followed by newlines [generation/merge_data.py:50-53]()

## Data Structure and Format

The merging process preserves the original data structure from the generation phase while consolidating multiple files. Each sample in the merged dataset maintains the same schema as the individual generation outputs.

The output format is JSON Lines (`.jsonl`), where each line contains a complete JSON object representing one generated response with its associated metadata.

## Integration with Iterative RLHF Loop

The merging process is automatically invoked within the iterative RLHF loop managed by the orchestration scripts:

```mermaid
graph LR
    A["run_loop2.sh"] --> B["gen_hf2.py"]
    B --> C["Parallel JSON Files"]
    C --> D["merge_data.py"]
    D --> E["Unified Dataset"]
    E --> F["get_rewards.py"]
    F --> G["run_dpo.py"]
    G --> H["Updated Model"]
    H --> B
```

Sources: [generation/merge_data.py:8-10]()

The script comment explicitly states: "If we use multiple VLLM processes to accelerate the generation, we need to use this script to merge them." This indicates that merging is specifically designed to handle the outputs of distributed vLLM inference processes.

## Error Handling and Validation

The merging process includes basic validation through:

- **Dataset Size Reporting**: Prints the length of each loaded dataset for verification [generation/merge_data.py:42]()
- **Total Sample Count**: Reports the final number of collected samples [generation/merge_data.py:48]()

The script assumes that all input files exist and are valid JSON format. Missing files or malformed JSON will cause the process to fail.

## Performance Considerations

The merging process loads all data into memory simultaneously, which requires sufficient RAM to hold the complete dataset. For large-scale generation runs, this may require systems with substantial memory capacity.

The `random.shuffle()` operation ensures that samples from different parallel processes are mixed, preventing any systematic bias that might arise from the order of processing.

Sources: [generation/merge_data.py:1-54]()

---

# Page: Reward Annotation

# Reward Annotation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [annotate_data/get_rewards.py](annotate_data/get_rewards.py)

</details>



The reward annotation system transforms generated responses into preference pairs by scoring them with reward models. This process creates the preference data needed for Direct Preference Optimization (DPO) training. The system takes datasets containing prompt-response pairs and annotates them with reward scores to identify preferred and rejected responses.

For information about the preceding data generation phase, see [Data Generation](#5.2). For details about the subsequent DPO training process, see [DPO Training](#5.5).

## Purpose and Workflow

The reward annotation process serves as the bridge between response generation and preference learning. It evaluates multiple candidate responses per prompt using pre-trained reward models to create ranked preference pairs.

```mermaid
graph TD
    A["Generated Responses<br/>JSON Lines Format"] --> B["get_rewards.py<br/>Main Script"]
    B --> C["ScriptArguments<br/>Configuration"]
    B --> D["Accelerator<br/>Distributed Processing"]
    B --> E["AutoTokenizer<br/>Reward Model Tokenizer"]
    B --> F["pipeline<br/>Sentiment Analysis"]
    
    F --> G["change_of_format()<br/>Prompt Formatting"]
    G --> H["get_reward()<br/>Reward Computation"]
    H --> I["torch.distributed<br/>Result Gathering"]
    I --> J["Annotated Dataset<br/>with Rewards"]
    
    K["Reward Model<br/>sfairXC/FsfairX-LLaMA3-RM-v0.1"] --> F
    
    subgraph "Input Format"
        L["prompt: str<br/>responses: List[str]"]
    end
    
    subgraph "Output Format"
        M["prompt: str<br/>responses: List[str]<br/>rewards: List[float]"]
    end
    
    A --> L
    J --> M
```

Sources: [annotate_data/get_rewards.py:1-167]()

## Core Components

### ScriptArguments Configuration

The `ScriptArguments` dataclass defines the configuration parameters for the reward annotation process:

| Parameter | Default | Description |
|-----------|---------|-------------|
| `dataset_name_or_path` | `"uf_split0_responses_K8.jsonl"` | Input dataset file path |
| `output_dir` | `"uf_split0_responses_K8_reward.json"` | Output file location |
| `record_dir` | `None` | Optional recording file for statistics |
| `reward_name_or_path` | `"sfairXC/FsfairX-LLaMA3-RM-v0.1"` | Reward model identifier |
| `input_output_delimiter` | `""` | Delimiter between input and output |
| `K` | `8` | Number of responses per prompt |

Sources: [annotate_data/get_rewards.py:20-50]()

### Reward Model Pipeline

The system initializes a reward model pipeline using the Hugging Face `transformers` library:

```mermaid
graph LR
    A["reward_model<br/>Model Path"] --> B["AutoTokenizer<br/>rm_tokenizer"]
    A --> C["pipeline<br/>sentiment-analysis"]
    B --> C
    C --> D["rm_pipe<br/>Configured Pipeline"]
    
    E["pipe_kwargs<br/>Configuration"] --> D
    
    subgraph "Pipeline Configuration"
        F["return_all_scores: True<br/>function_to_apply: none<br/>batch_size: 1"]
    end
    
    E --> F
```

The pipeline configuration uses `torch.bfloat16` for efficient memory usage and enables truncation for long inputs.

Sources: [annotate_data/get_rewards.py:58-72]()

### Distributed Processing

The system distributes work across multiple GPUs using `accelerate`:

```mermaid
graph TD
    A["load_dataset<br/>JSON File"] --> B["Data Sharding<br/>by local_rank"]
    B --> C["Local Processing<br/>Per GPU"]
    C --> D["get_reward()<br/>Reward Computation"]
    D --> E["torch.distributed<br/>all_gather_object"]
    E --> F["gathered_data<br/>Consolidated Results"]
    
    G["WORLD_SIZE<br/>Environment Variable"] --> B
    H["local_process_index<br/>GPU Rank"] --> B
    
    subgraph "Data Distribution"
        I["share = data_size / world_size + 1<br/>local_data = ds.select(rank_range)"]
    end
    
    B --> I
```

Sources: [annotate_data/get_rewards.py:74-84](), [annotate_data/get_rewards.py:123-140]()

## Core Functions

### change_of_format Function

The `change_of_format` function adapts prompt-response pairs to the reward model's expected input format:

```mermaid
graph LR
    A["prom<br/>Original Prompt"] --> C["message<br/>Chat Format"]
    B["resp<br/>Response Text"] --> C
    C --> D["rm_tokenizer.apply_chat_template<br/>Template Application"]
    D --> E["Formatted Text<br/>BOS Token Removed"]
    
    F["role: assistant<br/>content: resp"] --> C
```

The function constructs a message format compatible with the reward model's chat template and removes the beginning-of-sequence token.

Sources: [annotate_data/get_rewards.py:97-107]()

### get_reward Function

The `get_reward` function processes formatted texts through the reward model pipeline:

```mermaid
graph LR
    A["test_texts<br/>List[str]"] --> B["rm_pipe<br/>Pipeline Call"]
    B --> C["pipe_outputs<br/>Raw Scores"]
    C --> D["Extract Scores<br/>output[0]['score']"]
    D --> E["rewards<br/>List[float]"]
    
    F["pipe_kwargs<br/>Configuration"] --> B
```

The function extracts the first score from each output, which represents the reward value for the input-output pair.

Sources: [annotate_data/get_rewards.py:91-95]()

## Processing Pipeline

### Main Processing Loop

The core processing loop handles each sample in the dataset:

```mermaid
graph TD
    A["Dataset Samples<br/>Iterative Processing"] --> B["Length Check<br/>len(responses) >= K"]
    B --> C["Format Responses<br/>change_of_format()"]
    C --> D["Compute Rewards<br/>get_reward()"]
    D --> E["Append to data<br/>prompt, responses, rewards"]
    
    F["Sample Skipping<br/>Insufficient Responses"] --> G["Continue Loop"]
    B --> F
    
    subgraph "torch.no_grad()"
        H["Memory Optimization<br/>No Gradient Computation"]
    end
    
    A --> H
```

The loop skips samples with insufficient responses and processes valid samples through the reward annotation pipeline.

Sources: [annotate_data/get_rewards.py:112-121]()

### Result Aggregation

After local processing, the system aggregates results across all GPUs:

```mermaid
graph TD
    A["Local Data<br/>Per GPU"] --> B["data_to_send<br/>Structured Format"]
    B --> C["dist.all_gather_object<br/>Distributed Gathering"]
    C --> D["all_process_list<br/>Gathered Data"]
    D --> E["gathered_data<br/>Flattened Results"]
    
    E --> F["Statistical Analysis<br/>mean_scores, top1_scores"]
    F --> G["Output Generation<br/>JSON Lines Format"]
    
    subgraph "Statistics Computation"
        H["np.mean(np.max(rewards, axis=1))<br/>Top-1 Average"]
        I["np.mean(all_rewards)<br/>Overall Average"]
    end
    
    F --> H
    F --> I
```

The system computes key statistics including mean reward scores and top-1 performance metrics.

Sources: [annotate_data/get_rewards.py:127-144]()

## Output Format and Statistics

### Data Output

The final output is written in JSON Lines format where each line contains:

```json
{
  "prompt": "original prompt text",
  "responses": ["response1", "response2", ...],
  "rewards": [score1, score2, ...]
}
```

### Performance Metrics

The system reports several key metrics:

- **Mean Score**: Average reward across all responses
- **Top-1 Score**: Average of the highest-scoring response per prompt
- **Data Collection Rate**: Percentage of prompts with sufficient responses

The system also handles edge cases where VLLM fails to generate sufficient responses due to prompt length constraints.

Sources: [annotate_data/get_rewards.py:146-167]()

## Integration with RLHF Pipeline

The reward annotation process integrates seamlessly with the broader RLHF pipeline:

```mermaid
graph LR
    A["gen_hf2.py<br/>Response Generation"] --> B["merge_data.py<br/>Data Consolidation"]
    B --> C["get_rewards.py<br/>Reward Annotation"]
    C --> D["run_dpo.py<br/>DPO Training"]
    
    E["Reward Models<br/>Pre-trained"] --> C
    F["Accelerate Launch<br/>Distributed Execution"] --> C
    
    subgraph "Data Flow"
        G["K responses per prompt<br/>Parallel generation"]
        H["Merged JSON Lines<br/>Unified dataset"]
        I["Reward-annotated pairs<br/>Preference data"]
    end
    
    A --> G
    B --> H
    C --> I
```

The annotated data becomes the input for DPO training, where reward scores determine which responses are treated as preferred versus rejected examples.

Sources: [annotate_data/get_rewards.py:1-167]()

---

# Page: DPO Training

# DPO Training

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dpo_iteration/dpo.py](dpo_iteration/dpo.py)
- [dpo_iteration/run_dpo.py](dpo_iteration/run_dpo.py)

</details>



This document covers the Direct Preference Optimization (DPO) training component of the Online RLHF system, which is responsible for updating the policy model based on preference data generated from previous iterations. The DPO training process represents the final step in each iteration of the RLHF loop, where reward-annotated response pairs are used to improve the model's alignment with human preferences.

For information about the data generation process that precedes DPO training, see [Data Generation](#5.2). For details about reward annotation that provides the preference data, see [Reward Annotation](#5.4).

## DPO Training Overview

The DPO training process takes reward-annotated response pairs and uses them to train the policy model using Direct Preference Optimization. The system implements a custom trainer that extends TRL's DPOTrainer with additional loss functions and data processing capabilities.

```mermaid
graph TB
    A["run_dpo.py"] --> B["ScriptArguments"]
    A --> C["DPOConfig"] 
    A --> D["ModelConfig"]
    
    B --> E["prepare_data()"]
    C --> F["Training Configuration"]
    D --> G["Model Loading"]
    
    E --> H["Dataset with Pairs"]
    F --> I["MyDPOTrainer"]
    G --> I
    H --> I
    
    I --> J["Policy Model"]
    I --> K["Reference Model"]
    
    J --> L["dpo_loss()"]
    K --> L
    
    L --> M["Loss Computation"]
    M --> N["Model Update"]
    N --> O["Saved Model"]
    
    subgraph "Data Processing"
        E --> P["Pair Selection Strategy"]
        P --> Q["chosen/rejected pairs"]
        Q --> H
    end
    
    subgraph "Loss Functions"
        L --> R["sigmoid"]
        L --> S["robust"]
        L --> T["hinge"]
        L --> U["ipo"]
        L --> V["Other variants"]
    end
```

Sources: [dpo_iteration/run_dpo.py:1-305](), [dpo_iteration/dpo.py:33-104]()

## Data Preparation and Pair Selection

The DPO training process begins with data preparation, where reward-annotated responses are converted into preference pairs. The system implements multiple strategies for selecting which responses to use as chosen and rejected pairs.

```mermaid
graph TB
    A["Reward-Annotated Data"] --> B["prepare_data()"]
    B --> C["Pair Selection Strategy"]
    
    C --> D["max_random"]
    C --> E["max_min"]
    C --> F["max_max"]
    C --> G["max_min_p"]
    C --> H["random"]
    
    D --> I["Best vs Random"]
    E --> J["Best vs Worst"]
    F --> K["Best vs Second Best"]
    G --> L["Best vs Worst + Length Penalty"]
    H --> M["Random Pairs"]
    
    I --> N["Preference Pairs"]
    J --> N
    K --> N
    L --> N
    M --> N
    
    N --> O["Dataset.from_dict()"]
    O --> P["prompt"]
    O --> Q["chosen"]
    O --> R["rejected"]
    O --> S["margin"]
    
    subgraph "Data Fields"
        P --> T["Chat Template Applied"]
        Q --> U["Higher Reward Response"]
        R --> V["Lower Reward Response"]
        S --> W["Reward Difference * margin_scale"]
    end
```

The `prepare_data()` function processes each sample by:
1. Applying the chat template to prompts using `tokenizer.apply_chat_template()`
2. Selecting response pairs based on the configured strategy
3. Computing reward margins for each pair
4. Creating a Dataset with prompt, chosen, rejected, and margin fields

Sources: [dpo_iteration/run_dpo.py:113-189]()

## Loss Functions and Training Mechanics

The `MyDPOTrainer` class implements multiple loss functions for DPO training, each with different characteristics for preference optimization. The trainer extends TRL's DPOTrainer with additional loss variants and custom computation methods.

```mermaid
graph TB
    A["MyDPOTrainer"] --> B["dpo_loss()"]
    B --> C["Policy Model Forward"]
    B --> D["Reference Model Forward"]
    
    C --> E["policy_chosen_logps"]
    C --> F["policy_rejected_logps"]
    D --> G["reference_chosen_logps"]
    D --> H["reference_rejected_logps"]
    
    E --> I["Log Ratio Computation"]
    F --> I
    G --> I
    H --> I
    
    I --> J["Loss Type Selection"]
    
    J --> K["sigmoid"]
    J --> L["robust"]
    J --> M["hinge"]
    J --> N["ipo"]
    J --> O["exo_pair"]
    J --> P["bco_pair"]
    J --> Q["sppo_hard"]
    J --> R["nca_pair"]
    J --> S["aot_pair"]
    J --> T["apo_zero"]
    J --> U["apo_down"]
    
    K --> V["F.logsigmoid(beta * logits)"]
    L --> W["Conservative sigmoid variant"]
    M --> X["torch.relu(1 - beta * logits)"]
    N --> Y["(logits - 1/(2*beta))^2"]
    
    V --> Z["Final Loss"]
    W --> Z
    X --> Z
    Y --> Z
    
    Z --> AA["chosen_rewards"]
    Z --> BB["rejected_rewards"]
    Z --> CC["losses"]
```

The loss computation follows this pattern:
1. Compute log probabilities for chosen and rejected responses
2. Calculate log ratios between policy and reference models
3. Apply the selected loss function with beta temperature parameter
4. Return losses and reward values for monitoring

Sources: [dpo_iteration/dpo.py:107-286]()

## Training Configuration and Customization

The DPO training system provides extensive configuration options through three main parameter classes and script arguments.

| Parameter Class | Purpose | Key Settings |
|-----------------|---------|--------------|
| `ScriptArguments` | Custom parameters | `choose_type`, `margin_scale`, `len_penalty`, `eot_token` |
| `DPOConfig` | Training parameters | `beta`, `learning_rate`, `batch_size`, `max_length`, `loss_type` |
| `ModelConfig` | Model configuration | `model_name_or_path`, `attn_implementation`, `torch_dtype` |

```mermaid
graph TB
    A["H4ArgumentParser"] --> B["ScriptArguments"]
    A --> C["DPOConfig"]
    A --> D["ModelConfig"]
    
    B --> E["ref_model"]
    B --> F["train_dir"]
    B --> G["eval_dir"]
    B --> H["choose_type"]
    B --> I["margin_scale"]
    B --> J["len_penalty"]
    
    C --> K["beta"]
    C --> L["learning_rate"]
    C --> M["loss_type"]
    C --> N["max_length"]
    C --> O["batch_size"]
    
    D --> P["model_name_or_path"]
    D --> Q["attn_implementation"]
    D --> R["torch_dtype"]
    
    E --> S["AutoModelForCausalLM.from_pretrained()"]
    F --> T["prepare_data()"]
    G --> U["Evaluation Dataset"]
    
    K --> V["Temperature parameter"]
    L --> W["Optimizer settings"]
    M --> X["Loss function selection"]
    
    S --> Y["Reference Model"]
    T --> Z["Training Dataset"]
    U --> AA["Eval Dataset"]
    
    Y --> BB["MyDPOTrainer"]
    Z --> BB
    AA --> BB
    V --> BB
    W --> BB
    X --> BB
```

The training process supports:
- Multiple model loading strategies with flash attention
- Flexible tokenization with EOS padding or custom PAD tokens
- Configurable data processing with sanity checks and sample limits
- Custom loss functions with different mathematical formulations

Sources: [dpo_iteration/run_dpo.py:22-111](), [dpo_iteration/run_dpo.py:192-305]()

## Model Loading and Setup

The DPO training system loads both policy and reference models with specific configurations for optimal training performance.

```mermaid
graph TB
    A["Model Configuration"] --> B["Policy Model Loading"]
    A --> C["Reference Model Loading"]
    
    B --> D["AutoModelForCausalLM.from_pretrained()"]
    C --> E["AutoModelForCausalLM.from_pretrained()"]
    
    D --> F["model_name_or_path"]
    D --> G["attn_implementation='flash_attention_2'"]
    D --> H["torch_dtype=torch.float16"]
    
    E --> I["ref_model or model_name_or_path"]
    E --> J["torch_dtype=torch.bfloat16"]
    E --> K["attn_implementation='flash_attention_2'"]
    
    F --> L["Policy Model"]
    G --> L
    H --> L
    
    I --> M["Reference Model"]
    J --> M
    K --> M
    
    L --> N["model.config.use_cache = False"]
    L --> O["Tokenizer Setup"]
    M --> O
    
    O --> P["AutoTokenizer.from_pretrained()"]
    P --> Q["Padding Configuration"]
    
    Q --> R["eos_padding=True"]
    Q --> S["Custom PAD token"]
    
    R --> T["tokenizer.pad_token = tokenizer.eos_token"]
    S --> U["tokenizer.add_special_tokens()"]
    S --> V["model.resize_token_embeddings()"]
    
    T --> W["MyDPOTrainer"]
    U --> W
    V --> W
    L --> W
    M --> W
```

The model setup process handles:
- Loading models with optimized attention implementations
- Configuring different data types for policy (float16) and reference (bfloat16) models
- Setting up tokenization with either EOS padding or custom PAD tokens
- Resizing token embeddings when custom tokens are added

Sources: [dpo_iteration/run_dpo.py:198-233]()

## Integration with Iterative Loop

The DPO training component integrates seamlessly with the broader iterative RLHF system, receiving input from reward annotation and producing updated models for the next iteration.

```mermaid
graph TB
    A["Previous Iteration Model"] --> B["Data Generation"]
    B --> C["Reward Annotation"]
    C --> D["DPO Training Input"]
    
    D --> E["run_dpo.py"]
    E --> F["Environment: rlhflow"]
    
    F --> G["Model Loading"]
    F --> H["Data Preparation"]
    F --> I["Training Configuration"]
    
    G --> J["Policy Model"]
    G --> K["Reference Model"]
    H --> L["Training Dataset"]
    I --> M["DPOConfig"]
    
    J --> N["MyDPOTrainer.train()"]
    K --> N
    L --> N
    M --> N
    
    N --> O["Training Loop"]
    O --> P["Loss Computation"]
    P --> Q["Model Updates"]
    
    Q --> R["dpo_trainer.save_model()"]
    R --> S["Updated Model"]
    S --> T["Next Iteration"]
    
    subgraph "File I/O"
        D --> U["JSON Lines Format"]
        U --> V["prompt, responses, rewards"]
        V --> H
        
        R --> W["output_dir"]
        W --> X["final_checkpoint"]
        X --> S
    end
```

The integration points include:
- Input: Reward-annotated data from `get_rewards.py`
- Processing: DPO training with configurable loss functions
- Output: Updated model for next iteration or final use
- Orchestration: Controlled by `run_loop2.sh` script

Sources: [dpo_iteration/run_dpo.py:299-305]()

---

# Page: Configuration Management

# Configuration Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [configs/deepspeed_stage1.json](configs/deepspeed_stage1.json)
- [configs/deepspeed_stage2.json](configs/deepspeed_stage2.json)
- [configs/deepspeed_stage3.json](configs/deepspeed_stage3.json)
- [configs/training.yaml](configs/training.yaml)
- [configs/zero0.yaml](configs/zero0.yaml)
- [configs/zero2.yaml](configs/zero2.yaml)
- [configs/zero3.yaml](configs/zero3.yaml)

</details>



This page covers the configuration management system for the Online RLHF training pipeline. The system uses multiple configuration files to control training parameters, distributed computing settings, and memory optimization strategies. For specific details about DPO training parameters, see [Training Configuration](#6.1). For DeepSpeed optimization settings, see [DeepSpeed Configuration](#6.2). For distributed training setup, see [Distributed Training Configuration](#6.3).

## Configuration File Organization

The configuration system is organized into three main categories: training parameters, memory optimization, and distributed computing. Each category has dedicated configuration files that work together to orchestrate the RLHF training process.

### Configuration File Hierarchy

```mermaid
graph TD
    A["configs/"] --> B["training.yaml"]
    A --> C["deepspeed_stage1.json"]
    A --> D["deepspeed_stage2.json"]
    A --> E["deepspeed_stage3.json"]
    A --> F["zero0.yaml"]
    A --> G["zero2.yaml"]
    A --> H["zero3.yaml"]
    
    B --> I["Main Training Parameters"]
    C --> J["Stage 1 Memory Optimization"]
    D --> K["Stage 2 Memory Optimization"]
    E --> L["Stage 3 Memory Optimization"]
    F --> M["No ZeRO Optimization"]
    G --> N["ZeRO Stage 2 Distributed"]
    H --> O["ZeRO Stage 3 Distributed"]
    
    I --> P["run_dpo.py"]
    J --> P
    K --> P
    L --> P
    M --> P
    N --> P
    O --> P
```

Sources: [configs/training.yaml:1-25](), [configs/deepspeed_stage1.json:1-24](), [configs/deepspeed_stage2.json:1-28](), [configs/deepspeed_stage3.json:1-32](), [configs/zero0.yaml:1-20](), [configs/zero2.yaml:1-21](), [configs/zero3.yaml:1-23]()

## Training Configuration Structure

The `training.yaml` file contains the core parameters for DPO training. It defines model paths, learning parameters, and evaluation settings that control the iterative RLHF process.

### Key Training Parameters

| Parameter | Value | Purpose |
|-----------|-------|---------|
| `model_name_or_path` | `RLHFlow/LLaMA3-SFT` | Base model for training |
| `ref_model` | `RLHFlow/LLaMA3-SFT` | Reference model for DPO loss |
| `choose_type` | `max_min` | Response selection strategy |
| `loss_type` | `sigmoid` | DPO loss function type |
| `learning_rate` | `5.0e-7` | Training learning rate |
| `num_train_epochs` | `2` | Number of training epochs |
| `per_device_train_batch_size` | `1` | Batch size per GPU |
| `gradient_accumulation_steps` | `16` | Gradient accumulation |
| `max_length` | `2048` | Maximum sequence length |
| `max_prompt_length` | `1024` | Maximum prompt length |

Sources: [configs/training.yaml:1-25]()

## Memory Optimization Configuration

The system provides three levels of DeepSpeed memory optimization, each designed for different hardware constraints and memory requirements.

### DeepSpeed Stage Comparison

```mermaid
graph TD
    A["DeepSpeed Configuration"] --> B["Stage 1"]
    A --> C["Stage 2"]
    A --> D["Stage 3"]
    
    B --> E["Parameter Sharding Only"]
    B --> F["overlap_comm: true"]
    B --> G["Basic Memory Savings"]
    
    C --> H["Parameter + Optimizer Sharding"]
    C --> I["offload_optimizer: cpu"]
    C --> J["contiguous_gradients: true"]
    C --> K["Medium Memory Savings"]
    
    D --> L["Full Parameter Sharding"]
    D --> M["stage3_prefetch_bucket_size: auto"]
    D --> N["stage3_gather_16bit_weights_on_model_save: true"]
    D --> O["Maximum Memory Savings"]
    
    E --> P["deepspeed_stage1.json"]
    H --> Q["deepspeed_stage2.json"]
    L --> R["deepspeed_stage3.json"]
```

Sources: [configs/deepspeed_stage1.json:1-24](), [configs/deepspeed_stage2.json:1-28](), [configs/deepspeed_stage3.json:1-32]()

### Stage-Specific Settings

**Stage 1 Configuration**: Basic parameter sharding with communication overlap for modest memory reduction.

**Stage 2 Configuration**: Adds optimizer state offloading to CPU and contiguous gradients for better memory efficiency.

**Stage 3 Configuration**: Full parameter sharding with advanced features including:
- `stage3_prefetch_bucket_size`: Automatic bucket sizing for parameter prefetching
- `stage3_param_persistence_threshold`: Automatic threshold for parameter persistence
- `stage3_gather_16bit_weights_on_model_save`: Enables 16-bit weight gathering during model saving

Sources: [configs/deepspeed_stage1.json:2-5](), [configs/deepspeed_stage2.json:2-8](), [configs/deepspeed_stage3.json:2-12]()

## Distributed Training Configuration

The accelerate configuration files define distributed training settings that work with DeepSpeed optimization stages.

### ZeRO Stage Configuration Matrix

```mermaid
graph TD
    A["Accelerate Configuration"] --> B["zero0.yaml"]
    A --> C["zero2.yaml"]
    A --> D["zero3.yaml"]
    
    B --> E["zero_stage: 0"]
    B --> F["No Parameter Sharding"]
    B --> G["8 Processes"]
    
    C --> H["zero_stage: 2"]
    C --> I["offload_optimizer_device: none"]
    C --> J["offload_param_device: none"]
    
    D --> K["zero_stage: 3"]
    D --> L["zero3_init_flag: true"]
    D --> M["zero3_save_16bit_model: true"]
    
    E --> N["Standard Multi-GPU"]
    H --> O["Parameter + Optimizer Sharding"]
    K --> P["Full Parameter Sharding"]
    
    style B fill:#f9f9f9
    style C fill:#f9f9f9
    style D fill:#f9f9f9
```

Sources: [configs/zero0.yaml:1-20](), [configs/zero2.yaml:1-21](), [configs/zero3.yaml:1-23]()

### Common Distributed Settings

All accelerate configurations share these common settings:

| Setting | Value | Purpose |
|---------|-------|---------|
| `compute_environment` | `LOCAL_MACHINE` | Local machine training |
| `distributed_type` | `DEEPSPEED` | DeepSpeed backend |
| `mixed_precision` | `bf16` | Brain floating point precision |
| `num_machines` | `1` | Single machine setup |
| `num_processes` | `8` | 8 GPU processes |
| `rdzv_backend` | `static` | Static rendezvous backend |

Sources: [configs/zero0.yaml:1-20](), [configs/zero2.yaml:1-21](), [configs/zero3.yaml:1-23]()

## Configuration Selection and Usage

The configuration files are selected based on hardware constraints and memory requirements during training execution.

### Configuration Usage Pattern

```mermaid
graph TD
    A["run_dpo.py"] --> B["Load training.yaml"]
    B --> C["Select ZeRO Stage"]
    C --> D["zero0.yaml"]
    C --> E["zero2.yaml"]
    C --> F["zero3.yaml"]
    
    D --> G["Load deepspeed_stage1.json"]
    E --> H["Load deepspeed_stage2.json"]
    F --> I["Load deepspeed_stage3.json"]
    
    G --> J["Initialize Training"]
    H --> J
    I --> J
    
    J --> K["accelerate launch"]
    K --> L["DPO Training Process"]
    
    style A fill:#f9f9f9
    style B fill:#e8f5e8
    style C fill:#fff3e0
    style J fill:#f3e5f5
```

Sources: [configs/training.yaml:1-25](), [configs/zero0.yaml:1-20](), [configs/zero2.yaml:1-21](), [configs/zero3.yaml:1-23](), [configs/deepspeed_stage1.json:1-24](), [configs/deepspeed_stage2.json:1-28](), [configs/deepspeed_stage3.json:1-32]()

---

# Page: Training Configuration

# Training Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [configs/training.yaml](configs/training.yaml)

</details>



## Purpose and Scope

This document covers the DPO (Direct Preference Optimization) training configuration parameters used in the iterative RLHF loop. The training configuration defines hyperparameters, model paths, data sources, and optimization settings for the preference learning phase of the system.

For information about DeepSpeed optimization configurations, see [DeepSpeed Configuration](#6.2). For distributed training setup, see [Distributed Training Configuration](#6.3). For the overall DPO training process, see [DPO Training](#5.5).

## Configuration File Overview

The primary training configuration is defined in `configs/training.yaml`, which contains all parameters needed for DPO training within the iterative RLHF loop. This configuration file is consumed by the `run_dpo.py` script during each training iteration.

```mermaid
graph TB
    subgraph "training.yaml Configuration"
        A[choose_type] --> B["max_min preference selection"]
        C[train_dir] --> D["./data/data_with_rewards.jsonl"]
        E[model_name_or_path] --> F["RLHFlow/LLaMA3-SFT"]
        G[ref_model] --> H["RLHFlow/LLaMA3-SFT"]
        I[loss_type] --> J["sigmoid loss function"]
        K[learning_rate] --> L["5.0e-7"]
        M[num_train_epochs] --> N["2"]
        O[max_length] --> P["2048 tokens"]
    end
    
    subgraph "DPO Training Process"
        Q["run_dpo.py"] --> R["MyDPOTrainer"]
        R --> S["Loss Calculation"]
        R --> T["Model Updates"]
        R --> U["Evaluation"]
    end
    
    A --> Q
    C --> Q
    E --> Q
    G --> Q
    I --> S
    K --> T
    M --> T
    O --> R
```

**Sources:** [configs/training.yaml:1-25]()

## Training Parameters

The training configuration is organized into several key parameter groups:

### Data Configuration

| Parameter | Value | Description |
|-----------|-------|-------------|
| `choose_type` | `max_min` | Preference selection strategy for chosen/rejected pairs |
| `train_dir` | `./data/data_with_rewards.jsonl` | Path to training data with reward annotations |
| `eval_dir` | `./data/data_with_rewards.jsonl` | Path to evaluation data (same as training) |
| `output_dir` | `./pipeline_test` | Directory for saving model checkpoints and outputs |

### Model Configuration

| Parameter | Value | Description |
|-----------|-------|-------------|
| `model_name_or_path` | `RLHFlow/LLaMA3-SFT` | Base model for DPO training |
| `ref_model` | `RLHFlow/LLaMA3-SFT` | Reference model for DPO loss calculation |

### Training Hyperparameters

| Parameter | Value | Description |
|-----------|-------|-------------|
| `per_device_train_batch_size` | `1` | Batch size per GPU during training |
| `per_device_eval_batch_size` | `1` | Batch size per GPU during evaluation |
| `gradient_accumulation_steps` | `16` | Steps to accumulate gradients before update |
| `learning_rate` | `5.0e-7` | Learning rate for optimization |
| `num_train_epochs` | `2` | Number of training epochs |
| `lr_scheduler_type` | `cosine` | Learning rate scheduler type |

**Sources:** [configs/training.yaml:1-25]()

## Optimization and Memory Settings

The configuration includes several optimization parameters for efficient training:

```mermaid
graph LR
    subgraph "Memory Optimization"
        A["bf16: true"] --> B["Mixed Precision Training"]
        C["gradient_checkpointing: true"] --> D["Reduced Memory Usage"]
        E["gradient_accumulation_steps: 16"] --> F["Effective Batch Size = 16"]
    end
    
    subgraph "Training Control"
        G["do_train: true"] --> H["Enable Training"]
        I["do_eval: true"] --> J["Enable Evaluation"]
        K["eval_strategy: steps"] --> L["Step-based Evaluation"]
        M["eval_steps: 888888"] --> N["Evaluation Frequency"]
    end
    
    subgraph "Monitoring"
        O["report_to: wandb"] --> P["Weights & Biases Logging"]
        Q["logging_steps: 2"] --> R["Log Every 2 Steps"]
    end
    
    B --> H
    D --> H
    F --> H
    J --> L
    P --> R
```

**Sources:** [configs/training.yaml:7-25]()

## Loss Function and Sequence Configuration

The DPO training uses specific loss function and sequence length parameters:

### Loss Configuration
- `loss_type`: `sigmoid` - Uses sigmoid loss for preference learning
- `label_smoothing`: `0.1` - Applies label smoothing to reduce overfitting

### Sequence Length Configuration
- `max_length`: `2048` - Maximum total sequence length (prompt + response)
- `max_prompt_length`: `1024` - Maximum prompt length, leaving 1024 tokens for response

```mermaid
graph TB
    subgraph "Sequence Processing"
        A["Input Prompt"] --> B["max_prompt_length: 1024"]
        C["Generated Response"] --> D["Remaining tokens: 1024"]
        B --> E["Combined Sequence"]
        D --> E
        E --> F["max_length: 2048"]
    end
    
    subgraph "Loss Calculation"
        G["Chosen Response"] --> H["sigmoid loss"]
        I["Rejected Response"] --> H
        J["label_smoothing: 0.1"] --> H
        H --> K["DPO Loss"]
    end
    
    F --> G
    F --> I
```

**Sources:** [configs/training.yaml:11-24]()

## Integration with Iterative RLHF

The training configuration integrates with the broader iterative RLHF system through the orchestration scripts:

```mermaid
graph TD
    subgraph "Iteration Loop"
        A["run_loop2.sh"] --> B["Data Generation"]
        B --> C["Reward Annotation"]
        C --> D["training.yaml Config"]
        D --> E["run_dpo.py"]
        E --> F["Updated Model"]
        F --> G["Next Iteration"]
        G --> A
    end
    
    subgraph "Config Parameters Flow"
        H["model_name_or_path"] --> I["Current iteration model"]
        J["train_dir"] --> K["data_with_rewards.jsonl"]
        L["output_dir"] --> M["Checkpoint storage"]
        N["num_train_epochs: 2"] --> O["Training duration"]
    end
    
    I --> E
    K --> E
    M --> F
    O --> E
```

**Sources:** [configs/training.yaml:1-25]()

The configuration ensures that each iteration of the RLHF loop uses consistent training parameters while adapting to the updated model and newly generated preference data. The relatively low learning rate (`5.0e-7`) and short training duration (`2` epochs) are designed to make incremental improvements without overfitting to the current iteration's data.

---

# Page: DeepSpeed Configuration

# DeepSpeed Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [configs/deepspeed_stage1.json](configs/deepspeed_stage1.json)
- [configs/deepspeed_stage2.json](configs/deepspeed_stage2.json)
- [configs/deepspeed_stage3.json](configs/deepspeed_stage3.json)

</details>



This document covers the DeepSpeed configuration files used to optimize memory usage and training performance in the Online RLHF system. DeepSpeed configurations are primarily used during the DPO training phase to enable efficient distributed training of large language models.

For information about other training configurations, see [Training Configuration](#6.1). For distributed training setup with accelerate, see [Distributed Training Configuration](#6.3).

## Overview

DeepSpeed is a deep learning optimization library that enables efficient training of large models through memory optimization techniques. The Online RLHF system provides three pre-configured DeepSpeed profiles corresponding to different ZeRO optimization stages, each offering different trade-offs between memory efficiency and training speed.

The system uses these configurations during the DPO training phase, which is orchestrated by `run_dpo.py` and utilizes the `accelerate` library for distributed training coordination.

### DeepSpeed Integration in Training Pipeline

```mermaid
graph TD
    A["run_dpo.py"] --> B["accelerate launch"]
    B --> C["DeepSpeed Configuration Selection"]
    C --> D["deepspeed_stage1.json<br/>Basic Optimization"]
    C --> E["deepspeed_stage2.json<br/>CPU Offloading"]
    C --> F["deepspeed_stage3.json<br/>Full Parameter Sharding"]
    
    D --> G["MyDPOTrainer"]
    E --> G
    F --> G
    
    G --> H["Distributed Training"]
    H --> I["Model Updates"]
    
    subgraph "Memory Optimization Levels"
        J["Stage 1: Gradient Sharding"]
        K["Stage 2: + Optimizer Offloading"]
        L["Stage 3: + Parameter Sharding"]
    end
    
    D --> J
    E --> K
    F --> L
```

Sources: [configs/deepspeed_stage1.json:1-24](), [configs/deepspeed_stage2.json:1-28](), [configs/deepspeed_stage3.json:1-32]()

## Configuration Stages Comparison

The three DeepSpeed configuration stages provide progressively more aggressive memory optimization:

| Feature | Stage 1 | Stage 2 | Stage 3 |
|---------|---------|---------|---------|
| **ZeRO Stage** | 1 | 2 | 3 |
| **Gradient Sharding** | ✓ | ✓ | ✓ |
| **Optimizer Offloading** | ✗ | ✓ (CPU) | ✓ (CPU) |
| **Parameter Sharding** | ✗ | ✗ | ✓ |
| **Memory Efficiency** | Low | Medium | High |
| **Training Speed** | Fast | Medium | Slower |
| **Communication Overhead** | Low | Medium | High |

### Memory Optimization Strategy

```mermaid
graph LR
    subgraph "Stage 1"
        A1["Model Parameters<br/>GPU Memory"]
        A2["Optimizer States<br/>GPU Memory"]
        A3["Gradients<br/>Sharded across GPUs"]
    end
    
    subgraph "Stage 2"
        B1["Model Parameters<br/>GPU Memory"]
        B2["Optimizer States<br/>CPU Memory"]
        B3["Gradients<br/>Sharded across GPUs"]
    end
    
    subgraph "Stage 3"
        C1["Model Parameters<br/>Sharded across GPUs"]
        C2["Optimizer States<br/>CPU Memory"]
        C3["Gradients<br/>Sharded across GPUs"]
    end
    
    A1 --> B1
    A2 --> B2
    A3 --> B3
    B1 --> C1
    B2 --> C2
    B3 --> C3
```

Sources: [configs/deepspeed_stage1.json:2-5](), [configs/deepspeed_stage2.json:2-9](), [configs/deepspeed_stage3.json:2-13]()

## Stage 1 Configuration

Stage 1 provides basic ZeRO optimization with gradient sharding across GPUs. This configuration offers the fastest training speed with minimal memory optimization.

### Key Settings

```json
{
  "zero_optimization": {
    "stage": 1,
    "overlap_comm": true
  }
}
```

**Core Features:**
- **Gradient Sharding**: Gradients are partitioned across GPUs to reduce memory footprint
- **Communication Overlap**: Computation and communication are overlapped for better performance
- **Auto Configuration**: Batch sizes and gradient settings are automatically determined

### Precision Settings

The configuration supports both bf16 and fp16 mixed precision training:

- **bf16**: Automatically enabled based on hardware support
- **fp16**: Comprehensive configuration with loss scaling and hysteresis for stability

Sources: [configs/deepspeed_stage1.json:1-24]()

## Stage 2 Configuration

Stage 2 extends Stage 1 with optimizer state offloading to CPU memory, providing better memory efficiency for larger models.

### Key Settings

```json
{
  "zero_optimization": {
    "stage": 2,
    "offload_optimizer": {
      "device": "cpu"
    },
    "contiguous_gradients": true,
    "overlap_comm": true
  }
}
```

**Additional Features:**
- **CPU Offloading**: Optimizer states are stored in CPU memory
- **Contiguous Gradients**: Gradients are stored contiguously for better memory efficiency
- **Maintained Performance**: Communication overlap prevents significant slowdown

### Trade-offs

Stage 2 provides a balanced approach between memory efficiency and training speed, making it suitable for most training scenarios where GPU memory is limited but training speed is important.

Sources: [configs/deepspeed_stage2.json:1-28]()

## Stage 3 Configuration

Stage 3 provides the most aggressive memory optimization by sharding model parameters across GPUs in addition to gradient and optimizer state management.

### Key Settings

```json
{
  "zero_optimization": {
    "stage": 3,
    "overlap_comm": true,
    "contiguous_gradients": true,
    "sub_group_size": 0,
    "reduce_bucket_size": "auto",
    "stage3_prefetch_bucket_size": "auto",
    "stage3_param_persistence_threshold": "auto",
    "stage3_max_live_parameters": 0,
    "stage3_max_reuse_distance": 0,
    "stage3_gather_16bit_weights_on_model_save": true
  }
}
```

**Advanced Features:**
- **Parameter Sharding**: Model parameters are distributed across GPUs
- **Prefetch Optimization**: Parameters are prefetched to minimize communication latency
- **Memory Persistence**: Advanced parameter persistence and reuse strategies
- **16-bit Weight Gathering**: Optimized model saving with 16-bit precision

### Stage 3 Specific Parameters

| Parameter | Purpose | Value |
|-----------|---------|-------|
| `stage3_prefetch_bucket_size` | Controls parameter prefetching | `"auto"` |
| `stage3_param_persistence_threshold` | Parameter persistence threshold | `"auto"` |
| `stage3_max_live_parameters` | Maximum live parameters | `0` (unlimited) |
| `stage3_max_reuse_distance` | Parameter reuse distance | `0` (unlimited) |
| `stage3_gather_16bit_weights_on_model_save` | 16-bit weight gathering | `true` |

Sources: [configs/deepspeed_stage3.json:1-32]()

## Common Configuration Elements

All three stages share several common configuration elements that are standardized across the system:

### Automatic Configuration

```json
{
  "gradient_accumulation_steps": "auto",
  "gradient_clipping": "auto",
  "train_batch_size": "auto",
  "train_micro_batch_size_per_gpu": "auto"
}
```

These automatic settings allow the training system to dynamically adjust parameters based on:
- Available GPU memory
- Model size
- Training configuration specified in `training.yaml`

### Mixed Precision Support

All configurations support both bf16 and fp16 mixed precision:

```json
{
  "bf16": {
    "enabled": "auto"
  },
  "fp16": {
    "enabled": "auto",
    "auto_cast": false,
    "loss_scale": 0,
    "initial_scale_power": 32,
    "loss_scale_window": 1000,
    "hysteresis": 2,
    "min_loss_scale": 1
  }
}
```

**Loss Scaling Parameters:**
- `initial_scale_power`: Starting power for loss scaling (2^32)
- `loss_scale_window`: Window size for loss scale updates
- `hysteresis`: Prevents frequent scale changes
- `min_loss_scale`: Minimum allowable loss scale

### Debugging and Monitoring

```json
{
  "wall_clock_breakdown": false
}
```

The `wall_clock_breakdown` setting can be enabled for detailed performance profiling during development.

Sources: [configs/deepspeed_stage1.json:18-23](), [configs/deepspeed_stage2.json:22-27](), [configs/deepspeed_stage3.json:26-31]()

## Usage in Training Pipeline

The DeepSpeed configurations are integrated into the training pipeline through the `accelerate` framework. The specific configuration is selected based on available resources and training requirements.

### Configuration Selection Process

```mermaid
graph TD
    A["Training Launch"] --> B["Resource Assessment"]
    B --> C["GPU Memory Available?"]
    C -->|High| D["deepspeed_stage1.json<br/>Fastest Training"]
    C -->|Medium| E["deepspeed_stage2.json<br/>Balanced Approach"]
    C -->|Low| F["deepspeed_stage3.json<br/>Maximum Memory Efficiency"]
    
    D --> G["accelerate launch<br/>run_dpo.py"]
    E --> G
    F --> G
    
    G --> H["MyDPOTrainer<br/>Initialization"]
    H --> I["DeepSpeed Engine<br/>Creation"]
    I --> J["Distributed Training<br/>Execution"]
    
    subgraph "Performance Characteristics"
        K["Stage 1: ~2x Memory Savings"]
        L["Stage 2: ~4x Memory Savings"]
        M["Stage 3: ~8x Memory Savings"]
    end
    
    D --> K
    E --> L
    F --> M
```

The configuration files are referenced by the training scripts and automatically loaded by the DeepSpeed engine during training initialization.

Sources: [configs/deepspeed_stage1.json:1-24](), [configs/deepspeed_stage2.json:1-28](), [configs/deepspeed_stage3.json:1-32]()

---

# Page: Distributed Training Configuration

# Distributed Training Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [configs/zero0.yaml](configs/zero0.yaml)
- [configs/zero2.yaml](configs/zero2.yaml)
- [configs/zero3.yaml](configs/zero3.yaml)

</details>



## Purpose and Scope

This document covers the distributed training configuration files used by the Online RLHF system for parallel training across multiple GPUs. These configurations control how the `accelerate` library orchestrates distributed training during the DPO training phase. For general training hyperparameters, see [Training Configuration](#6.1). For DeepSpeed-specific optimization settings, see [DeepSpeed Configuration](#6.2).

The system provides three pre-configured distributed training setups corresponding to different DeepSpeed ZeRO stages, each optimized for different memory and performance trade-offs.

## Configuration Architecture

The distributed training system uses `accelerate` configurations that specify DeepSpeed ZeRO optimization stages. Each configuration targets different memory constraints and training scenarios.

### ZeRO Stage Configuration Overview

```mermaid
graph TD
    A["accelerate launch"] --> B["Configuration Selection"]
    B --> C["zero0.yaml<br/>ZeRO Stage 0"]
    B --> D["zero2.yaml<br/>ZeRO Stage 2"] 
    B --> E["zero3.yaml<br/>ZeRO Stage 3"]
    
    C --> F["No Parameter Sharding<br/>Full Model Replication"]
    D --> G["Optimizer State Sharding<br/>Gradient Sharding"]
    E --> H["Full Parameter Sharding<br/>Maximum Memory Efficiency"]
    
    F --> I["run_dpo.py<br/>DPO Training"]
    G --> I
    H --> I
    
    I --> J["8 GPU Distributed Training<br/>num_processes: 8"]
```

**Sources:** [configs/zero0.yaml:1-20](), [configs/zero2.yaml:1-21](), [configs/zero3.yaml:1-23]()

### Training Environment Integration

```mermaid
graph LR
    A["run_loop2.sh"] --> B["conda activate rlhflow"]
    B --> C["accelerate launch"]
    C --> D["--config_file configs/zero2.yaml"]
    D --> E["run_dpo.py"]
    E --> F["MyDPOTrainer"]
    F --> G["8 GPU Parallel Training"]
    
    H["Training Memory Requirements"] --> I["ZeRO Stage Selection"]
    I --> D
```

**Sources:** [configs/zero0.yaml:1-20](), [configs/zero2.yaml:1-21](), [configs/zero3.yaml:1-23]()

## ZeRO Stage 0 Configuration

The `zero0.yaml` configuration provides the baseline distributed training setup without parameter sharding. This configuration replicates the full model across all GPUs and is suitable for smaller models or when memory is not a primary constraint.

### Key Parameters

| Parameter | Value | Description |
|-----------|-------|-------------|
| `zero_stage` | 0 | No parameter sharding |
| `num_processes` | 8 | 8 GPU parallel training |
| `distributed_type` | DEEPSPEED | Uses DeepSpeed backend |
| `mixed_precision` | bf16 | Brain floating point 16-bit |
| `gradient_accumulation_steps` | 1 | No gradient accumulation |

### Configuration Structure

```yaml
compute_environment: LOCAL_MACHINE
distributed_type: DEEPSPEED
deepspeed_config:
  zero_stage: 0
  gradient_accumulation_steps: 1
  zero3_init_flag: false
num_processes: 8
mixed_precision: bf16
```

**Sources:** [configs/zero0.yaml:1-20]()

## ZeRO Stage 2 Configuration

The `zero2.yaml` configuration implements optimizer state and gradient sharding while keeping model parameters replicated across GPUs. This provides a balance between memory efficiency and communication overhead.

### Memory Optimization Features

| Feature | Setting | Impact |
|---------|---------|--------|
| `zero_stage` | 2 | Optimizer state sharding |
| `offload_optimizer_device` | none | Keep optimizer states on GPU |
| `offload_param_device` | none | Keep parameters on GPU |
| `zero3_init_flag` | false | Standard initialization |

### Configuration Details

The Stage 2 configuration reduces memory usage by sharding optimizer states and gradients across the 8 GPUs while maintaining full model parameter replication for efficient forward passes.

**Sources:** [configs/zero2.yaml:1-21]()

## ZeRO Stage 3 Configuration

The `zero3.yaml` configuration provides maximum memory efficiency by sharding model parameters, optimizer states, and gradients across all GPUs. This enables training of larger models that wouldn't fit in GPU memory otherwise.

### Advanced Memory Management

```mermaid
graph TD
    A["ZeRO Stage 3 Features"] --> B["zero3_init_flag: true"]
    A --> C["zero3_save_16bit_model: true"]
    A --> D["deepspeed_multinode_launcher: standard"]
    
    B --> E["Deferred Parameter Initialization<br/>Reduces Memory Peaks"]
    C --> F["Save Models in 16-bit Format<br/>Reduces Storage Requirements"]
    D --> G["Multi-node Training Support<br/>Scalable Across Machines"]
    
    E --> H["Parameter Sharding<br/>Across 8 GPUs"]
    F --> H
    G --> H
```

### Memory Offloading Options

| Parameter | Default | Alternative | Use Case |
|-----------|---------|-------------|----------|
| `offload_optimizer_device` | none | cpu | CPU offloading for very large models |
| `offload_param_device` | none | cpu | Parameter offloading for extreme memory constraints |
| `zero3_save_16bit_model` | true | false | Trade storage for precision |

**Sources:** [configs/zero3.yaml:1-23]()

## Common Configuration Parameters

All three configurations share a common set of distributed training parameters that define the execution environment and hardware setup.

### Execution Environment

```yaml
compute_environment: LOCAL_MACHINE
machine_rank: 0
num_machines: 1
num_processes: 8
same_network: true
rdzv_backend: static
```

### Hardware and Precision Settings

| Parameter | Value | Purpose |
|-----------|-------|---------|
| `mixed_precision` | bf16 | Brain float 16-bit for memory efficiency |
| `downcast_bf16` | 'no' | Prevent automatic downcasting |
| `use_cpu` | false | Force GPU usage |
| `main_training_function` | main | Entry point for training script |

### Unused TPU Configuration

All configurations include disabled TPU settings, indicating the system is designed for GPU-only training:

```yaml
tpu_env: []
tpu_use_cluster: false
tpu_use_sudo: false
```

**Sources:** [configs/zero0.yaml:1-20](), [configs/zero2.yaml:1-21](), [configs/zero3.yaml:1-23]()

## Configuration Selection Guidelines

The choice of ZeRO stage depends on model size, available GPU memory, and training performance requirements:

- **ZeRO Stage 0**: Use for smaller models (< 7B parameters) where memory is not constrained
- **ZeRO Stage 2**: Recommended for medium models (7B-13B parameters) as the default balance
- **ZeRO Stage 3**: Required for large models (> 13B parameters) or when GPU memory is limited

The system defaults to Stage 2 configuration in the main training loop, as evidenced by the orchestration scripts using `zero2.yaml` as the standard configuration.

**Sources:** [configs/zero0.yaml:1-20](), [configs/zero2.yaml:1-21](), [configs/zero3.yaml:1-23]()

---

# Page: Evaluation and Results

# Evaluation and Results

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [eval_result.png](eval_result.png)

</details>



This page describes the evaluation framework used in the Online RLHF system and how to interpret training results. The evaluation process is tightly integrated with the iterative training loop, providing continuous feedback on model performance through reward-based scoring and training metrics.

For information about the iterative training process itself, see [Iterative RLHF Process](#5). For configuration of training parameters, see [Configuration Management](#6).

## Evaluation Framework Overview

The Online RLHF system employs a multi-faceted evaluation approach that operates at different stages of the iterative training process. The evaluation framework consists of three primary components:

1. **Reward-based evaluation** using multiple reward models during data annotation
2. **Training metrics** collected during DPO optimization
3. **Cross-iteration performance tracking** to measure improvement over time

```mermaid
graph TB
    subgraph "Evaluation Pipeline"
        A["`Model Iteration i`"] --> B["`Response Generation
        gen_hf2.py`"]
        B --> C["`Reward Annotation
        get_rewards.py`"]
        C --> D["`Preference Scoring
        Multiple Reward Models`"]
        D --> E["`DPO Training
        run_dpo.py`"]
        E --> F["`Training Metrics
        Loss, Accuracy`"]
        F --> G["`Model Iteration i+1`"]
        
        H["`Weights & Biases
        Experiment Tracking`"] --> F
        I["`Performance Comparison
        Cross-iteration Analysis`"] --> G
    end
    
    subgraph "Reward Models"
        J["`sfairXC/FsfairX-LLaMA3-RM-v0.1`"]
        K["`RLHFlow/pair-preference-model-LLaMA3-8B`"]
        L["`RLHFlow/ArmoRM-Llama3-8B-v0.1`"]
    end
    
    J --> D
    K --> D
    L --> D
    
    style C fill:#e3f2fd
    style F fill:#f3e5f5
    style I fill:#e8f5e8
```

Sources: Architecture diagrams, system overview

## Reward-Based Evaluation System

The core evaluation mechanism relies on reward models to score generated responses and create preference pairs for training. The reward annotation process operates through the `get_rewards.py` script, which applies multiple reward models to evaluate response quality.

### Reward Model Configuration

The system supports multiple reward models that can be configured and used simultaneously:

| Reward Model | Purpose | Repository |
|--------------|---------|------------|
| `sfairXC/FsfairX-LLaMA3-RM-v0.1` | General preference modeling | Hugging Face Hub |
| `RLHFlow/pair-preference-model-LLaMA3-8B` | Pair-wise preference scoring | Hugging Face Hub |
| `RLHFlow/ArmoRM-Llama3-8B-v0.1` | Armored reward modeling | Hugging Face Hub |

### Reward Scoring Process

The reward annotation creates preference pairs by comparing multiple responses (K=4 by default) for each prompt and selecting the highest-scoring response as "chosen" and lower-scoring responses as "rejected":

```mermaid
graph LR
    subgraph "Reward Scoring Workflow"
        A["`Prompt`"] --> B["`K=4 Responses
        Generated in Parallel`"]
        B --> C["`Reward Model
        Score Calculation`"]
        C --> D["`Response Ranking
        by Score`"]
        D --> E["`Preference Pair
        chosen/rejected`"]
        E --> F["`Training Dataset
        for DPO`"]
    end
    
    subgraph "Scoring Details"
        G["`Individual Scores
        per Response`"]
        H["`Ranking Algorithm
        Score Comparison`"]
        I["`Preference Margin
        Score Difference`"]
    end
    
    C --> G
    G --> H
    H --> I
    I --> D
    
    style C fill:#e3f2fd
    style E fill:#f3e5f5
```

Sources: `get_rewards.py`, reward annotation pipeline

## Training Metrics and Performance Tracking

During DPO training, the system collects comprehensive metrics to evaluate model performance and training progress. The training process uses the `MyDPOTrainer` class which implements custom loss functions and logging.

### Key Training Metrics

The DPO training process tracks several critical metrics:

- **DPO Loss**: Primary training objective measuring preference alignment
- **Reward Accuracy**: Percentage of correctly ranked preference pairs
- **Policy KL Divergence**: Measure of policy drift from reference model
- **Response Length Statistics**: Distribution of generated response lengths
- **Training Step Metrics**: Per-batch loss and gradient information

### Experiment Tracking Integration

The system integrates with Weights & Biases for comprehensive experiment tracking:

```mermaid
graph TD
    subgraph "Metrics Collection"
        A["`DPO Training
        run_dpo.py`"] --> B["`Training Loss
        Per Step`"]
        A --> C["`Reward Accuracy
        Validation Set`"]
        A --> D["`KL Divergence
        Policy vs Reference`"]
        A --> E["`Response Statistics
        Length, Quality`"]
    end
    
    subgraph "Logging Systems"
        F["`Local Logging
        Console Output`"]
        G["`Weights & Biases
        Remote Tracking`"]
        H["`Model Checkpoints
        Periodic Saves`"]
    end
    
    B --> F
    B --> G
    C --> F
    C --> G
    D --> G
    E --> G
    
    A --> H
    
    style G fill:#e3f2fd
    style H fill:#f3e5f5
```

Sources: `run_dpo.py`, DPO training implementation

## Iterative Performance Analysis

The iterative nature of the Online RLHF system requires tracking performance improvements across multiple training iterations. The orchestration script `run_loop2.sh` manages this process and enables comparison between iterations.

### Cross-Iteration Comparison

Performance is evaluated by comparing metrics across iterations:

| Iteration | Model Path | Reward Score | Training Loss | Improvement |
|-----------|------------|--------------|---------------|-------------|
| 0 | `RLHFlow/LLaMA3-SFT` | Baseline | N/A | N/A |
| 1 | `LLaMA3_iter1` | Score₁ | Loss₁ | Δ₁ |
| 2 | `LLaMA3_iter2` | Score₂ | Loss₂ | Δ₂ |
| 3 | `LLaMA3_iter3` | Score₃ | Loss₃ | Δ₃ |

### Performance Convergence Analysis

The system tracks convergence patterns to determine optimal stopping points:

```mermaid
graph LR
    subgraph "Convergence Tracking"
        A["`Iteration 0
        Baseline Model`"] --> B["`Reward Score
        Baseline`"]
        C["`Iteration 1
        First Update`"] --> D["`Reward Score
        Improvement Δ₁`"]
        E["`Iteration 2
        Second Update`"] --> F["`Reward Score
        Improvement Δ₂`"]
        G["`Iteration 3
        Final Update`"] --> H["`Reward Score
        Improvement Δ₃`"]
    end
    
    subgraph "Convergence Metrics"
        I["`Improvement Rate
        Δᵢ/Δᵢ₋₁`"]
        J["`Saturation Point
        Minimal Improvement`"]
        K["`Optimal Stopping
        Cost vs Benefit`"]
    end
    
    B --> I
    D --> I
    F --> I
    H --> I
    
    I --> J
    J --> K
    
    style I fill:#e3f2fd
    style K fill:#e8f5e8
```

Sources: `run_loop2.sh`, iterative training orchestration

## Data Quality and Generation Metrics

The system evaluates the quality of generated training data through various metrics collected during the generation and annotation phases.

### Generation Quality Metrics

The `gen_hf2.py` script collects metrics about the response generation process:

- **Response Diversity**: Measure of variation in generated responses
- **Generation Speed**: Tokens per second for throughput analysis
- **Memory Usage**: GPU memory consumption during generation
- **Success Rate**: Percentage of successful generations vs failures

### Data Annotation Quality

The `merge_data.py` script provides metrics about the consolidated dataset:

- **Dataset Size**: Total number of preference pairs created
- **Score Distribution**: Histogram of reward scores across responses
- **Preference Margin**: Distribution of score differences between chosen/rejected pairs
- **Data Balance**: Ratio of positive to negative examples

```mermaid
graph TD
    subgraph "Data Quality Pipeline"
        A["`Parallel Generation
        8 GPUs`"] --> B["`Individual Files
        GPU-specific Output`"]
        B --> C["`merge_data.py
        Consolidation`"]
        C --> D["`Quality Metrics
        Size, Distribution`"]
        D --> E["`Annotation Quality
        Reward Score Analysis`"]
        E --> F["`Training Dataset
        Quality Assessment`"]
    end
    
    subgraph "Quality Indicators"
        G["`Response Diversity
        Uniqueness Score`"]
        H["`Score Reliability
        Inter-model Agreement`"]
        I["`Preference Strength
        Score Separation`"]
    end
    
    D --> G
    E --> H
    E --> I
    
    style D fill:#e3f2fd
    style F fill:#e8f5e8
```

Sources: `gen_hf2.py`, `merge_data.py`, data processing pipeline

## Results Interpretation Guidelines

Understanding the evaluation results requires interpreting multiple metrics in the context of the iterative training process.

### Success Indicators

Positive training outcomes are indicated by:

1. **Increasing Reward Scores**: Consistent improvement in average reward scores across iterations
2. **Stable Training Loss**: Decreasing DPO loss without excessive volatility
3. **Maintained KL Divergence**: Policy changes within acceptable bounds
4. **Improved Preference Accuracy**: Higher percentage of correctly ranked pairs

### Warning Signs

Potential issues are indicated by:

1. **Score Plateau**: Reward scores failing to improve between iterations
2. **Loss Instability**: High variance in training loss or divergence
3. **Excessive KL Divergence**: Policy drifting too far from reference model
4. **Data Quality Degradation**: Reduced diversity or preference margins

### Optimization Recommendations

Based on evaluation results, consider these optimization strategies:

| Issue | Symptom | Recommendation |
|-------|---------|----------------|
| Score Plateau | Minimal reward improvement | Increase learning rate or change reward model |
| Loss Instability | High variance in training loss | Reduce learning rate or adjust batch size |
| KL Divergence | Policy drift > threshold | Increase KL penalty coefficient |
| Data Quality | Low preference margins | Adjust generation parameters or reward models |

Sources: Training configuration, DPO implementation, evaluation framework