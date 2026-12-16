# Page: Overview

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

# Page: System Architecture

# System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ORZ_paper.pdf](ORZ_paper.pdf)
- [README.md](README.md)

</details>



This document provides a comprehensive overview of the Open-Reasoner-Zero system architecture, detailing how its components interact to train and deploy mathematical reasoning models. The architecture emphasizes scalability, efficiency, and flexibility in training language models across different parameter sizes using Reinforcement Learning with Proximal Policy Optimization (PPO).

For information about specific model variants and their capabilities, see [Models](#2). For detailed instructions on running the training process, see [Training Pipeline](#3).

## 1. Core Architecture Overview

The Open-Reasoner-Zero system is built around a centralized PPO training pipeline that fine-tunes Qwen2.5 series base models to create specialized mathematical reasoning models.

```mermaid
graph TD
    subgraph "Core System Components"
        A["Base Models<br>(Qwen2.5 Series)"] --> B["PPO Training Pipeline"]
        C["Curated Math Datasets"] --> B
        B --> D["Policy Models"]
        B --> E["Critic Models"]
        
        F["Ray Distributed Framework"] -.-> B
        G["DeepSpeed"] -.-> B
        H["vLLM"] -.-> D
        
        D --> J["Inference/Deployment"]
        D --> K["Evaluation"]
    end
```

Sources: [README.md:32-40](), [README.md:82-85]()

The architecture follows a single controller design where a central PPO trainer coordinates the training process across distributed computing resources. This approach maximizes flexibility and GPU utilization by colocating training and generation tasks on the same GPUs.

## 2. Model Architecture

Open-Reasoner-Zero utilizes the Qwen2.5 series of base models, available in four sizes (0.5B, 1.5B, 7B, and 32B parameters). For each size, two specialized model variants are trained:

1. **Policy Models**: Generate mathematical reasoning responses
2. **Critic Models**: Evaluate the quality of generated responses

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
```

Sources: [README.md:68-70](), [README.md:199]()

## 3. PPO Training Pipeline

The PPO training pipeline is the core component of the system, implementing a reinforcement learning approach to optimize language models for mathematical reasoning.

```mermaid
flowchart TD
    subgraph "PPO Training Pipeline"
        A["Data Preparation"] --> B["Rollout Generation"]
        B --> C["Reward Computation"]
        C --> D["Advantage Computation"]
        D --> E["Policy Update"]
        E --> F["Critic Update"]
        F --> G["Evaluation"]
        G --> H{"Continue Training?"}
        H -->|"Yes"| B
        H -->|"No"| I["Final Models"]

        J["Actor Model"] -.-> B
        K["Critic Model"] -.-> C
        K -.-> D
        L["Reference Model"] -.-> D
    end
```

Sources: [README.md:104-126]()

The pipeline consists of the following key steps:

1. **Data Preparation**: Loading and preprocessing mathematical problems from curated datasets
2. **Rollout Generation**: Using the current policy model to generate sample solutions
3. **Reward Computation**: Calculating rewards for generated solutions
4. **Advantage Computation**: Estimating the advantage function using critic models
5. **Policy Update**: Updating the policy model parameters using PPO
6. **Critic Update**: Updating the critic model to better estimate values
7. **Evaluation**: Periodically evaluating model performance on benchmark datasets

## 4. Distributed Computing Architecture

Open-Reasoner-Zero leverages Ray for distributed training across multiple nodes and GPUs, enabling efficient scaling to larger models.

```mermaid
graph TD
    subgraph "Distributed Architecture"
        A["Master Node<br>(ray start --head)"] --- B["Worker Node 1<br>(ray start --address)"]
        A --- C["Worker Node 2<br>(ray start --address)"]
        A --- D["Worker Node N<br>(ray start --address)"]
        
        A --> I["PPO Controller"]
        I --> J["Resource Allocation"]
        
        J --> K["Actor Processes"]
        J --> L["Critic Processes"]
        J --> M["Reference Model"]
        J --> N["vLLM Engines"]
    end
```

Sources: [README.md:107-126](), [README.md:144-157]()

The distributed architecture varies by model size, with different configurations required:

| Model Size | Script | GPU Configuration |
|------------|--------|------------------|
| 0.5B | `orz_0p5b_ppo.py` | Single node (8 GPUs) |
| 0.5B | `orz_0p5b_ppo_1gpu.py` | Single GPU |
| 1.5B | `orz_1p5b_ppo.py` | Two nodes (16 GPUs) |
| 7B | `orz_7b_ppo.py` | Four nodes (32 GPUs) |
| 32B | `orz_32b_ppo.py` | Sixteen nodes (128 GPUs) |

Sources: [README.md:132-139](), [README.md:144-169]()

The workflow for distributed training involves:

1. Starting Ray on the master node: `ray start --head`
2. Connecting worker nodes: `ray start --address='<master-node-ip>:<master-node-port>'`
3. Running the appropriate training script on the master node

## 5. Data Management

The system utilizes carefully curated mathematical datasets for training and evaluation:

```mermaid
flowchart LR
    subgraph "Data Sources"
        A["orz_math_57k_collected.json<br>(Original 57k)"] --> D["Data Loading"]
        B["orz_math_72k_collection_extended.json<br>(Extended 72k)"] --> D
        C["orz_math_13k_collection_hard.json<br>(Hard 13k)"] --> D
    end
    
    D --> E["Data Preprocessing"]
    E --> F["Batch Generation"]
    F --> G["PPO Training Loop"]
    
    subgraph "Evaluation Datasets"
        H["Math500"] --> I["Evaluation"]
        J["AIME2024"] --> I
        K["GPQA Diamond"] --> I
    end
    
    I --> G
```

Sources: [README.md:87-96](), [README.md:61-67]()

Three main training datasets are used:

1. **Original 57k Dataset**: Collected from various sources including AIME (up to 2023), MATH, Numina-Math collection, and Tulu3 MATH
2. **Extended 72k Dataset**: Cleaned from OpenR1-Math-220k
3. **Hard 13k Dataset**: Mined from the first stage of ORZ-32B training, used for the "annealing" stage to improve performance

For evaluation, three benchmark datasets are used: Math500, AIME2024, and GPQA Diamond.

## 6. System Dependencies and Environment

The system relies on several key frameworks and libraries:

```mermaid
graph TD
    subgraph "Key Dependencies"
        A["Open-Reasoner-Zero"]
        A --> B["OpenRLHF<br>(RL Framework)"]
        A --> C["vLLM<br>(Inference Engine)"]
        A --> D["DeepSpeed<br>(Optimization)"]
        A --> E["Ray<br>(Distributed Computing)"]
        A --> F["Qwen2.5<br>(Base Models)"]
    end
```

Sources: [README.md:197-200]()

A Docker environment is provided in the `/docker` directory to ensure consistent setup across development and deployment environments.

## 7. Hardware Requirements

The hardware requirements vary significantly by model size:

| Model Size | Minimum Configuration | GPU Type |
|------------|------------------------|----------|
| 0.5B | 1 GPU | A800/H800 |
| 0.5B | 8 GPUs (1 node) | A800/H800 |
| 1.5B | 16 GPUs (2 nodes) | A800/H800 |
| 7B | 32 GPUs (4 nodes) | A800/H800 |
| 32B | 128 GPUs (16 nodes) | A800/H800 |

Sources: [README.md:132-169]()

## 8. Inference and Deployment

Once trained, policy models can be deployed for inference using vLLM:

```mermaid
flowchart LR
    A["Policy Model<br>(HuggingFace Format)"] --> B["vLLM Inference Engine"]
    B --> C["Mathematical Problem Solving Capabilities"]
```

Sources: [README.md:187-189]()

Policy models use the standard chat template in their tokenizers, allowing them to be used like any chat model in the transformers and vLLM ecosystem.

## Summary

The Open-Reasoner-Zero architecture implements a scalable, efficient framework for training mathematical reasoning models using reinforcement learning. The system's design emphasizes simplicity, flexibility, and GPU utilization, enabling effective training across a range of model sizes from 0.5B to 32B parameters. By using a single controller design and colocation of training and generation tasks, the system achieves superior performance while requiring significantly fewer training steps compared to similar implementations.

---

# Page: Community Resources

# Community Resources

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [figure/WeChatGroup.png](figure/WeChatGroup.png)

</details>



This page outlines the available support channels, discussion groups, and resources for users of the Open-Reasoner-Zero project. It provides information on how to get help with specific components, where to find discussions, and how to engage with the community. For details about the technical implementation, see [System Architecture](#1.1).

## Support Channels Overview

Open-Reasoner-Zero provides multiple channels for community engagement and technical support, each addressing different aspects of the codebase and usage scenarios.

Diagram: Community Support Channels

```mermaid
graph TD
    U["User"] --> GH["GitHub Repository"]
    U --> HF["HuggingFace Models"]
    U --> WC["WeChat Groups"]
    U --> EM["Email Support"]
    U --> NT["Notion Documentation"]
    
    GH --> IS["Issues & Bug Reports"]
    GH --> PR["Pull Requests"]
    GH --> CD["Code Access"]
    
    HF --> PM["Policy Models"]
    HF --> CM["Critic Models"]
    
    WC --> TD["Training Discussion"]
    WC --> MD["Model Optimization"]
    WC --> DD["Dataset Questions"]
    
    EM --> RC["Research Collaboration"]
    EM --> HR["Hiring & Team Joining"]
    
    NT --> AR["Additional Resources"]
```

Sources: [README.md:13-25](), [README.md:208-213]()

## Code-to-Support Mapping

The following mapping connects specific code components to their primary support channels, helping users quickly identify where to get help for different parts of the system.

Diagram: Code Components to Support Channels

```mermaid
graph TD
    subgraph "Code Components"
        TP["Training Pipeline<br>orz/ppo/"]
        TS["Training Scripts<br>playground/*.py"]
        DT["Math Datasets<br>data/*.json"]
        DK["Docker Environment<br>docker/Dockerfile"]
        RY["Ray Distributed Setup"]
    end
    
    subgraph "Support Channels"
        GI["GitHub Issues"]
        WC["WeChat Groups"]
        HF["HuggingFace Discussions"]
        EM["Email Support"]
    end
    
    TP --> GI
    TP --> WC
    
    TS --> GI
    TS --> WC
    
    DT --> GI
    DT --> EM
    
    DK --> GI
    
    RY --> WC
    RY --> GI
```

Sources: [README.md:81-172]()

## Component-Specific Support

### Training Pipeline Questions

For issues with the PPO training implementation in `orz/ppo/`:

| Issue Type | Support Channel | Reference Files |
|------------|----------------|-----------------|
| Configuration | WeChat Groups | `playground/orz_*_ppo.py` |
| Bug Reports | GitHub Issues | `orz/ppo/actors.py`, `orz/ppo/reward.py` |
| Performance | WeChat Groups | Ray setup, DeepSpeed integration |
| Distributed Training | WeChat Groups | Ray multi-node configuration |

#### Example Training Scenarios

- **For ORZ-0.5B single GPU training**: Reference `playground/orz_0p5b_ppo_1gpu.py`
- **For ORZ-7B multi-node training**: Reference Ray setup instructions in `README.md`
- **For ORZ-32B full-scale training**: Reference node allocation in `playground/orz_32b_ppo.py`

Sources: [README.md:105-156]()

### Model Usage Support

For using the trained policy and critic models:

| Issue Type | Support Channel | Reference Files |
|------------|----------------|-----------------|
| Policy Models | HuggingFace Discussions | Model cards for each size variant |
| Critic Models | GitHub Issues | `orz/ppo/actors.py` implementation |
| Inference | WeChat Groups | vLLM integration examples |
| Deployment | WeChat Groups | Serving configurations |

Sources: [README.md:187-194]()

### Dataset Questions

For questions about the mathematical datasets in `data/`:

| Dataset | Purpose | Support Channel |
|---------|---------|----------------|
| `orz_math_57k_collected.json` | Original training set | GitHub Issues |
| `orz_math_72k_collection_extended.json` | Extended collection | GitHub Issues |
| `orz_math_13k_collection_hard.json` | Hard problems for annealing | WeChat Groups |
| Evaluation benchmarks | AIME2024, MATH500, GPQA Diamond | Email for research collaboration |

Sources: [README.md:87-95]()

## WeChat Community Groups

The primary platform for community discussions is through WeChat groups:

- **How to join**: Scan the QR code in [README.md:213]()
- **Discussion topics**:
  - Implementation details of the PPO training pipeline
  - Model optimization strategies
  - Dataset curation and extension
  - Deployment best practices
  - Research collaborations

Diagram: WeChat Groups Structure

```mermaid
graph TD
    WC["WeChat Groups"] --> BG["Beginner Group<br>Setup & Basic Usage"]
    WC --> AG["Advanced Group<br>Training & Optimization"]
    WC --> RG["Research Group<br>Model Improvement"]
    
    BG --> SI["Setup Issues"]
    BG --> BU["Basic Usage"]
    
    AG --> TC["Training Configurations"]
    AG --> DP["Deployment Strategies"]
    AG --> PO["Performance Optimization"]
    
    RG --> MD["Model Development"]
    RG --> DA["Dataset Augmentation"]
    RG --> EB["Evaluation Benchmarks"]
```

Sources: [README.md:208-213]()

## GitHub Repository Usage

The GitHub repository serves as the central hub for code access, issue reporting, and contribution:

- **Issue reporting**: When encountering bugs, provide:
  - Specific file paths where the issue occurs
  - Error messages and logs
  - Environment details (GPU, CUDA version, etc.)
  - Steps to reproduce

- **Pull requests**: For code contributions:
  - Follow the existing code structure and style
  - Test changes with the scripts in `playground/`
  - Provide clear documentation of changes

Sources: [README.md:13-25]()

## Model Resources on HuggingFace

All trained models are available on HuggingFace:

| Model Type | Variants | Usage |
|------------|----------|-------|
| Policy Models | 0.5B, 1.5B, 7B, 32B | Generation and inference |
| Critic Models | 0.5B, 1.5B, 7B, 32B | Value estimation in training |

Policy models can be used with standard transformers and vLLM interfaces, while critic models follow the implementation pattern in `orz/ppo/actors.py`.

Sources: [README.md:52-70]()

## Research Collaboration

For research collaboration opportunities:

- **Contact**: Email address provided in [README.md:204]()
- **Research areas**:
  - Scaling reinforcement learning for reasoning
  - Mathematical dataset curation
  - Model architecture improvements
  - Evaluation methodology

The project team is also hiring researchers and engineers interested in reasoner scale-up and AGI development.

Sources: [README.md:202-205]()

## Additional Resources

### Documentation and References

| Resource | Content | Access |
|----------|---------|--------|
| ArXiv Paper | Research methodology and results | Link in [README.md:24]() |
| Notion Documentation | Additional project details | Link in [README.md:19-21]() |
| Hugging Face Organization | Model repositories | Link in [README.md:16-17]() |

### Acknowledgements and Partners

The project acknowledges support from several organizations and frameworks:

- Computing resources: StepFun and Tsinghua University
- Training frameworks: OpenRLHF, vLLM, DeepSpeed, Ray
- Base models: Qwen2.5 Series (0.5B, 1.5B, 7B, 32B)
- Data sources: Project Numina, Tulu3, OpenR1-Math-220k

Sources: [README.md:195-200]()

## System-to-Support Integration

Diagram: How Support Channels Integrate with System Components

```mermaid
graph TD
    subgraph "Open-Reasoner-Zero System"
        BM["Base Models<br>Qwen2.5 Series"]
        TP["PPO Training Pipeline"]
        DT["Curated Math Datasets"]
        PM["Policy Models"]
        CM["Critic Models"]
        EV["Evaluation"]
    end
    
    subgraph "Support Ecosystem"
        GH["GitHub<br>Code & Issues"]
        HF["HuggingFace<br>Model Access"]
        WC["WeChat Groups<br>Community Discussion"]
        EM["Email<br>Research Collaboration"]
        NT["Notion<br>Documentation"]
    end
    
    BM --> TP
    DT --> TP
    TP --> PM
    TP --> CM
    PM --> EV
    
    TP <--> GH
    TP <--> WC
    
    PM <--> HF
    CM <--> HF
    
    DT <--> GH
    DT <--> EM
    
    EV <--> WC
    EV <--> EM
    
    GH <--> NT
    HF <--> NT
```

Sources: [README.md:32-95]()

This integration diagram shows how the community support channels connect to different components of the Open-Reasoner-Zero system, providing a comprehensive view of where to seek assistance for specific aspects of the project.

---

# Page: Models

# Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ORZ_paper.pdf](ORZ_paper.pdf)
- [README.md](README.md)

</details>



This page provides a comprehensive overview of the model variants in Open-Reasoner-Zero, including their architectures, capabilities, and relationships. The focus is on the model-specific aspects rather than the training process itself. For detailed information about the training pipeline, see [Training Pipeline](#3).

## Model Overview

Open-Reasoner-Zero comprises a family of mathematical reasoning models developed through reinforcement learning from human feedback (RLHF) using Proximal Policy Optimization (PPO). The models are built upon the Qwen2.5 base models and are available in four size variants: 0.5B, 1.5B, 7B, and 32B parameters. Each size has two functional variants:

1. **Policy Models**: Generate responses to mathematical problems
2. **Critic Models**: Evaluate the quality of generated responses

```mermaid
graph TD
    subgraph "Model Architecture"
        A["Base Models<br>(Qwen2.5 Series)"] --> B["Policy Models<br>Generate Solutions"]
        A --> C["Critic Models<br>Evaluate Solutions"]
        
        subgraph "Size Variants"
            D["0.5B Parameters"]
            E["1.5B Parameters"]
            F["7B Parameters"]
            G["32B Parameters"]
        end
        
        B --- D & E & F & G
        C --- D & E & F & G
    end
```

Sources: [README.md:32-71]()

## Model Architecture Hierarchy

The models in Open-Reasoner-Zero follow a clear hierarchical structure, starting with the Qwen2.5 base models and branching into specialized policy and critic variants across different parameter sizes.

```mermaid
graph TD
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
```

Sources: [README.md:198-200]()

## Model Variants and Capabilities

### Parameter Size Comparison

The different model sizes offer various trade-offs between performance, resource requirements, and inference speed:

| Model Size | Parameters | Training Requirements | Key Advantages | Ideal Use Cases |
|------------|------------|----------------------|----------------|-----------------|
| 0.5B       | 500 million| Single GPU (A800/H800)| Fast inference, minimal resources | Quick prototyping, resource-constrained environments |
| 1.5B       | 1.5 billion| 2 nodes              | Good balance of performance and speed | Production environments with moderate complexity |
| 7B         | 7 billion  | 4 nodes              | Strong reasoning capabilities | Complex reasoning tasks with reasonable resource budget |
| 32B        | 32 billion | 16 nodes             | State-of-the-art reasoning performance | Critical applications requiring maximum reasoning power |

Sources: [README.md:99-171]()

### Policy vs. Critic Models

Each model size has specialized variants for different functions within the training and inference pipeline:

| Model Type | Function | Input/Output | Usage in System |
|------------|----------|--------------|-----------------|
| Policy Models | Generate mathematical solutions | Input: Mathematical problems<br>Output: Step-by-step solutions | Used for inference and during training to generate candidate solutions |
| Critic Models | Evaluate solution quality | Input: Problem + solution<br>Output: Quality score | Used during training to compute rewards and advantages |

Sources: [README.md:187-193]()

## Performance Characteristics

The models exhibit scaling benefits across different sizes, with larger models generally achieving better performance on mathematical reasoning benchmarks.

```mermaid
flowchart LR
    subgraph "Benchmarks"
        B1["AIME2024"]
        B2["MATH500"]
        B3["GPQA Diamond"]
    end
    
    subgraph "Models"
        M1["ORZ-0.5B"]
        M2["ORZ-1.5B"]
        M3["ORZ-7B"]
        M4["ORZ-32B"]
    end
    
    B1 --- M1 & M2 & M3 & M4
    B2 --- M1 & M2 & M3 & M4
    B3 --- M1 & M2 & M3 & M4

    subgraph "Performance Scale"
        P1["Lower"]
        P2["Higher"]
    end
```

Key performance observations:
- The 32B model achieves the highest performance across all benchmarks
- All models show specialized capabilities in mathematical reasoning compared to general LLMs of similar size
- Performance scales fairly consistently with model size
- The 32B model particularly excels on the AIME2024 benchmark (~48% accuracy)

Sources: [README.md:43-50]()

## Training Characteristics

The training characteristics vary across model sizes, with larger models exhibiting different convergence patterns:

```mermaid
flowchart TD
    subgraph "Training Dynamics"
        T1["Training Time"]
        T2["Training Steps"]
        T3["Convergence Pattern"]
    end
    
    subgraph "Models"
        M1["ORZ-0.5B"]
        M2["ORZ-1.5B"]
        M3["ORZ-7B"]
        M4["ORZ-32B"]
    end
    
    T1 --- M1 & M2 & M3 & M4
    T2 --- M1 & M2 & M3 & M4
    T3 --- M1 & M2 & M3 & M4
```

Notable training characteristics:
- All models show steady increases in reward and response length during training
- The 32B model exhibits some fluctuations in response length without affecting training stability
- The 32B model can benefit from an "annealing" stage with harder training data to push AIME2024 performance from ~41% to ~48%

Sources: [README.md:50-51](), [README.md:64-67]()

## Model Availability and Access

All model variants are available through Hugging Face:

| Model Size | Policy Model Link | Critic Model Link |
|------------|------------------|-------------------|
| 0.5B       | [Open-Reasoner-Zero-0.5B](https://huggingface.co/Open-Reasoner-Zero/Open-Reasoner-Zero-0.5B) | [Open-Reasoner-Zero-Critic-0.5B](https://huggingface.co/Open-Reasoner-Zero/Open-Reasoner-Zero-Critic-0.5B) |
| 1.5B       | [Open-Reasoner-Zero-1.5B](https://huggingface.co/Open-Reasoner-Zero/Open-Reasoner-Zero-1.5B) | [Open-Reasoner-Zero-Critic-1.5B](https://huggingface.co/Open-Reasoner-Zero/Open-Reasoner-Zero-Critic-1.5B) |
| 7B         | [Open-Reasoner-Zero-7B](https://huggingface.co/Open-Reasoner-Zero/Open-Reasoner-Zero-7B) | [Open-Reasoner-Zero-Critic-7B](https://huggingface.co/Open-Reasoner-Zero/Open-Reasoner-Zero-Critic-7B) |
| 32B        | [Open-Reasoner-Zero-32B](https://huggingface.co/Open-Reasoner-Zero/Open-Reasoner-Zero-32B) | [Open-Reasoner-Zero-Critic-32B](https://huggingface.co/Open-Reasoner-Zero/Open-Reasoner-Zero-Critic-32B) |

Sources: [README.md:67-70]()

## Using the Models

### Policy Model Usage

Policy models follow standard usage patterns for chat models in transformers and vLLM:

```mermaid
flowchart LR
    subgraph "Policy Model Usage Flow"
        A["Load Model<br>transformers/vLLM"] --> B["Format Query<br>with Chat Template"]
        B --> C["Generate Response"]
        C --> D["Process Output"]
    end
```

The policy models include chat template configurations in their tokenizers for seamless integration with popular inference frameworks.

Sources: [README.md:187-190]()

### Critic Model Usage

Critic models can be loaded and used to evaluate the quality of generated responses:

```mermaid
flowchart LR
    subgraph "Critic Model Usage Flow"
        A["Load Critic Model"] --> B["Provide Problem and Solution"]
        B --> C["Compute Quality Score"]
        C --> D["Use Score for Ranking/Filtering"]
    end
```

The critic model loading follows the same pattern as in the training code, referencing the actor implementation in the codebase.

Sources: [README.md:192-193]()

## Model Development Timeline

The Open-Reasoner-Zero models were released in multiple phases:

1. **Initial Release (2025/02/18)**:
   - Open-Reasoner-Zero-7B and Open-Reasoner-Zero-32B policy models
   - Training scripts and 57k training data

2. **Major Update (2025/03/31)**:
   - Added Open-Reasoner-Zero-0.5B and Open-Reasoner-Zero-1.5B policy models
   - Released all critic model variants (0.5B, 1.5B, 7B, 32B)
   - Expanded training data to 129k examples plus 13k hard examples
   - Improved performance on benchmarks

Sources: [README.md:52-79]()

## Related Pages

For more detailed information about specific model sizes, see:
- [0.5B Model](#2.1)
- [1.5B Model](#2.2)
- [7B Model](#2.3)
- [32B Model](#2.4)

For information about how these models are trained, see [Training Pipeline](#3).
For details on evaluating model performance, see [Evaluation](#4).

---

# Page: 0.5B Model

# 0.5B Model

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [playground/orz_0p5b_ppo.py](playground/orz_0p5b_ppo.py)
- [playground/orz_0p5b_ppo_1gpu.py](playground/orz_0p5b_ppo_1gpu.py)

</details>



## Purpose and Overview

This document provides detailed information about the ORZ-0.5B model, the smallest model in the Open-Reasoner-Zero family. It is designed to be highly accessible, requiring minimal computational resources while still demonstrating effective mathematical reasoning capabilities. This model serves as an entry point for researchers and developers who want to experiment with reasoning-oriented reinforcement learning without access to large-scale computing infrastructure.

For information about larger models in the Open-Reasoner-Zero family, see [1.5B Model](#2.2), [7B Model](#2.3), and [32B Model](#2.4).

## Model Architecture

The ORZ-0.5B model is built on the Qwen2.5-0.5B base model. It consists of both a policy model (for generating responses) and a critic model (for evaluating quality).

```mermaid
graph TD
    subgraph "ORZ-0.5B Architecture"
        A["Qwen2.5-0.5B Base"] --> B["ORZ-0.5B Policy Model"]
        A --> C["ORZ-0.5B Critic Model"]
        
        B -->|"Generates<br>Solutions"| D["Mathematical<br>Problem Solving"]
        C -->|"Evaluates<br>Quality"| D
    end
    
    subgraph "Key Components"
        E["PPO Training<br>Pipeline"]
        F["Actor-Critic<br>Framework"]
        G["Preference<br>Learning"]
    end
    
    E -.-> B
    E -.-> C
    F -.-> B
    F -.-> C
    G -.-> C
```

Sources: [playground/orz_0p5b_ppo.py:50-51](), [README.md:69-70]()

### Model Specifications

| Component | Specification |
|-----------|---------------|
| Base Model | Qwen2.5-0.5B |
| Parameter Count | ~500 million parameters |
| Architecture Type | Transformer |
| Tokenizer | Qwen2.5 Tokenizer |
| Context Length | 8,192 tokens |
| Model Type | Both Policy and Critic variants |

Sources: [playground/orz_0p5b_ppo.py:100-102]()

## Training Process

The 0.5B model is trained using Proximal Policy Optimization (PPO), a reinforcement learning algorithm that enables the model to learn mathematical reasoning skills from curated datasets.

```mermaid
flowchart LR
    subgraph "ORZ-0.5B PPO Training Pipeline"
        A["Data Preparation"] --> B["Rollout Generation"]
        B --> C["Reward Calculation"]
        C --> D["Advantage Estimation"]
        D --> E["Policy Update"]
        E --> F["Critic Update"]
        F --> G["Evaluation"]
        G --> H{"Continue<br>Training?"}
        H -->|"Yes"| B
        H -->|"No"| I["Final Model"]
    end
    
    subgraph "Training Components"
        J["orz_0p5b_ppo.py"] -.-> |"Multi-GPU<br>Configuration"| A
        K["orz_0p5b_ppo_1gpu.py"] -.-> |"Single-GPU<br>Configuration"| A
        L["orz_math_57k_collected.json"] -.-> A
    end
```

Sources: [playground/orz_0p5b_ppo.py](), [playground/orz_0p5b_ppo_1gpu.py]()

### Training Configuration

The ORZ-0.5B model training can be configured in two ways:

1. **Multi-GPU Training**: Distributed across 8 nodes
2. **Single-GPU Training**: Can run on a single A800/H800 GPU

Key training parameters include:

| Parameter | Value | Description |
|-----------|-------|-------------|
| Actor Learning Rate | 1e-6 | Learning rate for policy model updates |
| Critic Learning Rate | 5e-6 | Learning rate for critic model updates |
| Rollout Batch Size | 128 | Number of samples processed in each rollout |
| Policy Update Steps | 1 | Number of update steps for policy per iteration |
| Critic Update Steps | 12 | Number of update steps for critic per iteration |
| Max Sequence Length | 8,192 | Maximum token length supported |
| Generate Max Length | 8,000 | Maximum generation length |
| KL Loss Coefficient | 0.0 | Coefficient for KL divergence regularization |

Sources: [playground/orz_0p5b_ppo.py:72-94](), [playground/orz_0p5b_ppo.py:99-106]()

## Training Data

The ORZ-0.5B model is trained on a curated mathematical dataset:

```mermaid
graph TD
    subgraph "Training Data"
        A["orz_math_57k_collected.json"] --> B["ORZ-0.5B<br>Training"]
    end
    
    subgraph "Evaluation Data"
        C["math500.json"] --> D["ORZ-0.5B<br>Evaluation"]
        E["aime2024.json"] --> D
        F["gpqa_diamond.json"] --> D
    end
    
    B --> D
```

Sources: [playground/orz_0p5b_ppo.py:58-69]()

The primary training dataset contains 57,000 mathematical problems collected from various sources, including AIME (up to 2023), MATH, Numina-Math collection, and Tulu3 MATH.

Evaluation is performed on three benchmark datasets:
- Math500
- AIME2024
- GPQA Diamond

Sources: [README.md:87-93]()

## Hardware Requirements and Scalability

One of the key advantages of the ORZ-0.5B model is its accessibility. It can be trained on relatively modest hardware compared to larger models in the series.

```mermaid
graph TD
    subgraph "Hardware Configuration Options"
        A["Single GPU Setup<br>1 × A800/H800"] --> B["ORZ-0.5B<br>Single GPU Training"]
        C["Multi-GPU Setup<br>8 Nodes"] --> D["ORZ-0.5B<br>Distributed Training"]
    end
    
    subgraph "Resource Allocation"
        E["Actor"] -->|"1 GPU"| G["Training<br>Pipeline"]
        F["Critic"] -->|"1 GPU"| G
        H["Reference Model"] -->|"1 GPU"| G
    end
    
    B --> E
    B --> F
    B --> H
    D --> E
    D --> F
    D --> H
```

Sources: [playground/orz_0p5b_ppo.py:32-47](), [playground/orz_0p5b_ppo_1gpu.py:32-47]()

### Resource Requirements Comparison

| Configuration | GPUs | Memory | Training Script |
|---------------|------|--------|----------------|
| Single GPU | 1 × A800/H800 | ~80GB | orz_0p5b_ppo_1gpu.py |
| Multi-GPU | 8 nodes | ~640GB total | orz_0p5b_ppo.py |

Sources: [README.md:132-140]()

## Performance Characteristics

The ORZ-0.5B model demonstrates effective mathematical reasoning capabilities despite its relatively small size. As shown in the paper and repository's train curve information, the 0.5B model shows steady improvement in both train reward and response length during training.

### Scaling Comparison

While smaller than other models in the series, the ORZ-0.5B follows a similar training trajectory with consistent improvements in problem-solving capabilities. The relationship between model size and performance follows predictable scaling laws, with the 0.5B model serving as an efficient entry point.

Sources: [README.md:49-50]()

## Usage and Deployment

The trained ORZ-0.5B model is available on Hugging Face at [Open-Reasoner-Zero/Open-Reasoner-Zero-0.5B](https://huggingface.co/Open-Reasoner-Zero/Open-Reasoner-Zero-0.5B).

### Policy Model Usage

The policy model can be used like any other chat model in the Transformers and vLLM ecosystems, as the chat template jinja is included in the tokenizer.

### Critic Model Usage

The critic model can be loaded and used in the same way as in the training code, following the patterns established in the repository.

Sources: [README.md:187-194]()

## Training Procedure

To train the ORZ-0.5B model:

### Single GPU Training
```bash
python -m playground.orz_0p5b_ppo_1gpu
```

### Multi-node Training (8 nodes)
```bash
# No ray start/setup needed for single-node training
python -m playground.orz_0p5b_ppo
```

Sources: [README.md:128-142]()

## System Integration

The 0.5B model integrates with the broader Open-Reasoner-Zero ecosystem, providing a lightweight option for mathematical reasoning.

```mermaid
graph TD
    subgraph "Open-Reasoner-Zero Ecosystem"
        A["ORZ-0.5B"] --> |"Smallest<br>Model"| E["Model Family"]
        B["ORZ-1.5B"] --> |"Small<br>Model"| E
        C["ORZ-7B"] --> |"Medium<br>Model"| E
        D["ORZ-32B"] --> |"Large<br>Model"| E
        
        E --> F["PPO Training<br>Pipeline"]
        F --> G["Evaluation<br>Framework"]
        
        H["orz_math_57k_collected.json"] --> |"Training<br>Data"| F
        I["math500.json<br>aime2024.json<br>gpqa_diamond.json"] --> |"Evaluation<br>Data"| G
    end
    
    subgraph "ORZ-0.5B Components"
        J["Policy Model"] 
        K["Critic Model"]
    end
    
    A --> J
    A --> K
```

Sources: [README.md:43-50]()

## Conclusion

The ORZ-0.5B model represents an accessible entry point to mathematical reasoning capabilities within the Open-Reasoner-Zero ecosystem. Despite its relatively small size, it demonstrates effective problem-solving abilities while requiring modest computational resources. This makes it ideal for research and experimentation by teams with limited infrastructure, while still providing insights into how reinforcement learning can enhance mathematical reasoning in language models.

---

# Page: 1.5B Model

# 1.5B Model

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [playground/orz_1p5b_ppo.py](playground/orz_1p5b_ppo.py)

</details>



## Purpose and Scope

This document provides detailed information about the Open-Reasoner-Zero 1.5B model, including its architecture, training configuration, performance characteristics, and usage guidelines. The 1.5B model represents the second smallest variant in the Open-Reasoner-Zero model family, offering a balance between computational efficiency and mathematical reasoning capabilities.

For information about other model sizes, see:
- [0.5B Model](#2.1)
- [7B Model](#2.3)
- [32B Model](#2.4)

For details about the training methodology, see [Training Pipeline](#3).

## Model Architecture

The 1.5B model is based on the Qwen2.5-1.5B architecture and is fine-tuned using Proximal Policy Optimization (PPO) for mathematical reasoning tasks. It follows the same underlying architecture as the base model but with weights optimized specifically for mathematical reasoning through reinforcement learning.

```mermaid
flowchart LR
    subgraph "ORZ-1.5B Model Family"
        A["Qwen2.5-1.5B Base Model"] --> B["ORZ-1.5B Policy Model"]
        A --> C["ORZ-1.5B Critic Model"]
    end
    
    B -->|"Used for<br>generation"| D["Inference Engine"]
    C -->|"Used for<br>evaluation"| E["PPO Training"]
    
    style A fill:white,stroke:black
    style B fill:white,stroke:black
    style C fill:white,stroke:black
    style D fill:white,stroke:black
    style E fill:white,stroke:black
```

**Diagram: ORZ-1.5B Architecture Overview**

Sources: [README.md:68-70](), [playground/orz_1p5b_ppo.py:61-66]()

### Base Model

The ORZ-1.5B model is built upon the Qwen2.5-1.5B base model, which serves as the starting point for PPO training. The model maintains the same architecture as the base model but with optimized weights for mathematical reasoning.

| Property | Value |
|----------|-------|
| Base Model | Qwen2.5-1.5B |
| Parameters | ~1.5 billion |
| Model Type | Transformer-based LLM |
| Context Length | 8192 tokens |
| Training Data | Mathematical reasoning datasets |

Sources: [playground/orz_1p5b_ppo.py:61](), [README.md:199]()

### Policy and Critic Models

The ORZ-1.5B training produces two distinct models:

1. **Policy Model (ORZ-1.5B)**: Used for generating responses to mathematical problems
2. **Critic Model (ORZ-1.5B-Critic)**: Used for evaluating the quality of generated responses

Both models share the same architecture but are trained for different purposes within the PPO framework. The policy model is optimized to generate high-quality mathematical reasoning, while the critic model is trained to accurately evaluate the quality of such reasoning.

```mermaid
flowchart TD
    subgraph "PPO Training Process for 1.5B Model"
        A["Input Math Problem"] --> B["ORZ-1.5B Policy Model"]
        B --> C["Generated Solution"]
        C --> D["ORZ-1.5B Critic Model"]
        D --> E["Value Score"]
        E --> F["PPO Update"]
        F -->|"Update weights"| B
    end
    
    style A fill:white,stroke:black
    style B fill:white,stroke:black
    style C fill:white,stroke:black
    style D fill:white,stroke:black
    style E fill:white,stroke:black
    style F fill:white,stroke:black
```

**Diagram: ORZ-1.5B PPO Training Flow**

Sources: [README.md:70](), [playground/orz_1p5b_ppo.py:127]()

## Training Configuration

The ORZ-1.5B model is trained using a distributed PPO pipeline with specific hyperparameters and resource requirements.

### Computing Resources

The training process for the 1.5B model requires fewer computing resources than larger models in the ORZ family but still benefits from distributed training.

```mermaid
flowchart TD
    subgraph "ORZ-1.5B Distributed Training Setup"
        A["Master Node"] --- B["Worker Node"]
        
        subgraph "Master Node Components"
            C["Ray Controller"] --> D["Actor (1 GPU)"]
            C --> E["Critic (1 GPU)"]
            C --> F["Reference Model (1 GPU)"]
        end
        
        subgraph "Worker Node Components"
            G["Actor (1 GPU)"]
            H["Critic (1 GPU)"]
            I["Reference Model (1 GPU)"]
        end
    end
    
    style A fill:white,stroke:black
    style B fill:white,stroke:black
    style C fill:white,stroke:black
    style D fill:white,stroke:black
    style E fill:white,stroke:black
    style F fill:white,stroke:black
    style G fill:white,stroke:black
    style H fill:white,stroke:black
    style I fill:white,stroke:black
```

**Diagram: ORZ-1.5B Distributed Training Architecture**

| Resource | Value |
|----------|-------|
| Recommended Nodes | 2 |
| GPUs per Node | 3 (1 each for Actor, Critic, and Reference) |
| vLLM Tensor Parallel Size | 1 |
| RAM Requirements | >32GB per node |
| Disk Space | >50GB for model checkpoints |

Sources: [playground/orz_1p5b_ppo.py:43-56](), [README.md:163-170]()

### Key Hyperparameters

The ORZ-1.5B model uses carefully tuned hyperparameters for optimal performance:

| Parameter | Value | Description |
|-----------|-------|-------------|
| Actor Learning Rate | 1e-6 | Learning rate for policy model updates |
| Critic Learning Rate | 5e-6 | Learning rate for critic model updates |
| Rollout Batch Size | 128 | Number of prompts processed in parallel |
| Samples per Prompt | 64 | Number of responses generated per prompt |
| Policy Update Steps | 1 | Steps for updating policy per batch |
| Critic Update Steps | 12 | Steps for updating critic per batch |
| Max Generation Length | 8000 tokens | Maximum output length |
| Context Length | 8192 tokens | Maximum input + output length |
| Temperature | 1.0 | Sampling temperature for generation |
| Zero Stage | 3 | DeepSpeed ZeRO optimization level |

Sources: [playground/orz_1p5b_ppo.py:82-126]()

### Training Datasets

The ORZ-1.5B model is trained on carefully curated mathematical reasoning datasets:

| Dataset | Description |
|---------|-------------|
| orz_math_57k_collected.json | 57k high-quality math problems from various sources |
| (Optional) orz_math_72k_collection_extended.json | Extended dataset for additional training |
| (Optional) orz_math_13k_collection_hard.json | Hard problems for advanced training |

Evaluation datasets include:
- math500.json
- aime2024.json
- gpqa_diamond.json

Sources: [playground/orz_1p5b_ppo.py:70-79](), [README.md:88-93]()

## Training Process

The training process for the ORZ-1.5B model follows the standard PPO pipeline but with configuration specific to the 1.5B model size.

### Starting Training

To train the ORZ-1.5B model on a 2-node cluster:

1. On the master node:
```bash
ray start --head
```

2. On the worker node:
```bash
ray start --address='<master-node-ip>:<master-node-port>'
```

3. Then on the master node:
```bash
python -m playground.orz_1p5b_ppo
```

Sources: [playground/orz_1p5b_ppo.py:1-15](), [README.md:163-170]()

## Performance Characteristics

The 1.5B model occupies an important middle ground in the ORZ model family, offering reasonable performance at a fraction of the computational cost of larger models.

### Performance Scaling

The ORZ-1.5B model demonstrates consistent scaling behavior in terms of training reward and response length compared to other model sizes, as shown in the scaling analysis from the paper.

```mermaid
flowchart LR
    subgraph "ORZ Model Size Scaling"
        A["ORZ-0.5B"] --> B["ORZ-1.5B"] --> C["ORZ-7B"] --> D["ORZ-32B"]
    end
    
    B -->|"Training Performance"| E["Higher reward<br>than 0.5B"]
    B -->|"Inference Cost"| F["~3x compute<br>of 0.5B"]
    B -->|"Response Quality"| G["Improved mathematics<br>reasoning"]
    
    style A fill:white,stroke:black
    style B fill:white,stroke:black
    style C fill:white,stroke:black
    style D fill:white,stroke:black
    style E fill:white,stroke:black
    style F fill:white,stroke:black
    style G fill:white,stroke:black
```

**Diagram: ORZ-1.5B Performance Scaling**

Sources: [README.md:49-50]()

## Model Usage

The ORZ-1.5B model is available on Hugging Face as `Open-Reasoner-Zero/Open-Reasoner-Zero-1.5B` and can be used like any other chat model in the Hugging Face ecosystem.

### Loading the Model

The policy model can be loaded using standard Transformers or vLLM libraries:

```python
# Using Transformers
from transformers import AutoModelForCausalLM, AutoTokenizer

model_id = "Open-Reasoner-Zero/Open-Reasoner-Zero-1.5B"
tokenizer = AutoTokenizer.from_pretrained(model_id)
model = AutoModelForCausalLM.from_pretrained(model_id)

# Using vLLM for faster inference
from vllm import LLM

model = LLM(model=model_id)
```

### Loading the Critic Model

For research purposes, the critic model can also be loaded:

```python
from transformers import AutoModelForCausalLM, AutoTokenizer

critic_model_id = "Open-Reasoner-Zero/Open-Reasoner-Zero-Critic-1.5B"
tokenizer = AutoTokenizer.from_pretrained(critic_model_id)
critic_model = AutoModelForCausalLM.from_pretrained(critic_model_id)
```

Sources: [README.md:69-70](), [README.md:187-191]()

## Relation to Other Models in the Family

The ORZ-1.5B model is part of a complete model family that demonstrates consistent scaling properties. Each model is trained using the same methodology but with different resource requirements.

```mermaid
flowchart LR
    subgraph "Open-Reasoner-Zero Model Family"
        A["ORZ-0.5B"] -->|"Smallest<br>1 GPU sufficient"| B["ORZ-1.5B"]
        B -->|"Medium<br>2 nodes"| C["ORZ-7B"]
        C -->|"Large<br>4 nodes"| D["ORZ-32B"]
    end
    
    A --> E["Single-GPU<br>Training"]
    B --> F["Multi-Node<br>Training"]
    C --> F
    D --> F
    
    style A fill:white,stroke:black
    style B fill:white,stroke:black
    style C fill:white,stroke:black
    style D fill:white,stroke:black
    style E fill:white,stroke:black
    style F fill:white,stroke:black
```

**Diagram: Model Family Relationships**

Sources: [README.md:58-60](), [README.md:132-172]()

## Conclusion

The ORZ-1.5B model represents an efficient middle ground in the Open-Reasoner-Zero family, offering improved mathematical reasoning capabilities compared to the 0.5B model while requiring fewer computational resources than the 7B and 32B variants. It follows the same training methodology and configuration as other models in the family but with scale-appropriate hyperparameters.

For researchers with limited GPU resources but who need better performance than the 0.5B model can offer, the 1.5B model provides an excellent balance of capability and efficiency.

---

# Page: 7B Model

# 7B Model

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope

This document provides detailed information about the Open-Reasoner-Zero 7B model (ORZ-7B), including its architecture, training methodology, performance characteristics, and usage guidelines. The 7B model represents a balanced midpoint in the ORZ model family, offering a practical compromise between computational efficiency and reasoning capabilities.

For information about smaller models in the ORZ family, see [0.5B Model](#2.1) and [1.5B Model](#2.2). For the largest model in the family, see [32B Model](#2.4). For details about the training pipeline used across all models, see [Training Pipeline](#3).

## Model Overview

The ORZ-7B model is a mathematical reasoning specialist built by applying reinforcement learning from human feedback (RLHF) techniques to the Qwen2.5-7B base model. It consists of a policy model for generating responses and a corresponding critic model for evaluating response quality during training.

```mermaid
graph TD
    subgraph "ORZ-7B Model Family"
        A["Qwen2.5-7B Base Model"] --> B["ORZ-7B Policy Model"]
        A --> C["ORZ-7B Critic Model"]
        
        B -->|"Used for"| D["Inference & Deployment"]
        B -->|"Used for"| E["Evaluation"]
        
        C -->|"Used for"| F["Training (PPO)"]
        C -->|"Provides"| G["Value Estimates"]
    end
```

Sources: [README.md:67-70]()

## Technical Specifications

The ORZ-7B model builds on the Qwen2.5-7B architecture with the following specifications:

| Attribute | Value |
|-----------|-------|
| Parameter Count | 7 billion |
| Base Model | Qwen2.5-7B |
| Model Type | Transformer-based LLM |
| Training Method | PPO (Proximal Policy Optimization) |
| Context Length | Same as Qwen2.5-7B base model |
| Variants | Policy Model, Critic Model |
| HuggingFace Repository | [Open-Reasoner-Zero/Open-Reasoner-Zero-7B](https://huggingface.co/Open-Reasoner-Zero/Open-Reasoner-Zero-7B) |
| Critic Repository | [Open-Reasoner-Zero/Open-Reasoner-Zero-Critic-7B](https://huggingface.co/Open-Reasoner-Zero/Open-Reasoner-Zero-Critic-7B) |

Sources: [README.md:67-70](), [README.md:197-199]()

## Architecture

The ORZ-7B model follows the same architectural pattern as other models in the ORZ family, adapted to the 7B parameter scale. It consists of two main components:

```mermaid
flowchart TD
    subgraph "ORZ-7B Implementation"
        A["Base: Qwen2.5-7B"] --> B["Policy Model"]
        A --> C["Critic Model"]
        
        B -->|"Forward pass"| D["Generation Pipeline"]
        C -->|"Forward pass"| E["Value Estimation"]
        
        F["vLLM Engine"] -->|"Optimizes"| D
        G["PPO Training Loop"] -->|"Updates"| B
        G -->|"Updates"| C
        
        H["Reward Models"] -->|"Provides signals to"| G
        I["Training Data"] -->|"Feeds"| G
    end
```

Sources: [README.md:197-199]()

## Training Methodology

The ORZ-7B model is trained using a distributed PPO (Proximal Policy Optimization) approach across multiple computing nodes. The training pipeline follows these steps:

1. **Data Preparation**: Using curated mathematical datasets
2. **Rollout**: Generating samples with the policy model
3. **Reward Computation**: Evaluating samples with reward models
4. **Advantage Calculation**: Computing advantage estimates using the critic model
5. **Policy Update**: Optimizing the policy model parameters
6. **Value Function Update**: Optimizing the critic model parameters

### Training Infrastructure

Training the 7B model requires a distributed setup across multiple nodes:

```mermaid
graph TD
    subgraph "ORZ-7B Training Architecture"
        A["Master Node Controller"] -->|"Coordinates"| B["PPO Training Logic"]
        A -->|"Distributes to"| C["Worker Node 1"]
        A -->|"Distributes to"| D["Worker Node 2"]
        A -->|"Distributes to"| E["Worker Node 3"]
        
        B -->|"Manages"| F["Actor Processes"]
        B -->|"Manages"| G["Critic Processes"]
        B -->|"Manages"| H["Reference Model"]
        
        I["Ray Framework"] -->|"Enables"| B
        J["vLLM"] -->|"Accelerates"| F
        K["DeepSpeed"] -->|"Optimizes"| G
    end
```

Sources: [README.md:146-158]()

### Training Process

The multi-node training process for the 7B model is initialized as follows:

1. Set up a Ray cluster with a master node and worker nodes
2. Start the training process on the master node using the `orz_7b_ppo.py` script
3. Monitor training progress through logs on the master node

The specific commands for this process are:

```
# On master node
ray start --head

# On worker nodes
ray start --address='<master-node-ip>:<master-node-port>'

# Start training on master node
python -m playground.orz_7b_ppo
```

Sources: [README.md:146-158]()

## Performance and Capabilities

The ORZ-7B model demonstrates strong mathematical reasoning capabilities, with performance metrics improving over the course of training. The model shows significant improvements on benchmarks like AIME2024, MATH500, and GPQA Diamond.

The training progression for the 7B model shows steady improvement in reward metrics and response length, as depicted in training curves in Figure 2 of the paper.

Key performance characteristics:
- Demonstrates scaling properties consistent with the ORZ model family
- Shows steady improvement in train reward metrics during training
- Develops longer, more detailed reasoning chains as training progresses
- Shows measurable improvements on mathematical reasoning benchmarks

Sources: [README.md:45-50]()

## Usage Guide

### Using the Policy Model

The ORZ-7B policy model can be used like any other chat model in the Transformers and vLLM ecosystems. The model includes a chat template in the tokenizer configuration:

```python
# Example usage with Transformers
from transformers import AutoModelForCausalLM, AutoTokenizer

model_name = "Open-Reasoner-Zero/Open-Reasoner-Zero-7B"
tokenizer = AutoTokenizer.from_pretrained(model_name)
model = AutoModelForCausalLM.from_pretrained(model_name)

# Example math problem
prompt = "Solve for x: 3x + 7 = 22"
inputs = tokenizer(prompt, return_tensors="pt")
outputs = model.generate(**inputs)
response = tokenizer.decode(outputs[0], skip_special_tokens=True)
```

For high-performance inference, the model can also be used with vLLM:

```python
# Example with vLLM
from vllm import LLM

model_name = "Open-Reasoner-Zero/Open-Reasoner-Zero-7B"
llm = LLM(model=model_name)

# Example math problem
prompt = "Solve for x: 3x + 7 = 22"
outputs = llm.generate(prompt)
response = outputs[0].outputs[0].text
```

Sources: [README.md:187-190]()

### Using the Critic Model

The critic model can be loaded and used in the same way as described in the training code:

```python
# Example usage of critic model
from transformers import AutoModelForCausalLM, AutoTokenizer

critic_model_name = "Open-Reasoner-Zero/Open-Reasoner-Zero-Critic-7B"
tokenizer = AutoTokenizer.from_pretrained(critic_model_name)
critic_model = AutoModelForCausalLM.from_pretrained(critic_model_name)

# Use critic to evaluate a response
prompt = "Solve for x: 3x + 7 = 22"
response = "To solve for x in the equation 3x + 7 = 22, I'll subtract 7 from both sides: 3x = 15. Then I'll divide both sides by 3: x = 5. Therefore, x = 5."

# Prepare input for critic model as implemented in the codebase
# Actual implementation details would follow the approach in the actors.py file
```

Sources: [README.md:191-193]()

## Resource Requirements

Training the ORZ-7B model requires a distributed setup with multiple computing nodes. The recommended configuration is:

| Resource | Requirement |
|----------|-------------|
| Number of Nodes | 4 |
| GPUs per Node | 8 (A800/H800 recommended) |
| Total GPUs | 32 |
| GPU Memory | 80GB+ per GPU |
| Framework | Ray for distributed training |
| Acceleration | vLLM, DeepSpeed |

Inference can be performed on a single GPU with sufficient memory (24GB+) depending on the context length requirements.

Sources: [README.md:146-158]()

## Relation to Other Models in the ORZ Family

The ORZ-7B model is positioned as a middle-tier option in the Open-Reasoner-Zero model hierarchy:

```mermaid
graph TD
    subgraph "Open-Reasoner-Zero Model Family"
        A["Qwen2.5 Base Models"] --> B["Qwen2.5-0.5B"]
        A --> C["Qwen2.5-1.5B"]
        A --> D["Qwen2.5-7B"]
        A --> E["Qwen2.5-32B"]
        
        B --> F["ORZ-0.5B"]
        C --> G["ORZ-1.5B"]
        D --> H["ORZ-7B"]
        E --> I["ORZ-32B"]
        
        F -->|"Scaling"| G
        G -->|"Scaling"| H
        H -->|"Scaling"| I
        
        J["Resource Requirements"] -->|"Varies with"| K["Model Size"]
        L["Reasoning Performance"] -->|"Improves with"| K
    end
```

Sources: [README.md:42-50]()

Compared to other models in the family:
- **ORZ-0.5B**: ORZ-7B offers substantially better reasoning capabilities but requires more computing resources
- **ORZ-1.5B**: ORZ-7B provides improved performance with proportionally higher resource requirements
- **ORZ-32B**: ORZ-7B offers a more accessible model with lower resource requirements while still providing strong reasoning capabilities

The 7B model represents a practical balance between computational efficiency and reasoning performance, making it suitable for users with moderate computational resources who need strong mathematical reasoning capabilities.

Sources: [README.md:42-50]()

---

# Page: 32B Model

# 32B Model

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [playground/orz_32b_ppo.py](playground/orz_32b_ppo.py)

</details>



## Purpose and Scope

This document provides technical details about the Open-Reasoner-Zero 32B model, which is the largest scale model in the Open-Reasoner-Zero family. The 32B model represents the pinnacle of the ORZ system's capabilities, utilizing the full-scale Qwen2.5-32B base model and achieving state-of-the-art performance on mathematical reasoning benchmarks. This documentation covers the model's architecture, training configuration, performance characteristics, and resource requirements.

For information about smaller model variants, see [0.5B Model](#2.1), [1.5B Model](#2.2), or [7B Model](#2.3). For details on the overall training methodology, see [Training Pipeline](#3).

Sources: [README.md:34-36](), [README.md:43-51]()

## Model Overview

The ORZ-32B model is built on the Qwen2.5-32B base model and fine-tuned specifically for mathematical reasoning using Proximal Policy Optimization (PPO). As noted in the project documentation, the ORZ-32B model achieves superior performance on AIME2024, MATH500, and the GPQA Diamond benchmark while requiring only a tenth of the training steps compared to similar models like DeepSeek-R1-Zero-Qwen-32B.

The model exists in two variants:
- **ORZ-32B Policy**: The main model used for generating responses
- **ORZ-32B Critic**: A companion model used for evaluating response quality during training

These models can be accessed via Hugging Face at `Open-Reasoner-Zero/Open-Reasoner-Zero-32B` and `Open-Reasoner-Zero/Open-Reasoner-Zero-Critic-32B` respectively.

Sources: [README.md:34-35](), [README.md:68-70]()

## Model Architecture

```mermaid
graph TD
    subgraph "ORZ-32B Architecture"
        A["Qwen2.5-32B Base Model"] --> B["ORZ-32B Policy Model"]
        A --> C["ORZ-32B Critic Model"]
        
        B -->|"Generates Solutions"| D["Mathematical Reasoning Output"]
        C -->|"Evaluates Quality"| E["Response Value Estimation"]
        
        F["PPO Training Pipeline"] -->|"Updates"| B
        F -->|"Updates"| C
        
        G["Math Training Data"] -->|"Input"| F
        H["Benchmark Evaluation Data"] -->|"Validation"| F
    end
    
    subgraph "Key Components"
        I["vLLM Tensor Parallel<br>Size: 4"]
        J["Ray Distributed Computing<br>16 Nodes Default"]
        K["DeepSpeed ZeRO-3"]
        
        I -.-> B
        J -.-> F
        K -.-> F
    end
```

The ORZ-32B model is based on the Qwen2.5-32B architecture, which has approximately 32 billion parameters. The model leverages the transformer architecture with attention mechanisms designed for processing long contexts. During training, both the policy and critic models are derived from the same base model but serve different functions in the PPO pipeline.

Sources: [playground/orz_32b_ppo.py:65-67](), [README.md:199]()

## Distributed Training Configuration

The 32B model requires significant computational resources and is trained using a distributed setup across multiple nodes.

```mermaid
flowchart TD
    subgraph "ORZ-32B Distributed Training Setup"
        A["Master Node<br>Ray Head"] --- B["Worker Node 1"]
        A --- C["Worker Node 2"]
        A --- D["..."]
        A --- E["Worker Node 15"]
        
        F["PPO Controller<br>orz_32b_ppo.py"] -->|"Manages"| A
        
        subgraph "Per Node Resource Allocation"
            G["Actor Model<br>1 GPU/Node"]
            H["Critic Model<br>1 GPU/Node"]
            I["Reference Model<br>1 GPU/Node"]
            J["Reward Model<br>1 GPU/Node"]
        end
        
        K["vLLM Engines<br>16 Total"] -->|"Tensor Parallel Size: 4"| L["Inference"]
        
        M["Model Checkpoint<br>Every 50 Episodes"] -->|"Saved To"| N["orz_ckpt/orz_32b_ppo"]
    end
```

### Training Resource Configuration

The 32B model uses the following resource configuration as defined in the training script:

| Component | Configuration | Value |
|-----------|---------------|-------|
| Nodes per group | `train_num_nodes_per_group` | 32 (production) / 12 (debug) |
| Actor GPUs | `actor_num_gpus_per_node` | 1 GPU per node |
| Critic GPUs | `critic_num_gpus_per_node` | 1 GPU per node |
| Reference GPUs | `ref_num_gpus_per_node` | 1 GPU per node |
| Reward GPUs | `reward_num_gpus_per_node` | 1 GPU per node |
| vLLM engines | `vllm_num_engines` | 16 (production) / 2 (debug) |
| vLLM tensor parallel size | `vllm_tensor_parallel_size` | 4 |
| DeepSpeed ZeRO stage | `zero_stage` | 3 |

The training is orchestrated using Ray for distributed computing, with one node acting as the master and the others as workers.

Sources: [playground/orz_32b_ppo.py:46-63](), [README.md:106-111]()

## Training Process

The 32B model is trained using a Proximal Policy Optimization (PPO) pipeline with the following key hyperparameters:

| Parameter | Configuration | Value |
|-----------|---------------|-------|
| Actor learning rate | `actor_learning_rate` | 1e-6 |
| Critic learning rate | `critic_learning_rate` | 5e-6 |
| Episodes | `num_episodes` | 20 |
| Rollout batch size | `rollout_batch_size` | 128 |
| Samples per prompt | `n_samples_per_prompt` | 64 |
| Policy update steps | `policy_update_steps` | 1 |
| Critic update steps | `critic_update_steps` | 12 (production) / 1 (debug) |
| KL coefficient | `init_kl_coef` | 0 |
| Generation max length | `generate_max_len` | 8000 |
| Max context length | `max_len` | 8192 |

```mermaid
flowchart TD
    subgraph "ORZ-32B PPO Training Workflow"
        A["Data Loading<br>orz_math_57k_collected.json"] --> B["Rollout Generation<br>n_samples_per_prompt=64"]
        B --> C["Compute Rewards"]
        C --> D["Compute Advantages<br>advantage_normalize=True"]
        D --> E["Update Policy Model<br>policy_update_steps=1"]
        E --> F["Update Critic Model<br>critic_update_steps=12"]
        F --> G["Evaluate on Benchmarks<br>math500.json<br>aime2024.json<br>gpqa_diamond.json"]
        G --> H{"Continue Training?"}
        H -->|"Yes<br>Next Episode"| B
        H -->|"No"| I["Save Final Model"]
        
        J["Checkpoint<br>Every 50 Episodes"] -.-> F
        K["Evaluation<br>Every 10 Episodes"] -.-> G
    end
```

### Training Data

The 32B model is trained on mathematical reasoning datasets, specifically:
- The original 57k dataset (`orz_math_57k_collected.json`)
- For later stages of training, the extended 72k dataset and the hard 13k dataset are also used

The training data includes various mathematical problems from sources like AIME (up to 2023), MATH, Numina-Math collection, and Tulu3 MATH.

Sources: [playground/orz_32b_ppo.py:74-85](), [README.md:89-93]()

### Evaluation Benchmarks

The model is evaluated on three key benchmarks:
- MATH500
- AIME2024
- GPQA Diamond

These evaluations are conducted every 10 episodes during training.

Sources: [playground/orz_32b_ppo.py:111-112](), [playground/orz_32b_ppo.py:77-83]()

## Performance Characteristics

The ORZ-32B model demonstrates superior performance on mathematical reasoning benchmarks compared to other models of similar size. As shown in the project documentation, it achieves better results on AIME2024, MATH500, and GPQA Diamond while requiring fewer training steps than comparable models.

A key performance highlight is the improvement on the AIME2024 benchmark from approximately 41% to 48% after training on the hard 13k dataset during the "annealing" stage.

The model also demonstrates consistent scaling properties, with performance generally improving as model size increases from 0.5B to 32B.

Sources: [README.md:34-35](), [README.md:45-51](), [README.md:66-67]()

## Deployment and Usage

To deploy and use the ORZ-32B model, significant computational resources are required. The model can be loaded using standard Hugging Face interfaces, as it includes the chat template in its tokenizer.

### Starting Training

For training the 32B model across multiple nodes, the following process is used:

1. On the master node:
   ```bash
   ray start --head
   ```

2. On all worker nodes, using the master node's IP and port:
   ```bash
   ray start --address='<master-node-ip>:<master-node-port>'
   ```

3. Back on the master node, start the training:
   ```bash
   python -m playground.orz_32b_ppo
   ```

The model checkpoints will be saved to the `orz_ckpt/orz_32b_ppo` directory, and training logs will be written to `orz_logs/orz_32b_ppo`.

Sources: [README.md:106-127](), [playground/orz_32b_ppo.py:1-16](), [playground/orz_32b_ppo.py:68-70]()

## Model Limitations and Considerations

When working with the 32B model, consider the following:

1. **Resource Requirements**: The model requires significant computational resources for both training and inference.
2. **Long Responses**: The model is configured to generate responses up to 8000 tokens in length, which is suitable for detailed mathematical reasoning but may require careful prompt engineering.
3. **Training Stability**: As noted in the project documentation, the ORZ-32B Response Length can exhibit fluctuations during training, though this doesn't negatively impact training stability.

Sources: [README.md:50-51](), [playground/orz_32b_ppo.py:115-117]()

---

# Page: Training Pipeline

# Training Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ORZ_paper.pdf](ORZ_paper.pdf)
- [README.md](README.md)
- [playground/orz_32b_ppo.py](playground/orz_32b_ppo.py)

</details>



The Open-Reasoner-Zero training pipeline provides a scalable implementation of Proximal Policy Optimization (PPO) for fine-tuning language models on mathematical reasoning tasks. This page explains the core components of the training pipeline, its architecture, configuration parameters, and deployment options. For information about specific model variants, see [Models](#2), and for detailed training data information, see [Training Data](#3.1).

## Architecture Overview

The training pipeline uses a reinforcement learning approach built around PPO to train both policy models (which generate responses) and critic models (which evaluate responses). The system is designed to scale from small models (0.5B parameters) that can run on a single GPU to large models (32B parameters) requiring distributed training across multiple nodes.

```mermaid
flowchart TD
    subgraph "PPO Training Pipeline"
        A["Data Preparation"] --> B["Rollout Generation"]
        B --> C["Reward Computation"]
        C --> D["Advantage Calculation"]
        D --> E["Policy Update"]
        E --> F["Critic Update"]
        F --> G["Reference Model Update"]
        G --> H["Evaluation"]
        H --> I{"Continue Training?"}
        I -->|"Yes"| B
        I -->|"No"| J["Final Model"]
    end

    subgraph "Models"
        K["Actor Model"] -.-> B
        L["Critic Model"] -.-> C & D
        M["Reference Model"] -.-> D
    end

    subgraph "Distributed Components"
        N["Ray Workers"] -.-> B & C & D & E & F
        O["vLLM Engines"] -.-> B
        P["DeepSpeed"] -.-> E & F
    end
```

Sources: [README.md:32-51](), [playground/orz_32b_ppo.py:1-19]()

## Key Components

The training pipeline consists of several interconnected components that work together to enable efficient reinforcement learning:

1. **Actor Model**: Generates responses to mathematical problems
2. **Critic Model**: Evaluates the quality of responses and computes value estimates
3. **Reference Model**: Used to compute KL divergence penalties to prevent the policy from deviating too far from initial behavior
4. **Reward Computation**: Assigns rewards to generated responses
5. **Advantage Estimation**: Calculates advantages for PPO updates
6. **Distributed Execution Framework**: Ray-based system for distributed training

```mermaid
classDiagram
    class PPOExp {
        +set_cfg()
        +run()
        +get_cfg_as_str()
    }
    
    class BasePPOExpConfig {
        +train_num_nodes_per_group
        +actor_num_nodes
        +critic_num_nodes
        +ref_num_nodes
        +reward_num_nodes
    }
    
    class PPOExpConfig {
        +pretrain
        +critic_pretrain
        +prompt_data
        +eval_prompt_data
        +actor_learning_rate
        +critic_learning_rate
        +rollout_batch_size
        +policy_update_steps
        +critic_update_steps
    }
    
    BasePPOExpConfig <|-- PPOExpConfig
    PPOExp -- PPOExpConfig : uses
```

Sources: [playground/orz_32b_ppo.py:40-132]()

## System Architecture

The training pipeline uses a distributed architecture with specialized components for different aspects of the training process:

```mermaid
flowchart LR
    subgraph "Training Coordinator"
        A["PPOExp Controller"]
    end
    
    subgraph "Data Processing"
        B["Prompt Loading"]
        C["Batch Generation"]
    end
    
    subgraph "Model Components"
        D["Actor Nodes"]
        E["Critic Nodes"]
        F["Reference Nodes"]
        G["Reward Nodes"]
    end
    
    subgraph "Ray Infrastructure"
        H["Ray Cluster Manager"]
        I["Node Resource Allocation"]
        J["Task Distribution"]
    end
    
    subgraph "Optimization"
        K["DeepSpeed Optimizer"]
        L["ZeRO Data Parallelism"]
        M["Tensor Parallelism"]
    end
    
    A --> B
    B --> C
    A --> D & E & F & G
    A --> H
    H --> I
    I --> J
    J --> D & E & F & G
    D & E --> K
    K --> L & M
```

Sources: [playground/orz_32b_ppo.py:46-62](), [README.md:81-105]()

## Configuration Parameters

The training pipeline is highly configurable with numerous parameters that control resource allocation, model settings, training dynamics, and evaluation. Below are the key configuration parameters:

| Parameter Category | Key Parameters | Purpose |
|-------------------|----------------|---------|
| Resource Allocation | `train_num_nodes_per_group`, `actor_num_gpus_per_node`, `critic_num_gpus_per_node` | Control distribution of computation resources |
| Model Paths | `pretrain`, `critic_pretrain`, `save_path` | Specify model loading and saving locations |
| Training Data | `prompt_data`, `eval_prompt_data` | Define datasets for training and evaluation |
| PPO Settings | `actor_learning_rate`, `critic_learning_rate`, `num_episodes`, `rollout_batch_size` | Control the PPO training algorithm parameters |
| Generation Settings | `generate_max_len`, `temperature`, `top_p`, `top_k` | Configure text generation behavior |
| Optimization | `zero_stage`, `adam_offload`, `gpu_memory_utilization` | Control memory optimization techniques |
| Evaluation | `enable_eval`, `eval_interval` | Configure model evaluation during training |

Sources: [playground/orz_32b_ppo.py:40-132]()

## Training Process

The PPO training process follows these main steps:

1. **Data Preparation**: Load mathematical problems from curated datasets
2. **Rollout Generation**: Generate model responses to the problems
3. **Reward Computation**: Assign rewards to the generated responses
4. **Advantage Calculation**: Compute advantages for the PPO update
5. **Policy Update**: Update the actor model using PPO
6. **Critic Update**: Update the critic model to better predict values
7. **Reference Model Update**: Optionally update the reference model
8. **Evaluation**: Periodically evaluate model performance on benchmark datasets

Sources: [README.md:91-105]()

## Distributed Training Setup

The training pipeline is designed to scale across multiple machines using Ray for distributed computing. Different setups are required for different model sizes:

```mermaid
flowchart TD
    subgraph "Distributed Training Architecture"
        A["Master Node<br>ray start --head"] --> B["Worker Node 1<br>ray start --address"]
        A --> C["Worker Node 2<br>ray start --address"]
        A --> D["Worker Node N<br>ray start --address"]
        
        E["Master Node Controller<br>python -m playground.orz_Xb_ppo"] --> A
        
        subgraph "Node 1 Resources"
            F["Actor Workers"]
            G["vLLM Engine"]
        end
        
        subgraph "Node 2 Resources"
            H["Critic Workers"]
            I["Reward Computation"]
        end
        
        subgraph "Node N Resources"
            J["Reference Model"]
            K["DeepSpeed Workers"]
        end
        
        B --> F & G
        C --> H & I
        D --> J & K
    end
```

Model size determines the required resources:

| Model | Minimum Setup | Recommended Setup | Script |
|-------|---------------|-------------------|--------|
| 0.5B | Single GPU | Single node (8 GPUs) | `orz_0p5b_ppo_1gpu.py` or `orz_0p5b_ppo.py` |
| 1.5B | 2 GPUs | 2 nodes (16 GPUs) | `orz_1p5b_ppo.py` |
| 7B | 4 GPUs | 4 nodes (32 GPUs) | `orz_7b_ppo.py` |
| 32B | 16 GPUs | 16 nodes (128 GPUs) | `orz_32b_ppo.py` |

Sources: [README.md:105-171](), [playground/orz_32b_ppo.py:5-16]()

## Model Training Flow

The diagram below illustrates how data and computations flow through the training pipeline:

```mermaid
sequenceDiagram
    participant Data as "Math Problem Datasets"
    participant Coordinator as "PPO Controller"
    participant Actor as "Actor Model"
    participant Critic as "Critic Model"
    participant Reward as "Reward Computation"
    participant Reference as "Reference Model"
    
    Data ->> Coordinator: Load training problems
    Coordinator ->> Actor: Send problems for generation
    Actor ->> Coordinator: Return generated responses
    Coordinator ->> Reward: Send responses for reward calculation
    Reward ->> Coordinator: Return computed rewards
    Coordinator ->> Reference: Calculate KL divergence
    Reference ->> Coordinator: Return KL values
    Coordinator ->> Critic: Compute value estimates
    Critic ->> Coordinator: Return value estimates
    Coordinator ->> Coordinator: Calculate advantages
    Coordinator ->> Actor: Update policy (PPO)
    Coordinator ->> Critic: Update value function
    Coordinator ->> Coordinator: Save checkpoints
```

Sources: [README.md:81-105]()

## Memory Optimization

The training pipeline implements several memory optimization techniques to handle large language models efficiently:

1. **DeepSpeed Integration**: Enables efficient distributed training with ZeRO optimization
2. **Resource Collocation**: Options to colocate different components on the same GPUs
3. **vLLM Tensor Parallelism**: Splits model tensors across multiple GPUs
4. **Adam Optimizer Offloading**: Offloads optimizer states to CPU when needed
5. **Prefix Caching**: Caches model activations for prompt prefixes to improve efficiency

Sources: [playground/orz_32b_ppo.py:56-62]()

## Checkpoint Management

The training pipeline periodically saves model checkpoints for:
1. Resuming training if interrupted
2. Deploying trained models for inference
3. Evaluating model performance at different training stages

Checkpoints are saved according to the `save_interval` parameter in the configuration. The default path for checkpoints is determined by the script name (e.g., `orz_ckpt/orz_32b_ppo`).

Sources: [playground/orz_32b_ppo.py:66-70]()

## Evaluation During Training

The pipeline includes built-in evaluation capabilities that periodically assess model performance on benchmark datasets like Math500, AIME2024, and GPQA Diamond. Evaluation results are logged to TensorBoard, allowing researchers to track progress throughout training.

```mermaid
gantt
    title "Training and Evaluation Timeline"
    dateFormat X
    axisFormat %d
    
    section Training
    PPO Training Episodes           :a1, 0, 500
    
    section Evaluation
    Initial Evaluation              :milestone, 0, 0
    Periodic Evaluation             :a2, 0, 500
    Final Evaluation                :milestone, 500, 500
    
    section Checkpoints
    Checkpoint Saving               :a3, 0, 500
```

Sources: [playground/orz_32b_ppo.py:111-113](), [README.md:45-50]()

## Getting Started

To start training, follow these steps:

1. **Setup Ray Cluster** (for multi-node training):
   - On the master node: `ray start --head`
   - On worker nodes: `ray start --address='<master-node-ip>:<master-node-port>'`

2. **Run Training Script**:
   - For 0.5B model (single GPU): `python -m playground.orz_0p5b_ppo_1gpu`
   - For 0.5B model (multi-GPU): `python -m playground.orz_0p5b_ppo`
   - For 1.5B model: `python -m playground.orz_1p5b_ppo`
   - For 7B model: `python -m playground.orz_7b_ppo`
   - For 32B model: `python -m playground.orz_32b_ppo`

3. **Monitor Training**:
   - Training logs appear in the master node terminal
   - TensorBoard logs are saved to the configured log directory

For more detailed instructions on training specific model sizes, see [Single-GPU Training](#3.2) and [Multi-GPU & Distributed Training](#3.3).

Sources: [README.md:105-171]()

---

# Page: Training Data

# Training Data

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [data/orz_math_13k_collection_hard.json](data/orz_math_13k_collection_hard.json)
- [data/orz_math_57k_collected.json](data/orz_math_57k_collected.json)
- [data/orz_math_72k_collection_extended.json](data/orz_math_72k_collection_extended.json)

</details>



## Purpose and Scope

This page documents the datasets used to train the Open-Reasoner-Zero (ORZ) models. The datasets are collections of mathematical problems and their solutions, designed to develop the mathematical reasoning capabilities of language models through Proximal Policy Optimization (PPO) training. For information about the training process itself, see [Training Pipeline](#3).

The training data plays a critical role in the Open-Reasoner-Zero system, serving as the foundation for developing models with strong mathematical reasoning abilities across various model sizes (0.5B, 1.5B, 7B, and 32B).

## Dataset Overview

Open-Reasoner-Zero utilizes three primary datasets for training:

1. **Original 57k Dataset** (`orz_math_57k_collected.json`): The initial collection of mathematical problems.
2. **Extended 72k Dataset** (`orz_math_72k_collection_extended.json`): Additional problems to expand the training corpus.
3. **Hard 13k Dataset** (`orz_math_13k_collection_hard.json`): Challenging problems specifically mined from the first stage of ORZ-32B training.

In total, the combined datasets provide 129,000 unique mathematical problems for training the models.

```mermaid
flowchart LR
    subgraph "Training Datasets"
        A["Original 57k Dataset<br>(orz_math_57k_collected.json)"]
        B["Extended 72k Dataset<br>(orz_math_72k_collection_extended.json)"]
        C["Hard 13k Dataset<br>(orz_math_13k_collection_hard.json)"]
    end
    
    A --> D["Total: 129k<br>Training Samples"]
    B --> D
    C --> D
    
    D --> E["PPO Training<br>Pipeline"]
```

Sources: [README.md:62-66]()

## Data Structure and Format

All datasets follow a consistent JSON structure optimized for conversational training. Each example consists of a human query (mathematical problem) and an assistant response containing the expected answer.

### Sample Data Format

```json
[
    [
        {
            "from": "human",
            "value": "On a circle line, there are 2018 points. Each of these points is labeled with an integer. Each number is greater than the sum of the two numbers that immediately precede it in a clockwise direction.\n\nDetermine the maximum possible number of positive numbers that can be among the 2018 numbers.\n\n(Walther Janous)"
        },
        {
            "from": "assistant",
            "ground_truth": {
                "value": "1008"
            }
        }
    ]
]
```

Key components of each data sample:
- **Human query**: Contains the mathematical problem statement
- **Assistant response**: Contains a `ground_truth` field with the expected answer

```mermaid
classDiagram
    class TrainingExample {
        Array~MessagePair~
    }
    
    class MessagePair {
        HumanMessage
        AssistantMessage
    }
    
    class HumanMessage {
        from: "human"
        value: String
    }
    
    class AssistantMessage {
        from: "assistant"
        ground_truth: GroundTruth
    }
    
    class GroundTruth {
        value: String
    }
    
    TrainingExample --> MessagePair
    MessagePair --> HumanMessage
    MessagePair --> AssistantMessage
    AssistantMessage --> GroundTruth
```

Sources: [data/orz_math_13k_collection_hard.json:2-13](), [data/orz_math_72k_collection_extended.json:2-13]()

## Dataset Composition and Sources

The training datasets comprise problems from various mathematical sources and competitions:

### Original 57k Dataset
Collected from multiple high-quality sources:
- AIME (American Invitational Mathematics Examination) up to 2023
- MATH dataset
- Numina-Math collection
- Tulu3 MATH

### Extended 72k Dataset
Primarily cleaned from the OpenR1-Math-220k collection.

### Hard 13k Dataset
This dataset was specifically mined from the first stage of ORZ-32B training, consisting of particularly challenging problems that were selected to improve model performance. The addition of this "hard" dataset was instrumental in improving model performance on difficult tasks - for instance, boosting AIME2024 accuracy from ~41% to ~48%.

```mermaid
flowchart TD
    subgraph "Data Sources"
        A["AIME (up to 2023)"]
        B["MATH Dataset"]
        C["Numina-Math"]
        D["Tulu3 MATH"]
        E["OpenR1-Math-220k"]
        F["Mined Hard Problems<br>from ORZ-32B Training"]
    end
    
    subgraph "Training Datasets"
        G["Original 57k Dataset"]
        H["Extended 72k Dataset"]
        I["Hard 13k Dataset"]
    end
    
    A --> G
    B --> G
    C --> G
    D --> G
    E --> H
    F --> I
    
    G --> J["PPO Training"]
    H --> J
    I --> J
```

Sources: [README.md:90-93]()

## Dataset Difficulty Distribution

The three datasets provide a range of difficulty levels, which helps in training models that can handle various mathematical challenges:

| Dataset | Size | Difficulty Level | Key Characteristics |
|---------|------|------------------|---------------------|
| Original 57k | 57,000 | Medium-High | Competition problems, foundational training set |
| Extended 72k | 72,000 | Medium | Broader coverage of mathematical concepts |
| Hard 13k | 13,000 | Very High | Specifically challenging problems, used for "annealing" stage in training |

The hard 13k dataset is particularly noteworthy as it's used in an "annealing" stage of training for the 32B model, which significantly improves performance on difficult benchmarks like AIME2024.

Sources: [README.md:65-66]()

## Integration with Training Pipeline

The training data integrates with the PPO training pipeline through a well-defined data flow:

```mermaid
flowchart TB
    subgraph "Data Preparation"
        A["Load JSON Files"]
        B["Parse Data Format"]
        C["Tokenize Inputs"]
        D["Shuffle and Batch"]
    end
    
    subgraph "PPO Training Loop"
        E["rolloutWorker.rollout()"]
        F["Compute Rewards"]
        G["Compute Advantages"]
        H["Update Policy Model"]
        I["Update Critic Model"]
    end
    
    A --> B
    B --> C
    C --> D
    D --> E
    E --> F
    F --> G
    G --> H
    H --> I
    I --> E
```

The data is loaded, processed, and then used iteratively through the PPO training loop. Each example from the dataset becomes a prompt for the policy model to generate a response, which is then evaluated and used to update both the policy and critic models.

## Role in Model Training Stages

The datasets are used strategically during different phases of model training:

1. **Initial Training**: The original 57k and extended 72k datasets are used together to establish a broad foundation of mathematical reasoning abilities.

2. **Annealing Stage**: For the 32B model, after initial training, the hard 13k dataset is introduced to refine reasoning capabilities on particularly challenging problems. This stage was critical for achieving superior performance on benchmarks like AIME2024.

```mermaid
flowchart LR
    subgraph "Training Stages"
        A["Initial Training Stage"]
        B["Annealing Stage"]
    end
    
    C["Original 57k + Extended 72k<br>(129k total)"] --> A
    D["Hard 13k Dataset"] --> B
    
    A --> E["Base Model"]
    E --> B
    B --> F["Final Model"]
    
    subgraph "Performance Improvement"
        G["AIME2024: ~41%"]
        H["AIME2024: ~48%"]
    end
    
    E --> G
    F --> H
```

Sources: [README.md:65-66]()

## Relationship to Evaluation Benchmarks

While the training data provides the foundation for model learning, performance is evaluated on separate benchmark datasets:

| Training Data | Evaluation Benchmarks |
|---------------|------------------------|
| Original 57k + Extended 72k + Hard 13k | AIME2024 |
| Original 57k + Extended 72k + Hard 13k | MATH500 |
| Original 57k + Extended 72k + Hard 13k | GPQA Diamond |

This separation ensures that models are evaluated on their ability to generalize mathematical reasoning skills to problems they haven't seen during training.

```mermaid
flowchart TB
    subgraph "Training Data"
        A["orz_math_57k_collected.json"]
        B["orz_math_72k_collection_extended.json"]
        C["orz_math_13k_collection_hard.json"]
    end
    
    subgraph "PPO Training"
        D["Data Loading"]
        E["Rollout Generation"]
        F["Model Updates"]
    end
    
    subgraph "Evaluation Benchmarks"
        G["AIME2024"]
        H["MATH500"]
        I["GPQA Diamond"]
    end
    
    A --> D
    B --> D
    C --> D
    D --> E
    E --> F
    F --> J["Trained Model"]
    J --> G
    J --> H
    J --> I
```

Sources: [README.md:45-47]()

## Data Usage Across Model Sizes

The same training data is used across all model sizes in the Open-Reasoner-Zero ecosystem:

| Model | Dataset Used |
|-------|--------------|
| ORZ-0.5B | Original 57k + Extended 72k (with some using Hard 13k) |
| ORZ-1.5B | Original 57k + Extended 72k (with some using Hard 13k) |
| ORZ-7B | Original 57k + Extended 72k (with some using Hard 13k) |
| ORZ-32B | Original 57k + Extended 72k, plus Hard 13k in annealing stage |

This consistent dataset usage across model sizes enables proper analysis of how scaling affects mathematical reasoning capabilities.

Sources: [README.md:45-47](), [README.md:65-66]()

---

# Page: Single-GPU Training

# Single-GPU Training

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [playground/orz_0p5b_ppo_1gpu.py](playground/orz_0p5b_ppo_1gpu.py)

</details>



## Purpose and Scope

This document provides detailed instructions for training Open-Reasoner-Zero models on a single GPU. While the complete Open-Reasoner-Zero training system is designed to scale across multiple nodes and GPUs, this page specifically focuses on the minimal hardware configuration needed to experiment with the system. For information about distributed training across multiple GPUs or nodes, see [Multi-GPU & Distributed Training](#3.3).

Single-GPU training is primarily applicable to the smaller model variants (specifically the 0.5B parameter model) and is ideal for researchers with limited computational resources or those who want to experiment with the training pipeline before scaling up.

## Hardware Requirements

To run the single-GPU training configuration, you'll need:

- 1 GPU with at least 40GB VRAM (A800/H800 recommended)
- Approximately 64GB system RAM
- Sufficient storage for model checkpoints and datasets

## Single-GPU Training Architecture

The single-GPU training configuration uses a specialized architecture that colocates all components on a single GPU, as opposed to distributing them across multiple GPUs in the standard configuration.

```mermaid
flowchart TD
    subgraph "Single GPU (A800/H800)"
        direction TB
        
        subgraph "Models"
            A["Actor (Policy Model)"]
            C["Critic Model"]
            R["Reference Model"]
        end
        
        subgraph "PPO Components"
            RL["Rollout Generation"]
            RW["Reward Computation"]
            AD["Advantage Calculation"]
            PU["Policy Updates"]
            VU["Value Function Updates"]
        end
        
        subgraph "Memory Management"
            PC["Prefix Caching"]
            ZS["ZeRO-3 Optimization"]
        end
        
        D[("Training Datasets\n- 57k math problems")]
        G["vLLM Engine (TP=1)"]
        
        D --> RL
        A --> RL
        RL --> RW
        C --> RW
        RW --> AD
        R --> AD
        AD --> PU
        PU --> A
        AD --> VU
        VU --> C
        
        PC -.-> RL
        ZS -.-> A
        ZS -.-> C
        G -.-> RL
    end
```

Sources: [playground/orz_0p5b_ppo_1gpu.py:32-45]()

## Configuration Parameters

The single-GPU training configuration uses a specialized set of parameters defined in the `PPOExpConfig` class:

| Parameter Category | Key Parameters | Description |
|--------------------|---------------|-------------|
| Resource Allocation | `total_num_nodes=1`<br>`ref_num_gpus_per_node=1`<br>`actor_num_gpus_per_node=1`<br>`critic_num_gpus_per_node=1`<br>`colocate_all=True` | Configures all components to run on the same GPU |
| Model Settings | `pretrain="Qwen/Qwen2.5-0.5B"`<br>`vllm_tensor_parallel_size=1` | Uses the 0.5B parameter model with no tensor parallelism |
| Training Hyperparameters | `actor_learning_rate=1e-6`<br>`critic_learning_rate=5e-6`<br>`num_episodes=20`<br>`rollout_batch_size=128` | Key PPO training parameters |
| Memory Optimization | `zero_stage=3`<br>`enable_prefix_caching=True` | Optimizations to fit training into limited GPU memory |
| Generation Settings | `generate_max_len=8000`<br>`max_len=8192` | Maximum token lengths for generation and processing |

Sources: [playground/orz_0p5b_ppo_1gpu.py:26-116]()

## PPO Training Process on Single GPU

The single-GPU training process follows the standard PPO algorithm flow but with all components colocated on the same device:

```mermaid
sequenceDiagram
    participant D as "Dataset Loader"
    participant A as "Actor (Policy Model)"
    participant R as "Reference Model"
    participant C as "Critic Model"
    participant PPO as "PPO Trainer"
    
    Note over D,PPO: Training Loop (num_episodes iterations)
    
    loop For each episode
        D->>A: Load batch of math problems
        A->>A: Generate sample solutions (rollout)
        A->>C: Send generated solutions for evaluation
        C->>C: Compute reward scores
        A->>R: Send rollouts for KL divergence calculation
        R->>PPO: Return KL penalties
        C->>PPO: Return reward values
        PPO->>PPO: Compute advantages
        PPO->>A: Update policy (policy_update_steps=1)
        PPO->>C: Update critic (critic_update_steps=12)
        
        alt Every eval_interval episodes
            PPO->>PPO: Run evaluation on test datasets
        end
        
        alt Every save_interval episodes
            PPO->>PPO: Save model checkpoints
        end
    end
```

Sources: [playground/orz_0p5b_ppo_1gpu.py:80-107](), [README.md:131-140]()

## Key System Components

Let's examine the main components of the single-GPU training system and how they interact:

```mermaid
graph TD
    subgraph "Code Components"
        PPOExp["PPOExp Class"]
        PPOExpConfig["PPOExpConfig Class"]
        
        PPOExp -->|"instantiates"| Components
    end
    
    subgraph "Components"
        Trainer["ppo.Trainer"]
        ActorModel["vLLMModel Actor"]
        CriticModel["DeepSpeedModel Critic"]
        RefModel["vLLMModel Reference"]
        DataLoader["Prompt Dataset Loader"]
    end
    
    PPOExpConfig -->|"configures"| Trainer
    Trainer -->|"manages"| ActorModel
    Trainer -->|"manages"| CriticModel
    Trainer -->|"manages"| RefModel
    Trainer -->|"uses"| DataLoader
    
    subgraph "Main Operations"
        Rollout["rollout_generation()"]
        Rewards["compute_rewards()"]
        Advantages["compute_advantages()"]
        PolicyUpdate["update_policy()"]
        CriticUpdate["update_critic()"]
    end
    
    Trainer -->|"calls"| Rollout
    Trainer -->|"calls"| Rewards
    Trainer -->|"calls"| Advantages
    Trainer -->|"calls"| PolicyUpdate
    Trainer -->|"calls"| CriticUpdate
    
    ActorModel -->|"used in"| Rollout
    ActorModel -->|"updated in"| PolicyUpdate
    CriticModel -->|"used in"| Rewards
    CriticModel -->|"updated in"| CriticUpdate
    RefModel -->|"used in"| Advantages
    DataLoader -->|"provides data to"| Rollout
```

Sources: [playground/orz_0p5b_ppo_1gpu.py:118-127]()

## Running Single-GPU Training

To start training the 0.5B model on a single GPU:

1. Ensure you have installed the package:
   ```bash
   pip install -e .
   ```

2. Run the single-GPU training script:
   ```bash
   python -m playground.orz_0p5b_ppo_1gpu
   ```

3. The script will:
   - Create necessary directories for checkpoints, logs, and saved models
   - Load the PPO configuration
   - Initialize the PPO experiment
   - Begin the training process

Sources: [README.md:131-140](), [playground/orz_0p5b_ppo_1gpu.py:118-127]()

## Memory Optimization Techniques

The single-GPU training configuration employs several memory optimization techniques to fit the entire training pipeline within the memory constraints of a single GPU:

1. **Model Colocation**: Setting `colocate_all=True`, `colocate_critic_reward=True`, and `colocate_actor_ref=True` places all model components on the same GPU
   
2. **ZeRO Optimization**: Using `zero_stage=3` enables DeepSpeed's ZeRO Stage 3, which partitions optimizer states, gradients, and parameters
   
3. **Prefix Caching**: Enabling `enable_prefix_caching=True` allows reusing computed attention patterns for prompt prefixes
   
4. **Batch Size Control**: Using small `micro_train_batch_size=1` and `micro_forward_batch_size=1` reduces memory usage during training

Sources: [playground/orz_0p5b_ppo_1gpu.py:41-47](), [playground/orz_0p5b_ppo_1gpu.py:76-88]()

## Checkpoints and Monitoring

### Checkpoint Management

The training process saves checkpoints at regular intervals specified by `save_interval` (default: 50 episodes). Checkpoints are stored in the directory specified by `ckpt_path` (default: "orz_ckpt/{file_name}").

### Training Monitoring

Training progress can be monitored using TensorBoard logs, which are stored in the directory specified by `tensorboard_log_dir` (default: "orz_logs/{file_name}"). To view these logs, run:

```bash
tensorboard --logdir=orz_logs/{file_name}
```

The logs include metrics such as:
- Rewards
- Loss values
- KL divergence
- Training throughput

Sources: [playground/orz_0p5b_ppo_1gpu.py:52-55](), [playground/orz_0p5b_ppo_1gpu.py:96-98]()

## Performance Expectations

When training the 0.5B model on a single A800/H800 GPU:

- Expect training to be slower compared to multi-GPU setups
- The configuration is optimized for the 0.5B model size; larger models may not fit in memory
- The single-GPU configuration uses the same core PPO algorithm as multi-GPU training but with different resource allocation

The Qwen2.5-0.5B model trained using this configuration can still achieve meaningful performance gains in mathematical reasoning capabilities, as evidenced by the training curves shown in the project documentation (Figure 2 in the README).

Sources: [README.md:49-50]()

## Evaluation

Training progress is evaluated at regular intervals specified by `eval_interval` (default: 10 episodes). The evaluation uses three benchmark datasets:

1. Math500
2. AIME2024
3. GPQA Diamond

These evaluations provide insights into how the model's mathematical reasoning capabilities are improving over time.

Sources: [playground/orz_0p5b_ppo_1gpu.py:62-68](), [playground/orz_0p5b_ppo_1gpu.py:96-98]()

---

# Page: Multi-GPU & Distributed Training

# Multi-GPU & Distributed Training

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [playground/orz_1p5b_ppo.py](playground/orz_1p5b_ppo.py)
- [playground/orz_32b_ppo.py](playground/orz_32b_ppo.py)

</details>



## Purpose and Scope

This document provides comprehensive guidance on setting up and configuring multi-GPU and distributed training for Open-Reasoner-Zero models. It covers Ray-based distributed computing architecture, node configuration, GPU allocation strategies, and specific instructions for scaling training from a single GPU to multi-node clusters supporting models of various sizes (0.5B to 32B parameters).

For single-GPU training instructions, see [Single-GPU Training](#3.2). For monitoring training progress and performance metrics, see [Performance Monitoring](#3.4).

## Distributed Training Architecture

Open-Reasoner-Zero uses a distributed architecture powered by Ray to efficiently scale training across multiple nodes and GPUs. The system is designed to distribute different components (actor, critic, reference model) across available hardware resources while maintaining efficient communication.

```mermaid
flowchart TD
    subgraph "Distributed Training Architecture"
        A["Master Node<br>Controller"] --> B["Node Management<br>ray.init()"]
        A --> C["Training Orchestration<br>PPOExp"]
        
        B --> D["Worker Node 1"]
        B --> E["Worker Node 2"]
        B --> F["Worker Node N"]
        
        C --> G["Actor Placement"]
        C --> H["Critic Placement"]
        C --> I["Reference Model<br>Placement"]
        C --> J["Reward Model<br>Placement"]
        
        G --> K["vLLM Engines<br>tensor_parallel_size"]
        
        subgraph "Components Per Node"
            L["Actor GPUs"]
            M["Critic GPUs"]
            N["Reference Model GPUs"]
            O["Reward Model GPUs"]
        end
        
        D --> L
        D --> M
        D --> N
        D --> O
    end
```

Sources: [README.md:106-124](), [playground/orz_32b_ppo.py:5-17](), [playground/orz_1p5b_ppo.py:5-14]()

## Setting Up Multi-Node Training

The distributed training setup follows a master-worker pattern where one node acts as the master (or head) node while others join as workers.

### Basic Setup Process

1. Start Ray on the master node
2. Join worker nodes to the Ray cluster
3. Run the training script from the master node

```mermaid
sequenceDiagram
    participant Master as "Master Node"
    participant Worker1 as "Worker Node 1"
    participant Worker2 as "Worker Node 2"
    participant WorkerN as "Worker Node N"
    
    Master->>Master: "ray start --head"
    Note over Master: Ray initialized with head address
    
    Master-->>Worker1: Share head address 
    Master-->>Worker2: Share head address
    Master-->>WorkerN: Share head address
    
    Worker1->>Worker1: "ray start --address='<ip>:<port>'"
    Worker2->>Worker2: "ray start --address='<ip>:<port>'"
    WorkerN->>WorkerN: "ray start --address='<ip>:<port>'"
    
    Note over Master,WorkerN: Ray cluster formed
    
    Master->>Master: "python -m playground.orz_Xb_ppo"
    Note over Master,WorkerN: Training distributed across cluster
```

Sources: [README.md:108-127](), [playground/orz_32b_ppo.py:5-16]()

## Resource Configuration Parameters

Open-Reasoner-Zero provides flexible configuration options to allocate resources based on model size and available hardware. The key parameters controlling resource allocation are defined in the `PPOExpConfig` class.

### Key Configuration Parameters

| Parameter | Description | Example (32B model) |
|-----------|-------------|-------------------|
| `train_num_nodes_per_group` | Number of nodes per training group | 32 |
| `actor_num_nodes` | Nodes allocated for actor model | 32 |
| `actor_num_gpus_per_node` | GPUs per node for actor model | 1 |
| `critic_num_nodes` | Nodes allocated for critic model | 32 |
| `critic_num_gpus_per_node` | GPUs per node for critic model | 1 |
| `ref_num_nodes` | Nodes allocated for reference model | 32 |
| `ref_num_gpus_per_node` | GPUs per node for reference model | 1 |
| `vllm_num_engines` | Number of vLLM engines | 16 |
| `vllm_tensor_parallel_size` | Tensor parallelism degree | 4 |
| `colocate_actor_ref` | Colocate actor and reference models | True |
| `colocate_critic_reward` | Colocate critic and reward models | True |
| `colocate_all` | Colocate all components | False/True (model-dependent) |
| `zero_stage` | DeepSpeed ZeRO optimization level | 3 |

Sources: [playground/orz_32b_ppo.py:46-62](), [playground/orz_1p5b_ppo.py:43-58]()

## Component Placement Strategies

The system offers several strategies for placing components across available hardware resources. These strategies can be customized based on model size and hardware capabilities.

```mermaid
flowchart TD
    subgraph "Component Placement Strategies"
        A["colocate_all = True<br>All Components Share GPUs"] --- B["Full Colocation<br>Smaller Models"]
        C["colocate_all = False<br>Separate Component Placement"] --- D["Distributed Components<br>Larger Models"]
        
        E["colocate_actor_ref = True"] --- F["Actor & Reference<br>Share GPUs"]
        G["colocate_critic_reward = True"] --- H["Critic & Reward<br>Share GPUs"]
        
        I["vllm_tensor_parallel_size"] --- J["Model Sharding<br>Across GPUs"]
    end
```

Sources: [playground/orz_32b_ppo.py:52-58](), [playground/orz_1p5b_ppo.py:52-56]()

## Model-Specific Configurations

Open-Reasoner-Zero includes pre-configured training scripts for different model sizes, each with optimized settings for distributed training.

### 32B Model Configuration

The 32B model uses a highly distributed setup spread across 16 nodes:

- Separate placement for actor, critic, and reference model components
- 32 nodes per training group
- Tensor parallelism with `vllm_tensor_parallel_size = 4`
- 16 vLLM engines

Commands:
```bash
# On master node
ray start --head
# On each worker node
ray start --address='<master-node-ip>:<master-node-port>'
# Back on master node
python -m playground.orz_32b_ppo
```

Sources: [README.md:106-127](), [playground/orz_32b_ppo.py:46-62]()

### 7B Model Configuration

The 7B model uses a 4-node configuration:

- Similar to 32B but with fewer nodes
- Resource allocation appropriately scaled for the smaller model

Commands:
```bash
# On master node
ray start --head
# On each worker node
ray start --address='<master-node-ip>:<master-node-port>'
# Back on master node
python -m playground.orz_7b_ppo
```

Sources: [README.md:147-157]()

### 1.5B Model Configuration

The 1.5B model uses a 2-node configuration:

- Colocated components (`colocate_all = True`)
- Tensor parallelism size of 1
- vLLM engines equal to total node count

Commands:
```bash
# On master node
ray start --head
# On worker node
ray start --address='<master-node-ip>:<master-node-port>'
# Back on master node
python -m playground.orz_1p5b_ppo
```

Sources: [README.md:163-171](), [playground/orz_1p5b_ppo.py:43-56]()

### 0.5B Model Configuration

The 0.5B model can be trained on a single node:

```bash
# Single node, multiple GPUs
python -m playground.orz_0p5b_ppo

# Single GPU option
python -m playground.orz_0p5b_ppo_1gpu
```

Sources: [README.md:133-140]()

## Training Pipeline for Distributed Execution

The PPO training pipeline distributes various tasks across the available nodes and GPUs. Each component plays a specific role in the distributed training process.

```mermaid
flowchart TD
    subgraph "Distributed PPO Training Pipeline"
        A["PPOExp<br>Master Controller"] --> B["Data Loading"]
        A --> C["Rollout Generation"]
        A --> D["Reward Computation"]
        A --> E["Policy Update"]
        A --> F["Critic Update"]
        A --> G["Model Evaluation"]
        
        subgraph "Component Distribution"
            H["Actor Model<br>actor_num_nodes GPUs"]
            I["Critic Model<br>critic_num_nodes GPUs"]
            J["Reference Model<br>ref_num_nodes GPUs"]
            K["vLLM Engines<br>inference acceleration"]
        end
        
        C --> H
        D --> I
        D --> J
        C --> K
        E --> H
        F --> I
    end
```

Sources: [playground/orz_32b_ppo.py:132-142](), [playground/orz_1p5b_ppo.py:129-138]()

## Scaling Strategy

Open-Reasoner-Zero uses a scaling strategy that adapts resource allocation based on model size. The general principles are:

1. Larger models (32B) use more nodes with specialized component placement
2. Medium models (7B) use a balanced approach with fewer nodes
3. Smaller models (1.5B, 0.5B) can use colocated components on fewer nodes
4. The smallest model (0.5B) can run on a single GPU

| Model Size | Recommended Nodes | Colocation Strategy | Tensor Parallel Size |
|------------|-------------------|---------------------|----------------------|
| 32B        | 16                | Partial (actor-ref, critic-reward) | 4 |
| 7B         | 4                 | Partial (model-dependent) | Model-dependent |
| 1.5B       | 2                 | Full (all components) | 1 |
| 0.5B       | 1                 | Full (all components) | 1 |

Sources: [README.md:133-157](), [playground/orz_32b_ppo.py:46-62](), [playground/orz_1p5b_ppo.py:43-58]()

## DeepSpeed Integration

Open-Reasoner-Zero leverages DeepSpeed for efficient training of large models. Key DeepSpeed configurations include:

- ZeRO stage 3 optimization (`zero_stage = 3`)
- Adam optimizer offloading (`adam_offload`)
- Micro batch sizes for training and forward passes

These optimizations help manage memory usage and improve training efficiency, especially for larger models.

Sources: [playground/orz_32b_ppo.py:61-62](), [playground/orz_1p5b_ppo.py:57-58]()

## Performance Considerations

When running distributed training, consider these factors for optimal performance:

1. **GPU Memory Utilization**: Set `gpu_memory_utilization` appropriately for your hardware
2. **Batch Sizes**: Adjust `rollout_batch_size`, `micro_rollout_batch_size`, `micro_train_batch_size` based on available memory
3. **Tensor Parallelism**: Larger models benefit from higher `vllm_tensor_parallel_size`
4. **Colocation Strategy**: Choose appropriate colocation based on model size and hardware
5. **Network Bandwidth**: Ensure sufficient network bandwidth between nodes for efficient communication

Sources: [playground/orz_32b_ppo.py:92-99](), [playground/orz_1p5b_ppo.py:92-99](), [playground/orz_32b_ppo.py:126](), [playground/orz_1p5b_ppo.py:122]()

## Troubleshooting

Common issues in distributed training and their solutions:

| Issue | Possible Cause | Solution |
|-------|---------------|----------|
| Ray initialization failure | Incorrect IP/port, firewall issues | Check network connectivity, ensure ports are open |
| Out of memory errors | Too large batch size, insufficient GPU memory | Reduce batch sizes, increase `zero_stage`, enable `adam_offload` |
| Slow training | Inefficient component placement | Adjust colocation strategy, optimize tensor parallelism |
| Node disconnection | Network issues, process crashes | Ensure stable network, monitor node health |

Sources: [README.md:106-157]()

---

# Page: Performance Monitoring

# Performance Monitoring

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [figure/train_curve.png](figure/train_curve.png)

</details>



## Purpose and Scope

This document provides detailed information about monitoring the training progress and performance of Open-Reasoner-Zero models. It covers tracking key metrics during training, visualizing results, and diagnosing performance issues. For information about running evaluations on trained models, see [Running Evaluations](#4.2).

## Overview of Monitoring Infrastructure

Open-Reasoner-Zero implements a comprehensive monitoring system to track training progress across various model sizes (0.5B to 32B). The monitoring infrastructure is designed to work with both single-GPU and distributed multi-node training environments.

```mermaid
flowchart TD
    subgraph "Performance Monitoring Architecture"
        A["PPOTrainer"] --> B["Training Metrics"]
        A --> C["Evaluation Metrics"]
        A --> D["System Metrics"]
        
        B --> E["Logging System"]
        C --> E
        D --> E
        
        E --> F["Console Output"]
        E --> G["TensorBoard"]
        E --> H["Checkpoint Metrics"]
    end
```

Sources: [README.md:45-51]()

## Key Monitored Metrics

The Open-Reasoner-Zero training pipeline tracks several categories of metrics to provide comprehensive insights into model performance.

### Training Progress Metrics

| Metric | Description | Importance |
|--------|-------------|------------|
| **Train Reward** | Average reward value during training | High |
| **Response Length** | Average length of model responses | Medium |
| **KL Divergence** | Measures how much policy deviates from reference model | High |
| **Policy Loss** | Loss value for policy updates | High |
| **Value Loss** | Loss value for critic model updates | High |
| **Learning Rate** | Current learning rate after any scheduler adjustments | Medium |

### Evaluation Metrics

| Metric | Description | Importance |
|--------|-------------|------------|
| **AIME2024 Score** | Performance on AIME2024 benchmark | High |
| **MATH500 Score** | Performance on MATH500 benchmark | High |
| **GPQA Diamond Score** | Performance on GPQA Diamond benchmark | High |

### System Performance Metrics

| Metric | Description | Importance |
|--------|-------------|------------|
| **Samples/Second** | Training throughput | High |
| **GPU Memory Usage** | Memory consumption per GPU | High |
| **Step Time** | Time taken per training step | Medium |
| **Rollout Time** | Time spent in generating samples | Medium |

Sources: [README.md:47-51]()

## Monitoring Training Progress

Open-Reasoner-Zero provides real-time monitoring of training progress through console output and visualization tools. The system architecture integrates monitoring at various stages of the training pipeline.

```mermaid
sequenceDiagram
    participant Controller as "PPO Controller"
    participant Actor as "Actor Process"
    participant Critic as "Critic Process"
    participant Logger as "Logging System"
    
    Controller->>Actor: Request Rollout
    Actor->>Controller: Return Rollout Stats
    Controller->>Critic: Compute Rewards & Values
    Critic->>Controller: Return Reward/Value Stats
    Controller->>Controller: Update Policy & Value
    Controller->>Logger: Log Metrics
    
    Note over Logger: Aggregates metrics across<br/>all processes/nodes
    
    Logger->>Logger: Process & Filter Metrics
    Logger-->>Controller: Display on Console
    Logger-->>Controller: Save to TensorBoard
    Logger-->>Controller: Store with Checkpoints
```

Sources: [README.md:106-126]()

## Console Output Monitoring

During training, the master node displays real-time metrics in the console. This is particularly useful for monitoring distributed training across multiple nodes.

The console output displays:
- Current training step and epoch
- Learning rates for policy and value models
- Recent reward statistics
- KL divergence from reference model
- Evaluation scores on benchmark datasets
- System throughput metrics (samples/second)

For multi-node distributed training, monitoring happens on the master node that initiated the training process:

```
# On master node
python -m playground.orz_32b_ppo
```

Sources: [README.md:108-126]()

## Monitoring Different Model Sizes

Each model size has specific monitoring considerations due to differences in computational requirements and training configurations.

### ORZ-0.5B Monitoring

For the smallest model, monitoring can be performed directly on a single GPU, making it ideal for quick experiments and debugging.

```
python -m playground.orz_0p5b_ppo_1gpu
```

The training progress is visible in the terminal output without needing to aggregate logs from multiple nodes.

### ORZ-32B Monitoring

For the largest model, monitoring involves aggregating metrics across 16 nodes. The master node consolidates and displays the most important metrics:

```
# On master node after starting Ray
python -m playground.orz_32b_ppo
```

Sources: [README.md:105-126](), [README.md:132-139]()

## Debug Mode Monitoring

Open-Reasoner-Zero includes a special debug mode that provides more detailed monitoring for development and troubleshooting purposes:

```
DEBUG_MODE=True python -m playground.orz_14m_ppo_mini
```

In debug mode, additional metrics and more frequent logging help identify issues during development.

Sources: [README.md:177-185]()

## Visualizing Training Curves

Training progress can be visualized through training curves that show key metrics over time. Two critical metrics for monitoring are train reward and response length, which provide insights into model improvement.

```mermaid
graph LR
    subgraph "Training Performance Visualization"
        A["Training Steps"] --> B["Train Reward Curve"]
        A --> C["Response Length Curve"]
        A --> D["KL Divergence Curve"]
        A --> E["Evaluation Score Curves"]
        
        B --> F["Performance Insights"]
        C --> F
        D --> F
        E --> F
        
        F --> G["Training Decision Points"]
        G -->|"Continue Training"| H["More Steps"]
        G -->|"Adjust Hyperparameters"| I["Modified Settings"]
        G -->|"Complete Training"| J["Final Model"]
    end
```

Sources: [README.md:47-51]()

## Monitoring Scale-Up Effects

One of the key aspects to monitor is how performance scales with model size. The Open-Reasoner-Zero framework allows tracking of metrics across different model sizes (0.5B, 1.5B, 7B, 32B) to observe scaling effects.

Training curves demonstrate consistent scalability across model sizes, with larger models generally achieving higher rewards and producing longer responses. Interestingly, the 32B model shows some fluctuations in response length without negatively impacting training stability.

Sources: [README.md:49-51]()

## Evaluation During Training

Periodic evaluation on benchmark datasets provides crucial information about model performance improvements. The system automatically evaluates models on:

- AIME2024
- MATH500
- GPQA Diamond

Evaluation results are logged alongside training metrics, allowing for correlation between training progress and real-world performance.

Sources: [README.md:45-47]()

## Performance Optimization Guidance

Monitoring not only tracks progress but also guides optimization decisions. Based on monitored metrics, potential actions include:

1. **Continuing training** if rewards are still increasing steadily
2. **Adjusting hyperparameters** if training stalls or becomes unstable
3. **Switching to hard data** for an "annealing" stage to boost performance on difficult problems (e.g., the 13k hard data set improved AIME2024 scores from ~41% to ~48%)
4. **Ending training** when performance plateaus across multiple evaluations

Sources: [README.md:63-66]()

## Checkpoint-Based Performance Tracking

Performance metrics are stored with model checkpoints, enabling comprehensive analysis of model evolution over time. Each checkpoint includes:

- Model weights
- Optimizer state
- Performance metrics at that point
- Sample responses to evaluation problems

This allows researchers to compare models at different training stages and make informed decisions about which checkpoint to use for deployment.

Sources: [README.md:105-126]()

## Multi-Node Monitoring Considerations

When training with multiple nodes (especially for larger models), monitoring requires special attention to ensure all nodes are performing as expected.

```mermaid
flowchart TD
    subgraph "Multi-Node Monitoring"
        A["Master Node<br>ray start --head"] --> B["Monitoring Dashboard"]
        C["Worker Node 1<br>ray start --address"] --> A
        D["Worker Node 2<br>ray start --address"] --> A
        E["Worker Node N<br>ray start --address"] --> A
        
        B --> F["Training Progress"]
        B --> G["Node Performance"]
        B --> H["Resource Utilization"]
        
        F --> I["Aggregate Metrics"]
        G --> J["Node-Specific Issues"]
        H --> K["Bottleneck Detection"]
    end
```

The Ray dashboard provides additional monitoring capabilities for distributed training, including per-node resource utilization and task execution statistics.

Sources: [README.md:106-111]()

## Hard Data Annealing Monitoring

During the "annealing" stage using hard data, special attention should be paid to monitoring the performance on benchmark datasets, particularly AIME2024. This stage typically shows significant improvements in solving challenging problems.

When switching to training with [hard 13k data](https://github.com/Open-Reasoner-Zero/Open-Reasoner-Zero/blob/main/data/orz_math_13k_collection_hard.json), monitor for:

1. Potential temporary drops in overall reward before improvement
2. Significant gains on hard evaluation benchmarks
3. Changes in the distribution of response lengths

Sources: [README.md:63-66]()

## Summary

Performance monitoring in Open-Reasoner-Zero provides comprehensive insights into training progress, model performance, and system efficiency. By carefully monitoring key metrics during training, researchers can optimize training processes, identify issues early, and make data-driven decisions to achieve superior mathematical reasoning capabilities in their models.

---

# Page: Evaluation

# Evaluation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ORZ_paper.pdf](ORZ_paper.pdf)
- [README.md](README.md)

</details>



This document provides a technical overview of Open-Reasoner-Zero's evaluation methodology, benchmarks, and system architecture. The evaluation system is designed to assess the mathematical reasoning capabilities of policy models at various stages of training and post-training. For detailed instructions on running evaluations, see [Running Evaluations](#4.2).

## Evaluation Overview

The Open-Reasoner-Zero evaluation system measures model performance on mathematical reasoning tasks using standardized benchmark datasets. Evaluation occurs both during training (to monitor progress) and after training (to assess final model quality).

```mermaid
flowchart LR
    A["Policy Model"] --> B["Evaluation Engine"]
    C["Evaluation Datasets"] --> B
    B --> D["Performance Metrics"]
    D --> E["Training Pipeline Feedback"]
    D --> F["Final Model Assessment"]
    
    subgraph "Benchmark Datasets"
        G["Math500"]
        H["AIME2024"]
        I["GPQA Diamond"]
    end
    
    C --- G
    C --- H
    C --- I
```

Sources: [README.md:43-47]()

## Evaluation Methodology

Open-Reasoner-Zero employs a standardized evaluation approach across all model sizes (0.5B, 1.5B, 7B, and 32B). Performance is measured by generating multiple responses for each problem and calculating the accuracy rate.

### Key Metrics

- **Accuracy**: Percentage of correctly solved problems
- **Response sampling**: 16 responses per problem for reliable assessment
- **Training progress tracking**: Regular evaluation during training to create performance curves

```mermaid
sequenceDiagram
    participant PM as "Policy Model"
    participant EE as "Evaluation Engine"
    participant ED as "Evaluation Dataset"
    participant M as "Metrics Calculator"
    
    PM->>EE: Model checkpoint
    ED->>EE: Test problems
    EE->>EE: Generate 16 responses per problem
    EE->>M: Responses
    M->>M: Calculate accuracy
    M->>PM: Performance feedback
```

Sources: [README.md:45-47]()

## Benchmark Datasets

Open-Reasoner-Zero uses three primary benchmark datasets to evaluate mathematical reasoning capabilities:

| Dataset | Description | Difficulty | Focus Areas |
|---------|-------------|------------|-------------|
| Math500 | 500 mathematical problems covering diverse areas | Medium-High | Algebra, Calculus, Probability |
| AIME2024 | American Invitational Mathematics Examination questions | Very High | Advanced competition mathematics |
| GPQA Diamond | Most challenging subset of GPQA | Extremely High | Graduate-level physics and mathematics |

The evaluation datasets are carefully selected to provide a comprehensive assessment of mathematical reasoning abilities across different difficulty levels.

```mermaid
graph TD
    subgraph "Benchmark Hierarchy"
        A["Mathematical Reasoning Assessment"]
        A --> B["Math500<br>(Medium-High Difficulty)"]
        A --> C["AIME2024<br>(Very High Difficulty)"]
        A --> D["GPQA Diamond<br>(Extremely High Difficulty)"]
    end
```

Sources: [README.md:43-47](), [README.md:66]()

## Evaluation System Architecture

The evaluation system integrates with the broader Open-Reasoner-Zero architecture, particularly the training pipeline. Evaluation results drive the training process by providing feedback on model performance.

```mermaid
flowchart TD
    subgraph "Open-Reasoner-Zero Evaluation System"
        A["Policy Model<br>Checkpoint"] --> B["vLLM Inference Engine"]
        C["Evaluation Datasets"] --> D["Data Loader"]
        D --> E["Test Problem Generator"]
        E --> B
        B --> F["Response Generator<br>(16 responses/problem)"]
        F --> G["Accuracy Calculator"]
        G --> H["Performance Metrics"]
        H --> I["Training Feedback Loop"]
        H --> J["Model Comparison"]
    end
    
    subgraph "Integration Points"
        K["PPO Training Pipeline"]
        L["Model Selection"]
        M["Checkpoint Management"]
    end
    
    I --- K
    J --- L
    H --- M
```

Sources: [README.md:45-47](), [README.md:43-47]()

## Performance Results

The evaluation system has demonstrated the impressive mathematical reasoning capabilities of Open-Reasoner-Zero models across different sizes.

### Key Findings

- ORZ-32B achieves superior performance on AIME2024, MATH500, and GPQA Diamond compared to equivalent models
- Performance scales with model size, with larger models consistently outperforming smaller ones
- Hard data mining through an "annealing" stage improves AIME2024 performance from ~41% to ~48%

```mermaid
gantt
    title "Relative Performance Scale (Conceptual)"
    dateFormat X
    axisFormat %s
    
    section "Math500"
        ORZ-0.5B  : 0, 25
        ORZ-1.5B  : 0, 40
        ORZ-7B    : 0, 60
        ORZ-32B   : 0, 75
    
    section "AIME2024"
        ORZ-0.5B  : 0, 10
        ORZ-1.5B  : 0, 20
        ORZ-7B    : 0, 35
        ORZ-32B   : 0, 48
    
    section "GPQA Diamond"
        ORZ-0.5B  : 0, 5
        ORZ-1.5B  : 0, 15
        ORZ-7B    : 0, 25
        ORZ-32B   : 0, 40
```

Sources: [README.md:66](), [README.md:45-47]()

## Evaluation Process Flow

The following diagram illustrates the step-by-step process of evaluating Open-Reasoner-Zero models:

```mermaid
flowchart LR
    A["Load Policy Model"] --> B["Load Evaluation Dataset"]
    B --> C["Create vLLM Engine"]
    C --> D["Generate Responses<br>(16 per problem)"]
    D --> E["Calculate Accuracy"]
    E --> F["Record Metrics"]
    F --> G["Update Training<br>(if during training)"]
    
    subgraph "Model Selection"
        H["ORZ-0.5B"]
        I["ORZ-1.5B"]
        J["ORZ-7B"]
        K["ORZ-32B"]
    end
    
    H -.-> A
    I -.-> A
    J -.-> A
    K -.-> A
```

Sources: [README.md:45-47]()

## Evaluation During Training

Open-Reasoner-Zero regularly evaluates models during training to track progress and guide the training process. This continuous evaluation helps identify when models are improving or plateauing.

```mermaid
stateDiagram-v2
    [*] --> "Start Training"
    "Start Training" --> "Train N Steps"
    "Train N Steps" --> "Save Checkpoint"
    "Save Checkpoint" --> "Run Evaluation"
    "Run Evaluation" --> "Record Metrics"
    "Record Metrics" --> "Continue Training?"
    
    "Continue Training?" --> "Train N Steps" : Yes
    "Continue Training?" --> "Final Evaluation" : No
    "Final Evaluation" --> [*]
```

Sources: [README.md:47-50]()

## Relationship to Training Pipeline

The evaluation system is tightly integrated with the PPO training pipeline, providing crucial feedback that guides the reinforcement learning process.

```mermaid
flowchart TD
    subgraph "PPO Training Pipeline"
        A["Data Preparation"] --> B["Rollout Generation"]
        B --> C["Compute Rewards"]
        C --> D["Update Policy"]
        D --> E["Evaluation Checkpoint"]
        E --> F["Continue Training?"]
        F -->|"Yes"| B
        F -->|"No"| G["Final Model"]
    end
    
    subgraph "Evaluation System"
        H["Load Checkpoint"] --> I["Run Benchmarks"]
        I --> J["Calculate Metrics"]
        J --> K["Update Training Records"]
    end
    
    E --> H
    K --> F
```

Sources: [README.md:43-50]()

## Data Mining from Evaluations

Evaluation results not only measure model performance but also inform data selection for further training, particularly for hard data mining:

```mermaid
flowchart LR
    A["First Stage Training"] --> B["Evaluation"]
    B --> C["Identify Hard Problems"]
    C --> D["Create Hard Dataset"]
    D --> E["Second Stage 'Annealing' Training"]
    E --> F["Final Evaluation"]
    
    subgraph "Hard Data Mining Result"
        G["AIME2024: 41% → 48%"]
    end
    
    F --- G
```

Sources: [README.md:66](), [README.md:91-93]()

---

# Page: Evaluation Datasets

# Evaluation Datasets

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [data/eval_data/aime2024.json](data/eval_data/aime2024.json)
- [data/eval_data/gpqa_diamond.json](data/eval_data/gpqa_diamond.json)
- [data/eval_data/math500.json](data/eval_data/math500.json)

</details>



## Purpose and Scope

This document provides a detailed description of the benchmark datasets used for evaluating Open-Reasoner-Zero models. It covers the structure, format, and characteristics of each evaluation dataset, as well as how they are integrated into the evaluation pipeline. For information about running evaluations on these datasets, see [Running Evaluations](#4.2).

## Overview of Evaluation Datasets

Open-Reasoner-Zero uses multiple established benchmark datasets to evaluate model performance on mathematical reasoning and problem-solving tasks. These datasets serve as standardized measures to assess and compare the capabilities of different model variants.

```mermaid
flowchart LR
    subgraph "Evaluation Datasets"
        AIME["AIME2024<br>Advanced Math Competition"]
        MATH500["Math500<br>Diverse Math Problems"]
        GPQA["GPQA Diamond<br>Graduate-level Problems"]
    end
    
    subgraph "Evaluation Process"
        ModelInference["Model Inference"]
        ResponseEvaluation["Response Evaluation"]
        PerformanceMetrics["Performance Metrics"]
    end
    
    AIME --> ModelInference
    MATH500 --> ModelInference
    GPQA --> ModelInference
    
    ModelInference --> ResponseEvaluation
    ResponseEvaluation --> PerformanceMetrics
    
    PerformanceMetrics --> TrainingFeedback["Training Feedback Loop"]
```

The primary evaluation datasets in Open-Reasoner-Zero are:

1. **AIME2024** - Problems from the American Invitational Mathematics Examination
2. **Math500** - A diverse collection of mathematical problems
3. **GPQA Diamond** - Graduate-level problems across multiple scientific disciplines

These datasets are stored in the `data/eval_data` directory and are formatted as JSON files.

Sources: [README.md:43-47](), [README.md:66-66]()

## Evaluation Dataset Structure

Each evaluation dataset follows a consistent JSON structure that enables standardized processing during evaluation:

```mermaid
classDiagram
    class "Dataset" {
        Array~Problem~ problems
    }
    
    class "Problem" {
        Array~Message~ prompt
        String final_answer
        Object choices (optional)
    }
    
    class "Message" {
        String from
        String value
    }
    
    class "Choices" {
        String A
        String B
        String C
        String D
        ...
    }
    
    Dataset --> "many" Problem
    Problem --> "one or more" Message
    Problem --> "optional" Choices
```

In this structure:
- Each dataset contains multiple problems
- Each problem includes a prompt (the question) and the expected answer
- For multiple-choice questions, a `choices` object maps option letters to their content

Sources: [data/eval_data/aime2024.json:1-271](), [data/eval_data/gpqa_diamond.json:1-1096]()

## AIME2024 Dataset

The AIME2024 dataset contains problems from the American Invitational Mathematics Examination, a prestigious competition for high school students. These problems require advanced problem-solving skills and mathematical reasoning.

### Structure and Format

Each AIME2024 problem is structured as follows:

```json
{
  "prompt": [
    {
      "from": "user",
      "value": "[Mathematical problem text]"
    }
  ],
  "final_answer": "[Expected numerical answer]"
}
```

### Sample Problems

AIME2024 problems typically have numerical answers and cover topics such as:

- Number theory
- Geometry
- Combinatorics
- Probability
- Algebra

Example problem:
```
Among the $900$ residents of Aimeville, there are $195$ who own a diamond ring, $367$ who own a set of golf clubs, and $562$ who own a garden spade. In addition, each of the $900$ residents owns a bag of candy hearts. There are $437$ residents who own exactly two of these things, and $234$ residents who own exactly three of these things. Find the number of residents of Aimeville who own all four of these things.
```
Expected answer: `73`

Sources: [data/eval_data/aime2024.json:1-271]()

## GPQA Diamond Dataset

The GPQA Diamond dataset features graduate-level problems spanning multiple scientific fields, with a focus on physics, chemistry, biology, and astronomy. These problems require deep domain knowledge and complex reasoning.

### Structure and Format

GPQA Diamond problems are formatted as multiple-choice questions:

```json
{
  "prompt": [
    {
      "from": "user",
      "value": "[Scientific problem text]"
    }
  ],
  "final_answer": "[Correct option letter]",
  "choices": {
    "A": "[Option A text]",
    "B": "[Option B text]",
    "C": "[Option C text]",
    "D": "[Option D text]"
  }
}
```

### Sample Problems

GPQA Diamond includes challenging questions across various scientific domains:

- Astrophysics and cosmology
- Quantum mechanics
- Organic chemistry
- Molecular biology
- Electromagnetic theory

Example problem:
```
Among the following exoplanets, which one has the highest density?

a) An Earth-mass and Earth-radius planet.
b) A planet with 2 Earth masses and a density of approximately 5.5 g/cm^3.
c) A planet with the same composition as Earth but 5 times more massive than Earth.
d) A planet with the same composition as Earth but half the mass of Earth.

