<!-- source: DeepWiki mcp.deepwiki.com · repo Open-Reasoner-Zero/Open-Reasoner-Zero · page 3 Training Pipeline · fetched 2026-11-13 -->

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

