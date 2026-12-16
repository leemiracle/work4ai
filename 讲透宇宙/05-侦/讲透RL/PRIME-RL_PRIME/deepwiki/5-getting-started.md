<!-- source: DeepWiki mcp.deepwiki.com · repo PRIME-RL/PRIME · page 5 Getting Started · fetched 2026-11-13 -->

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [data_preprocessing/sft_prompt.py](data_preprocessing/sft_prompt.py)
- [figures/performance.png](figures/performance.png)
- [training/examples/run_prime_main.sh](training/examples/run_prime_main.sh)
- [training/setup.py](training/setup.py)
- [training/verl/trainer/ppo/core_algos.py](training/verl/trainer/ppo/core_algos.py)

</details>



This page provides a guide for setting up the PRIME (Process Reinforcement through IMplicit REwards) repository and running your first training job. It covers installation, repository structure, and essential configurations to start using PRIME for reinforcement learning with process rewards.

For detailed information about core concepts like process rewards and implicit PRM, see [Core Concepts](#1.1). For an in-depth explanation of the training pipeline, see [Training Pipeline](#2.1).

## Prerequisites

Before working with PRIME, ensure you have the following:

- Python 3.8+
- PyTorch 2.0+
- CUDA-compatible GPU(s)
- At least 40GB of GPU memory for standard configurations

## Repository Structure

PRIME is organized into the following main directories:

```
PRIME/
├── training/               # Core training implementation and scripts
├── data_preprocessing/     # Data preparation pipeline for training
├── eval/                   # Evaluation scripts to benchmark models
```

For Implicit PRM training and evaluation, an external repository is used. See the ImplicitPRM repository linked in the README.

Sources: [README.md:39-45]()

## Installation

### 1. Clone the repository

```bash
git clone https://github.com/PRIME-RL/PRIME.git
cd PRIME
```

### 2. Install training system

```bash
cd training
pip install -e .
```

This installs the `verl` (Volcano Engine Reinforcement Learning for LLM) package, which is the core framework used for PRIME training.

### 3. Install additional dependencies for evaluation (optional)

```bash
cd ../eval
pip install -r requirements.txt
```

Sources: [training/setup.py:37-54]()

## PRIME Training Pipeline Overview

The following diagram illustrates the key components of the PRIME training system:

```mermaid
flowchart TD
    A["run_prime_main.sh"] -->|"configures"| B["main_ppo.py"]
    B -->|"initializes"| C["RayPRIMETrainer"]
    
    C --> D["Data Flow"]
    
    subgraph "Data Flow"
        E["Dataset Loading"] -->|"filtered prompts"| F["Actor Rollout"]
        F -->|"trajectories"| G["Reward Calculation"]
        G -->|"rewards"| H["Advantage Estimation"]
        H -->|"advantages"| I["Policy Update"]
        G -->|"ground truth"| J["Implicit PRM Update"]
    end
```

Sources: [README.md:60-83](), [training/examples/run_prime_main.sh:1-68]()

## Running Your First PRIME Training

### 1. Prepare your environment

Set the required environment variables:

```bash
export WANDB_API_KEY='YOUR_WANDB_API_KEY'  # For logging experiments
export NCCL_DEBUG=WARN
export VLLM_ATTENTION_BACKEND=XFORMERS
export PYTORCH_CUDA_ALLOC_CONF=expandable_segments:True
export TOKENIZERS_PARALLELISM=true
```

### 2. Modify the example script

Edit the `training/examples/run_prime_main.sh` script with your specific configuration:

```bash
PROJECT_NAME='PRIME'
EXPERIMENT_NAME='your-experiment-name'
DATA_PATH=path/to/your/data  # Path to preprocessed data
SFT_MODEL_PATH=path/to/model  # Path to pre-trained SFT model
CKPT_PATH=path/to/save/dir    # Where to save checkpoints
```

### 3. Run the training script

```bash
cd training/examples
bash run_prime_main.sh
```

This script configures and launches the main PPO training process through the `verl` framework.

Sources: [training/examples/run_prime_main.sh:1-68]()

## Key Configuration Parameters

The PRIME training process can be customized with various parameters in the `run_prime_main.sh` script:

| Parameter | Description | Default Value |
|-----------|-------------|---------------|
| `data.train_batch_size` | Batch size for training | 256 |
| `data.max_prompt_length` | Maximum prompt length | 1024 |
| `data.max_response_length` | Maximum response length | 3072 |
| `data.n_samples` | Samples per prompt | 4 |
| `data.filter_accuracy` | Filter prompts by accuracy | True |
| `data.accuracy_lower_bound` | Lower bound for accuracy filtering | 0.2 |
| `data.accuracy_upper_bound` | Upper bound for accuracy filtering | 0.8 |
| `actor_rollout_ref.actor.optim.lr` | Actor learning rate | 5e-7 |
| `reward_model.rm_coef` | Reward model coefficient | 5 |
| `algorithm.adv_estimator` | Advantage estimation algorithm | rloo |
| `trainer.n_gpus_per_node` | GPUs per node | 8 |
| `trainer.nnodes` | Number of nodes | 1 |

Sources: [training/examples/run_prime_main.sh:9-68]()

## Distributed Worker Architecture

PRIME uses a distributed architecture with Ray for efficient training:

```mermaid
graph TD
    A["RayPRIMETrainer"] --> B["Resource Pool Manager"]
    
    B --> C["Actor-Rollout Workers"]
    B --> D["Critic Workers"]
    B --> E["Reward Model Workers"]
    B --> F["PRIME Reward Model Workers"]
    
    C --> G["FSDP Actor Module"]
    C --> H["Rollout Engine"]
    
    E --> I["Reward Calculation"]
    F --> J["Implicit PRM"]
    
    subgraph "Memory Management"
        K["Parameter Offloading"]
        L["Gradient Offloading"]
        M["Optimizer Offloading"]
    end
    
    C -.-> K & L & M
    D -.-> K & L & M
    E -.-> K & L & M
    F -.-> K & L & M
```

Sources: [training/examples/run_prime_main.sh:22-36]()

## PRIME Training Workflow

The PRIME training process follows these steps:

```mermaid
sequenceDiagram
    participant A as "main_ppo.py"
    participant B as "RayPRIMETrainer"
    participant C as "ActorRolloutRefWorker"
    participant D as "RewardModelWorker"
    participant E as "PRIMERewardModelWorker"
    
    A->>B: Initialize trainer
    
    loop For each training iteration
        B->>B: Filter prompts (accuracy between 0.2-0.8)
        B->>C: Generate responses (rollouts)
        C->>B: Return generated responses
        B->>D: Calculate outcome rewards
        D->>B: Return outcome rewards
        B->>E: Calculate process rewards
        E->>E: Update Implicit PRM model
        E->>B: Return process rewards
        B->>B: Estimate advantages with RLOO
        B->>C: Update policy with PPO
        B->>B: Save checkpoints & log metrics
    end
```

Sources: [README.md:66-83](), [training/verl/trainer/ppo/core_algos.py:108-153]()

## Data Formatting

PRIME uses specific prompt formats for different task types:

### For Coding Tasks
```
{question} + "\n\nWrite Python code to solve the problem. Present the code in \n```python\nYour code\n```\nat the end.
```

### For Math Tasks
```
{question} + "\n\nPresent the answer in LaTex format: \\boxed{Your answer}"
```

These formats help guide the model during training and evaluation.

Sources: [README.md:86-97](), [data_preprocessing/sft_prompt.py:1-35]()

## Understanding Process Rewards

The key innovation in PRIME is the use of process rewards through the Implicit PRM:

```mermaid
flowchart LR
    A["Generated Response"] --> B["Reward Computation"]
    
    B --> C["Outcome Reward"]
    B --> D["Process Reward"]
    
    C --> E["Outcome Verifier"]
    D --> F["Implicit PRM"]
    
    E --> G["Verifier Score"]
    F --> H["Token-level Scores"]
    
    G --> I["Combined Reward"]
    H --> I
    
    I --> J["Advantage Estimation"]
    J --> K["Policy Update"]
```

The process rewards provide token-level feedback about the quality of the reasoning process, while outcome rewards provide feedback about the final answer.

Sources: [README.md:53-64]()

## Next Steps

After running your first PRIME training job, you can:

1. Learn more about the [Training System](#2) for details on how the training process works
2. Explore [Configuration](#2.2) options to customize your training
3. Set up and run [Inference and Evaluation](#4) to benchmark your trained models
4. Learn about the [Data Preprocessing](#3) pipeline to prepare your own datasets

For detailed installation instructions and troubleshooting, see the [Installation](#5.1) page.

Sources: [README.md:39-45]()

---