A. d
B. a
C. b
D. c
```
Expected answer: `D`

Sources: [data/eval_data/gpqa_diamond.json:1-1096]()

## Math500 Dataset

The Math500 dataset is a comprehensive collection of diverse mathematical problems designed to test various aspects of mathematical reasoning. While the file for Math500 wasn't included in the provided information, it is referenced in the system diagrams and README.

### Expected Structure

Based on the pattern of other evaluation datasets, Math500 likely follows a similar JSON structure:

```json
{
  "prompt": [
    {
      "from": "user",
      "value": "[Mathematical problem text]"
    }
  ],
  "final_answer": "[Expected answer]"
}
```

The Math500 dataset likely covers a broad range of mathematical topics and difficulty levels to provide a comprehensive evaluation of model capabilities.

Sources: [README.md:43-47]()

## Integration with Training and Evaluation Pipeline

The evaluation datasets are integrated into the PPO training pipeline and used to assess model performance throughout the training process and for final evaluation.

```mermaid
flowchart TD
    subgraph "Evaluation Datasets"
        AIME["AIME2024"]
        MATH500["Math500"]
        GPQA["GPQA Diamond"]
    end
    
    subgraph "Evaluation Pipeline"
        EvalModule["EvaluationModule"]
        ModelGen["Model Generation<br>16 Responses per Problem"]
        AnswerExtract["Answer Extraction"]
        Metrics["Calculate Metrics<br>Accuracy, Success Rate"]
    end
    
    subgraph "Models"
        PolicyModels["Policy Models<br>0.5B/1.5B/7B/32B"]
    end
    
    AIME --> EvalModule
    MATH500 --> EvalModule
    GPQA --> EvalModule
    
    EvalModule --> ModelGen
    PolicyModels --> ModelGen
    ModelGen --> AnswerExtract
    AnswerExtract --> Metrics
    
    Metrics --> TrainingFeedback["Training Feedback Loop"]
    Metrics --> PerformanceReport["Performance Reports"]
