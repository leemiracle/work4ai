<!-- source: DeepWiki mcp.deepwiki.com · repo Open-Reasoner-Zero/Open-Reasoner-Zero · page 1 Overview · fetched 2026-11-13 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ORZ_paper.pdf](ORZ_paper.pdf)
- [README.md](README.md)
- [figure/teaser.png](figure/teaser.png)

</details>



This document introduces the Open-Reasoner-Zero system, an open-source framework for training language models specialized in mathematical reasoning using Reinforcement Learning from Human Feedback (RLHF) techniques. This page covers the system's purpose, architecture, and core components.

For specific model architectures and performance details, see [Models](#2), for in-depth training pipeline information, see [Training Pipeline](#3), and for setup instructions, see [Setup & Installation](#6).

## Purpose and Scope

Open-Reasoner-Zero is an open-source implementation of large-scale reasoning-oriented Reinforcement Learning training, focusing on scalability, simplicity, and accessibility. The system uses Proximal Policy Optimization (PPO) to fine-tune models from the Qwen2.5 series for mathematical reasoning tasks.

As described in the README, the system achieves superior performance on mathematical benchmarks including AIME2024, MATH500, and GPQA Diamond while requiring only a tenth of the training steps compared to similar systems such as DeepSeek-R1-Zero.

Sources: [README.md:32-40]()

## System Architecture

Open-Reasoner-Zero follows a modular architecture designed for flexibility and scalability across different model sizes.

```mermaid
graph TD
    subgraph "Open-Reasoner-Zero System Architecture"
        A["Base Models (Qwen2.5 Series)"] --> B["PPO Training Pipeline"]
        C["Curated Math Datasets"] --> B
        B --> D["Policy Models"]
        B --> E["Critic Models"]
        
        F["Docker Environment"] -.-> B
        G["Ray Distributed Computing"] -.-> B
        H["DeepSpeed"] -.-> B
        I["vLLM"] -.-> D
        
        D --> J["Inference/Deployment"]
        D --> K["Evaluation"]
    end
    
    subgraph "Code Modules"
        L["orz/ppo/actors.py"] -.-> D
        L -.-> E
        M["orz/ppo/ppo_trainer.py"] -.-> B
        N["orz/utils/distributed.py"] -.-> G
        O["playground/*.py"] -.-> B
        P["data/*.json"] -.-> C
    end
```

The system architecture uses `Ray` for distributed computing, `DeepSpeed` for efficient model training, and `vLLM` for optimized inference. The training process follows the PPO algorithm to optimize policy models for mathematical reasoning tasks.

Sources: [README.md:32-40](), [README.md:81-85]()

## Training Pipeline

The PPO training pipeline is the core of Open-Reasoner-Zero, implemented primarily in the `orz/ppo/ppo_trainer.py` module.

```mermaid
flowchart TD
    subgraph "PPO Training Pipeline"
        A["Data Preparation"] --> B["Rollout (Generate Samples)"]
        B --> C["Compute Rewards"]
        C --> D["Compute Advantages"]
        D --> E["Update Policy"]
        E --> F["Update Value Function"]
        F --> G["Evaluate on Benchmarks"]
        G --> H{"Continue Training?"}
        H -->|"Yes"| B
        H -->|"No"| I["Final Model"]
    end
    
    subgraph "Implementation Details"
        J["PPOTrainer.train()"] -.-> A
        K["PPOTrainer._generate_samples()"] -.-> B
        L["PPOTrainer._compute_rewards()"] -.-> C
        M["PPOTrainer._compute_advantages()"] -.-> D
        N["PPOTrainer._update_model()"] -.-> E
        O["PPOTrainer._update_model()"] -.-> F
        P["PPOTrainer._evaluate()"] -.-> G
    end
    
    subgraph "Model Components"
        Q["actors.py:ActorModel"] -.-> B
        R["actors.py:CriticModel"] -.-> C
        R -.-> D
        S["actors.py:ReferenceModel"] -.-> D
    end
```

The training process flows through several key steps:
1. **Data Preparation**: Loading and preprocessing mathematical problems
2. **Rollout**: Generating responses using the current policy model
3. **Reward Computation**: Evaluating response quality with the critic model
4. **Advantage Computation**: Calculating PPO advantages for policy updates
5. **Model Updates**: Optimizing both policy and value functions
6. **Evaluation**: Testing on benchmark datasets to track progress

Sources: [README.md:81-85]()

## Model Hierarchy

Open-Reasoner-Zero includes models of various sizes, all derived from the Qwen2.5 series:

```mermaid
graph TD
    subgraph "Model Hierarchy"
        A["Qwen2.5 Base Models"] --> B["Qwen2.5-0.5B"]
        A --> C["Qwen2.5-1.5B"]
        A --> D["Qwen2.5-7B"]
        A --> E["Qwen2.5-32B"]
        
        B --> F["ORZ-0.5B-Policy"]
        B --> G["ORZ-0.5B-Critic"]
        C --> H["ORZ-1.5B-Policy"]
        C --> I["ORZ-1.5B-Critic"]
        D --> J["ORZ-7B-Policy"]
        D --> K["ORZ-7B-Critic"]
        E --> L["ORZ-32B-Policy"]
        E --> M["ORZ-32B-Critic"]
    end
    
    subgraph "Training Scripts"
        N["playground/orz_0p5b_ppo.py"]
        O["playground/orz_0p5b_ppo_1gpu.py"]
        P["playground/orz_1p5b_ppo.py"]
        Q["playground/orz_7b_ppo.py"]
        R["playground/orz_32b_ppo.py"]
    end
    
    N -.-> F
    O -.-> F
    P -.-> H
    Q -.-> J
    R -.-> L
```

Each model size has specific training scripts optimized for different hardware configurations. The smallest model (0.5B) can run on a single GPU, while the largest (32B) requires a distributed setup across multiple nodes.

Sources: [README.md:67-70]()

## Training Data

The system uses multiple datasets specifically curated for mathematical reasoning:

| Dataset | File | Size | Purpose |
|---------|------|------|---------|
| Original Collection | `data/orz_math_57k_collected.json` | 57k examples | Base training data from AIME, MATH, Numina-Math, and Tulu3 MATH |
| Extended Collection | `data/orz_math_72k_collection_extended.json` | 72k examples | Additional examples cleaned from OpenR1-Math-220k |
| Hard Collection | `data/orz_math_13k_collection_hard.json` | 13k examples | Challenging examples used for advanced "annealing" training |

The hard collection dataset is particularly important for improving performance on difficult problems, boosting AIME2024 accuracy from ~41% to ~48% in the ORZ-32B model.

Sources: [README.md:87-95]()

## Distributed Training Infrastructure

Open-Reasoner-Zero uses Ray for distributed training across multiple nodes:

```mermaid
graph TD
    subgraph "Multi-Node Ray Deployment"
        A["Master Node (ray.init --head)"] --- B["Worker Node 1 (ray.init --address)"]
        A --- C["Worker Node 2 (ray.init --address)"]
        A --- D["Worker Node N (ray.init --address)"]
    end
    
    subgraph "Code Implementation"
        E["playground/*.py"] --> F["orz/utils/distributed.py"]
        F --> G["orz/ppo/ppo_trainer.py"]
        G --> H["orz/ppo/actors.py (Remote Actors)"]
    end
    
    A --> E
    H --> I["ActorModel Instances"]
    H --> J["CriticModel Instances"]
    H --> K["ReferenceModel Instances"]
    
    subgraph "GPU Resource Allocation"
        L["vLLM Tensor Parallel"]
        M["DeepSpeed ZeRO"]
    end
    
    I -.-> L
    J -.-> M
```

The distributed architecture is initialized in the training scripts (e.g., `playground/orz_32b_ppo.py`) and managed through the `orz/utils/distributed.py` module. The `PPOTrainer` in `orz/ppo/ppo_trainer.py` coordinates the training process across all nodes.

Sources: [README.md:97-170]()

## Key Features and Design Principles

Open-Reasoner-Zero incorporates several important design principles:

1. **Single Controller Design**: The training process is managed by a unified `PPOTrainer` that coordinates all distributed resources
2. **Co-located Computation**: Training and generation occur on the same GPUs to maximize utilization
3. **Scalable Architecture**: Supports a wide range of model sizes from 0.5B to 32B parameters
4. **Resource-Efficient Training**: Achieves state-of-the-art performance with fewer training steps than comparable systems

These design choices enable efficient training even for the largest models in the suite.

Sources: [README.md:81-85]()

## Deployment Configurations

The system supports various deployment configurations based on model size and available hardware:

| Model Size | Training Script | Minimum Hardware | Recommended Setup |
|------------|-----------------|------------------|-------------------|
| 0.5B | `playground/orz_0p5b_ppo_1gpu.py` | 1 GPU (A800/H800) | Single node |
| 0.5B | `playground/orz_0p5b_ppo.py` | 8 GPUs | Single node |
| 1.5B | `playground/orz_1p5b_ppo.py` | 16 GPUs | 2 nodes |
| 7B | `playground/orz_7b_ppo.py` | 32 GPUs | 4 nodes |
| 32B | `playground/orz_32b_ppo.py` | 128 GPUs | 16 nodes |

For debugging purposes, the codebase includes a `DEBUG_MODE` environment variable that enables simplified testing configurations.

Sources: [README.md:105-185]()

## Performance and Evaluation

Open-Reasoner-Zero is evaluated on several mathematical reasoning benchmarks:

| Benchmark | Description | ORZ-7B Performance | ORZ-32B Performance |
|-----------|-------------|-------------------|---------------------|
| AIME2024 | American Invitational Mathematics Examination | ~25% | ~48% |
| MATH500 | Mixed-difficulty mathematical problems | ~50% | ~70% |
| GPQA Diamond | Graduate-level scientific and technical problems | Competitive | State-of-the-art |

The evaluation process is integrated into the training pipeline, with regular checkpoint evaluations to track progress.

Sources: [README.md:43-51]()

## Community and Support

For community support and discussions, see [Community Resources](#1.2). The project maintains active community engagement through WeChat groups and welcomes contributions from researchers and developers.

Sources: [README.md:209-214]()

---