```

Key aspects of the evaluation process:

1. **Periodic Evaluation**: Models are evaluated at regular intervals during training to track progress
2. **Multiple Responses**: For each problem, the model generates multiple responses (16 as noted in the README)
3. **Performance Tracking**: Results are tracked and displayed in training curves
4. **Training Feedback**: Evaluation results inform the training process, such as the "annealing" stage that used hard data to improve AIME2024 performance

Sources: [README.md:43-47](), [README.md:66-66]()

## Performance Benchmarks

Based on the Open-Reasoner-Zero paper and README, the models achieve impressive results on the evaluation datasets:

| Model | AIME2024 | Math500 | GPQA Diamond |
|-------|----------|---------|--------------|
| ORZ-32B (Initial) | ~41% | *Not specified* | *Not specified* |
| ORZ-32B (After annealing) | ~48% | *Not specified* | *Not specified* |

The README notes that "Open-Reasoner-Zero-32B achieves superior performance on AIME2024, MATH500, and the GPQA Diamond benchmark while demonstrating remarkable efficiency—requiring only a tenth of the training steps, compared to DeepSeek-R1-Zero pipeline."

Sources: [README.md:33-40](), [README.md:66-66]()

## Using Evaluation Datasets in the System

Evaluation datasets are used at different stages of the model development lifecycle:

1. **During Training**: Regular evaluation on benchmark datasets guides the training process
2. **Model Selection**: Performance on evaluation datasets helps select the best model checkpoints
3. **Final Evaluation**: Comprehensive assessment of fully trained models
4. **Research Analysis**: Comparing performance across model sizes and training approaches

The evaluation results are particularly important for tracking scaling behaviors across different model sizes (0.5B, 1.5B, 7B, and 32B) as shown in the training curves included in the README.

Sources: [README.md:43-51]()

Sources: [README.md:43-51]()

---

# Page: Running Evaluations

# Running Evaluations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [playground/orz_32b_ppo.py](playground/orz_32b_ppo.py)

</details>



This page provides step-by-step instructions for evaluating trained Open-Reasoner-Zero models. Evaluations assess a model's mathematical reasoning capabilities using standardized benchmarks. For information about evaluation datasets, see [Evaluation Datasets](#4.1).

## Evaluation Overview

Evaluations in Open-Reasoner-Zero serve two key purposes:
1. **Training-time evaluation**: Periodically assessing model performance during training to track progress
2. **Post-training evaluation**: Comprehensive assessment of final model capabilities

```mermaid
flowchart TD
    subgraph "Evaluation Process"
        A["Model<br>Policy/Actor"] --> B["Benchmark Datasets"]
        B --> C["Generate Responses<br>to Math Problems"]
        C --> D["Score Responses<br>for Correctness"]
        D --> E["Compute Metrics<br>by Dataset"]
        E --> F["Report Results"]
    end
    
    subgraph "Evaluation Datasets"
        G["Math500"]
        H["AIME2024"]
        I["GPQA Diamond"]
    end
    
    G --> B
    H --> B
    I --> B
```

Sources: [playground/orz_32b_ppo.py:77-83]()

## Configuring Evaluations in Training

Evaluations are integrated into the PPO training pipeline and run at specified intervals. You can configure evaluation parameters in your training script.

### Key Configuration Parameters

| Parameter | Description | Default Value |
|-----------|-------------|--------------|
| `enable_eval` | Toggle evaluations during training | `True` |
| `eval_interval` | Number of training epochs between evaluations | `10` |
| `eval_prompt_data` | List of evaluation dataset files | `math500.json`, `aime2024.json`, `gpqa_diamond.json` |
| `n_samples_per_prompt` | Number of responses generated per evaluation question | `64` |

Sources: [playground/orz_32b_ppo.py:111-113](), [playground/orz_32b_ppo.py:77-83]()

### Configuration Example

In the training configuration file:

```mermaid
graph TD
    subgraph "PPOExpConfig Class"
        A["enable_eval = True"] --> B["Activates Evaluation"]
        C["eval_interval = 10"] --> D["Run Eval Every 10 Episodes"]
        E["eval_prompt_data = ListConfig([...]"] --> F["Specifies Benchmark Files"]
    end
```

Sources: [playground/orz_32b_ppo.py:111-113](), [playground/orz_32b_ppo.py:77-83]()

## Running Evaluations During Training

During PPO training, evaluations are automatically performed at the specified intervals if `enable_eval` is set to `True`. The process integrates into the standard training flow.

```mermaid
sequenceDiagram
    participant Trainer as "PPO Trainer"
    participant Actor as "Actor Model"
    participant DataLoader as "Evaluation DataLoader"
    participant Evaluator as "Evaluation Process"
    participant TB as "TensorBoard Logger"
    
    Note over Trainer: Training Episode n
    Trainer->>Trainer: Check if episode % eval_interval == 0
    
    alt Evaluation Triggered
        Trainer->>DataLoader: Load evaluation datasets
        DataLoader-->>Trainer: Evaluation prompts
        Trainer->>Actor: Generate responses
        Actor-->>Trainer: Model outputs
        Trainer->>Evaluator: Score responses
        Evaluator-->>Trainer: Evaluation metrics
        Trainer->>TB: Log metrics
        Note over TB: Metrics stored in<br>tensorboard_log_dir
    end
    
    Note over Trainer: Continue Training
```

Sources: [playground/orz_32b_ppo.py:111-113]()

## Evaluation Generation Parameters

When generating responses for evaluation, several parameters control the generation process:

| Parameter | Description | Default Value |
|-----------|-------------|--------------|
| `generate_max_len` | Maximum token length for generated responses | `8000` |
| `temperature` | Sampling temperature for response diversity | `1.0` |
| `top_p` | Nucleus sampling parameter | `1.0` |
| `top_k` | Top-k sampling parameter (disabled if -1) | `-1` |
| `stop` | List of stop sequences to end generation | `["User:", "Human:", "Assistant:", "</answer>"]` |

Sources: [playground/orz_32b_ppo.py:114-121]()

## Evaluation Output and Metrics

Evaluation results are available in two formats:

1. **Console Output**: Results are logged to the console during training
2. **TensorBoard**: Detailed metrics are saved to the specified `tensorboard_log_dir`

```mermaid
graph TD
    subgraph "Evaluation Metrics"
        A["Accuracy"] --> A1["Percentage of correct answers"]
        B["Average Score"] --> B1["Mean score across all problems"]
        C["Dataset-specific Metrics"] --> C1["Math500 score"]
        C --> C2["AIME2024 score"]
        C --> C3["GPQA Diamond score"]
    end
```

Sources: [README.md:45-47]()

## Running Standalone Evaluations

To evaluate a model outside the training loop, follow these steps:

1. **Prepare the model**: Load your trained model (or a Hugging Face model)
2. **Prepare evaluation datasets**: Ensure you have the evaluation datasets in the expected format
3. **Run the evaluation script**: Execute the evaluation with appropriate parameters

### Evaluation System Components

```mermaid
flowchart LR
    subgraph "Standalone Evaluation System"
        A["Trained<br>Policy Model"] --> B["vLLM<br>Inference Engine"]
        B --> C["Evaluation<br>Runner"]
        D["Evaluation<br>Datasets"] --> C
        C --> E["Results<br>Processor"]
        E --> F["Output<br>Reports"]
    end
    
    subgraph "Model Sources"
        G["Local Checkpoint"]
        H["Hugging Face<br>Open-Reasoner-Zero Models"]
    end
    
    G --> A
    H --> A
```

Sources: [README.md:187-194]()

## Interpreting Evaluation Results

The key metrics to focus on when interpreting evaluation results:

| Benchmark | Description | Interpretation |
|-----------|-------------|----------------|
| Math500 | 500 challenging mathematics problems | Higher percentage indicates better general math capability |
| AIME2024 | American Invitational Mathematics Examination 2024 | Higher score indicates advanced math reasoning ability |
| GPQA Diamond | Subset of challenging GPQA problems | Higher score demonstrates physics problem-solving capability |

The README shows evaluation performance curves during training, which are useful for understanding how model performance evolves over time.

Sources: [README.md:45-47]()

## Best Practices

1. **Multiple Samples**: Use `n_samples_per_prompt=16` or higher for more reliable evaluation results
2. **Regular Evaluation**: Evaluate models frequently during training to catch performance trends early
3. **Consistent Settings**: Use the same generation parameters for evaluating different models to ensure fair comparison
4. **Hardware Requirements**: Evaluations require similar compute resources as inference - plan accordingly

Sources: [README.md:45-47]()

## Troubleshooting

Common issues when running evaluations:

1. **Memory Errors**: Reduce `generate_max_len` or batch size if you encounter memory issues
2. **Slow Evaluation**: Reduce `n_samples_per_prompt` for faster but less reliable evaluations
3. **Missing Datasets**: Ensure all evaluation datasets are in the correct location

Sources: [README.md:89-96]()

---

# Page: Deployment & Inference

# Deployment & Inference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This page covers how to deploy and perform inference with the trained Open-Reasoner-Zero models. It focuses on practical methods for using both policy and critic models, optimizing inference performance, and setting up deployment environments. For information about model evaluation, see [Evaluation](#4), and for training methods, see [Training Pipeline](#3).

## Model Types Available for Inference

Open-Reasoner-Zero provides two types of models that can be deployed for different purposes:

1. **Policy Models** - These are the primary models used for generating mathematical reasoning responses
2. **Critic Models** - These are used for evaluating response quality and can be utilized in production systems for response filtering

All models are available in four different sizes: 0.5B, 1.5B, 7B, and 32B parameters.

```mermaid
graph TD
    subgraph "Available Models"
        A["Policy Models"] --> A1["ORZ-0.5B Policy"]
        A --> A2["ORZ-1.5B Policy"]
        A --> A3["ORZ-7B Policy"]
        A --> A4["ORZ-32B Policy"]
        
        B["Critic Models"] --> B1["ORZ-0.5B Critic"]
        B --> B2["ORZ-1.5B Critic"]
        B --> B3["ORZ-7B Critic"]
        B --> B4["ORZ-32B Critic"]
    end
    
    subgraph "Deployment Methods"
        C["Transformers"] 
        D["vLLM"]
        E["Ray Multi-Node"]
    end
    
    A --> C
    A --> D
    A --> E
    B --> C
```

Sources: [README.md:187-193]()

## Loading Models for Inference

### Policy Models

Policy models can be loaded using either the Transformers library or vLLM for optimized inference:

#### Using Transformers

```python
from transformers import AutoModelForCausalLM, AutoTokenizer

# Replace model_name with the specific size you want to use
model_name = "Open-Reasoner-Zero/Open-Reasoner-Zero-7B"
tokenizer = AutoTokenizer.from_pretrained(model_name)
model = AutoModelForCausalLM.from_pretrained(model_name)

# Create a prompt using the chat template
prompt = "Solve the following problem step by step: Find all values of x such that 2x^3 - 3x^2 - 12x + 8 = 0."
inputs = tokenizer([prompt], return_tensors="pt")

# Generate the output
generated_ids = model.generate(
    inputs["input_ids"],
    max_new_tokens=2048,
    temperature=0.1,
)
response = tokenizer.decode(generated_ids[0], skip_special_tokens=True)
print(response)
```

#### Using vLLM for Optimized Inference

vLLM provides significant performance improvements through PagedAttention and optimized KV cache handling:

```python
from vllm import LLM, SamplingParams

# Replace model_name with the specific size you want to use
model_name = "Open-Reasoner-Zero/Open-Reasoner-Zero-7B"
llm = LLM(model=model_name, tensor_parallel_size=4)  # Adjust TP size based on available GPUs

sampling_params = SamplingParams(
    temperature=0.1,
    max_tokens=2048,
)

# Create a prompt
prompt = "Solve the following problem step by step: Find all values of x such that 2x^3 - 3x^2 - 12x + 8 = 0."

# Generate the output using vLLM
outputs = llm.generate([prompt], sampling_params)
response = outputs[0].outputs[0].text
print(response)
```

Sources: [README.md:187-193]()

### Critic Models

Critic models can be loaded in a similar way to how they're used in training:

```python
from transformers import AutoModelForCausalLM, AutoTokenizer

# Replace model_name with the specific size you want to use
model_name = "Open-Reasoner-Zero/Open-Reasoner-Zero-Critic-7B"
tokenizer = AutoTokenizer.from_pretrained(model_name)
model = AutoModelForCausalLM.from_pretrained(model_name)

# To get a value score for a generated response, follow similar pattern as in training code
```

Sources: [README.md:192-193]()

## Deployment Architecture

The deployment architecture for Open-Reasoner-Zero models varies based on the model size and performance requirements. Here's an overview of the different deployment options:

```mermaid
flowchart TD
    subgraph "Deployment Options"
        A["Single GPU Deployment"] --> A1["Small Models (0.5B/1.5B)"]
        A --> A2["Lower Throughput Requirements"]
        
        B["Multi-GPU Deployment"] --> B1["Medium/Large Models (7B/32B)"]
        B --> B2["Higher Throughput"]
        B --> B3["Tensor Parallelism"]
        
        C["Multi-Node Deployment"] --> C1["Very Large Models (32B+)"]
        C --> C2["High Throughput Production"]
    end
    
    subgraph "Components"
        D["vLLM Engine"]
        E["Ray Framework"]
        F["Continuous Batching"]
    end
    
    A1 -.-> D
    B1 -.-> D
    B1 -.-> E
    B3 -.-> D
    C1 -.-> D
    C1 -.-> E
    D -.-> F
```

Sources: [README.md:126-156]()

### Single GPU Deployment

For smaller models like ORZ-0.5B and ORZ-1.5B, deployment on a single GPU is feasible. This is particularly appropriate for development, testing, or applications with lower throughput requirements.

Example configuration for single GPU deployment using vLLM:

```python
from vllm import LLM, SamplingParams

# For 0.5B or 1.5B models
model_name = "Open-Reasoner-Zero/Open-Reasoner-Zero-0.5B"
llm = LLM(
    model=model_name,
    tensor_parallel_size=1,  # Use single GPU
    gpu_memory_utilization=0.9,  # Control memory usage
)

# Set up a simple API
from fastapi import FastAPI
app = FastAPI()

@app.post("/generate")
async def generate(request: dict):
    prompt = request["prompt"]
    sampling_params = SamplingParams(
        temperature=0.1,
        max_tokens=2048,
    )
    outputs = llm.generate([prompt], sampling_params)
    return {"response": outputs[0].outputs[0].text}
```

Sources: [README.md:130-140]()

### Multi-GPU Deployment with Tensor Parallelism

For larger models (7B/32B), tensor parallelism is essential for efficient inference. vLLM's tensor parallelism capabilities allow splitting the model across multiple GPUs on a single node:

```python
from vllm import LLM, SamplingParams

# For 7B or 32B models
model_name = "Open-Reasoner-Zero/Open-Reasoner-Zero-7B"
llm = LLM(
    model=model_name,
    tensor_parallel_size=4,  # Split model across 4 GPUs
    gpu_memory_utilization=0.9,
)

# The rest of the API setup remains the same
```

Sources: [README.md:144-156]()

### Multi-Node Deployment

For high-throughput production environments or very large models, multi-node deployment using Ray is recommended:

```mermaid
graph TD
    subgraph "Multi-Node vLLM Deployment"
        A["Master Node<br>ray start --head"] --- B["Worker Node 1<br>ray start --address"]
        A --- C["Worker Node 2<br>ray start --address"]
        A --- D["Worker Node N<br>ray start --address"]
    end
    
    subgraph "vLLM Configuration"
        E["vLLM Engine"]
        F["Model Shards"]
        G["Request Router"]
    end
    
    A --> G
    G --> E
    E --> F
    B -.-> F
    C -.-> F
    D -.-> F
    
    subgraph "Client Requests"
        H["HTTP Clients"] --> G
    end
```

Setting up multi-node deployment requires:

1. Starting Ray on the head node:
   ```bash
   ray start --head
   ```

2. Starting Ray on worker nodes:
   ```bash
   ray start --address='<master-node-ip>:<master-node-port>'
   ```

3. Launching the vLLM server with Ray:
   ```python
   import ray
   from vllm.ray import serve

   # Initialize Ray (if not already connected)
   if not ray.is_initialized():
       ray.init(address="auto")
       
   # Deploy the model
   serve.deploy(
       "Open-Reasoner-Zero/Open-Reasoner-Zero-32B",
       tensor_parallel_size=8,
       per_device_batch_size=16,
       max_parallel_requests=32,
   )
   ```

Sources: [README.md:106-114]()

## Inference Optimization

Optimizing inference performance is crucial for production deployments. Here are key techniques supported by the Open-Reasoner-Zero infrastructure:

### Continuous Batching

vLLM supports continuous batching, which allows dynamically adding new requests to an ongoing batch, significantly improving throughput:

```python
# This is automatically enabled in vLLM
llm = LLM(
    model="Open-Reasoner-Zero/Open-Reasoner-Zero-7B",
    tensor_parallel_size=4,
    max_num_batched_tokens=4096,  # Controls max batch size
    max_num_seqs=64,  # Maximum number of concurrent sequences
)
```

### Quantization

For memory-constrained environments, quantized models can be used:

```python
from vllm import LLM, SamplingParams, QuantizationConfig

# Setup 4-bit quantization
quantization_config = QuantizationConfig(
    quantization_method="awq",  # or "gptq"
    bits=4,
)

# Load model with quantization
llm = LLM(
    model="Open-Reasoner-Zero/Open-Reasoner-Zero-7B",
    quantization_config=quantization_config,
    tensor_parallel_size=2,  # Can use fewer GPUs due to reduced memory requirements
)
```

### Efficient Memory Management

Proper GPU memory management is essential for high-performance inference:

```python
llm = LLM(
    model="Open-Reasoner-Zero/Open-Reasoner-Zero-7B",
    gpu_memory_utilization=0.85,  # Reserve some memory for other operations
    enforce_eager=False,  # Disable eager mode for better optimization
    max_model_len=8192,   # Maximum context length
)
```

## Handling Mathematical Inputs and Outputs

Since Open-Reasoner-Zero specializes in mathematical reasoning, properly formatting inputs and parsing outputs is important:

### Input Formatting Best Practices

1. Clearly specify when step-by-step reasoning is desired
2. Format mathematical expressions properly
3. Include context for complex problems

Example:

```python
prompt = """Solve the following problem step by step:

A sphere has a volume of 36π cubic centimeters. Find the surface area of the sphere.
"""
```

### Output Parsing for Mathematical Solutions

For applications that need to extract the final answer from a detailed step-by-step solution:

```python
import re

def extract_final_answer(solution_text):
    """Extract the final answer from a step-by-step solution."""
    # Common patterns for final answers
    patterns = [
        r"Therefore,?\s+the\s+(?:final\s+)?answer\s+is\s+(.*?)\.(?:\s|$)",
        r"Thus,?\s+(?:we\s+get\s+)?(?:the\s+)?(?:final\s+)?(?:answer|result)\s+(?:is\s+)?(.*?)\.(?:\s|$)",
        r"(?:In\s+conclusion|So|Hence),?\s+(?:the\s+)?(?:answer|value)\s+(?:is\s+)?(.*?)\.(?:\s|$)",
    ]
    
    for pattern in patterns:
        match = re.search(pattern, solution_text)
        if match:
            return match.group(1).strip()
    
    # If no pattern matches, return the last sentence as a fallback
    sentences = solution_text.split('.')
    if sentences:
        return sentences[-2].strip()  # -2 because the last element might be empty after split
    
    return None
```

## Integration Examples

### Web Application Integration

```python
from fastapi import FastAPI, Request
from vllm import LLM, SamplingParams
import uvicorn
import json

app = FastAPI()
llm = LLM(model="Open-Reasoner-Zero/Open-Reasoner-Zero-7B", tensor_parallel_size=4)

@app.post("/solve")
async def solve_problem(request: Request):
    data = await request.json()
    problem = data.get("problem", "")
    
    prompt = f"Solve the following problem step by step: {problem}"
    
    sampling_params = SamplingParams(
        temperature=0.1,
        max_tokens=2048,
    )
    
    outputs = llm.generate([prompt], sampling_params)
    solution = outputs[0].outputs[0].text
    
    return {"solution": solution}

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000)
```

### Batch Processing System

```python
import pandas as pd
from vllm import LLM, SamplingParams
import concurrent.futures

def process_batch(problems, model_name, tensor_parallel_size=4):
    llm = LLM(model=model_name, tensor_parallel_size=tensor_parallel_size)
    
    prompts = [f"Solve the following problem step by step: {problem}" for problem in problems]
    
    sampling_params = SamplingParams(
        temperature=0.1,
        max_tokens=2048,
    )
    
    outputs = llm.generate(prompts, sampling_params)
    solutions = [output.outputs[0].text for output in outputs]
    
    return solutions

def process_large_dataset(problems_df, model_name, batch_size=100):
    results = []
    
    # Process in batches
    for i in range(0, len(problems_df), batch_size):
        batch = problems_df.iloc[i:i+batch_size]["problem"].tolist()
        solutions = process_batch(batch, model_name)
        results.extend(solutions)
    
    return results
```

## Performance Benchmarks

The following table shows approximate inference performance metrics for different model sizes:

| Model Size | GPU Configuration | Throughput (tokens/s) | Latency (first token) | Memory Usage |
|------------|-------------------|----------------------|----------------------|--------------|
| 0.5B       | 1x A100           | ~2500                | ~20ms                | ~3 GB        |
| 1.5B       | 1x A100           | ~1800                | ~30ms                | ~6 GB        |
| 7B         | 2x A100 (TP=2)    | ~1200                | ~60ms                | ~20 GB       |
| 32B        | 8x A100 (TP=8)    | ~800                 | ~150ms               | ~80 GB       |

*Note: These are approximate values and may vary based on specific hardware configurations and inference parameters.*

## Troubleshooting Common Issues

1. **Out of Memory Errors**
   - Reduce batch size
   - Increase tensor parallelism
   - Try model quantization
   - Reduce maximum sequence length

2. **Slow First Token Generation**
   - Use KV cache warming
   - Pre-load models before inference requests
   - Consider using smaller models for time-sensitive applications

3. **Quality Issues with Mathematical Reasoning**
   - Try temperature values between 0.05-0.2
   - Ensure clear problem formatting
   - For critical applications, use the critic model to evaluate multiple candidate solutions

## Conclusion

The Open-Reasoner-Zero models provide powerful mathematical reasoning capabilities that can be deployed using standard frameworks like Transformers and vLLM. The deployment architecture can be scaled from single-GPU setups for smaller models to multi-node configurations for high-throughput production environments.

For applications requiring mathematical reasoning capabilities, these models offer an open-source alternative to proprietary systems, with flexible deployment options to meet various infrastructure constraints and performance requirements.

---

# Page: Setup & Installation

# Setup & Installation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docker/Dockerfile](docker/Dockerfile)

</details>



This document provides detailed instructions for setting up the Open-Reasoner-Zero environment, including system requirements, installation methods, and configuration. For information about training specific models once installed, see [Training Pipeline](#3), and for deploying trained models, see [Deployment & Inference](#5).

## System Requirements

Before installing Open-Reasoner-Zero, ensure your system meets the following requirements:

### Hardware Requirements

The hardware requirements vary significantly depending on which model size you intend to train:

| Model Size | Minimum GPU Configuration | Recommended Setup |
|------------|--------------------------|-------------------|
| 0.5B       | Single A800/H800 GPU (80GB) | Single node with 8x A800/H800 GPUs |
| 1.5B       | 2x A800/H800 GPUs (80GB) | 2 nodes with 8x A800/H800 GPUs each |
| 7B         | 4x A800/H800 GPUs (80GB) | 4 nodes with 8x A800/H800 GPUs each |
| 32B        | 16x A800/H800 GPUs (80GB) | 16 nodes with 8x A800/H800 GPUs each |

### Software Requirements

- **Operating System**: Ubuntu 20.04 or newer
- **NVIDIA Drivers**: Version 535 or newer
- **CUDA**: Version 12.1 or newer
- **Python**: Version 3.10 or newer
- **Docker** (recommended): Version 24.0 or newer

Sources: [README.md:98-99](), [docker/Dockerfile:1]()

## Installation Methods

Open-Reasoner-Zero can be installed using either Docker (recommended) or pip. Docker provides a consistent environment with all dependencies pre-configured.

### Docker Installation (Recommended)

The Docker installation method ensures a consistent environment with all dependencies correctly configured.

#### Building the Docker Image

1. Clone the repository:
   ```bash
   git clone https://github.com/Open-Reasoner-Zero/Open-Reasoner-Zero.git
   cd Open-Reasoner-Zero
   ```

2. Build the Docker image:
   ```bash
   cd docker
   docker build -t open-reasoner-zero .
   ```

3. Run the container:
   ```bash
   docker run --gpus all -it --rm \
     -v $(pwd):/workspace \
     open-reasoner-zero
   ```

### Pip Installation

For development or when Docker is not available, you can install Open-Reasoner-Zero directly using pip:

1. Clone the repository:
   ```bash
   git clone https://github.com/Open-Reasoner-Zero/Open-Reasoner-Zero.git
   cd Open-Reasoner-Zero
   ```

2. Install the package:
   ```bash
   pip install -e .
   ```

3. Install required dependencies:
   ```bash
   pip install ray==2.40.0 deepspeed==0.16.0 vllm==0.6.5 transformers==4.48.1 peft
   ```

Sources: [README.md:100-103](), [docker/Dockerfile:19-28]()

## Docker Environment

The Docker environment provides a pre-configured setup with all necessary dependencies for Open-Reasoner-Zero.

### Docker Environment Architecture

```mermaid
flowchart TD
    subgraph "Docker Container"
        A["NVIDIA PyTorch Base Image<br>nvcr.io/nvidia/pytorch:24.02-py3"]
        B["System Dependencies<br>SSH, Build Tools, etc."]
        C["Python Libraries<br>ray, deepspeed, vllm, etc."]
        D["NCCL Configuration<br>/etc/nccl.conf"]
        E["DeepSpeed Patches<br>parameter_offload.py<br>partitioned_param_coordinator.py"]
        F["Open-Reasoner-Zero Code<br>Mounted from Host"]
    end
    
    A --> B
    B --> C
    C --> D
    D --> E
    E --> F
    
    subgraph "Host System"
        G["NVIDIA GPUs"]
        H["Host Filesystem"]
    end
    
    G -.-> A
    H -.-> F
```

The Docker container includes:

- NVIDIA PyTorch base image with CUDA support
- System dependencies for building and running the code
- Python libraries including Ray (2.40.0), DeepSpeed (0.16.0), and vLLM (0.6.5)
- Configurations for NCCL (for multi-GPU communication)
- Patches for DeepSpeed to fix bugs
- Mounted volume for the Open-Reasoner-Zero code

Sources: [docker/Dockerfile:1-44]()

## Distributed Training Setup

For models larger than 0.5B, distributed training across multiple nodes is required. The Open-Reasoner-Zero system uses Ray for distributed computing.

### Ray Cluster Architecture

```mermaid
flowchart TD
    subgraph "Ray Cluster Setup"
        A["Master Node<br>ray start --head"]
        B["Worker Node 1<br>ray start --address"]
        C["Worker Node 2<br>ray start --address"]
        D["Worker Node N<br>ray start --address"]
        
        A <--> B
        A <--> C
        A <--> D
    end
    
    subgraph "Training Components"
        E["PPO Training Controller<br>on Master Node"]
        F["Actor Processes<br>across nodes"]
        G["Critic Processes<br>across nodes"]
        H["Reference Model<br>across nodes"]
        I["vLLM Engines<br>for inference"]
    end
    
    A --> E
    E --> F
    E --> G
    E --> H
    E --> I
    
    F -.-> B
    F -.-> C
    F -.-> D
    G -.-> B
    G -.-> C
    G -.-> D
```

### Setting Up a Ray Cluster

1. On the master node, start the Ray head:
   ```bash
   ray start --head
   ```
   This will output information including an address in the format `<master-node-ip>:<master-node-port>`.

2. On each worker node, join the cluster:
   ```bash
   ray start --address='<master-node-ip>:<master-node-port>'
   ```
   Replace `<master-node-ip>:<master-node-port>` with the address from the head node.

3. Run the training script on the master node:
   ```bash
   python -m playground.orz_32b_ppo  # For 32B model
   # OR for other model sizes:
   # python -m playground.orz_7b_ppo       # For 7B model
   # python -m playground.orz_1p5b_ppo     # For 1.5B model
   # python -m playground.orz_0p5b_ppo     # For 0.5B model (multi-node)
   # python -m playground.orz_0p5b_ppo_1gpu # For 0.5B model (single GPU)
   ```

Sources: [README.md:106-170]()

## Model-Specific Setup Requirements

Different model sizes have different resource requirements and setup instructions.

### Model Size Requirements

| Model | Script Path | Nodes Required | GPUs Per Node | Minimum GPU Memory |
|-------|-------------|----------------|--------------|-------------------|
| 0.5B (single GPU) | `playground.orz_0p5b_ppo_1gpu` | 1 | 1 | 80GB |
| 0.5B (multi-GPU) | `playground.orz_0p5b_ppo` | 1 | 8 | 80GB |
| 1.5B | `playground.orz_1p5b_ppo` | 2 | 8 | 80GB |
| 7B | `playground.orz_7b_ppo` | 4 | 8 | 80GB |
| 32B | `playground.orz_32b_ppo` | 16 | 8 | 80GB |

### Training Script Architecture

```mermaid
graph TD
    subgraph "Training Scripts"
        A["playground.orz_0p5b_ppo_1gpu<br>Single GPU Training"]
        B["playground.orz_0p5b_ppo<br>Multi-GPU Training"]
        C["playground.orz_1p5b_ppo<br>Distributed Training (2 nodes)"]
        D["playground.orz_7b_ppo<br>Distributed Training (4 nodes)"]
        E["playground.orz_32b_ppo<br>Distributed Training (16 nodes)"]
    end
    
    subgraph "Required Base Models"
        F["Qwen/Qwen2.5-0.5B"]
        G["Qwen/Qwen2.5-1.5B"]
        H["Qwen/Qwen2.5-7B"]
        I["Qwen/Qwen2.5-32B"]
    end
    
    A --> F
    B --> F
    C --> G
    D --> H
    E --> I
    
    subgraph "System Components"
        J["Ray Controller"]
        K["Actor Processes"]
        L["Critic Processes"]
        M["vLLM Inference Engine"]
        N["DeepSpeed Training"]
    end
    
    A -.-> N
    B -.-> J
    B -.-> K
    B -.-> L
    B -.-> M
    B -.-> N
    
    C -.-> J
    C -.-> K
    C -.-> L
    C -.-> M
    C -.-> N
    
    D -.-> J
    D -.-> K
    D -.-> L
    D -.-> M
    D -.-> N
    
    E -.-> J
    E -.-> K
    E -.-> L
    E -.-> M
    E -.-> N
```

Sources: [README.md:105-170]()

## Debug Mode Setup

For development and debugging purposes, Open-Reasoner-Zero provides a debug mode that can be enabled using an environment variable.

### Setting Up Debug Mode

To run in debug mode, set the `DEBUG_MODE` environment variable to `True` before running the training script:

```bash
DEBUG_MODE=True python -m playground.orz_14m_ppo_mini  # Debug with small model
# OR
DEBUG_MODE=True python -m playground.orz_7b_ppo  # Debug with 7B model
```

Debug mode uses smaller batch sizes and fewer iterations, making it suitable for testing changes to the codebase without requiring the full computational resources.

Sources: [README.md:174-185]()

## Data Setup

Open-Reasoner-Zero requires specific datasets for training. These datasets are included in the repository under the `data` directory.

### Available Datasets

1. **Original 57k dataset**: `data/orz_math_57k_collected.json`
   - Collected from sources including AIME (up to 2023), MATH, Numina-Math, and Tulu3 MATH

2. **Extended 72k dataset**: `data/orz_math_72k_collection_extended.json`
   - Cleaned from OpenR1-Math-220k

3. **Hard 13k dataset**: `data/orz_math_13k_collection_hard.json`
   - Mined from the first stage of ORZ-32B training

These datasets are automatically loaded by the training scripts and do not require additional setup.

Sources: [README.md:87-95]()

## Verification

After installation, you can verify that the environment is set up correctly by running a simple test.

### Testing the Installation

1. Verify the Ray installation:
   ```bash
   python -c "import ray; ray.init()"
   ```

2. Verify the DeepSpeed installation:
   ```bash
   python -c "import deepspeed; print(deepspeed.__version__)"
   ```

3. Verify the vLLM installation:
   ```bash
   python -c "import vllm; print(vllm.__version__)"
   ```

4. Run a minimal training script:
   ```bash
   DEBUG_MODE=True python -m playground.orz_14m_ppo_mini
   ```

If all these steps complete without errors, your Open-Reasoner-Zero environment is correctly set up.

## Troubleshooting Common Issues

### CUDA/GPU Issues

- **Error**: "CUDA error: no kernel image is available for execution on the device"
  - **Solution**: Ensure your NVIDIA drivers are compatible with the CUDA version used in the Docker container. Update your drivers if necessary.

### Ray Cluster Issues

- **Error**: "ConnectionError: Failed to connect to the Redis instance"
  - **Solution**: Make sure the Ray head node is running and the address provided to worker nodes is correct.

- **Error**: "Connection refused" when workers try to connect to the head node
  - **Solution**: Check firewall settings to ensure the Ray ports (default 6379, 10001, and others) are open between nodes.

### Out of Memory Errors

- **Error**: "CUDA out of memory"
  - **Solution**: Reduce batch sizes or model sizes, or use more GPUs. For the 32B model, ensure you have the recommended number of nodes and GPUs.

## Next Steps

After setting up the Open-Reasoner-Zero environment, you can proceed to:

- Training models using the PPO pipeline, see [Training Pipeline](#3)
- Evaluating trained models, see [Evaluation](#4)
- Deploying models for inference, see [Deployment & Inference](#5)

---

# Page: Docker Environment

# Docker Environment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docker/Dockerfile](docker/Dockerfile)
- [docker/nccl.conf](docker/nccl.conf)

</details>



## Overview and Purpose

This page provides a comprehensive guide to the Docker environment used in the Open-Reasoner-Zero project. The Docker container provides a consistent, reproducible environment for training and evaluating Open-Reasoner-Zero models across various hardware configurations, from single-GPU setups to multi-node distributed systems.

The Docker environment encapsulates all dependencies required for the PPO training pipeline, including GPU libraries, distributed computing frameworks, optimization tools, and model-specific requirements.

For information on how to set up a development environment without Docker, see [Development Setup](#6.2).

Sources: [README.md:97-99]()

## Docker Container Architecture

The following diagram illustrates the key components included in the Docker environment and how they relate to the Open-Reasoner-Zero training system:

```mermaid
flowchart TD
    subgraph "Docker Container"
        A["NVIDIA PyTorch Base<br>nvcr.io/nvidia/pytorch:24.02-py3"]
        
        subgraph "ML Libraries"
            B["PyTorch/CUDA"]
            C["Transformers 4.48.1"]
            D["DeepSpeed 0.16.0"]
            E["vLLM 0.6.5"]
            F["flash-attn"]
            G["Ray 2.40.0"]
        end
        
        subgraph "System Utilities"
            H["SSH Server"]
            I["Network Tools"]
            J["Build Tools"]
            K["Java Runtime/JDK"]
        end
        
        subgraph "Configurations"
            L["NCCL Config"]
            M["DeepSpeed Fixes"]
            N["Timezone (CST)"]
        end
    end
    
    subgraph "Mount Points"
        O["Code Repository<br>/workspace/"]
        P["Model Checkpoints"]
        Q["Training Data"]
    end
    
    A --> B
    A --> H
    B --> C
    B --> D
    B --> E
    B --> F
    B --> G
    A --> J
    A --> K
    A --> L
    A --> M
    A --> N
    
    O -.-> A
    P -.-> A
    Q -.-> A
```

Sources: [docker/Dockerfile:1-44](), [README.md:97-99]()

## Base Image and Key Components

The Docker environment is built on the NVIDIA PyTorch container image, with specific versions of components chosen for compatibility and performance:

| Component | Version/Description | Purpose |
|-----------|---------------------|---------|
| Base Image | `nvcr.io/nvidia/pytorch:24.02-py3` | NVIDIA-optimized PyTorch with CUDA support |
| PyTorch | Included in base image | Deep learning framework |
| Transformers | 4.48.1 | Hugging Face library for LLM operations |
| Ray | 2.40.0 | Distributed computing framework |
| DeepSpeed | 0.16.0 | Optimization library for efficient training |
| vLLM | 0.6.5 | High-performance inference engine |
| Flash Attention | Latest | Efficient attention implementation |

Sources: [docker/Dockerfile:1-25]()

## NCCL Configuration for Distributed Training

The Docker environment includes preconfigured NCCL (NVIDIA Collective Communications Library) settings that optimize GPU communication for distributed training scenarios. These settings are particularly important for multi-node training of larger models (7B and 32B).

```mermaid
flowchart TD
    subgraph "NCCL Configuration"
        A["IB Settings<br>NCCL_IB_*"]
        B["Debug Settings<br>NCCL_DEBUG"]
        C["Network Interface<br>NCCL_SOCKET_IFNAME"]
        D["Timeout/Retry<br>NCCL_IB_TIMEOUT<br>NCCL_IB_RETRY_CNT"]
    end
    
    subgraph "Impact on Training"
        E["Optimized GPU Communication"]
        F["Improved Multi-Node Performance"]
        G["Reduced Training Time"]
    end
    
    A --> E
    B --> E
    C --> E
    D --> E
    E --> F
    F --> G
```

Sources: [docker/nccl.conf:1-12]()

## Integration with Training Pipeline

The Docker environment is designed to integrate seamlessly with the PPO training pipeline across different model sizes:

```mermaid
flowchart LR
    subgraph "Docker Environment"
        A["Container Runtime"]
    end
    
    subgraph "Model Training"
        B["0.5B Training<br>orz_0p5b_ppo.py"]
        C["1.5B Training<br>orz_1p5b_ppo.py"]
        D["7B Training<br>orz_7b_ppo.py"]
        E["32B Training<br>orz_32b_ppo.py"]
    end
    
    subgraph "Distribution Modes"
        F["Single GPU<br>orz_0p5b_ppo_1gpu.py"]
        G["Single Node<br>8 GPUs"]
        H["Multi-Node<br>Ray Cluster"]
    end
    
    A --> B
    A --> C
    A --> D
    A --> E
    
    B --> F
    B --> G
    C --> G
    C --> H
    D --> H
    E --> H
```

Sources: [README.md:98-171]()

## Using the Docker Environment

### Building the Docker Image

To build the Docker image, navigate to the `docker` directory and run:

```bash
cd docker
docker build -t open-reasoner-zero:latest .
```

### Running the Container

For single-node training:

```bash
docker run --gpus all -it \
  -v /path/to/repo:/workspace \
  -v /path/to/data:/workspace/data \
  open-reasoner-zero:latest
```

For multi-node training, run the container on each node, ensuring network connectivity between containers.

Sources: [docker/Dockerfile:1-44](), [README.md:98-171]()

## Environment Variables

The Docker environment supports the following environment variables for customizing training:

| Variable | Description | Default |
|----------|-------------|---------|
| `DEBUG_MODE` | Enables debug settings for faster iteration | `False` |
| `MAX_JOBS` | Controls the number of parallel jobs for compilation | `8` |

Example usage:

```bash
DEBUG_MODE=True python -m playground.orz_0p5b_ppo_mini
```

Sources: [docker/Dockerfile:3-4](), [README.md:174-185]()

## Distributed Training Setup

The Docker environment is designed to support Ray-based distributed training. The following diagram illustrates how multiple Docker containers interact in a distributed setting:

```mermaid
graph TD
    subgraph "Master Node"
        A["Docker Container<br>ray start --head"]
        B["Training Controller<br>orz_*_ppo.py"]
    end
    
    subgraph "Worker Node 1"
        C["Docker Container<br>ray start --address"]
    end
    
    subgraph "Worker Node 2"
        D["Docker Container<br>ray start --address"]
    end
    
    subgraph "Worker Node N"
        E["Docker Container<br>ray start --address"]
    end
    
    A <--> C
    A <--> D
    A <--> E
    B -- "Controls" --> A
```

Sources: [README.md:106-126]()

## DeepSpeed Integration

The Docker environment includes fixed versions of DeepSpeed files to address known issues. These fixes ensure stable training, particularly for larger models:

1. Parameter offload manager: `parameter_offload.py`
2. Partitioned parameter coordinator: `partitioned_param_coordinator.py`

Sources: [docker/Dockerfile:40-41]()

## Performance Considerations

When using the Docker environment, consider the following to optimize performance:

1. The container is optimized for NVIDIA A100/H100 GPUs
2. Memory utilization is maximized by co-locating training and generation tasks
3. Network performance is critical for multi-node training
4. The container includes optimization libraries such as Flash Attention and DeepSpeed

Sources: [README.md:82-84](), [docker/Dockerfile:16-25]()

## Troubleshooting

### Common Issues

1. **NCCL Communication Problems**: Verify that the NCCL configuration matches your hardware setup
2. **Ray Cluster Connection Failures**: Ensure all nodes can communicate over the network
3. **Out of Memory Errors**: Consider using a model size appropriate for your GPU configuration

### Debug Mode

For rapid iteration during development, use the debug mode:

```bash
DEBUG_MODE=True python -m playground.orz_0p5b_ppo_mini
```

This uses smaller models and datasets for quicker feedback cycles.

Sources: [README.md:174-185]()

---

# Page: Development Setup

# Development Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.flake8](.flake8)
- [.gitignore](.gitignore)
- [docker/Dockerfile](docker/Dockerfile)

</details>



This page provides guidelines and instructions for setting up a development environment for the Open-Reasoner-Zero project. For Docker-specific environment details, please refer to [Docker Environment](#6.1).

## Purpose and Overview

Open-Reasoner-Zero is a machine learning project focused on training mathematical reasoning models using Proximal Policy Optimization (PPO). This guide covers the setup of local and containerized development environments, code style conventions, and recommended workflow practices. For training pipeline details, see [Training Pipeline](#3).

## Development Environment Options

Two primary approaches are available for setting up your development environment:

### Docker-based Development

Docker is the recommended approach as it ensures consistency across development environments and matches the production configuration.

```mermaid
flowchart TD
    A["Clone Repository"] --> B["Build Docker Image"]
    B --> C["Run Development Container"]
    C --> D["Mount Code & Data Volumes"]
    D --> E["Development Inside Container"]
    
    subgraph "Docker Image Components"
        F["nvcr.io/nvidia/pytorch:24.02-py3"]
        G["Python 3.10"]
        H["ray==2.40.0"]
        I["deepspeed==0.16.0"]
        J["vllm==0.6.5"]
        K["transformers==4.48.1"]
        L["flash-attn"]
    end
    
    F -.-> B
    G -.-> B
    H -.-> B
    I -.-> B
    J -.-> B
    K -.-> B
    L -.-> B
```

Sources: [docker/Dockerfile:1-44]()

#### Building the Docker Image

The Docker image includes all dependencies required for development and training:

```bash
cd docker
docker build -t orz-dev .
```

#### Running the Development Container

Run the container with GPU access and appropriate volume mounts:

```bash
docker run --gpus all -it --shm-size=16g \
  -v /path/to/repository:/workspace/Open-Reasoner-Zero \
  -v /path/to/data:/workspace/data \
  orz-dev
```

### Local Development Setup

For those who prefer local development, you'll need to manually install all required dependencies.

```mermaid
flowchart TD
    A["Clone Repository"] --> B["Create Virtual Environment"]
    B --> C["Install Dependencies"]
    C --> D["Configure IDE"]
    D --> E["Start Development"]
    
    subgraph "Required Dependencies"
        F["Python 3.10"]
        G["CUDA Toolkit"]
        H["PyTorch"]
        I["ray==2.40.0"]
        J["deepspeed==0.16.0"]
        K["vllm==0.6.5"]
        L["transformers==4.48.1"]
        M["flash-attn"]
    end
    
    F -.-> B
    G -.-> C
    H -.-> C
    I -.-> C
    J -.-> C
    K -.-> C
    L -.-> C
    M -.-> C
```

Sources: [docker/Dockerfile:12-25]()

#### Prerequisites

- Python 3.10
- NVIDIA CUDA Toolkit compatible with PyTorch
- NVIDIA GPU with sufficient memory

#### Setting Up the Environment

1. Clone the repository
   ```bash
   git clone https://github.com/Open-Reasoner-Zero/Open-Reasoner-Zero.git
   cd Open-Reasoner-Zero
   ```

2. Create a virtual environment
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. Install the required packages (based on the Dockerfile)
   ```bash
   # Install PyTorch with CUDA support
   pip install torch torchvision
   
   # Install ML frameworks
   pip install ray==2.40.0 deepspeed==0.16.0 vllm==0.6.5
   pip install transformers==4.48.1 peft
   
   # Install flash attention
   pip install flash-attn --no-build-isolation
   
   # Install utility libraries
   pip install loguru tqdm ninja tensorboard sentencepiece fire tabulate easydict
   pip install hydra-core accelerate
   pip install redis opentelemetry-api opentelemetry-sdk opentelemetry-exporter-otlp
   pip install prometheus-client omegaconf
   
   # Install development tools
   pip install black==22.8.0 mypy-extensions pathspec
   ```

4. Apply DeepSpeed fixes
   
   The Docker setup includes fixes for DeepSpeed. You may need to apply similar fixes if you encounter issues with DeepSpeed in a local setup.

Sources: [docker/Dockerfile:12-41]()

## Code Style and Conventions

Open-Reasoner-Zero follows specific code style conventions enforced through Black for formatting and Flake8 for linting.

```mermaid
flowchart TD
    A["Write Code"] --> B["Format with Black"]
    B --> C["Lint with Flake8"]
    C --> D["Run Tests"]
    D --> E["Commit Changes"]
    
    subgraph "Code Style Tools"
        F["Black (line length 120)"]
        G["Flake8 Linter"]
        H[".flake8 Configuration"]
    end
    
    F -.-> B
    G -.-> C
    H -.-> G
```

Sources: [.flake8:1-28]()

### Code Formatting with Black

Format your code with Black using a line length of 120 characters:

```bash
black --line-length 120 your_file.py
```

Or to format the entire project:

```bash
black --line-length 120 .
```

### Linting with Flake8

The project uses Flake8 with a custom configuration defined in `.flake8`:

```bash
flake8 your_file.py
```

Key Flake8 configurations:
- Maximum line length: 120 characters
- Maximum documentation length: 120 characters
- Several rules are ignored due to compatibility with Black, including:
  - E203: Whitespace before ':'
  - E231: Missing whitespace after ','
  - E501: Line too long
  - W503/W504: Line break before/after binary operator

Sources: [.flake8:4-28]()

## IDE Setup and Configuration

### VSCode

VSCode is a commonly used IDE for this project, as indicated by its presence in `.gitignore`.

1. Install the Python extension
2. Configure `settings.json` to use Black and Flake8:
   ```json
   {
       "python.formatting.provider": "black",
       "python.formatting.blackArgs": ["--line-length", "120"],
       "python.linting.enabled": true,
       "python.linting.flake8Enabled": true,
       "editor.formatOnSave": true
   }
   ```

### PyCharm

PyCharm configuration is also referenced in `.gitignore`.

1. Go to File > Settings > Tools > Python Integrated Tools
2. Set the formatter to Black with line length 120
3. Configure Flake8 as an external tool

### Vim/Neovim

Vim configuration is mentioned in `.gitignore`.

For Vim users, consider these plugins:
- ALE for linting with Flake8
- vim-black for formatting
- Configuration in `.vimrc`:
  ```vim
  " Black formatting settings
  let g:black_linelength = 120
  
  " ALE settings for Flake8
  let g:ale_linters = {'python': ['flake8']}
  let g:ale_python_flake8_options = '--max-line-length=120'
  ```

Sources: [.gitignore:182-198](), [.gitignore:213-218]()

## Development Workflow for Training

When developing for Open-Reasoner-Zero, you'll typically work with the PPO training pipeline and distributed training components.

```mermaid
flowchart TD
    A["Local Development"] --> B["Single-GPU Testing"]
    B --> C["Multi-GPU Testing"]
    C --> D["Full Distributed Training"]
    
    subgraph "Training Scripts"
        E["orz_0p5b_ppo_1gpu.py"]
        F["orz_0p5b_ppo.py"]
        G["orz_1p5b_ppo.py"]
        H["orz_7b_ppo.py"]
        I["orz_32b_ppo.py"]
    end
    
    subgraph "Infrastructure"
        J["Ray Distributed Framework"]
        K["DeepSpeed Optimization"]
        L["vLLM Inference Engine"]
    end
    
    E -.-> B
    F -.-> C
    G -.-> C
    H -.-> D
    I -.-> D
    J -.-> C
    J -.-> D
    K -.-> C
    K -.-> D
    L -.-> B
    L -.-> C
    L -.-> D
```

### Development Progression

1. **Single-GPU Development**
   - Start with the `orz_0p5b_ppo_1gpu.py` script for initial development and testing
   - This allows for rapid iteration without the complexity of distributed training

2. **Multi-GPU Development**
   - Progress to multi-GPU testing on a single machine with scripts like `orz_0p5b_ppo.py`
   - Test Ray coordination and DeepSpeed integration at a smaller scale

3. **Full Distributed Training**
   - For full distributed training across multiple nodes, refer to [Multi-GPU & Distributed Training](#3.3)
   - This uses the full-scale scripts and all infrastructure components

Sources: System Overview Diagram, Training Pipeline Architecture

## Git Workflow

```mermaid
flowchart LR
    A["Clone Repository"] --> B["Create Feature Branch"]
    B --> C["Implement Changes"]
    C --> D["Format & Lint"]
    D --> E["Test"]
    E --> F["Commit & Push"]
    F --> G["Create PR"]
    
    subgraph "Repository Files"
        H[".gitignore"]
        I[".flake8"]
        J["docker/Dockerfile"]
        K["Training Scripts"]
    end
    
    H -.-> C
    I -.-> D
    J -.-> C
    K -.-> E
```

1. **Create a feature branch** from the main branch
   ```bash
   git checkout -b feature/your-feature-name
   ```

2. **Implement your changes**

3. **Format and lint your code**
   ```bash
   black --line-length 120 .
   flake8
   ```

4. **Test your changes**
   - For small changes, test on a single GPU
   - For significant changes, test on multiple GPUs when possible

5. **Commit and push your changes**
   ```bash
   git add .
   git commit -m "Descriptive commit message"
   git push origin feature/your-feature-name
   ```

6. **Create a Pull Request** and address feedback

Sources: [.gitignore:1-233]()

## Troubleshooting Common Development Issues

### DeepSpeed Configuration Issues

The Dockerfile includes fixes for DeepSpeed:

```
COPY parameter_offload.py /usr/local/lib/python3.10/dist-packages/deepspeed/runtime/zero/parameter_offload.py
COPY partitioned_param_coordinator.py /usr/local/lib/python3.10/dist-packages/deepspeed/runtime/zero/partitioned_param_coordinator.py
```

If you encounter DeepSpeed errors in a local setup, you may need to apply similar fixes.

Sources: [docker/Dockerfile:39-41]()

### Ray Distributed Training Issues

For Ray-related problems:
- Check that Ray is properly initialized
- Ensure ports are open when working in a distributed setting
- Verify that the Ray dashboard (default port 8265) is accessible
- Inspect Ray logs for error messages

### CUDA and Memory Issues

When working with large language models:
- Increase Docker's shared memory with `--shm-size=16g` or higher
- For out-of-memory errors, consider using a smaller model or reducing batch size
- Verify your CUDA drivers are compatible with the PyTorch version used
- Use `nvidia-smi` to monitor GPU memory usage during training

### File Permissions in Docker

When using Docker volumes:
- Files created inside the container may have different ownership than your host user
- Use appropriate volume mount flags to ensure proper permissions
- Consider setting up user mapping in Docker to maintain consistent file ownership

Sources: [docker/Dockerfile:1-44]()

---

# Page: License & Legal

# License & Legal

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [README.md](README.md)

</details>



This page outlines the licensing and legal considerations relevant to the Open-Reasoner-Zero repository. It covers copyright information, license terms, attribution requirements, and guidelines for proper citation when using the codebase, models, or datasets.

## License Overview

Open-Reasoner-Zero is released under the MIT License, a permissive open-source license that allows for extensive freedom in both academic and commercial use of the software.

```mermaid
flowchart TD
    A["Open-Reasoner-Zero Repository"] --> B["MIT License"]
    B --> C["Use Rights"]
    B --> D["Distribution Rights"]
    B --> E["Modification Rights"]
    B --> F["Commercial Rights"]
    B --> G["Liability Limitations"]
    
    C --> H["Free to use without<br>royalty payments"]
    D --> I["Can be shared and<br>distributed freely"]
    E --> J["Can be modified and<br>extended"]
    F --> K["Can be used in<br>commercial products"]
    G --> L["No warranty<br>provided"]
```

Sources: [LICENSE:1-21]()

## MIT License Terms

The Open-Reasoner-Zero project is licensed under the MIT License with the following key provisions:

- **Permission Grant**: Users are free to use, copy, modify, publish, distribute, sublicense, and/or sell copies of the software without restriction.
- **Attribution Requirement**: The copyright notice and permission notice must be included in all copies or substantial portions of the software.
- **Disclaimer of Warranty**: The software is provided "as is" without warranty of any kind.
- **Limitation of Liability**: The authors or copyright holders are not liable for any claims, damages, or liabilities arising from the use of the software.

Sources: [LICENSE:1-21]()

## Copyright Information

```
Copyright (c) 2025 Open-Reasoner-Zero
```

The copyright for the Open-Reasoner-Zero codebase is held by the Open-Reasoner-Zero project. This copyright applies to the code implementation, documentation, and other materials created specifically for this project.

Sources: [LICENSE:3]()

## Dependencies and Third-Party Components

Open-Reasoner-Zero builds upon various third-party components, each with its own licensing terms. Users must comply with all relevant licenses when using the system.

```mermaid
graph TD
    subgraph "Open-Reasoner-Zero System"
        A["Open-Reasoner-Zero<br>MIT License"]
    end
    
    subgraph "Base Models"
        B["Qwen2.5-0.5B"]
        C["Qwen2.5-1.5B"]
        D["Qwen2.5-7B"]
        E["Qwen2.5-32B"]
    end
    
    subgraph "Framework Dependencies"
        F["OpenRLHF"]
        G["vLLM"]
        H["DeepSpeed"]
        I["Ray"]
    end
    
    subgraph "Training Data Sources"
        J["Project Numina"]
        K["Tulu3"]
        L["OpenR1-Math-220k"]
    end
    
    A --> B
    A --> C
    A --> D
    A --> E
    
    A -.-> F
    A -.-> G
    A -.-> H
    A -.-> I
    
    A -.-> J
    A -.-> K
    A -.-> L
```

Sources: [README.md:197-200]()

### Key Dependencies

1. **Base Models**: The system is built on Qwen2.5 Series base models:
   - Qwen2.5-0.5B
   - Qwen2.5-1.5B
   - Qwen2.5-7B
   - Qwen2.5-32B

2. **Framework Components**:
   - OpenRLHF
   - vLLM
   - DeepSpeed
   - Ray

3. **Data Sources**:
   - Project Numina
   - Tulu3
   - OpenR1-Math-220k

Users should review the license terms of these individual components when deploying Open-Reasoner-Zero or derivatives.

Sources: [README.md:197-200]()

## Attribution and Acknowledgments

When using Open-Reasoner-Zero, proper attribution should be given to:

1. The Open-Reasoner-Zero project itself
2. The computing resources provided by StepFun and Tsinghua University
3. The framework components (OpenRLHF, vLLM, DeepSpeed, Ray)
4. The base models from Qwen2.5 Series
5. The data sources (Project Numina, Tulu3, OpenR1-Math-220k)

The README explicitly acknowledges these contributions, and users should maintain similar acknowledgments in derivative works.

Sources: [README.md:195-200]()

## Citation Requirements

When using Open-Reasoner-Zero in academic or research contexts, please cite the project using the following BibTeX entry:

```
@misc{hu2025openreasonerzeroopensourceapproach,
      title={Open-Reasoner-Zero: An Open Source Approach to Scaling Up Reinforcement Learning on the Base Model}, 
      author={Jingcheng Hu and Yinmin Zhang and Qi Han and Daxin Jiang and Xiangyu Zhang and Heung-Yeung Shum},
      year={2025},
      eprint={2503.24290},
      archivePrefix={arXiv},
      primaryClass={cs.LG},
      url={https://arxiv.org/abs/2503.24290}, 
}
```

Sources: [README.md:216-226]()

## Using Models and Data

### Model Usage Considerations

The Open-Reasoner-Zero releases several policy and critic models at different parameter scales (0.5B, 1.5B, 7B, 32B). These models are available on Hugging Face and can be used as specified in the documentation:

```mermaid
flowchart LR
    A["Open-Reasoner-Zero<br>Repository"] --> B["Policy Models"]
    A --> C["Critic Models"]
    
    B --> D["ORZ-0.5B-Policy"]
    B --> E["ORZ-1.5B-Policy"]
    B --> F["ORZ-7B-Policy"]
    B --> G["ORZ-32B-Policy"]
    
    C --> H["ORZ-0.5B-Critic"]
    C --> I["ORZ-1.5B-Critic"]
    C --> J["ORZ-7B-Critic"]
    C --> K["ORZ-32B-Critic"]
    
    D --> L["HuggingFace<br>Access"]
    E --> L
    F --> L
    G --> L
    H --> L
    I --> L
    J --> L
    K --> L
    
    L --> M["Usage Terms<br>Governed by MIT License<br>+ HF Model Terms"]
```

Sources: [README.md:68-70](), [README.md:188-193]()

### Dataset Usage Considerations

The Open-Reasoner-Zero repository includes several datasets:
- Original 57k dataset
- Extended 72k dataset
- Hard 13k dataset

When using these datasets, proper attribution to the original sources and the Open-Reasoner-Zero project should be maintained.

Sources: [README.md:89-93]()

## Commercial Use

Under the MIT License, commercial use of Open-Reasoner-Zero is permitted. Key considerations for commercial deployment include:

1. Maintaining the MIT License copyright notice in all copies or substantial portions of the software
2. Understanding that the software is provided "as is" with no warranty
3. Complying with the license terms of all dependencies and third-party components
4. Properly acknowledging the original authors and contributors

Commercial users should conduct their own legal review to ensure compliance with all relevant terms.

Sources: [LICENSE:1-21]()

## License Compliance Checklist

When using Open-Reasoner-Zero:

| Requirement | Details |
|-------------|---------|
| Include License | Include the MIT License text in your distribution |
| Maintain Copyright | Keep the copyright notice intact |
| Proper Attribution | Acknowledge the Open-Reasoner-Zero project and contributors |
| Academic Citation | Use the provided BibTeX for academic works |
| Third-Party Compliance | Comply with licenses of all dependencies |
| No Warranty Claims | Understand the software is provided "as is" |
| No Liability Claims | Authors are not liable for damages |

Sources: [LICENSE:1-21](), [README.md:216-226]()

## Feedback and Legal Questions

For specific legal questions about using Open-Reasoner-Zero that aren't addressed here, users can reach out to the project maintainers through the community channels mentioned in the [Community Resources](#1.2) section.